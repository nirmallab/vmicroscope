"""Whole-slide I/O: lazy level-0 reader, glass-relative tissue detection and tissue-tile sampling, threaded helpers."""

from __future__ import annotations

import itertools
import re
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Iterable, Iterator

import numpy as np
import tifffile
import zarr

from . import kernels as K


class Slide:
    """Lazy level-0 reader (zarr over tifffile; SVS / NDPI / OME-TIFF / TIFF) with an optional y,x,h,w region."""

    def __init__(self, path: str, region: str = ""):
        self.path = str(path)
        self.tf = tifffile.TiffFile(self.path)
        s = self.tf.series[0]
        self.z = zarr.open(s.aszarr(level=0), mode="r")
        H0, W0 = s.levels[0].shape[:2]
        y, x, h, w = map(int, region.split(",")) if region else (0, 0, H0, W0)
        self.oy, self.ox = y, x
        self.H, self.W = min(h, H0 - y), min(w, W0 - x)
        self.region = bool(region)
        self.mpp = slide_mpp(self.tf)

    def read(self, y: int, x: int, h: int, w: int) -> np.ndarray:
        """uint8 (h', w', 3) block of the slide (clipped at the slide edge)."""
        y1, x1 = min(self.H, y + h), min(self.W, x + w)
        return np.asarray(self.z[self.oy + y:self.oy + y1, self.ox + x:self.ox + x1])[..., :3]

    def thumb(self, max_side: int = 2048) -> tuple[np.ndarray, float]:
        """(uint8 thumbnail, level-0 px per thumbnail px): the reduced pyramid level closest to max_side, else a strided
        level-0 read (single-level files or a region)."""
        lv = self.tf.series[0].levels
        if not self.region and len(lv) > 1:
            L = min(lv[1:], key=lambda L_: abs(max(L_.shape[:2]) - max_side))
            arr = L.asarray()[..., :3]
            return arr, self.H / arr.shape[0]
        step = max(1, int(np.ceil(max(self.H, self.W) / max_side)))
        arr = np.asarray(self.z[self.oy:self.oy + self.H:step, self.ox:self.ox + self.W:step])[..., :3]
        return arr, float(step)

    def level0(self) -> np.ndarray:
        """Whole level 0 (or region) in memory - only for small calibration slides / TMAs."""
        return self.read(0, 0, self.H, self.W)

    def close(self) -> None:
        self.tf.close()


def slide_mpp(tf: tifffile.TiffFile) -> float | None:
    """Level-0 microns per pixel from SVS / OME metadata or TIFF resolution tags (None if unknown)."""
    try:
        p = tf.pages[0]
        if tf.is_svs:
            m = re.search(r"MPP\s*=\s*([\d.]+)", p.description or "")
            if m:
                return float(m.group(1))
        if tf.is_ome and tf.ome_metadata:
            m = re.search(r'PhysicalSizeX="([\d.eE+-]+)"', tf.ome_metadata)
            if m:
                return float(m.group(1))
        xr, unit = p.tags.get("XResolution"), p.tags.get("ResolutionUnit")
        if xr is not None and unit is not None:
            num, den = xr.value
            ppu = num / den if den else 0
            if ppu > 0 and int(unit.value) in (2, 3):
                mpp = (25400.0 if int(unit.value) == 2 else 1e4) / ppu
                if 0.05 < mpp < 20:
                    return mpp
    except Exception:  # noqa: BLE001 - metadata is optional
        pass
    return None


def glass_tissue(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(tissue mask, glass colour I0 in linear RGB) from a thumbnail: Otsu split of OD-sum with pure-white synthetic
    fill excluded. Relative to the slide's own glass - a fixed OD cut samples grey glass (e.g. Hamamatsu, OD-sum ~0.6) as
    tissue."""
    from skimage.filters import threshold_otsu

    lin = K.srgb_to_linear(rgb)
    od = K.od(rgb).sum(-1)
    fill = (rgb[..., :3] >= 253).all(-1)
    vals = od[~fill]
    if vals.size < 100:
        return ~fill, np.ones(3, np.float32)
    tissue = (od > threshold_otsu(vals)) & ~fill
    glass = ~tissue & ~fill
    i0 = np.median(lin[glass], 0) if glass.sum() > 100 else np.ones(3)
    if -np.log(np.clip(i0, 1 / 255, 1)).sum() > 1.0:  # no real glass in view (e.g. an all-tissue region)
        i0 = np.ones(3)
    return tissue, np.clip(i0, 0.5, 1.0).astype(np.float32)


def tissue_tiles(slide: Slide, n: int = 100, seed: int = 23, size: int = 224) -> np.ndarray:
    """Up to n random level-0 tiles with > 50% tissue relative to the slide's glass, uint8 (n, size, size, 3)."""
    th, sc = slide.thumb()
    mask, i0 = glass_tissue(th)
    pts = np.argwhere(mask)
    if len(pts) == 0:
        raise RuntimeError(f"{slide.path}: no tissue found in the thumbnail")
    rng = np.random.default_rng(seed)
    tiles = []
    for _ in range(50 * n):
        if len(tiles) >= n:
            break
        py, px = pts[rng.integers(len(pts))] + rng.random(2)
        y = int(np.clip(py * sc - size / 2, 0, max(0, slide.H - size)))
        x = int(np.clip(px * sc - size / 2, 0, max(0, slide.W - size)))
        t = slide.read(y, x, size, size)
        if t.shape[:2] == (size, size):
            rel = -np.log(np.clip(K.srgb_to_linear(t) / i0, 1 / 255, 1)).sum(-1)
            if (rel > 0.15).mean() > 0.5:
                tiles.append(t)
    if not tiles:
        raise RuntimeError(f"{slide.path}: no tissue tiles found")
    return np.stack(tiles)


QS = (0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99)


def slide_quantiles(read: Callable[[int, int, int, int], np.ndarray], H: int, W: int, n: int = 200, size: int = 224,
                    seed: int = 23, min_tissue: float = 0.5) -> np.ndarray:
    """(3, 7) linear-intensity quantiles of up to n random tissue tiles (the virtual microscope's slide conditioning;
    identical sampling to the training/evaluation code)."""
    rng = np.random.default_rng(seed)
    px, tries = [], 0
    while len(px) < n and tries < 20 * n:
        tries += 1
        y, x = int(rng.integers(0, max(1, H - size))), int(rng.integers(0, max(1, W - size)))
        t = read(y, x, size, size)
        if (-np.log((t.astype(np.float32) + 1) / 256).sum(-1) > 0.15).mean() >= min_tissue:
            px.append(K.srgb_to_linear(t).reshape(-1, 3))
    if not px:
        raise RuntimeError("no tissue tiles found for the slide conditioning")
    return np.quantile(np.concatenate(px), QS, axis=0).T.astype(np.float32)


def reflect_reader(read: Callable[[int, int, int, int], np.ndarray], H: int, W: int):
    """Wrap read(y, x, h, w) so out-of-slide coordinates are reflected at the slide boundary (not the tile's)."""

    def idx(a: int, n: int, N: int) -> np.ndarray:
        i = np.arange(a, a + n)
        p = 2 * (N - 1)
        i = np.abs(np.mod(i, p))
        return np.where(i >= N, p - i, i)

    def rp(y: int, x: int, h: int, w: int) -> np.ndarray:
        if y >= 0 and x >= 0 and y + h <= H and x + w <= W:
            return read(y, x, h, w)
        iy, ix = idx(y, h, H), idx(x, w, W)
        ys, xs = iy.min(), ix.min()
        block = read(int(ys), int(xs), int(iy.max() - ys + 1), int(ix.max() - xs + 1))
        return block[np.ix_(iy - ys, ix - xs)]

    return rp


def ordered_map(fn: Callable, items: Iterable, threads: int, window: int | None = None) -> Iterator:
    """fn over items on a thread pool, yielding results in order with a bounded number in flight (constant memory)."""
    window = window or 4 * max(1, threads)
    it = iter(items)
    with ThreadPoolExecutor(max(1, threads)) as ex:
        q = deque(ex.submit(fn, x) for x in itertools.islice(it, window))
        while q:
            r = q.popleft().result()
            for x in itertools.islice(it, 1):
                q.append(ex.submit(fn, x))
            yield r
