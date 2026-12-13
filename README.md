# vmicroscope

Virtual microscope for **retrospective** H&E harmonisation of whole-slide images (no shared glass needed): every slide
of every scanner is rendered as if scanned on one reference microscope + stain protocol, before foundation-model
training or feature extraction.

Pipeline (recommended, evidence in `aisn_experiment_log.md` R16.35-R16.41):

1. **Reference target** (once) - a physics-fitted synthetic colour profile from >= 30 clean, diverse reference slides
   (Cellpose nuclear / non-nuclear compartments projected onto the reference's H&E stain plane, + glass).
2. **Per-scanner map** - colour statistics pooled over >= 30 slides of each scanner/batch (never per slide: per-slide
   statistics absorb tissue composition - 11 dE leakage for per-slide Reinhard/GOT vs 0 for pooled maps).
3. **Render** - pointwise Gaussian optimal-transport colour map in optical density, then the virtual microscope
   (fixed anchor + rectified-flow scanner texture + common finest band). Exact under any tiling.

Tissue is detected relative to each slide's own glass, so scanners with grey glass (e.g. Hamamatsu) are sampled
correctly. Slides are read lazily (SVS, NDPI, OME-TIFF, TIFF via tifffile + zarr).

## Install

```bash
# colour-only (CPU; numpy + numba, no torch)
pip install "vmicroscope @ git+https://github.com/nirmallab/vmicroscope"
# + virtual microscope (torch; on GPU machines install the CUDA build of torch first)
pip install "vmicroscope[vm] @ git+https://github.com/nirmallab/vmicroscope"
# + building reference targets (Cellpose 3)
pip install "vmicroscope[all] @ git+https://github.com/nirmallab/vmicroscope"
```

or from a clone: `pip install "./vmicroscope[all]"`; or build a wheel once: `pip wheel ./vmicroscope --no-deps -w dist`.

**Weights** (virtual microscope only, ~67 MB) are published as a GitHub release asset (`weights-v0.8.0`), not in git:

```bash
vmicroscope download-weights          # -> ~/.cache/vmicroscope/weights (or $VMICROSCOPE_WEIGHTS / --dest), SHA-256 checked
vmicroscope check                     # kernels, torch/CUDA, weights
```

Licence: CC BY-NC 4.0 (non-commercial), code and weights - see `LICENSE`.

## Use

```bash
vmicroscope target --ref reference_slides/ --out reference_target.json            # GPU recommended (Cellpose)
vmicroscope batch  --src scannerA_slides/ --target reference_target.json --out scannerA.json
vmicroscope render --map scannerA.json --input slide.svs --output slide_vm.tif     # mode vm (default)
vmicroscope render --map scannerA.json --input-list scannerA.txt --output-dir out/ --mode colour
```

Slide arguments accept a file, folder, glob, comma-separated list or `@list.txt`. `render` writes a tiled BigTIFF
(level 0, source resolution tags) plus a `.json` sidecar with the map, statistics, timings and versions; finished
outputs are skipped (resumable), partial writes never replace a finished file.

- `--mode colour` - colour map only: numba kernels on CPU threads, no GPU. Use for H-optimus-type encoders, which
  prefer minimal manipulation.
- `--mode vm` (default) - colour map + virtual microscope (GPU strongly recommended; `--batch 0` = tiles per GPU batch
  sized automatically from free GPU memory). `--texture-target {S60,SQ,S210,S360,GT450}` picks the scanner whose fine
  texture is reproduced (colour unchanged). Default **S210**: the sharpest target that preserves nuclei (R16.44,
  nucleus F1 vs the real same-scanner scan 0.836 vs 0.806 for S60); S360 fails that biology gate.
- Fallbacks: `--map reference_target.json` (no scanner statistics) fits each slide on its own and warns; paired glass
  calibration for prospective studies: `vmicroscope calibrate --src a_new.svs --ref a_ref.svs --out map.json`.
- The virtual microscope was trained at ~0.44 um/px; a warning is printed for other level-0 resolutions.

## O2 (SLURM)

```bash
module load miniconda3 && conda create -n vmicroscope python=3.11 -y && conda activate vmicroscope
pip install torch --index-url https://download.pytorch.org/whl/cu121   # GPU build
git clone https://github.com/nirmallab/vmicroscope && cd vmicroscope && pip install ".[all]"
vmicroscope download-weights && vmicroscope check
sbatch slurm/o2_build_maps.sh                                                     # target + per-scanner maps
sbatch --array=0-19%8 slurm/o2_render_vm.sh maps/scanner_A.json lists/scanner_A.txt out/scanner_A
sbatch --array=0-49%20 slurm/o2_render_colour.sh maps/scanner_A.json lists/scanner_A.txt out/scanner_A_colour
```

`render --input-list` shards the list across the array automatically (`$SLURM_ARRAY_TASK_ID` /
`$SLURM_ARRAY_TASK_COUNT`; override with `--task-index/--num-tasks`), threads default to `$SLURM_CPUS_PER_TASK`, and
`slurm/o2_env.sh` sets `NUMBA_CACHE_DIR` so kernels compile once. Edit partitions/modules to your allocation.

## For AI agents

`skills/vmicroscope/SKILL.md` is a self-contained briefing: findings with numbers, how the synthetic target is built,
pitfalls that invalidated earlier results, HPC usage, and the protocol for comparing foundation models trained with vs
without the virtual microscope. Load it before working with this package.

## Performance notes

- Colour path: a fused numba kernel per tile (uint8 -> OD lookup -> 3x3 affine -> 16-bit sRGB encode table), serial
  per tile, parallel over a bounded thread pool together with tile decoding; output compression is threaded too.
- Virtual microscope: batched tiles on GPU in bfloat16 with a threaded prefetch of the next batch; glass tiles skip
  the generator.
