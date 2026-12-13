"""vmicroscope command line.

Retrospective workflow (no shared glass):
  vmicroscope target    --ref reference_slides/            --out reference_target.json   # once; Cellpose runs here only
  vmicroscope batch     --src scannerA_slides/ --target reference_target.json --out scannerA.json   # per scanner, >=30
  vmicroscope render    --map scannerA.json --input slide.svs --output slide_vm.tif              # every slide
Prospective option (same glass on both scanners):
  vmicroscope calibrate --src a_new.svs,b_new.svs --ref a_ref.svs,b_ref.svs --out new_scanner.json
HPC: `render --input-list slides.txt --output-dir out/` shards the list over a SLURM array automatically
(SLURM_ARRAY_TASK_ID / SLURM_ARRAY_TASK_COUNT) and skips slides whose output already exists.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import platform
import sys
import time
from pathlib import Path

from . import __version__

EXT = (".tif", ".tiff", ".svs", ".ndpi", ".btf", ".qptiff", ".scn")


def expand(spec: str) -> list[str]:
    """Folder, glob, comma-separated list, or @file (one path per line)."""
    out = []
    for part in [s.strip() for s in (spec or "").split(",") if s.strip()]:
        p = Path(part)
        if part.startswith("@"):
            out += [ln.strip() for ln in Path(part[1:]).read_text().splitlines() if ln.strip() and not ln.startswith("#")]
        elif p.is_dir():
            out += sorted(str(q) for q in p.iterdir() if q.suffix.lower() in EXT)
        elif any(c in part for c in "*?["):
            out += sorted(glob.glob(part))
        else:
            out.append(part)
    return out


def default_threads() -> int:
    return int(os.environ.get("SLURM_CPUS_PER_TASK", 0)) or os.cpu_count() or 4


def _setup_threads(n: int) -> None:
    try:
        import torch

        torch.set_num_threads(n)
    except ImportError:
        pass


def cmd_target(a) -> None:
    from . import maps

    ref = expand(a.ref)
    if not ref:
        raise SystemExit("--ref matched no slides")
    d = maps.build_map([], ref, "", a.out, a.empirical, a.tiles, a.threads)
    print(f"VMICROSCOPE_TARGET_DONE {d['target_kind']} from {len(ref)} slides -> {a.out}")


def cmd_batch(a) -> None:
    from . import maps

    src = expand(a.src)
    if not src:
        raise SystemExit("--src matched no slides")
    d = maps.build_map(src, expand(a.ref), a.target, a.out, a.empirical, a.tiles, a.threads)
    print(f"VMICROSCOPE_BATCH_DONE {len(src)} source slides -> {a.out} ({d['target_kind']})")


def cmd_calibrate(a) -> None:
    from . import maps

    d = maps.calibrate(expand(a.src), expand(a.ref), a.out)
    print(f"VMICROSCOPE_CALIB_DONE {d['kind']} -> {a.out}")


def _shard(items: list, a) -> list:
    n = a.num_tasks or int(os.environ.get("SLURM_ARRAY_TASK_COUNT", 1))
    i = a.task_index if a.task_index is not None else int(os.environ.get("SLURM_ARRAY_TASK_ID", 0)) - int(
        os.environ.get("SLURM_ARRAY_TASK_MIN", 0))
    if n > 1:
        print(f"shard {i}/{n}: {len(items[i::n])} of {len(items)} slides", flush=True)
    return items[i::n]


def cmd_render(a) -> None:
    from . import kernels
    from .render import VirtualMicroscope, render_slide

    if not a.map:
        raise SystemExit("--map is required (build one with `vmicroscope batch`; a target-only map = per-slide fallback)")
    mj = json.loads(Path(a.map).read_text())
    inputs = expand(a.input) + (expand("@" + a.input_list) if a.input_list else [])
    if not inputs:
        raise SystemExit("give --input or --input-list")
    if a.output and len(inputs) != 1:
        raise SystemExit("--output takes one input; use --output-dir for several")
    if not a.output and not a.output_dir:
        raise SystemExit("give --output or --output-dir")
    jobs = [(p, a.output or str(Path(a.output_dir) / f"{Path(p).name.split('.')[0]}_{a.mode}.tif")) for p in inputs]
    if a.output_dir:
        Path(a.output_dir).mkdir(parents=True, exist_ok=True)
        jobs = _shard(jobs, a)
    _setup_threads(a.threads)
    kernels.warmup()
    vm = None
    if a.mode == "vm":
        vm = VirtualMicroscope(a.weights_dir, a.device, a.nfe, a.tile, a.halo, a.seed, a.batch, not a.no_skip_bg,
                               a.texture_target)
    failed = []
    for k, (p, o) in enumerate(jobs):
        if Path(o).exists() and not a.overwrite:
            print(f"[{k + 1}/{len(jobs)}] skip (exists) {o}", flush=True)
            continue
        print(f"[{k + 1}/{len(jobs)}] {p} -> {o}", flush=True)
        try:
            m = render_slide(p, o, mj, a.map, a.mode, vm, a.tile, a.threads, a.compression, a.max_region)
            print(f"  done {m['mpx']:.0f} Mpx in {m['seconds']:.0f} s ({m['s_per_mpx']:.3f} s/Mpx)", flush=True)
        except Exception as e:  # noqa: BLE001 - keep going through the list; report at the end
            failed.append((p, repr(e)))
            print(f"  FAILED {p}: {e!r}", flush=True)
    print(f"VMICROSCOPE_RENDER_DONE {len(jobs) - len(failed)}/{len(jobs)} ok")
    if failed:
        for p, e in failed:
            print(f"  failed: {p}: {e}")
        sys.exit(1)


def cmd_check(a) -> None:
    import numba
    import numpy as np

    from . import kernels

    print(f"vmicroscope {__version__}; python {platform.python_version()}; numpy {np.__version__}; numba "
          f"{numba.__version__} (threading layer config {numba.config.THREADING_LAYER}, cache dir "
          f"{os.environ.get('NUMBA_CACHE_DIR', 'default')})")
    t0 = time.time()
    kernels.warmup()
    img = np.random.default_rng(0).integers(0, 256, (4096, 4096, 3), dtype=np.uint8)
    t1 = time.time()
    kernels.apply_affine(img, np.eye(3) * 0.9, np.full(3, 0.05))
    print(f"numba kernels ready ({t1 - t0:.1f} s compile/load); colour map {16.8 / (time.time() - t1):.0f} Mpx/s per "
          f"thread; threads available {default_threads()}")
    try:
        import torch

        print(f"torch {torch.__version__}; cuda {torch.cuda.is_available()}"
              + (f" ({torch.cuda.get_device_name(0)})" if torch.cuda.is_available() else ""))
    except ImportError:
        print("torch not installed: colour mode only (pip install 'vmicroscope[vm]' for the virtual microscope)")
        return
    if a.weights_dir or os.environ.get("VMICROSCOPE_WEIGHTS") or Path.home().joinpath(".cache/vmicroscope/weights").exists():
        from . import weights as Wt

        d = Wt.weights_dir(a.weights_dir)
        for f in (Wt.GENERATOR, Wt.ANCHOR_MU):
            ok = Wt.sha256(d / f) == Wt.SHA256[f]
            print(f"  {f}: sha256 {'OK' if ok else 'MISMATCH'}")
        print(f"weights load OK (texture targets: {Wt.load(d, 'cuda' if torch.cuda.is_available() else 'cpu')[3]['texture_targets']})")
    else:
        print("weights: not found (run `vmicroscope download-weights`, or set VMICROSCOPE_WEIGHTS / --weights-dir)")


def cmd_download(a) -> None:
    from . import weights as Wt

    d = Wt.download(a.dest)
    print(f"VMICROSCOPE_WEIGHTS_READY {d}" + ("" if a.dest or os.environ.get("VMICROSCOPE_WEIGHTS") else
                                            " (default location; no env var needed)"))


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="vmicroscope", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=f"vmicroscope {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, threads=True):
        if threads:
            p.add_argument("--threads", type=int, default=default_threads(), help="default: $SLURM_CPUS_PER_TASK or all")

    p = sub.add_parser("target", help="build the reference target from >=30 reference slides (needs [target] extra)")
    p.add_argument("--ref", required=True, help="reference slides: folder, glob, comma list or @list.txt")
    p.add_argument("--out", required=True)
    p.add_argument("--empirical", action="store_true", help="pooled reference moments instead of the fitted target")
    p.add_argument("--tiles", type=int, default=100, help="tissue tiles sampled per slide")
    common(p)
    p.set_defaults(fn=cmd_target)

    p = sub.add_parser("batch", help="per-scanner map: pool >=30 slides of one scanner/batch against the target")
    p.add_argument("--src", required=True, help="slides of ONE scanner/batch: folder, glob, comma list or @list.txt")
    p.add_argument("--target", default="", help="reference target JSON from `vmicroscope target`")
    p.add_argument("--ref", default="", help="alternatively, reference slides (builds the target on the fly)")
    p.add_argument("--empirical", action="store_true")
    p.add_argument("--out", required=True)
    p.add_argument("--tiles", type=int, default=100)
    common(p)
    p.set_defaults(fn=cmd_batch)

    p = sub.add_parser("calibrate", help="prospective: paired calibration from the same glass on both scanners")
    p.add_argument("--src", required=True, help="calibration slide(s) on the NEW scanner")
    p.add_argument("--ref", required=True, help="the same slide(s) on the reference scanner (same order)")
    p.add_argument("--out", required=True)
    p.set_defaults(fn=cmd_calibrate)

    p = sub.add_parser("render", help="render slides through a map (+ virtual microscope)")
    p.add_argument("--map", required=True, help="map JSON (batch / calibrate; target-only = per-slide fallback)")
    p.add_argument("--input", default="", help="slide(s): path, folder, glob or comma list")
    p.add_argument("--input-list", default="", help="text file, one slide path per line")
    p.add_argument("--output", default="", help="output BigTIFF (single input)")
    p.add_argument("--output-dir", default="", help="output folder (<name>_<mode>.tif + .json sidecar)")
    p.add_argument("--mode", default="vm", choices=["vm", "colour"],
                   help="vm = colour map + virtual microscope (default; GPU); colour = colour map only (CPU, numba)")
    p.add_argument("--weights-dir", default="", help="default $VMICROSCOPE_WEIGHTS, else ~/.cache/vmicroscope/weights")
    p.add_argument("--device", default="", help="cuda / cpu (default: cuda if available)")
    p.add_argument("--tile", type=int, default=512)
    p.add_argument("--halo", type=int, default=128)
    p.add_argument("--batch", type=int, default=0, help="generator tiles per GPU batch (0 = auto from free GPU memory)")
    p.add_argument("--nfe", type=int, default=2, help="flow steps (2 = fast default, 16 = reference)")
    p.add_argument("--seed", type=int, default=11)
    p.add_argument("--texture-target", default="S60", choices=["S60", "SQ", "S210", "S360", "GT450"],
                   help="scanner whose fine texture the VM reproduces (colour stays the fitted target). S60 = default "
                        "(softest; best agreement with independent real scans, R16.31); sharper targets add partly "
                        "invented detail")
    p.add_argument("--no-skip-bg", action="store_true", help="also run the generator on glass tiles")
    p.add_argument("--compression", default="zlib", choices=["zlib", "zstd", "lzw", "jpeg", "none"])
    p.add_argument("--max-region", default="", help="y,x,h,w sub-region (quick tests)")
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--task-index", type=int, default=None, help="shard index (default $SLURM_ARRAY_TASK_ID)")
    p.add_argument("--num-tasks", type=int, default=0, help="number of shards (default $SLURM_ARRAY_TASK_COUNT)")
    common(p)
    p.set_defaults(fn=cmd_render)

    p = sub.add_parser("check", help="environment check: numba kernels, torch/CUDA, weights")
    p.add_argument("--weights-dir", default="")
    p.set_defaults(fn=cmd_check)

    p = sub.add_parser("download-weights", help="download + verify the virtual-microscope weights (GitHub release)")
    p.add_argument("--dest", default="", help="default $VMICROSCOPE_WEIGHTS or ~/.cache/vmicroscope/weights")
    p.set_defaults(fn=cmd_download)

    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
