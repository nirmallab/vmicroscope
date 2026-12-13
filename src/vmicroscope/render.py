"""Rendering a whole slide: colour-only (numba, CPU) or colour map + virtual microscope (torch, GPU recommended).
Both are exact under any tiling: the colour map is pointwise and the generator uses fixed lattice tiles with a halo and
coordinate-hash noise."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import numpy as np
import tifffile

from . import __version__
from . import colour as C
from . import kernels as K
from .slide import Slide, ordered_map, reflect_reader, slide_quantiles, tissue_tiles


class ColourMap:
    """Affine OD map + the moments that feed the virtual microscope's fixed anchor."""

    def __init__(self, A: np.ndarray, b: np.ndarray, anchor_src: np.ndarray | None, fit: str, src: np.ndarray | None):
        self.A, self.b, self.anchor_src, self.fit, self.src = A, b, anchor_src, fit, src

    @classmethod
    def from_json(cls, d: dict, slide: Slide | None = None) -> "ColourMap":
        if "A" in d:  # paired calibration
            ref = np.asarray(d["ref_od_moments"]) if "ref_od_moments" in d else None
            return cls(np.asarray(d["A"]), np.asarray(d["b"]), ref, f"fixed map ({d.get('kind')})", None)
        tgt = np.asarray(d["tgt_od_moments"])
        if "src_od_moments" in d:  # per-scanner batch map (recommended)
            src = np.asarray(d["src_od_moments"])
            fit = f"fixed map ({d.get('kind')})"
        else:  # reference target only -> per-slide fallback
            if slide is None:
                raise ValueError("a target-only map needs the slide for the per-slide fallback")
            print(f"WARNING {slide.path}: per-slide fallback (map has no scanner statistics); this slide's tissue "
                  "composition leaks into its colour. Prefer a per-scanner map (vmicroscope batch).", flush=True)
            src = C.od_moments(tissue_tiles(slide))
            fit = "per slide -> reference target (fallback)"
        A, b = C.got_params(src, tgt)
        return cls(A, b, tgt, fit, src)

    def apply(self, x8: np.ndarray) -> np.ndarray:
        return K.apply_affine(x8, self.A, self.b)


def _write(path: str, tiles, H: int, W: int, tile: int, compression: str, threads: int, mpp: float | None) -> None:
    kw = {}
    if compression == "jpeg":
        kw = {"compression": "jpeg", "compressionargs": {"level": 95}}
    elif compression in ("zlib", "zstd", "lzw"):
        kw = {"compression": compression}
    if mpp:
        kw.update({"resolution": (1e4 / mpp, 1e4 / mpp), "resolutionunit": "CENTIMETER"})
    tmp = str(path) + ".partial.tif"
    tifffile.imwrite(tmp, tiles, shape=(H, W, 3), dtype=np.uint8, tile=(tile, tile), photometric="rgb", bigtiff=True,
                     maxworkers=threads, **kw)
    os.replace(tmp, path)


def _tile_grid(H: int, W: int, tile: int) -> list[tuple[int, int]]:
    return [(y, x) for y in range(0, H, tile) for x in range(0, W, tile)]


def render_colour(slide: Slide, cmap: ColourMap, out: str, tile: int = 512, threads: int = 8,
                  compression: str = "zlib") -> dict:
    """Colour map only, streamed tile by tile with a thread pool (numba kernels release the GIL)."""
    H, W = slide.H, slide.W
    grid = _tile_grid(H, W, tile)
    t0 = time.time()

    def work(yx):
        y, x = yx
        t = slide.read(y, x, tile, tile)
        o = np.zeros((tile, tile, 3), np.uint8)
        K.apply_affine(t, cmap.A, cmap.b, o[:t.shape[0], :t.shape[1]])
        return o

    def gen():
        for i, o in enumerate(ordered_map(work, grid, threads)):
            if i % 500 == 0:
                print(f"  tile {i}/{len(grid)} ({time.time() - t0:.0f} s)", flush=True)
            yield o

    _write(out, gen(), H, W, tile, compression, threads, slide.mpp)
    return {"mode": "colour", "seconds": time.time() - t0}


class VirtualMicroscope:
    """Colour map -> fixed GOT anchor -> rectified-flow texture generator (2 flow steps) -> common finest band (mu)."""

    def __init__(self, weights: str = "", device: str = "", nfe: int = 2, tile: int = 512, halo: int = 128,
                 seed: int = 11, batch: int = 0, skip_bg: bool = True, texture_target: str = ""):
        import torch

        from . import weights as Wt

        if tile % 8 or halo % 8:
            raise ValueError("tile and halo must be multiples of 8")
        self.torch = torch
        self.dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.wdir = Wt.weights_dir(weights)
        self.net, self.mu, ST, self.winfo = Wt.load(self.wdir, self.dev)
        tex = texture_target or Wt.TEXTURE_DEFAULT
        if tex not in self.winfo["texture_targets"]:
            raise SystemExit(f"--texture-target {tex}: the networks were trained with texture targets "
                             f"{self.winfo['texture_targets']}")
        self.tgt = ST[Wt.SCANNERS.index(Wt.COLOUR_PROFILE)][None]  # colour anchor stays fixed
        self.tid, self.rs = Wt.SCANNERS.index(tex), Wt.RS  # texture + finest-band code (generator and mu)
        self.profile = {"colour": f"PLISM {Wt.COLOUR_PROFILE}", "texture": f"PLISM {tex}"}
        self.nfe, self.T, self.h, self.seed, self.skip_bg = nfe, tile, halo, seed, skip_bg
        self.batch = batch if batch > 0 else self._auto_batch()

    def _auto_batch(self, gb_per_tile: float = 4.5) -> int:
        """Tiles per generator batch from free GPU memory (a (tile + 2 halo)^2 = 768^2 tile needs ~2.5-4 GB in bf16).
        Overfilling is not an error on every platform - Windows silently pages GPU memory and becomes ~100x slower."""
        if self.dev != "cuda":
            return 1
        free, _ = self.torch.cuda.mem_get_info()
        scale = ((self.T + 2 * self.h) / 768) ** 2
        return int(max(1, min(16, free / 1e9 // (gb_per_tile * scale))))

    def _run(self, x8: np.ndarray, coords: list[tuple[int, int]], src, q) -> np.ndarray:
        torch, dev, T, h = self.torch, self.dev, self.T, self.h
        from .nets import band, got, hash_noise, to_srgb8

        x = torch.from_numpy(K.srgb_to_linear(x8)).to(dev).permute(0, 3, 1, 2).contiguous()
        B, S = len(x), x.shape[-1]
        ids = torch.full((B,), self.tid, device=dev)
        rein = got(x, src.expand(B, -1, -1), self.tgt.expand(B, -1, -1))
        m = self.mu(x, ids, q.expand(B, -1, S, S)).clamp(0, 1)
        y = rein.clone()
        tis = (-torch.log(x.clamp(1 / 255, 1)).sum(1) > 0.15).float().mean((1, 2))
        gen = (tis > 0.01).nonzero().flatten() if self.skip_bg else torch.arange(B, device=dev)
        if len(gen):
            g = gen.tolist()
            zs = torch.cat([x[gen] * 2 - 1, rein[gen] * 2 - 1], 1)
            z = torch.stack([hash_noise(self.seed, coords[i][0] - h, coords[i][1] - h, S, S, 1, dev)[0] for i in g])
            ts = torch.linspace(0, 1, self.nfe + 1, device=dev)
            with torch.autocast("cuda", dtype=torch.bfloat16, enabled=dev == "cuda"):
                for a, b in zip(ts[:-1], ts[1:]):
                    z = z + (b - a) * self.net(z, a.expand(len(g)), zs, ids[gen]).float()
            y[gen] = rein[gen] + band(z.float() / self.rs, 1)
        y = y - band(y, 0) + band(m, 0)
        return to_srgb8(y[:, :, h:h + T, h:h + T]), int(B - len(gen))

    def render(self, slide: Slide, cmap: ColourMap, out: str, threads: int = 8, compression: str = "zlib") -> dict:
        torch, T, h = self.torch, self.T, self.h
        if cmap.anchor_src is None:
            raise SystemExit("this paired map has no ref_od_moments; re-create it with `vmicroscope calibrate`")
        H, W = slide.H, slide.W
        t0 = time.time()

        def read_vm(y, x, hh, ww):
            return cmap.apply(slide.read(y, x, hh, ww))

        rp = reflect_reader(read_vm, H, W)
        q = slide_quantiles(read_vm, H, W)
        qt = torch.tensor(q, dtype=torch.float32, device=self.dev).reshape(1, -1, 1, 1)
        src = torch.tensor(np.asarray(cmap.anchor_src), dtype=torch.float32, device=self.dev)[None]
        grid = _tile_grid(H, W, T)
        batches = [grid[i:i + self.batch] for i in range(0, len(grid), self.batch)]
        skipped = [0]

        def read_batch(bt):
            return np.stack([rp(y - h, x - h, T + 2 * h, T + 2 * h) for y, x in bt]), bt

        def gen():
            with torch.no_grad():
                for i, (x8, bt) in enumerate(ordered_map(read_batch, batches, threads, window=3)):
                    o, s = self._run(x8, bt, src, qt)
                    skipped[0] += s
                    if i % 25 == 0:
                        print(f"  tile {i * self.batch}/{len(grid)} ({time.time() - t0:.0f} s)", flush=True)
                    yield from o

        _write(out, gen(), H, W, T, compression, threads, slide.mpp)
        return {"mode": "vm", "seconds": time.time() - t0, "slide_quantiles": q.tolist(), "bg_tiles_skipped": skipped[0],
                "generator": {"weights": self.winfo, "profile": self.profile, "nfe": self.nfe, "seed": self.seed,
                              "halo": h, "skip_bg": self.skip_bg, "device": self.dev, "batch": self.batch}}


def render_slide(path: str, out: str, map_json: dict, map_path: str, mode: str = "vm", vm: VirtualMicroscope | None = None,
                 tile: int = 512, threads: int = 8, compression: str = "zlib", region: str = "") -> dict:
    slide = Slide(path, region)
    try:
        if mode == "vm" and slide.mpp and not 0.3 <= slide.mpp <= 0.6:
            print(f"WARNING {path}: level 0 is {slide.mpp:.3f} um/px; the virtual microscope was trained at ~0.44 um/px "
                  "(texture scale will be off)", flush=True)
        cmap = ColourMap.from_json(map_json, slide)
        info = (vm.render(slide, cmap, out, threads, compression) if mode == "vm"
                else render_colour(slide, cmap, out, tile, threads, compression))
        meta = {"tool": f"vmicroscope {__version__}", "input": str(path), "region": region or None, "map": map_path,
                "map_kind": map_json.get("kind"), "target_kind": map_json.get("target_kind"), "fit": cmap.fit,
                "A": cmap.A.tolist(), "b": cmap.b.tolist(), "mpp": slide.mpp, "shape": [slide.H, slide.W],
                "compression": compression, **info, "mpx": slide.H * slide.W / 1e6}
        meta["s_per_mpx"] = meta["seconds"] / max(meta["mpx"], 1e-9)
        Path(str(out) + ".json").write_text(json.dumps(meta, indent=1))
        return meta
    finally:
        slide.close()
