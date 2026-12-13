---
name: vmicroscope
description: Retrospective H&E scanner/stain harmonisation with the vmicroscope package (virtual microscope). Use when building the synthetic reference colour profile, building per-scanner maps, rendering whole slides on a workstation or SLURM/HPC (e.g. O2), or designing/evaluating foundation-model (FM) experiments with vs without harmonisation. Contains the findings, decisions, pitfalls and evaluation protocol from the 41-round study that produced this tool.
---

# vmicroscope - virtual microscope for H&E harmonisation

You are continuing a research programme. Read this file fully before running anything. Everything here was learned
the hard way (pre-registered experiments R16.x, lessons L1.x in `aisn_experiment_log.md`); do not re-derive it, and do
not "simplify" away the decisions below without a new pre-registered experiment.

## 1. What the tool does

Renders every slide of every scanner as if it had been scanned on ONE reference microscope + stain protocol, so a
foundation model sees scanner-invariant input. Three stages:

1. **Reference target** (once): a *physics-fitted synthetic* colour profile in optical density (OD), fitted to >= 30
   clean, diverse slides from the reference microscope/protocol.
2. **Per-scanner map**: OD colour statistics pooled over >= 30 slides of each scanner/batch, mapped to the target with
   a Gaussian optimal-transport (GOT) affine map in OD. One map per scanner, never per slide.
3. **Render**: pointwise colour map (numba, CPU), then optionally the **virtual microscope (VM)**: a fixed GOT anchor +
   rectified-flow generator that re-synthesises 1.8-3.7 um scanner texture + a common finest band (anchor operator mu).
   Output is exact under any tiling (pointwise map; lattice tiles with 128 px halo; coordinate-hash noise).

Default stance (user decision): **retrospective data, no shared glass**. Paired glass calibration is supported but is
only for prospective studies. Single-reference convention: pick one scanner + one stain protocol as the target and map
everything else to it (not a pooled multi-site average).

## 2. Key findings (numbers are the evidence; cite them, don't overstate them)

Benchmarks used: **PAR** (prostate biopsies, the same glass on Grundium / Hamamatsu / Leica WSIs; 22 eval cases,
2,676 registered tiles), **SCORPION** (48 slides x 5 scanners), **PLISM** (generator training data - do NOT use for
final evaluation of the VM, it is in-distribution). Main FM metric: same-tile cross-scanner top-1 retrieval with frozen
encoders H-optimus-1, UNI2-h, Virchow2; colour metric: CIE dE (nuclei / pale compartments); case-level bootstrap CIs.

**Colour statistics**
- Per-slide statistics (Reinhard, per-slide GOT, anything fitted on one slide) absorb tissue composition. Composition
  stress test (R16.40, PAR): same tile, statistics from the dense vs pale half of the slide -> **11 dE** colour leak
  (Reinhard 11.0, GOT 11.3); adding unrelated slides -> 3 dE; per-scanner pooled maps -> **0**. FM top-1 drops when two
  scanners see different tissue mixes: Reinhard Virchow2 0.678 -> 0.643, UNI2 0.927 -> 0.919, H-opt 0.932 -> 0.922.
- **Same-slide multi-scanner benchmarks flatter per-slide methods** (composition is identical by design). Reinhard looks
  good there and fails on real, unrelated tissue. Always pair such benchmarks with a composition stress test (L1.95).
- Slide-to-slide stain variation is mostly one scalar intensity (93-98% of per-slide OD-mean variance) and is
  confounded with scanner gain inside a slide - it cannot be separated per slide without glass (L1.82).
- Pooled per-scanner maps need ~30 slides per side to come within ~0.5 dE of paired glass calibration; error grows as
  ~1/sqrt(n) (~1-2 dE extra at 6-12 slides) (R16.22). The CLI warns below 30.
- Paired Procrustes calibration (same glass on both scanners) is best; it beats per-slide fitting by 4-10 dE on PAR
  (R16.26), but needs glass -> prospective only.

**Reference target**
- A *hand-set* physics target (textbook H/E vectors) is unrealistic (teal nuclei, magenta stroma) - FAILED (R16.33).
- A physics target *fitted to ~30 reference slides* is realistic and is the adopted target (R16.35). With per-slide
  sources it improved pale-tissue dE (-0.12) and Virchow2 top-1 (+0.03) over the plain empirical target (R16.36 re-run).
- Glass must be an anchor compartment of the target (tissue-only statistics applied to all pixels tint the glass, L1.89).
- Compartments are weighted at their natural prevalence (nuclear share ~6-15%); equal weights over-fit nuclei (L1.88).
- Per-slide compartment anchoring (Cellpose on every slide) adds nothing over whole-tissue GOT once OD is computed
  correctly (R16.36 re-run, L1.93) -> **Cellpose is used once, on the reference slides only.**
- Sharper texture targets agree slightly *less* with other scanners' scans (R16.31), but that is not a biology
  measure. Gated on biology vs the real same-scanner scan (nucleus F1, count, area, nuclear OD), SQ/S210/GT450 preserve
  nuclei *better* than S60 and S360 fails (R16.44, L1.100) -> default texture target **S210**. Design decision (user):
  a sharp output is wanted even if it invents harmless fine detail; biology must not change.

**Virtual microscope**
- Recommended pipeline (per-scanner GOT -> VM) vs Reinhard in Reinhard's worst case (R16.41, PAR, composition mismatch):
  UNI2 **+0.043**, Virchow2 **+0.134** (CIs > 0), H-optimus -0.012 (n.s.). Even vs Reinhard's *best* case (matched
  composition): UNI2 +0.035, Virchow2 +0.098, H-opt -0.023.
- The VM adds on top of batch colour alone: +0.044 (H-opt), +0.018 (UNI2), +0.094 (Virchow2) (R16.41).
- No-glass VM ~= glass-calibrated VM on UNI2/Virchow2 (R16.38c/R16.39).
- The generator gain is genuine (seed control R16.30: shared noise seeds do not inflate results).
- **H-optimus-1 prefers minimal colour manipulation**: every colour remap costs it a little; use `--mode colour` (or
  raw) if H-optimus-type encoders are the target. UNI2/Virchow2-type encoders benefit from the VM.
- Whole slides (R16.39b, 3 PAR cases): median block dE vs Grundium Hamamatsu 10-12 -> **1.7-2.3**, Leica 25-43 ->
  **1.2-3.0**; tiling invariance max |diff| = 0; no seams. Per-slide statistics take 3-10 s without Cellpose.

**Things that did NOT work (don't retry without a new idea)**: library of calibration rotations (R16.18, rotations
are ~identity; the glass advantage is composition-matched moments); MNN tissue anchors (R16.19); batch Macenko
landmarks (R16.20); embedding-stratified moments (R16.21, anchors biased at large n); intensity factorisation
(R16.23); ComBat-like gain prior (R16.25: big small-n gains but not non-inferior at n=24); RBC / eosinophil /
neutrophil cell-type anchors (RBC detector F1 0.07 - a trained cell classifier would be needed); white-point (I0)
correction of the colour itself (R16.39b: not better; I0 is only used to decide what is tissue).

## 3. Pitfalls that produced wrong results before (check these first when something looks off)

1. **OD space**: OD must be computed on *linear* light, -log(clip(srgb_to_linear(x), 1/255, 1)), by the same function
   the map uses. A helper on gamma-encoded values silently invalidated R16.29-R16.38 (L1.91). The package has one
   OD lookup table (`kernels.OD_LUT`) - use it.
2. **Glass is not white on every scanner** (Hamamatsu glass OD-sum ~0.6). Fixed OD thresholds sample blank glass as
   "tissue" and wreck slide statistics. Tissue is split from glass relative to each slide's own glass (Otsu on a
   thumbnail; L1.94). Sanity-check: sampled tissue tiles have mean OD-sum >> 1; visually inspect a montage once per
   scanner type.
3. **Cellpose on H&E needs `invert=True`** (nuclei are dark); Cellpose 3 API (`models.Cellpose(model_type="nuclei")`);
   v4 changed the API - the package pins `cellpose<4`.
4. **Blank renders**: chance-level top-1 (~1/n) means degenerate inputs, not a bad method. Assert rendered tiles are
   not blank/constant after every render step (L1.92).
5. **Thumbnails lie**: never judge colour consistency on vendor low-resolution pyramid levels (JPEG, fills, stripes);
   apply the map at full resolution and downsample in linear light.
6. **Composition confound**: compare arms in a common output space and with matched tissue; per-slide fits change
   with what tissue is on the slide.
7. **Resolution**: the VM was trained at ~0.44 um/px level 0. The package reads level 0 and warns otherwise; it does
   **not resample**. For 40x slides (~0.25 um/px) resample to ~0.44-0.5 um/px first (or add a resampling step before
   `render --mode vm`). Colour mode is resolution-independent.
8. Windows-only quirks seen during development (not relevant on O2): `$env:CUDA_VISIBLE_DEVICES=''` does not hide the
   GPU (use -1); logs written by PowerShell Tee are UTF-16; commands typed into a busy terminal were queued and ran
   later as duplicates that overwrote outputs and starved the GPU - before re-running anything, list running
   processes. On SLURM the equivalent is: check `squeue -u $USER` before resubmitting.

## 4. How to run

Install (see README.md): `git clone https://github.com/nirmallab/vmicroscope && pip install "./vmicroscope[all]"`
(torch CUDA build first on GPU nodes); colour-only CPU installs need no torch: `pip install ./vmicroscope`.
Weights (~67 MB, GitHub release `weights-v0.8.0`, not in git): `vmicroscope download-weights` (to
`~/.cache/vmicroscope/weights` or `$VMICROSCOPE_WEIGHTS`, SHA-256 verified), then `vmicroscope check`. Licence CC BY-NC
4.0. The full experiment log is in `docs/aisn_experiment_log.md` (pre-registrations and results R1-R16.41; local
`E:\` paths in it refer to the original workstation).

```bash
# 1. reference target (GPU, once). >= 30 clean, diverse slides of ONE microscope + stain protocol, covering the organs /
#    tissue types of the study. Exclude every slide you will evaluate on.
vmicroscope target --ref @lists/reference.txt --out maps/reference_target.json
# 2. one map per scanner / batch / site-protocol (>= 30 slides each; same scanner AND same staining batch if possible)
vmicroscope batch --src @lists/scanner_A.txt --target maps/reference_target.json --out maps/scanner_A.json
# 3. render (vm = colour + virtual microscope, GPU; colour = colour only, CPU)
vmicroscope render --map maps/scanner_A.json --input-list lists/scanner_A.txt --output-dir out/scanner_A --mode vm
```

O2/SLURM: `slurm/o2_build_maps.sh`, `slurm/o2_render_vm.sh` (GPU array), `slurm/o2_render_colour.sh` (CPU array);
edit `slurm/o2_env.sh` (conda env, weights path, `NUMBA_CACHE_DIR`). `render --input-list --output-dir` shards over
`$SLURM_ARRAY_TASK_ID/COUNT`, skips finished outputs (resumable), writes atomically, and logs a JSON sidecar per slide
(map, A/b, statistics, timings, versions). Throughput (RTX 3080 workstation): colour kernel ~46 Mpx/s per CPU thread
(2.8x the torch-CPU path; scales with threads); VM ~1.8 s/Mpx on a 9 Mpx region including setup (10 GB GPU, batch 2).
`--batch 0` (default) sizes the generator batch from free GPU memory (~4.5 GB per 768 px tile); do not force large
batches on small GPUs - Windows pages GPU memory silently and runs ~100x slower (seen at batch 4 on 10 GB).

Verified parity of package 0.8.0 with the research CLI v0.8 on the same map/region: colour mode 100.00% identical
pixels (max 1 grey level), VM mode 99.7% identical (max 1 grey level). Clean install without torch: 11 tests pass;
with torch: 12 tests pass.

**How the synthetic target is built** (`maps.reference_target`): per reference slide, 100 random 224 px tissue tiles
(glass-relative sampler) -> Cellpose v3 nuclei (inverted grey, diameter 17 px) -> compartments: nucleus (eroded mask
& tissue), non-nuclear tissue (tissue minus dilated mask), glass (OD-sum <= 0.15), rim excluded -> per-slide OD moments
per compartment (equal slide weights) -> pooled H&E stain plane from tissue OD pixels (top-2 PCA plane, H/E = 1st/99th
percentile angle vectors, H = larger red OD) -> each compartment's mean and covariance projected onto that plane, the
off-plane variance kept isotropically -> target = mixture of fitted nucleus (natural nuclear share w), fitted
non-nuclear (1-w) and empirical glass (weight 0.1). `--empirical` uses plain pooled reference moments instead.

**Map maths**: tissue-weighted OD moments (tissue weight 1, glass down-weighted to 10% of tissue mass); per-scanner
source = equal-slide-weight mixture; A = Ss^-1/2 (Ss^1/2 St Ss^1/2)^1/2 Ss^-1/2, b = mt - A ms; applied to every pixel.
VM anchor source = the target moments (identical for every slide -> composition-free). Colour profile code PLISM S60
(fixed); the **texture target** (`render --texture-target`, the scanner whose 1.8-3.7 um texture and finest band the VM
reproduces) defaults to **S210** and may be S60, SQ, S360 or GT450 (the codes both networks were trained with).
R16.44 (PAR, Cellpose nuclei vs the real same-scanner scan; real-vs-real rescan F1 0.670):

| target | nucleus F1 | fine power | biology gate | top-1 H-opt / UNI2 / Virchow2 |
|---|---|---|---|---|
| S60 | 0.806 | 0.465 | pass | 0.921 / 0.968 / 0.767 |
| SQ | 0.839 | 0.500 | pass | - |
| **S210** | 0.836 | **0.545** | pass | 0.926 / 0.966 / **0.779** |
| S360 | 0.783 | 0.550 | **fail** | 0.911 / 0.960 / 0.769 |
| GT450 | 0.841 | 0.494 | pass | 0.924 / 0.966 / 0.763 |

Every target still keeps only ~half of raw fine-band power, because the finest band comes from the mu network (it
under-renders, R16.42b: GT450 finest-band gain 0.43x S60's). The current VM does **not** restore defocus: rendered
blurred tiles are no sharper than the blurred input (R16.43a); Virchow2 top-1 collapses from ~2 um blur.

**Model-training caveat (known gap):** the generator (`r2_cons_got`, PLISM TMA, 892 locations, 5 target scanners,
30k steps x batch 16, augmentations: crops, rot/flip, texture degradations, random source/target pairs, cross-source
consistency loss) was still improving at 30k steps (training loss 0.135 -> 0.106, ~-0.006 per 10k at the end), had an
early loss blow-up that recovered, and has no validation-loss curve, step ablation or data-scaling study. Its adequacy
rests on external generalisation (SCORPION, PAR) and information preservation, not on demonstrated convergence. If the
FM study depends on the VM, a longer / validated retrain (e.g. 60k steps with held-out-core validation loss and
checkpoints scored on the R16.41 benchmark) is a worthwhile pre-registered first step.

**Sharp retrain attempt (R16.43b/R16.44b, 2026-12-13): failed, not shipped.** A signature-erasing generator
(finest band removed from inputs; absolute fine bands generated; defocus up to 5 um; 100k steps) was sane on held-out
PLISM cores but its flow ODE diverged to NaN on out-of-domain (PAR) tiles: the network has no normalisation layers.
Also found: leaky erase (15-21% of band 0 survives), approximate band inversion, colour anchor trained on the target
scanner but used at S60, no stain augmentation, and validation that never sampled. Lesson L1.101: validate generative
models by *sampling out of domain* (NaN rate, power p95, nucleus F1) during training. A v2 with these fixes is in
progress; until it passes, use the production model above.

Fallbacks: a target-only map (no scanner statistics) fits each slide on its own and warns (composition leaks); paired
calibration: `vmicroscope calibrate --src a_new --ref a_ref --out map.json` (same glass, any 90-degree rotation/flip).

## 5. Next study: foundation model with vs without the virtual microscope

Goal: does pretraining on harmonised data give a more scanner-robust FM without losing biological information?
Follow the project's working style: **pre-register each experiment** (arms, metrics, decision rule) in a log before
running, report failures honestly, change one thing at a time, run GPU jobs one at a time per GPU.

**Arms** (identical slides, tile coordinates, sampling order, augmentations, model, compute budget and seeds):
- A. raw tiles (+ the standard SSL augmentations, incl. colour jitter as in the base recipe) - baseline;
- B. colour-only: per-scanner GOT to the synthetic target (`--mode colour`);
- C. per-scanner GOT + virtual microscope (`--mode vm`);
- optional D. raw + strong stain augmentation (HED jitter / RandStainNA) - the standard alternative to harmonisation;
- optional E. per-slide Reinhard - the common practice, expected to fail the composition test.
Keep colour augmentation identical across A-C (or run a 2x factorial augmentation x harmonisation) - otherwise the
comparison is confounded. Use >= 2 seeds per arm if affordable; report seed spread.

**Data hygiene**: reference-target slides and map-building slides may be training slides, but **never evaluation
slides**; hold out whole patients/cases; evaluation scanners should include at least one scanner never seen in
pretraining (leave-one-scanner-out). Build maps per scanner *and* staining batch/site when known. Do not evaluate the
VM on PLISM (its training data). Check the resolution of every source (Pitfall 7).

**Inference-time protocol**: evaluate each FM on (i) inputs preprocessed the same way as its training data and
(ii) raw inputs - this separates "the FM learned invariance" from "the preprocessing provides it at test time".

**Metrics** (case-level bootstrap 95% CIs; pre-registered decision rules, e.g. "C - A CI > 0 on >= 2 of 3 tasks"):
1. Scanner robustness: same-tile cross-scanner top-1 on PAR / SCORPION (registered tiles); scanner-ID linear probe
   accuracy on embeddings (lower = more invariant); embedding distance between scanners for matched tiles.
2. Composition stress test (R16.40 design): results must not depend on what other tissue is on the slide.
3. Biology preserved: downstream linear probes / few-shot (tissue type, tumour vs normal, grading), and any spatial
   transcriptomics / molecular-fidelity probes of the parent project - harmonisation must not reduce them
   (non-inferiority margin pre-registered, e.g. -0.01 AUC).
4. Out-of-distribution generalisation: train probes on scanner X, test on scanner Y (the headline number).
5. Optional: frozen public encoders (H-optimus-1, UNI2-h, Virchow2) evaluated on raw vs harmonised inputs as a cheap
   preview (already done in R16.38-R16.41; reuse as priors).

**Practical**: render once and tile from rendered slides (simplest, exact), or apply the colour map on the fly
(`kernels.apply_affine` is ~40 Mpx/s/thread) and the VM offline. If the VM is applied to tiles instead of whole slides,
give each tile >= 128 px of context (halo) and crop, or seams appear. Storage: zlib BigTIFF ~= source size; jpeg is
lossy (avoid for the comparison unless the raw arm is also re-encoded the same way).

**Expected priors** (from frozen-encoder work): harmonisation helps texture-sensitive encoders (Virchow2-like) most,
UNI2-like moderately, and H-optimus-like least or slightly negatively; per-slide methods will look better than they
are on same-slide benchmarks. A null result for FM pretraining is plausible because SSL colour augmentation already
buys some invariance - design the study so a null is informative (power, CIs, non-inferiority on biology).

## 6. Provenance (original workstation)

Experiment log: `docs/aisn_experiment_log.md` in this repo (original: `E:\ST_HE_v2\analysis\reports\`), R16.18-R16.41,
lessons L1.77-L1.99. The research scripts named below live in the private ST_HE_comparision workspace (not in this
repo; they depend on local caches): `scripts/82_fitted_target.py` (target), `83_wsi_cac.py` (whole-slide tests),
`84_par_fit_vm.py` (VM vs Reinhard),
`85_composition_stress.py` (stress test + R16.41), `51_vmr_cli.py` (CLI v0.8 = the package's reference behaviour),
`86_vmicroscope_parity.py` (package vs CLI parity). Package version 0.8.0 reproduces CLI v0.8 (colour path exact to the
closed-form sRGB encode; tests in `tests/`).
