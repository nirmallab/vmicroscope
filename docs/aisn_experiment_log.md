# AISN build: experiment log (successes, failures, lessons)

Project: acquisition‑innovation split generative normalization (AISN). Design: `reports/generative_normalization_design_v2.md`.

**Purpose (user request, 2026‑12‑07):** "keep track of success and failures so that we can learn from mistakes and try to
improve without repeating it."

**How this log works**
- Every run gets one entry: hypothesis, exactly what was run (script + args + data), result numbers, verdict
  (SUCCESS / FAILURE / PARTIAL / INVALID‑RUN), the lesson, and a "do not repeat" line if applicable.
- Entries are append‑only. A later finding that changes an earlier conclusion is added as a new entry that points to the old one.
- The **Lessons register** (below) is the condensed, deduplicated list that must be read before planning any new run.
- Bugs and invalid runs are logged too, so the same mistake is not made twice.

---

## Lessons register (read before every new experiment)

### Carried over from earlier normalization work in this project (before AISN)

| # | Lesson | Evidence |
|---|---|---|
| L0.1 | Global colour maps (Reinhard, Macenko, Vahadane, CSN quantile maps) cannot fix nuclei and stroma together: on some stains the two differ by only ~3° of hue, so one global map moves both. Colour must be compartment‑ or density‑aware. | colour check, deviations 2026‑11‑18 10:20 |
| L0.2 | Global texture statistics (radial power spectrum, wavelet sub‑band variance, Gaussian PSF, full Fourier amplitude) explain at most 28% of the residual cross‑scanner embedding gap after Reinhard. **Do not build another global‑spectrum normalizer.** | PLISM oracle attribution, deviations 2026‑11‑17 20:03 |
| L0.3 | Methods that raise cross‑scanner embedding agreement (CSN, DSC + scanner projection, spectrum, TTA) can still lower 15‑NN Jaccard vs raw and STHELAR RNA‑probe F1. **Always score biology (STHELAR frozen probes, Jaccard) next to any harmonization metric.** | DSC/CSN verdicts, deviations 2026‑11‑18 00:00 and 21:05 |
| L0.4 | Reinhard to the reference is roughly non‑inferior on STHELAR cell typing (ΔF1 −0.001/−0.008/+0.012). It is the baseline to beat, not raw. | deviations 2026‑11‑18 00:00 |
| L0.5 | PLISM: AT2 is mis‑registered ~12.6 px (median) in Owkin's tiles; other scanners 0.7–1.0 px. Any pixel‑aligned loss or cross‑spectrum involving AT2 is invalid without re‑registration. | deviations 2026‑11‑17 20:03 |
| L0.6 | The PLISM test stains MY/GIV/KRH/LM/LMH/KR/GVH and the PLISM test cores have been used for testing before; design choices must be made on design cores only, and a new final test should use untouched stains where possible. | deviations 2026‑11‑18 00:00 |
| L0.7 | Embedding drift is detectable even when cell‑type readout is unchanged; embedding similarity is not evidence of preserved biology. Not a training loss. | main study H2/detectability |
| L0.8 | Blur is the dominant harm (−10.4 macro‑F1 at moderate). Matching sharp slides *down* to a blurrier common passband is harmful. | main study H1; cross‑review |
| L0.9 | A pre‑specified noise estimator returned 0 on saturated tiles (log2 −inf). Guard estimators against clipped/saturated regions. | deviations 2026‑11‑17 20:03 |

### Learned during the AISN build

| # | Lesson | Evidence |
|---|---|---|
| L1.1 | Check data properties (clipping prevalence, ranges) before fixing numeric thresholds in a pre‑registration. PLISM tiles have a median 0.6–8.8% clipped pixels per scanner. | R0.1 |
| L1.2 | Test estimators on the reported quantity at its decision scale (absolute innovation fraction near 0.05). The three‑cornered hat has ≈ +0.01 upward bias at low fractions. | R0.1 |
| L1.3 | Size windows and margins from measured offsets; run a smoke test and inspect clip counts first. | R0.2 |
| L1.4 | Cross‑scanner differences at ≥ 3.7 µm are deterministic (innovation ≤ 4%). Generative capacity belongs at 0.9–3.7 µm only. | R0.4 |
| L1.5 | Three‑cornered hat: only the registration‑reference scanner's estimate is robust to registration error. Use reference rotation. | R0.4 |
| L1.6 | Tight CIs and good internal consistency do not mean unbiased. Keep pre‑registered sensitivity controls. | R0.4 |
| L0.5′ | Correction to L0.5: P (11.7 px) and GT450 (6.5 px) are also offset in Owkin tiles, not only AT2. | R0.4 |
| L1.7 | Fix held‑out scanners before the first training run. | R1.0 / A1.1 |
| L1.8 | Measure guarantee‑relevant properties (receptive radius → halo) on a non‑degenerate network; identity initialisation hides them. | R1.1 |
| L1.9 | Checkpoints hold tensors and primitives only; test save → load in the smoke run. | R2.1 |
| L1.10 | Estimate each scanner's innovation in its own registration frame; no pixel‑accurate alignment needed (unlocks AT2 statistics). | R0.6 |
| L1.11 | A target‑conditioned predictor trained on a few scanners overfits source renderings; held‑out sources are the real test. | R1.2 |
| L1.13 | Global tone and colour are slide‑level and cannot be inferred from a crop; supply slide statistics as conditioning. | R1.4 |
| L1.14 | Augment the conditioning consistently with the image, or augmentation just removes information. | R1.4 |
| L1.15 | Slide‑level conditioning plus source augmentation → μ generalises to unseen scanners in all bands. | R1.6 |
| L1.16 | Always report per‑scanner results; medians hide a scanner moving the wrong way. | R1.6 |
| L1.17 | Cap generative budgets with an identified quantity (three‑cornered hat), not the model's residual fit (which wanted 1.5–3.6× too much). | R2.2 |
| L1.18 | A fixed innovation budget assumes μ removed the source's fine‑band excess; check per scanner before adding ρ (GT450 overshoot). | R2.2 |
| L1.20 | User visual review caught flaws the metrics missed; always include per‑compartment colour vs the real reference and edge sharpness vs the target. | R3.2 |
| L1.21 | **Repeat mistake:** register PLISM tiles per tile before ANY cross‑scanner pixel comparison. | R3.2 |
| L1.22 | Matching total fine‑band power with random‑phase noise ≠ crispness; μ must match the target's identified signal power. | R3.2 |
| L1.23 | Caches that skip existing outputs must key file names on every output‑changing input (model tag, target). | R3.3 |
| L1.24 | Over‑smoothing = a blur perturbation, the #1 harm. Crispness vs the target is a safety gate before any FM test. | R3.4 |
| L1.25 | Generated innovation (α > 0) can hurt FMs (Virchow2 −9 F1). Default α = 0 for analysis. | R3.4 |
| L1.26 | Repeat of L0.3/L0.4: harmonisation gains ≠ biological non‑inferiority; Reinhard still the STHELAR baseline. | R3.4 |
| L1.27 | A power‑matching term on a deterministic predictor invents misplaced fine detail; crispness must come from better edge/phase estimation. | R1.8 |
| L1.28 | One change per pre‑registered model, otherwise no attribution. | R1.8 |
| L1.29 | Launch only from the build terminal (it holds `$py`); confirm PID or first log line before waiting. | R1.9 |
| L1.30 | Richer conditioning fixes the targeted defect but overfits with 4 training scanners; scanner diversity is the bottleneck. | R1.10 |

### Backlog (planned next iterations, in priority order; each needs its own pre‑registration)

1. **A1.4:** μ conditioned additionally on image‑only slide fine‑band statistics (B3–B5 power per channel), to remove unseen scanners' fine‑band excess (GT450 overshoot, R2.2).
2. **Colour code c:** train μ across PLISM stains (design cores of GMH, MY, GIV, KRH, LM) with a target‑stain code. This makes colour controllable separately from scanner texture; evaluate on the fresh stains LMH/KR/GVH (A3.1 deferred them).
3. **AT2 as target (the user's reference):**
   - AT2's innovation is now identified (R0.6), so G1 can render AT2 texture.
   - μ needs pixel pairs with AT2: use rotation‑frame registration (AT2 as frame), drop clipped windows, or re‑register from PLISM WSI originals.
4. **Structure audits (design §7.3):** paired per‑cell chromatin features vs the real reference scan of the same glass; structure detectors on ρ.
5. **SCORPION held‑out scanners;** shifted‑grid test on several real slides; full OME‑TIFF write benchmark.
6. **R6 — final test: train a foundation model from scratch on normalised vs raw images** (user proposal, 2026‑12‑07; draft pre‑registration below). Prerequisite: a μ that passes G3 (STHELAR biology) in R5.x.
7. **Virtual microscope (user framing, 2026‑12‑07): "the microscope is trained to have specific characteristics and any image that is fed through is recreated with those characteristics … a completely synthetic characteristic or a learned representation of a microscope, say Olympus VS200."** Planned as μ_v7 / G1_v2, after the μ_v6 result.
   - **Replace the scanner ID embedding** with an explicit, continuous microscope descriptor $\theta$ (one per microscope):
     - colour/tone response: per‑channel quantile curves + a 3×3 colour matrix;
     - MTF: band power per à‑trous band;
     - acquisition innovation spectrum: band variance and colour covariance, i.e. what step 0b identifies;
     - optionally a small learned residual style vector.
   - **Rendering:**
     1. "Develop" the input: estimate the source's $\theta_s$ from its own slide statistics (as the slide quantiles already do).
     2. Apply the constrained operator (μ_v6: pointwise colour + band gains toward the MTF in $\theta_t$).
     3. Add innovation texture with G1 driven by $\theta_t$'s innovation spectrum.
   - **Learned microscope (e.g. Olympus VS200):** every part of $\theta$ is a distributional statistic. It can therefore be estimated from a handful of *unpaired* slides from that scanner, with no paired data and no retraining; paired data is only needed to train the operator.
   - **Synthetic microscope:** $\theta$ is set by hand (e.g. a chosen MTF and a reference colour), within the range spanned by the training scanners.
   - **Validation (pre‑register later):** leave‑one‑scanner‑out *as target*.
     - Estimate $\theta$ for the held‑out scanner from unpaired slides only, render other scanners into it, and compare with its real scans of the same glass (PLISM, SCORPION).
     - Gates: per‑band power and colour within the scanner‑to‑itself repeatability; tissue structure unchanged vs the input.
   - **Physical limit (state in every result):** rendering into a *sharper* microscope than the source cannot recover lost detail. The gains are capped, and the extra texture comes from G1 with random phase, so it is statistically right but not real biological detail. Rendering into a *softer* microscope is exact up to noise.
8. **User direction (2026‑12‑07): "it is not just sharpness … these microscopes images are different even when imaging the same slide … we kind of need to invent or learn that profile … generative modelling as we rebuild the image from scratch. we should also keep the images sharp and HD."** This supersedes items 3/7's assumption that μ + Gaussian G1 can carry the microscope profile.
   - **Evidence supporting it:**
     - Step 0b: 26–61% of B5 power differs between two scanners imaging the same glass, and is not predictable from the other scan.
     - Every MSE‑trained μ (v1–v5) blurred, because the conditional mean averages this unpredictable texture away.
     - μ_v6 avoids blur only by keeping the *source's* texture.
     - G1 is Gaussian with second‑order statistics only, so it cannot render a profile richer than a texture spectrum.
   - **Plan, μ‑free "virtual microscope renderer" (VMR):**
     - **Model:** a conditional generative model $x_t \sim p(x \mid x_s, \theta_t)$ (rectified flow / conditional diffusion).
       - Fully convolutional, full resolution 0.44 µm/px, no global attention.
       - Trained on same‑glass registered pairs (PLISM 6 scanners; SCORPION as an external test).
     - **Sharpness:** samples come from the distribution, not its mean, so they are sharp by construction.
     - **Fidelity anchor:**
       - Bands where the cross‑scanner innovation ≤ 6% (B1–B3: structure, layout) are constrained to the conditional mean.
       - Generative freedom is limited to the identified innovation budget per band and scanner (the step‑0b numbers become the *budget*, not just a cap).
     - **WSI:** the same coordinate‑hashed noise and halo lattice already built and tested in step 4.
     - **Few‑step inference:** rectified flow plus distillation.
   - **Faithfulness criterion (measurable, because the data are paired):** the distance from the generated image to the *real* target scan must be no larger than the distance between two real scans of the target microscope, i.e. the innovation floor. This must hold in every band, for nuclear morphology, and for retrieval.

#### R6 (draft pre‑registration; finalise before any training)

**Question.** Does AISN preprocessing let a newly trained foundation model learn biology without scanner shortcuts?

- Normalised images look like a domain shift to existing frozen encoders, because they were trained on raw scans. Training from scratch removes that confound.
- Expected result: the AISN‑trained model encodes less scanner information, with downstream accuracy unchanged or better.

**Arms.** Identical architecture, data, schedule and seeds in every arm. Only the preprocessing differs.

| Arm | Preprocessing |
|---|---|
| A | raw mixed‑source tiles, standard SSL augmentation |
| B | raw + strong colour/blur/JPEG augmentation (the current practice; the real competitor) |
| C | Reinhard to the reference |
| D | AISN μ (α = 0) to the reference |
| E (optional) | AISN μ + G1 (α = 1) |

**Model.**
- ViT‑S/16, DINOv2‑style SSL, ~1M tiles at 0.5 µm/px.
- Mix of sources: TCGA multi‑site, PLISM design cores, SCORPION training samples, project WSIs.
- 2 seeds per arm.
- About 2–4 days per arm on the RTX 3080. Reduce to ViT‑Ti or fewer tiles if the budget forces it, recording the reduction here before training.

**Splits (no leakage).**
- Hold out scanners that neither AISN nor the SSL model saw (e.g. SCORPION DP200 / UFS B300; PLISM AT2 if not the target).
- Hold out all PLISM/SCORPION locations used for scanner probes.
- The AISN training data must not include the evaluation scanners.

**Endpoints.**

| # | Measurement | Notes |
|---|---|---|
| 1 | **Scanner information** | linear *and* MLP probe accuracy for scanner ID on frozen embeddings (balanced, chance‑corrected), on same‑glass PLISM/SCORPION held‑out locations. Also same‑patch cross‑scanner retrieval (top‑1/top‑10) and the same‑scanner k‑NN share, as in R3.4. |
| 2 | **Tissue‑level task** | tissue/tumour classification (e.g. a CRC/BRACS‑type public set) on held‑out sites/scanners |
| 3 | **Cell‑level task** | cell phenotyping (STHELAR / PanNuke‑type) |
| 4 | **Molecular task** | RNA probe on STHELAR, gene expression on HEST‑1k, measured transcripts as ground truth |
| 5 | **Shortcut stress test** | a training subset where scanner is deliberately correlated with label; test with the correlation reversed |

**Decision rule.** The pass criteria are all relative to arm B, because augmentation is what people already do.

- **D passes if all of the following hold:**
  1. Scanner‑probe accuracy is lower than B's (bootstrap CI upper < 0 on the difference), with both linear and MLP probes.
  2. Endpoints 2–4 are non‑inferior to B (Δ CI lower > −0.01 in macro‑F1 / Pearson r).
  3. On endpoint 5, D's reversed‑correlation accuracy is higher than B's.
- **D fails if any of the following hold:**
  - scanner information drops but endpoints 2–4 drop too (biology removed along with scanner);
  - scanner information is unchanged.
- **If D does no better than B:** augmentation alone is sufficient, and the publication claim must be limited to frozen‑encoder use.

**Known risks.**
- A small SSL model may be undertrained, compressing differences between arms; use the 2 seeds to estimate noise.
- Scanner information that is not linearly decodable can still be present; hence the MLP probe and retrieval.
- Tile‑level tasks are insensitive to texture; the cell‑level and molecular endpoints carry the claim.

---

## Data housekeeping (2026‑12‑10; E: was full)

**Moved (not deleted)** to `C:\ST_HE_v2_overflow\` with the same relative paths:
- `external/wilds` (Camelyon17‑WILDS backup, 10.9 GB);
- `cache/par` (R11d, superseded by R11e);
- `cache/mitos` and `external/mitos_atypia14` (R11b/c finished).

**Deleted with user approval** ("1a, 1b, 1c, 1d, 2"; ≈ 200 GB). Results are logged and everything is regenerable from code:
- SCORPION and STHELAR crops of failed or superseded arms (r2bridge, r2gan, r2aflow, r2naf, hmA/B/C, mu_v5, mu_v5c, got0, blot, vmrR_v1, AISN mu_v3/v4/v4a, vmr_v1b);
- `cache/plism/aisn_eval`;
- PAR R11e `halo_raw` and `crops_*` (features kept);
- the earlier normalisation‑study caches `cache/plism/statnorm`, `dsc`, `dsc_refAT2` and `oracle_crops_*`.

**Kept:**
- embeddings and main‑study crops and WSIs;
- PLISM source h5 files;
- raw / Reinhard / GOT / r2cons / r2cons_got / mu_v5_loP / hmD / hmE crops;
- `crops_aisnmu_vmrR_v1_S60` (the μ finest band for STHELAR re‑renders);
- all checkpoints.

**Correction (2026‑12‑10, user: "lets not move things to C- keep it here").**
- The overflow move to C: was stopped, and the moved data were moved back to E: (`C:\aspera\move_back.ps1`).
- Then, at the user's request, two further sets were deleted:
  - **Camelyon17‑WILDS** ("we can delete Camelyon17 as we are not using it now");
  - **MITOS‑ATYPIA‑14 raw data and `cache/mitos`** ("perhaps MITOS too as it did not show any difference").
- The MITOS result tables (`fig_aisn/r11b*`, `r11c*`) are kept.
- `cache/par` (R11d) is back on E:.

## Run entries

### R0.0 — 2026‑12‑07 — Step 0 pre‑registration (written before any PLISM innovation estimate was computed)

**Question.** Is there a stochastic per‑scanner acquisition innovation that a deterministic normalizer cannot reproduce, of
non‑trivial size in the fine bands, and can it be identified from PLISM same‑glass scans without repeat scans?

**Data.** PLISM GMH, Owkin registered tiles (224 px, ~0.46 µm/px), cached `cache/plism/crops_GMH_raw.npy` (7 scanners ×
2,000 locations). **Design cores only** (`cache/plism/splits.parquet`, split == "design"); test cores untouched (L0.6).
Locations with > 2% saturated pixels (any channel ≥ 254) in any scanner are excluded (L0.9).

**Method** (`src/molecular_fidelity/normalize/innovation.py`, `scripts/30_aisn_step0_innovation.py`):
- Per‑scanner, per‑channel quantile LUT to S60 (design pixels), then sRGB → linear.
- Registration to S60: `skimage` phase correlation on green channel, upsample 20. Alignment = integer crop (192 px window, origin 16) plus a Fourier phase ramp for the fraction, with no interpolation.
- Spectra: mean‑removed Tukey(0.5) windows, rfft2, summed per (radius, angle) sector cell per core and per H‑OD tertile stratum.
- Three‑cornered hat per cell, using the median over all helper pairs (15 per scanner).
- Bands (radius in 192‑FFT units → period at 0.46 µm/px):

  | Band | Radius | Period |
  |---|---|---|
  | B1 | [3, 6) | 15–29 µm |
  | B2 | [6, 12) | 7.4–15 µm |
  | B3 | [12, 24) | 3.7–7.4 µm |
  | B4 | [24, 48) | 1.8–3.7 µm |
  | B5 | [48, 96] | 0.92–1.8 µm |

- Innovation fraction $f_i(b)=\sum N_i/\sum S_{ii}$ over the cells of band b, averaged over RGB channels.
- Bootstrap: B = 300 over design cores.

**Variants** (controls). These were computed and reported regardless of outcome:

| Variant | Description |
|---|---|
| V1 main | linearised, registered |
| V2 | no linearisation |
| V3a/b/c | V1 + deliberate registration error of 0.25 / 0.5 / 1.0 px, random direction, on all non‑S60 scanners |
| V4 | no registration (Owkin alignment only) |
| V5 | 96‑px quadrant windows, each registered separately (local warp control) |
| V6 | V1 with AT2 excluded as a helper |

**Pre‑specified criteria.**
- **(a) Triplet consistency:** in B4 and B5, the median over scanners of the relative IQR of the 15 pair estimates of band signal power must be < 0.25.
- **(b) Registration sensitivity:** in B5, $f_i$ under V3a (0.25 px) rises by < 20% relative to V1 for ≥ 4 of the 6 non‑AT2 scanners. Otherwise innovation estimates at chromatin scale are registration‑limited, and AT2's are void in any case (L0.5).
- **(c) Non‑trivial innovation:** in B4 and B5, $f_i$ has a bootstrap 95% CI lower bound > 0.05 for ≥ 3 of the 6 non‑AT2 scanners.

**Decision rule.**

| Criteria met | Decision |
|---|---|
| (a), (b) and (c) | proceed with the generative innovation component (G1) as designed |
| (a) and (b) but not (c) | texture differences are mostly deterministic: prioritise $\mu$ (target‑conditioned predictor); the generator becomes minor |
| (a) or (b) fails | estimates are not trustworthy; fix the estimation (e.g. re‑register from WSI originals, finer local registration) before any model training |

**Known limitation stated in advance.** Owkin tiles were resampled into the S60 frame. Resampling low‑passes the non‑S60 scanners, which can deflate their fine‑band signal and innovation alike. This is not separable here; it is noted for interpretation.

### R0.1 — 2026‑12‑07 — Unit tests and smoke run: INVALID‑RUN (pre‑registration flaw); amendment A0.1 before any result

- **Unit tests** (`tests/test_aisn_innovation.py`): pass.
  - Phase‑ramp alignment recovers a (3.3, −5.7) px shift to within 0.05 px.
  - On 5 synthetic scanners the three‑cornered hat recovers the finest‑band innovation fraction within 0.002 when the true fraction is 0.22–0.46.
  - When the true fraction is 0.012, the estimate is 0.022 (**+0.01 absolute upward bias at low fractions**).
  - First version of the test **failed** because it checked relative error on a tiny quantity (1.77× at f = 0.012). The fix tests the reported quantity (the fraction) in absolute terms.
- **Smoke run** (36 locations): crashed, because the pre‑registered saturation filter (> 2% of pixels ≥ 254 in any scanner) removed every location.
  - Check on 205 design locations: the median per‑tile share of clipped pixels (≥ 254) is AT2 5.1%, GT450 8.8%, P 0.6%, S210 7.5%, S360 3.4%, S60 2.4%, SQ 4.0%.
  - 97.6% of locations exceed 2% in at least one scanner. Clipping is everywhere: bright lumen, pale cytoplasm and glass.
- **Amendment A0.1** (made before any innovation estimate was seen):
  - The saturation threshold is raised to 15% (excludes only extreme tiles).
  - New sensitivity variant **V7**: V1 restricted to locations whose maximum clipped share over scanners is ≤ 5%.
  - Interpretation: clipping is a scanner nonlinearity. Scanners that clip more (GT450, S210) may show inflated innovation, and V7 bounds this.
- **Lesson L1.1:** check data properties (clipping prevalence, value ranges) *before* fixing numeric thresholds in a pre‑registration. Clipping in PLISM is pervasive, not exceptional.
- **Lesson L1.2:** unit tests of estimators must test the reported quantity at its decision‑relevant scale (absolute fraction near the 0.05 threshold), not relative error on small quantities.

### R0.2 — 2026‑12‑07 — Step 0 smoke (36 locations, 6 cores; numbers NOT used): PARTIAL — one bug fixed, two observations

- **Pipeline:** runs end to end in about 1 min on the smoke subset. Bootstrap diagnostics were restricted to the point estimate to make the run tractable.
- **Bug (fixed): control V5 was invalid.**
  - The quadrant windows had an 8‑px margin and were registered without the global pre‑shift.
  - In Owkin's tiles the median global offset to S60 is AT2 8.9, **P 10.8**, **GT450 4.4**, S210 0.8, S360 0.7 and SQ 1.2 px (smoke estimate).
  - As a result, 140 non‑AT2 quadrant shifts were clipped.
  - Fix: 14‑px margins, with the local residual registered on the globally pre‑shifted quadrant.
- **Observation 1 (to check on full data):**
  - P and GT450 are offset by several pixels, not only AT2.
  - L0.5 (from the earlier statnorm residual analysis) said 0.7–1.0 px for non‑AT2 scanners. That figure may have measured *residual* misregistration after their own alignment, or a different statistic.
  - Do not assume any PLISM scanner is pixel‑aligned; always register.
- **Observation 2 (to check on full data):** in the finest band (B5, period 0.9–1.8 µm), a deliberate 0.25 px registration error raised the innovation fraction by about 20% for most scanners. Criterion (b) may fail.
  - Expected physics: 0.25 px at a 2‑px period is a 45° phase error.
  - So at chromatin scale the three‑cornered hat is limited by registration precision.
- **Lesson L1.3:** controls that rely on margins or windows must be sized from the measured offsets, not from assumed ones. Always run a smoke test and inspect the clip counts before the full run.

### R0.3 — 2026‑12‑07 — Network‑level unit tests (`tests/test_aisn_models.py`): SUCCESS

- `CondUNet` (no normalization layers, stride‑2 convs) gives identical output (atol 1e‑5) on a full 256² image and on a tile whose origin lies on the stride lattice, read with a halo of the empirical receptive radius rounded up to the lattice. This establishes grid invariance at the network level.
- `hash_noise` (SplitMix‑style counter hash of slide, level, channel and global y/x, then Box–Muller) returns bit‑identical values for overlapping requests. Its mean is ≈ 0 and SD ≈ 1, and different slides are uncorrelated.
- G1 samples drawn with two independent noise fields are uncorrelated (|r| < 0.05): random phase by construction.
- **Environment note (for reproducibility):**
  - The agent's shell tool and `cmd.exe` are not on PATH in this session, so `workflow/launch.ps1` cannot be used.
  - Long jobs are started with `Start-Process … -RedirectStandardOutput logs\<name>.out.log -WindowStyle Hidden` from the app terminal.
  - `Out-File` buffers its output, so use the `Start-Process` logs to monitor progress.

### R1.0 — 2026‑12‑07 — Step 1 pre‑registration (before any μ training)

**Question.** Does a deterministic, target‑conditioned predictor μ learn the deterministic part of the scanner transfer? Does it then undershoot the target's fine‑band power, as the regression‑to‑the‑mean argument predicts?

**Setup** (`scripts/31_aisn_step1_mu.py`):
- **Data:** PLISM GMH design cores, non‑AT2 scanners (6), all 30 ordered (source, target) pairs, aligned into the S60 frame by band‑limited Fourier shift using the step‑0 shifts (central 192 px).
- **Split:** validation = 20% of design cores (seeded); test cores untouched.
- **Model:** `CondUNet` (base 32, mult 1/2/4; target‑scanner embedding via FiLM).
- **Training:** 128‑px crops, rot/flip augmentation, 6,000 steps, batch 16, AdamW 2e‑4 cosine, fp16 autocast.
- **Loss:** squared error per FFT bin, weighted by 1/(target innovation power in that band) from step 0 V1.

**Criteria** (median over validation tiles and all 30 pairs):
- **(i) μ learns:** μ's whitened error is below that of identity and of a per‑channel colour‑match baseline in every band B1–B5.
- **(ii) Deterministic undershoot:** in B5, the power ratio P(μ)/P(x_r) is below 1 − 0.5·$\bar f$, where $\bar f$ is the median step‑0 B5 innovation fraction over target scanners. In words, μ lacks at least half of the identified innovation power.

**Decision rule.**

| Outcome | Interpretation and next step |
|---|---|
| (i) and (ii) | proceed to G1 (step 2) |
| (i) without (ii) | μ already reproduces the fine‑band power; the generator is less necessary |
| (i) fails | fix μ before anything else |

**Amendment A1.1 (before any full training; only a smoke run had been started):**
- Training scanners: S210, S360, S60, SQ.
- **GT450 and P are held out** as unseen *source* scanners, as in the earlier PLISM plans, so that step 3 can test generalisation.
- Evaluation is reported separately for seen and held‑out sources.
- Criteria (i) and (ii) are evaluated on **held‑out sources** (the stricter case) and reported for seen sources as well.
- Step 2 is changed the same way.
- **Lesson L1.7:** decide held‑out scanners before the first training run, not at test time.

### R1.1 — 2026‑12‑07 — Step 1 smoke runs (numbers NOT used): PARTIAL — one bug fixed

- The pipeline runs (aligned‑tile cache built: 892 × 6 × 192² × 3, float16), with training, evaluation and the seen/held‑out split.
- **Bug (fixed):** `receptive_radius` reported 0 px. The zero‑initialised output convolution (identity at init) blocks input gradients, so the measurement was blind. It now measures on a randomly perturbed copy, giving **34 px** for `CondUNet(base 32, mult 1/2/4)`. The halo for WSI inference is therefore ≥ 36 px (rounded up to stride 4).
- **Lesson L1.8:** properties used for guarantees (receptive radius → halo) must be measured on a non‑degenerate network. Identity initialisation makes many probes return trivial answers.

### R2.1 — 2026‑12‑07 — Step 2 smoke (numbers NOT used): PARTIAL — one bug fixed

- **Bug (fixed):** `torch.load` failed (PyTorch ≥ 2.6 `weights_only` default) because numpy arrays were stored in the checkpoint. They are now stored as tensors.
- **Lesson L1.9:** store only tensors and primitives in checkpoints, and test the save → load round trip in the smoke run.
- The pipeline runs end to end: G1 NLL training, calibration cap, evaluation.

### R1.2 — 2026‑12‑07 — Step 1 μ_v1: FAILURE of criterion (i) on held‑out sources → fix μ (per rule)

**Run.** `scripts/31_aisn_step1_mu.py` (tag `mu_v1`), 6,000 steps in 134 s, peak 0.66 GB. Generation budget = rotated innovation (R0.6). Outputs `presentation/fig_aisn/step1_mu_v1_*`.

**Results** (median over validation tiles and pairs; err = band error / target innovation power):

| Band | Seen: colour‑match | Seen: identity | Seen: μ | Held‑out: colour‑match | Held‑out: identity | Held‑out: μ |
|---|---|---|---|---|---|---|
| err B1 | 24.8 | 8.7 | **3.5** | 36.5 | 38.2 | 50.6 |
| err B2 | 11.5 | 6.1 | **2.6** | 14.9 | 15.6 | 23.7 |
| err B3 | 3.9 | 3.2 | **1.8** | 5.1 | 5.7 | 7.5 |
| err B4 | 2.7 | 2.6 | **1.8** | 3.6 | 3.8 | 4.1 |
| err B5 | 2.2 | 2.3 | **1.5** | 3.5 | 2.9 | **2.1** |
| P(·)/P(x_r) B5 | 0.93 | 1.00 | 0.54 | 1.31 | 0.94 | 0.38 |

**Verdict:**
- **(i) FAILS on held‑out sources** (the pre‑registered primary case): μ is worse than identity and colour match in B1–B4. It passes on seen sources.
- **(ii) PASSES:** B5 power ratio 0.54 on seen sources and 0.38 on held‑out, both < 0.85 (= 1 − 0.5 × median target f_B5 ≈ 0.30). The deterministic predictor undershoots the target's fine‑band power, as predicted (it also attenuates more than the innovation alone).

**Diagnosis.**
- With only 4 training scanners, μ learned source‑specific transforms.
- The held‑out scanners have a very different tone/contrast in linear intensity: identity power ratio ≈ 0.65 in B1–B4, i.e. about 35% lower contrast than the targets.
- μ responds to them with even lower contrast (0.45–0.58). It has not learned to map an arbitrary rendering onto the target.

**Lessons**
- **L1.11:** a target‑conditioned predictor trained on a few scanners does not generalise to unseen source renderings. Evaluate held‑out sources from the first run (done here thanks to A1.1), and train for source invariance explicitly.
- **L1.12:** "better than identity on seen scanners" is easy and uninformative. The held‑out comparison is the real test.

### R1.3 — 2026‑12‑07 — Amendment A1.2 pre‑registration: μ_v2 with source‑side domain randomisation (before running)

**Change** (`31_aisn_step1_mu.py --aug`, tag `mu_v2`): each training *source* crop (never the target) gets random, physically plausible rendering perturbations:
- per‑channel gain ×[0.7, 1.3] in linear space;
- gamma [0.7, 1.4];
- stain optical‑density scale ×[0.8, 1.25];
- Gaussian blur σ ∈ [0, 0.8] px or unsharp masking (amount 0–0.6), 50/50;
- Gaussian noise σ ∈ [0, 0.01].

Everything else is unchanged.

**Criteria:** same (i) and (ii) as R1.0, primary on held‑out sources, plus a per‑scanner breakdown (GT450, P).

**Rule:**
- **(i) passes on held‑out:** proceed to step 2.
- **(i) still fails:** next candidate is slide‑level tone pre‑alignment (distribution stats computed on cores disjoint from the evaluated ones), logged as A1.3.

### R1.4 — 2026‑12‑07 — μ_v2 (A1.2 augmentation): FAILURE of (i) on held‑out; partial improvement

**Run.** `31_aisn_step1_mu.py --aug --tag mu_v2`, 205 s.

**Held‑out sources, err:**

| Band | Colour‑match | Identity | μ_v1 | μ_v2 |
|---|---|---|---|---|
| B1 | 36.5 | 38.2 | 50.6 | 47.7 |
| B2 | 14.9 | 15.6 | 23.7 | 17.2 |
| B3 | 5.12 | 5.72 | 7.49 | 5.17 |
| B4 | 3.63 | 3.75 | 4.06 | **3.45** |
| B5 | 3.49 | 2.91 | 2.06 | **2.05** |

- **Per scanner:** GT450 μ beats both baselines in B3–B5; P beats them only in B5 (B3–B4 beat identity but not colour‑match).
- **Seen sources got worse in the coarse bands:** B1 err 3.5 → 37.2, B2 2.6 → 7.6.
- **(ii) still holds:** B5 power ratio 0.54–0.55.

**Diagnosis.** Per‑tile randomisation of global tone (gain, gamma, OD scale) makes the coarse‑band mapping **unidentifiable from a 128‑px crop**: the network cannot tell whether a tile is dark because of the scanner or because of the tissue. Fine bands generalise; coarse bands need context beyond the tile.

**Lessons**
- **L1.13:** global tone and colour are slide‑level properties. A local predictor cannot infer them from a crop; slide‑level statistics must be supplied as conditioning. This is the "$a_s$" input in design v2 §3.2, which μ_v1 and μ_v2 omitted.
- **L1.14:** augmentation that is not paired with the information needed to undo it trades seen‑scanner accuracy for nothing. Augment the conditioning consistently with the image.

### R1.5 — 2026‑12‑07 — Amendment A1.3 pre‑registration: μ_v3 with slide‑level tone conditioning (before running)

**Change** (`--slide-stats`, tag `mu_v3`, with `--aug`):
- **Conditioning input:** per‑channel quantiles (1, 5, 25, 50, 75, 95, 99%) of linear intensity of the source slide (= that scanner's GMH scan), computed **on training cores only**. Evaluation tiles come from validation cores, so the statistics are disjoint from the evaluated tiles.
- The 21 values are fed as constant extra input channels. Constant inputs keep the receptive‑field and grid‑invariance properties.
- **Augmentation consistency:** the per‑sample gain, gamma and OD‑scale transform is applied to the quantile vector too. This is exact, because quantiles commute with monotone pointwise maps. Blur and noise are not propagated.
- At deployment the statistics come from the slide itself (cached in the sidecar).

**Criteria:** unchanged (R1.0 (i)/(ii); primary on held‑out sources; per‑scanner table).

**Known optimism:** PLISM's same TMA means source and target tissue composition match. The statistics are therefore cleaner than on a real slide of different tissue; this is noted for interpretation.

### R1.6 — 2026‑12‑07 — μ_v3 (A1.2 + A1.3 slide‑level tone conditioning): SUCCESS → proceed to step 2

**Run.** `31_aisn_step1_mu.py --aug --slide-stats --tag mu_v3`, 214 s, 0.88 M params, receptive radius 34 px. Slide statistics come from training cores only.

**Held‑out sources, err** (median):

| Band | Colour‑match | Identity | μ_v3 |
|---|---|---|---|
| B1 | 36.5 | 38.2 | **22.8** |
| B2 | 14.9 | 15.6 | **9.5** |
| B3 | 5.12 | 5.72 | **3.40** |
| B4 | 3.63 | 3.75 | **3.15** |
| B5 | 3.49 | 2.91 | **2.21** |

- Better than both baselines in every band, and separately for GT450 and for P.
- Seen sources are restored: B1 3.7, B2 2.9, B3 2.0, B4 1.9, B5 1.6 (μ_v1 3.5, 2.6, 1.8, 1.8, 1.5).

**Verdict.**
- **(i) PASS.**
- **(ii) PASS:** B5 power ratio 0.55 seen, 0.80 held‑out, both < 0.85. Per scanner: GT450 1.07, P 0.52.
  - GT450 carries much more fine‑band *signal* than the targets (R0.4). μ removes part of it but still leaves GT450 above the target power; texture is not yet matched for this scanner.

**Lessons**
- **L1.15 (confirmed):** slide‑level conditioning is what makes a local normaliser generalise to unseen scanners. Augmentation alone is not enough (μ_v2), and no augmentation overfits (μ_v1). The combination works.
- **L1.16:** keep per‑scanner breakdowns. A good median can hide one scanner moving the wrong way, as GT450 does in B5.

### R2.2 — 2026‑12‑07 — Step 2 G1 (on μ_v3): PARTIAL — (i) and (iii) PASS, (ii) FAILS on held‑out (GT450)

**Run.** `32_aisn_step2_g1.py --mu-tag mu_v3 --tag g1_v1`, 4,000 steps in 156 s, 0.52 GB. Diagnostics in `logs/aisn_step2_diag.py` → `presentation/fig_aisn/step2_g1_v1_by_source.csv` and `_phase_check.json`.

**Calibration caps** (generated band variance capped at the rotated step‑0 innovation; à‑trous level 0–3):
- S210: 0.77 / 0.57 / 0.61 / 0.54; S360: 0.72 / 0.54 / 0.58 / 0.53; S60: 1.0 / 0.82 / 0.77 / 0.76; SQ: 0.85 / 0.69 / 0.71 / 0.62.
- The likelihood fit wanted up to ≈ 3.6× more variance than the identified innovation. The residual $x_r-\mu$ contains μ's error and tissue uncertainty, not only innovation (as the cross‑review warned).
- **The cap prevented the generator from adding that as texture.**

**Power ratios P(·)/P(x_r)** (median):

| | B4 seen | B5 seen | B4 held‑out | B5 held‑out |
|---|---|---|---|---|
| μ | 0.909 | 0.551 | 0.931 | 0.798 |
| μ + ρ | 0.929 | **0.920** | 0.954 | **1.123** |

**Per source (B5, μ → μ + ρ):** GT450 1.07 → **1.45**; P 0.52 → 0.86; S210 0.62 → 1.04; S360 0.62 → 1.04; S60 0.36 → 0.60; SQ 0.60 → 0.98.

**Verdict:**
- **(i) PASS** for seen and held‑out.
- **(ii) FAIL on held‑out:** 1.123 > 1.10, driven by GT450; seen max 1.04.
- **(iii) PASS:** the correlation of the seed difference with μ is |r| ≤ 0.0024; seed‑to‑seed |r| ≤ 0.0015.

**Diagnosis.**
- The overshoot is a **μ deficiency**: for the unseen GT450, μ does not remove GT450's excess fine‑band energy (R0.4: +1.36 Δsignal in B5). G1 then adds the full target innovation on top.
- S60 as a source stays at 0.60. S60 is blurrier than the targets, and μ correctly does not invent detail beyond its passband.

**Decision (judgement, logged as a deviation from a missing fail‑branch in R2.0).** Proceed to step 3, which scores α = 0 and α = 1 and shows whether the overshoot matters for foundation models and biology.

**Planned fix (A1.4, next μ iteration):** image‑only slide fine‑band statistics (B3–B5 power per channel) as extra slide conditioning for μ.

**Lessons**
- **L1.17:** cap generative budgets with an *identified* quantity, never with the model's own residual fit. Here the fit wanted 1.5–3.6× too much.
- **L1.18:** a fixed innovation budget relies on μ having removed the source's fine‑band excess. Check μ's per‑scanner fine‑band power before adding ρ.

### R4.0 — 2026‑12‑07 — WSI engine unit test (`tests/test_aisn_wsi.py`): SUCCESS (after one test bug)

**Engine.** `normalize/wsi.py` `SlideNormaliser`:
- fixed internal lattice (tile and halo multiples of the total stride);
- halo from `dependency_halo` = μ radius + G1 net radius + à‑trous synthesis radius;
- reflect padding at the *slide* boundary only;
- coordinate‑hashed noise and cached slide quantiles;
- `stream_tiles` generator for bounded‑memory OME‑TIFF writing.

**Test** (CPU, random perturbed networks, 420 × 520 synthetic slide, μ with slide conditioning plus G1):
- The same region assembled from 4 irregular caller sub‑requests is **bit‑identical** to one request.
- Internal tile 64 vs 96 gives max |Δ| ≤ 1 grey level on < 0.1% of pixels (floating‑point rounding from different conv sizes). The computed halo is sufficient.

**Test bug (fixed):** `receptive_radius` called the residual forward, which fails for G1's parameter head (18 output channels). It now measures the feature path, which is valid for both heads.

**Lesson L1.19:** guarantee tests must use networks of the *same structure* as production (slide conditioning + G1); a plain CondUNet test (R0.3) did not exercise the G1 synthesis radius or conditioning.

### R3.1 — 2026‑12‑07 — Step 3 normalised crops + visual check (`presentation/fig_aisn/step3_visual_*.png`): OBSERVATION

- **Crops:** 6,825 PLISM GMH test crops and 3,600 STHELAR exemplar crops in 143 s. Slide statistics are per (scanner) slide and per STHELAR section.
- **α = 0 (μ):** colour and tone harmonised across all 7 scanners, including the unseen pale GT450 and the warm P. The nuclear layout and shapes are preserved; no structure appears that is absent in the source. μ output is visibly slightly softer than the raw scans, the expected conditional‑mean smoothing.
- **α = 1:** adds fine grain on top of μ. Whether it statistically resembles real S60 texture is for the metrics.
- The AT2 crop is spatially offset relative to the others (the known Owkin misregistration). This does not affect normalisation, which is per tile.

### R3.2 — 2026‑12‑07 — User visual review → quantified (`logs/aisn_colour_sharp.py`, `fig_aisn/step3_colour_sharpness*.csv`): two FLAWS confirmed

**User observations (verbatim intent):**
1. "S360 raw is more crisp than AISN α = 0."
2. "P is more pink than its counterparts in AISN, especially a few cells without the dark nuclei."

**Method.**
- 250 PLISM GMH test locations, compared against the **real S60 scan of the same glass**.
- Compartments are defined from the S60 tile: nuclei = densest 10% of tissue OD; pale = 10th–60th percentile.
- Measures: CIELAB ΔE76 and Δa*, and sharpness as log2 of the Laplacian‑variance ratio vs S60.

**Results (median, registered):**

| Source | Nuclei ΔE raw → α0 | Pale ΔE raw → α0 | Nuclei Δa* (α0) | Sharpness α0 (raw), log2 |
|---|---|---|---|---|
| GT450 | 25.2 → 5.8 | 13.6 → 2.0 | −2.4 | −0.29 (+0.52) |
| P | 14.0 → **6.9** | 4.2 → 2.2 | **+1.7** | **−1.10** (−0.63) |
| S360 | 9.6 → 3.6 | 6.3 → 0.9 | +0.7 | **−0.84** (+1.28) |
| S210 | 1.8 → 2.0 | 0.8 → 1.4 | +1.2 | −0.44 (+1.09) |
| SQ | 3.3 → 2.3 | 1.5 → 1.2 | 0.0 | −0.65 (+0.97) |

**Confirmed flaws.**
- **(F1) μ over‑smooths:**
  - every scanner's α = 0 output is softer than the S60 *target* (−0.3 to −1.1 log2), not just softer than the crisp source;
  - α = 1 raises Laplacian variance with random‑phase grain, so it does not restore edge crispness.
  - Cause: conditional‑mean regression blurs coherent detail with sub‑pixel uncertainty. In step 2, μ's B5 power was ≈ 0.55 of the target total, below the target's identified *signal* share (1 − f ≈ 0.58–0.74).
- **(F2) Residual nuclear colour cast for the unseen P:**
  - the largest nuclei ΔE of any scanner (6.9) is a magenta shift relative to the target and to the other scanners;
  - pale regions are nearly fixed (ΔE 2.2).
  - The conditioning is global per‑channel quantiles that do not separate nuclei from cytoplasm (L0.1 recurring through the conditioning).
- **(F3) Slight identity loss:** seen scanners already close to S60 (S210) get slightly worse (nuclei 1.8 → 2.0, pale 0.8 → 1.4).

**Mistake repeated (logged so it is not repeated a third time).** The first pass compared unregistered tiles and inflated the GT450 and P errors 2–4× (nuclei ΔE 20.5 and 25.9). This repeats L0.5′. Guard added: every pixel comparison against another PLISM scanner now registers per tile first (phase correlation, integer crop).

**Lessons**
- **L1.20:** user visual review caught two flaws the pre‑registered spectral metrics did not test. Step‑3‑style evaluations must include **per‑compartment colour vs the real reference** and **edge sharpness vs the target**.
- **L1.21:** never compare PLISM pixels across scanners without per‑tile registration, for *any* scanner (repeat of L0.5′).
- **L1.22:** matching total fine‑band power (G1) is not crispness. The coherent (signal) fine‑band power is identifiable (three‑cornered hat), and μ should match that target signal power.

**Fixes added to the backlog** (each to be pre‑registered):
- **A1.5:** a signal‑power term for μ in B4/B5, towards the target's identified *signal* power (not total), to restore crispness without adding noise.
- **A1.6:** compartment‑aware slide conditioning — quantiles computed separately for high‑OD (nuclear) and low‑OD (pale) pixels per channel, so μ can map nuclei and cytoplasm differently.

### R1.7 — 2026‑12‑07 — Pre‑registration μ_v4 = μ_v3 + A1.5 + A1.6 (before training; written while step 3 was still running)

**Changes.**
- **A1.5:** loss term $\lambda\sum_{b\in\{B4,B5\}}\big(\log P_b(\mu) - \log[(1-f_{r,b})\,P_b(x_r)]\big)^2$ per tile, with $f_{r,b}$ the rotated step‑0 innovation fraction of target r and $\lambda = 0.01$ (fixed, not tuned).
- **A1.6:** slide conditioning = global quantiles (21) plus quantiles of pixels with summed OD ≥ the slide's 75th tissue percentile (21) and ≤ its 50th (21), giving 63 constant channels. The same monotone augmentation transform is applied to all of them.

**Criteria** (held‑out sources primary; seen reported):
- **(i) μ_v4 must still pass R1.0 (i):** err below identity and colour‑match in B1–B5.
- **(iv) Crispness:** registered log2 Laplacian‑variance ratio vs the real S60 scan, at α = 0, is within ±0.3 of 0 (μ_v3: −0.29 to −1.10) for ≥ 4 of 5 non‑AT2 sources.
- **(v) Compartment colour:** nuclei ΔE vs S60 ≤ 4.0 for GT450 and P (μ_v3: 5.8, 6.9), pale ΔE not worse than μ_v3 + 0.5, and |nuclei Δa*| ≤ 1.5 for P (μ_v3: +1.7).
- **(vi) Identity:** S210 nuclei ΔE ≤ raw + 0.5 (raw 1.8).

**Rule.**
- All pass: μ_v4 replaces μ_v3, then G1 is refit and step 3 rerun (pre‑registered then).
- Partial: keep whichever of A1.5 or A1.6 passes its own criterion, and log the other as a failure with its cause.

### R3.3 — 2026‑12‑07 — Latent bug caught before it bit: unversioned step‑3 files

- `33_aisn_step3_eval.py` wrote PLISM crops and embeddings to fixed names (`crops_test_aisn_mu.npy`, …), and `make_crops`/`encode` skip existing files. A rerun for μ_v4 would have **silently evaluated μ_v3 again**.
- **Fix:** all AISN step‑3 files now carry `<mu_tag>_<g1_tag>_<target>` (STHELAR names already did). The μ_v3 files are renamed to the tagged names after the current run.
- The colour/sharpness check is promoted to `scripts/33b_aisn_colour_sharpness.py --tag …` and becomes part of every step‑3 evaluation (L1.20, L1.21).
- **Lesson L1.23:** any cache that skips existing outputs must key its file names on *every* input that changes the output (model tag, target, options). Otherwise a rerun can silently return stale results.

### R3.4 — 2026‑12‑07 — Step 3 (μ_v3 + G1_v1 → S60): FAILURE of the pre‑registered rule for every encoder and both α

**Run.** `33_aisn_step3_eval.py`, 1,498 s. Outputs `presentation/fig_aisn/step3_mu_v3_g1_v1_S60_*`.

**PLISM GMH test cores, cross‑scanner retrieval:**

| Encoder | Unseen top‑10: raw / Reinhard / α0 / α1 | α1 − Reinhard (CI) | Training pairs top‑10: raw → α1 |
|---|---|---|---|
| H‑optimus‑1 | 0.66 / 0.89 / 0.86 / 0.91 | +0.016 (−0.049, 0.082) | 0.965 → 0.999 |
| UNI2‑h | 0.58 / 0.79 / 0.95 / **0.98** | **+0.190 (0.130, 0.252)** | 0.915 → 0.999 |
| Virchow2 | 0.78 / 0.86 / 0.80 / 0.80 | −0.054 (−0.082, −0.026) | 0.917 → 0.962 |

- **15‑NN Jaccard vs raw:** α0 0.64 / 0.63 / 0.67 and α1 0.58 / 0.59 / 0.60, vs Reinhard 0.80 / 0.80 / 0.88 → fail.
- **STHELAR RNA‑probe ΔF1 vs raw** (CI lower):

  | Encoder | Reinhard | α0 | α1 |
  |---|---|---|---|
  | H‑optimus‑1 | −0.001 | −0.011 (−0.021) | −0.016 (−0.024) |
  | UNI2‑h | −0.008 | −0.019 (−0.025) | −0.017 (−0.025) |
  | Virchow2 | +0.012 | −0.032 (−0.048) | **−0.090 (−0.119)** |

  Fail. Calls changed vs raw: 9–22% (Reinhard 4–9%).

**Verdict:** pass rule failed for every encoder and condition. The failure pattern predicted in R3.0 (harmonisation can improve while biology non‑inferiority fails) **recurred** (L0.3).

**Interpretation.**
- **(1)** Where μ works, it harmonises strongly: training‑scanner pairs are near‑perfect for all encoders, and UNI2‑h unseen pairs beat Reinhard by +0.19.
- **(2)** The biology loss at α = 0 is consistent with flaw F1 (R3.2): μ outputs are softer than the target. Blur is the dominant known harm to RNA cell typing (L0.8), so over‑smoothing is a likely cause. STHELAR is also out of distribution for μ (other scanners, tissues, 0.425 µm/px).
- **(3)** G1's random‑phase grain is harmful to Virchow2 (−9 F1 points; −2.1 vs α0 on unseen top‑10). Rendering realistic scanner *texture statistics* is not neutral for foundation models. G1 must stay an explicit opt‑in knob (default α = 0 for analysis pipelines).
- **(4)** The low Jaccard (≈ 0.6) means AISN changes embedding neighbourhoods more than Reinhard does. This is part of the same over‑smoothing/over‑correction.

**Lessons**
- **L1.24:** a normaliser that over‑smooths is applying a blur perturbation, the known #1 harm. Crispness vs the target is a *safety* criterion, not cosmetic. Check it before any foundation‑model test.
- **L1.25:** generated innovation (α > 0) can hurt foundation models even when its statistics are right (Virchow2 −9 F1). Default α = 0 for analysis; α > 0 only for viewing/QC, or after an encoder‑specific test.
- **L1.26 (repeat of L0.3 / L0.4):** large harmonisation gains (UNI2‑h +0.19 top‑10) did not translate into biological non‑inferiority. Reinhard remains the baseline to beat on STHELAR.

**Next (per R1.7):** train μ_v4 (A1.5 crispness + A1.6 compartment colour). Gate on (i), (iv), (v) and (vi) *before* refitting G1 or rerunning step 3.

### R1.8 — 2026‑12‑07 — μ_v4 (A1.5 + A1.6) gate (i): FAIL in B5 on held‑out (perception–distortion trade‑off)

**Run.** `31_aisn_step1_mu.py --aug --slide-stats --comp-stats --sig-power 0.01 --tag mu_v4`: 240 s, 63 conditioning channels. (R3.2 also reproduced exactly by the new `33b` script on μ_v3.)

**Held‑out sources, err (colour‑match / identity / μ_v3 / μ_v4):**

| Band | Colour‑match | Identity | μ_v3 | μ_v4 |
|---|---|---|---|---|
| B1 | 36.5 | 38.2 | 22.8 | 26.0 |
| B2 | 14.9 | 15.6 | 9.5 | 10.9 |
| B3 | 5.12 | 5.72 | 3.40 | 4.07 |
| B4 | 3.63 | 3.75 | 3.15 | 3.43 |
| B5 | 3.49 | 2.91 | 2.21 | **3.18 ✗** (> identity) |

- **Per scanner B5:** GT450 2.80 (identity 3.03) ✓; **P 3.68 (identity 2.76) ✗**.
- **Seen B5:** 2.86 vs identity 2.33 ✗.

**Power (as intended by A1.5):** B5 ratio seen 0.55 → 0.69, held‑out 0.80 → 0.87.

**Verdict.** (i) FAILS in B5: pushing the fine‑band *power* to the target's signal share without the exact *phase* adds detail that is not in the right place, which raises pixel error. This is the perception–distortion trade‑off (Blau & Michaeli) again, now inside the deterministic predictor. μ_v4 also loses some coarse‑band accuracy vs μ_v3.

**Lessons**
- **L1.27:** a power‑matching term on a deterministic predictor invents fine detail, i.e. a mild hallucination: it raises crispness metrics but also pixel error. Crispness must come from *better phase/edge estimation* (more capacity, a sharper‑edge‑preserving loss, or explicit deconvolution within the passband), not from a power target.
- **L1.28:** do not combine two fixes in one pre‑registered model. Attribution needs one change per run, so μ_v4a (A1.6 only) is now being trained.

### R1.9 — 2026‑12‑07 — μ_v4 gates (iv)–(vi) (`33b`, tag `mu_v4_g1_v1_S60`): FAIL → μ_v4 rejected

| Gate | Result | μ_v3 → μ_v4 |
|---|---|---|
| **(iv) crispness** (within ±0.3 log2) | FAIL, 1/5 | GT450 −0.29 → −0.40, P −1.10 → −0.60, S210 −0.44 → −0.22 ✓, S360 −0.84 → −0.47, SQ −0.65 → −0.34 |
| **(v) compartment colour** | FAIL | GT450 nuclei ΔE 5.8 → **10.5** and pale 2.0 → **4.0** (worse); P nuclei 6.9 → 6.0 (still > 4.0), pale 2.2 → 1.3, nuclei Δa* +1.7 → −0.9 ✓ |
| **(vi) identity** | FAIL | S210 nuclei ΔE 2.0 → 3.3 (limit 2.3) |

**Decision.** μ_v4 rejected; μ_v3 remains current. The P magenta cast was fixed, but GT450 got markedly worse and seen scanners lost identity. Attribution comes from μ_v4a (A1.6 only).

**Process mistake.**
- The μ_v4a launch was sent to the monitor terminal, where `$py` is undefined, so it silently never ran (about 10 min lost).
- **Lesson L1.29:** every launch must go to the build terminal, which holds the environment, and launches must be confirmed by a PID or the first log line before waiting on them.

### R1.10 — 2026‑12‑07 — μ_v4a (A1.6 only, compartment conditioning): MIXED → rejected by rule; μ_v3 remains current

**Gate (i), held‑out err:** B1 25.5, B2 10.5, B3 3.66, B4 **3.635**, B5 2.27.
- B4 is marginally above colour‑match (3.627), so (i) fails.
- GT450 is the cause: B4 3.77, above both baselines.

**Gates (iv)–(vi):**

| Gate | Result | Values (μ_v3 → μ_v4a) |
|---|---|---|
| (iv) crispness | FAIL | unchanged from μ_v3: −0.36 / −1.26 / −0.43 / −0.86 / −0.61 (as expected; A1.6 does not target sharpness) |
| (v) P magenta cast | **FIXED** | P nuclei Δa* +1.7 → **−0.26** |
| (v) GT450 colour | FAIL | nuclei ΔE 5.8 → 8.2; pale 2.0 → 4.7 |
| (v) P nuclei ΔE | FAIL | 6.9 → 6.5 (limit 4.0) |
| (v) P pale ΔE | FAIL | 2.2 → 3.2 (worse by more than 0.5) |
| (vi) identity | **PASS** | S210 nuclei ΔE 1.70 (raw 1.80, μ_v3 2.03) |

**Interpretation.**
- Compartment‑aware statistics fix the *specific* defect the user saw (P's nuclear hue) and improve identity on seen scanners.
- They extrapolate badly to the most different unseen scanner (GT450: very pale, much fine‑band energy). With only 4 training scanners, 63 conditioning numbers let μ overfit scanner‑specific mappings.

**Lessons**
- **L1.30:** richer slide conditioning helps on the failure it targets but needs more *scanner diversity* in training to generalise. With 4 training scanners, the bottleneck is data diversity, not conditioning design.
- Next candidates (to be pre‑registered):
  - (a) leave‑one‑scanner‑out training on all 6 non‑AT2 PLISM scanners, with SCORPION's 3 new scanners as the true held‑out set;
  - (b) a stronger synthetic source randomisation that includes compartment‑specific hue shifts;
  - (c) crispness via an edge‑preserving objective or larger μ capacity, not power matching (L1.27).

### R4.1 — 2026‑12‑07 — Step 4 real‑slide WSI test (kidney_s0, μ_v3 + G1_v1 → S60): SUCCESS

**Run.** `34_aisn_step4_wsi.py --slide kidney_s0`, slide 16,576 × 5,248. Halo 100 px from `dependency_halo` (μ 34 + G1 34 + à‑trous 30, rounded up to stride 4). 2,048² tissue region.

**Results:**
- **Lattice invariance:** internal tiles 512 vs 768 give max |Δ| = 1 grey level on 0.23% of pixels (floating‑point rounding from different conv sizes; no structural difference).
- **Seams:** row/column boundary ratios are 1.06/0.97 (T 512) and 1.14/1.00 (T 768) vs 1.13/1.00 for the *raw input* at the same period. AISN adds no seams; the raw row ratio reflects the reconstructed WSI itself.
- **Throughput:** 0.27 s/Mpx (T 512) and 0.21 s/Mpx (T 768) on the RTX 3080. This slide's tissue bounding box (86 Mpx) takes ≈ 0.4 min. Peak GPU 1.1 GB.

**Verdict.** The engineering requirements (bounded memory, tiling invariance, no seams, speed) are met.

### R5.0 — 2026‑12‑07 — Pre‑registration: scanner diversity (μ_v5) with SCORPION as a truly external test (user approved: "sure proceed")

**Hypothesis (from L1.30).** μ's failures on unseen scanners (GT450 colour, P nuclei) and part of the STHELAR biology loss stem from too few training scanners (4).

**Data.**
- PLISM GMH design cores, all 6 non‑AT2 scanners.
- **SCORPION** (Zenodo 16517924, CC BY 4.0; md5 to be verified: 21e4c586c76a42f3a69b6a5361882a01): 480 samples × 5 scanners (AT2, GT450, DP200, P1000, UFS B300), spatially aligned patches.
  - Never used for training, tuning or model selection; evaluated once per pre‑registered model.

**Models** (one change each, L1.28):
- **μ_v5:** μ_v3 configuration (aug + global slide quantiles), training scanners = all 6 (S210, S360, S60, SQ, GT450, P). Plus 6 leave‑one‑scanner‑out (LOSO) fold models μ_v5_lo<X>.
- **μ_v5c:** μ_v5 + compartment conditioning (A1.6), with the same LOSO folds. Tests whether A1.6 generalises once diversity is higher.
- G1 is not refit in this iteration; α = 0 is the default for analysis (L1.25).

**Gates.**

| Gate | Test | Pass if |
|---|---|---|
| **G1 – PLISM LOSO generalisation** | for each fold, the left‑out scanner as source (all training scanners as targets), validation cores | μ err < identity and < colour‑match in all of B1–B5 in ≥ 5 of 6 folds |
| **G2 – SCORPION consistency** | all‑6 model, target S60, α = 0; registered same‑patch comparisons across the 5 scanners | (a) top‑1 same‑patch retrieval across scanner pairs (H‑optimus‑1, UNI2‑h, Virchow2) beats Reinhard (to the PLISM S60 slide statistics) with patch‑bootstrap CI lower > 0 for ≥ 2/3 encoders; (b) median inter‑scanner nuclei ΔE and pale ΔE below Reinhard's |
| **G3 – STHELAR biology** | all‑6 model, α = 0 | RNA‑probe ΔF1 vs raw CI lower > −0.01 for ≥ 2/3 encoders (the rule failed in R3.4) |
| **G4 – crispness** | log2 Laplacian ratio output/input on SCORPION and PLISM vs S60 | *reported only*: no crispness fix is in this iteration; the known flaw F1 is expected to persist |

**Decision rule.**
- **G1–G3 pass:** μ_v5 or μ_v5c becomes current. If both pass, the one with the lower SCORPION nuclei ΔE wins.
- **G1–G2 pass, G3 fails:** diversity fixed generalisation but not the biology loss, so prioritise crispness (F1) next.
- **G1 fails:** the problem is not diversity alone; revisit the architecture/capacity of μ.

**Amendment A5.1** (before any SCORPION result; written after reading the dataset paper, arXiv 2507.20907 §2.1)

- **What SCORPION is:** 800 µm regions resized to 1024 px, i.e. 0.78 µm/px. They are JPEG files, affinely registered by the authors with ORB features.
- **What we do:** resample to the PLISM/μ pixel size (0.44 µm/px, 1816 px, Lanczos) and evaluate a 3×3 grid of 224 px crops per region (21,600 crops per condition).
- **Consequences, fixed now:**
  1. Content finer than 1.56 µm (B5, part of B4) does not exist in SCORPION. **G2 tests colour/coarse harmonisation and encoder consistency only, not fine texture.** Crispness on SCORPION (G4) is reported but uninterpretable for B5.
  2. JPEG blocking at 0.78 µm/px is an extra acquisition artefact μ never saw.
  3. "Slide" for slide statistics = 1 SCORPION slide × scanner (10 regions). Reinhard source statistics use the same pixels, so the comparison is fair.
  4. Bootstrap unit = SCORPION slide (48). Retrieval uses the plismbench definition: gallery = both scanners' crops, 4,320 each.
  5. Compartment masks come from the AT2 raw crop, with every scanner phase‑registered to AT2 (L1.21).
- **Script:** `scripts/35_aisn_scorpion.py`.

### R5.1 — 2026‑12‑07 — μ_v5 PLISM LOSO (gate G1): PASS 6/6

**Runs.**
- `31_aisn_step1_mu.py --aug --slide-stats --train <5 of 6> --tag mu_v5_lo<X>`, plus the all‑6 model `mu_v5`.
- About 4 min each, 0.71 GB. Logs `logs/aisn_mu_v5*.log`.

**Held‑out scanner as source: μ err vs identity / colour‑match** (median over the 5 training targets, validation cores)

| Left out | B1 μ (id / cm) | B3 μ (id / cm) | B5 μ (id / cm) | Pass |
|---|---|---|---|---|
| GT450 | **16.6** (26.2 / 26.9) | **2.79** (3.69 / 3.80) | **1.78** (2.73 / 2.88) | ✓ |
| P | **16.9** (36.0 / 28.3) | **3.07** (6.57 / 5.26) | **2.14** (2.60 / 3.20) | ✓ |
| S210 | **4.23** (5.44 / 11.5) | **1.47** (3.11 / 2.45) | **1.29** (1.93 / 1.65) | ✓ |
| S360 | **9.05** (18.5 / 16.5) | **2.07** (3.74 / 3.21) | **1.39** (2.09 / 1.67) | ✓ |
| S60 | **5.65** (5.76 / 17.0) | **2.39** (3.34 / 4.00) | **1.81** (1.84 / 1.89) | ✓ (marginal in B1, B5) |
| SQ | **4.64** (5.01 / 13.0) | **1.76** (2.75 / 2.85) | **1.39** (2.01 / 1.84) | ✓ |

B2 and B4 pass in every fold as well.
- All‑6 model on training sources: B1–B5 = 4.9 / 3.1 / 2.1 / 1.9 / 1.6. This is no worse than μ_v3's 3.7 / 2.9 / 2.0 / 1.9 / 1.6 with 4 scanners, apart from B1.

**Verdict: G1 PASS (6/6 folds).**

**Observations.**
- **Diversity helps.** With μ_v3 (GT450 and P both unseen, 4 training scanners), held‑out B1 err was 22.8. Leaving out only one of them, it drops to 16.6 (GT450) and 16.9 (P).
  - Not a clean comparison: 5 vs 4 training scanners, and only one unseen scanner per fold.
- **The gap is still large.** GT450 and P held out remain 3–4× the seen‑source error in B1. They are the scanners furthest from the rest (R0.4), so slide statistics extrapolate.
- **Over‑smoothing persists everywhere** (flaw F1). Held‑out B5 power ratio: S60 0.26, P 0.38, S210/SQ ≈ 0.5, S360 0.60, GT450 0.90. Expected: diversity does not address it.

**Lesson L1.31.** LOSO is cheap (≈ 4 min per fold) and gives a per‑scanner generalisation profile; use it for every future μ change instead of a single fixed held‑out pair.

### R5.2 — 2026‑12‑07 — μ_v5c (+ compartment conditioning A1.6) PLISM LOSO (gate G1): PASS 5/6, but worse than μ_v5

- **G1 by fold:**
  - **GT450 fold fails in B4:** μ 3.15 vs identity 2.84 and colour‑match 2.84. B4 power ratio is 1.35, i.e. μ *adds* fine contrast for GT450.
  - SQ passes only marginally in B1 (4.99 vs 4.99/5.01). The other four folds pass.
- **Compared with μ_v5:**
  - Training‑source error is higher (B1 6.27 vs 4.91; B2 3.61 vs 3.11).
  - Held‑out B1 is lower in 3 folds (S60 4.40 vs 5.65, S360 8.46 vs 9.05, P 15.5 vs 16.9) and higher in 3 (GT450 18.0 vs 16.6, S210 4.68 vs 4.23, SQ 4.99 vs 4.64).
  - Net: no consistent generalisation gain, and a new failure mode (GT450 B4 overshoot).
- **Verdict:** formally passes G1 (≥ 5/6) and goes on to G2. Per the R5.0 tie rule, μ_v5 is preferred unless μ_v5c clearly wins on SCORPION.
- **Lesson L1.32 (confirms R1.10):** compartment statistics trade coarse accuracy for nuclear colour, and do not generalise better on their own. The extra conditioning gives an unseen scanner more ways to be out of distribution (GT450 B4).

### R5.3 — 2026‑12‑07 — SCORPION external test (gate G2): FAIL for μ_v5 and μ_v5c → neither becomes current; μ_v3 stays

**Run.** `35_aisn_scorpion.py --mu-tags mu_v5,mu_v5c`, 56 min.
- Outputs: `fig_aisn/scorpion_mu_v5_mu_v5c_S60_*.csv` and `_verdict.json`; visuals `scorpion_visual_{3,157,402}.png`.

**Same‑region cross‑scanner retrieval** (top‑1, mean over the 10 scanner pairs; 95% CI from a slide bootstrap)

| Encoder | Raw | Reinhard | μ_v5 | μ_v5c | μ_v5 − Reinhard |
|---|---|---|---|---|---|
| H‑optimus‑1 | 0.808 | **0.838** | 0.740 | 0.755 | −0.098 [−0.121, −0.077] |
| UNI2‑h | 0.769 | **0.899** | 0.871 | 0.863 | −0.028 [−0.045, −0.012] |
| Virchow2 | 0.354 | **0.440** | 0.305 | 0.350 | −0.135 [−0.147, −0.123] |

- AISN is **worse than raw** for H‑optimus‑1 and Virchow2.
- 15‑NN Jaccard vs raw: μ 0.40–0.52, Reinhard 0.56–0.63.

**Colour between scanners** (registered; median ΔE76):

| | Raw | Reinhard | μ_v5 | μ_v5c |
|---|---|---|---|---|
| Nuclei | 24.9 | **4.98** | 7.45 | 7.07 |
| Pale | 11.9 | 4.09 | 2.80 | **2.54** |

- Pale compartments: μ beats Reinhard (Δ −1.1 [−1.4, −0.9]). Nuclei: μ is worse (+0.8 [+0.4, +1.2]).
- Visual (region 157): P1000 and Philips nuclei stay blue‑black under μ, while AT2, DP200 and GT450 converge.

**Sharpness vs raw input** (log2 Laplacian variance): μ_v5 AT2 −1.86, DP200 −1.30, P1000 −0.83, GT450 −0.40, Philips +0.28. Reinhard −0.52 to +0.92.

**Verdict.**
- **G2 FAIL** for both models: G2a 0/3 encoders, G2b nuclei fails.
- The R5.0 decision rule did not anticipate "G1 pass, G2 fail"; I am **not** adopting μ_v5 (adoption required G1–G3).
- G3 (STHELAR) was not run, because the outcome cannot change adoption.

**Diagnosis.**
1. **Blur destroys tissue identity.** Retrieval relies on fine detail. μ removes 0.4–1.9 log2 of Laplacian energy, so AISN scores below raw even though its colour is closer.
   - This is the same over‑smoothing flaw F1 the user saw (R3.2) and the low Jaccard in R3.4. SCORPION amplifies it, because the inputs are already upsampled from 0.78 µm/px and JPEG‑compressed: μ sees "soft" inputs and smooths them further.
2. **Unseen scanner families** (P1000 = 3DHistech, Philips) extrapolate poorly in nuclear colour, even with 6 training scanners.
   - Reinhard's single global affine in Lab cannot over‑fit and cannot blur.
3. **The MSE‑trained μ is a conditional mean**, so it is blurred by construction wherever the input→target map is uncertain.
   - Adding diversity (R5.1) improved the PLISM numbers but did not change this property. This is exactly the failure mode of the deterministic texture normalisers the user tested earlier, now reproduced inside AISN.

**Lessons.**
- **L1.33:** an unconstrained pixel predictor trained with MSE must not be allowed to rewrite B4–B5. The detail it cannot predict, it deletes, and deleted detail costs more downstream (retrieval, Jaccard) than residual colour error.
- **L1.34:** PLISM LOSO (G1) is necessary but not sufficient. A model can pass all 6 folds and still lose to Reinhard on an external set. Keep an external paired set (SCORPION) as a mandatory gate.
- **L1.35:** report retrieval *vs raw* as well as vs Reinhard. A "normaliser" that scores below raw is destroying information, not just failing to harmonise.

**Next candidate (not yet pre‑registered; needs user agreement):** μ_v6, a band‑constrained residual μ (design Approach 2/4).
- Output = input high bands passed through, with only a predicted smooth per‑band gain, plus a predicted low‑band/colour correction.
- μ is then structurally unable to delete detail. Crispness differences between scanners are handled by bounded band gains, and G1 supplies the texture innovation as before.

### R6.0 — 2026‑12‑07 — Pre‑registration: μ_v6 constrained band operator (user approved "mu_v6"; written before any training)

**Model** (`BandOperator` in `normalize/models.py`; one structural change vs μ_v5, data and conditioning unchanged: aug + global slide quantiles, 6 training scanners, target S60):

1. **Pointwise colour map:** $y = x + h(x(p), c(p))$, a 1×1 MLP on the pixel value plus a context $c$. The context is computed from the 8× average‑pooled input (2 FiLM blocks, code + slide quantiles) and bilinearly upsampled.
   - Because $c$ is smooth and $h$ is pointwise, the operator **cannot implement a blur or draw structure**.
2. **Band gains:** $\mu = y + \sum_{j=0}^{3} (g_j(p) - 1)\,\text{band}_j(y)$, using à‑trous bands (the same operator as G1), with smooth per‑channel gains $g_j \in [1/2, 2]$.
3. **Training:**
   - The colour path is trained by the same band‑weighted spectral MSE as μ_v3–v5, with the gains frozen.
   - The gains are trained **only** by matching B3–B5 log‑power to the target's identified signal power ($(1 - f)\,P_r$, step 0b), with the colour path frozen.
   - This power term was unsafe in μ_v4 (L1.27: it invented misplaced detail). Here it can only rescale the input's own detail, which stays in place.
4. **Unit tests** (`tests/test_aisn_models.py`): identity at initialisation; identical output under different tilings (stride‑8 lattice); a flat input stays flat.

**Gates** (unchanged from R5.0, plus a crispness gate now that the design targets it):

| Gate | Pass if |
|---|---|
| **G1 – LOSO** (6 folds, `--band-op`) | as R5.0: held‑out μ err < identity and < colour‑match in B1–B5 in ≥ 5/6 folds |
| **G2 – SCORPION** (all‑6 model, α = 0) | as R5.0: top‑1 vs Reinhard CI lower > 0 for ≥ 2/3 encoders, *and* median nuclei and pale ΔE < Reinhard. **Added (L1.35):** top‑1 ≥ raw for every encoder (CI upper ≥ 0) |
| **G3 – STHELAR** | as R5.0: RNA‑probe ΔF1 vs raw CI lower > −0.01 for ≥ 2/3 encoders |
| **G4 – crispness** (now gated) | PLISM 33b: median log2 sharpness vs real S60 within ±0.5 for every non‑target source (μ_v3: −0.3 to −1.1) |

**Expected risks, written down now.**
- **B1/B2 error may rise vs μ_v5.** h is pointwise, so it cannot correct spatially varying low‑frequency differences (e.g. defocus blur gradients); only the smooth context can.
- **G1 B4/B5 err may *not* beat identity.** MSE‑optimal fine bands are shrunk, so a non‑shrinking operator pays in MSE (perception–distortion).
  - If G1 fails **only** in B4/B5 while G2, G3 and G4 pass, I will report it as the expected trade‑off, not silently relax the gate. Adoption then needs the user's decision.
- The pointwise map could still compress contrast inside nuclei (a flat tone curve); G4 and the nuclei ΔE will show this.

**Decision rule.**
- **G1–G4 pass:** μ_v6 becomes current, and G1 (the generator) is refit on it.
- **G2 fails:** the constraint is not the cause; stop architecture changes, re‑examine the SCORPION domain gap (resolution/JPEG) with a native‑resolution control.

### R6.1 — 2026‑12‑07 — μ_v6 all‑6 model: FAILURE in coarse bands on *training* sources (implementation flaw) → μ_v6b

**Run.**
- Smoke OK. Full run: 6,000 steps, 219 s, 0.49 GB, 0.11 M parameters.
- Receptive radius 76 px, stride 8. All 9 unit tests pass, including "flat stays flat" after switching the context convolutions to replicate padding (zero padding produced a border gradient of std 0.004).

**Training sources, validation cores** (μ vs identity / colour‑match)

| Band | μ | Identity | Colour‑match |
|---|---|---|---|
| B1 | 19.4 ✗ | 13.1 | 19.0 |
| B2 | 8.41 ✗ | 7.31 | 8.99 |
| B3 | 3.42 ✓ | 3.61 | 3.52 |
| B4 | 2.27 ✓ | 2.70 | 2.39 |
| B5 | 1.92 ✓ | 2.19 | 2.10 |

- Power ratio vs the full target, B1–B5: 0.81 / 0.85 / 1.01 / 0.95 / 0.75.
- B5 at 0.75 ≈ the target's identified signal fraction, *by design*: G1 adds the innovation.

**Finding.**
- **The core idea works in the fine bands.** For the first time μ beats identity in B4/B5 without shrinking them (μ_v3/v5 reached B5 err ≈ 1.6 only by cutting power to 0.48).
- **The coarse bands are broken.** Training loss ≈ 0.38, where an MSE term alone is ≈ 0.003; the log‑power term dominates about 100×.
- The colour head and the gain head **share one context network**. The detach separates the heads' *outputs*, but the shared context weights still receive the gain gradient, so the colour path is starved.

**Fix (μ_v6b; an implementation fix, not a new hypothesis).** Separate context networks for the colour head and the gain head (`sep_ctx`), with everything else identical. Same gates as R6.0.

**Lesson L1.36.** When two losses of very different scale train two heads, `detach` on the head outputs is not enough; shared trunks must be split (or the losses scaled). Check each loss term's magnitude in the smoke run before the full run.

### R6.2 — 2026‑12‑07 — μ_v6b (separate context trunks): FAIL in B1–B3 on training sources → μ_v6 family closed

- **Training‑source error** (μ_v6b / identity / colour‑match):

  | Band | μ_v6b | Identity | Colour‑match |
  |---|---|---|---|
  | B1 | 13.8 ✗ | 13.1 | 19.0 |
  | B2 | 8.52 ✗ | 7.31 | 8.99 |
  | B3 | 3.67 ✗ | 3.61 | 3.52 |
  | B4 | 2.33 ✓ | 2.70 | 2.39 |
  | B5 | 1.90 ✓ | 2.19 | 2.10 |

  Power ratios: 0.99 / 0.92 / 0.95 / 0.86 / 0.70.
- **The fix worked for B1** (19.4 → 13.8), but B1 stays at identity level, far from μ_v5's 4.9.
- **Conclusion:** the scanner differences in B1–B3 (15–30 µm scale: illumination, local contrast, stitching/focus fields) are *spatial* and need spatial filtering. A pointwise map plus a smooth gain cannot express them. This is the risk anticipated in R6.0.
- Together with the user's point that scanner differences are "not just sharpness", the constrained‑operator route cannot meet G1. Superseded by the VMR (R7.0).
- The μ_v6 LOSO chain was stopped. The SCORPION run for μ_v6 crashed: `receptive_radius` was called under `no_grad`. Fixed with `enable_grad`, but not re‑run, since the family is closed.
- **Lesson L1.37:** a constraint that guarantees fidelity also removes expressiveness. Check that it can still represent the *known* coarse differences, e.g. that μ_v5's B1 gain is attainable, before investing in it.

### R7.0 — 2026‑12‑07 — Pre‑registration: Virtual Microscope Renderer v1 (VMR, conditional rectified flow)

**User decisions (verbatim):**
- Generator freedom: "i would say C [full re‑synthesis], but should not hallucinate. generated and reference patches are always checked to ensure correspondence".
- go = true.

**Model** (`normalize/vmr.py`, `scripts/36_vmr.py`):
- **Formulation:** conditional rectified flow $x_1 \sim p(x \mid x_s, s_t, q_s)$.
  - $x_1$ is the target‑scanner image, rebuilt from noise (no residual / pass‑through path).
  - Conditioned on the full‑resolution source image $x_s$, the target microscope code $s_t$ and the source slide quantiles $q_s$.
- **Network:** fully convolutional FiLM U‑Net (time + code), with no attention and no normalisation layers; stride 8, 0.44 µm/px.
- **Training:** velocity MSE on registered same‑glass PLISM pairs (aligned cache, 6 non‑AT2 scanners, design cores minus validation cores, source ≠ target). Source‑side augmentation as μ_v3+, logit‑normal t.
- **Inference:** Euler, 16 steps, fixed noise seed (coordinate‑hashed later for WSI).
- **Out of scope for v1:** WSI tiling consistency. Every Euler step adds a receptive radius, so tiled inference needs a halo of steps × radius or synchronised whole‑slide stepping. This is a known open item for v2.

**Correspondence check** (the user's non‑hallucination requirement; applied to every generated patch).
- **Thresholds are calibrated on real same‑glass scanner pairs.** A generated patch must correspond to its source at least as well as the worst 5% of *real* rescans of the same glass do.
- **C1 — structure:** Pearson r of the optical‑density band‑pass (à‑trous levels 2–4, ≈ 2–15 µm) between output and source.
- **C2 — nuclei:** Dice between nuclear masks (top 10% tissue OD, 1‑px opening) of output and source.
- A patch **passes** if C1 and C2 are both ≥ the 5th percentile of the real‑pair distribution (source vs real target scan, same locations).
- Failing patches are flagged. In deployment they are resampled (new noise) and then fall back to the deterministic μ.

**Gates** (v1 proof of concept; PLISM validation cores, target S60; then SCORPION / STHELAR as in R5.0 once v1 passes):

| Gate | Pass if |
|---|---|
| **V1 – sharp/HD** | per‑band power ratio output/real target in [0.8, 1.25] for B1–B5, median over sources (μ_v5: B5 0.48) |
| **V2 – correspondence** | pass rate ≥ 95% of patches (training and held‑out sources separately) |
| **V3 – no hallucination vs truth** | nuclear Dice(output, real target) ≥ Dice(source, real target), median paired over locations. The output must be at least as close to the real target scan's nuclei as the source is. |
| **V4 – colour** | median compartment ΔE (nuclei, pale) to the real target < Reinhard's (registered, as in 33b) |

**Decision rule.**
- **V1–V4 pass:** proceed to SCORPION (G2), STHELAR (G3), then the WSI strategy.
- **V2 or V3 fails:** reduce freedom, e.g. low‑band guidance to $x_s$, before anything else; never relax the thresholds.
- **V1 fails:** more steps or capacity.

**Amendment A7.1** (user requirement before any VMR training: "color should be consistent between patches - so no tiling effect as they are processed independently")

- **Colour anchoring** (`vmr.anchor_colour`). In log/OD space, the low‑pass (Gaussian σ = 24 px ≈ 10 µm, i.e. structures ≳ 30 µm) of the generated image is replaced by the low‑pass of a **slide‑level quantile tone map** of the source: source‑slide quantiles → target‑slide quantiles, per channel, piecewise linear.
  - That map is pointwise and slide‑constant, so regional colour is identical however the slide is tiled and whatever noise is drawn.
  - The generator keeps all finer content (nuclear colour, texture, optics).
- **V5 — patch independence** (new gate, reported for both raw VMR and anchored VMR):
  - The same 64×64 region is rendered inside two different, independently processed 128 px patches with independent noise; the overlap sits at a patch corner, the worst case.
  - **Pass if** the overlap's mean‑colour ΔE76 has median < 1.0 and 95th percentile < 2.0. The nuclei‑compartment ΔE between the two renderings is reported.
- **Deployed variant:** the one passing V1–V5. If both pass, the anchored variant is preferred, because its guarantee holds by construction rather than empirically.
- WSI seam/drift tests (as in step 4) follow once V1–V5 pass.

### R7.1 — 2026‑12‑07 — VMR smoke (60 steps; numbers NOT used): pipeline OK

- 16.5 M parameters, 2.0 GB, ≈ 0.11 s/step.
- After 60 steps the outputs are noise. Every gate correctly reports FAIL (Dice 0, power ratio B5 ≈ 120), which shows the gates detect hallucination and noise.
- Real‑pair correspondence thresholds: C1 (structure r) ≥ 0.967, C2 (nuclear Dice) ≥ 0.538, 5th percentiles over the smoke subset. In the full run they are recomputed on all validation locations.
- **Pipeline sanity:** μ_v5 passes correspondence on 75–100% of smoke patches, and Reinhard on 100%.
- Full run launched: `36_vmr.py --tag vmr_v1`, 30,000 steps.

### R7.2 — 2026‑12‑07 — External review received (before any v1 result) → response and plan

- **Review:** `VMR_critical_review_and_experimental_roadmap.md` (user attachment). **Response:** `reports/vmr_review_response.md`.
- **Accepted flaws in R7.0/A7.1** (v1 gates stay as pre‑registered for reporting; fixes go into a separately pre‑registered v2 protocol):
  1. **Joint acceptance:** two independent 5th‑percentile thresholds ≈ 90% joint acceptance on *real* pairs, so the 95% pass‑rate gate is mis‑specified.
  2. **Dice and band‑pass correlation are screening metrics only.** They miss intranuclear changes, mitoses, nucleoli and small lost nuclei.
  3. **A7.1's V5 tests stochastic colour variability, not tiling determinism.** Determinism needs a same‑hashed‑noise grid‑shift test, and the N×R halo issue must be measured.
  4. **The brief's device count was ambiguous:** v1 trains on 5 scanners; P is a held‑out source.
- **Lessons.**
  - **L1.38:** "conditioned on the source" ≠ "constrained by the source". Every generative variant needs an anchored / residual comparator on identical data.
  - **L1.39:** when combining per‑metric thresholds, calibrate the *joint* acceptance on real data.
  - **L1.40:** separate *stochastic variability* tests (independent noise) from *determinism* tests (same coordinate noise, shifted grids).

### R8.0 — 2026‑12‑07 — Pre‑registration: E09 feature‑space adapter (review §4F; user approved "plan")

**Question.** Can a lightweight, paired embedding adapter harmonise scanners for frozen foundation models without changing pixels?

**Method** (`scripts/37_e09_feature_adapter.py`; per encoder: H‑optimus‑1, UNI2‑h, Virchow2; global tile embeddings):
- **E09‑lin (scanner‑agnostic, usable on unseen scanners):** ridge‑regress each scan's embedding onto its *location's cross‑scanner mean*, shrinking towards identity: $A = \arg\min \sum \lVert A x_{s,\ell} - \bar x_\ell \rVert^2 + \lambda \lVert A - I \rVert_F^2$.
  - Fitted on PLISM GMH **design** locations, all 7 scanners (no pixels needed, so AT2 is included).
  - λ chosen by 5‑fold cross‑validation over design cores: maximise cross‑scanner top‑10 subject to 15‑NN Jaccard vs raw ≥ 0.80. This is the same rule SSP used (2026‑11‑18), so the two are comparable.
- **E09‑off (scanner‑aware, PLISM only):** subtract the per‑scanner mean offset and add the S60 mean (offsets from design locations). Reported as a ceiling for a "known scanner" adapter, not gated.
- **Comparators:** raw, Reinhard, and E09‑lin applied to Reinhard embeddings (combination).
- **Prior result to beat:** SSP (removing scanner directions) gave top‑10 +0.04 vs Reinhard but Jaccard 0.68 and STHELAR −0.02 (deviations.md 2026‑11‑18).

**Gates.**

| Gate | Test | Pass if |
|---|---|---|
| F1 | PLISM GMH **test** cores, all 21 scanner pairs | top‑10 vs Reinhard: core‑bootstrap CI lower > 0 for ≥ 2/3 encoders, **and** 15‑NN Jaccard vs raw ≥ Reinhard − 0.05 |
| F2 | **SCORPION** (locked external; adapter fitted on PLISM only, no refit) | top‑1 vs Reinhard CI lower > 0 **and** top‑1 ≥ raw for ≥ 2/3 encoders |
| F3 | effective rank and total variance of adapted embeddings (collapse check) | ≥ 90% of raw |

**Biology (STHELAR cell probe): NOT tested in R8.0.** The probe uses cell‑token embeddings, and PLISM design token embeddings are not cached. No "biology‑preserving" claim can be made from R8.0. A token‑level adapter + STHELAR probe is the next step if F1–F3 pass.

### R8.1 — 2026‑12‑07 — Pre‑registration: Stage‑0 audit of the "unpredictable texture" (review §2.2)

**Script:** `scripts/38_stage0_audit.py` (400 PLISM locations, 6 non‑AT2 scanners, OD channel).

**Quantity.** $1 - \gamma^2$ per band, where $\gamma^2$ is the magnitude‑squared coherence across tiles between two scanners.
- It is **invariant to any linear, shift‑invariant scanner‑to‑scanner transfer** (MTF, colour gain), so it measures what no LTI optical model can explain.
- Computed (a) on the current alignment and (b) after per‑tile 1/20‑px re‑registration of every pair.
- Plus: the coherence loss that the measured residual‑shift distribution (×0.25 to ×2) causes on S60 compared with itself, i.e. a pure registration effect.

**Interpretation rule** (fixed now; descriptive, not a pass/fail gate):

| Outcome in B5 | Conclusion | Consequence |
|---|---|---|
| Re‑registration removes ≥ 50% of $1 - \gamma^2$ | The "innovation" was largely misregistration | Re‑register before any further training (supervision flaw) |
| < 20% removed, and synthetic shifts at the measured size explain < 20% | Residual is noise, nonlinear or space‑varying | Stochastic or nonlinear modelling remains justified; whether it is acquisition or biology stays unidentifiable without repeat scans |
| In between | Mixed | Re‑register **and** model the remainder |

### R8.2 — 2026‑12‑07 — Stage‑0 audit result: residual is NOT registration → stochastic/nonlinear modelling justified for B5; B1–B4 are shared signal

**Registration quality:** residual subpixel shift between registered PLISM pairs has median 0.10 px and p90 0.21 px (0.04 / 0.09 µm).

**$1 - \gamma^2$** (median over 15 scanner pairs; invariant to any linear optical transfer):

| Band (period) | Aligned | Re‑registered | Synthetic shift at the measured size (×1 / ×2) |
|---|---|---|---|
| B1 (15–29 µm) | 0.035 | 0.035 | 0.0002 / 0.0008 |
| B2 (7–15 µm) | 0.032 | 0.031 | 0.0009 / 0.003 |
| B3 (3.7–7 µm) | 0.052 | 0.050 | 0.004 / 0.014 |
| B4 (1.8–3.7 µm) | 0.179 | 0.173 | 0.015 / 0.054 |
| B5 (0.9–1.8 µm) | **0.905** | **0.901** | 0.056 / 0.174 |

- **By pair:** P is the least coherent (B4 0.27–0.31, B5 0.96–0.97). The Hamamatsu family pairs (S210/S60/SQ) are the most coherent (B4 0.13–0.16).

**Verdict** (per the R8.1 rule):
- Re‑registration removes < 1% of the incoherence, and the measured shifts explain ≈ 6% of B5. **Misregistration is excluded.**
- Interpolation is also excluded: Fourier‑shift alignment, no interpolation low‑pass.
- **No linear scanner‑to‑scanner transfer can explain 90% of B5 or 17% of B4.**

**Implications** (answering review §2.2):
1. **B1–B3 (≥ 3.7 µm) are essentially shared signal** (≥ 95% coherent): tissue architecture and nuclei must be preserved exactly.
2. **B4 (1.8–3.7 µm, chromatin scale) is ≈ 83% shared:** preserve it, with a small scanner‑specific part.
3. **B5 (0.9–1.8 µm) is ≈ 10% shared between scanners imaging the same glass.**
   - At this scale the two scanners mostly do not record the same spatial pattern: noise, compression, demosaicing, sharpening and focus differences.
   - Whether any of it is biology captured by one scanner and missed by the other is unidentifiable without repeat scans (review §2.3; the user is checking scanner access).
   - Practical consequence: **B5 content cannot be claimed as biological signal in any one scan.** Rendering a target scanner's B5 texture is legitimate *profile simulation*. A harmoniser should neither invent B5 nor treat source B5 as biology.
   - This also explains why every MSE μ shrank B5: there is almost no shared signal to predict.
- **Caveats:**
  - Measured on 0.44 µm/px crops, so B5 sits next to Nyquist; native‑resolution data may differ.
  - OD‑sum channel only.
  - These per‑bin medians weight the high‑frequency end of B5 heavily, so they are not directly comparable with step 0b's power‑weighted innovation fractions (B5 0.26–0.61).
- **Lesson L1.41:** check coherence (LTI‑invariant) before attributing residual power to "texture". It separates misregistration, optics and non‑shared content in one inexpensive step.

### R8.3 — 2026‑12‑07 — E09 feature adapter: F1 FAIL, F2 PASS, F3 FAIL → not adopted; strong external retrieval gain noted

- **λ:** 5‑fold CV picked λ = 0.1 (the grid's lower edge) for all three encoders; the design‑CV Jaccard was 0.82–0.83 there.
- **F1 — PLISM test, E09‑lin vs Reinhard:** **FAIL 0/3.**
  - top‑10 vs Reinhard: H‑optimus‑1 +0.054 [0.018, 0.102], UNI2‑h +0.041 [0.003, 0.069], Virchow2 +0.064 [0.041, 0.092], all CI > 0.
  - But Jaccard vs raw is 0.73 / 0.74 / 0.76, against the required Reinhard − 0.05 = 0.75 / 0.75 / 0.83.
- **F2 — SCORPION (locked; adapter fitted on PLISM only), top‑1:** **PASS 2/3.**

  | Encoder | Raw | Reinhard | E09‑lin | E09‑lin vs Reinhard |
  |---|---|---|---|---|
  | H‑optimus‑1 | 0.808 | 0.838 | **0.884** | +0.046 [0.038, 0.055] |
  | UNI2‑h | 0.769 | 0.899 | 0.825 | −0.074 (above raw) |
  | Virchow2 | 0.354 | 0.440 | **0.601** | +0.161 [0.147, 0.173] |

- **F3 — collapse check:** **FAIL.** Variance ratio 0.65 / 0.55 / 0.69 and effective rank 0.82 / 0.83 / 0.86, against ≥ 0.9 required.
  - Some variance loss is the intended removal of scanner variance, but the pre‑registered threshold stands.
- **Exploratory (not gated): E09‑lin on top of Reinhard is best everywhere.**
  - SCORPION top‑1: 0.893 / 0.924 / 0.660, all above Reinhard (CI > 0).
  - PLISM top‑10 vs Reinhard: +0.067 / +0.096 / +0.077.
  - But Jaccard vs raw is lower still (0.71 / 0.70 / 0.74; SCORPION 0.59 / 0.55 / 0.50).
- **E09‑off** (known‑scanner mean offset) keeps Jaccard = 1 but loses to Reinhard on top‑10 (−0.03 / −0.06 / +0.00). A pure mean shift is not enough.
- **Compared with SSP (2026‑11‑18):** similar retrieval gain (+0.04 to +0.06 vs Reinhard), with slightly better neighbourhood preservation (0.73–0.76 vs 0.68–0.69). It still breaks the neighbourhood rule.
- **Verdict:** not adopted. Retrieval‑only gains come with neighbourhood distortion, and biology (STHELAR cell tokens) is untested.
- **Lessons:**
  - **L1.42:** 15‑NN Jaccard depends on the number of points. Calibrating λ on CV folds (≈ 1/5 of the locations) overestimated Jaccard: 0.83 in CV vs 0.73 on the full test set. Calibrate neighbourhood constraints at the evaluation set size, or use a size‑invariant measure such as rank correlation of distances.
  - **L1.43:** the optimum at the grid edge (λ = 0.1) means the grid was too narrow. Extend it before concluding.
- **Next if pursued:** a variance‑preserving objective (VICReg‑style) or a constraint on between‑location distances, a token‑level adapter, and the STHELAR probe.

### R7.3 — 2026‑12‑07 — VMR v1 result (target S60; P = unseen source): V3, V4, V5 PASS; V1, V2 FAIL → not yet adopted; most promising model so far

**Run.** 30,000 steps, 57 min, 2.0 GB, final loss 0.049.
- Two early loss spikes (538 at step 1,000, 6.1 at step 3,500) recovered. Add an LR warm‑up/clip review, **L1.44**.
- Outputs: `fig_aisn/vmr_v1_*`.

**Gates** (raw VMR / colour‑anchored VMR; v1 thresholds as pre‑registered):

| Gate | VMR | VMR anchored | Criterion | Comparators |
|---|---|---|---|---|
| **V1** power ratio vs real target, B1–B5 | 1.00 / 1.01 / 0.99 / 0.93 / **0.74** ✗ | 0.98 / 0.99 / 0.97 / 0.90 / **0.72** ✗ | all in [0.8, 1.25] | μ_v5 B5 0.59 (seen) / 0.40 (P) |
| **V2** correspondence pass rate (seen / P) | 91.5% / 92.3% ✗ | 91.9% / 93.1% ✗ | ≥ 95% | μ_v5 88.8% / 79.0%; Reinhard 99.8% / 100% |
| **V3** nuclear Dice vs *real target*, gain over source | **+0.063** ✓ (0.860 vs 0.775) | +0.061 ✓ | ≥ 0 | μ_v5 0.852 |
| **V4** ΔE to real target, nuclei / pale | **1.86 / 0.80** ✓ | 1.78 / 1.38 ✗ (pale) | < Reinhard 2.80 / 1.10 | |
| **V5** overlap mean ΔE, median / p95 | 0.90 / 1.60 ✓ | **0.27 / 0.66** ✓ | < 1.0 / < 2.0 | |

**By source** (VMR): correspondence pass rate and ΔE nuclei / pale vs Reinhard

| Source | Pass rate | VMR ΔE nuclei / pale | Reinhard ΔE nuclei / pale |
|---|---|---|---|
| S210 | 99% | 1.6 / 0.6 | 1.8 / 0.7 |
| S360 | 98% | 1.6 / 0.7 | 2.8 / 1.4 |
| SQ | 100% | 1.6 / 0.7 | 1.7 / 0.6 |
| **P (unseen)** | 92% | 3.2 / 2.1 | 4.7 / 2.5 |
| **GT450** | **69%** | 2.1 / 0.9 | 5.9 / 1.7 |

- Log2 sharpness vs real target: VMR −0.28 (seen), −0.76 (P); μ_v5 −0.47 / −0.84; the raw source +1.0 / −0.26.
- **Visual** (`vmr_v1_visual_P_130`, `_GT450_572`): the VMR output is very close to the real S60 scan: same cells, crisper than μ, correct colour on the unseen scanner P.

**Verdict.**
- **V1 FAIL:** B5 at 0.74 is still softer than the real target, though better than every μ.
- **V2 FAIL:** 91.5–93.1%, mainly GT450 at 69%.
  - Caveat already accepted in R7.2: the v1 rule combines two independent 5th percentiles, so real rescans themselves would pass only ≈ 90% jointly. The 95% bar is mis‑specified, but it stays as pre‑registered.
  - GT450's 69% is a genuine outlier: GT450 has the most extra fine detail of all sources (identity B5 power 2.8× the target), and the structure correlation drops when it is removed.
- **V3–V5 PASS:**
  - VMR nuclei match the *real* S60 scan better than the source nuclei do (no net hallucination at the nucleus level).
  - Colour beats Reinhard, including on the unseen P.
  - Patch colour is consistent; the anchored variant is 3× tighter, but at a cost in pale‑tissue colour (anchor trade‑off).
- **Decision per R7.0:** V2 failed, so "reduce freedom before anything else". This matches the review's residual‑flow recommendation, so the next VMR is **VMR‑R** (residual flow on a frozen anchor; tournament E07/E08) under the v2 protocol. V1 failure → more steps or capacity, to be tested after V2 is addressed.
- **Lessons.**
  - **L1.45:** sampling (flow) instead of regression closed most of the sharpness gap (B5 0.59 → 0.74; sharpness −0.47 → −0.28) *and* improved nuclear agreement with the real target (0.852 → 0.860). Realism and fidelity were not in conflict here at the nucleus scale.
  - **L1.46:** regional colour anchoring buys patch consistency (ΔE 0.90 → 0.27) at the cost of pale‑tissue colour accuracy (0.80 → 1.38). A slide‑level quantile map is too crude a colour model; anchor to a better deterministic colour map instead (e.g. VMR's own slide‑averaged low‑pass, or μ's colour path).

### R7.4 — 2026‑12‑07 — V2 failure diagnosed (post hoc, exploratory): VMR corresponds to its source as well as real rescans do

**Script:** `logs/vmr_fail_breakdown.py`. The v1 rule applied to *real same‑glass pairs* (raw source vs real S60) passes only **90.3%** overall.

| Source | Real rescan pass rate | VMR pass rate | μ_v5 pass rate |
|---|---|---|---|
| GT450 | 62.9% | 69% | 90% |
| P | 91.9% | 92% | 79% |
| S210 | 100% | 99% | 89% |
| S360 | 97.2% | 98% | 92% |
| SQ | 99.6% | 100% | 85% |

- **VMR failures are mainly nuclear Dice** (GT450: 23% of patches). μ_v5's failures are mainly structure correlation (11–21%), consistent with its blur.
- **Interpretation (post hoc; does not change the v1 verdict):** under the v1 metrics, VMR's correspondence to its source is **non‑inferior to a real rescan of the same glass, for every source scanner**. V2's 95% bar exceeded the real‑rescan ceiling. This is the joint‑calibration flaw the reviewer identified (R7.2).
- **Consequence:** the "reduce freedom" trigger (R7.0) was fired by a mis‑specified gate.
  - VMR‑R is still built, as the review's required comparator (L1.38). It is no longer framed as a fix for V2.
  - V1 (B5 softness) is a genuine shortfall, so VMR v1b gets longer training.
- **Lesson L1.47:** always report the gate's pass rate on *real* data (rescans) next to the model's. A threshold that real data fail is not a fidelity criterion.

### R9.0 — 2026‑12‑07 — Pre‑registration: v2 evaluation protocol + tournament round 1 (before any v2 result)

**Entrants** (identical data, split, target S60, P unseen):
- E06 = VMR v1;
- **E06b** = VMR v1b, the same model trained for 60,000 steps;
- **E07** = VMR‑R, a residual flow on a frozen anchor $b$ = μ_v5_loP (trained on the same 5 scanners, so P is unseen by both): $y = b + \hat r$, no projection;
- comparators: μ_v5_loP (anchor alone), Reinhard, raw.
- E03 and E09 are reported separately: E09 failed in R8.3; E03 comes in round 2.

**v2 metrics** (`scripts/39_vmr_v2_eval.py`, on saved validation outputs):

| # | Metric | Definition |
|---|---|---|
| M1 | **Rescan‑calibrated correspondence** | Validation cores are split into calibration and test halves by core. On the calibration half, a common quantile *q* is chosen for both metrics (structure r, nuclear Dice) so that **real‑pair joint acceptance = 95%**. Applied unchanged to the test half. Reported per source next to the real‑pair rate. |
| M2 | **Nucleus instance matching** | Connected components of the nuclear mask (≥ 8 px); a match needs centroid distance ≤ 3 px (1.3 µm). Precision and recall of output vs source and of output vs real target. |
| M3 | **Morphometry** of matched nuclei | Median absolute relative change in area and eccentricity, output vs source; real‑pair value reported alongside. |
| M4 | **Shared‑band coherence** | Per tile, complex correlation of the OD spectrum between output and source in B1–B4 (the ≥ 83%‑shared bands, R8.2). |
| M5 | **Sharpness / profile** | Power ratio per band vs real target (as v1). |
| M6 | **Colour** | Compartment ΔE76 to real target (as v1). |

**Pass rule** (per entrant, P = unseen):

| Criterion | Pass if |
|---|---|
| (i) | M1 pass rate ≥ real‑pair rate − 2 percentage points **for every source** |
| (ii) | M2 recall vs source ≥ real‑pair recall − 0.02 **and** precision ≥ real‑pair precision − 0.02 (median over sources) |
| (iii) | M3 area change ≤ real‑pair area change |
| (iv) | M4 coherence ≥ real‑pair coherence in B1–B3 |
| (v) | M5 B1–B4 in [0.8, 1.25]; B5 reported (target‑profile texture; R8.2 shows B5 is ~10% shared) |
| (vi) | M6 nuclei and pale ΔE < Reinhard |

**Selection.** Among entrants passing (i)–(vi), the winner is the one with the lowest median nuclei ΔE; a tie within 0.2 ΔE goes to the simpler model (E07 counts as simpler than E06). The winner proceeds to the external (SCORPION), STHELAR and WSI determinism tests.
- **WSI determinism test (pre‑registered now, run on the winner):** same hashed noise; 3 grid shifts including non‑multiples of 8. Pass if p99.9 |Δ| ≤ 2 grey levels against a monolithic reference.

### R9.1 — 2026‑12‑07 — v2 protocol, first entrant scored (E06 = VMR v1): passes 5/6, fails (iii) nuclear area

- **Calibration:** joint quantile q = 0.024 gives 95% real‑pair acceptance on the calibration half. Thresholds: structure r ≥ 0.957, nuclear Dice ≥ 0.415.

**(i) M1 pass rate** (test half), per source:

| Source | GT450 | P | S210 | S360 | SQ |
|---|---|---|---|---|---|
| **VMR v1** | 0.83 | 0.98 | 1.00 | 0.98 | 1.00 |
| **Real rescan** | 0.79 | 0.92 | 1.00 | 0.97 | 0.99 |
| μ_v5_loP | 0.86 | **0.80** | 0.99 | 1.00 | 0.97 |
| Reinhard | 0.98 | 1.00 | 1.00 | 1.00 | 1.00 |

VMR ✓ (≥ rescan − 2 points for every source); μ ✗ (P).

**Other criteria** (median over sources):

| Criterion | VMR v1 | Real rescan | μ_v5_loP | Reinhard |
|---|---|---|---|---|
| (ii) nucleus instances vs source, precision / recall | 0.71 / 0.78 ✓ | 0.72 / 0.76 | | |
| — vs the real target scan, precision / recall | **0.81 / 0.83** | | 0.80 / 0.79 | 0.76 / 0.68 |
| **(iii) matched‑nucleus area change** | **0.250 ✗** | 0.219 | 0.224 ✗ | 0.0 |
| — eccentricity change | 0.065 | 0.072 | | |
| (iv) coherence with source, B1/B2/B3 | 0.987 / 0.986 / 0.981 ✓ | 0.985 / 0.984 / 0.975 | | |
| — B4 / B5 | 0.957 / 0.75 | 0.92 / 0.57 | | |
| (v) power vs real target, B1–B4 | 0.99 / 0.99 / 1.01 / 0.96 ✓ | | | |
| — B5 | 0.78 | | 0.89 | 1.97 |
| (vi) ΔE nuclei / pale | **1.63 / 0.68** ✓ | | 3.17 / 0.97 | 2.80 / 1.36 |

**Interim reading** (the round is final only when E06b and E07 are scored):
- VMR v1 is as faithful as a rescan on correspondence, instances and coherence. It is **closer to the real target scan's nuclei than any other method** (instance precision / recall 0.81 / 0.83), and has the best colour.
- Its one failure is nuclear area: matched masks change 25% vs 22% for a rescan.
  - Possible causes: the nuclear mask is a top‑10%‑OD threshold, so it is sensitive to the nuclear darkness the target profile imposes; or genuine boundary softening at B5 (power 0.78).
  - Under the pre‑registered rule this is a **fail**.
- The v2 rule does not let a nuclear‑area change larger than a rescan's pass, even though the rescan itself changes area by 22% (mask‑definition sensitivity).
  - An OD‑threshold‑free segmentation (independent segmenter, as the review asks in §5.1) is required before area claims in either direction. It is added to round 2.

### R9.2 — 2026‑12‑07 — Tournament round 1 result: **E07 VMR‑R wins** (only entrant passing all six v2 criteria)

**Runs.**
- VMR‑R: 30,000 steps, 62 min.
- v1b: 60,000 steps, 113 min.
- Both had transient loss spikes that recovered (VMR‑R 59 at step 3,000 and 120 at step 23,000; v1b the same early spikes as v1). L1.44 stands: add gradient‑clip and warm‑up review.

**v2 protocol** (`fig_aisn/vmr_v2_gates.json`, `vmr_v2_summary_by_source.csv`):

| Criterion | VMR‑R (E07) | VMR v1b (E06b) | VMR v1 (E06) | Real rescan | μ_v5_loP | Reinhard |
|---|---|---|---|---|---|---|
| (i) M1, every source ≥ rescan − 2 points | ✓ (GT450 0.81, P 0.99) | ✓ (0.86, 1.00) | ✓ (0.83, 0.98) | (0.79, 0.92) | ✗ (P 0.80) | ✓ |
| (ii) instances vs source, precision / recall | 0.73 / 0.77 ✓ | 0.73 / 0.79 ✓ | 0.71 / 0.78 ✓ | 0.72 / 0.76 | 0.75 / 0.78 | 0.98 / 0.97 |
| — vs real target, precision / recall | 0.81 / 0.83 | **0.82 / 0.84** | 0.81 / 0.83 | 1 / 1 | 0.80 / 0.79 | 0.76 / 0.68 |
| (iii) nuclear area change | **0.218 ✓** | 0.221 ✗ | 0.250 ✗ | 0.219 | 0.224 ✗ | 0.000 ✓ |
| (iv) coherence B1/B2/B3 vs source | 0.988 / 0.987 / 0.983 ✓ | 0.991 / 0.990 / 0.987 ✓ | ✓ | 0.985 / 0.984 / 0.975 | ✓ | ✓ |
| (v) power B1–B4 in [0.8, 1.25] | ✓ | ✓ | ✓ | — | ✓ | ✗ (B4 1.26) |
| — B5 power vs target | **1.00** | 0.91 | 0.78 | 1.00 | 0.89 | 1.97 |
| (vi) ΔE nuclei / pale < Reinhard | 1.49 / 0.63 ✓ | **1.43 / 0.61** ✓ | 1.63 / 0.68 ✓ | — | 3.17 / 0.97 ✗ | 2.80 / 1.36 |
| **PASS** | **✓** | ✗ (iii) | ✗ (iii) | — | ✗ | ✗ |

**Verdict.** **VMR‑R is the round‑1 winner** under the pre‑registered rule and proceeds to SCORPION (G2 of R5.0, + top‑1 ≥ raw), STHELAR (G3) and the WSI determinism test.

**Honest caveats.**
1. VMR‑R vs v1b is decided by criterion (iii) with a margin of 0.003 (0.218 vs 0.221, around the rescan's 0.219), using an OD‑threshold nuclear mask that changes by 22% between real rescans. On every other axis the two are within noise; v1b is marginally better on colour and on instances vs the real target. **This is effectively a tie, resolved by the rule.** Round 2 must use an independent segmenter (L1.48).
2. All three VMR variants are as faithful to the source as a real rescan on M1, M2 and M4, and closer to the real target scan than any non‑generative method. The generative approach is supported. The residual (anchored) parameterisation is the one that also matches the target's finest‑band texture exactly (B5 = 1.00).

**Lessons.**
- **L1.48:** a pass/fail criterion whose real‑data noise (22% area change between rescans) is ~70× larger than the margin deciding the outcome (0.003) is not discriminative. Report such outcomes as ties and fix the metric before the next round.
- **L1.49:** anchoring the flow on a deterministic μ did not cost sharpness. It *fixed* B5 (0.78 → 1.00) at half the training steps of v1b, consistent with the review's argument that the generator should spend capacity only on the residual.
- **L1.50 (repeat of the R6.2 bug, different code path):** `receptive_radius` crashed under `torch.no_grad` for the U‑Net path too; the earlier fix only covered `BandOperator`. Fixed at the function entry for both paths. When fixing a bug, grep for every call path that shares the cause.

### R9.3 — 2026‑12‑08 — VMR‑R external tests: STHELAR biology (G3) **FAIL**; PLISM unseen‑pair harmonisation strong; SCORPION re‑run

**Operational failure first.**
- STHELAR (step 3) and SCORPION ran **concurrently** on the 10 GB GPU with the desktop apps: 9.8 / 10.2 GB used, 100% utilisation.
- Both thrashed for about 8 h; STHELAR was stuck on a 2‑minute encoding step. SCORPION was killed (PID 48528); STHELAR then finished, after 9.9 h in total. SCORPION was restarted alone.
- **L1.51:** never run two GPU jobs concurrently on the 10 GB card (WDDM silently spills to shared memory and slows ~100×). Chain them, and check `nvidia-smi` memory before launching.

**Step 3, VMR‑R (`aisn`) and its μ_v5_loP anchor (`aisn_mu`) → S60; unseen = AT2, P.**

| Encoder | PLISM GMH unseen pairs, top‑10 vs Reinhard (VMR‑R) | Jaccard vs raw (VMR‑R / anchor / Reinhard) | STHELAR ΔF1 vs raw, VMR‑R [95% CI] | STHELAR ΔF1, anchor | STHELAR ΔF1, Reinhard | Cell calls changed (VMR‑R / anchor / Reinhard) |
|---|---|---|---|---|---|---|
| H‑optimus‑1 | **+0.078** [0.034, …] | 0.61 / 0.64 / 0.80 | **−0.036** [−0.049, −0.024] | −0.016 | −0.001 | 17% / 13% / 6% |
| UNI2‑h | **+0.196** [0.142, …] | 0.61 / 0.63 / 0.80 | **−0.030** [−0.040, −0.021] | −0.013 | −0.008 | 13% / 10% / 4% |
| Virchow2 | **+0.060** [0.028, …] | 0.62 / 0.68 / 0.88 | **−0.051** [−0.076, −0.030] | −0.015 | +0.012 | 20% / 13% / 9% |

**Verdict.**
- **G3 FAIL for all three encoders.** VMR‑R is about 2–3× worse than its own anchor on the cell‑level probe.
- The cross‑scanner harmonisation of tile embeddings is the best of any method so far (PLISM unseen pairs, all CI > 0 vs Reinhard).
- Step‑3 rule: every encoder fails, on Jaccard and STHELAR.

**Interpretation** (exploratory; to be tested, not assumed):
1. **The cost comes from the generated residual, not the anchor.** The anchor alone costs −0.013 to −0.016; the residual adds −0.015 to −0.036 more.
   - The residual's main deliberate content is the target's **finest‑band texture** (B5 power 0.78 → 1.00 vs μ), which R8.2 showed is ≈ 90% *not shared* between scanners imaging the same glass.
   - Cell‑level probes trained on raw STHELAR evidently read that band.
   - This directly reproduces the user's original observation: cell‑level predictions are sensitive to fine texture perturbations.
2. **STHELAR is an out‑of‑distribution source for a PLISM‑trained renderer** (different scanner, staining, tissue types), and its probes are frozen on raw STHELAR. Any re‑rendering is a domain shift for them; even Reinhard to PLISM changes 4–9% of calls.
   - G3 therefore measures "harm to a model trained on the source domain". That is the harmonisation use case, which the review (§7) distinguishes from simulation.
3. **Consequence for the design:** a *harmonise* mode must not synthesise target B5 texture. Leave B5 as measured (source) or neutral, and spend generation only on shared bands B1–B4. A *simulate* mode may render the full profile. This is the reviewer's E08 constraint, now with a data‑driven band choice.

**Next (to pre‑register as R10.0 before running):** E08 band‑gated harmonise variants of VMR‑R (post‑hoc band replacement on saved outputs, so no retraining):
- (a) B5 taken from the anchor;
- (b) B5 taken from the source;
- (c) B4 and B5 taken from the source.

Each is scored on the v2 protocol + STHELAR G3 + SCORPION G2.

### R9.4 — 2026‑12‑08 — VMR‑R on SCORPION (G2): FAIL, but no longer below raw; synthetic fine texture on detail‑free inputs

Run alone after the R9.3 incident: 87 min. Same‑region cross‑scanner retrieval:

| Encoder | Raw | Reinhard | Anchor μ_v5_loP | VMR‑R | VMR‑R − Reinhard [95% CI] | VMR‑R − raw [95% CI] |
|---|---|---|---|---|---|---|
| H‑optimus‑1 | 0.808 | **0.838** | 0.745 | 0.801 | −0.037 [−0.051, −0.025] | −0.007 [−0.019, 0.004] |
| UNI2‑h | 0.769 | **0.899** | 0.880 | 0.887 | −0.012 [−0.025, 0.001] | +0.118 |
| Virchow2 | 0.354 | **0.440** | 0.327 | 0.389 | −0.051 [−0.062, −0.040] | +0.035 [0.022, 0.049] |

- **ΔE between scanners, nuclei / pale:** VMR‑R 5.56 / 2.41; Reinhard 4.98 / 4.09; anchor 9.25 / 2.69. Nuclei: VMR‑R − Reinhard = +0.21 [−0.07, +0.47], not significant. Pale: −1.48 [−1.77, −1.21], VMR‑R better.
- **Jaccard vs raw:** VMR‑R 0.38 / 0.40 / 0.30; anchor 0.51 / 0.52 / 0.43; Reinhard 0.63 / 0.61 / 0.56.
- **Log2 sharpness vs raw input** (AT2 / DP200 / GT450 / P1000 / Philips): VMR‑R −0.50 / +0.38 / +0.97 / +0.64 / **+1.56**.
  - The anchor blurs (−1.76 to +0.16); VMR‑R then *adds* fine detail beyond the input.
  - SCORPION inputs are 0.78 µm/px JPEG upsampled to 0.44 µm/px, so they contain no B5 content (A5.1). **Any B5 in VMR‑R's output on SCORPION is synthesised.** The blurriest input (Philips) receives the most.

**Verdict.**
- **G2 FAIL:** 0/3 encoders beat Reinhard, and nuclei ΔE is not below Reinhard.
- The pre‑registered addition "top‑1 ≥ raw" **passes** (3/3), the first generative/learned model to do so on SCORPION. The generative residual recovers what the blurring anchor lost: +0.06 / +0.01 / +0.06 top‑1 over the anchor.
- **Combined with R9.3**, the evidence points one way: **target‑profile fine texture synthesised on top of the input is what costs biology and neighbourhoods.** On SCORPION it is pure invention, because the input has no B5.
- **Lesson L1.52:** a generative renderer must know the *source's* supported bandwidth. Generating texture beyond the source's resolution limit is simulation, not harmonisation, and must be switchable off.

### R10.0 — 2026‑12‑08 — Pre‑registration: E08 "harmonise mode" (band‑gated VMR‑R; post‑hoc, no retraining)

**Variants** of VMR‑R outputs $y$. Bands are à‑trous detail bands in linear intensity; level 0 ≈ B5 (0.9–1.8 µm), level 1 ≈ B4 (1.8–3.5 µm). $a$ = anchor μ_v5_loP output, $x$ = source:

| Variant | Definition | Meaning |
|---|---|---|
| **hmA** | $y - \text{band}_0(y) + \text{band}_0(a)$ | finest band from the deterministic anchor (no synthesis at B5) |
| **hmB** | $y - \text{band}_0(y) + \text{band}_0(x)$ | finest band as measured by the source scanner |
| **hmC** | $y - \sum_{j \le 1} \text{band}_j(y) + \sum_{j \le 1} \text{band}_j(x)$ | B4 and B5 as measured |

**Evaluated on:**
- PLISM v2 protocol, criteria (i)–(iv) and (vi). Criterion (v) is reported only: B5 is deliberately not matched to the target.
- STHELAR G3 (ΔF1 vs raw, CI lower > −0.01 for ≥ 2/3 encoders).
- SCORPION G2 (top‑1 vs Reinhard CI > 0 for ≥ 2/3 encoders, and ≥ raw for all; nuclei and pale ΔE < Reinhard).

**Decision rule.**
- **Harmonise‑mode default:** the variant passing v2 **and** G3, preferring the one that also passes G2; ties go to the lowest |STHELAR ΔF1|.
- **If none passes G3:** the cell‑probe loss is not caused by B4/B5 synthesis alone. Next suspects are the B1–B3 colour/contrast mapping and the PLISM→STHELAR domain gap; test the anchor‑free pipeline (Reinhard + VMR residual) next.
- The full VMR‑R stays as **simulate mode**. Its realism gates (v2 incl. B5 = 1.00) passed in R9.2.

**Order:** PLISM v2 (CPU), then STHELAR encode + probe (GPU), then SCORPION encode + stats (GPU). Strictly sequential (L1.51).

**User direction (2026‑12‑08, after the visual review):** "crisp images does look good for a human, but our goal is that it works well computationally."
- The primary objective is therefore the computational endpoints: cross‑scanner consistency, STHELAR cell‑level biology, molecular prediction. Visual crispness is secondary.
- The user observed that Reinhard looks sharpest. Explained: its Lab contrast gain amplifies fine detail and noise (B5 power 1.97× the real target), so it is not more faithful.

### R10.1 — 2026‑12‑08 — Harmonise variants: PLISM v2 and STHELAR G3 (SCORPION pending)

**PLISM v2:** **hmA PASS** (all six criteria); hmB and hmC FAIL (i) on GT450.

| Variant | M1 GT450 | B5 power | Coherence B4 / B5 vs source | ΔE nuclei | Nuclear area change |
|---|---|---|---|---|---|
| hmA | 0.83 | 0.75 | 0.978 / 0.837 | 1.73 | 0.216 |
| hmB | **0.49** | 1.96 | 0.983 / 0.943 | 2.06 | 0.143 |
| hmC | **0.22** | 2.24 | 0.985 / 0.947 | 3.95 | 0.103 |

- Putting GT450's own extra fine detail back (hmB/hmC) breaks nuclear‑mask correspondence for GT450 sources. GT450's B5 is about 2.8× the target's, so the real S60 nuclei no longer match.

**STHELAR G3** (ΔF1 vs raw; H‑optimus‑1 / UNI2‑h / Virchow2):

| Condition | ΔF1 | Cell calls changed |
|---|---|---|
| Reinhard | −0.001 / −0.008 / +0.012 | 6 / 4 / 9% |
| μ anchor | −0.016 / −0.013 / −0.015 | 13 / 10 / 13% |
| VMR‑R | −0.036 / −0.030 / −0.051 | 17 / 13 / 20% |
| hmA | −0.022 / −0.022 / −0.031 | 14 / 11 / 16% |
| hmB | −0.022 / −0.024 / −0.033 | 12 / 10 / 13% |
| hmC | −0.017 / −0.021 / −0.035 | 11 / 9 / 13% |

**G3 FAIL for every variant**: every CI lower bound is below −0.01.

**Reading.**
1. **Removing B5 synthesis recovers ≈ 40% of the cell‑probe loss** (−0.036 → −0.022 for H‑optimus‑1), confirming R9.3's mechanism. The remainder is *not* B4/B5.
2. **Even the deterministic anchor fails G3**, and every spatial (non‑pointwise) method changes 9–20% of cell calls. Only Reinhard, which is pointwise and preserves all structure, is neutral.
   - So the residual loss comes from B1–B3 / colour‑contrast re‑mapping, and the frozen probes trained on raw STHELAR penalise any appearance change.
   - This is the "next suspects" branch of R10.0.
3. **G3 measures only the cost of harmonisation** (a single‑scanner set with probes frozen on raw), never its benefit (cross‑scanner transfer). With the user's priority being computational performance (above), the decisive experiment must measure **net** benefit: probes trained on scanner A, tested on scanner B, with and without harmonisation. Proposed as R11.

- **Lesson L1.53:** a "non‑inferiority on the source domain" gate can only ever favour identity‑like transforms. Pair every cost gate with a benefit gate on a cross‑domain task before deciding.

### R10.2 — 2026‑12‑08 — Pre‑registration: G3b "information retained" (user: "we should not consider the cell type labels as gold standard"; approved "yes")

**Why.**
- G3 (ΔF1 with probes frozen on raw) makes raw the reference by construction.
- "Cell calls changed" measures departure from raw, not correctness.
- The STHELAR RNA‑derived cell‑type labels are imperfect.

**G3b design** (`scripts/41_g3b_refit_probe.py`):
- For each encoder and each condition, a **probe is refitted on that condition's own** exemplar cell embeddings.
  - Section‑grouped cross‑validation: leave‑one‑section‑out over the STHELAR exemplar sections.
  - Same classes, same linear probe and C as the frozen pipeline (median of the per‑fold Cs).
- Scored as macro‑F1 vs the RNA‑derived labels on held‑out sections.
- The quantity is **how much cell‑type information the images still carry**, with no advantage to raw. Label noise is identical across conditions (same cells), so paired differences are interpretable as relative information content, not absolute biological truth.
- **Conditions:** raw, Reinhard, μ anchor, VMR‑R, hmA, hmB, hmC.
- **Statistic:** paired difference vs raw, bootstrapped over sections.

**Pass rule.** G3b passes if the condition's own‑probe ΔF1 vs raw has CI lower > −0.01 for ≥ 2/3 encoders.

**Interpretation, fixed now.**

| G3 | G3b | Interpretation |
|---|---|---|
| Fail | Pass | The normaliser *changes appearance* that raw‑trained models depend on, but *keeps* the information; models need retraining/adaptation, not a different normaliser |
| Fail | Fail | Information is lost |

The cross‑scanner net benefit is tested separately (R11).

### R10.3 — 2026‑12‑08 — G3b result: information IS lost, and the loss sits in the deterministic anchor (+ B5 synthesis)

**Own‑probe macro‑F1 change vs raw** (leave‑one‑section‑out refit per condition; [lower CI]):

| Condition | H‑optimus‑1 | UNI2‑h | Virchow2 | G3b |
|---|---|---|---|---|
| Reinhard | −0.001 [−0.006] | +0.000 [−0.002] | −0.006 [−0.016] | **PASS** |
| μ anchor (μ_v5_loP) | −0.019 [−0.029] | −0.008 [−0.016] | −0.021 [−0.031] | FAIL |
| VMR‑R | −0.032 [−0.041] | −0.017 [−0.028] | −0.034 [−0.049] | FAIL |
| hmA | −0.019 [−0.025] | −0.008 [−0.014] | −0.019 [−0.029] | FAIL |
| hmB | −0.018 [−0.026] | −0.009 [−0.016] | −0.021 [−0.032] | FAIL |
| hmC | −0.020 [−0.027] | −0.009 [−0.015] | −0.017 [−0.027] | FAIL |

**Verdict** (per R10.2's table): G3 Fail + G3b Fail → **cell‑type information is lost**, not merely re‑encoded.

**Attribution** (exploratory, but sharp):
- **hmA ≈ anchor** (differences ≤ 0.002), so the generated B1–B4 residual neither adds nor removes cell‑type information. **The loss is introduced by the deterministic MSE anchor μ** (blur; R9.4: −0.4 to −1.8 log2 sharpness on out‑of‑domain inputs).
- The generator cannot restore what the anchor removed; it only makes it look plausible.
- Full VMR‑R loses an extra ≈ 0.01–0.015 through **B5 synthesis**.
- Reinhard (pointwise) loses nothing.
- **This reverses the review's assumption that a conservative anchor protects biology.** On out‑of‑domain inputs, the MSE anchor is the lossy step.

**Lessons.**
- **L1.54:** a frozen‑probe gate (G3) cannot distinguish "information lost" from "appearance changed". Refit‑per‑condition (G3b) can, and it localised the loss to one component in one run. Use both, always.
- **L1.55:** anchoring a generator on a lossy deterministic model caps fidelity at the anchor's. Anchors must be information‑preserving: pointwise colour maps (Reinhard‑like), or the source itself.

**Next (to pre‑register as R10.4):** anchor‑free, information‑preserving variants, cheapest first.
- (a) **VMR v1b** (no anchor; conditioned on the full‑resolution source) on STHELAR, as is and with B5 from source (v1b‑hmB).
- (b) **VMR‑R retrained with a Reinhard anchor** (pointwise, G3b‑neutral) instead of μ.

All scored on G3 + G3b + PLISM v2 + SCORPION G2.

### R10.4 — 2026‑12‑08 — Pre‑registration: anchor‑free VMR on STHELAR (step a)

**Conditions:**
- **v1b:** VMR v1b, the full flow conditioned on the source, no anchor, 60k steps, P unseen.
- **v1b‑hmB:** v1b with à‑trous level 0 (≈ B5) taken from the source.

**Tests:**
- STHELAR G3 (frozen) and G3b (refit) as R10.2;
- PLISM v2 (v1b already scored: FAIL on (iii), a tie case per L1.48; v1b‑hmB new);
- SCORPION G2 only if G3b passes.

**Decision.**
- If v1b or v1b‑hmB passes G3b, the anchor was the cause (L1.55 confirmed) → **anchor‑free VMR is the harmonise candidate**, and step (b) is unnecessary.
- If both fail G3b → information loss is intrinsic to PLISM‑trained re‑rendering of out‑of‑domain inputs → step (b), plus training on more diverse sources (SCORPION train split / more stains).

### R10.5 — 2026‑12‑08 — Harmonise variants on SCORPION (G2): **hmA beats Reinhard on all three encoders** (first method ever); G2 fails only on nuclear ΔE

**Same‑region cross‑scanner top‑1** (95% CI vs Reinhard):

| Encoder | Raw | Reinhard | VMR‑R | **hmA** | hmA − Reinhard | hmB | hmC |
|---|---|---|---|---|---|---|---|
| H‑optimus‑1 | 0.808 | 0.838 | 0.801 | **0.853** | +0.015 [0.003, 0.025] | 0.786 | 0.601 |
| UNI2‑h | 0.769 | 0.899 | 0.887 | **0.930** | +0.031 [0.022, 0.042] | 0.865 | 0.725 |
| Virchow2 | 0.354 | 0.440 | 0.389 | **0.495** | +0.055 [0.042, 0.068] | 0.382 | 0.225 |

**hmA other metrics:**
- G2a: 3/3 ✓.
- ≥ raw: 3/3 ✓.
- ΔE nuclei 5.44 vs Reinhard 4.98 ✗; pale 2.40 vs 4.09 ✓.
- Jaccard vs raw 0.44 / 0.45 / 0.39 (Reinhard 0.63 / 0.61 / 0.56).
- Sharpness vs raw: −1.37 (AT2) to +0.60 (Philips); the most uniform spread of any method.

**Verdict.** G2 FAIL (nuclear ΔE criterion), but **G2a passes for the first time in the project**, for all encoders and with margins above Reinhard.

**Reading.**
1. **The finest band is where scanner identity lives.**
   - Replacing it with a *common deterministic* version (hmA) gives the best cross‑scanner consistency.
   - Keeping the source's own B5 (hmB) or B4 + B5 (hmC) preserves the scanner signature and collapses retrieval (hmC Virchow2 0.225).
   - Synthesising the target's B5 (VMR‑R) is in between.
   - This matches R8.2: B5 is ≈ 90% scanner‑specific.
2. **Combined with G3b (R10.3) there is a trade‑off.**
   - hmA loses ≈ 0.02 of own‑probe cell‑type F1 on STHELAR.
   - hmB and hmC lose the same amount *despite keeping the source's fine bands*. So **the STHELAR information loss is not in B4/B5 at all, but in B1–B3** of the μ‑anchored pipeline.
   - Hypothesis (H10.5; to test): μ's content‑ and slide‑statistics‑conditioned tone mapping compresses colour/intensity differences that distinguish cell types (e.g. nuclear darkness of lymphocytes vs epithelium). This is the reviewer's warning that slide statistics encode tissue composition.
   - Reinhard's global pointwise map loses nothing.
3. **Design implication.**
   - Best computational recipe so far = information‑preserving coarse/colour mapping (global, pointwise) + a deterministic common finest band.
   - The generative model's job is then the *mid* bands only, conditioned on the source.
   - The anchor‑free v1b test (R10.4, running) and a Reinhard‑anchored variant will tell whether the generator's B1–B4 can be made information‑neutral.
- **Lesson L1.56:** attribute losses band by band. hmA / hmB / hmC on the same outputs isolated where cross‑scanner consistency lives (B5) and where cell information was lost (B1–B3).

### R10.6 — 2026‑12‑08 — Anchor‑free v1b on STHELAR: G3 and G3b FAIL → **R10.3's attribution to the anchor is CORRECTED**

**Results (H‑optimus‑1 / UNI2‑h / Virchow2):**

| Condition | G3 ΔF1, frozen probe | G3b ΔF1, refit probe [lower CI] |
|---|---|---|
| v1b | −0.025 / −0.025 / −0.049 | −0.028 / −0.014 / −0.037 [−0.036 / −0.022 / −0.056] |
| v1b‑hmB | −0.019 / −0.018 / −0.019 | −0.019 / −0.008 / −0.023 [−0.026 / −0.015 / −0.033] |
| Reinhard (reference) | | −0.001 / 0.000 / −0.006 |

- **PLISM v2:** v1b FAILs (iii), a tie case as in R9.2; v1b‑hmB FAILs (i) on GT450 (0.59).

**Correction.**
- An anchor‑free generator conditioned directly on the full‑resolution source loses the **same** ≈ 0.02 cell‑type information as the μ‑anchored pipeline once B5 is restored (v1b‑hmB ≈ hmB ≈ hmA ≈ μ anchor).
- R10.3 said the loss "sits in the deterministic anchor". That is wrong: it is **common to every learned spatial model trained on PLISM** (μ_v5_loP, VMR v1b, VMR‑R) when applied to STHELAR. L1.55 is therefore downgraded to an unconfirmed hypothesis.
- Per R10.4's decision rule: both fail G3b → information loss is intrinsic to PLISM‑trained re‑rendering of these out‑of‑domain inputs.
- **Supports H10.5:** the loss is in B1–B3, where learned models apply content‑adaptive colour and contrast. Reinhard's global pointwise map is lossless.
- **Lesson L1.57:** an attribution drawn from one comparison (anchor vs anchor + residual) must be checked against an alternative architecture before it becomes a design rule. Here the next experiment overturned it within the hour.

### R10.7 — 2026‑12‑08 — Pre‑registration: band‑composite hybrids (post hoc, no retraining)

**Idea.** Take each band from the component that is safe for it:
- **B1–B3 colour/contrast:** from Reinhard (lossless on STHELAR, G3b).
- **B5:** from the deterministic common version (hmA's anchor B5, which carried the SCORPION gain).
- **B4:** from Reinhard (hmE) or from VMR‑R (hmD).

**Definitions** (à‑trous in linear intensity; $r$ = Reinhard output, $y$ = VMR‑R, $a$ = μ anchor; $d_j$ = level‑j detail band):

| Variant | Definition | Content |
|---|---|---|
| **hmD** | $r - d_0(r) - d_1(r) + d_1(y) + d_0(a)$ | Reinhard B1–B3 + generated B4 + common B5 |
| **hmE** | $r - d_0(r) + d_0(a)$ | Reinhard + common B5 (minimal; only B5 replaced) |

**Gates:**
- G3b (primary, information);
- G3;
- SCORPION G2a (top‑1 vs Reinhard, ≥ raw) and G2b;
- PLISM v2.

**Decision.**
- The harmonise‑mode candidate is the variant that passes **G3b** and has the best SCORPION top‑1.
- If hmE matches hmD, the generator adds nothing computationally in harmonise mode; VMR's value is then simulation, and that will be reported plainly.
- If neither passes G3b, the common B5 itself carries the loss.

### R10.8 — 2026‑12‑08 — Hybrids result: a clean consistency ↔ information trade‑off; no harmonise variant passes both G3b and G2a

**Results (H‑optimus‑1 / UNI2‑h / Virchow2):**

| Variant | G3b ΔF1 [lower CI] | G3b | SCORPION top‑1 − Reinhard | G2a | PLISM v2 |
|---|---|---|---|---|---|
| **hmE** (Reinhard + common B5) | −0.006 [−0.013] / −0.002 [−0.005] / −0.011 [−0.019] | FAIL (1/3; near miss) | +0.003 / +0.025 / −0.017 | FAIL (1/3) | FAIL (vi) colour ≈ Reinhard |
| **hmD** (Reinhard B1–B3 + generated B4 + common B5) | −0.014 / −0.007 / −0.016 | FAIL | **+0.013 / +0.048 / +0.025** | **PASS (3/3)** | FAIL (vi) |
| hmA (from R10.5) | −0.019 / −0.008 / −0.019 | FAIL | +0.015 / +0.031 / +0.055 | PASS | PASS |

- **Frozen‑probe G3** for hmE: −0.007 / −0.006 / +0.002 (Reinhard −0.001 / −0.008 / +0.012).
- **PLISM M1:** hmE and hmD have the highest correspondence of any learned variant (GT450 0.96 / 0.91), but their colour is Reinhard‑level, so (vi) fails by construction.

**Verdict:** no variant passes both G3b and G2a. Per R10.7, none passes G3b → **the common B5 itself costs a little cell information**: hmE − Reinhard ≈ −0.005 to −0.006.

**Synthesis (the main finding of R9–R10):**

| Component | Effect on cross‑scanner consistency | Effect on single‑scanner cell‑type information |
|---|---|---|
| Learned coarse colour/contrast mapping (B1–B3) | — | costs ≈ 0.015 (R10.6) |
| Common B5 | buys some | costs ≈ 0.005 |
| Generated B4 | buys more (hmD vs hmE: Virchow2 +0.042, UNI2‑h +0.022) | costs ≈ 0.007 |

- Every unit of scanner signal removed above the Reinhard level costs some single‑scanner cell‑type information. The ratio is favourable for hmD/hmA, unfavourable for VMR‑R and μ (both lose information *and* consistency).
- **Pareto front:** Reinhard → hmE → hmD → hmA. VMR‑R, μ and hmB are dominated.
- Whether a ≈ 0.013 F1 single‑scanner cost is worth a ≈ +0.03 cross‑scanner retrieval gain **cannot be decided from these two tests**. It needs the net cross‑scanner task test (R11), which is now the decisive experiment.

**Lessons.**
- **L1.58:** treat harmonisation as a Pareto problem. Report every variant on the (information retained) × (cross‑scanner consistency) plane, and drop dominated designs rather than searching for one that "passes everything".
- **L1.59:** compositing bands from different methods post hoc (no retraining) mapped the whole trade‑off in ≈ 1 h. Do this before training new architectures.

### R11a — 2026‑12‑08 — Pre‑registration: net cross‑scanner transfer on PLISM (user chose "plism, mitos")

**Task.**
- **Label:** TMA *core identity* on PLISM GMH **test** cores (tissue + patient identity). No tissue labels exist in the public release, so this is weak biologically. It is a genuine train‑on‑A / test‑on‑B task.
- **Split:** within each core, locations are sorted and alternated into train / test, so training and testing tiles differ.
- **Classifier:** standardised features + multinomial logistic regression (C = 0.1, fixed a priori, balanced class weights), trained on scanner A's training tiles and tested on scanner B's test tiles. All 42 ordered pairs of the 7 scanners (AT2 and P are unseen by every learned normaliser).

**Conditions:**
- raw;
- Reinhard (DSC pooled target, as in R3);
- μ anchor;
- VMR‑R;
- hmA, hmD, hmE (composited post hoc from the existing step‑3 test renders: Reinhard + VMR‑R + anchor).

**Primary metric.** Mean balanced accuracy over the 42 cross‑scanner pairs, with a core‑cluster bootstrap (1,000×) of the paired difference vs Reinhard and vs raw.

**Secondary metrics:**
- same‑scanner A→A accuracy (information retained);
- the **transfer gap** = same‑scanner − cross‑scanner accuracy.

**Decision rule.**
- The preferred harmonise variant is the one with the highest cross‑scanner accuracy whose CI vs Reinhard is > 0. Ties (|Δ| < 0.005) go to the variant with higher same‑scanner accuracy.
- If none beats Reinhard, then on this task scanner harmonisation beyond Reinhard yields no net benefit; that will be reported plainly.
- Feeds the R10 Pareto choice: the cost side is G3b, the benefit side is R11a.

**Backlog additions (2026‑12‑08):**
- **From natural‑image restoration models** (user question):
  - Real‑ESRGAN‑style randomised high‑order degradation pipeline as source‑side augmentation and scanner‑degradation simulator.
  - A continuous fidelity knob (CodeFormer *w* / SUPIR guidance style) to expose the R10 Pareto trade‑off as a user parameter instead of discrete hm variants.
  - NAFNet‑style conv backbone, only if a capacity test shows the need.
  - Stable Diffusion‑based restorers are rejected for harmonisation: lossy latent, natural‑image prior, attention vs tiling, licences.
- **From Sci Rep 2025 (Lewin + SwinIR):** Fourier notch removal of known periodic artefacts (JPEG 8 × 8 blocking, stitching / line patterns) as a safe input clean‑up for SCORPION‑type inputs.
- **MITOS‑ATYPIA‑14 access** (checked):
  - **Data:** same breast‑cancer frames on Aperio ScanScope XT (0.2455 µm/px) and Hamamatsu NanoZoomer 2.0‑HT (0.227 µm/px), as TIFF frames.
  - **Size:** training set = 11 slides × 2 scanners, ≈ 23 GB; 1,136 ×40 frames with consensus mitosis annotations and six atypia criteria (nucleoli, chromatin density, membrane, contour, nuclear size, anisonucleosis), plus 284 ×20 frames with atypia scores. Test set (≈ 8 GB) has no labels.
  - **Hosting:** public pCloud links from the challenge site.
  - **Licence:** not stated on the site (contest release); research‑use terms to confirm.
  - **Note:** frames are *not* pixel‑registered between scanners (different pixel size and framing), so per‑frame registration is needed. Mitosis coordinates are given per scanner, so labels exist on both, enabling a true cell‑level train‑on‑A / test‑on‑B task.

### R11a result — 2026‑12‑08 — PLISM core‑identity transfer: ceiling effect; no method beats Reinhard on ≥ 2/3 encoders (uninformative test)

**Setup:** 22 test cores; 486 train / 476 test locations per scanner; 42 cross pairs.

**Mean balanced accuracy, cross‑scanner** (same‑scanner in brackets):

| Condition | H‑optimus‑1 | UNI2‑h | Virchow2 |
|---|---|---|---|
| raw | 0.974 (0.979) | 0.961 (0.974) | 0.954 (0.956) |
| Reinhard | 0.973 (0.979) | 0.962 (0.974) | 0.956 (0.957) |
| μ anchor | 0.971 | 0.963 | 0.945 |
| VMR‑R | 0.968 | 0.960 | 0.944 |
| hmA | 0.970 | 0.964 | 0.948 |
| hmD | 0.975 | **0.969** | 0.952 |
| hmE | **0.977** | 0.966 | 0.952 |

**Difference vs Reinhard** [95% CI]:

| Condition | H‑optimus‑1 | UNI2‑h | Virchow2 |
|---|---|---|---|
| hmE | +0.002 [0.000, 0.004] | +0.002 [−0.002, 0.007] | −0.001 [−0.004, 0.002] |
| hmD | +0.001 | +0.003 [−0.001, 0.008] | −0.002 |
| VMR‑R | −0.004 [−0.008, −0.001] | −0.001 | −0.007 [−0.013, −0.002] |

**Verdict per R11a:** no condition beats Reinhard on ≥ 2/3 encoders. hmE does on 1/3 (H‑optimus‑1).

**But the test lacks sensitivity.** The task saturates: the raw transfer gap is only 0.003 / 0.013 / 0.003 (same‑scanner − cross‑scanner), so there is almost no scanner damage to repair, and all methods sit within ±0.007.
- Weak directional signal, consistent with R10.8: Reinhard‑based hybrids (hmE / hmD) ≥ Reinhard ≥ raw > μ / VMR‑R. The learned‑spatial pipelines lose a little; VMR‑R significantly vs Reinhard on two encoders.
- **Conclusion:** on an easy tile‑level task, nothing beyond Reinhard is needed, and VMR‑R slightly hurts. The decisive test must be **cell‑level and fine‑texture dependent**, where scanner damage is large: MITOS mitosis / atypia (R11b, download running).
- **Lesson L1.60:** before using a transfer task as the decider, check that the *raw* transfer gap is large enough to detect a repair. This one wasn't, so pilot the task on raw first.

### R12.0 — 2026‑12‑08 — Pre‑registration: can the generator *recover* real sharpness? (soft source → GT450, the sharpest scanner)

**User question:** "why can't a generative model bring back sharpness from a soft source?" Answer to be tested, not asserted.

**Setup** (`scripts/46_gt450_recovery.py`):
- **Data:** PLISM validation tiles (registered, same glass), sources S60 / P / S210 / S360 / SQ, target code **GT450**. The *real GT450 scan* is the ground truth.
- **Models:** VMR v1b (anchor‑free) and VMR‑R (anchor μ_v5_loP), 16 steps, **two noise seeds** each.
- **Spectral quantities per tile and band** (OD‑sum channel, Tukey window; complex coherence = |Σ X Y\*| / √(Σ|X|² Σ|Y|²) over the band's bins):
  - coh(gen, real GT450): does the generated detail match the true detail?
  - coh(source, real GT450): what the soft source already shares with the truth (baseline);
  - coh(gen seed 1, gen seed 2): how much of the output is determined by the input vs by noise;
  - power ratio gen / real GT450: is the output as sharp as GT450?

**Interpretation per band, fixed now** (bootstrap over validation cores):

| Outcome | Conclusion |
|---|---|
| coh(gen, real) − coh(source, real) > 0 (CI) | **genuine recovery**: the generator moves fine detail towards the true GT450 detail |
| Power ≈ real, coh(gen, real) ≤ coh(source, real), and low seed‑to‑seed coherence | **invented sharpness**: the right amount of detail, but not the true detail |

Reported for B3 / B4 / B5 and per source.

### R12.1 — 2026‑12‑08 — Result: **sharpness is invented, not recovered**, at B4/B5; a small genuine gain only at B3

**Median over 1,240 tiles** (5 sources × 248):

| Band | coh(source, real GT450) | coh(v1b, real GT450) | coh(VMR‑R, real GT450) | v1b − source [95% CI] | VMR‑R − source [95% CI] | seed‑to‑seed coh, v1b / VMR‑R |
|---|---|---|---|---|---|---|
| B3 (3.7–7 µm) | 0.976 | 0.980 | 0.977 | **+0.005 [+0.002, +0.009]** | +0.002 [−0.002, +0.006] | 0.99 / 0.99 |
| B4 (1.8–3.7 µm) | 0.921 | 0.907 | 0.892 | −0.014 [−0.016, −0.013] | −0.030 [−0.034, −0.026] | 0.96 / 0.93 |
| B5 (0.9–1.8 µm) | 0.647 | 0.606 | 0.557 | −0.034 [−0.046, −0.019] | −0.079 [−0.099, −0.053] | 0.77 / 0.66 |

**Soft‑source cases** (source B5 power < GT450's: S60 0.65×, P 0.52×):
- **S60:** B5 power raised to 0.96× (VMR‑R) / 0.75× (v1b), yet coh(gen, real GT450) **fell** from 0.568 to 0.393 / 0.490.
- **P:** power 0.52 → 0.76 / 0.64; coherence 0.546 → 0.483 / 0.503.

**Verdict** (per R12.0): **invented sharpness at B4 and B5** for both models. The generators reach GT450‑like power, but the added detail is *less* aligned with the true GT450 detail than the soft source is, and 25–35% of B5 varies with the noise seed. Only B3 shows a small genuine move towards the truth (v1b). This answers the user's question with data: below ≈ 3.7 µm, a soft scan does not determine the sharp scan's detail, and the generator supplies plausible texture.

**Caveat.** OD‑power ratios also reflect stain intensity: GT450 is pale, so the Hamamatsu sources show B4 power 2.5–3.3× GT450's. "Sharper" in the R12 sense is therefore cleanest for S60 and P.

- **Lesson L1.61:** realism (matching power / sharpness) and fidelity (coherence with the true scan) must be measured separately. Here they moved in opposite directions.

### R13.0 — 2026‑12‑08 — Pre‑registration: tournament round 2, five generative architectures (user selected all five)

**Common design** (derived from R9–R12):
- **Colour and coarse structure:** information‑preserving global Reinhard (Lab, slide statistics → S60 slide statistics), applied in the network's *input* and *output* path.
- **The generator produces only the B4 band** (à‑trous level 1, 1.8–3.7 µm), as a residual on top of Reinhard. B4 is ≈ 83% shared between scanners (R8.2), so this is re‑rendering, not invention.
- **Finest band (B5):** taken from the μ_v5_loP deterministic estimate, as in hmD/hmE (common, not synthesised).
- **Training:**
  - Same PLISM pairs, split and targets as VMR (train S210 / S360 / S60 / SQ / GT450; P unseen; target S60).
  - Source augmentation: texture‑only (blur / sharpen / noise / down‑up resampling, Real‑ESRGAN‑style randomised order). Tone is handled by Reinhard.
  - ≈ 30,000 steps per flow arm.

**Arms:**

| Arm | Model |
|---|---|
| **R2‑A aflow** | rectified flow on the scaled B4 residual, conditioned on source + Reinhard image; 16 Euler steps |
| **R2‑B cons** | R2‑A + cross‑scanner consistency loss: two scanners' images of the same glass, the same noise and t, endpoint B4 predictions pulled together (λ = 1) |
| **R2‑C bridge** | Schrödinger / I²SB‑style bridge from band₁(Reinhard) to band₁(target), σ = 0.3, deterministic 4‑step ODE |
| **R2‑D gan** | one‑step generator (same U‑Net) with L1 on the B4 residual + 0.05 × hinge PatchGAN (spectral norm) on the output |
| **R2‑E naf** | R2‑A with a larger NAFNet‑style backbone: per‑pixel channel LayerNorm and SimpleGate; no global pooling or attention, so tiling stays exact |

**Evaluation** (identical for all arms; comparators raw, Reinhard, hmD, hmE):
1. PLISM v2 (scripts/39);
2. STHELAR G3 and **G3b**;
3. SCORPION G2a / G2b;
4. Realism vs fidelity: B4 coherence with the real target (R12 logic, on PLISM v2 `coh_B4` vs the real rescan).

**Selection rule (Pareto, per L1.58):**
- **Eligible:** G3b ΔF1 ≥ hmD's on ≥ 2/3 encoders (no worse information loss than the current best generative hybrid) and PLISM v2 (i)–(iv).
- **Winner:** among eligible arms, the one with the highest mean SCORPION top‑1 gain over Reinhard.
- **If no arm is eligible:** hmD stays the harmonise default, and the arms are reported as dominated.

**Compute plan:** arms trained and evaluated **strictly sequentially** on the GPU (L1.51). Estimated ≈ 2.5 h per arm, ≈ 12–14 h total.

**User direction (2026‑12‑08):** "this is not a hard problem, do what it takes to figure this out and create a virtual microscope."
- Response: building and running all arms end to end, without waiting for further check‑ins.
- Stated limit: detail below the source scanner's resolution is not recoverable (R12). The virtual microscope therefore renders colour, contrast and the target's optical texture at scales the source measured, with whole‑slide determinism.

**R13.1 — implementation and smoke tests.**
- Code: `normalize/round2.py` (torch Lab Reinhard, texture augmentation, NAF U‑Net, PatchGAN); `scripts/47_round2_train.py`; `scripts/48_round2_eval.py`.
- All five arms pass the smoke test (60 steps):
  - aflow / bridge / gan: 16.5 M parameters, 2.0 GB, ≈ 0.12 s/step;
  - cons: 3.6 GB, 0.22 s/step;
  - naf: 10.3 M parameters, 5.2 GB, 0.21 s/step. Note: deeper but *fewer* parameters than the U‑Net, so "larger backbone" here means a different, NAFNet‑style block design, not more capacity.
- **Full chain launched:** aflow train → eval (harness check) → cons, bridge, gan, naf train → eval all.

### R11b — 2026‑12‑08 — Pre‑registration: MITOS‑ATYPIA‑14 cell‑level cross‑scanner transfer (mitosis vs mimic)

**Data:** MITOS‑ATYPIA‑14 training set, downloaded completely: 11 slides × {Aperio XT 0.2455 µm/px, Hamamatsu NanoZoomer 0.2273 µm/px}, ×40 frames.

**Candidates:** every point in `*_mitosis.csv` (label 1, consensus mitosis) and `*_not_mitosis.csv` (label 0, pathologist‑flagged mimics), on each scanner separately. Coordinates are consistent across scanners up to the pixel‑size ratio (checked: A03 (1094, 1223) ↔ H03 (1178, 1322)).

**Crops:**
- 224 px at 0.44 µm/px (the VMR scale), centred on the candidate, plus a 36 px halo for rendering.
- Lanczos resampling from native.
- Per‑(scanner, slide) statistics (Lab, quantiles) from 10 frames per slide.

**Feature:** mean of the encoder's 2 × 2 centre patch tokens (≈ 12 µm, cell‑level), for H‑optimus‑1 / UNI2‑h / Virchow2.

**Conditions:** raw, Reinhard (→ PLISM S60 statistics), μ_v5_loP, VMR‑R, hmE, hmD, plus the round‑2 winner when available.

**Task:**
- Standardised logistic regression (C = 0.1, balanced), slides split 2‑fold (slide‑disjoint).
- **Cross:** train on scanner A, fold k → test on scanner B, fold 1−k, both directions.
- **Within:** A → A on the same folds.
- **Metric:** AUROC; slide bootstrap of the paired difference vs Reinhard and vs raw.

**Sensitivity check first (L1.60):** if the raw within − cross AUROC gap is < 0.02 for all encoders, the task is declared insensitive and reported as such.

**Decision.**
- The harmonise default is the condition with the highest cross‑scanner AUROC whose CI vs Reinhard is > 0, with within‑scanner AUROC no lower than Reinhard − 0.01.
- Otherwise Reinhard (or hmE) remains the default, and the generative contribution is reported as not demonstrated on cell‑level transfer.
- **Extraction done:** 13,052 candidates (Aperio: 749 mitoses + 5,768 mimics; Hamamatsu: 753 + 5,782). Rendering / encoding / evaluation are queued after round 2.

### R13.2 — 2026‑12‑08 — Round 2, arm A (**aflow**: Reinhard + generated B4 residual flow + common B5) — **first design to pass G3b AND full G2**

**Training:** 30,000 steps, 57 min, final loss 0.053, no spikes.

**Results (H‑optimus‑1 / UNI2‑h / Virchow2):**

| Test | r2aflow | Reinhard | hmD | hmE |
|---|---|---|---|---|
| **G3b** own‑probe ΔF1 [lower CI] | **−0.002 [−0.009] / −0.003 [−0.009] / −0.010 [−0.020] → PASS (2/3)** | −0.001 / 0.000 / −0.006 | −0.014 / −0.007 / −0.016 | −0.006 / −0.002 / −0.011 |
| **G3** frozen ΔF1 | −0.001 / −0.005 / +0.005 | −0.001 / −0.008 / +0.012 | −0.018 / −0.017 / −0.030 | −0.007 / −0.006 / +0.002 |
| **SCORPION top‑1** | **0.857 / 0.930 / 0.476** | 0.838 / 0.899 / 0.440 | 0.852 / 0.946 / 0.465 | 0.841 / 0.924 / 0.423 |
| — r2aflow − Reinhard [95% CI] | **+0.019 [0.013, 0.025] / +0.031 [0.025, 0.040] / +0.037 [0.031, 0.043]** | | | |
| **SCORPION ΔE nuclei / pale** | **4.06 / 1.71** | 4.98 / 4.09 | 5.79 / 3.93 | 5.10 / 4.01 |
| G2 (G2a + G2b + ≥ raw) | **PASS (first ever)** | — | FAIL (G2b) | FAIL |
| SCORPION Jaccard vs raw | 0.60 / 0.59 / 0.55 | 0.63 / 0.61 / 0.56 | 0.51 / 0.52 / 0.45 | 0.59 / 0.58 / 0.52 |

**PLISM v2:**
- M1 is the highest of any learned variant (GT450 0.95, all other sources 1.00).
- Instances 0.82 / 0.87; area change 0.118; B4 coherence 0.990.
- **Fails only (vi) colour vs Reinhard** (ΔE nuclei 3.13 vs 2.80), by construction: colour *is* Reinhard (a torch‑Lab version with PLISM slide statistics).

**Verdict per R13.0.**
- **Eligible:** G3b ≥ hmD on 3/3 encoders, and PLISM (i)–(iv) pass.
- SCORPION mean gain over Reinhard +0.029, equal to hmD's +0.029, but with **≈ 5× less information loss**.
- **aflow dominates hmD, hmE, hmA and VMR‑R on the Pareto plane.**
- Provisional winner pending arms B–E.

**Why it works** (consistent with R8–R12):
1. Colour and coarse scales come from a global pointwise map, which is lossless.
2. The generator only re‑renders B4, the band 83% shared across scanners, conditioned on source + Reinhard, so it harmonises scanner texture without inventing structure.
3. B5 is a common deterministic estimate, which removes the scanner‑specific finest texture.
4. **Training the residual against Reinhard** (rather than compositing post hoc, as in hmD) aligns the generated B4 with the Reinhard colour frame. This explains the improvement over hmD on G3b and on ΔE.

- **Lesson L1.62:** the winning recipe came from *localising* each failure (R8 coherence → B5 is scanner‑specific; R10 G3b → learned coarse mapping loses information; R12 → B4/B5 synthesis invents), then building the model that does only what survived each test.

### R13.3 — 2026‑12‑09 — Round 2, all arms: three flow arms pass full G2; bridge and GAN **collapsed** to zero residual

**Training:**
- cons 106 min, bridge 56 min, gan 61 min, naf 96 min (5.2 GB).
- The GAN had an adversarial blow‑up at step 14,000 (loss ≈ 4 × 10¹⁴) that recovered by step 15,000.

**Collapse, found by the waiter agent and confirmed (`logs/r2_identity_check.py`):**
- r2bridge and r2gan renders are **bit‑identical** (max |Δ| = 0) on STHELAR and SCORPION, while every other pair differs.
- Two distinct models can only coincide if both output a residual that rounds to 0, i.e. **both collapsed to "Reinhard + common B5" with no generated B4**.
- Cause: their objectives are regression‑like. The bridge with a deterministic ODE from 0 ≈ MSE regression; the GAN is L1‑dominated with a weak adversarial term, plus the blow‑up. The B4 residual is largely unpredictable from the source, so the conditional mean/median ≈ 0. This is the same mechanism as L1.27 / R1 (MSE → mean).
- **Lesson L1.63:** a regression‑type objective on an unpredictable residual collapses to zero. Only *sampling* objectives (rectified flow) learned B4 here. Check output variance against a zero‑residual baseline in every smoke run.
- The collapsed outputs serve as a **zero‑generation control ("R + μB5")**.

**Results (H‑optimus‑1 / UNI2‑h / Virchow2):**

| Arm | G3b ΔF1 [lower CI] | G3b | SCORPION top‑1 − Reinhard | G2 | ΔE nuclei / pale | Jaccard |
|---|---|---|---|---|---|---|
| zero‑gen control (bridge = gan) | −0.003 [−0.010] / −0.001 [−0.004] / −0.007 [−0.015] | FAIL (narrow) | +0.013 / +0.026 / +0.011 | PASS | 4.02 / 1.72 | 0.61 / 0.60 / 0.56 |
| **aflow** | −0.002 [−0.009] / −0.003 [−0.009] / −0.010 [−0.020] | **PASS** | +0.019 / +0.031 / +0.037 | PASS | 4.06 / 1.71 | 0.60 / 0.59 / 0.55 |
| **cons** | −0.003 [−0.009] / −0.003 [−0.007] / −0.009 [−0.018] | **PASS** | +0.022 / +0.033 / +0.039 | PASS | 4.00 / 1.70 | 0.60 / 0.59 / 0.55 |
| **naf** | −0.003 [−0.012] / −0.004 [−0.008] / −0.009 [−0.017] | FAIL (1/3) | **+0.027 / +0.033 / +0.048** | PASS | 3.98 / 1.70 | 0.60 / 0.59 / 0.55 |

- **PLISM v2:** every r2 arm passes (i)–(v) and fails only (vi) (colour = Reinhard by design).
- **STHELAR G3** (frozen) for every r2 arm is within ±0.006 of raw.

**Verdict per R13.0.**
- All r2 arms are eligible (G3b ≥ hmD on 3/3 encoders; v2 (i)–(iv)).
- The highest mean SCORPION gain is **naf (+0.036)**, then cons (+0.031), aflow (+0.029), and the zero‑gen control (+0.017).
- **Formal round‑2 winner: naf.**
- **Caveat:** naf fails the *absolute* G3b gate (1/3 encoders). **cons** is the best arm passing both absolute G3b and G2.
- Both go forward to MITOS (R11b), which breaks the tie on a cell‑level task.

**Generative contribution, isolated (flow arm − zero‑gen control):**
- SCORPION top‑1 +0.006 to +0.014 (H‑optimus‑1), +0.005 to +0.007 (UNI2‑h), +0.026 to +0.037 (Virchow2).
- G3b cost ≈ 0 to −0.003.
- **The generated B4 adds real cross‑scanner consistency at negligible information cost.** This is the first clean demonstration that the generative part earns its place.

### R11b result — 2026‑12‑09 — MITOS mitosis‑vs‑mimic transfer: **insensitive task** (raw gap ≤ 0.003); no normaliser improves it; spatial learned models slightly hurt

**Run:** 13,052 candidates; render 2.6 h; three encoders; slide‑disjoint 2‑fold logistic regression.

**AUROC within / cross** (H‑optimus‑1; UNI2‑h; Virchow2):

| Condition | H‑optimus‑1 | UNI2‑h | Virchow2 |
|---|---|---|---|
| raw | 0.907 / 0.906 | 0.900 / 0.900 | 0.898 / 0.896 |
| Reinhard | 0.908 / 0.906 | 0.898 / 0.897 | 0.895 / 0.884 |
| r2cons | 0.908 / 0.903 | 0.893 / 0.893 | 0.897 / 0.890 |
| r2naf | 0.908 / 0.903 | 0.893 / 0.892 | 0.897 / 0.889 |
| r2aflow | 0.907 / 0.903 | 0.894 / 0.893 | 0.897 / 0.890 |
| zero‑gen control (= hmE in this implementation) | 0.909 / 0.903 | 0.893 / 0.891 | 0.897 / 0.888 |
| μ | 0.902 / 0.898 | 0.891 / 0.893 | 0.890 / 0.891 |
| VMR‑R | 0.898 / 0.896 | 0.892 / 0.888 | 0.890 / 0.880 |

**Cross AUROC vs raw** [95% CI, slide bootstrap]:
- r2 arms −0.003 to −0.008, all CIs include 0 or nearly so;
- VMR‑R −0.010 / −0.012 [−0.021, −0.006] / −0.016 [−0.027, −0.003];
- Reinhard −0.001 / −0.003 / −0.012 [−0.019, −0.005] (Virchow2).

**Verdict** (per R11b's sensitivity rule): the raw within − cross gap is 0.001 / −0.001 / 0.003, **< 0.02 for all encoders → task declared insensitive.**
- Frozen foundation‑model features already transfer mitosis detection between Aperio XT and NanoZoomer with no measurable loss, so there is nothing for harmonisation to repair.
- What the test does show: the information‑preserving r2 flows are near raw (non‑significant), while the learned full‑spatial models (VMR‑R, μ) cost significantly on UNI2‑h / Virchow2, consistent with G3b.
- Bit‑identity check: the zero‑generation control equals hmE here, because both are Reinhard + μ B5 in torch. This confirms R13.3's collapse diagnosis.

### Synthesis S1 — 2026‑12‑09 — where the virtual microscope stands

1. **Harmonise mode (computational use).**
   - **Recipe:** global Reinhard colour/coarse map + rectified‑flow generated B4 (1.8–3.7 µm) + common deterministic B5.
   - **Selected: r2cons**, the best arm passing both absolute G3b and full G2. **r2naf** gives a slightly larger SCORPION gain but narrowly fails absolute G3b.
   - **Demonstrated:**
     - better cross‑scanner embedding consistency than Reinhard on the external SCORPION set for all three encoders;
     - better colour consistency across scanners (ΔE nuclei 4.0 vs 5.0; pale 1.7 vs 4.1);
     - no measurable cell‑type information loss (STHELAR G3b);
     - PLISM correspondence ≥ real rescans;
     - no fine‑detail invention (B5 common; B4 is the ≈ 83%‑shared band).
2. **Not demonstrated:** a downstream *task* benefit. Both labelled cross‑scanner tasks available (PLISM core identity; MITOS mitosis) show ≈ zero raw transfer gap with frozen foundation models, so there is no damage to repair.
   - The project's original motivation (molecular / single‑cell sensitivity) has no cross‑scanner molecular ground truth yet.
   - **The decisive remaining experiment needs rescans of Xenium‑linked H&E sections** (review §9.4; the user is checking scanner access).
3. **Simulate mode (rendering into a chosen microscope's full profile):** VMR‑R / v1b, flagged as synthetic at B4/B5 (R12: plausible, not recovered, detail).
4. **Still to do:**
   - WSI determinism test on the selected harmonise model (pre‑registered R9.0);
   - packaging (CLI / Plexora);
   - a training‑from‑scratch study (R6) only if a task with a real raw transfer gap is found.

### R14 — 2026‑12‑09 — WSI determinism of the selected harmonise model (r2cons) on kidney_s0: **PASS**

**Test** (`scripts/50_wsi_r2.py`):
- Pipeline: Reinhard (slide Lab statistics → PLISM S60) + 16‑step flow B4 with **coordinate‑hashed noise** + μ_v5_loP B5, on the internal stride‑8 lattice with slide‑boundary reflection.
- Region: 1024 × 1024 at (8963, 2309), an origin deliberately off the 8‑px lattice.
- Reference: 1024 px tiles, 384 px halo.
- Tests: 5 tile/halo configurations (256 / 512 tiles; 128–256 px halos) × 4 grid offsets ((0, 0), (8, 16), (4, 12), (100, 37)).

**Result:**
- **All 20 configurations: max |Δ| = 1 grey level, p99.9 = 1.0, mean ≤ 0.004** → PASS (pre‑registered ≤ 2).
- The minimum sufficient halo is 128 px, despite the 16‑step flow: the effective dependence radius is far below the N × R bound (review §6).

**Throughput (RTX 3080):**
- 12 s/Mpx (256 / 128) up to 27 s/Mpx (256 / 256).
- The halo overhead dominates, so 512 / 128 is the production setting.
- Speed‑ups not yet applied: batching tiles, tissue‑only rendering, fewer flow steps (distillation).

### R15 — 2026‑12‑09 — End‑to‑end CLI render of a full slide (kidney_s0): SUCCESS

- **Tool:** `scripts/51_vmr_cli.py`.
  - Harmonise mode, model r2cons, tile 512 / halo 128, seed 11.
  - Output: tiled BigTIFF (zlib) + JSON provenance sidecar (model, seed, slide Lab statistics and quantiles, version).
- **Run:** 16,576 × 5,248 = 87.0 Mpx in **364 s (4.18 s/Mpx, ≈ 6 min)** on the RTX 3080.
- **Visual check** (`files/gallery/wsi_kidney_overview.png`, `wsi_kidney_zoom.png`; 1:1 crops at three tissue locations):
  - identical cells and architecture;
  - colour moved to the S60 profile;
  - no visible tile seams or invented structures.

### R16.0 — 2026‑12‑09 — Pre‑registration: BLOT, our own global colour map (user: "can we not use Reinhard, we build our own algorithm using similar or better math?")

**Method** (`normalize/blot.py`; unit tests `tests/test_blot.py`, 4 / 4 pass):

| Aspect | Reinhard | BLOT |
|---|---|---|
| Colour space | Lab (perceptual, non‑physical) | **optical density**, where stains add linearly (Beer–Lambert) |
| What is matched | per‑channel mean / std | **full 3‑D OD distribution**, by K = 8 sliced‑OT steps (fixed rotations; per‑axis monotone quantile maps, 64 knots, slope clamped to [0.5, 2], median re‑centred, linear extrapolation) |
| Information | global pointwise affine → bijective | composition of strictly monotone 1‑D maps in rotated frames → **bijective**, pointwise and global |
| Determinism | exact under tiling | exact under tiling |
| Pixels used for fitting | — | tissue‑weighted (OD‑sum > 0.15 plus a 10% background share) |

**Comparison:** BLOT vs Reinhard, alone (no generator), on:
1. PLISM v2 (colour ΔE to the real target = criterion (vi); correspondence (i)–(iv));
2. STHELAR G3 + **G3b** (information);
3. SCORPION G2 (top‑1 vs Reinhard and raw; ΔE between scanners).

**Decision rule.**
- **BLOT replaces Reinhard** if: G3b passes (no information loss); SCORPION top‑1 ≥ Reinhard on ≥ 2/3 encoders; and ΔE nuclei and pale are both lower than Reinhard's on PLISM and on SCORPION.
- If it wins, cons is retrained with a BLOT anchor (R16.1).
- **Risk, stated in advance:** full‑distribution matching could impose the reference's *tissue composition* (H10.5, review §3.2). The slope clamp limits this, and G3b detects it.

### R16 result — 2026‑12‑09 — BLOT **does not replace Reinhard** (G3b fails)

`scripts/52_blot_eval.py`, 2,301 s, log `logs/blot_eval.log`.

| Criterion | BLOT | Reinhard | Verdict |
|---|---|---|---|
| PLISM ΔE nuclei / pale | **2.19 / 0.88** | 2.80 / 1.36 | BLOT better |
| SCORPION ΔE nuclei / pale | **4.38 / 1.53** | 4.98 / 4.09 | BLOT better |
| SCORPION top‑1 (H‑opt / UNI2 / Virchow2) | 0.838 / **0.938** / **0.493** | 0.838 / 0.899 / 0.440 | ≥ Reinhard on 3/3, better (CI > 0) on 2/3 |
| **G3b** Δ own‑probe F1 (H‑opt / UNI2 / Virchow2) | **−0.015 / −0.010 / −0.023** (CI excludes 0) | −0.001 / +0.000 / −0.006 | **BLOT fails** |
| 15‑NN Jaccard vs raw | 0.36–0.43 | 0.56–0.63 | BLOT moves embeddings much more |
| PLISM pow_B5 | 2.08 | 1.97 | both amplify finest band |

- **Rule outcome:** colour and retrieval criteria pass, information criterion fails → **Reinhard is kept** as the r2cons anchor; R16.1 (retrain cons on a BLOT anchor) is **not** run.
- **Interpretation.** BLOT is bijective on pixels, yet foundation models lose 1–2 F1 points of cell‑type information. The predicted risk materialised: matching the *full* OD distribution partly imposes the reference's tissue composition and re‑shapes tone curves non‑linearly (local slopes up to 2× / down to 0.5×). Re-fitting the probe cannot recover what the frozen encoder no longer represents.
- **Lesson L1.64:** pixel‑level invertibility does not imply foundation‑model information preservation. Frozen encoders are not invariant to non‑linear tone maps. Only near‑affine global colour maps (Reinhard) passed G3b so far. Any new colour algorithm must be judged by G3b, not by invertibility.

### R16.2 — 2026‑12‑09 — Pre‑registration: Gaussian‑OT colour maps in optical density (written before any run)

**Rationale (from R16):** keep the property that G3b rewards (affine, global) but replace Reinhard's math with a physically grounded one.
- **GOT:** affine in OD, $o' = A(o-m_s)+m_r$, with $A$ the closed‑form Monge map between Gaussians $\mathcal N(m_s,\Sigma_s)\to\mathcal N(m_r,\Sigma_r)$. It matches the full 3×3 OD covariance (Reinhard treats Lab channels independently). $A$ is symmetric positive definite, so the map is bijective with no rotation.
- **GOT0:** linear in OD through the origin, $o' = Ao$, matching uncentred second moments. White stays exactly white; under Beer–Lambert it is a linear re‑mixing of stain vectors.
- Code: `normalize/gaussot.py`; test added to `tests/test_blot.py`; evaluation `scripts/56_gaussot_eval.py` (identical harness, reference pixels and tissue weighting as R16).

**Decision rule (the R16.0 rule, unchanged).** A variant replaces Reinhard if:
1. G3b passes;
2. SCORPION top‑1 ≥ Reinhard on ≥ 2/3 encoders;
3. ΔE nuclei and pale both lower than Reinhard on PLISM and SCORPION.

If both variants qualify, prefer the higher SCORPION mean top‑1. The winner becomes the r2cons anchor (R16.1: retrain cons, then re‑run 48 and the WSI determinism test).

### R16.2 result — 2026‑12‑09 — **GOT replaces Reinhard**; GOT0 fails PLISM pale colour

`scripts/56_gaussot_eval.py`, 3,308 s, log `logs/gaussot_eval.log`.

| Criterion | Reinhard | **GOT** | GOT0 | BLOT (R16) |
|---|---|---|---|---|
| G3b Δ own‑probe F1 (H‑opt / UNI2 / Virchow2) | −0.001 / +0.000 / −0.006 | **−0.002 / −0.001 / −0.006 → pass** | −0.004 / −0.000 / −0.008 → pass | fail |
| SCORPION top‑1 (H‑opt / UNI2 / Virchow2) | 0.838 / 0.899 / 0.440 | **0.872 / 0.940 / 0.499** (vs Reinhard CI > 0 on 3/3) | 0.852 / 0.914 / 0.450 (2/3) | 0.838 / 0.938 / 0.493 |
| PLISM ΔE nuclei / pale | 2.80 / 1.36 | **2.77 / 0.99** | 2.12 / **1.72 ✗** | 2.19 / 0.88 |
| SCORPION ΔE nuclei / pale | 4.98 / 4.09 | **4.01 / 1.58** | 4.54 / 2.79 | 4.38 / 1.53 |
| 15‑NN Jaccard vs raw | 0.56–0.63 | 0.50–0.59 | 0.53–0.61 | 0.36–0.43 |
| Correspondence / coherence B1–B5 with source | — | 1.000 / ≥ 0.999 | 1.000 / ≥ 0.999 | — |

- **Rule outcome:** GOT meets all three criteria and is the only qualifying variant → **GOT replaces Reinhard as the global colour map.**
  - Alone, without any generator, it beats Reinhard on SCORPION retrieval for every encoder (+0.034 / +0.041 / +0.059 top‑1). This is level with or better than r2cons (+0.022 / +0.033 / +0.039).
  - Caveat: its PLISM nuclei margin is small (2.77 vs 2.80). The pale‑compartment gain is large.
- **GOT0 fails:** forcing white to stay white (no offset) leaves pale regions off‑colour (PLISM ΔE pale 1.72 > 1.36).
- **Why GOT works where BLOT failed:** it is affine, like Reinhard, which is what G3b tolerates (L1.64). It differs from Reinhard in two ways: it operates in optical density (where stains add) instead of Lab, and it uses the full 3×3 covariance, so correlated stain shifts are corrected jointly rather than channel by channel.
- **Next — R16.1 (pre‑registered in R16.0):** retrain cons with the GOT anchor and re‑evaluate it with 48 (PLISM v2 / STHELAR G3b / SCORPION G2) against both r2cons and GOT alone. Adopt it only if it beats GOT alone on SCORPION top‑1 for ≥ 2/3 encoders with G3b passing; otherwise **GOT alone** is the simpler deliverable.
- **Lesson L1.66:** keep colour correction affine, but choose the space (OD) and the statistic (full covariance) to match the physics. That gained more than a nonlinear map.

**R16.1 launched (2026‑12‑09).**
- **Training:** `47_round2_train.py --arch cons --anchor got` → `r2_cons_got.pt`; identical recipe to r2cons, only the anchor differs. Anchor statistics are tissue‑weighted OD moments computed in torch (`gaussot.od_moments`/`got`), identical in training and inference.
- **Evaluation:** `48_round2_eval.py --arms cons,cons_got --extra got`.
- **Decision rule as stated above:** adopt cons_got only if it beats GOT alone on SCORPION top‑1 for ≥ 2/3 encoders with G3b passing; otherwise ship GOT alone.

**R16.1 result — cons_got fails G3b narrowly → GOT alone is the deliverable.** Training took 6,489 s; evaluation 6,057 s (`logs/r16_1_*.log`).

| | GOT alone | r2cons (Reinhard anchor) | r2cons_got |
|---|---|---|---|
| SCORPION top‑1 (H‑opt / UNI2 / Virchow2) | 0.872 / 0.940 / 0.499 | 0.860 / 0.931 / 0.479 | **0.880 / 0.951 / 0.542** (> GOT on 3/3) |
| SCORPION ΔE nuclei / pale | 4.01 / 1.58 | 4.00 / 1.70 | **3.43 / 1.50** |
| PLISM ΔE nuclei / pale | 2.77 / 0.99 | 3.15 / 1.29 | 2.50 / 1.10 |
| PLISM v2 overall | fail (keeps source B5: pow_B5 2.06) | fail (colour) | **PASS (first harmonise model to pass all six)** |
| G3b Δ (H‑opt / UNI2 / Virchow2) | −0.002 / −0.001 / −0.006 ✓ | −0.003 / −0.003 / −0.009 ✓ | −0.004 / −0.003 / **−0.010 ✗** |
| Jaccard vs raw | 0.50–0.59 | 0.55–0.60 | 0.49–0.57 |

- **Rule outcome:** cons_got beats GOT alone on retrieval for every encoder, but G3b fails (Virchow2 −0.0104 against the −0.010 bound) → **not adopted; GOT alone becomes the CLI default.**
- GOT alone also beats the previous deliverable r2cons on SCORPION top‑1 for 3/3 encoders and on G3b, so the change is a strict improvement.
- **Kept as an opt‑in mode** (not default; labelled "max consistency, small information cost"): r2cons_got. It is the strongest cross‑scanner model built so far and the first to pass PLISM v2 completely, at a cost of ≈ 1 F1 point on Virchow2.
- **Interpretation:** most of the retrieval gain comes from the colour map (raw → GOT: +0.06 / +0.17 / +0.15). The generator adds +0.01 / +0.01 / +0.04 on top. The scanner signature that matters to foundation models is mostly colour, plus a smaller fine‑texture part, consistent with the findings report.
- **Lesson L1.67:** score a better colour map alone before training generators on top of it. Here a 2‑matrix colour map captured most of what months of generative modelling bought.

### R16.3 — 2026‑12‑10 — Pre‑registration: GOT vs Reinhard with other reference scanners (user: "try on other reference scanners")

Written before running. Script: `scripts/60_got_multitarget.py`.

**Part A — PLISM colour fidelity.**
- **Design:** for each of the 6 registered PLISM scanners as target t and each other source s, map s → t with GOT and with Reinhard. Scanner statistics come from the same 200 training tiles.
- **Measure:** compartment ΔE against the *real* scan of t (validation tiles).
- **Pass:** GOT − Reinhard has core‑bootstrap CI upper < 0 for nuclei and pale in ≥ 4/6 targets.

**Part B — new targets AT2, GT450, P.**
- **Design:** target pixel statistics from PLISM GMH design crops of the target scanner.
- **Measures:**
  - SCORPION cross‑scanner retrieval top‑1 (slide bootstrap, GOT_t vs Reinhard_t);
  - inter‑scanner ΔE nuclei / pale;
  - STHELAR G3b for each map.
- **Pass:** for each target, GOT_t top‑1 > Reinhard_t (CI > 0) for ≥ 2/3 encoders; ΔE nuclei and pale lower; G3b passes. GOT generalises across targets if this holds for ≥ 2/3 new targets.

### R16.3 Part A result — 2026‑12‑10 — GOT ≤ Reinhard for every reference scanner; formal rule failed on the pale compartment

`logs/r16_3_partA.log`; `fig_aisn/r16_3_plism_multitarget_*.csv`. Median ΔE vs the real target scan:

| Target | Nuclei: raw / Reinhard / **GOT** | Pale: raw / Reinhard / **GOT** | GOT − Reinhard, nuclei [CI] | GOT − Reinhard, pale [CI] |
|---|---|---|---|---|
| GT450 | 24.95 / 3.52 / **2.36** | 20.06 / 1.01 / **0.87** | −1.08 [−2.34, −0.39] | −0.09 [−0.32, 0.10] |
| P | 15.21 / 3.33 / **2.49** | 4.94 / 1.15 / **0.99** | −0.94 [−1.98, −0.11] | −0.08 [−0.19, 0.01] |
| S210 | 9.20 / 2.66 / **2.44** | 3.76 / 1.15 / **1.06** | −0.58 [−1.28, −0.20] | −0.02 [−0.10, 0.05] |
| S360 | 12.80 / 3.16 / **3.03** | 7.98 / 1.35 / **1.28** | −0.40 [−1.46, 0.18] | −0.10 [−0.34, 0.04] |
| S60 | 10.25 / 2.23 / 2.25 | 3.79 / 0.99 / **0.95** | −0.58 [−1.16, −0.10] | −0.08 [−0.12, −0.03] |
| SQ | 8.11 / 2.61 / **2.43** | 4.14 / 1.11 / **1.00** | −0.61 [−1.21, −0.13] | −0.09 [−0.16, −0.04] |

- **Rule (CI < 0 for nuclei and pale in ≥ 4/6 targets): NOT MET.**
  - Nuclei: 5/6 significant.
  - Pale: 2/6 significant (S60, SQ); in the other 4 the mean is better but the CI includes 0.
- **Interpretation.**
  - GOT is never worse than Reinhard for any reference scanner.
  - It reduces nuclear colour error by 0.4–1.1 ΔE in every target.
  - The largest gains are for the scanners most different from the source pool (GT450, P).
  - Pale‑compartment error is already near 1 ΔE for both methods (just noticeable), so there is little room left.
- **Report:** "GOT generalises across reference scanners for nuclear colour; pale colour is equivalent."

### R16.3 Part B result — 2026‑12‑10 — Retrieval gain generalises (AT2, GT450), but the rule is met for 0/3 new targets

`logs/r16_3_partB.log`. Target statistics come from PLISM crops of each target scanner.

| Target | SCORPION top‑1, GOT − Reinhard [CI] (H‑opt / UNI2 / Virchow2) | ΔE nuclei, GOT − Rein | ΔE pale, GOT − Rein | G3b GOT / Rein |
|---|---|---|---|---|
| AT2 | **+0.033 / +0.047 / +0.071** (all CI > 0) | −0.09 [−0.30, 0.10] | −0.06 [−0.19, 0.08] | ✗ / ✓ |
| GT450 | **+0.056 / +0.098 / +0.040** (all CI > 0) | **+0.54 [0.43, 0.67]** ✗ | −0.06 [−0.12, 0.00] | ✗ / ✓ |
| P | −0.023 ✗ / **+0.037** / +0.005 (n.s.) | **+0.33 [0.20, 0.48]** ✗ | −0.07 [−0.17, 0.04] | ✓ / ✓ |

**G3b detail.** Rule: lower CI > −0.01 in ≥ 2/3 encoders.
- GOT deltas are −0.001 to −0.007 macro‑F1.
- gotAT2 fails on H‑opt (lo −0.0106) and Virchow2 (−0.0148).
- gotGT450 fails on H‑opt (−0.0108) and Virchow2 (−0.0174).
- Both fail by margins under 0.001 on H‑optimus. Reinhard deltas are similar (−0.000 to −0.006) but have slightly tighter CIs.

**Rule: NOT MET (0/3 targets pass every arm).**
- **Retrieval:** GOT beats Reinhard 3/3 encoders for AT2 and GT450, but only 1/3 for P.
- **ΔE nuclei:** GOT is *worse* on SCORPION for GT450 and P. This contrasts with PLISM Part A, where GOT was better for both. It is consistent with R16.5–R16.11: SCORPION tissue composition differs from the PLISM crops that set the target statistics, and full‑covariance GOT absorbs more of that difference than diagonal Reinhard.
- **G3b:** borderline failures for AT2 and GT450.

**Interpretation.**
- GOT's retrieval advantage is robust to the choice of reference (5/6 target × encoder pairs beyond P, all CI > 0).
- Its colour‑fidelity and information claims are reference‑dependent.
- *Correction to a first reading:* SCORPION ΔE here is *between scanners of the same slide*. All scanners share the slide's tissue composition, so composition bias alone cancels and cannot explain the nuclear‑ΔE penalty.
- The more likely mechanism: GT450 and P are the targets furthest from the SCORPION scanners (Part A raw ΔE 25 and 15), so the full‑covariance A has large gains (stretch) along some OD directions. Residual between‑scanner differences that the per‑slide map does not remove (nonlinear, local) are **amplified along those stretched directions**. Diagonal Reinhard amplifies less. This is untested; it is the hypothesis behind R16.12.

### R16.12.0 — 2026‑12‑10 — Pre‑registration: R16.3 Part B with GOT‑mix‑s, plus a residual‑amplification diagnostic

Written before running. Script: `scripts/60_got_multitarget.py --part B --mixs`. Same targets (AT2, GT450, P), crops, encoders, bootstrap and G3b as R16.3 Part B. Adds the arm **mixs{t}**: GOT‑mix‑s, using the target GMM from the same 200 PLISM crops, the source fit on the same 256 crops per group, and d0 = 0.15.

**Diagnostic (new).** Record per group the shrink s and the largest singular value σmax(A) for GOT and for GOT‑mix‑s. Then test, across the 3 targets × groups, whether the per‑slide nuclear ΔE excess of GOT over Reinhard correlates with mean σmax(A_GOT) (Spearman ρ > 0.3 and CI > 0 supports the amplification hypothesis).

**Rule.**
1. **Adopt GOT‑mix‑s in place of GOT** if, for ≥ 2/3 targets, all of the following hold against Reinhard:
   - top‑1 CI > 0 for ≥ 2/3 encoders;
   - ΔE nuclei and pale not significantly worse (CI upper ≤ 0.1);
   - G3b passes.
2. **Mechanism.** If GOT‑mix‑s fails the same way as GOT (nuclear ΔE worse for GT450 / P), then composition is not the cause. The next candidate is then a capped‑gain GOT (clip the singular values of A), to be pre‑registered separately.

### R16.13.0 — 2026‑12‑10 — Pre‑registration: tissue‑matched reference set (user: "creating a reference set — 1 image per tissue type? then any new is matched by tissue")

Written before running. Script: `scripts/66_tissue_matched_ref.py` (CPU; the GPU is busy with R16.12).

**Data.** PLISM GMH registered tiles: 30 TMA cores, 892 tiles, 6 scanners (AT2 excluded, unregistered).
- Each core is one tissue sample. There are no tissue‑name labels locally, and PLISM has essentially one core per tissue type, so a "same tissue type, different patient" reference does not exist here.
- Tissue matching is therefore done **without labels**: a core's tiles on the source scanner are matched to the most similar reference cores on the target scanner by UNI2‑h mean embedding (cosine), as would happen in deployment.

**Design.**
- Cores with ≥ 6 tiles are evaluated.
- Folds: cores are split into 3 folds; references for a core come only from the other two folds.
- Source statistics are fitted per core: all its tiles on the source scanner (slide‑level fitting, as in deployment).
- Evaluation: odd‑index tiles of the core, mapped source → target, compartment ΔE (nuclei / pale) against the real target scan. All 30 ordered scanner pairs.

**Arms (all GOT‑family, affine in OD).**
1. `single`: one reference, 200 random tiles from other‑fold cores on the target scanner. This is the current convention.
2. `single_mixs`: single + GOT‑mix‑s (R16.11).
3. `nn`: tissue‑matched reference from the k = 3 nearest other‑fold cores (by embedding) on the target scanner.
4. `nn_mixs`: nn + GOT‑mix‑s.
5. `oracle`: same core, even‑index tiles on the target scanner. An upper bound on tissue matching; not deployable.

**Rule (core bootstrap, 1000; CI on the mean per‑tile difference).**
- **(a) Tissue matching helps:** `nn − single` CI < 0 for nuclei and pale.
- **(b) Useful fraction:** nn closes ≥ 50% of the `single → oracle` nuclear gap.
- **(c) Recommendation:** the default is the simplest arm among {single_mixs, nn, nn_mixs} not significantly worse than the best (CI includes 0). If (a) fails, the recommendation is single_mixs.
- Also reported: `nn_mixs − nn` and `nn − single_mixs`.

### R16.13 result — 2026‑12‑10 — Tissue matching gives a small, non‑significant gain; the real problem is per‑slide fitting

`logs/r16_13.log`, `fig_aisn/r16_13_tissue_ref_*.csv`. 26 cores evaluated, 30 scanner pairs.

| Arm | ΔE nuclei, mean (median) | ΔE pale, mean (median) |
|---|---|---|
| single | 9.91 (9.23) | 6.87 (6.44) |
| single_mixs | 9.31 (8.55) | 6.04 (5.39) |
| nn (tissue‑matched) | 8.80 (7.52) | 6.42 (5.31) |
| **nn_mixs** | **7.92 (6.48)** | **5.46 (4.45)** |
| oracle (same core) | 2.58 (2.23) | 1.19 (0.95) |

**Contrasts [core‑bootstrap CI]:**
- nn − single: nuclei −0.98 [−2.04, 0.11]; pale −0.66 [−1.62, 0.22].
- oracle − single: nuclei −7.46; pale −5.48.
- nn closes **15%** (nuclei) and **8%** (pale) of the single → oracle gap.
- nn_mixs − single_mixs: nuclei **−1.45 [−2.69, −0.36]**; pale −0.88 [−1.97, 0.11].

**Rule.**
- (a) fails: CIs include 0.
- (b) fails: 15% and 8%, against ≥ 50%.
- → **Pre‑registered recommendation: single_mixs.** nn_mixs is numerically best and significant for nuclei, but that is exploratory.

**Key finding (not anticipated).** With **per‑sample** fitting (each core's own statistics → another sample's statistics), colour error is 8–10 ΔE. The ceiling, a reference from the same sample, is 2.6. In the R16.11 harness, where source statistics were pooled over many cores, balanced ΔE was ≈ 2.4.
- So most of the error comes from fitting the map **per slide**. Per‑slide statistic matching forces each sample's genuine colour (biology plus that slide's staining) onto the reference's, and choosing a similar reference recovers only 8–15% of that.
- **Implication:** the scanner map should be estimated **per scanner (or batch), not per slide**. Use a pool of many slides from the source scanner, or a calibration slide scanned on both. Then apply that fixed map to each slide, so between‑slide biological and staining differences are preserved. This is pre‑registered as R16.14.

### R16.14.0 — 2026‑12‑10 — Pre‑registration: per‑scanner vs per‑slide fitting

Written before running. Script: `scripts/66_tissue_matched_ref.py --scanner`. Same cores, folds, evaluation tiles and pairs as R16.13.

**Arms (GOT throughout).**
1. `per_slide`: as R16.13 single (source = the core's own tiles; target = 200 tiles from other‑fold cores).
2. `scanner`: source = 200 tiles from the cores of one other fold on the source scanner; target = 200 tiles from the cores of the *other* other fold on the target scanner. These are different tissues, as with a lab's own archive vs a reference archive.
3. `calib`: the same 200 other‑fold tiles on both scanners, as with a shared calibration TMA/slide scanned on both.
4. `oracle`: as R16.13.

**Rule.**
- Recommend per‑scanner fitting if `scanner − per_slide` CI < 0 for nuclei and pale.
- Report `calib − scanner` (the value of a physical calibration slide).

**Caveat (stated in advance).** Every PLISM core was stained on one slide with one protocol. Between‑core differences are therefore biological only, which favours scanner‑level fitting by design. Real cohorts also have between‑slide stain variation, which per‑slide fitting partly removes. A two‑level scheme may be needed in practice: a scanner map, plus a per‑slide stain correction that is regularised.

### R16.12 result — 2026‑12‑10 — GOT‑mix‑s FAILS externally (worse than GOT and Reinhard on every SCORPION measure); amplification hypothesis refuted → R16.11 adoption revoked

`logs/r16_12.log`, `fig_aisn/r16_12_scorpion_mixs.csv`, `multitarget_mixs/g3b_verdict.json`.

**Shrink:** s = 1.00 (median) for every target on SCORPION, and 0.92–1.00 on STHELAR. SCORPION/STHELAR composition is far from the PLISM‑crop GMM, so the blend always falls back to full GOT‑mix.

| Target | top‑1, mixs − GOT (H‑opt / UNI2 / Virchow2) | ΔE nuclei, mixs − GOT | ΔE pale, mixs − GOT | G3b mixs |
|---|---|---|---|---|
| AT2 | −0.142 / −0.118 / −0.130 | +2.24 [1.64, 3.05] | +3.35 | ✗ |
| GT450 | −0.057 / −0.033 / −0.051 | +1.88 | +1.44 | ✓ |
| P | −0.046 / −0.053 / −0.062 | +1.74 | +1.96 | ✓ |

All contrasts have CIs excluding 0. GOT‑mix‑s is also worse than Reinhard on ΔE for every target, and on top‑1 for AT2 and P.

**Rule:** (1) 0/3 targets → **not adopted**. (2) Mechanism: it failed *worse* than GOT, not the same way.

**Diagnostic:** Spearman(σmax(A_GOT), per‑slide nuclear ΔE excess of GOT over Reinhard) = **−0.37 [−0.52, −0.21]**. The sign is the opposite of the prediction, and σmax for GT450 is 0.82 (a contraction), so the **amplification hypothesis is refuted.**

**Interpretation.**
- GOT‑mix‑s is a richer **per‑slide** fit: a 12‑parameter affine map with free weights, fitted by maximum likelihood against a reference mixture. When the tissue differs from the reference tissue (SCORPION/STHELAR vs the PLISM TMA), the mixture components cannot be matched, and the fit chases tissue structure.
- The same slide scanned on different scanners then gets inconsistently distorted maps, which hurts cross‑scanner consistency, retrieval and ΔE.
- R16.11 passed only because the PLISM targets and sources shared the same TMA tissue.
- **R16.11 adoption is revoked: GOT stays the default.** GOT‑mix‑s is recorded as valid only when the reference GMM comes from the same tissue type.
- Together with R16.13, this indicates that **per‑slide fitting is the fundamental weakness**. More flexible per‑slide fitting is less stable across scanners. The GOT − Reinhard nuclear ΔE penalty for GT450/P fits the same picture: a full‑covariance estimate is noisier per slide than diagonal Reinhard. R16.14 (per‑scanner fitting) is the direct test.

**L1.77:** a design pass on one dataset (R16.11, PLISM, shared TMA tissue) does not transfer when reference and target tissue differ. Every colour‑map change must pass the external SCORPION/STHELAR gate before adoption. Pre‑registered held‑out *targets* were not enough; held‑out *tissue* is needed.

### R16.14 result — 2026‑12‑10 — Per‑scanner fitting beats per‑slide; a shared calibration set nearly reaches the ceiling → rule MET

`logs/r16_14.log`, `fig_aisn/r16_14_tissue_ref_*.csv`. 26 cores, 30 scanner pairs.

| Arm | ΔE nuclei, mean (median) | ΔE pale, mean (median) |
|---|---|---|
| per_slide (current) | 9.91 (9.23) | 6.87 (6.44) |
| scanner (different tissue pools) | 7.10 (6.92) | 3.78 (3.81) |
| **calib (same tissue on both scanners)** | **3.09 (2.70)** | **1.30 (1.06)** |
| oracle (same core) | 2.58 (2.23) | 1.19 (0.95) |

**Contrasts [core‑bootstrap CI]:**
- scanner − per_slide: nuclei **−3.19 [−4.99, −1.55]**; pale **−3.16 [−4.66, −1.71]**.
- calib − scanner: −3.87 / −2.34.
- calib − per_slide: −7.07 / −5.50.
- oracle − calib: −0.39 [−0.69, −0.10] / +0.02 (n.s.).
- Gap closed toward the oracle: scanner 38% / 55%; **calib 93% / 98%**.

**Rule:** scanner − per_slide CI < 0 for both compartments → **recommend per‑scanner fitting.** A paired calibration set is far better again, within 0.4 ΔE of the same‑sample ceiling and consistent across all 6 targets (2.9–3.3 vs 2.2–2.8).

**Interpretation and practical recommendation.**
1. A scanner difference is a property of the **scanner**, so estimate it once per scanner and do not re‑estimate it from each slide. Per‑slide statistic matching also erases genuine sample colour; that was the composition problem all along.
2. **Best practice: a calibration slide or TMA** (the same physical tissue) scanned on the reference scanner and on each new scanner. Fit GOT on the paired scans once, then apply that fixed map to every slide from the new scanner. This is affine in OD, so G3b‑safe by construction. It needs no tissue matching and is unaffected by composition.
3. Without a calibration slide, pool many slides per scanner (unpaired); this is still better than per‑slide.
4. **Caveat:** PLISM cores share one staining run. With real between‑slide stain variation, a two‑level scheme may be needed: a fixed scanner map plus a small, regularised per‑slide stain term. This is untested.

**Next.** Add a `--calib` mode to the VM CLI: fit from paired calibration scans and save the map; apply a saved map. Then validate on SCORPION, where the same slides on 5 scanners act as calibration and must be held out by slide. That validation is to be pre‑registered as R16.15.

### R16.15.0 — 2026‑12‑10 — Pre‑registration: scanner calibration on SCORPION (external, different tissue from PLISM)

Written before running. Script: `scripts/67_scorpion_calib.py`. CLI v0.4 implements the same maps: `--calib-src/--calib-ref/--save-map`, then `--map`.

**Design.**
- SCORPION: 48 slides × 10 regions × 9 crops, each scanned on 5 scanners.
- Reference scanner R ∈ {AT2, GT450}, fixed in advance. The other 4 scanners are mapped to R; R is left unchanged.
- **Calibration slides:** K = 5 slides drawn with seed 23. **All metrics are computed on the 43 held‑out slides only.**

**Arms (each produces all 5 scanners).**
1. `per_slide`: GOT per slide × scanner (first 256 crops, as R16.3). The target is R's pooled OD moments over the calibration slides.
2. `calib5`: one fixed GOT map per scanner, from the paired calibration slides (all crops of the 5 calibration slides on scanner s, against the same slides on R).
3. `calib1`: as calib5 but with only the first calibration slide (a single calibration slide).
4. `calib5_rein`: fixed per‑scanner Reinhard from the same calibration slides. This asks whether GOT matters once calibrated.

**Measures (held‑out slides; slide bootstrap, 1000).**
- Between‑scanner compartment ΔE (nuclei, pale; centre crops registered to AT2; mean over the 10 scanner pairs).
- Cross‑scanner retrieval top‑1 (3 encoders; mean over pairs; queries restricted to held‑out locations).

**Rule.**
- **Adopt calibration as the recommended VM workflow** if, for both references, `calib5 − per_slide` meets all of:
  - ΔE nuclei and pale CI < 0;
  - top‑1 CI lower bound > −0.01 for ≥ 2/3 encoders.
- Secondary (reported, no gate): `calib1 − per_slide`, `calib5 − calib5_rein`.

**Not in scope:** G3b. A fixed per‑scanner GOT map is in the same function family (one affine OD map) as the G3b‑checked per‑slide GOT, and STHELAR has no paired scanner.

### R16.15 result — 2026‑12‑10 — Scanner calibration PASSES externally on SCORPION → adopted as the recommended VM workflow

`logs/r16_15.log`, `fig_aisn/r16_15_scorpion_calib*.csv`. Calibration slides [1, 12, 19, 30, 31]; 43 held‑out slides.

| Ref | Arm | top‑1 H‑opt / UNI2 / Virchow2 | ΔE nuclei | ΔE pale |
|---|---|---|---|---|
| – | raw | 0.809 / 0.766 / 0.353 | 23.6 | 12.5 |
| AT2 | per_slide GOT | 0.854 / 0.869 / 0.481 | 10.28 | 4.14 |
| AT2 | **calib5 GOT** | 0.867 / 0.874 / 0.514 | **8.60** | **2.54** |
| AT2 | calib1 GOT | 0.871 / 0.883 / 0.517 | 8.60 | 2.83 |
| AT2 | calib5 Reinhard | 0.824 / 0.857 / 0.432 | 9.18 | 2.80 |
| GT450 | per_slide GOT | 0.814 / 0.879 / 0.427 | 7.46 | 2.41 |
| GT450 | **calib5 GOT** | 0.810 / 0.899 / 0.456 | **6.07** | **1.60** |
| GT450 | calib1 GOT | 0.814 / 0.892 / 0.466 | 6.11 | 1.77 |
| GT450 | calib5 Reinhard | 0.774 / 0.810 / 0.413 | 5.91 | 1.70 |

**Rule (calib5 − per_slide):**
- **AT2:** ΔE nuclei −1.68 [−2.15, −1.25]; pale −1.61 [−2.03, −1.21]. top‑1 lower CI +0.007 / −0.003 / +0.020 (3/3 > −0.01). ✓
- **GT450:** ΔE nuclei −1.39 [−1.74, −1.08]; pale −0.81 [−1.04, −0.60]. top‑1 lower CI −0.017 / +0.013 / +0.021 (2/3). ✓
- → **MET for both references. Calibration is adopted as the recommended workflow** (CLI v0.4 `--calib-src/--calib-ref/--save-map`, then `--map`).

**Secondary findings.**
- **One calibration slide is enough:** calib1 ≈ calib5 on nuclear ΔE (n.s.) and top‑1 (±0.01). Pale ΔE is slightly worse (+0.17 to +0.30).
- **GOT matters after calibration:** calibrated GOT beats calibrated Reinhard on top‑1 for 6/6 encoder × reference cells (+0.017 to +0.090). ΔE is mixed: better for AT2, and GT450 nuclei +0.16 worse.
- Gains are smaller than on PLISM (−1.4 to −1.7 ΔE vs −7). In SCORPION's between‑scanner measure, the same slide on every scanner has the same composition, so per‑slide composition bias partly cancels. The gain here reflects removal of per‑slide estimation noise.
- The residual between‑scanner nuclear ΔE after calibration (6–9) is non‑affine scanner difference: the generator/texture part of the VM, not the colour map.

**Manuscript framing.** Scanner differences should be calibrated once per scanner from a single shared calibration slide (Gaussian OT in OD), not normalised per slide. That is simpler, composition‑robust, information‑safe (affine) and better on external data.

### CLI v0.4 smoke test — 2026‑12‑10 — Calibration path works, but exposes a limitation of the GOT estimator for paired data

`scripts/68_calib_smoke.py`, `68b_calib_diag.py`, `logs/calib_smoke.log`, `logs/calib_diag.log`.
- **Setup:** the "new device" is the synthetic `stain_h_moderate`; the calibration slide is kidney_s1 (stain vs reference); the map is applied to kidney_s0 (a different section).
- **Function:** fit, then 87 Mpx applied in 3 s. The identity round trip is exact (ΔE 0.00).
- **Accuracy (mean tissue‑pixel ΔE vs the reference kidney_s0):**
  - raw 2.50;
  - **GOT calibration (s1) 4.86**;
  - GOT fitted on the same slide s0: 3.10;
  - **least‑squares affine OD regression on registered calibration pixels (s1): 0.23.**
- **Why:** the true transform is linear in OD but **non‑symmetric** (fitted Aᵀ has off‑diagonals 0.85 vs −0.03). GOT returns the unique *symmetric* positive‑definite map that matches the moments. Moments fix A only up to a rotation, so GOT picks the wrong map, and which wrong map depends on the tissue, so it transfers poorly between sections. Paired, registered calibration pixels identify the full affine map directly.
- **Caveat:** this synthetic perturbation is exactly linear in OD and pixel‑aligned. Real scanners add blur, nonlinearity and misregistration, which bias least squares toward attenuation. That needs a real‑scanner test (R16.16).

### R16.16.0 — 2026‑12‑10 — Pre‑registration: paired least‑squares calibration (calib‑LS) vs GOT calibration on real scanners

Written before running.

**Method `calib_ls`.**
- Paired calibration scans are registered: PLISM tiles are pre‑registered; SCORPION crops use per‑crop phase correlation, as in s35.colour.
- Both images are reduced to 4×4‑pixel block means in OD (suppresses residual misregistration and blur).
- Tissue blocks only (reference OD‑sum > 0.15).
- Ordinary least squares fits OD_ref ≈ A·OD_src + b. The result is applied as one fixed affine OD map per scanner.

**Tests.**
1. **PLISM:** `66_tissue_matched_ref.py --scanner` with the arm `calib_ls` (same 200 other‑fold tiles, paired). Compared to `calib` (GOT).
2. **SCORPION:** `67_scorpion_calib.py` with `calib5_ls` (the same 5 calibration slides) vs `calib5` (GOT), both references, held‑out slides. Encoders are re‑run for the new arm only.

**Rule.** Adopt calib‑LS as the CLI calibration estimator if:
- (1) PLISM: `calib_ls − calib` ΔE nuclei and pale CI < 0; and
- (2) SCORPION, both references: `calib5_ls − calib5` ΔE nuclei and pale CI < 0, with top‑1 lower CI > −0.01 for ≥ 2/3 encoders.

Otherwise GOT calibration stays. Calib‑LS would then be documented as suitable for linear (stain‑type) device differences only.

### R16.16 result — 2026‑12‑10 — Paired least squares FAILS on real scanners (regression dilution) → GOT calibration stays

`logs/r16_16_plism.log`, `logs/r16_16_scorpion.log`, `fig_aisn/r16_16_*`.

**PLISM** (pre‑registered tiles; vs GOT calib):
- calib_ls − calib: nuclei −0.28 [−0.51, **+0.02**]; pale −0.21 [−0.32, −0.11].
- Means: calib_ls 2.72 / 1.12 vs oracle 2.58 / 1.19.
- Criterion (1) **fails** on nuclei, narrowly.

**SCORPION** (phase‑correlation registration of the 224 px crops):
- calib5_ls − calib5, AT2: top‑1 −0.25 / −0.23 / −0.21; ΔE +1.80 / +1.25.
- GT450: top‑1 −0.10 / −0.06 / −0.12; ΔE +0.76 / +0.36.
- calib5_ls is also worse than per‑slide GOT on top‑1. Criterion (2) **fails badly**.

**Mechanism.** The fitted A for the GT450 reference has diagonals 0.39–0.55. Every map shrinks contrast, the textbook errors‑in‑variables attenuation: blur, sub‑pixel misregistration and noise in the regressor bias OLS slopes toward 0. The P1000 maps are near‑degenerate. PLISM's registration is better, which is why least squares almost works there.

**L1.78:**
- The OLS slope from imperfectly registered pairs is biased by the measurement error. Moment‑based scale (GOT) is unbiased under the same noise.
- The synthetic smoke test (pixel‑exact pairs) hid this.
- **Paired data are informative about the *rotation* of the map, not its *scale*.** Moments fix A only up to an orthogonal factor; the paired cross‑covariance fixes that factor. Dilution rescales the cross‑covariance but leaves its polar (orthogonal) factor unchanged.

### R16.17.0 — 2026‑12‑10 — Pre‑registration: Procrustes calibration (moment scale + paired rotation)

Written before running.

**Method `calib_pr`.**
- From the paired calibration windows (as R16.16), compute the tissue‑weighted OD moments: μs, Σs (source) and μr, Σr (reference).
- Whitened block OD: zs = Σs^‑½(os − μs), zr = Σr^‑½(or − μr), using 4×4 block means of tissue blocks.
- Cross‑covariance C = mean(zr zsᵀ). Orthogonal Procrustes: R = U Vᵀ from C = U S Vᵀ, with det(R) forced to +1.
- **A = Σr^½ R Σs^‑½, b = μr − A μs.**
- This exactly matches the moments (A Σs Aᵀ = Σr) like GOT, but chooses the rotation from paired data instead of forcing symmetry. Dilution scales S, not R.

**Tests.** Same harnesses, adding the arm `calib_pr` (PLISM `66 --ls`; SCORPION `67`, `calib5_pr`).

**Rule.** Adopt calib‑PR as the CLI estimator if:
- PLISM: `calib_pr − calib` ΔE nuclei and pale CI < 0; and
- SCORPION, both references: `calib5_pr − calib5` ΔE nuclei and pale **not worse** (CI upper < 0.1), with top‑1 lower CI > −0.01 for ≥ 2/3 encoders, and at least one of ΔE or top‑1 significantly better.

Otherwise GOT calibration stays. Smoke check: kidney stain_h (must beat GOT's 4.86).

### R16.17 result — 2026‑12‑10 — Procrustes calibration PASSES on PLISM, SCORPION and the smoke test → adopted as the CLI calibration estimator

`logs/r16_17_plism.log`, `logs/r16_17_scorpion.log`, `logs/calib_diag2.log`.

**Smoke test (kidney stain_h, calibrated on s1, applied to s0):** Procrustes **0.23** ΔE, the same as least squares on exact pairs, vs GOT 4.86 and raw 2.50.

**PLISM** (vs GOT calib):
- calib_pr − calib: nuclei **−0.52 [−0.71, −0.26]**; pale **−0.26 [−0.35, −0.18]**. ✓
- Means: calib_pr 2.50 / 1.06; oracle (same‑core statistics) 2.58 / 1.19. Procrustes calibration is **at or below the same‑sample GOT ceiling**, because the oracle is itself a symmetric GOT map.

**SCORPION** (calib5_pr − calib5, held‑out slides):

| Ref | top‑1 H‑opt / UNI2 / Virchow2 [lower CI] | ΔE nuclei [CI] | ΔE pale [CI] |
|---|---|---|---|
| AT2 | +0.009 [0.005] / +0.006 [0.002] / **+0.048** [0.043] | −0.15 [−0.22, −0.08] | −0.01 [−0.07, 0.05] |
| GT450 | **+0.046** [0.039] / −0.028 [−0.035] / **+0.061** [0.054] | −0.05 [−0.11, 0.02] | +0.04 [0.00, 0.08] |

- Non‑inferiority on ΔE: all CI upper bounds < 0.1 ✓.
- top‑1: 3/3 encoders (AT2) and 2/3 (GT450) ✓.
- Significant gains in both references ✓.
- Against per‑slide GOT, calib5_pr improves ΔE by −1.4 to −1.8, and Virchow2 top‑1 by +0.08 to +0.09.
- The fitted A are clearly non‑symmetric (e.g. AT2←DP200 off‑diagonals −0.31 / −0.19, 0.56 / 0.08), which GOT cannot represent.

**Rule: MET → calib‑PR adopted** as the estimator for `--calib-src/--calib-ref`. It needs paired scans of the same calibration slide. Without a paired reference, the CLI falls back to GOT moments against PLISM S60.

**Method summary (manuscript):** scanner calibration A = Σr^½ R Σs^‑½, b = μr − Aμs.
- Second‑order moments set the scale; this is unbiased under blur and misregistration.
- Paired calibration scans set only the orthogonal factor R, via whitened orthogonal Procrustes; this is invariant to regression dilution.
- GOT is the special case of R that makes A symmetric.
- **L1.79:** split what each data source can identify robustly; moments → scale, pairs → rotation.

**CLI v0.5 (2026‑12‑10).**
- `--calib-src/--calib-ref` now registers each calibration pair (`molecular_fidelity/normalize/calib.py`):
  - 8 dihedral orientations plus a translation on OD thumbnails;
  - per‑tile phase‑correlation refinement;
  - 100 tissue tile pairs, keeping pairs with NCC ≥ 0.5.
- It then fits the Procrustes map, saved as (A, b) in the JSON, and `--map` applies it.
- The unpaired fallback (no `--calib-ref`) is GOT moments to PLISM S60.
- **End‑to‑end smoke test** (`68c_calib_pr_smoke.py`): calibration scan rotated 90°, flipped and offset. The orientation was recovered (coarse NCC 0.90, tile NCC median 0.95, 100 pairs). Applied to a different section: ΔE vs reference **2.49 → 0.23**. 87 Mpx rendered in 2 s.
- Unit tests: 11 pass, 1 expected failure (R16.7).

### R16.18.0 — 2026‑12‑10 — Pre‑registration: calibration library for retrospective data without glass (user: "we cannot get [the glass]… I like the library idea")

Written before running. Script: `scripts/69_calib_library.py`.

**Idea.** The Procrustes map A = Σr^½ R Σs^‑½ splits into:
- **scale**, from moments, which needs no pairs (the retrospective batch's own pooled statistics and a reference pool);
- **rotation R**, which needs paired scans.

R is taken from a **public multi‑scanner dataset of the same scanner models** (the library). Retrospective use then needs no glass.

**Library:** PLISM GMH crops; registered per crop by phase correlation (192 px window, ±15 px; AT2 offset L0.5). Up to 500 tissue locations.
- Models present in both PLISM and SCORPION: **Aperio AT2, Leica GT450, Philips UFS** (PLISM "P"). This gives 6 directed pairs s → R.
- R_lib(s→R) is the Procrustes rotation from the PLISM pairs.

**Test: SCORPION**, i.e. a different site, staining and tissue.
- The 48 slides are split in half (seed 23) into A and B; both splits are run.
- Retrospective "batch" = slides of one half on scanner s. Reference pool = the *other* half on scanner R (unpaired, different tissue).
- Evaluation is on batch slides: mapped s versus the real R scan of the same slide.

**Arms.**
1. `per_slide`: each slide's own GOT moments → reference‑pool moments.
2. `batch_got`: pooled batch moments → reference‑pool moments (unpaired GOT, no pairs).
3. **`library`:** A = Σr^½ R_lib Σs^‑½, b = μr − Aμs. The moments come from the same pools as batch_got; only the rotation comes from PLISM.
4. `calib_pr` (upper bound): paired SCORPION Procrustes on 5 of the batch slides (requires glass; as R16.15).
   Implementation note, written before the run: pooled batch and reference moments use every 4th crop, for memory.

**Measures** (per directed pair; slide bootstrap 1000; both splits pooled):
- ΔE nuclei and pale between the mapped s centre crop and the real R crop, registered as in s35.colour.
- top‑1 retrieval: mapped s queries against the raw R gallery, 3 encoders.

**Rule.** Adopt a CLI `--library` mode if `library − batch_got` meets both:
- (1) ΔE nuclei and pale CI < 0 in ≥ 4/6 pairs;
- (2) top‑1 lower CI > −0.01 for ≥ 2/3 encoders in ≥ 4/6 pairs.

Also report the fraction of the batch_got → calib_pr gap closed.

### R16.18 result — 2026‑12‑10 — Calibration library FAILS (0/6); diagnosis: the glass advantage is composition‑matched moments, not rotation

`logs/r16_18.log`, `fig_aisn/r16_18_library*.csv`.

**Library rotations from PLISM are near‑identity** (diagonals 0.99–1.00; rotation angles about 3–7°). library − batch_got:
- ΔE nuclei: −0.33 to +0.27 (CI < 0 in 0/6 pairs; significantly *worse* in 2/6).
- ΔE pale: about 0.
- top‑1: mixed (Virchow2 +0.25 for GT450→Philips, −0.09 for GT450→AT2).

**Criterion 1: 0/6 → NOT adopted.** Gap to calib_pr closed: −18% to +11%, i.e. none.

**What the data say instead.**
- The paired upper bound calib_pr beats unpaired batch_got by 1.0–3.1 ΔE nuclei and 1.2–1.9 ΔE pale in every pair.
- From R16.17, the paired *rotation* adds little over paired *symmetric GOT* (calib5_pr − calib5: −0.15 / −0.05 ΔE nuclei).
- So the glass advantage comes mainly from **composition‑matched moments** (the same tissue measured on both scanners), not from the rotation.
- batch_got's error is the composition mismatch between the batch and the reference pool, even with 24 slides each.

**→ The no‑glass problem reduces to estimating composition‑matched moments without shared tissue.** This is exactly what MNN anchors (R16.19) and composition‑invariant landmarks (R16.20) target.

**Also noted:** per‑slide is far worse than batch_got in every pair (2–3.7 ΔE). This confirms R16.14/15: pooled batch fitting beats per‑slide fitting, even when unpaired.

**L1.80:** decompose a gain before generalising it. The paired‑calibration benefit was attributed to rotation (R16.17 framing), but most of it is composition matching; the library inherited only the part that mattered least.

### Overnight plan — 2026‑12‑10 (user: "plan experiments to run for the whole night… learn from other fields with similar issues")

The problem is calibrating a retrospective batch **without glass**. Analogues from other fields:

| Field | Method | Histology translation | Run |
|---|---|---|---|
| Single‑cell genomics | Mutual‑nearest‑neighbour (MNN / Seurat) anchors: match the same cell type across batches in a batch‑robust space | Match similar *tissue tiles* between the batch and a reference pool using frozen foundation‑model embeddings. Moments on matched tiles are composition‑balanced; matched tiles are pseudo‑pairs for the rotation | R16.19 |
| Remote sensing / MRI | Pseudo‑invariant features (IR‑MAD); RAVEL control regions (CSF) | In‑slide calibrants whose true colour is constant: red blood cells, glass background, lymphocyte nuclei | R16.20 |
| Instrument transfer (chemometrics) | Library / standardisation transfer (PDS) | Calibration library from public paired multi‑scanner data | R16.18 (running) |
| Astronomy | Ubercal: a joint solve of all exposures from overlapping stars | A joint solve over a graph of batches linked by anchors | R16.21 (if useful) |

Each step is pre‑registered before it runs, and failures are followed by a reasoned next idea.

### R16.19.0 — 2026‑12‑10 — Pre‑registration: MNN tissue anchors for no‑glass batch calibration

Written before running. Script: `scripts/70_mnn_anchors.py`.

**Setting:** as R16.18 (SCORPION halves A/B; batch = one half on s, reference pool = the other half on R; evaluated on batch slides vs their real R scans), but for **all 20 directed scanner pairs**.

**Anchors:**
- Frozen H‑optimus‑1 embeddings of the raw crops (cosine).
- A pair (b, r) with b from the batch and r from the reference pool is an anchor if each is in the other's k = 10 nearest neighbours (mutual).
- If there are fewer than 100 anchors, fall back to batch_got.

**Arms.**
1. `batch_got`: as R16.18.
2. **`anchor_got`:** GOT with moments computed over anchor tiles, pair‑weighted (each anchor contributes its batch tile and its reference tile once). Composition is matched by construction.
3. **`anchor_pr`:** anchor moments plus a rotation from anchor pseudo‑pairs. Per tile, the mean tissue OD in each of 3 OD‑sum tertile bins gives 3 paired 3‑vectors per anchor. These are whitened by the anchor moments, and orthogonal Procrustes gives R.
4. `calib_pr`: paired upper bound with glass (as R16.18).

**Caveat stated in advance:** H‑optimus‑1 is also one of the three evaluation encoders. The rule therefore relies on ΔE plus top‑1 for ≥ 2/3 encoders.

**Rule (anchor_got − batch_got).**
- (1) ΔE nuclei and pale CI < 0 in ≥ 14/20 pairs;
- (2) top‑1 lower CI > −0.01 for ≥ 2/3 encoders in ≥ 14/20 pairs.
- → adopt anchors for the CLI no‑glass mode.
- anchor_pr − anchor_got is judged the same way, as the secondary contrast.
- Report the gap closed toward calib_pr.

### R16.20.0 — 2026‑12‑10 — Pre‑registration: in‑slide colour landmarks (pseudo‑invariant features / batch‑level Macenko)

Written before running. This is run in the same pass as R16.19 (`70_mnn_anchors.py --extra-arms batch_macenko`) to share encoding. Same pairs, halves, evaluation and bootstrap.

**Idea (remote sensing PIF; MRI RAVEL control regions).** Use colour landmarks that tissue composition cannot move:
- glass = OD 0 (so b = 0);
- the haematoxylin‑extreme and eosin‑extreme stain directions (1st / 99th percentile angles in the principal OD plane), scaled by the 99th‑percentile concentrations (chromatin and RBC / eosin‑dense extremes);
- the unit normal.

These are pooled over the batch and over the reference pool. The map is A = B_ref B_batch⁻¹ (linear, keeps white), i.e. Macenko 2009 applied at batch level.

**Rule.**
- (1) `batch_macenko − batch_got`: ΔE nuclei and pale CI < 0 in ≥ 14/20 pairs, with top‑1 lower CI > −0.01 for ≥ 2/3 encoders in ≥ 14/20 pairs → landmarks beat moments.
- (2) Also reported against anchor_got.

### R16.21.0 — 2026‑12‑10 — Pre‑registration: embedding‑stratified moments + centred anchors

Written before running, after these CPU diagnostics (embeddings only; no colour‑map results seen):
- Colour‑harmonised embeddings do not improve MNN anchor quality (same‑slide test: same‑region anchors 0.416 raw vs 0.415 per‑slide‑GOT renders). Foundation models already match tissue regardless of scanner colour.
- k‑means tissue clusters on raw embeddings are partly scanner‑driven: κ across scanners for the same crops is 0.86 (H‑opt), 0.51 (UNI2‑h), 0.39 (Virchow2) at k = 4.
- With **per‑batch centring of the embeddings** (subtract each batch's mean embedding — the simplest batch‑correction step in single‑cell analysis), κ rises to **0.85–0.88 (H‑opt, UNI2‑h; k = 4–16; min 0.81)**.
- Compare colour‑derived compartment labels: κ 0.55–0.72 (R16.8/9). **Scanner‑invariant tissue labels are now available.**
- Caveat: in this diagnostic, every scanner had the same slides. In real use, batch and pool compositions differ, and centring also removes part of the true composition difference.

**Arms** (`70_mnn_anchors.py --extra-arms strat_got anchor_c --tag r16_21`; same setting as R16.19).
1. **`strat_got`:**
   - Centred, L2‑normalised H‑optimus‑1 embeddings of the batch and of the reference pool, each centred by its own mean.
   - Joint k‑means, k = 8.
   - Per‑cluster tissue OD moments on each side (≤ 60 tiles per cluster per side).
   - Mixture moments on **both sides with the same weights** (pooled cluster proportions; clusters with < 20 tiles on either side dropped), then GOT.
   - The composition is identical by construction.
2. **`anchor_c`:** MNN anchors computed on the centred embeddings, then anchor_got.

**Rule.** As R16.19, against batch_got:
- ΔE nuclei and pale CI < 0 in ≥ 14/20 pairs;
- top‑1 lower CI > −0.01 for ≥ 2/3 encoders in ≥ 14/20 pairs.

Also compared with anchor_got (R16.19). Report the median gap closed toward calib_pr.

### Diagnostic (before any R16.19/21 colour‑map results) — 2026‑12‑10 — The no‑glass bottleneck is slide‑to‑slide staining variation, not composition

CPU diagnostics: `_smoke_strat.py`, `_diag_slidevar.py`; embeddings and raw pixels only.

1. **Stratification barely changes pooled moments.** GT450→AT2 batch mean OD: naive [0.369, 0.596, 0.390] vs stratified [0.374, 0.603, 0.392].
   - The reference pool (half B on AT2) is [0.873, 1.483, 0.874], whereas the truth (half A on AT2) is [0.767, 1.325, 0.795].
   - The gap is between the *slide sets*, not their tissue mix.
2. **Per‑slide tissue OD mean varies strongly across slides:** SD 0.20 / 0.31 / 0.18 on AT2, about 25% of the mean.
   - The same slides' means correlate **0.945–0.998** across scanners. This is a slide property (stain amount, thickness), faithfully passed through every scanner.
   - The half B − half A difference is about 1.4 SE, i.e. ordinary sampling noise. SE with 24 slides: 0.03–0.09 OD.
3. **Implication.** Without glass, a scanner map estimated from unpaired pools is limited by the **sampling noise of slide‑level staining variation**. It is not limited by composition.
   - Anchors and stratification (R16.19/21) address the wrong error source and are expected to give small or no gains.
   - The error should fall as about 1/√n slides per side.
   - Practically, without glass it is impossible to separate scanner from staining batch; a reference‑pool map removes both on average.

### R16.22.0 — 2026‑12‑10 — Pre‑registration: how many slides does no‑glass (pooled) calibration need?

Written before running. Script: `scripts/71_pool_size.py` (CPU; ΔE only, using centre crops).

**Design.**
- SCORPION, 20 directed pairs.
- For n ∈ {3, 6, 12, 24} slides per side, 20 random draws per n:
  - batch = n random slides on s;
  - reference pool = n random *disjoint* slides on R;
  - batch_got map evaluated on all batch slides' centre crops vs their real R scans (ΔE nuclei / pale).
- Comparator: the same‑slide moments oracle (paired GOT on those n slides).

**Prediction:**
- excess ΔE over the oracle declines with n;
- an a + b/√n fit explains it (R² > 0.8);
- extrapolate the n needed to come within 0.5 ΔE nuclei of the oracle.

**Secondary arm `batch_got_med`:** pooled moments = median of per‑slide moments, element‑wise (robust to outlier slides). Compared to the mean at each n.

**Descriptive; no adoption gate.** It informs the retrospective recommendation (how many slides).

### R16.23.0 — 2026‑12‑10 — Pre‑registration: intensity‑factorised pooled calibration (IF‑cal)

Written before running. Diagnostic basis: `_diag_scalar.py` (per‑slide moments only; no colour‑map results).
- **93–98% of slide‑to‑slide variance in mean tissue OD is a single scalar** (|mean OD| CV 0.19–0.22).
- The OD direction varies only 1.7–2.7° across slides.
- Per‑slide covariance variability falls from CV 0.40–0.50 to 0.25–0.29 after dividing by k².
- So slide variation ≈ stain amount / thickness k_i (Beer–Lambert: OD ∝ concentration × path length).
- A near‑linear scanner map commutes with k_i, so A(k·c) = k·A(c).

**Analogue.** Exposure / airmass normalisation in photometry, where flux is divided by exposure before calibrating the instrument response; library‑size normalisation in RNA‑seq before batch correction.

**Method `batch_if`.**
- Per slide: k_i = ‖tissue OD mean‖; normalised moments (μ_i / k_i, Σ_i / k_i²).
- Shape moments: average of normalised per‑slide moments on each side. Gain g = mean(k) of the pool / mean(k) of the batch.
- GOT shape map T(u) = A u + b̃ between the shape moments.
- **Per‑slide application:** o′ = g·(A o + k_i b̃), with k_i the slide's own intensity. The scanner gain and the shape are shared; the slide's stain amount is preserved.

**Test:** added as an arm in R16.22 (`71_pool_size.py`; same draws, all n).

**Rule (descriptive‑plus).** batch_if adopted as the no‑glass estimator if its mean excess ΔE over the oracle is lower than batch_got's at every n for nuclei and pale, with the paired‑draw difference CI < 0 at n = 6 and n = 24.

### R16.22 / R16.23 results — 2026‑12‑11 — No‑glass calibration needs ~30 slides per side; intensity factorisation does not help (fails)

`logs/r16_22.log`, `fig_aisn/r16_22_pool_size.csv`. 20 pairs × 20 draws per n. Excess ΔE over the paired same‑slide moments oracle (mean ± SD across draws):

| n slides per side | batch_got nuclei | batch_got pale | batch_if nuclei | batch_if pale |
|---|---|---|---|---|
| 3 | 3.67 ± 3.9 | 3.13 ± 2.8 | 3.62 | 3.23 |
| 6 | 1.80 ± 2.6 | 1.84 ± 1.9 | 1.73 | 1.94 |
| 12 | 1.12 ± 1.9 | 1.22 ± 1.4 | 1.04 | 1.32 |
| 24 | **0.60 ± 1.3** | **0.62 ± 0.9** | 0.54 | 0.73 |

**R16.22 (descriptive).**
- The excess falls steadily with n. An a + b/√n fit gives R² 0.97 (nuclei) and 0.99 (pale). The fitted intercepts are negative (−1.2 and −0.7): the decay is slightly faster than 1/√n, so do not extrapolate the fit far.
- Scaling the n = 24 point by √(24/n): **about 30–35 slides per side bring no‑glass calibration within 0.5 ΔE of a paired calibration.**
- The draw‑to‑draw SD stays large (1.3 at n = 24). A single unlucky split, such as R16.18's halves, can be off by 1–3 ΔE. This explains R16.18's gap.
- `batch_got_med` (element‑wise median of per‑slide moments) fails badly (10–18 ΔE): element‑wise medians of covariance matrices are not valid covariances. **Design error, L1.81.**

**R16.23 (batch_if − batch_got, paired draws):**
- nuclei −0.05 to −0.08 (CI < 0 for n ≥ 6);
- **pale +0.09 to +0.11 (CI > 0 at every n)** → rule NOT met; not adopted.
- **Why:** after factorisation, the dominant error is the **single gain scalar g**, i.e. the pool‑mean stain intensity, which is estimated with the same sampling noise.
- Within one slide, a scanner OD gain and a slide's stain amount (Beer–Lambert scaling) are **mathematically indistinguishable**. Only averaging over slides (or shared glass) separates them.

**Retrospective recommendation (no glass).**
- Fit one map per scanner batch by pooling as many slides as possible: **≥ 30 slides** in the batch and ≥ 30 reference slides of the same organ and stain protocol.
- With fewer slides, expect about 1–2 ΔE of extra colour error.
- Never fit per slide.

**L1.81:** robust aggregation of matrix‑valued statistics must stay in the valid space (e.g. a geometric median of SPD matrices), not element‑wise.
**L1.82:** when a nuisance (slide stain amount) and the target effect (scanner gain) are confounded within each unit, no within‑unit trick separates them; only replication across units (or shared units) can.

### R16.19 / R16.20 results — 2026‑12‑11 — MNN anchors help on average but miss the rule (11/20); batch Macenko fails badly

`logs/r16_19.log`, `fig_aisn/r16_19x_anchors*.csv`. 20 directed pairs, one A/B split (24 slides per side). On average about 7,500 anchors per half, covering 1,660–1,840 of 2,160 batch tiles.

| Arm (mean over 20 pairs) | top‑1 H‑opt / UNI2 / Virchow2 | ΔE nuclei | ΔE pale |
|---|---|---|---|
| batch_got | 0.835 / 0.906 / 0.475 | 9.64 | 3.75 |
| **anchor_got** | **0.844 / 0.907 / 0.488** | **9.41** | **3.10** |
| anchor_pr | 0.822 / 0.890 / 0.449 | 9.41 | 3.14 |
| batch_macenko | 0.665 / 0.787 / 0.292 | 13.09 | 7.11 |
| calib_pr (glass) | 0.849 / 0.915 / 0.509 | 8.00 | 2.52 |

**R16.19 rule (anchor_got − batch_got).**
- ΔE both CI < 0 in **11/20** (needed 14) → **not met**.
- top‑1 OK in 18/20.
- Mean ΔE nuclei −0.23, pale −0.65.
- Median gap to glass closed: **31% (nuclei), 59% (pale)**.

**anchor_pr − anchor_got:** no ΔE gain; top‑1 worse (−0.02 to −0.04) → pseudo‑pair rotation adds noise. Dropped.

**R16.20 (batch_macenko − batch_got):** 0/20; +3.5 ΔE; top‑1 −0.12 to −0.18 → **fails badly**. Percentile‑extreme landmarks are high‑variance and the third (normal) axis is unconstrained. This matches Macenko's known instability.

**Interpretation.**
- Composition matching via anchors gives a consistent, moderate gain, mostly in pale/stromal colour (59% of the gap). This is larger than the CPU diagnostic predicted for the mean shift, which looked only at the first moment; composition affects the covariance (pale) more.
- It does not reach significance in enough pairs with a single 24‑slide split, where R16.22 shows sampling noise (SD 1.3 ΔE across draws) dominates.
- Retrieval: glass vs batch_got differs by only +0.01 to +0.03 top‑1. Downstream, no‑glass pooled calibration is already close to glass.

**Next (pre‑registered below):**
- R16.21 (stratified moments, centred anchors) on the GPU, as planned.
- R16.24: anchors across many draws and pool sizes (CPU, ΔE), to measure the anchor gain with adequate power.

### R16.24.0 — 2026‑12‑11 — Pre‑registration: anchor and stratified moments across draws and pool sizes (power)

Written before running. Script: `scripts/72_anchor_draws.py` (CPU, ΔE on centre crops, as R16.22).

**Implementation.** Per‑crop tissue OD sufficient statistics (count, Σo, Σooᵀ; tissue = OD‑sum > 0.15) are cached once. Pool moments are weighted sums of these. **All arms in this harness use tissue‑only moments** (a slight difference from od_moments' background weighting), so the comparison is internally consistent.

**Design.**
- 20 directed pairs; n ∈ {3, 6, 12, 24} slides per side; 20 draws each.
- Disjoint batch and pool slides.

**Arms.**
- `batch_got`: all crops.
- `anchor_got`: MNN k = 10 on raw H‑optimus‑1 embeddings, all anchors, pair‑weighted.
- `strat_got`: centred embeddings, joint k‑means k = 8, per‑cluster moments re‑mixed with pooled weights; clusters with < 5 crops on either side dropped (smaller pools than R16.21).
- `oracle_paired`: the batch slides' own moments on R.

**Rule.** Recommend the arm in the no‑glass CLI mode if its mean excess reduction vs batch_got has CI < 0 (bootstrap over pair × draw units) for both nuclei and pale at **n = 12 and n = 24**. If both anchor_got and strat_got qualify, prefer the one with the larger mean gain at n = 24.

**CLI v0.6 (2026‑12‑11): no‑glass batch mode.**
- `--batch-src <folder|glob|list> --batch-ref <...> --save-map`, then `--map`.
- Fits one pooled GOT map per scanner batch, with equal slide weights (a mixture of per‑slide moments, so memory stays per‑slide). It warns below 30 slides per side (R16.22).
- **Smoke test** (`68d_batch_smoke.py`): 27 stain_h slides vs 27 reference slides. Fit and apply both run; ΔE vs reference 2.47 → 3.31.
- This is the known GOT limitation for *non‑symmetric* synthetic stain shifts (same‑slide GOT gives 3.10, smoke test R16.17). It is not a batch‑mode defect. Real scanner maps passed with GOT in R16.15.

### R16.25.0 — 2026‑12‑11 — Pre‑registration: library prior on the scanner gain (empirical‑Bayes shrinkage)

Written before running.

**Diagnostic basis** (`_diag_gain.py`; OD means only, no colour‑map results). The scanner‑model OD gain (|mean tissue OD| ratio on the same tissue) agrees across sites:

| Ratio | SCORPION | PLISM | Discrepancy |
|---|---|---|---|
| GT450 / AT2 | 0.480 | 0.497 | 3.5% |
| Philips / AT2 | 0.599 | 0.671 | 12% |
| Philips / GT450 | 1.249 | 1.349 | 8% |

RMS log‑discrepancy τ ≈ 0.08.
- **Leakage noted:** τ is set using SCORPION, the test set. It is a single coarse hyperparameter and is fixed now.
- Pooled gain sampling SD ≈ CV·√(1/n_b + 1/n_r), with CV = 0.2 (from `_diag_scalar`): 16% at n = 3, 6% at n = 24.
- So the library carries exactly the component that pools cannot identify (L1.82), and it is the better estimate for small batches.

**Method `batch_libgain`** (analogue: ComBat empirical‑Bayes shrinkage of batch parameters toward a prior).
- Pooled moments (μb, Σb), (μr, Σr); pooled gain ĝ = |μr| / |μb|; library gain g_L from PLISM (all 2,000 GMH locations).
- log g* = w log ĝ + (1 − w) log g_L, with w = τ² / (τ² + CV²(1/n_b + 1/n_r)), τ = 0.08, CV = 0.20.
- Rescale the reference moments to gain g*: μr′ = μr g*/ĝ, Σr′ = Σr (g*/ĝ)². Then GOT.

**Test:** `72_anchor_draws.py --libgain --tag r16_25`. The 6 directed pairs among {AT2, GT450, Philips}; n ∈ {3, 6, 12, 24}; 20 draws; ΔE on centre crops vs real R; arms batch_got, batch_libgain, oracle_paired.

**Rule.** Recommend gain shrinkage for small batches if `batch_libgain − batch_got` has:
- CI < 0 for nuclei and pale at n = 3 and n = 6; and
- non‑inferiority (CI upper < 0.1) at n = 24.

### R16.21 / R16.24 results — 2026‑12‑11 — Composition fixes do not beat plain pooling at adequate n; anchors help tiny batches but are biased for large ones

**R16.21** (single 24‑slide split, 20 pairs, full pipeline + encoders; `logs/r16_21.log`):

| Arm vs batch_got | ΔE both CI < 0 | Mean ΔE nuclei / pale | top‑1 OK | Gap closed (nuclei / pale) |
|---|---|---|---|---|
| anchor_got (R16.19) | 11/20 | −0.23 / −0.65 | 18/20 | 31% / 59% |
| strat_got | 9/20 | −0.43 / −0.25 | 20/20 | 25% / 11% |
| anchor_c | 11/20 | −0.24 / −0.76 | 19/20 | 18% / 59% |

None reaches 14/20 → **not adopted.**

**R16.24** (powered: 20 pairs × 20 draws per n; `logs/r16_24.log`). Arm − batch_got [CI]:

| n | anchor_got nuclei | anchor_got pale | strat_got nuclei | strat_got pale |
|---|---|---|---|---|
| 3 | **−0.61** [−0.81, −0.44] | **−0.43** [−0.60, −0.25] | −0.13 (n.s.) | −0.05 (n.s.) |
| 6 | **−0.39** [−0.55, −0.22] | −0.03 (n.s.) | **−0.21** [−0.33, −0.09] | −0.04 (n.s.) |
| 12 | −0.09 (n.s.) | **+0.15** [0.02, 0.27] | **−0.10** [−0.15, −0.05] | **−0.09** [−0.15, −0.03] |
| 24 | **+0.22** [0.09, 0.34] | **+0.45** [0.34, 0.56] | +0.00 (n.s.) | **−0.04** [−0.07, −0.00] |

**Rule (CI < 0 both compartments at n = 12 and 24):** anchor_got fails (it is harmful at 24); strat_got fails narrowly (nuclei n.s. at 24) → **neither recommended. The no‑glass default stays plain pooled batch GOT.**

**Mechanism (anchors).** The variance reduction from matching similar tissue wins at small n. But MNN in an embedding that still carries colour *selects pairs that already look alike*, which is selection against the scanner shift. This **biases** the estimated shift toward zero (attenuation), and the bias dominates once pooling has removed the variance.

The positive R16.19 pale result at n = 24 was a single favourable split; R16.24's powered estimate supersedes it.

**L1.83:** a single‑split result (even 20 pairs) can show the opposite sign from the powered estimate when per‑split sampling noise (SD ≈ 1 ΔE) exceeds the effect. Evaluate estimators across draws before adopting them.
**L1.84:** matching in a space that partially encodes the quantity being estimated causes selection bias (the same lesson as regression dilution, L1.78).

**Exploratory, not pre‑registered for small batches:** anchors reduce error at n ≤ 6 (−0.4 to −0.6 ΔE nuclei). If small‑batch support is needed, pre‑register a test of "anchors when n ≤ 6".

### R16.26.0 — 2026‑12‑11 — Pre‑registration: external replication of scanner calibration on PAR (third dataset)

Written before running. Script: `scripts/74_par_calib.py`. Data: PAR (prostate; Grundium Ocus40, Hamamatsu, Leica GT450), 30 slides, R11f registered tile triplets (`cache/par_r11f/halo_raw.npy`, 224 px centres at 0.44 µm/px). **None of these data were used to design the calibration methods.**

**Design.**
- 6 directed scanner pairs.
- 5 calibration slides (seed 23); the remaining 25 slides are evaluated.
- Unpaired arms use slide halves A/B (seed 23) of the 25 evaluation slides: batch = one half on s, pool = the other half on r; both directions.
- Metric: compartment ΔE (nuclei = OD ≥ q90; pale = q10–q60, masks from the real r tile) between the mapped s tile and the registered real r tile. Mean per slide, then slide bootstrap (1000).

**Arms.**
- `per_slide`: GOT from the slide's own moments to the r pool.
- `batch_got`: unpaired pooled GOT.
- `calib5_got`: paired moments of the calibration slides, GOT.
- `calib5_pr`: Procrustes on the calibration slides' registered tiles.
- `oracle_paired`: the evaluated slides' own r moments.

**Replication rule** (each must hold in ≥ 4/6 pairs):
- (R16.15) calib5_got − per_slide: ΔE nuclei and pale CI < 0;
- (R16.17) calib5_pr − calib5_got: CI upper < 0.1 for both, and CI < 0 for at least one;
- (R16.14/22, descriptive) batch_got − per_slide: CI < 0 for both.

### R16.26 result — 2026‑12‑11 — PAR external replication: calibration ≫ per‑slide replicates 6/6; Procrustes > GOT partly (3/6)

`logs/r16_26.log`, `fig_aisn/r16_26_par_calib*.csv`.
- Calibration slides: c001a, c037b, c072b, c113b, c184.
- 25 evaluation slides; unpaired halves of 12/13 slides.

| Pair (ΔE nuclei / pale) | per_slide | batch_got | calib5_got | **calib5_pr** | oracle_paired |
|---|---|---|---|---|---|
| grundium→hamamatsu | 12.5 / 14.1 | 10.1 / 13.0 | 6.9 / 8.3 | **6.6 / 7.4** | 5.9 / 5.8 |
| grundium→leica | 12.1 / 7.7 | 10.8 / 7.0 | 7.4 / 3.4 | **5.8 / 2.4** | 7.3 / 2.6 |
| hamamatsu→grundium | 12.6 / 15.4 | 12.3 / 12.8 | 8.3 / 6.2 | 8.7 / 6.2 | 6.6 / 5.6 |
| hamamatsu→leica | 11.7 / 7.8 | 10.8 / 6.8 | 7.4 / 3.0 | **6.6 / 2.4** | 7.2 / 2.5 |
| leica→grundium | 12.7 / 16.3 | 11.6 / 14.2 | 8.5 / 7.4 | 9.1 / 6.6 | 7.7 / 6.3 |
| leica→hamamatsu | 12.1 / 13.6 | 9.8 / 11.9 | 7.1 / 5.2 | 7.3 / 4.2 | 6.5 / 4.0 |

**Replication results.**
- **R16.15 (paired calibration < per‑slide): 6/6 → replicated.** Effect −4.2 to −9.2 ΔE, all CI < 0.
- **R16.17 (Procrustes non‑inferior to calibrated GOT and better on ≥ 1 compartment): 3/6 → not replicated by rule (≥ 4/6).**
  - Pale is better in 5/6 pairs (−0.6 to −1.1).
  - Nuclei are worse when Grundium is the target (hamamatsu→grundium +0.43 [0.10, 0.76]; leica→grundium +0.61, n.s.).
  - For grundium→leica and hamamatsu→leica, Procrustes **beats even the same‑slide GOT oracle** (5.8 vs 7.3; 6.6 vs 7.2 nuclei). The real maps are non‑symmetric, which moment‑only GOT cannot represent.
- **R16.22 descriptive (pooled < per‑slide):** the mean is lower in 12/12 pair × compartment cells, but CI < 0 for both compartments in 0/6 pairs, with only 12–13 slides per side.
  - Pooled fitting stays 2.5–7.7 ΔE worse than paired calibration, consistent with the R16.22 slide‑count curve.
  - PAR slides vary more than SCORPION slides; per‑slide ΔE is about 12 on every pair.

**Interpretation for the manuscript.**
1. A one‑time paired calibration (5 slides) is the robust recommendation across three datasets (PLISM, SCORPION, PAR), 11 scanner models and 3 organs/tissue sets.
2. The estimator choice (Procrustes vs GOT) is secondary and target‑dependent. Procrustes is never much worse (≤ +0.6 ΔE) and is often clearly better (up to −1.6). It is kept as the CLI default, with this caveat reported.
3. No‑glass pooling helps but needs many slides; on PAR, with about 12, it is far from glass.

### R16.27.0 — 2026‑12‑11 — Pre‑registration: does scanner calibration improve foundation‑model consistency on PAR (R11f same‑tile retrieval)?

Written before running. Script: `scripts/75_par_calib_fm.py`.

**Setup.**
- Render the R11f registered PAR tiles with:
  - `calib_pr`: Hamamatsu and Leica mapped to Grundium with Procrustes maps fitted on the R16.26 calibration slides; Grundium left unchanged;
  - `calib_got`: the same with calibrated GOT.
- Encode with H‑optimus‑1, UNI2‑h and Virchow2 (R11f encoder settings).
- Same‑tile cross‑scanner top‑1 retrieval (6 directed scanner pairs, as R11f), on R11f QC‑passing tiles of the **25 non‑calibration slides only**; case bootstrap (500).
- Comparators: existing R11f conditions (raw, Reinhard, per‑slide GOT, r2cons_got), restricted to the same tiles.

**Rule.**
- Calibration improves FM consistency if `calib_pr − got` (per‑slide GOT) top‑1 CI > 0 for ≥ 2/3 encoders.
- Secondary: calib_pr vs Reinhard and vs r2cons_got (the VM); calib_pr vs calib_got.

### R16.27 result — 2026‑12‑11 — Calibration improves FM same‑tile consistency on PAR → rule MET (2/3)

`logs/r16_27.log`, `fig_aisn/r16_27_par_calib_fm.csv`. 2,676 QC‑passing tiles from 22 cases, non‑calibration slides only.

| Encoder | raw | Reinhard | per‑slide GOT | VM (r2cons_got) | **calib_pr** | calib_got |
|---|---|---|---|---|---|---|
| H‑optimus‑1 | 0.926 | 0.933 | 0.877 | 0.915 | **0.946** | 0.950 |
| UNI2‑h | 0.953 | 0.949 | 0.955 | 0.966 | **0.970** | 0.968 |
| Virchow2 | 0.608 | 0.681 | 0.663 | **0.719** | 0.676 | 0.689 |

**Contrasts.**
- calib_pr − per‑slide GOT: **+0.069 [0.043, 0.101]**, **+0.015 [0.008, 0.026]**, +0.014 (n.s.) → **MET (2/3).**
- calib_pr − Reinhard: +0.013 ✓, +0.021 ✓, −0.005 (n.s.).
- calib_pr − VM: +0.031 ✓ (H‑opt); +0.004 (n.s., UNI2); **−0.043 [−0.078, −0.008]** (Virchow2).
- calib_pr ≈ calib_got (all n.s.).

**Interpretation.**
- Per‑slide GOT *hurts* H‑optimus‑1 consistency (0.877 < raw 0.926), the composition absorption again. Calibration fixes it and is the best colour‑only method on 2/3 encoders.
- Virchow2, the most texture‑sensitive encoder (R11f), still prefers the VM's generated texture.
- **Colour (calibration) and texture (generator) are complementary.** Next: a calibrated VM (R16.28).

### R16.28.0 — 2026‑12‑11 — Pre‑registration: calibrated virtual microscope (calibration + fixed anchor + generator) on PAR

Written before running. Script: `scripts/76_par_calib_vm.py`.

**Method `calib_vm`.** For every PAR tile (all 3 scanners):
1. Apply the R16.27 Procrustes calibration map → Grundium colour (Grundium unchanged).
2. Use the *fixed* GOT anchor from the pooled Grundium moments of the calibration slides to the S60 profile, which is identical for every slide and scanner. **This replaces the per‑slide anchor fit.**
3. Generate texture with the r2cons_got generator and finest band (μ), exactly as R11f (2 flow steps; same noise seed per matched tile across scanners). μ uses the Grundium slide quantiles for all scanners of a slide (calibrated to Grundium).

**Evaluation:** as R16.27 (same tiles, encoders, case bootstrap).

**Rule.**
- Primary: `calib_vm − r2cons_got` (per‑slide VM) top‑1 CI > 0 for ≥ 2/3 encoders → the calibrated VM replaces the per‑slide VM.
- Secondary: `calib_vm − calib_pr` (does texture add to calibrated colour?); Virchow2 is expected to benefit.

### R16.28 result — 2026‑12‑11 — Calibrated VM is non‑inferior to the per‑slide VM everywhere and much better on Virchow2; rule not met (1/3)

`logs/r16_28.log`, `fig_aisn/r16_28_par_calib_vm.csv`. Same 2,676 tiles.

| Encoder | per‑slide VM | **calib_vm** | calib_pr (colour only) | Reinhard | raw |
|---|---|---|---|---|---|
| H‑optimus‑1 | 0.915 | 0.921 | **0.946** | 0.933 | 0.926 |
| UNI2‑h | 0.966 | 0.967 | **0.970** | 0.949 | 0.953 |
| Virchow2 | 0.719 | **0.767** | 0.676 | 0.681 | 0.608 |

**Contrasts.**
- calib_vm − per‑slide VM: +0.006 [−0.001, 0.014]; +0.002 (n.s.); **+0.048 [0.022, 0.079]** → **1/3, rule NOT MET.** It is not worse on any encoder.
- calib_vm − calib_pr: **−0.025** (H‑opt), −0.003 (UNI2), **+0.091** (Virchow2).

**Interpretation.**
- Replacing the per‑slide anchor with calibration never hurts the VM and gives Virchow2 its best same‑tile consistency of any method (0.767).
- Whether to add generated texture on top of calibrated colour is **encoder‑dependent**: Virchow2 benefits strongly (+0.09); H‑optimus‑1 loses slightly (−0.025); UNI2‑h is neutral.
- **Recommendation (practical, not a pre‑registered adoption):**
  - if the generator is used, feed it calibrated colour (no downside observed);
  - default to calibrated colour only (`--mode got --map`);
  - offer `r2cons_got --map` for texture‑sensitive downstream models.

**CLI v0.7 (2026‑12‑11): calibrated VM.**
- `--mode r2cons_got --map <scanner.json>` applies the scanner map to the whole slide. The generator then uses the map's reference moments as a fixed anchor (R16.28). Paired maps now also store `ref_od_moments`.
- **Consistency smoke test** (`68f_calib_vm_consistency.py`, kidney_s0 region): the stain_h‑shifted and reference versions of the same tissue rendered through the VM differ by **0.54 ΔE** with calibration, vs **3.61 ΔE** with the per‑slide VM.
- Colour‑only `--mode got --map` recovers the reference at 0.25 ΔE.

### Overnight summary — 2026‑12‑11 (R16.18–R16.28)

**Question.** How should we harmonise scanners in practice, including retrospective data without glass?

**Answers.**
1. **Calibrate per scanner, not per slide (the strongest result; three datasets).**
   - One paired calibration (1–5 slides scanned on both scanners) beats per‑slide normalisation everywhere tested: PLISM (R16.14), SCORPION (R16.15/17) and PAR, an untouched third dataset (R16.26: 6/6 pairs, −4 to −10 ΔE).
   - On PAR it also improves foundation‑model same‑tile consistency over per‑slide GOT and Reinhard (R16.27; H‑optimus‑1 +0.069, UNI2‑h +0.015).
2. **Estimator.** Procrustes calibration (moments → scale; paired tiles → rotation) captures non‑symmetric scanner maps. It is better than calibrated GOT on SCORPION and on PAR pale tissue, but slightly worse on nuclei when the cheap Grundium scanner is the reference (R16.26, 3/6). It remains the CLI default.
3. **Without glass** (retrospective):
   - fit one pooled map per scanner batch from many slides (R16.22): about 30 slides per side come within ~0.5 ΔE of a paired calibration;
   - with fewer slides, expect 1–2 ΔE extra;
   - the limiting factor is slide‑to‑slide stain amount, which within any slide is indistinguishable from scanner gain (R16.23, L1.82).
4. **What did not help (each pre‑registered and logged):**
   - a calibration library of rotations (R16.18: rotations transfer but are near‑identity);
   - intensity factorisation (R16.23);
   - batch‑level Macenko landmarks (R16.20: much worse);
   - pseudo‑pair rotation (R16.19);
   - MNN anchors and embedding‑stratified moments (R16.19/21/24): anchors help tiny batches (n ≤ 6) but are biased for large ones through selection on colour‑bearing embeddings (L1.84).
5. **Calibrated virtual microscope (R16.28).** Calibration plus a fixed anchor plus the generator is never worse than the per‑slide VM and gives the best Virchow2 consistency of any method (0.767). Generated texture helps texture‑sensitive encoders (Virchow2 +0.09) and slightly hurts H‑optimus‑1 (−0.025). In the CLI the stain‑shifted and reference renderings agree to 0.54 ΔE, vs 3.61 for the per‑slide VM.

**Tools.** CLI v0.7:
- `--calib-src/--calib-ref` for paired calibration, with automatic registration including rotation and flip;
- `--batch-src/--batch-ref` for no‑glass pooled maps;
- `--map` for got and r2cons_got.
- Unit tests: 12 pass, 1 expected failure.

**Gain prior (R16.25):** see the result below.

### R16.25 result — 2026‑12‑11 — Library gain prior: large gains for small batches; pre‑registered rule narrowly NOT met

`logs/r16_25.log`.
- Run notes: two earlier runs were invalid. A `sys.argv` strip copied from script 71 silently dropped `--libgain`, so those runs re‑ran R16.24; then a CUDA‑to‑numpy error. Both were fixed. **L1.85:** never strip `sys.argv` without saving the arguments; assert that the expected arm appears in the output.
- Library |OD|: AT2 1.50, GT450 0.75, Philips 1.01 (PLISM).
- 6 pairs × 20 draws.

| n | Excess over oracle, nuclei: batch_got → libgain | Δ [CI] | Excess, pale: batch_got → libgain | Δ [CI] |
|---|---|---|---|---|
| 3 | 3.50 → **2.09** | −1.41 [−1.94, −0.90] | 2.67 → **1.31** | −1.36 [−1.80, −0.93] |
| 6 | 2.29 → **1.58** | −0.71 [−1.10, −0.38] | 1.90 → **1.02** | −0.87 [−1.16, −0.62] |
| 12 | 1.11 → 0.97 | −0.13 [−0.36, 0.09] | 1.24 → **0.62** | −0.62 [−0.80, −0.46] |
| 24 | 0.78 → 0.85 | +0.07 [−0.05, **0.18**] | 0.51 → **0.31** | −0.20 [−0.28, −0.13] |

**Rule.**
- CI < 0 at n = 3 and 6 for both compartments: ✓.
- Non‑inferiority at n = 24 (CI upper < 0.1): nuclei ✗ (upper 0.18); pale ✓.
- → **NOT MET (narrowly).**

**Interpretation.**
- The library prior removes about 40–50% of the no‑glass excess for small batches (n ≤ 6) and helps pale colour at every n. This supports L1.82: the gain is exactly the component that pooling cannot identify.
- At n = 24 the nuclear effect is neutral‑to‑slightly‑negative: the cross‑site gain discrepancy τ (≈ 3.5–12% between models) exceeds the pooled sampling error at that size.
- **Caveats:**
  - τ was set using SCORPION (stated leakage);
  - only 3 scanner models have library entries;
  - single external site.
- **Status: promising, not adopted.** Next: pre‑register confirmation on an independent site, with τ estimated without the test set (e.g. a PLISM vs PAR GT450 gain comparison), and a sample‑size rule (apply the prior only when n ≤ 12).

### Design decision — 2026‑12‑11 (user)

> "almost never would someone have paired calibration unless they are prospectively collecting data … default to retrospective data."

- **Default workflow:** a curated reference set (clean, diverse slides; one microscope and stain protocol; ≥ 30; organ‑matched) and one pooled map per scanner batch (`--batch-src/--batch-ref`). Paired calibration is optional, for prospective studies.
- CLI help reordered; per‑slide fitting now prints a warning.

**User question:** can the reference be synthetic (crisp, clear)?
- **Colour:** yes in principle. The map needs only target statistics, so a physics‑defined standard (canonical H and E absorption spectra, standard illuminant, ideal camera, Beer–Lambert) is feasible and reproducible. Composition still matters, so define it per organ or on matched tissue types.
- **Texture/crispness:** no. Detail beyond the scanner's capture cannot be recovered, and a generator would hallucinate it (an information‑fidelity risk; it can also leak the source scanner). The texture target should be the sharpest *real* scanner.
- Candidate experiments, not yet pre‑registered:
  - synthetic physics colour reference vs curated real reference;
  - whether texture‑target sharpness matters for FM consistency.

### R16.29.0 — 2026‑12‑11 — Pre‑registration: compartment‑anchored canonical calibration (CAC)

User: "can we have a defined target… nuclei this colour, cytoplasm this, background this… converge to it purely from the target sample instead of matched tissue… use the target itself as a reference for tissue type."

Written before running. Script: `scripts/77_compartment_cal.py`.

**Idea.** Define target colour statistics **per compartment** (glass = white, which is kept fixed by construction; nuclei; non‑nuclear tissue). Fit each slide's or batch's GOT map from **equal‑weight compartment moments** on both sides. Matching compartment by compartment makes the map independent of compartment proportions, i.e. composition‑invariant. Earlier, the same idea (GOT‑cw, R16.5–R16.9) failed only because compartment labels came from colour and shifted with the scanner (κ 0.55–0.72).

**Here, labels are colour‑independent:** Cellpose `nuclei` (v3) on per‑image percentile‑normalised greyscale, diameter 17 px (0.44 µm/px), masks eroded by 1 px. Non‑nuclear tissue = OD‑sum > 0.15 outside nuclei dilated by 2 px.

**Label gate (checked first; CAC proceeds only if passed).**
- On registered SCORPION centre crops (AT2 vs each other scanner), the nuclear‑pixel IoU of the Cellpose labels must exceed that of colour‑rank labels (OD ≥ q90 within tile).

**Targets.**
- (a) **real canonical:** AT2 pooled compartment moments (all 48 slides).
- (b) **physics canonical:** synthetic Beer–Lambert pixels. Ruifrok H = [0.65, 0.70, 0.29], E = [0.07, 0.99, 0.11] (unit‑normalised). Nuclei: c_H ~ N(1.0, 0.25), c_E ~ N(0.25, 0.10). Non‑nuclear: c_H ~ N(0.15, 0.08), c_E ~ N(0.60, 0.20). Concentrations clipped ≥ 0.
- For whole‑tissue GOT baselines, the target is the compartment mixture with weights 0.3 / 0.7 (physics) or the natural AT2 tissue moments (real).

**Arms** (every scanner, including AT2, mapped to the target).
- `per_slide_got`, `per_slide_cac`: per‑slide fits.
- `batch_got`, `batch_cac`: one fit per scanner, pooled over 48 slides.

**Metric.** Between‑scanner compartment ΔE (s35.colour definition: centre crop of each region, masks from AT2, registered), averaged over the 10 scanner pairs; per slide, then slide bootstrap (1000). This is the consistency the FM training set needs.

**Rule.**
- **Primary:** `per_slide_cac − per_slide_got` ΔE nuclei and pale CI < 0, for both targets → CAC makes per‑slide normalisation composition‑robust.
- Secondary: `batch_cac − batch_got`; `per_slide_cac − batch_got` (can a single slide match a pooled batch?).

### R16.30.0 — 2026‑12‑11 — Pre‑registration: noise‑seed control for generator consistency (validity check of R11f / R16.28)

Written before running.

**Concern (found while designing the texture‑sharpness test).**
- In R11f (`59_r11f_par_registered.py` render) and R16.28 (`76_par_calib_vm.py`), the generator's noise seed per tile is `70_000_000 + i`, **identical for the matched tile on all three scanners**. Matched tiles therefore receive the same synthetic texture realisation.
- In deployment, different scans of a slide have different coordinates (and the CLI hashes coordinates), so the noise is *not* shared.
- Shared noise could inflate cross‑scanner same‑tile retrieval for generator arms (VM: r2cons_got, calib_vm). The Virchow2 advantage, the most texture‑sensitive encoder, is most at risk.

**Test.**
- Re‑render `r2cons_got` and `calib_vm` on PAR with **scanner‑specific seeds** (`70_000_000 + i + 10_000_000·k` for scanner k). Arms `r2cons_got_ind`, `calib_vm_ind`; everything else identical.
- Same evaluation as R16.27/28: 2,676 non‑calibration tiles, 3 encoders, case bootstrap.

**Decision rule.**
- If `calib_vm_ind − calib_pr` top‑1 is no longer CI > 0 for Virchow2, the generator's consistency gain is attributed to shared noise.
  - R16.28's texture conclusion is withdrawn.
  - R11f's VM retrieval result (r2cons_got > Reinhard) is re‑evaluated the same way.
  - All generator evaluations must use independent seeds (lesson).
- If the gain persists, the generator benefit is genuine.

**R16.31 (texture‑target sharpness)** is deferred until this is resolved and will use independent seeds.

### Plan — 2026‑12‑11 (user): multi‑cell‑type colour anchors

User: "nuclei and cytoplasm is good but also remember there are other cell types like eosinophils that are generally very pink, neutrophils etc each having their own characteristics."

- **Rationale.** Distinct cell types act as an in‑tissue colour checker: eosinophil granules, RBCs, lymphocyte, neutrophil, plasma‑cell and epithelial nuclei, collagen, mucin.
  - Two anchors (nuclei, cytoplasm) cannot identify a full 3×3 OD map; that is why the rotation needed paired data (R16.17).
  - **Three or more non‑collinear anchor means identify the full, including non‑symmetric, linear map without glass.**
  - Equal weighting per type removes composition dependence.
- **Requirements.**
  1. Colour‑independent type labels: morphology from Cellpose masks (size, roundness, lobulation: lymphocyte / neutrophil / fibroblast / epithelial), Cellpose `cyto` for anucleate round RBCs, and FM cell embeddings for eosinophils and plasma cells.
  2. Missing‑anchor handling: rare types are absent from many slides, so fit on the available anchors with a prior or shrinkage, natural at batch level.
- **To be pre‑registered as R16.32** after R16.29 (2‑compartment CAC) reports.

### R16.29 result — 2026‑12‑11 — Label gate FAILED (CAC not run); diagnosis: Cellpose run without inversion

`logs/r16_29.log`.
- **Gate:** cross‑scanner nuclear‑pixel IoU — Cellpose 0.310 vs colour‑rank 0.476 → **FAIL**. Per the pre‑registration, CAC arms were not run.
- Cellpose labelled only 8.2% of tissue pixels as nuclei (eroded), which is implausibly low for H&E.

**Diagnostic** (`_diag_labels.py`; object‑level F1, centroids ≤ 4 px, AT2 vs other scanners):

| Labeller | Object F1 | Labelled share |
|---|---|---|
| Cellpose | 0.32 | 0.13 |
| Otsu (OD‑sum, within tile) | 0.51 | 0.31 |
| rank‑q90 | 0.65 | 0.11 |

The failure is genuinely unstable detection, not boundary sensitivity.

**Probable cause (my error).** Cellpose `nuclei` expects bright nuclei on a dark background (fluorescence). H&E greyscale is the inverse, so `invert=True` was required. A re‑test with inversion is running (diagnostic; gate re‑run to be pre‑registered as R16.29b if labels look viable).

**Correction to my premise.**
- Colour labels defined as *within‑tile ranks* are scanner‑stable (F1 0.65), because scanner differences are near‑monotone.
- Their flaw is composition bias (a fixed fraction labelled). The earlier κ 0.55–0.72 failures concerned *global* colour thresholds and clusters.
- Needed: labels that are both scanner‑ and composition‑stable. Otsu is adaptive in fraction and moderately stable (0.51).

**L1.86:** check the input conventions of pretrained models (polarity, channel order, scale) against the training domain before using them as instruments.

**Inversion check** (`_diag_invert.py`): Cellpose with `invert=True` gives cross‑scanner object F1 **0.567** (was 0.32), labelled share 0.106 (non‑eroded). Still below rank‑q90 (0.65) and slightly above Otsu (0.51); it under‑segments somewhat.

### R16.29b.0 — 2026‑12‑11 — Pre‑registration: CAC with three labellers, judged directly on outcome

Written before running. Pixel IoU was a proxy. What matters is whether compartment‑anchored moments make scanners consistent, so the outcome is tested directly.

**Labellers.**
- `cp`: Cellpose nuclei, inverted.
- `otsu`: within‑tile Otsu on OD‑sum. This is adaptive in fraction, hence composition‑tolerant.
- `rank`: nuclei = OD ≥ q90 within tile; non‑nuclear = q10–q60.
  - **Caveat:** the same definition is used by the evaluation masks (s3b), so this arm may be favoured. It is reported, but cannot be adopted alone.
- Non‑nuclear tissue for `cp` and `otsu`: tissue outside nuclei dilated by 2 px.

**Everything else as R16.29:** real (AT2) and physics targets; arms per_slide_got, per_slide_cac, batch_got, batch_cac; between‑scanner ΔE; slide bootstrap.

**Rule.**
- A labeller's CAC is adopted for per‑slide use if `per_slide_cac − per_slide_got` CI < 0 for nuclei and pale under both targets.
- Among passing labellers, prefer `cp` > `otsu` > `rank` (least circular first).

### R16.30 result — 2026‑12‑11 — Seed control: shared noise did NOT inflate generator consistency → R11f / R16.28 conclusions stand

`logs/r16_30.log`, `fig_aisn/r16_30_seed_control.csv`. Scanner‑specific seeds vs shared seeds, same tiles:
- Independent − shared: calib_vm 0.000 / +0.000 / −0.000; r2cons_got +0.000 / +0.001 / −0.000 (H‑opt / UNI2 / Virchow2). All |Δ| ≤ 0.001, CIs span 0.
- **Rule:** Virchow2 calib_vm_ind − calib_pr = **+0.091 [0.071, 0.112]** → **the generator gain is genuine.**
- Also confirmed with independent seeds:
  - calibrated VM > per‑slide VM on Virchow2 (+0.048 [0.022, 0.079]);
  - per‑slide VM > Reinhard on UNI2 and Virchow2 (R11f result holds).
- **Interpretation:** with 2 flow steps the output is almost entirely determined by the input and conditioning; the noise draw contributes negligibly to what the encoders see. Shared seeds were a theoretical, not actual, confound.
- **R16.31 (texture‑target sharpness) is unblocked** and will use independent seeds anyway.

### R16.31.0 — 2026‑12‑11 — Pre‑registration: texture‑target sharpness (real detail vs hallucination)

Written before running. Script: `scripts/79_texture_target.py`.

**Diagnostic basis** (`_diag_sharp.py`, PLISM registered tiles). Generator texture targets are limited to the TRAIN scanners S210, S360, S60, SQ:
- Laplacian variance (×1e‑2): S210 3.9, S360 3.9, SQ 3.5, **S60 1.8**; fine‑band share 0.078 / 0.077 / 0.075 / 0.044.
- **The current target S60 is the softest.**

**Arms** (PAR, `calib_vm` pipeline of R16.28 with scanner‑specific seeds). Colour anchor fixed to S60 statistics; only the texture and finest‑band target id changes:
- `tex_S60` (current; equals calib_vm_ind);
- `tex_S210`;
- `tex_SQ`.

**Measures** (same 2,676 non‑calibration tiles).
1. FM same‑tile top‑1 (3 encoders).
2. **Detail fidelity:** Pearson correlation of the fine band (grey‑level difference of Gaussians, σ 0.7 vs 2.0 px at 0.44 µm/px) between the VM output from scanner a and the *real raw* scan of the same tile from another scanner b. Mean over the 6 directed pairs; case bootstrap.
3. Fine‑band power relative to raw (sharpness).

**Rule.** A sharper target replaces S60 if:
- top‑1 lower CI > −0.01 for ≥ 2/3 encoders vs tex_S60; and
- detail fidelity lower CI > −0.005 vs tex_S60.

If power rises while fidelity does not, the extra detail is classified as hallucinated.

### R16.31 result — 2026‑12‑11 — Sharper texture targets add detail that independent scans do not confirm; consistency gains negligible

`logs/r16_31.log`, `fig_aisn/r16_31_texture_target.csv`.

| Texture target | Fine‑band power vs raw | Detail fidelity (DoG r with independent real scan) | top‑1 H‑opt / UNI2 / Virchow2 |
|---|---|---|---|
| S60 (current) | 0.464 | **0.736** | 0.921 / 0.968 / 0.767 |
| SQ | 0.500 | 0.732 | 0.925 / 0.966 / 0.758 |
| S210 | 0.545 | 0.730 | 0.926 / 0.966 / **0.779** |
| raw | 1.00 | 0.720 | — |

**Contrasts vs S60.**
- S210: fidelity −0.0058 [−0.0069, −0.0049]; power +0.081; top‑1 +0.005 / −0.002 / **+0.012**.
- SQ: fidelity −0.0039 [−0.0048, −0.0031]; power +0.036; top‑1 +0.004 / −0.002 / **−0.009**.

**Rule.**
- S210: top‑1 non‑inferior 3/3, fidelity ✗ → not adopted.
- SQ: top‑1 2/3, fidelity lower CI −0.0048 > −0.005 → **adopted per rule (borderline).** All effects are ≤ 0.01. The CLI currently couples the colour and texture target ids, so the default change is deferred to when they are decoupled. Practically, S60 and SQ are equivalent.

**Findings.**
1. **Sharpness trades against fidelity monotonically.** As fine‑band power rises (S60 < SQ < S210), agreement with an independent real scan falls. The extra sharpness is partly *invented* detail, which answers the user's synthetic‑crispness question empirically.
2. **Every VM output agrees better with independent real scans than raw does** (0.730–0.736 vs 0.720), while carrying only about half the raw fine‑band power. The VM removes scanner‑specific fine detail and keeps cross‑scanner‑consistent detail. That is the intended "virtual microscope" behaviour, and it argues against making the target crisper.

### R16.29b result — 2026‑12‑11 — Not met for any labeller; physics‑target results promising; design confound found

`logs/r16_29b.log`.
- Nuclear share of tissue pixels: cp 0.071, otsu 0.174, rank 0.103.

**per_slide_cac − per_slide_got (between‑scanner ΔE nuclei / pale):**

| Labeller | real target | physics target | Rule |
|---|---|---|---|
| cp | **+1.39** / −0.41 | **−0.90 / −0.87** | 3/4 |
| otsu | +1.57 / +1.36 | −0.56 / −0.06 (n.s.) | 1/4 |
| rank | +1.42 / +1.34 | −0.50 / −0.15 | 2/4 |

- With cp + physics, **per‑slide CAC ≈ batch GOT** (nuclei +0.05 n.s.; pale −0.28 [−0.49, −0.06]). A single slide reaches pooled‑batch consistency.
- batch_cac − batch_got (cp): physics −0.85 / −0.66; real +1.14 / −0.36.
- **Rule NOT MET** for all labellers.

**Design confound (identified after seeing the results; stated as such).**
- CAC arms map to an *equal‑weight compartment* target; GOT arms map to the *natural tissue* target.
- The two targets differ in overall colour: 50% nuclear vs ≈ 7–17% (real) or 30% (physics). Between‑scanner ΔE is measured in each arm's own output space.
- Lab differences scale with the darkness and saturation of the output space, so arms are not on a common scale. The real target's mismatch is far larger (50% vs ~10%), which fits the real‑target penalty.
- **The comparison is invalid as designed. The physics‑target improvement is suggestive but also affected.**

### R16.29c.0 — 2026‑12‑11 — Pre‑registration: CAC in a common output space

Written before running (after R16.29b, to correct the identified confound).

**Change.** Every CAC map is composed with one fixed GOT map from the target's equal‑weight compartment moments to the target's tissue moments:

y = GOT(GOT(x; src_cac → T_cac); T_cac → T_tissue).

This fixed map is identical for every scanner and slide, so CAC and GOT outputs share the same output space. Everything else is as R16.29b (cached labels; three labellers; both targets; same metric and bootstrap).

**Rule (unchanged).** per_slide_cac − per_slide_got CI < 0 for nuclei and pale under both targets. Preference cp > otsu > rank.

### R16.29c result — 2026‑12‑11 — Fair comparison: CAC strongly improves pale consistency; nuclear benefit target‑dependent → rule NOT MET (cp 3/4)

`logs/r16_29c.log`, `fig_aisn/r16_29c_cac_*.csv`. per_slide_cac − per_slide_got (between‑scanner ΔE, common output space):

| Labeller | real: nuclei / pale | physics: nuclei / pale | Rule |
|---|---|---|---|
| **cp** | +0.52 [0.32, 0.73] / **−1.48** [−1.71, −1.26] | **−0.67** [−0.90, −0.41] / **−0.93** [−1.15, −0.71] | 3/4 |
| otsu | +0.56 / +0.08 (n.s.) | −0.25 / −0.20 | 2/4 |
| rank | +0.14 (n.s.) / −0.29 | −0.16 (n.s.) / −0.27 | 2/4 |

**Further results.**
- cp + physics: per_slide_cac − batch_got = nuclei +0.29 [−0.06, 0.63] (n.s.), pale **−0.34** [−0.56, −0.12]. **A single slide matches or beats pooled‑batch consistency.**
- cp batch_cac − batch_got: real +0.25 / **−1.39**; physics **−0.66 / −0.69**.

**Interpretation.**
1. With colour‑independent labels and a fair common output space, compartment anchoring removes most composition bias for **pale tissue** under both targets (−0.9 to −1.5 ΔE). For a physics‑defined target it also improves nuclei.
2. The nuclear penalty with the real target, and the weaker Otsu/rank results, point to the **nuclear labels as the bottleneck**. Cellpose (generalist; inverted greyscale) labels only 7% of tissue as nuclei, i.e. a dark, conspicuous subset, whose mean colour is not a stable anchor across scanners.
3. **The user's canonical‑target idea is supported in direction**, especially for the physics target, but not yet robustly.

**Next.**
- An H&E‑trained nucleus segmenter (e.g. InstanSeg H&E, HoVer‑Net / CellViT) for better, more complete nuclear labels, then re‑test.
- Then multi‑cell‑type anchors (R16.32).

**L1.87:** when arms map to different targets, compare them in a common output space; Lab ΔE is not invariant to the target's colour.

### R16.29d.0 — 2026‑12‑11 — Pre‑registration: CAC with an H&E‑trained nucleus segmenter (InstanSeg)

Written before running. Diagnostic (`_diag_instanseg.py`): InstanSeg `brightfield_nuclei` gives cross‑scanner object F1 **0.562**, nuclear share 0.112. This is the same as Cellpose inverted (0.567 / 0.106).
- Two independent segmenters agree on ~11% nuclear area, so that is likely the true share in SCORPION tissue.
- The F1 ceiling of ~0.56 is likely set by residual misregistration and object definition, not by segmenter quality.
- **Prediction:** InstanSeg will not materially change the R16.29c result.

**Test.** `77_compartment_cal.py is`: labeller `is` (InstanSeg nuclei, eroded 1 px; non‑nuclear = tissue outside nuclei dilated 2 px). Common output space, as R16.29c. Same rule.

### R16.29d result — 2026‑12‑11 — InstanSeg reproduces the pattern (pale improves, nuclei do not) → rule NOT MET (2/4)

`logs/r16_29d.log`. Nuclear share 0.074. per_slide_cac − per_slide_got:
- real: nuclei **+0.72** [0.52, 0.93], pale **−1.27** [−1.48, −1.06];
- physics: nuclei +0.03 (n.s.), pale **−0.63** [−0.86, −0.39].

As predicted from the label diagnostic, a better H&E segmenter does not help.

**Diagnosis.**
- Equal (50/50) compartment weighting gives the nuclear compartment (7–11% of tissue pixels) half the influence on the affine map.
- Nuclear pixels sit at the dark end, where scanner responses are least linear and where labels are least reproducible across scanners (object F1 ≈ 0.56). The map over‑fits the least reliable anchor.
- The non‑nuclear compartment, which is large and stable, improves consistently.

### R16.29e.0 — 2026‑12‑11 — Pre‑registration: composition‑fixed CAC at the target's natural proportions

Written before running.

**Change.**
- Each slide's or batch's compartment moments are re‑mixed at a **fixed nuclear weight w equal to the target's natural nuclear share**: real AT2 = pooled AT2 labelled nuclear share for that labeller; physics = 0.30.
- The target moments use the same w.

Composition is still fixed, hence composition‑invariant, but nuclei are no longer over‑weighted. The target mixture equals the target tissue moments, so no common‑space post‑map is needed and the output space is identical to the GOT arms by construction.

**Labellers:** cp and is (cached). Same metric, bootstrap and rule (per_slide_cac − per_slide_got CI < 0, nuclei and pale, both targets).

### R16.29e result — 2026‑12‑11 — Natural‑proportion CAC removes the nuclear penalty: never worse, better in 3/4 (cp); rule NOT MET (strict)

`logs/r16_29e.log`. Nuclear weights: real 0.089 (cp) / 0.090 (is); physics 0.30. per_slide_cac − per_slide_got:

| Labeller | real: nuclei / pale | physics: nuclei / pale | Rule |
|---|---|---|---|
| **cp** | +0.03 [−0.04, 0.11] / **−0.43** [−0.51, −0.35] | **−0.60** [−0.79, −0.41] / **−0.80** [−0.98, −0.63] | 3/4 |
| is | +0.10 [0.02, 0.18] / **−0.40** | −0.15 (n.s.) / **−0.64** | 2/4 |

- cp batch_cac − batch_got: real +0.09 / −0.36; physics −0.54 / −0.58.
- cp per_slide_cac − batch_got: real nuclei +0.38, pale −0.00; physics +0.35 / −0.21.

**Interpretation.**
- Re‑weighting at the target's natural nuclear share removes the over‑weighting penalty (real nuclei +0.52 → +0.03).
- With Cellpose labels, compartment‑anchored per‑slide normalisation is **non‑inferior on nuclei and better on pale tissue under both targets**, and better on nuclei too with the physics target.
- For pale tissue a single slide reaches pooled‑batch consistency.
- The strict rule fails only on real‑target nuclei (no gain).

**Status:** recommended as the **per‑slide fallback** when a batch map is unavailable (it is never worse than per‑slide GOT in any cell). Not adopted as a replacement for batch pooling.

**Series lessons.**
- L1.86 (model input conventions) and L1.87 (common output space).
- **L1.88:** in compartment‑weighted fits, weight anchors by reliability and natural prevalence; equal weighting over‑fits small, noisy compartments.

### R16.32 feasibility — 2026‑12‑11 (user chose "lean R16.32: RBC as 3rd anchor") — colour‑independent RBC detection FAILS → R16.32 not run

`scripts/_diag_rbc.py`, `logs/diag_rbc.log`.
- **Detector:** Cellpose `cyto3` (inverted greyscale); objects of area 130–350 px, solidity > 0.9, eccentricity < 0.75, < 5% InstanSeg‑nucleus overlap.
- **Results:**
  - tiles with ≥ 3 candidates: **8.3%**; candidate share of tissue pixels **0.4%**;
  - **cross‑scanner object F1 0.07** (n = 297), i.e. not reproducible;
  - **colour sanity:** candidate mean OD [0.71, 1.14, 0.67] ≈ nuclei [0.84, 1.27, 0.73], so the shape rule mostly captures small dark nuclei and debris, not RBCs.
- **Decision:** no pre‑registered R16.32 run. A colour‑independent RBC anchor needs a trained cell classifier (e.g. on FM cell embeddings, with RBC labels such as those in PanNuke/Lizard‑style datasets). Using colour would make the anchor circular.
- **Current best per‑slide method:** 2‑anchor natural‑proportion CAC with Cellpose (R16.29e).

### R16.33.0 — 2026‑12‑11 — Pre‑registration: per‑slide compartment‑anchored synthetic target on PAR (FM consistency, colour, visual)

User: "where do we stand on the synthetic physics target sampled from the target images itself?" → "ok" (run the validation).

Written before running. Script: `scripts/80_par_cac.py`. Data: PAR R11f registered tiles (3 scanners; non‑calibration slides as R16.27; calibration slides used only for the reference arm).

**Labels:** Cellpose nuclei, inverted, diameter 17 at 0.44 µm/px; nuclei eroded 1 px; non‑nuclear = tissue outside nuclei dilated 2 px.

**Arms** (every scanner mapped; per‑slide moments from that slide's own tiles).
- `ps_got_phys`: per‑slide whole‑tissue GOT → physics tissue target.
- **`ps_cac_phys`:** per‑slide compartment moments re‑mixed at w = 0.30 → physics target (R16.29 parameters).
- **`ps_cac_ref`:** per‑slide compartment moments → compartment moments of a *few clean reference slides* (the 5 calibration slides on Leica GT450, the user's "few clean diverse images on one microscope"), at the reference's natural nuclear share.
- Comparators (existing): raw, Reinhard, per‑slide GOT→S60 (`got`), calib_pr (glass).

**Measures** (2,676 QC tiles, 22 cases).
1. Same‑tile cross‑scanner top‑1 (3 encoders; case bootstrap).
2. Between‑scanner compartment ΔE per tile (masks from the Grundium tile).
3. Visual panel: 4 tiles × 3 scanners × arms, saved as PNG.

**Rule.**
- ps_cac_phys or ps_cac_ref is recommended as the per‑slide default if top‑1 vs per‑slide GOT (`got`) has CI > 0 for ≥ 2/3 encoders, **and** it is non‑inferior to Reinhard (lower CI > −0.01, ≥ 2/3), **and** ΔE nuclei and pale vs ps_got_phys have CI < 0.
- The visual panel is reported, not gated.

### R16.34.0 — 2026‑12‑11 — Pre‑registration: information check (G3b) for per‑slide CAC

Written before running. Script: `scripts/81_sthelar_cac.py`. On STHELAR (single scanner, cell‑type labels):
- render ps_cac_phys and ps_cac_ref per slide (Cellpose labels as above);
- encode with 3 encoders;
- run the standard G3b probe (pass: lower CI of Δmacro‑F1 vs raw > −0.01 for ≥ 2/3 encoders).

A CAC map is one affine OD map per slide, like GOT, so a pass is expected; this confirms it.

### R16.33 result — 2026‑12‑11 — Hand‑set physics target FAILS on PAR (unrealistic colours); reference‑image target natural but not better → NOT MET

`logs/r16_33.log`; panel at `files/gallery/r16_33_par_cac_panel.png` (session files).

| Arm | top‑1 H‑opt / UNI2 / Virchow2 | Between‑scanner ΔE nuclei / pale |
|---|---|---|
| raw | 0.926 / 0.953 / 0.608 | — |
| Reinhard | 0.933 / 0.949 / 0.681 | — |
| per‑slide GOT→S60 (`got`) | 0.877 / 0.955 / 0.663 | 4.90 / 2.70 |
| calib_pr (glass) | **0.946 / 0.970** / 0.676 | 4.98 / 3.84 |
| ps_got_phys | 0.859 / 0.961 / 0.581 | 27.24 / 14.43 |
| ps_cac_phys | 0.794 / 0.958 / 0.551 | 28.39 / 14.97 |
| ps_cac_ref (5 clean Leica slides) | 0.837 / 0.938 / **0.689** | 11.96 / 6.53 |

**Rule:** ps_cac_phys 0/3 vs got and 1/3 non‑inferior to Reinhard; ps_cac_ref 1/3 and 0/3 → **NOT MET** for both.

**Why.**
1. **The hand‑set physics target is not H&E‑like.** The panel shows teal/green nuclei and magenta stroma: Ruifrok vectors plus my concentration guesses render unrealistic colours. Different scanners' slides land at visibly different points in that space (ΔE 27/14).
   - The SCORPION physics result (R16.29e) does **not** replicate here. There the evaluation metric was computed after mapping into the same unrealistic space for all arms, so the relative improvement held; here the absolute target pathology dominates.
2. **Statistic mismatch (design confound).** The per‑slide CAC arms use tissue‑only moments but are applied to every pixel, which tints the background (pink for physics, grey for reference). The `got` comparator uses background‑aware `od_moments`. Comparisons with `got` and Reinhard are therefore not like‑for‑like. The within‑family contrast (ps_cac vs ps_got_phys, same definition) is valid: on PAR, CAC is *worse* with the physics target (+1.15 / +0.53 ΔE).
3. ps_cac_ref looks natural, improves Virchow2 vs got (+0.026), and has much lower ΔE than the physics arms. It still trails calibration and Reinhard on H‑optimus‑1 and UNI2‑h.

**Conclusions.**
- A *hand‑specified* synthetic physics colour standard is not viable as is. A synthetic target must be **fitted to real reference images** (stain vectors and concentration distributions estimated from clean slides) and checked visually before use.
- Per‑slide compartment anchoring does not beat batch pooling or calibration on FM consistency.
- **R16.34 (G3b on STHELAR) is deprioritised and not run**, since no CAC variant met R16.33. Recorded as not run.

**L1.89:** always inspect rendered images before trusting a colour metric. A metric computed inside an unrealistic target space can show relative "improvements" that do not survive in a natural space.

### R16.35.0 — 2026‑12‑11 — Pre‑registration: synthetic target FITTED to ~30 real reference slides; background as an anchor compartment

User: "why don't we sample the 30 slides that you had used for reference before to generate the synthetic target and then use that for reference?"

Written before running. Script: `scripts/82_fitted_target.py`.

**Setting (SCORPION).**
- Halves A/B (seed 23, as R16.18–24).
- **Reference pool:** 24 slides (half B) on AT2, the "curated reference microscope".
- **Evaluation:** half A slides on all 5 scanners.
- Labels: Cellpose‑inverted (cached).

**Targets.**
- `emp`: the reference pool's empirical compartment moments.
- **`fit` (physics‑fitted):**
  - H and E stain vectors from pooled reference tissue OD pixels: principal plane plus 1st/99th‑percentile angles, pooled over 24 slides.
  - Per‑compartment concentration means and covariances, by projecting the compartment moments onto the stain basis.
  - Synthetic moments: μ = Sᵀc̄, Σ = Sᵀ Cov(c) S + σ²I, with σ² the mean residual variance off the stain plane.
  - The nuclear weight is the reference's natural share.

**Confound fix (R16.33).** Background (OD‑sum ≤ 0.15, glass) becomes an **anchor compartment**. Every arm's moments mix tissue with background at a fixed relative mass of 0.1 on both sides (as `od_moments`), so white maps to white consistently.

**Arms.**
- `ps_got`: per‑slide tissue + background → reference tissue + background.
- **`ps_cac_emp`, `ps_cac_fit`**: per‑slide nuclei / non‑nuclear at the reference's natural weight + background → the corresponding target.
- `batch_got`: half‑A pooled per scanner → reference.
- All slides are rendered; only half A is evaluated.

**Measures.**
1. Between‑scanner compartment ΔE (centre crops, as R16.29).
2. Same‑location cross‑scanner top‑1 (3 encoders; mean over 10 scanner pairs; half‑A locations; slide bootstrap).
3. Visual panel.

**Rule.**
- ps_cac_fit (or ps_cac_emp) is recommended as the per‑slide method if, vs ps_got, ΔE nuclei and pale have CI < 0 and top‑1 has lower CI > 0 for ≥ 2/3 encoders.
- Secondary: vs batch_got (non‑inferiority, top‑1 lower CI > −0.01).
- The visual panel must look like natural H&E; this is reported and checked before any recommendation.

### R16.35 result — 2026‑12‑11 — Fitted synthetic target looks natural; per‑slide CAC‑fit ≈ 24‑slide batch pooling; strict rule NOT MET

`logs/r16_35.log`; panel at `files/gallery/r16_35_fitted_target_panel.png`.

**Fitted target.**
- Stain vectors H = [0.59, 0.71, 0.39], E = [0.13, 0.83, 0.54].
- Compartment means are within ~1% of the empirical reference (nuc 0.965/1.445/0.833 vs 0.963/1.455/0.818); reference nuclear share 0.096.
- **Visual check passed:** all arms render natural H&E, and the 5 scanners of each slide converge.

| Arm (half A) | top‑1 H‑opt / UNI2 / Virchow2 | ΔE nuclei / pale |
|---|---|---|
| raw | 0.801 / 0.754 / 0.345 | 23.16 / 12.00 |
| ps_got | 0.832 / 0.870 / 0.499 | 9.60 / 6.27 |
| ps_cac_emp | 0.838 / 0.869 / 0.488 | 9.66 / 5.68 |
| **ps_cac_fit** | 0.832 / 0.857 / **0.528** | **9.47 / 5.62** |
| batch_got (24 slides) | 0.841 / 0.860 / 0.504 | 9.56 / 5.94 |

**Contrasts.**
- ps_cac_fit − ps_got: ΔE nuclei −0.13 [−0.27, 0.01], **pale −0.65** [−0.75, −0.52]; top‑1 0.000 / **−0.013** / **+0.029**.
- ps_cac_fit − batch_got: ΔE −0.09 / −0.32 (both n.s.); top‑1 −0.009 / −0.003 / **+0.024**.
- ps_cac_fit − ps_cac_emp: nuclei **−0.19**, Virchow2 **+0.040**, UNI2 −0.012.

**Rule:** ΔE both < ps_got ✗ (nuclei n.s.); top‑1 > ps_got 1/3 → **NOT MET** for both targets. Non‑inferiority to batch_got: 1/3 (H‑opt lower CI −0.017; UNI2 −0.014).

**Interpretation.**
- With a target fitted to real reference slides, the user's per‑slide idea works in practice:
  - it is visually natural;
  - it improves pale consistency over per‑slide GOT;
  - it is statistically indistinguishable from 24‑slide batch pooling on colour (better on Virchow2, within 0.01 on the other encoders).
- The physics projection onto the stain plane helps nuclei and Virchow2 relative to the raw empirical target.
- It is not a clear win on every encoder, so it does not formally replace either method.
- **Practical recommendation:** for single slides or small retrospective batches, per‑slide compartment‑anchored normalisation to a **target fitted once on ~30 clean reference slides** is a sound option, comparable to batch pooling without needing the batch.

### R16.36.0 — 2026‑12‑11 — Pre‑registration: Cellpose‑free per‑slide variants (user: Cellpose too slow for hundreds of WSIs)

Written before running. This adds arms to the R16.35 harness (`82_fitted_target.py --extra`); same halves, reference pool, metrics and bootstrap.

**Arms.**
- `ps_got_fit`: per‑slide whole‑tissue (+ background) moments → the **fitted** target. No compartments, no segmentation.
- `ps_cac_fit_otsu`: compartments from within‑tile Otsu on OD‑sum (cached `cac_stats_otsu.npy`).
  - The target is fitted from the reference pool's *Otsu* compartments, so label definitions match.
  - Natural nuclear share uses the Otsu labels.

**Rule.**
- A Cellpose‑free arm replaces ps_cac_fit (Cellpose) if it is **non‑inferior** to it: top‑1 lower CI > −0.01 for ≥ 2/3 encoders, and ΔE nuclei and pale CI upper < 0.1.
- If both qualify, prefer `ps_got_fit` (simplest).

### R16.36 — Result: NOT MET for either Cellpose‑free arm → keep Cellpose labels, but only on a sample of tiles

SCORPION, half A, vs ps_cac_fit (Cellpose). Difference [95% CI]:

| arm | top‑1 H‑opt / UNI2 / Virchow2 | ΔE nuclei | ΔE pale |
|---|---|---|---|
| ps_got_fit | −0.004 / +0.001 / **+0.006** | −0.08 [−0.21, 0.06] | **+0.53 [0.41, 0.65]** |
| ps_cac_fit_otsu | −0.003 / +0.002 / +0.004 | **+1.25** | **+1.58** |

- **Top‑1:** both arms are non‑inferior on 3/3 encoders.
- **ΔE:** both fail non‑inferiority. Dropping Cellpose costs about 0.5 ΔE in pale tissue (whole‑tissue GOT) or more than 1 ΔE (Otsu).
- **Otsu nuclear share is 0.28**, against 0.07–0.11 for Cellpose. Otsu "nuclei" are really "dark tissue", so the compartment target mixes nuclei with dense stroma.
- **ps_got_fit vs the old per‑slide default (ps_got):** better on every colour measure (nuclei −0.20, pale −0.11) and on Virchow2 (+0.034); UNI2 −0.012. It is the best *segmentation‑free* option.

**Decision (pre‑registered fallback).** Use Cellpose compartments (`--method=cp`) for R16.37/38.

Speed answer to the user: statistics need only about 300 sampled tiles per slide, not the whole slide. Cellpose therefore runs on roughly 300 × 224² px per slide, and the map is pointwise. R16.37 logs the per‑slide stats time.

- **L1.90** — Simple intensity thresholds are not nuclei: Otsu's dark class is about 3× the true nuclear share and drags the compartment target. A segmentation‑free whole‑tissue map to a *fitted* target is a strong second‑best, about 0.5 ΔE behind in pale regions.

### R16.37.0 — 2026‑12‑11 — Pre‑registration: whole‑slide test (colour consistency across the entire slide; no tiling artefacts)

User: "test it on whole slides and ensure the color is consistent across the entire slide. no patch or tiling artifacts."

Written before running. Script: `scripts/83_wsi_cac.py`.
- **Data:** PAR whole slides, the same biopsy on Grundium, Hamamatsu and Leica, for 3 non‑calibration cases.
- **Method:** the per‑slide method chosen by R16.36 (Cellpose‑free if non‑inferior, else Cellpose).
  - Statistics come from ≤ 300 random tissue tiles per slide.
  - The fitted target uses Leica reference slides (the PAR calibration set; organ‑matched).
  - One affine OD map per slide, applied pointwise.

**Checks.**
1. **Tiling invariance:** a level‑0 region of ≈ 8k × 8k rendered with tile 512 vs tile 640 (offset by 77 px). Max |Δ| ≤ 1 grey level (rounding) is required.
2. **Seam metric:** mean |intensity gradient| across tile‑boundary rows/columns ÷ mean in adjacent interior rows/columns. Required within 1 ± 0.02, as for raw.
3. **Whole‑slide cross‑scanner consistency:**
   - Render thumbnails at 8 µm/px; register Hamamatsu and Leica to Grundium (R11f coarse registration).
   - ΔE map of block means (256 µm blocks, tissue only), raw vs mapped.
   - Report median and 95th percentile; the mapped median must be < raw for both pairs.
   - Spatial uniformity: the 95th / median ratio must not increase vs raw. A global map cannot add local drift, but this is checked.
4. **Visual:** side‑by‑side thumbnails (3 scanners × raw / mapped) and ΔE heatmaps, saved as PNG.

### R16.37 — Result (Cellpose on sampled tiles): tiling clean; cross‑scanner thumbnail check INVALID (method artefact) → R16.37b

**Tiling and seams: PASS (3/3 slides).**
- Tiling invariance: max |Δ| = **0** grey levels (tile 512 vs 640, offset 77).
- Seam ratio mapped vs raw: 1.026 / 0.959 / 1.004 vs 1.024 / 0.971 / 1.006. Identical to raw, so the map adds no seams.

**Speed: PASS.** Per‑slide statistics (Cellpose on about 300 sampled tiles, including reading) took **27–34 s per slide** on the GPU.

**Cross‑scanner block ΔE vs Grundium (median):**

| pair | c024 | c079b | c092a |
|---|---|---|---|
| Leica, raw → mapped | 28.5 → 2.6 | 43.4 → 7.4 | 47.3 → 8.2 |
| Hamamatsu, raw → mapped | 9.2 → **18.7** | 12.4 → **16.1** | 13.1 → **19.5** |

- In the panel, mapped Grundium tissue is washed out and grey, and mapped Hamamatsu has a pink‑grey cast.

**Diagnosis.**
- The maps were fitted on level‑0 tiles (0.44 µm/px) but applied to each vendor's *lowest pyramid level*, resized to 8 µm/px.
- (a) An OD‑space map does not commute with downsampling: one 8 µm pixel averages nuclei and white space in linear light (Jensen's inequality).
- (b) Vendors build low levels differently (JPEG, fill regions, stripe artefacts).
- So the test measured a thumbnail artefact, not the slide map. The tile‑level PAR results (R16.26–28, 35) already show cross‑scanner gains for the same per‑slide maps.

### R16.37b.0 — Pre‑registration: whole‑slide consistency with map‑then‑downsample rendering

Written before running. `83_wsi_cac.py --method=cp --render=level`; per‑slide statistics cached.
- **Rendering:** read the pyramid level closest to (≤) 1 µm/px. Apply the per‑slide map at that resolution. Area‑average in **linear light** to 8 µm/px.
- **Raw thumbnails** are built the same way from the same level, so raw and mapped are rendered identically.
- **Same rule as R16.37:** mapped median block ΔE < raw for both pairs on each slide, and the p95/median ratio is not increased vs raw.
- Runs on the CPU (the GPU is busy with R16.38).

### R16.37b — Result: Hamamatsu still worse after mapping → root cause is a BUG, not rendering

The map‑then‑downsample rendering changed little:

| pair | raw → mapped median block ΔE (c024 / c079b / c092a) |
|---|---|
| Leica vs Grundium | 25.3 / 36.9 / 43.4 → 2.4 / 6.3 / 6.9 |
| Hamamatsu vs Grundium | 9.7 / 10.5 / 12.1 → **17.7 / 15.8 / 19.0** |

- In the panel, mapped Grundium tissue is grey with eosin lost, and mapped Grundium and Hamamatsu glass turns pink‑grey. Leica (≈ target) is unchanged.
- In parallel, R16.38's fit_ps scored *below raw* on PAR (H‑opt 0.851 vs 0.926; Virchow2 0.583 vs 0.608).

**BUG (found while diagnosing this).**
- `77_compartment_cal.od_of()` computed OD on **gamma‑encoded sRGB**: −log((x+1)/256).
- `gaussot.got()` maps OD of **linear light**: −log(srgb_to_linear(x)).
- So every compartment, background and fitted‑target moment was in a different space from the one the map is applied in. OD_lin ≈ 2.2 × OD_sRGB, so the map's offset is off by about that factor.
- The error vanishes when source ≈ target (Leica → Leica‑fitted target) and grows with scanner difference. That matches Grundium, Hamamatsu and the PAR fit_ps drop.
- `suff_od_tissue` (R16.18–25) and `gaussot.od_moments` (R16.5–17, 26–28) used linear OD and are **unaffected**.

**Affected (all arms used od_of):**
- R16.29–29e (CAC), R16.33 (PAR CAC), R16.35 (fitted target), R16.36 (Cellpose‑free), R16.37/37b (WSI cross‑scanner part; tiling and seam checks remain valid), R16.38 (fit_ps / fit_vm).
- Within each, all arms shared the bug, but absolute levels and comparisons vs unaffected baselines (Reinhard, calib_*, r2cons_got_ind) are invalid. Their conclusions are **withdrawn pending re‑run**.

**Fix.** `od_of` now returns −log(clip(srgb_to_linear(x), 1/255, 1)), identical to `gaussot.to_od`. Re‑runs write new cache and output names (`*_odlin`, `fl_*`, `r1637c_src_*`); the old files are kept as an archive.

- **L1.91** — Every statistic that parameterises a map must be computed by the *same* function the map uses (a single `to_od`). A helper re‑implemented for speed silently changed the colour space, and the error was invisible whenever source ≈ target.

### R16.38b / R16.37c / R16.35–36 re‑run — Pre‑registration (unchanged rules, fixed OD)

Written before running. Same scripts, data and rules as the originals; only `od_of` is fixed. Order on the GPU, one at a time:
1. **R16.38b:** `84 --method=cp`. Rule: fl_vm − Reinhard CI > 0 for ≥ 2/3 encoders.
2. **R16.37c:** `83 --method=cp --render=level`. Rule as R16.37: mapped median < raw for both pairs, p95/median not increased, tiling and seams as before.
3. **R16.35/36 re‑run:** `82 --extra`. Same R16.35 and R16.36 rules.

If R16.36 now finds the Cellpose‑free got_fit non‑inferior, 83/84 will be repeated with `--method=got_fit`.

### R16.38b — INVALID run (harness bug, my error) → R16.38c

- **Symptom:** fl_ps and fl_vm both scored top‑1 0.0004 (chance) on all encoders, with fl_vm − fl_ps exactly 0.
- **Cause:** when I renamed the arms to `fl_*`, the render loop still tested the hard‑coded `"fit_ps"` / `"fit_vm"`, so nothing was written. The memmaps stayed all‑zero (black tiles). The render pass took 5 s per scanner, which was another sign.
- **Not a colour problem:** a CPU check of the corrected colour path on PAR c001a (all 3 scanners) gives finite moments and a sensible render (mean 181/255).
- **Fix:** arm names come from `NEW`. An assertion now fails the run if any sampled rendered tile is blank. The blank crops and features were deleted.
- **R16.38c** (same rule) runs automatically after the R16.35/36 re‑run frees the GPU.

- **L1.92** — Renamed outputs need a renamed *consumer*. Guard every render with a cheap "not blank / not constant" assertion. Chance‑level top‑1 (1/n) means degenerate inputs, not a bad method.

### R16.38c — Result (linear‑OD fix; Cellpose compartments; PAR): MET 2/3

Same‑tile cross‑scanner top‑1:

| encoder | raw | Reinhard | fl_ps | **fl_vm** | calib_vm (glass) | per‑slide VM (r2cons_got_ind) |
|---|---|---|---|---|---|---|
| H‑optimus‑1 | 0.926 | 0.933 | 0.878 | **0.899** | 0.921 | 0.915 |
| UNI2‑h | 0.953 | 0.949 | 0.948 | **0.966** | 0.968 | 0.966 |
| Virchow2 | 0.608 | 0.681 | 0.655 | **0.778** | 0.767 | 0.719 |

**fl_vm − Reinhard:**
- H‑opt −0.034 [−0.057, −0.014]
- UNI2 **+0.017** [0.009, 0.028]
- Virchow2 **+0.097** [0.071, 0.121]
- → **2/3, MET.**

**Secondary contrasts:**
- **The generator adds:** fl_vm − fl_ps is +0.021, +0.018 and +0.123, all CI > 0.
- **No glass ≈ glass:** fl_vm vs calib_vm_ind is −0.022 (H‑opt), −0.002 (UNI2, n.s.) and +0.011 (Virchow2, n.s.).
- **vs per‑slide VM:** Virchow2 +0.059 (CI > 0); H‑opt −0.016.
- **Caveat:** colour alone (fl_ps) is below Reinhard on H‑opt (−0.055). H‑optimus is the one encoder where every colour remap loses a little vs raw or Reinhard.

### R16.37c — Result (linear‑OD fix; WSI; Cellpose): Leica fixed, Hamamatsu still worse → white‑point problem

- **Tiling and seams:** pass again (max |Δ| 0; seam ratios 1.025 / 0.958 / 1.010 vs raw 1.024 / 0.971 / 1.006).

Median block ΔE vs Grundium, raw → mapped:

| pair | c024 | c079b | c092a |
|---|---|---|---|
| Leica | 25.3 → **3.1** | 36.9 → **4.3** | 43.4 → **1.6** |
| Hamamatsu | 9.7 → **21.7** | 10.5 → **14.9** | 12.1 → **22.0** |

- Rule (mapped < raw for both pairs): **NOT MET**. Leica 3/3 pass, Hamamatsu 0/3.
- **Panel:** Grundium and Leica now match in both tissue and glass. Hamamatsu glass maps to lavender and its tissue is too dark.
- **Diagnosis:** Hamamatsu glass is not white; it is pink‑grey with vertical banding. Under the absolute rule "tissue = OD‑sum > 0.15 relative to pure white", its glass counts as tissue. The background compartment is empty (the divide warnings), and tissue statistics are diluted by glass.
- Beer–Lambert OD is defined relative to the incident light I₀, i.e. the slide's own glass, not to 255.

### R16.35 / R16.36 re‑run (linear‑OD fix; SCORPION half A)

Means, top‑1 (H‑opt / UNI2 / Virchow2) and ΔE (nuclei / pale):

| arm | top‑1 | ΔE |
|---|---|---|
| raw | 0.801 / 0.754 / 0.345 | 23.2 / 12.0 |
| ps_got | 0.844 / 0.881 / 0.517 | 9.37 / 3.45 |
| ps_cac_fit | 0.846 / 0.868 / 0.542 | 9.67 / 3.32 |
| batch_got | 0.852 / 0.859 / 0.518 | 9.22 / 3.41 |
| **ps_got_fit** | 0.841 / 0.872 / **0.547** | 9.38 / 3.33 |
| ps_cac_fit_otsu | 0.839 / 0.867 / 0.535 | 10.57 / 4.25 |

(Pale ΔE is now about 3.4 for every arm, vs 5.6–6.3 with the bug. Correct OD space matters more than any arm choice.)

**R16.35:**
- ps_cac_fit **NOT MET**: nuclei ΔE +0.30 *worse* than ps_got, pale −0.135, Virchow2 +0.026, UNI2 −0.013.
- ps_cac_emp **NOT MET**.
- With the bug fixed, the compartment (Cellpose) advantage over plain per‑slide GOT is **gone**.

**R16.36:**
- **ps_got_fit vs ps_cac_fit:** top‑1 non‑inferior 3/3 (UNI2 +0.004 and Virchow2 +0.004, both CI > 0); nuclei ΔE **−0.29** (better); pale +0.015 [−0.07, **0.110**]. Formally **NOT non‑inferior**: pale CI upper 0.110 > 0.10, missing the margin by 0.01. Better or equal on the other 4/5 measures.
- **Otsu:** not non‑inferior (+0.9 ΔE).

**ps_got_fit vs ps_got:**
- Virchow2 **+0.030** and pale **−0.12**, both CI excluding 0.
- Nuclei +0.01 (n.s.), H‑opt −0.003 (n.s.), UNI2 −0.009 (n.s.).
- So the benefit comes from the **fitted target**, not from segmentation.

**Decision.**
- Strictly by the R16.36 rule, Cellpose stays the default.
- Because the failure is 0.01 on one of five measures while ps_got_fit is significantly better on nuclei, R16.39 pre‑registers a **replication on PAR** (an independent dataset) to decide adoption.
- Cellpose is still used once, to fit the *target* on the reference slides. Per‑slide work needs no segmentation.

- **L1.93** — After the OD‑space fix, per‑compartment anchoring adds nothing over whole‑tissue GOT. The real lever is a *fitted* reference target (one‑time segmentation of the reference slides), not per‑slide segmentation.

### R16.39.0 — Pre‑registration: white‑point (I₀) correction + Cellpose‑free per‑slide map (got_fit)

Written before running. The idea is borrowed from microscopy flat‑field / white‑point correction (BaSiC, CIDRE) and from Beer–Lambert's I₀.

**I₀ estimate (retrospective, per slide and scanner, no extra data).**
- Source: the WSI thumbnail.
- Exclude pure‑white synthetic fill (all channels ≥ 253).
- Keep pixels above the 60th brightness percentile, then the top half of those.
- I₀ = per‑channel median in linear light, clipped to [0.5, 1].

**Correction.** Divide linear RGB by I₀ before *all* statistics (reference target tiles, per‑slide tiles) and before the map. Raw comparators are untouched.

**Method:**
- got_fit: per‑slide whole‑tissue + background moments → the fitted target.
- The target is fitted once with Cellpose compartments on the reference (calibration) slides, as in R16.36.

**Runs** (GPU, sequential):
1. 83 `--method=got_fit --render=level`
2. 83 `--method=got_fit --render=level --i0`
3. 84 `--method=got_fit`
4. 84 `--method=got_fit --i0`

**Rules.**
- **A (WSI, primary):** with I₀, mapped median block ΔE < raw for **both** pairs on **3/3** slides; p95/median not increased; tiling and seams pass.
- **B (PAR, VM vs Reinhard):** fl_vm(got_fit, I₀) − Reinhard CI > 0 for ≥ 2/3 encoders.
- **C (adopt Cellpose‑free):** got_fit is adopted as the CLI per‑slide default if, on PAR, fl_vm(got_fit) is non‑inferior to fl_vm_cp (CI lower > −0.01 for ≥ 2/3 encoders).
- **D (adopt I₀):** I₀ becomes default if A is met and, on PAR, I₀ is non‑inferior to no‑I₀ (CI lower > −0.01 for ≥ 2/3 encoders). The I₀ vs no‑I₀ PAR comparison is read from the top‑1 means and bootstrap of the two 84 runs.

**Diagnostic (run while R16.39 was in progress; descriptive, not a rule).** Tile‑level median ΔE of tile‑mean Lab on *registered* PAR crops, on the same 3 WSI test slides (fl_ps_cp, R16.38c):

| pair | raw | mapped | Reinhard |
|---|---|---|---|
| Grundium–Hamamatsu | 13.2 / 14.6 / 10.1 | **0.8 / 1.2 / 1.5** | 1.3 / 1.6 / 1.4 |
| Grundium–Leica | 39.8 / 46.8 / 24.5 | **1.6 / 1.6 / 2.3** | — |

- So the per‑slide map works for Hamamatsu at tile level. The R16.37c WSI failure lies in the *whole‑slide sampling or rendering*.
- **Likely cause:** Hamamatsu I₀ is about 0.947 (OD sum about 0.16 > 0.15), so blank glass passes the tissue test. Glass‑only tiles are then sampled as "tissue", which dilutes the slide moments. I₀ correction (R16.39 run 2) tests this directly.

### R16.40.0 — Pre‑registration: composition stress test (user: "Reinhard does so well in the model test — is it because it is the same tissue? It does bad colour correction on unrelated tissues")

Written before running. Script: `scripts/85_composition_stress.py`.

**Why.** In PAR (and SCORPION) every scanner images the *same* slide, so per‑slide statistics differ only by scanner. Any per‑slide normaliser (Reinhard, per‑slide GOT, fitted‑target per‑slide) cancels the scanner effect perfectly. Composition errors, which appear with unrelated tissue, are invisible to the current benchmark.

**Design** (PAR, 25 non‑calibration slides × 3 scanners). Per‑slide statistics come from a **context** set; the map is applied to all tiles of the slide. Contexts:
- **nat:** all of the slide's tiles.
- **dense / pale:** halves split by Leica raw tissue OD‑sum, with the same split for every scanner.
- **foreign:** the slide's tiles plus an equal number from 3 unrelated slides.

**Methods** (common reference: the calibration slides' Leica tiles):
- **reinhard_ps:** per‑slide Lab mean/std, identical to the PAR Reinhard arm.
- **got_ps:** per‑slide OD moments → GOT.
- Context‑free controls: **reinhard_bt** and **got_bt**, per‑scanner pooled over the 5 calibration slides.

**Measures.**
- **Leakage ΔE:** for the *same tile and scanner*, ΔE of tissue‑mean Lab between the dense‑ and pale‑context fits, and between nat and foreign. An ideal method gives 0.
- **Cross‑scanner ΔE**, matched contexts (nat/nat) vs mismatched (dense on one scanner, pale on the other).
- **FM:** same‑tile top‑1 with matched contexts (dense↔dense, pale↔pale) vs mismatched (dense↔pale), for reinhard_ps, got_ps and got_bt; 3 encoders; case bootstrap.

**Rules.**
- **R1 (user's observation):** reinhard_ps median dense‑vs‑pale leakage ≥ 2.3 ΔE (about 1 JND), and FM mismatched < matched (CI < 0) for ≥ 2/3 encoders.
- **R2:** the same tests are reported for got_ps; the hypothesis is that it leaks too (R16.5–17).
- **R3 (sanity):** the _bt controls show leakage of about 0 by construction.

**Implication.** If per‑slide methods leak materially, the recommended default for building FM training data becomes per‑scanner batch or library maps (≥ 30 slides per scanner). Per‑slide maps become a fallback, and the PAR/SCORPION same‑slide benchmark must always be paired with this stress test.

**Execution.** The colour phase runs on the CPU now. The FM phase runs on the GPU after R16.39.

### R16.39 — Results

**B — fl_vm(got_fit) vs Reinhard: MET 2/3** (no I₀ / with I₀):
- UNI2 +0.017 / +0.016 and Virchow2 +0.094 / +0.088, all CI > 0.
- H‑opt −0.033 / −0.035.

**C — adopt Cellpose‑free: MET 3/3.** fl_vm(got_fit) − fl_vm(cp):
- H‑opt +0.001 [−0.004, 0.006]
- UNI2 −0.000 [−0.001, 0.001]
- Virchow2 −0.003 [−0.007, 0.002]
- All lower bounds > −0.01.
- At colour‑only level got_fit is slightly behind cp (Virchow2 −0.017), but the VM erases the difference.
- → **The per‑slide CLI default becomes got_fit:** whole‑tissue moments → fitted target. Cellpose is used once, only on the reference slides.

**D — I₀ on PAR:** fl_vm(i0) − fl_vm(no i0) = −0.003 / −0.001 / −0.006, so non‑inferior 3/3. (The I₀ here came from the faulty bright‑pixel estimator, see below.)

**A — WSI with I₀: NOT MET.**

| Hamamatsu median block ΔE | c024 | c079b | c092a |
|---|---|---|---|
| raw | 9.7 | 10.5 | 12.1 |
| mapped, no I₀ | 23.6 | 18.2 | 26.8 |
| mapped, with I₀ | **8.8** | 17.4 | 25.5 |

- Leica passes in every configuration (1.3–7.0 vs raw 25–43). Tiling 0; seams unchanged.
- Per‑slide statistics without Cellpose take **2–7 s per slide**, vs 27–53 s with Cellpose.

**Root cause of the Hamamatsu WSI failure — the WSI tile sampler, not the map.**
- Hamamatsu slide moments sampled from the whole slide were 3–4× too light compared with the registered crops of the same slides (mean OD ≈ 0.36 vs 1.39). Grundium and Leica agreed within 5–10%.
- A sample montage showed 10 of 12 sampled Hamamatsu "tissue" tiles were **blank glass**.
- Hamamatsu glass is genuinely grey‑pink: I₀ ≈ (0.85, 0.78, 0.84), OD‑sum ≈ 0.6. So it passed both the thumbnail mask (OD > 0.3; "tissue" covered 22% of the slide vs 10% on Grundium) and the tile test (OD‑sum > 0.15).
- My I₀ estimator (brightest pixels) picked the near‑white unscanned fill instead of the glass. It was right only for c024, which is the one slide that improved.

**Fix (robust sampler, borrowed from slide‑QC tissue detection; applied always):**
- Otsu split of thumbnail OD into tissue and glass, excluding synthetic fill.
- I₀ = median *glass‑class* colour.
- A tile is accepted only if > 50% of its pixels are tissue *relative to I₀*.
- Check (c092a, c079b; 3 scanners): 12/12 accepted tiles are tissue on every scanner (OD‑sum ≥ 3; previously ≈ 0.6 on Hamamatsu).

- **L1.94** — Absolute OD thresholds for tissue are scanner‑dependent: some scanners render the glass well below white. Tissue/glass must be split *relative to the slide's own glass*. Always sanity‑check WSI‑sampled statistics against registered crops of the same slide.

### R16.39b.0 — Pre‑registration: WSI test with the robust sampler

Written before running. Same 3 slides and checks as R16.37; got_fit method.
- **Runs:** `83 --method=got_fit --render=level` (rs) and the same with `--i0`.
- **Rule A unchanged:** mapped median block ΔE < raw for both pairs on 3/3 slides; p95/median not increased; tiling and seams pass.
- **I₀** becomes default only if the `--i0` run meets A and the run without I₀ does not, or if both meet A and I₀ has lower Hamamatsu median ΔE on ≥ 2/3 slides.

### R16.40 — Colour result: per‑slide normalisers leak composition massively (R1 colour part MET)

PAR, 25 slides × 3 scanners. Mean over slides of the per‑slide median tile ΔE [slide‑bootstrap 95% CI]:

| method | leak dense vs pale | leak nat vs foreign | cross‑scanner matched → mismatched |
|---|---|---|---|
| reinhard_ps | **11.0** [10.1, 12.2] | 3.0 [2.4, 3.6] | 2.08 → **11.23** (+9.2 [8.2, 10.4]) |
| got_ps | **11.3** [10.4, 12.3] | 3.3 [2.6, 4.0] | 1.84 → **11.44** (+9.6 [8.5, 10.8]) |
| reinhard_bt | 0 | 0 | 2.78 → 2.78 |
| got_bt | 0 | 0 | 2.58 → 2.58 |

- **R1 colour:** reinhard_ps leakage is 11.0 ≥ 2.3 → **met** (≈ 5 JND). The FM part is pending.
- **R2:** got_ps leaks equally. Per‑slide GOT is no better than Reinhard here; any per‑slide statistic absorbs composition.
- **R3:** the context‑free controls show exactly 0, as expected.
- **Trade‑off:** per‑slide methods win only when composition is identical (same‑slide benchmarks: 1.8–2.1 vs 2.6–2.8). They lose by about 9 ΔE as soon as composition differs between the scans being compared.

- **L1.95** — Same‑slide multi‑scanner benchmarks (PAR, SCORPION) structurally favour per‑slide normalisers, because composition is identical by design. Always pair them with a composition stress test. For FM training data, per‑scanner or per‑batch maps (≥ 30 slides per scanner) are the safe default; per‑slide maps are a fallback for single‑slide scanners only.

### R16.39b — Result: whole‑slide consistency with the robust sampler (got_fit, no Cellpose per slide)

Median block ΔE vs Grundium, raw → mapped:

| pair | c024 | c079b | c092a |
|---|---|---|---|
| Hamamatsu | 9.7 → **2.26** | 10.5 → **1.66** | 12.1 → **2.10** |
| Leica | 25.3 → **3.04** | 36.9 → **1.79** | 43.4 → **1.20** |

- **Primary (mapped median < raw for both pairs, 3/3 slides): MET.**
- **Absolute p95** fell 3–10× (Hamamatsu 11–14 → 3.6–4.4; Leica 33–47 → 3.4–11.5).
- **Tiling** max |Δ| 0. Seam ratios 1.026 / 0.945 / 1.013 vs raw 1.024 / 0.971 / 1.006; c079b differs from raw by 0.026, at the edge of the ±0.02 tolerance.
- **Pre‑registered p95/median ratio:** formally **NOT met**. The ratio rose (e.g. Hamamatsu 1.14–1.31 → 1.58–2.30) because the median denominator shrank 5–20×; it was a poorly chosen measure of spatial drift.
  - Absolute spread (p95 − median) did *not* increase for Hamamatsu (1.35 / 3.27 / 2.32 → 1.30 / 2.16 / 2.30), nor for Leica except c024 (8.1 → 8.5).
  - c024 Leica registration is poor (NCC 0.36), so its residual reflects misregistration.
- **Panel** (`r16_37_wsi_got_fit_lvl_odlin_rs.png`): the three scanners agree visually. Hamamatsu's grey banded glass maps to clean white, and no tile or stripe artefacts are visible.
- **Speed:** per‑slide statistics take 3–10 s per slide (no Cellpose).
- **I₀ (white‑point) run:** also meets the primary rule, but is not better (Hamamatsu median 2.27 / 2.10 / 2.10 vs 2.26 / 1.66 / 2.10). → **I₀ correction is not adopted as default.** The robust *sampler*, which uses I₀ only to decide what is tissue, is what mattered.
- **Caveat (R16.40):** this is a same‑slide test, so a per‑slide map benefits from identical composition across scanners. It establishes "no tiling or seam artefacts, consistent across the whole slide", not composition robustness.

- **L1.96** — The WSI failure was sampling, not mapping. Estimate tissue relative to the slide's own glass, and verify sampled tiles visually once per scanner type.

### R16.40 — FM result: composition mismatch costs per‑slide methods FM consistency (R1 fully MET)

Same‑tile cross‑scanner top‑1; matched context (dense↔dense, pale↔pale) vs mismatched (dense↔pale); case bootstrap.

| encoder | reinhard_ps matched → mismatched | got_ps | got_bt (context‑free) |
|---|---|---|---|
| H‑optimus‑1 | 0.932 → 0.922 (−0.011 [−0.018, −0.005]) | 0.877 → 0.866 (−0.011) | 0.866 → 0.866 (0) |
| UNI2‑h | 0.927 → 0.919 (−0.008 [−0.013, −0.004]) | 0.942 → 0.930 (−0.012) | 0.944 → 0.944 (0) |
| Virchow2 | 0.678 → **0.643** (−0.036 [−0.045, −0.028]) | 0.667 → **0.625** (−0.041) | **0.682** → 0.682 (0) |

- **R1:** Reinhard mismatched < matched (CI < 0) on 3/3 encoders, and colour leakage of 11 ΔE ≥ 2.3 → **MET**. This confirms the user's observation.
- **R2:** per‑slide GOT drops too, on 3/3 encoders. **R3:** the batch control shows 0 drop.
- **Interpretation:**
  - FMs are partly robust to the 11 ΔE leak; the drops are 1–4 points, with Virchow2 the most sensitive.
  - Under mismatch, the context‑free batch map is best on UNI2 and Virchow2 (0.944 / 0.682 vs Reinhard 0.919 / 0.643).
  - Reinhard is best on H‑optimus (0.922 vs 0.866). H‑optimus consistently prefers lightly touched colour (cf. R16.38/39).

- **L1.97** — In realistic retrospective data, slides differ in composition, so the same‑slide benchmark overstates per‑slide methods. The stress test reverses the UNI2/Virchow2 ranking in favour of per‑scanner batch maps.

### R16.41.0 — Pre‑registration: does GOT + virtual microscope recover Reinhard's worst case?

User: "what is the situation that reinhard did the worst? check if our GOT+vmicroscope recovers it".

Written before running. Reinhard's worst observed situation is the R16.40 composition mismatch: per‑slide colour fitted on a dense context for one scanner and a pale one for another. Colour leakage is 11 ΔE, and Virchow2 top‑1 falls 0.678 → 0.643.

Script: `85_composition_stress.py --phase=vm`. Same tiles, contexts, reference (calibration Leica tiles) and bootstrap as R16.40. Arms:
- **vm_got_ps:** per‑slide GOT fitted on the dense or pale context → VM (fixed anchor + generator, as R16.38). Evaluated mismatched (dense↔pale).
- **vm_got_bt:** per‑scanner batch GOT (context‑free) → VM.

**Rules.**
- **Primary:** vm_got_bt − Reinhard(mismatched) top‑1 CI > 0 for ≥ 2/3 encoders → GOT + VM recovers Reinhard's worst case.
- **Secondary:** the same comparison for vm_got_ps (mismatched); and vs Reinhard (matched), i.e. does it even beat Reinhard's *best* case.

### R16.41 — Result: per‑scanner GOT + VM recovers Reinhard's worst case (MET 2/3)

Top‑1 by arm:

| arm | H‑opt | UNI2 | Virchow2 |
|---|---|---|---|
| Reinhard, mismatched (worst case) | 0.922 | 0.919 | 0.643 |
| Reinhard, matched (best case) | **0.932** | 0.927 | 0.678 |
| got_bt (batch colour only) | 0.866 | 0.944 | 0.682 |
| vm_got_ps, mismatched | 0.860 | 0.957 | 0.706 |
| **vm_got_bt** | 0.910 | **0.962** | **0.776** |

**vm_got_bt vs Reinhard (mismatched):**
- UNI2 **+0.043** [0.028, 0.062]
- Virchow2 **+0.134** [0.109, 0.157]
- H‑opt −0.012 [−0.026, 0.002], n.s.
- → **MET 2/3.**

**vs Reinhard's *best* case (matched):** UNI2 +0.035 and Virchow2 +0.098 (CI > 0); H‑opt −0.023.

**vm_got_ps (mismatched) vs Reinhard (mismatched):** MET 2/3 (UNI2 +0.038, Virchow2 +0.063), but H‑opt −0.062. Its own composition drop through the VM (Virchow2 0.760 → 0.706) remains.

**The VM adds on top of batch colour:** vm_got_bt − got_bt is +0.044 (H‑opt), +0.018 (UNI2) and +0.094 (Virchow2).

- **L1.98** — The recommended pipeline (per‑scanner batch GOT → VM) is composition‑proof and beats Reinhard in both its worst and its best case on UNI2 and Virchow2. On H‑optimus it is n.s. vs Reinhard's worst case and −0.023 vs its best. H‑optimus remains the one encoder that favours minimal colour manipulation.

### CLI v0.8 — final recommendation implemented (`scripts/51_vmr_cli.py`)

**Workflow** (retrospective default):
1. `--batch-ref <≥ 30 reference slides> --save-map reference_target.json` builds the physics‑fitted synthetic target. Cellpose runs once, on the reference slides only.
2. `--batch-src <≥ 30 slides of one scanner> --target reference_target.json --save-map scanner.json` pools that scanner's source statistics (equal slide weights).
3. `--input slide --output out --map scanner.json` renders the slide; the default mode is now **r2cons_got** (colour map → fixed anchor → VM). Use `--mode got` for colour only (H‑optimus users).

**Fallbacks:**
- `--map reference_target.json` alone: per‑slide source → fitted target, with a warning.
- No `--map`: legacy per‑slide fit → S60, with a warning.
- `--empirical-target`: pre‑v0.8 pooled reference moments.
- Paired calibration (`--calib-src/--calib-ref`) is unchanged.

**Fixes:**
- **Glass‑relative tissue sampling** (Otsu on a thumbnail; I₀ = glass‑class median; tiles accepted relative to I₀). This replaces the fixed OD > 0.15 test on *gamma‑encoded* values.
- **Lazy zarr reader:** whole slides no longer load into RAM (a Hamamatsu level 0 is about 27 GB).
- **The calibrated VM maps tiles on read** instead of materialising a mapped copy of the slide.

**Tests:** `tests/test_vmr_cli.py` (grey glass is not tissue, I₀ = glass not fill; all‑tissue fallback). Result: 14 pass, 1 xfail (pre‑existing). Smoke: `scripts/68g_v08_smoke.py`.

### vmicroscope 0.8.0 — installable package (`vmicroscope/`, standalone)

User: "make this as a python package that I can install in different machines … optimise it at numba level … HPC like O2"; name `vmicroscope`, weights external, O2 CPU + GPU.

- **Colour core:** numpy + numba, no torch.
  - A fused uint8 → OD lookup → 3×3 affine → sRGB kernel, plus OD sufficient‑statistics kernels.
  - Serial, GIL‑free kernels run in parallel over a bounded thread pool.
- **VM:** torch, as the `[vm]` extra. Cellpose target fitting is the `[target]` extra.
- **CLI:** `vmicroscope target | batch | calibrate | render | check`.
  - SLURM array sharding; resumable, atomic outputs; JSON sidecars.
  - Templates in `slurm/` for O2.
- **Agent briefing:** `skills/vmicroscope/SKILL.md` (findings, target recipe, pitfalls, FM with/without VM protocol).

**Verification:**
- **Clean venv install without torch:** 11 tests pass.
- **With torch:** 12 tests pass.
- **Parity vs CLI v0.8** (same map and region): colour 100.00% identical (max 1 grey level); VM 99.7% identical (max 1).
- **Speed:** colour kernel 46 Mpx/s per thread vs 16 for the torch‑CPU path.

**Issues found and fixed during packaging:**
1. **Encode table:** the 16‑bit sRGB table rounded 0.1% of values off by 1. An exact level‑boundary correction now makes it identical to the closed‑form encode.
2. **cuDNN autotune:** `cudnn.benchmark` re‑tuned on every batch size, and batch sizes vary because glass tiles are skipped. Removed.
3. **GPU memory:** a batch of 4 overfilled the 10 GB GPU, and Windows paged silently (minutes per batch). The batch size is now automatic from free GPU memory.
4. **Stale processes:** 9 queued research processes from terminal input were still running. They duplicated 83/84/85 and the v0.8 smoke test, competing for the GPU and re‑writing outputs. Stopped by PID; the v0.8 reference outputs were verified intact by timestamp.

- **L1.99** — Before timing or re‑running anything, list running processes: queued duplicate jobs silently distort speed and can overwrite results.

### R16.42.0 — 2026‑12‑12 — Pre‑registration: GT450 as the texture target (user: "lets try GT450")

Written before running. Same design, data, seeds and rule as R16.31 (`79_texture_target.py --targets=GT450`), with one change: the texture and finest‑band target id is GT450.

**Arm validity.** Both the generator (`r2_cons_got`: train S210 / S360 / S60 / SQ / GT450) and μ (`step1_mu_v5_loP`: same list) were trained with GT450 as a target code. This is checked from the checkpoint info, so the GT450 code is learned, not untrained.

**Prior expectation** (stated before running): GT450 is the sharpest PLISM scanner, with about 2.8× S60's B5 power. Under R16.31's monotone trend, fidelity is expected to fall further, and top‑1 may change by about ±0.01. Earlier hmB/hmC (R1.x), which re‑inserted GT450 fine detail, broke nuclear‑mask correspondence.

**Rule** (unchanged from R16.31). GT450 replaces S60 if:
- top‑1 lower CI > −0.01 vs S60 for ≥ 2/3 encoders; and
- detail‑fidelity lower CI > −0.005.

Power is reported. If power rises without fidelity, the extra detail is classed as hallucinated.

### R16.42 — Result: GT450 texture target NOT adopted (keep S60)

| Texture target | Fine‑band power vs raw | Detail fidelity | top‑1 H‑opt / UNI2 / Virchow2 |
|---|---|---|---|
| S60 | 0.464 | **0.736** | 0.921 / 0.968 / 0.767 |
| GT450 | 0.494 | 0.730 | 0.924 / 0.966 / 0.763 |

GT450 − S60:
- **top‑1:** +0.003 [−0.007, 0.015] / −0.001 [−0.004, 0.001] / −0.004 [−0.015, 0.005]. Non‑inferior on 2/3 encoders (Virchow2's lower CI is −0.015 < −0.01).
- **Fidelity:** −0.0056 [−0.0066, −0.0048]. Fails (lower CI < −0.005).
- **Power:** +0.030 [0.022, 0.038].

**Rule:** keep S60. This is the same pattern as S210 and SQ: more fine‑band power and less agreement with independent real scans, so the extra detail is partly invented. Model scores are unchanged within ±0.004.

Across the four tested targets, fidelity ranks S60 0.736 > SQ 0.732 > S210 0.730 ≈ GT450 0.730, and every one beats raw (0.720). Package 0.8.1 exposes `--texture-target`; the default stays S60.

**Open (user question: "how do we know the model is well trained?").**
- The training loss of `r2_cons_got` was still falling at 30k steps: 0.135 at 5–7.5k → 0.106 at 27.5–30k, about −0.006 per 10k.
- There was an early blow‑up in the first 2.5k steps (mean 43).
- No validation loss, step ablation or data‑scaling study exists for this model.
- Training data is PLISM only: one tissue microarray set, 5 target scanners.
- Adequacy is supported only indirectly: external generalisation (SCORPION, PAR) and information preservation (G3b).
- A step / validation‑loss study (R16.43) has been proposed to the user.

### R16.43a.0 — 2026‑12‑12 — Pre‑registration: blur / defocus sweep of the current VM (baseline before a restoration retrain)

User: "we need significant addition in blur, defocus and related augmentation up to 5 microns … is it that we show the blur and reconstruct the original from the blur?"

**Answer recorded.** No. The generator learns *source scanner → real target scanner* (paired, registered PLISM). The source receives mild texture augmentation (Gaussian σ 0.13–0.53 µm, down‑up ×≤1.6, sharpen, noise; each with p = 0.5). It never learns blurred → original, and has no defocus PSF or blur above about 0.5 µm. The user chose **restoration** as the goal, and a baseline before retraining.

Written before running. Script: `scripts/87_blur_sweep.py`.
- **Data:** 600 stratified PAR evaluation tiles (non‑calibration, QC‑passed), 3 scanners.
- **Pipeline:** calib_vm with texture S60, identical to R16.31 tex_S60, with the same seeds.
- **Blur:** applied in linear light to the source before the pipeline. Gaussian (FWHM) and disk defocus (diameter) at 1, 2, 3 and 5 µm, plus sharp.
- **Harness check:** the sharp condition must reproduce `calib_vm_ind`. Exact equality is not required: the batch size changed 16 → 8 and bf16 numerics may differ by ≤ 1–2 grey levels.

**Measures** (VM(blurred) and raw‑blurred):
- **fid_self:** DoG correlation with the original sharp scan of the same scanner, i.e. "reconstruct the original".
- **fid_cross:** DoG correlation with independent sharp scans of the other scanners.
- **Fine‑band power** vs sharp raw.
- **top‑1:** query from blurred input vs gallery from sharp input, cross‑scanner; 3 encoders.

**Descriptive** (no adoption rule; this defines the retrain's targets):
- **(a) Breakdown point:** the blur level where VM fid_self falls below raw‑blurred fid_self, or top‑1 drops by > 0.05 from sharp.
- **(b) Restoration headroom:** the gap between VM(blurred) and VM(sharp) per level.
- **(c) Hallucination signature:** power ≥ the sharp VM's while fid_self falls.

**Planned next (R16.43b, pre‑registered after (a)–(c)):** restoration retrain.
- Heavy physical augmentation: disk / Gaussian defocus up to 5 µm, spatially varying, motion/stitching, JPEG, noise.
- Restoration target: the sharp original or target scanner.
- 60k steps, held‑out‑core validation loss, checkpoints.
- Adoption only if fid_self (restoration fidelity, not sharpness) and top‑1 improve on blurred inputs without loss on sharp inputs.

### R16.42b.0 — 2026‑12‑12 — Pre‑registration: is the generator adequately trained for the GT450 code?

User: "could the failure of GT450 model suggest that we did not train properly". R16.42's fidelity metric measures agreement with *other* scanners' real scans, which penalises any GT450‑specific detail even from a perfect renderer. This test uses the right ground truth: the **real GT450 scan of the same glass**.

Written before running. Script: `scripts/88_gt450_fidelity.py`.
- **Data:** PLISM GMH registered tiles (192 px, linear, S60 frame). The generator's held‑out **validation cores** vs a matched sample of 250 training locations.
- **Rendering:** the production pipeline (GOT anchor → 2‑step generator → μ finest band), for target r ∈ {S60, GT450} and all 5 other sources (P = unseen).
- **Comparison:** against the real target scan, centre 160 px.

**Metrics.**
- **coh:** per‑band correlation (B4 ≈ 1.8–3.7 µm, B5 finest) with the real target, maximised over ±2 px shifts. This handles residual registration; GT450 has the larger residual offset in the S60 frame.
- **power:** band power vs the real target.
- **Baselines:** identity (raw source) and anchor only. Gain = model − identity; core bootstrap.

**Pre‑registered reading.**
- **GT450 training deficit:** the validation gain for GT450 is < 0.5 × S60's gain in the same band.
- **Overfitting:** the train − validation gain is > 0.02 for either target.
- **Adequate:** neither flag, and the GT450 gain CI is > 0.
- If deficit or overfitting is flagged, the R16.43b retrain (longer, validated, augmented) also targets GT450 and the generalisation gap.

### DESIGN DECISION (user) — 2026‑12‑12 — Sharp texture target preferred; harmless invented fine detail accepted

User: "we need a good model — the problem with S60 is it blurs even good microscopes and so we are losing details. so we need a sharp model even if it slightly invents harmless fine details."

**Consequence.** The R16.31/R16.42 detail‑fidelity veto (agreement with other scanners' real scans) no longer blocks a sharper default. It is replaced by an explicit **harmlessness** test: cells must not be moved, created or destroyed, and FM consistency and information must hold.

Observed output sharpness (fine‑band power vs raw): S60 0.464, GT450 0.494, SQ 0.500, S210 0.545.

Every target keeps only about half of raw's fine‑band power, because the finest band comes from μ (flaw F1, over‑smoothing). Substantial sharpness gains therefore require the retrain (R16.43b: sharp target + a generated finest band + defocus augmentation).

### R16.44.0 — Pre‑registration: sharpest harmless texture target as the new default

Written before running.
- **Candidates:** S60, SQ, S210, GT450 (existing PAR renders `tex_*` / `calib_vm_ind`) and **S360** (rendered now with `79_texture_target.py --targets=S360`, same pipeline and seeds).
- **Data:** 600 PAR evaluation tiles (the R16.43a subset) × 3 scanners. Script: `scripts/89_sharp_harmless.py`.

**Measures.**
1. **Nucleus correspondence:** Cellpose v3 nuclei (explicit greyscale inversion, diameter 17) in the VM output from scanner a vs in the **real scan of the same tile on scanner a**. Instance F1 at IoU ≥ 0.5, plus the nucleus count ratio. Reference: real scanner a vs real scanner b (natural cross‑scanner variability).
2. **Sharpness:** fine‑band power and Laplacian variance vs raw.
3. **FM consistency:** same‑tile top‑1 (3 encoders) on the full PAR evaluation set, from R16.31/R16.42 (S360 encoded now).

**Rule.** A candidate is *harmless* if:
- nucleus F1 ≥ S60's − 0.02 (case bootstrap lower CI > −0.03);
- the count ratio is within ±10% of S60's; and
- top‑1 lower CI > −0.01 vs S60 for ≥ 2/3 encoders.

The **sharpest harmless** candidate (highest fine‑band power) becomes the package default `--texture-target`. If none is harmless, S60 stays and the sharpness goal moves entirely to the R16.43b retrain.

### R16.43b.0 — 2026‑12‑12 — Pre‑registration: sharp, signature‑erasing restoration retrain

User: "the longer training, new augmentations, reconstruction from blur … texture is key, so a lot of steps to reconstruct texture from degraded texture, particularly in the sub‑micron range where we know the microscope signatures are, to disrupt it or overwhelm it with a synthetic signature that can be consistent."

Written before running. Trainer: `scripts/90_train_sharp.py` (smoke test passed). Evaluation: `scripts/91_eval_sharp.py`. Same PLISM data, split, five target codes, GOT anchor and VMRNet architecture as `r2_cons_got`.

**Changes, each motivated by a finding.**
1. **Signature bottleneck.** The finest à‑trous band (level 0, about 0.9–1.8 µm periods: sensor noise, vendor sharpening, demosaicing, JPEG) is always erased from both generator inputs, in training and inference. The source signature physically cannot reach the output.
2. **Absolute synthesis.** The generator produces levels 0 + 1 of the real target scanner's texture as absolute values, not a residual on the source. Output = anchor − fine(anchor) + generated. No μ (μ's over‑smoothing was flaw F1). Every output carries one synthetic signature.
3. **Band balance.** Target = RS·(band1 + 3·band0), inverted at inference, so the low‑power finest band is not ignored by the MSE (the cause of soft outputs).
4. **Cross‑source consistency.** Two different scanners of the same location with the same noise must give the same clean estimate (weight 1).
5. **Degradations** (linear light): disk/Gaussian defocus 0.3–5 µm (log‑uniform, p 0.6), spatially varying focus (p 0.3), motion/stitching (p 0.15), down‑up ×≤2.5 (p 0.3), JPEG 50–95 (p 0.3), noise (p 0.5), mild sharpening (p 0.2).
6. **Reconstruction from blur.** 30% of pairs are a forced‑blur image → its own sharp original (same scanner).
7. **Length and monitoring.** 100k steps (vs 30k), warmup 2k, spike guard, EMA. Held‑out‑core validation every 2k steps: flow loss (sharp, 2 µm‑defocused, second source) and cross‑source consistency. Checkpoints every 20k steps.

**Evaluation (R16.44b)** vs the production model (`r2_cons_got` + μ, S60), on PAR with the calib_vm colour pipeline and the same seeds. For new‑model texture targets S60 and S210, plus the R16.44 winner if different:
- full‑set same‑tile top‑1 (3 encoders);
- nucleus correspondence vs the real same‑scanner scan (Cellpose F1, count ratio);
- fine‑band power and Laplacian variance;
- **signature spread** (across‑scanner CV of fine‑band power for the same tiles);
- restoration fid_self at disk 2/3/5 µm and Gaussian 3 µm vs the old VM and blurred raw (R16.43a).

**Adoption rule** (new model + target T becomes the package default). All must hold:
1. **Harmless** vs old S60: nucleus F1 ≥ −0.02 with lower CI > −0.03; count within ±10%.
2. **top‑1:** lower CI > −0.01 for ≥ 2/3 encoders.
3. **Sharper:** fine‑band power > old S60's, and > the R16.44 winner's.
4. **Restores:** fid_self higher than the old VM at disk 2 µm and disk 3 µm.

Among passing targets, choose the sharpest. Also check the validation curve: if validation loss rises while training loss falls, use the best‑validation checkpoint and report it. Signature spread is reported; the hypothesis is lower than old.

If no target passes, the package keeps the current model plus the R16.44 default, and the retrain is reported as negative.

### AMENDMENT (user decision, before any R16.43a/42b/44/44b results) — 2026‑12‑12 — Biology is the gate; frozen‑FM scores are secondary

User: "we just need to be sure the biology is not altered as we will train a new foundation model that will learn the controlled synthetic signature that will be consistent across images. so it does not matter if it does not work well with current foundation models — if it works great, but it is okay if it does not."

Applies to R16.44 and R16.44b. Written before their results exist.

**Gate: biology preserved.** Output vs the real scan of the same tile on the same scanner (Cellpose v3 nuclei); vs the production default (old S60):
- nucleus instance F1 ≥ −0.02, with lower CI > −0.03;
- nucleus count ratio within ±10%;
- matched‑nucleus area error (|log area ratio|) not larger by > 0.05;
- matched‑nucleus mean OD error (staining) not larger by > 0.05.

**Goal: signature controlled** (primary success measure of R16.44b):
- **scanner‑ID accuracy:** logistic regression on the output's high‑frequency log power spectrum, 5‑fold CV grouped by case; chance 0.333. It should fall toward chance and below the old model.
- **across‑scanner CV of fine‑band power** for the same tiles, which should fall.

**Reported, not gating:**
- frozen‑FM same‑tile top‑1 (H‑optimus‑1 / UNI2‑h / Virchow2);
- sharpness (fine‑band power, Laplacian variance);
- detail fidelity;
- restoration fid_self.

**Selection.** Among options that pass the biology gate, prefer the one with the lowest scanner‑ID accuracy. Then the sharpest (user preference for sharp output). The retrained model must also beat the old model on scanner‑ID accuracy to replace it.

**Stated limitation.** Sub‑micron chromatin and nucleolar texture is deliberately re‑synthesised by the erasure design, so it is not faithful at that scale. Nucleus‑level biology (position, existence, size, staining) is what the gate protects. The FM study should not draw conclusions from sub‑micron chromatin pattern.

### R16.43a — Result: the current VM does not restore blur; it breaks down at about 2 µm

600 PAR tiles × 3 scanners. **Harness check:** sharp vs calib_vm_ind, max |Δ| 1 and mean 0.005 → OK.

| blur | VM fid_self | raw‑blurred fid_self | VM power | VM top‑1 H‑opt / UNI2 / Virchow2 |
|---|---|---|---|---|
| sharp | 0.960 | 1.000 | 0.465 | 0.947 / 0.976 / 0.839 |
| disk 1 µm | 0.926 | 0.979 | 0.356 | 0.948 / 0.974 / 0.826 |
| Gaussian 1 µm | 0.895 | 0.950 | 0.287 | 0.949 / 0.975 / 0.709 |
| disk 2 µm | 0.830 | **0.877** | 0.228 | 0.936 / 0.974 / **0.251** |
| Gaussian 2 µm | 0.708 | **0.763** | 0.105 | 0.914 / 0.964 / **0.069** |
| disk 3 µm | 0.628 | 0.661 | 0.122 | 0.852 / 0.936 / 0.043 |
| Gaussian 3 µm | 0.525 | 0.576 | 0.041 | 0.751 / 0.800 / 0.026 |
| disk 5 µm | 0.227 | 0.251 | 0.040 | 0.502 / 0.360 / 0.020 |
| Gaussian 5 µm | 0.292 | 0.330 | 0.009 | 0.247 / 0.099 / 0.013 |

- **(a) Breakdown point.** At every blur level the VM's fid_self is *below* the blurred raw tile's: the current model adds no restoration and slightly degrades further. Virchow2 consistency collapses from 2 µm (0.84 → 0.25 / 0.07). H‑opt and UNI2 hold to about 2 µm and fall by 3–5 µm.
- **(b) Restoration headroom** is the full gap to sharp: 0.13–0.73 fid_self.
- **(c) No hallucination signature.** Power falls monotonically with blur; the current model never invents detail on blurred input.
- **Conclusion.** Restoration requires training for it. This motivates R16.43b.

### R16.42b — Result: no overfitting; GT450 finest‑band deficit (B5) found, B4 fine

PLISM GMH, validation cores vs a training sample; gains are model − identity coherence with the real target scan.

| band | S60 val gain | GT450 val gain | train − val (S60 / GT450) |
|---|---|---|---|
| B4 | +0.007 [0.006, 0.009] | +0.005 [0.004, 0.007] | +0.000 / +0.001 |
| B5 | +0.056 [0.051, 0.060] | +0.024 [0.021, 0.028] | −0.002 / −0.001 |

- **Overfitting: none.** Train ≈ validation for both targets (|Δ| ≤ 0.002). The model generalises to held‑out cores.
- **B4: adequate for GT450.** The gain is 0.71 × S60's, above the 0.5 threshold.
- **B5: GT450 DEFICIT flagged.** The gain is 0.43 × S60's. B5 power for GT450 is 0.67 of the real GT450 scan vs 1.00 for S60: the finest band (from μ) under‑renders GT450's real fine texture.
- **Answer to the user's question.** Partly yes. The generator's B4 is adequately trained for GT450; the μ‑rendered finest band is not. The R16.43b retrain replaces μ with a generated, band‑balanced finest band, which addresses exactly this.

### R16.44 — Result: S210 is the sharpest biology‑preserving texture target for the current model

S360 render (R16.31 harness):
- **top‑1:** −0.010 / −0.008 / +0.003 vs S60;
- **fidelity:** 0.721 (lowest of all, equal to raw);
- **power:** 0.544.

Biology (600 tiles × 3 scanners; Cellpose vs the real same‑scanner scan). Reference real‑scanner‑a vs real‑scanner‑b F1 = 0.670.

| target | nucleus F1 (Δ vs S60 [lo]) | count Δ | area err Δ | nuclear OD err Δ | power | Laplacian var | top‑1 | biology |
|---|---|---|---|---|---|---|---|---|
| S60 | 0.806 | — | — | — | 0.465 | 0.201 | 0.921 / 0.968 / 0.767 | ✓ |
| SQ | 0.839 (+0.032 [0.028]) | +4.4% | −0.013 | −0.010 | 0.500 | 0.277 | 0.925 / 0.966 / 0.758 | ✓ |
| **S210** | 0.836 (+0.029 [0.024]) | +1.5% | −0.012 | −0.023 | **0.545** | 0.308 | 0.926 / 0.966 / **0.779** | ✓ |
| S360 | 0.783 (−0.023 [−0.038]) | −2.0% | +0.005 | +0.007 | 0.550 | 0.311 | 0.911 / 0.960 / 0.769 | ✗ |
| GT450 | 0.841 (+0.034 [0.028]) | +5.1% | −0.013 | −0.006 | 0.494 | 0.291 | 0.924 / 0.966 / 0.763 | ✓ |

**Findings.**
- **Sharper targets preserve nuclei *better* than S60:** SQ, S210 and GT450 have nucleus F1 +0.03 higher, area and OD errors smaller, count closer. S60's softness costs nucleus correspondence. This contradicts the worry behind R16.31, where lower "fidelity" (agreement with *other* scanners) was not a biology loss.
- **S360 fails** the biology gate.
- **Decision (per rule):** the package default texture target becomes **S210**: sharpest biology‑preserving, best Virchow2 top‑1, top‑1 non‑inferior 3/3. This holds unless R16.44b replaces the model.

- **L1.100** — "Agreement with other scanners' scans" and "biology preserved" are different measures. S60 maximised the former and was the *worst* on nucleus correspondence among the Hamamatsu‑family/GT450 targets. Gate on biology against the same‑scanner real scan.

**R16.43b relaunch note (2026‑12‑13).**
- The first launch was stopped after about 35 min. Its log showed only step 0, which suggested more than 1 s/step.
- Profiling with `--profile 600` on an idle GPU found the code is not slow:
  - batch 0.006 s, degrade 0.022 s, net/optimiser/EMA 0.193 s;
  - total ≈ 0.22 s/step;
  - reserved GPU memory flat at 6.25 GB, so no memory creep.
- **Cause:** the console display through `Tee-Object` lagged. A direct relaunch printed `step 500` at 111 s, once the buffer flushed, so the training itself was running at normal speed. The first run was probably healthy too.
- Robustness edits only; the recipe is unchanged:
  - validation runs in chunks of 16 tiles, with the allocator cache freed afterwards;
  - spike‑guarded steps no longer `continue` past logging or checkpoints. This edit lands after launch, so the running process still has the old guard; a skipped step at a multiple of 2,000 or 20,000 only drops one log line or one intermediate checkpoint;
  - a progress line every 500 steps.
- Relaunched at 23:31 for 100k steps, expected to take about 6 h. The R16.44b evaluation is chained via `scripts/run_r1644b.ps1`.
- Pre‑registration and gates are unchanged.

### R16.44b result + audit — 2026‑12‑13 — sharp_v1 is NOT adoptable. Evaluation output was invalid (NaN); the model is unstable out of domain

**Training (R16.43b).**
- Completed 100k steps in 5.7 h; 142 steps were skipped by the spike guard.
- Final validation (PLISM held‑out cores): sharp 0.651, blur2um 0.745, src2 0.555, cons 0.058. The curve was flat from about 90k.

**R16.44b as run (`logs/r16_44b.log`) is INVALID.**
- PAR fine‑band power came out at 20–180× raw (e.g. new_S360 power 101 vs raw ≈ 0.5), and nucleus F1 at 0.007–0.72.
- **Cause:** the generator's flow trajectory diverges to NaN on some PAR tiles (S360: 64/64 tiles at 32 steps). The clamp and uint8 cast turned NaN into garbage. The scanner‑ID and spread numbers are therefore also invalid.

**Stage‑by‑stage audit** (`scripts/92`–`98`):
1. **In domain (PLISM held‑out cores) the model is sane** (`93`).
   - Generated fine power vs the real target: 0.44 at 1 step (conditional mean) → 0.87–0.95 at 32 steps.
   - Output difference across source scanners is 8.4e‑4, against 3.8e‑3 across noise seeds and 9.8e‑3 for real fine power. The source‑signature removal works in domain.
   - Velocity error is smooth over t; no explosions (|v| ≤ 8).
2. **Out of domain (PAR) it is unstable** (`94`–`97`).
   - Max |v| is 15–70 on "good" tiles, and 10³–10⁵ on others from the very first steps.
   - |z| grows from 4.7 to 5×10⁵ by step 5, and to 10³² later.
   - It is tile‑wide and not tied to white background. It happens in fp32 too, and at 192‑px crops.
   - Mechanism: VMRNet has no normalisation layers, and off‑distribution conditioning gives a high‑gain feedback along the ODE.
3. **Sampler.**
   - The evaluation used 2 Euler steps (`linspace(0,1,3)`), which under‑renders: 0.46× power even in domain.
   - An x̂‑clamped sampler (x̂ = z + (1−t)v clipped; each step a convex combination) removes all NaN on PAR. S60 median power/raw becomes 0.85–1.1, but p95 is 2.4–3.4.
   - S360 is still 4.6× median and 27× at p95, so the predictions themselves are wrong out of domain.
4. **Design flaws found.**
   - (a) **Leaky erase:** `x − band0(x)` leaves 15–21% of band‑0 power (the a‑trous band operator is not idempotent).
   - (b) **Target inversion:** `fine_from(fine_target(x))` has 8% error and 1.2–1.3× power (band leakage).
   - (c) **Train/inference anchor mismatch:** training anchored colour to the *target* scanner; the PAR/package pipeline anchors to S60 for every texture target. Non‑S60 targets are off‑distribution (S360 worst).
   - (d) **Domain coverage:** PLISM is a single‑lab TMA with no stain/colour augmentation, and PAR conditioning falls outside it.
   - (e) **Validation measured only the flow loss in domain.** It never sampled, and never checked NaN or power out of domain, so the failure was invisible for 6 h.

- **Decision:** sharp_v1 is not adopted. The old production model stays; the package default texture target is S210 (R16.44).
- **L1.101** — Validate a generative model by *sampling* on out‑of‑domain data (NaN rate, power ratio, p95) during training, not by in‑domain flow loss. Normalisation‑free conditional flows can diverge on unseen conditioning even when in‑domain loss is good.

### R16.38.0 — 2026‑12‑11 — Pre‑registration: fitted‑target per‑slide colour → virtual microscope vs Reinhard alone

User: "check if passing the output through virtual microscope and then check if it is better than reinhard alone."

Written before running. Script: `scripts/84_par_fit_vm.py`. Run after R16.36/37, using the per‑slide method selected by R16.36.
- **Data:** PAR R11f tiles; evaluation on the 2,676 non‑calibration QC tiles (as R16.27–31).
- **Fitted target:** fitted to the Leica tiles of the 5 PAR calibration slides (a "few clean reference slides" on one microscope; organ‑matched).

**Arms.**
- `fit_ps`: per‑slide fitted‑target colour only.
- **`fit_vm`:** fit_ps colour → *fixed* anchor (target moments → S60) → generator plus finest band (R16.28 pipeline, scanner‑specific seeds).
- Comparators (existing): Reinhard, raw, calib_pr, calib_vm_ind, r2cons_got_ind.

**Measure:** same‑tile cross‑scanner top‑1, 3 encoders, case bootstrap.

**Rule.**
- **Primary:** `fit_vm − Reinhard` top‑1 CI > 0 for ≥ 2/3 encoders → the no‑glass VM pipeline beats Reinhard.
- Secondary: fit_vm vs fit_ps (does texture add?), fit_vm vs calib_vm_ind (no glass vs glass), fit_vm vs per‑slide VM (r2cons_got_ind).

### R16.5.0 — 2026‑12‑10 — Pre‑registration: composition sensitivity of statistic‑matching colour maps (user question)

User: "is the pale tissue issue because of the composition of the slide? where reference had a lot of nuclei while the slide under investigation did not?"
- In PLISM Part A the composition was identical: the same glass and the same tile locations.
- Composition mismatch is nonetheless a known failure mode of statistic matching in deployment, and is tested here. Script: `scripts/64_composition_test.py` (CPU).

**Design.**
- **Data:** PLISM registered tiles; targets S60 and GT450; the 5 other registered scanners as sources.
- **Target statistics:** a random 200 training tiles of the target scanner (as in Part A).
- **Source fitting sets (training tiles of the source scanner):**
  - **balanced:** a random 200 tiles;
  - **dense:** the top quartile by tile mean OD‑sum;
  - **pale:** the bottom quartile, among tiles ≥ 50% tissue.
- **Methods:**
  - Reinhard;
  - GOT;
  - **GOT‑cw:** composition‑weighted moments. Per fitting set, K‑means with K = 3 on tissue‑pixel OD (initialised at OD‑sum terciles, sorted by OD‑sum); each cluster gets equal total weight in the mean and covariance. The same applies to the target statistics.
- **Evaluation:** all validation tiles of the source are mapped and compared with the real target tiles; compartment ΔE (nuclei, pale).

**Measures.**
- **Composition sensitivity:** for a fit set f ∈ {dense, pale}, |ΔE(f) − ΔE(balanced)|, averaged over sources; core bootstrap.
- **Accuracy:** ΔE under the balanced fit.

**Rules.**
1. **Composition is a material problem** if GOT's sensitivity is ≥ 0.5 ΔE for nuclei or pale in either skew and target. This is about half a just‑noticeable difference.
2. **GOT‑cw is adopted** if it reduces GOT's sensitivity (CI of the difference < 0) in ≥ 3/4 of {dense, pale} × {S60, GT450} for at least one compartment, and its balanced‑fit ΔE is not worse than GOT's by > 0.2 for either compartment.

### R16.5 result — 2026‑12‑10 — composition is a large, real problem; equal‑weight GOT‑cw halves it but costs accuracy on balanced fits → not adopted

`logs/r16_5.log`; `fig_aisn/r16_5_composition_*.csv`.

**Sensitivity** = mean |ΔE(skewed fit) − ΔE(balanced fit)|, all validation tiles, 5 sources:

| Target | Compartment | Skew | Reinhard | GOT | GOT‑cw | GOT‑cw − GOT [CI] |
|---|---|---|---|---|---|---|
| S60 | nuclei | dense | 12.5 | 10.4 | **3.8** | −6.5 [−6.9, −6.0] |
| S60 | nuclei | pale | 18.8 | 13.6 | **9.9** | −3.6 [−4.1, −3.1] |
| S60 | pale | dense | 11.1 | 13.4 | **6.6** | −6.5 [−7.1, −5.8] |
| S60 | pale | pale | 10.6 | 9.7 | **8.2** | −1.3 [−1.8, −0.7] |
| GT450 | nuclei | dense | 9.6 | 8.9 | **4.8** | −4.0 [−4.2, −3.9] |
| GT450 | nuclei | pale | 11.5 | 12.2 | **6.0** | −6.2 [−7.1, −5.3] |
| GT450 | pale | dense | 7.3 | 8.3 | **3.5** | −4.8 [−5.0, −4.6] |
| GT450 | pale | pale | 8.5 | 7.5 | **5.4** | −2.1 [−2.7, −1.6] |

**Balanced‑fit accuracy, GOT‑cw − GOT:**
- nuclei: +0.19 (S60, n.s.), +0.40 [0.30, 0.51] (GT450);
- pale: +0.77 [0.64, 0.92] (S60), +0.47 [0.26, 0.67] (GT450).

**Rules.**
1. **Composition is a material problem: YES, by a wide margin.** Fitting on a skewed tile set (top or bottom density quartile) shifts colour error by 9–19 ΔE for Reinhard and for GOT, against ≈ 1–3 ΔE for a balanced fit.
   - This is the deployment risk the user raised. Absolute colour fidelity depends on the slide having a similar tissue composition to the reference.
   - Cross‑scanner *consistency* of the same slide is unaffected (same composition on every scanner), which is why SCORPION, PAR and PLISM‑consistency results did not show it.
2. **GOT‑cw adoption: NOT MET.**
   - Sensitivity reduction: 8/8 combinations (CI < 0).
   - But balanced‑fit ΔE is worse than GOT by > 0.2 (pale +0.77 / +0.47; GT450 nuclei +0.40).
   - Cause: equal cluster weights change the statistics even when composition already matches.

**Interpretation.** Statistic matching cannot tell "this slide has more nuclei" from "this scanner renders darker".
- Equal cluster weighting removes much of the confusion (sensitivity −40 to −70%), but imposes an artificial 1 : 1 : 1 composition on every slide, including the reference.
- **Better fix, now pre‑registered as R16.6:** *composition‑matched* GOT (GOT‑cm). Source clusters are re‑weighted to the **reference's natural cluster proportions**, and the target statistics stay natural. With a balanced fit this approximately reduces to GOT; with a skewed fit it removes the composition difference.

**Lesson L1.71:** consistency tests (same slide, different scanners) cannot reveal composition bias in statistic‑matching normalisers. Absolute fidelity needs composition‑skew tests.

### R16.6.0 — 2026‑12‑10 — Pre‑registration: composition‑matched GOT (GOT‑cm)

Written before running. Same harness as R16.5 (`64_composition_test.py`); method `got_cm` is added.

**Method.**
- **Target:** natural OD moments, plus natural cluster proportions p_t (k‑means K = 3 in OD, clusters ordered by OD‑sum).
- **Source:** k‑means K = 3, ordered by OD‑sum; cluster j gets total weight p_t[j]; moments are computed with these weights.

**Rule.** GOT‑cm is adopted (replacing GOT as the default colour map) if both hold:
1. It reduces GOT's composition sensitivity (CI < 0) in ≥ 3/4 of {dense, pale} × {S60, GT450} for both compartments.
2. Balanced‑fit ΔE is not worse than GOT's by > 0.2 for either compartment and target.

**Also report** GOT‑cm vs GOT‑cw sensitivity.

### R16.6 result — 2026‑12‑10 — GOT‑cm also fails: it removes composition sensitivity, but cluster definitions are scanner‑dependent, so balanced fits get worse

`logs/r16_6.log`; `fig_aisn/r16_6_composition_*.csv`. Target natural proportions (pale / stroma / nuclei clusters): S60 0.59 / 0.31 / 0.10; GT450 0.52 / 0.36 / 0.12.

| Target | Compartment | Skew | GOT | GOT‑cw | GOT‑cm | GOT‑cm − GOT [CI] |
|---|---|---|---|---|---|---|
| S60 | nuclei | dense | 10.4 | 3.8 | 3.8 | −6.6 [−7.3, −5.9] |
| S60 | nuclei | pale | 13.6 | 9.9 | 11.0 | −2.5 [−3.0, −2.1] |
| S60 | pale | dense | 13.4 | 6.6 | **3.0** | −10.2 [−11.2, −9.1] |
| S60 | pale | pale | 9.7 | 8.2 | 8.4 | −1.1 [−1.4, −0.7] |
| GT450 | nuclei | dense | 8.9 | 4.8 | 5.7 | −3.1 [−3.4, −2.8] |
| GT450 | nuclei | pale | 12.2 | 6.0 | 7.3 | −4.9 [−5.6, −4.2] |
| GT450 | pale | dense | 8.3 | 3.5 | 3.4 | −4.8 [−5.2, −4.5] |
| GT450 | pale | pale | 7.5 | 5.4 | 5.8 | −1.7 [−2.1, −1.3] |

**Balanced‑fit ΔE, GOT‑cm − GOT:**
- S60: nuclei +0.68 [0.22, 1.15]; pale **+2.60 [2.38, 2.85]**.
- GT450: nuclei +0.10 [0.03, 0.18]; pale +0.44 [0.18, 0.70].

**Rule.** Sensitivity reduced 8/8, but balanced accuracy is worse by > 0.2 in 3/4 → **not adopted. GOT stays the default.**

**Why it fails.** The density clusters are defined in each scanner's *own* OD space, which is what we are trying to correct.
- A darker‑rendering scanner places the pale / stroma boundary at a different tissue location than the reference does.
- Forcing the reference's cluster proportions onto differently defined clusters therefore moves the statistics even when composition is identical. This is worst for the S60 pale compartment.
- GOT‑cw (equal weights) has the same flaw, in a milder form.

**Proposed fix (not yet pre‑registered or run): iterative composition matching**, EM‑style.
1. Fit GOT.
2. Map the source pixels into the target space.
3. Assign clusters using the *target's* cluster centres (a common definition).
4. Reweight the source to the target proportions, refit, and repeat to convergence.

With balanced composition this converges to plain GOT; with skewed composition it removes the mix difference.

**Status for the manuscript.**
- Composition sensitivity is a real limitation shared by all statistic‑matching normalisers: Reinhard 10–19 ΔE, GOT 8–14 ΔE under quartile skew.
- Fitting statistics on representative tissue (tissue‑weighted, whole‑slide sampling, as the CLI does) is required.
- Cross‑scanner consistency for the same slide is unaffected.

**Lesson L1.73:** any compartment‑aware correction must define compartments in a scanner‑invariant way (e.g. after a first alignment), or the definition inherits the scanner shift it is meant to remove.

### R16.7.0 — 2026‑12‑10 — Pre‑registration: iterative composition matching (GOT‑it) (user: "yes")

Written before running. Same harness (`64_composition_test.py`, method `got_it`, `gaussot.od_moments_iter`).

**Method.**
- **Target:** natural OD moments; k‑means centres C_t (K = 3, ordered by OD‑sum) and natural proportions p_t, both in the target's OD space.
- **Source:**
  1. Start from plain GOT.
  2. Map the source tissue pixels into target space with the current map.
  3. Label them by the nearest **target** centre, which gives a common cluster definition.
  4. Weight each cluster to p_t and recompute the source moments in the original space.
  5. Refit the map; 5 iterations.
- **Unit test:** with the same "scanner" and different tissue mix, GOT‑it gives a near‑identity map (< 0.3× plain‑GOT error); with matching composition it reduces to plain GOT.

**Rule (identical to R16.6).** GOT‑it is adopted as the default colour map if both hold:
1. It reduces GOT's composition sensitivity (CI < 0) in ≥ 3/4 of {dense, pale} × {S60, GT450} for both compartments.
2. Balanced‑fit ΔE is not worse than GOT's by > 0.2 for either compartment and target.

### R16.7 result — 2026‑12‑10 — GOT‑it fails its pre‑registered design unit test; PLISM run not performed

Synthetic test: the same "scanner", with tissue mix 60 / 30 / 10 vs 10 / 30 / 60 (nuclei / stroma / pale). Mean |error| of the map vs identity:

| Iterations | 0 (plain GOT) | 1 | 3 | 5 | 10 | 20 |
|---|---|---|---|---|---|---|
| Error | 0.235 | 0.152 | 0.183 | 0.185 | 0.185 | 0.185 |

- With matching composition it reduces exactly to plain GOT (max deviation 2e‑7).
- It converges to a **biased fixed point**, a reduction of only 21%; the pre‑registered threshold was 70%.
- Cause: after an imperfect first map, source nuclei pixels land near the target's stroma centre and are mislabelled, and reweighting then reinforces the bias.
- **Not run on PLISM; not adopted.**

**Synthesis of R16.5–R16.7.** Composition reweighting needs compartments defined independently of the scanner's colour rendering.
- Density clusters, whether in the source's own space (cw, cm) or after a first alignment (it), inherit or reinforce the scanner shift.
- A candidate definition that does not depend on density is stain‑based: haematoxylin vs eosin dominance from colour deconvolution (OD direction rather than magnitude). It is not yet tested; hue is also scanner‑shifted, so its invariance would need checking first on PLISM same‑glass pairs.

**Current recommendation.** Keep plain GOT. Document composition sensitivity as a shared limitation of statistic matching (Reinhard and GOT). Fit statistics on tissue‑weighted whole‑slide samples, and for cohort studies on a representative reference cohort.

**Lesson L1.74:** pre‑registered synthetic design tests catch method failures cheaply. Here the unit test stopped a misleading full run.

### R16.8.0 — 2026‑12‑10 — Pre‑registration: stain‑defined compartments for composition matching (user: "test it")

Written before running. Script: `scripts/65_stain_compartments.py`. Functions: `gaussot.stain_labels`, `stain_props`, `od_moments_sd`.

**Compartment definition.**
- Per pixel, Ruifrok H and E OD vectors (fixed, normalised); least‑squares concentrations c_H, c_E; h = c_H / (c_H + c_E).
- Label H‑dominant if h > 0.5, otherwise E‑dominant. Tissue only (OD‑sum > 0.15).
- The definition uses OD *direction* only and is identical for all scanners; there is no per‑slide adaptation.

**Step 1 — scanner invariance (gate).**
- On PLISM registered validation tiles, compute per‑pixel labels on each scanner.
- Measure agreement with S60 at the same location (Cohen's κ over tissue pixels present in both; 5 source scanners).
- Comparator: density labels (k‑means K = 2 on each scanner's own OD, ordered by OD‑sum; the cm‑style definition).
- **Gate:** stain labels have κ ≥ 0.6 in ≥ 4/5 scanner pairs **and** higher mean κ than density labels. If not, stop: stain direction is not scanner‑invariant enough.

**Step 2 — GOT‑sd (only if step 1 passes).**
- Source tissue pixels are weighted so the stain‑compartment proportions equal the target's natural proportions (both from the same fixed definition).
- **Design unit test:** synthetic slides built from H / E mixtures with the same "scanner" and a different nuclei mix must give a near‑identity map (< 0.3× plain‑GOT error), and plain GOT when the mix matches.
- **PLISM composition test:** the R16.6 harness and rule. GOT‑sd is adopted if it reduces GOT's skew sensitivity (CI < 0) in ≥ 3/4 of {dense, pale} × {S60, GT450} for both compartments, *and* balanced‑fit ΔE is not worse than GOT's by > 0.2.

### R16.8 result — 2026‑12‑10 — stain direction is LESS scanner‑invariant than density; gate failed; step 2 not run

`logs/r16_8.log`; `fig_aisn/r16_8_stain_invariance.json`. Per‑pixel label agreement with S60 at the same registered location, 150 validation tiles per pair:

| Pair | κ, stain (H vs E, fixed Ruifrok) | κ, density (k‑means K = 2, own scanner) |
|---|---|---|
| GT450 | **0.21** | 0.65 |
| P | 0.60 | 0.67 |
| S210 | 0.66 | 0.80 |
| S360 | 0.60 | 0.67 |
| SQ | 0.65 | 0.82 |
| **Mean** | **0.55** | **0.72** |

- **Gate (κ ≥ 0.6 in ≥ 4/5 pairs and higher than density): FAIL** (3/5 pairs; 0.55 < 0.72).
- The design unit test passed (synthetic), but that does not matter if the definition is not scanner‑invariant on real data.
- **Interpretation:** scanners shift OD *direction* (hue) at least as much as OD magnitude, and the Leica GT450 does so strongly. A fixed‑vector H/E split therefore moves with the scanner even more than density clusters do.

**Conclusion of the composition series (R16.5–R16.8).**
- No compartment definition tested is scanner‑invariant enough to support composition reweighting: density in the source's own space, density after first alignment, or stain direction.
- Composition matching would need the per‑pixel class from a source of information other than colour, e.g. a segmentation model whose labels are themselves scanner‑robust (to be validated the same way), or a registered same‑glass anchor.
- **Final decision: plain GOT remains the colour map.**
- **Manuscript:** composition sensitivity is reported as a limitation shared by statistic‑matching normalisers (Reinhard, GOT), with the quantification from R16.5 and the three failed corrections as negative results.

**Lesson L1.75:** test the invariance of any "anchor" definition on same‑glass data before building a correction on it.

### R16.9.0 — 2026‑12‑10 — Pre‑registration: per‑slide PCA (Macenko) stain compartments (user: "can we do like a RGB PCA?")

Written before running.

**Definition.**
- Per slide (here: per scanner, from the same 200 training tiles), PCA on tissue OD pixels (OD‑sum > 0.15) gives the top‑2 plane.
- The 1st and 99th percentile angles in that plane give the two stain vectors. The vector with the larger red‑channel OD component is H.
- Per‑pixel least‑squares concentrations with *these* vectors; label H‑dominant if h > 0.5.
- The definition adapts to each scanner's hue rendering (unlike the fixed Ruifrok vectors of R16.8).

**Gate.** Identical to R16.8: per‑pixel κ vs S60 on registered validation tiles; κ ≥ 0.6 in ≥ 4/5 pairs **and** mean κ > density labels (0.72).

**If passed:** GOT‑pca (tissue reweighted to the target's natural PCA‑stain proportions), evaluated with the R16.6 composition harness and rule.

### R16.9 result — 2026‑12‑10 — per‑slide PCA stain labels improve on fixed vectors but remain less scanner‑invariant than density; gate failed

`logs/r16_9.log`; `fig_aisn/r16_9_pca_invariance.json`.

**Per‑scanner PCA stain vectors.**
- H vectors agree closely (e.g. S60 [0.57, 0.73, 0.37], GT450 [0.62, 0.67, 0.42]).
- The E vector moves most: GT450 [0.08, 0.80, 0.59] vs S60 [0.00, 0.89, 0.45]. GT450 renders eosin with much more blue OD.

**κ vs S60** (fixed Ruifrok / per‑slide PCA / density):

| Pair | Fixed Ruifrok | PCA | Density |
|---|---|---|---|
| GT450 | 0.21 | **0.39** | 0.65 |
| P | 0.60 | 0.61 | 0.67 |
| S210 | 0.66 | 0.63 | 0.80 |
| S360 | 0.60 | 0.68 | 0.67 |
| SQ | 0.65 | 0.60 | 0.82 |
| **Mean** | 0.55 | **0.58** | 0.72 |

- **Gate: FAIL** (3/5 pairs ≥ 0.6; 0.58 < 0.72).
- Adapting the stain vectors per scanner removes part of GT450's hue shift (0.21 → 0.39), but pixel‑level H/E labels stay noisy. Many tissue pixels are H‑E mixtures near h ≈ 0.5, where small rendering differences flip the label.
- **GOT‑pca not run.**

**Closing note on composition balancing (R16.5–R16.9).**
- Five colour‑derived compartment definitions were tried: own‑space density (cw, cm), aligned density (it), fixed stain vectors, and per‑slide PCA stain vectors.
- None is invariant enough for reweighting. The best pixel labels (own‑space density, κ 0.72) still failed in practice because of boundary mismatch (R16.6).
- Composition balancing from colour alone is not viable at this level of precision. Plain GOT stays.

### R16.10.0 — 2026‑12‑10 — Pre‑registration: GOT‑mix, joint affine map + free mixture weights (user: "this should not be such a huge problem - figure it out - check other fields … or think of a novel solution")

Written before running.

**Insight from other fields.** In flow‑cytometry peak registration, TMM, pseudo‑invariant features and point‑set registration (CPD), the instrument transform is estimated from *where* populations lie, with their *proportions* treated as a free nuisance parameter. R16.5–R16.9 all fixed or forced the weights; that was the error.

**Method (`gaussot.fit_mix`).**
1. Fit a reference Gaussian mixture (K = 4, full covariance, EM) on the target's tissue OD pixels.
2. For a source slide, estimate the affine OD map T(o) = A o + b **and** free mixture weights π by maximum likelihood:
   L = Σᵢ log Σₖ πₖ N(T(oᵢ); μₖ, Σₖ) + N log|det A|.
   Optimisation: L‑BFGS on 200k tissue pixels, initialised from plain GOT, with A constrained near GOT by a weak prior (λ = 1e‑3 · ‖A − A_GOT‖²).
3. The output is a single affine map. It is applied exactly like GOT, keeping its information‑preserving property.

Composition invariance holds by construction: a different tissue mix changes π, not (A, b).

**Design unit tests (must pass before PLISM).**
- (a) Same "scanner", different mix: near‑identity map, error < 0.3× plain GOT.
- (b) A known synthetic affine scanner shift plus a different mix: recovered map error < 0.3× plain GOT.
- (c) Matching mix: within 0.02 of plain GOT.

**PLISM rule (unchanged from R16.6).** Adopt GOT‑mix if:
1. skew sensitivity is lower than GOT (CI < 0) in ≥ 3/4 of {dense, pale} × {S60, GT450} for both compartments; and
2. balanced‑fit ΔE is not worse than GOT's by > 0.2.

**Design tests: PASSED** (`tests/test_blot.py::test_got_mix_is_composition_invariant_and_recovers_shift`). Both the different‑mix same‑scanner case and the known‑affine‑shift + different‑mix case are recovered with error < 0.3× plain GOT. The PLISM run was launched (`64_composition_test.py --mix`).

**Prior art from other fields** (research agent; only CPD verified, other citations from memory, to be verified before citing).
- **Histology:** Magee 2009 (GMM colour normalisation, per‑component matching); Bejnordi 2016 (tissue‑class‑specific standardisation with a classifier); Khan 2014; Vahadane 2016.
- **Flow cytometry:** fdaNorm / gaussNorm landmark registration (Hahne 2010); CytoNorm.
- **Genomics:** TMM (Robinson & Oshlack 2010); DESeq median‑of‑ratios; spike‑ins.
- **Remote sensing:** IR‑MAD pseudo‑invariant features (Canty & Nielsen 2008).
- **Colour constancy:** gray‑world bias; gray‑edge; gamut mapping.
- **Point‑set registration:** CPD (Myronenko & Song 2010, arXiv 0905.2635, verified); GMM L2 registration (Jian & Vemuri 2011).
- **Colour transfer:** Tai et al. 2005 (EM soft segmentation).

**Novelty (unverified).** The agent found no histology paper fitting a *single* affine OD map jointly with *free* mixture weights by maximum likelihood (the CPD‑style formulation). Magee and Bejnordi use per‑class maps or classifier labels. Before claiming novelty, search "stain normalisation Gaussian mixture EM affine optical density" and "coherent point drift colour normalisation".

### R16.10 result — 2026‑12‑10 — GOT‑mix removes most composition sensitivity (8/8), but balanced‑fit accuracy is worse in 2/4 → rule not met (narrowly)

`logs/r16_10.log`. Sensitivity (mean |ΔE skew − ΔE balanced|):

| Target | Compartment | Skew | Reinhard | GOT | **GOT‑mix** | GOT‑mix − GOT [CI] |
|---|---|---|---|---|---|---|
| S60 | nuclei | dense | 12.5 | 10.4 | **2.2** | −8.0 [−8.7, −7.1] |
| S60 | nuclei | pale | 18.8 | 13.6 | **6.7** | −6.7 [−7.4, −5.7] |
| S60 | pale | dense | 11.1 | 13.4 | **3.1** | −10.2 [−10.9, −9.5] |
| S60 | pale | pale | 10.6 | 9.7 | **5.4** | −4.3 [−4.6, −3.9] |
| GT450 | nuclei | dense | 9.6 | 8.9 | **5.3** | −3.6 [−4.1, −3.1] |
| GT450 | nuclei | pale | 11.5 | 12.2 | **7.2** | −5.0 [−6.0, −4.0] |
| GT450 | pale | dense | 7.3 | 8.3 | **2.6** | −5.7 [−6.4, −5.2] |
| GT450 | pale | pale | 8.5 | 7.5 | **5.9** | −1.8 [−2.3, −1.3] |

**Balanced‑fit ΔE, GOT‑mix − GOT:**
- S60: nuclei +0.37 [0.06, 0.72] ✗; pale +0.16 [−0.05, 0.32] ✓.
- GT450: nuclei −0.34 [−1.03, 0.35] ✓; pale **+0.96 [0.49, 1.42] ✗**.

**Rule:** criterion 1 met 8/8; criterion 2 fails 2/4 → **not adopted as is.**
- The best composition correction so far: sensitivity −25 to −80%, far beyond cw/cm/it/sd/pca.
- The balanced cost is model error: a 4‑Gaussian mixture is an approximation, so when composition already matches, GOT's exact moment match is better.

### R16.11.0 — 2026‑12‑10 — Pre‑registration: composition‑adaptive shrinkage GOT‑mix‑s, with held‑out validation

Written before running. Rationale: use GOT when the slide's composition matches the reference and GOT‑mix in proportion to how much it differs.

**Method.**
- From the GOT‑mix fit, take the estimated slide weights π̂ and the reference weights π_ref.
- D = total‑variation distance ½ Σ|π̂ − π_ref|; s = min(1, D / 0.15). The constant 0.15 is fixed now, before any run, and is not tuned.
- A = A_GOT + s (A_mix − A_GOT); b likewise. The result is still a single affine map.

**Overfitting guard.** R16.5–R16.10 repeatedly used targets S60 and GT450. **R16.11 is evaluated on the four held‑out PLISM targets S210, P, S360 and SQ**, which were never used in the composition series. GOT‑mix (R16.10) is also reported there for reference.

**Rule (as R16.6, applied to the held‑out targets).** Adopt GOT‑mix‑s as the default colour map if:
1. it reduces GOT's skew sensitivity (CI < 0) in ≥ 6/8 of {dense, pale} × 4 targets for both compartments; and
2. balanced‑fit ΔE is not worse than GOT's by > 0.2 in ≥ 7/8 target × compartment cells, with none worse by > 0.5.

### R16.11 result — 2026‑12‑10 — GOT‑mix‑s PASSES on all four held‑out targets → adopted as the composition‑robust colour map

`logs/r16_11.log`, `fig_aisn/r16_11_composition_*.csv`. PLISM, 6 sources × 4 held‑out targets (S210, P, S360, SQ), 161 tiles per fit set.

**Criterion 1 (sensitivity, GOT‑mix‑s − GOT, CI):** all 16/16 cells negative (needed ≥ 6/8 per compartment).

| Target | Nuclei, dense | Nuclei, pale | Pale tissue, dense | Pale tissue, pale |
|---|---|---|---|---|
| S210 | −2.8 [−4.3, −1.4] | −5.6 [−6.3, −4.7] | −9.2 [−10.4, −8.1] | −3.6 [−4.0, −3.1] |
| P | −2.7 [−3.8, −1.8] | −2.3 [−2.6, −2.1] | −4.5 [−5.9, −3.1] | −1.0 [−1.3, −0.7] |
| S360 | −3.4 [−4.6, −2.3] | −3.8 [−4.4, −3.2] | −11.6 [−12.8, −10.4] | −3.6 [−3.7, −3.5] |
| SQ | −7.8 [−8.9, −6.6] | −2.9 [−3.2, −2.6] | −11.7 [−12.6, −10.8] | −2.7 [−2.9, −2.3] |

**Criterion 2 (balanced‑fit ΔE, GOT‑mix‑s − GOT):** 8/8 within 0.2; maximum +0.06. Better than GOT, with CI < 0, in 5/8 cells.

| Target | Nuclei | Pale tissue |
|---|---|---|
| S210 | −0.29 [−0.38, −0.19] | +0.06 [−0.06, 0.15] |
| P | −0.12 [−0.43, 0.24] | −0.03 [−0.27, 0.21] |
| S360 | −0.20 [−0.29, −0.13] | −0.10 [−0.16, −0.04] |
| SQ | −0.44 [−0.57, −0.31] | −0.23 [−0.30, −0.17] |

Unshrunk GOT‑mix fails again on the held‑out targets (S210 pale +0.58, P nuclei +0.51). This replicates R16.10 and shows that the shrinkage, not the mixture, is what fixes balanced fits.

**Verdict:** both criteria met → **GOT‑mix‑s adopted** as the composition‑robust colour map. It was validated on targets never used in the composition series. **[Revoked by R16.12: it fails externally on SCORPION/STHELAR when reference and target tissue differ.]**

**Costs and notes:**
- Pale‑skew reductions are about 60–80% of full GOT‑mix, because s < 1 there (s = 0.3–1.0). Dense skew gives s = 1 everywhere.
- On "balanced" fits s = 0.09–0.68, not ≈ 0. The PLISM balanced set still differs in estimated composition from each target, so the blend partly corrects it, which explains the balanced‑fit gains.
- Still to do before it becomes the CLI default:
  1. re‑run the R16.2 G3b / SCORPION checks with the GOT‑mix‑s anchor (CPU fit, GPU eval, after R16.3 Part B);
  2. per‑slide fit cost is one GMM‑likelihood L‑BFGS; time it on a WSI.

**L1.76:** a mixture model fixes composition but adds model error, while moment matching is exact but composition‑biased. **Blending by the estimated composition distance** (empirical‑Bayes‑style shrinkage) keeps the best of both. Validate on held‑out targets after repeated design iterations on the same ones.

### R16.4 — 2026‑12‑10 — Prior‑art check for GOT (research agent; shallow search, verify before submission)



**Overlapping prior art.**
- **The map:** the closed‑form Gaussian‑OT (Bures–Wasserstein / linear Monge–Kantorovich) map is classical (Dowson & Landau 1982; Knott & Smith 1984). It is used for colour transfer in RGB by **Pitié & Kokaram 2007** (CVMP, DOI 10.1049/cp:20070055).
- **Diagonal version:** Reinhard 2001 (Lab mean/std).
- **OD‑space stain methods:** Macenko 2009, Vahadane 2016, Khan 2014.
- **OT in stain normalisation:** Nadeem, Hollmann & Tannenbaum 2020 (MICCAI, Wasserstein barycenter, arXiv 2006.14566).

**Not found.** A published method doing per‑slide, tissue‑weighted, closed‑form Gaussian‑OT in OD space for H&E, or evaluating such a map on frozen foundation models across scanners. The verdict is "not found", not proof of absence.

**Related foundation‑model robustness benchmarks** (arXiv abstracts):
- PathoROB 2507.17845;
- Scanner‑induced domain shifts 2601.04163: AUC stable, but embeddings and calibration shift. **This matches our R11e finding.**
- ScanGen 2507.22092;
- "Do histopathological FMs eliminate batch effects?" 2411.05489;
- FM robustification by fine‑tuning 2607.22861.

**Positioning for the manuscript.**
- **Claim:** GOT as a training‑free, stain‑matrix‑free, closed‑form specialisation of OT‑based normalisation. It is Reinhard upgraded to full OD covariance in Beer–Lambert space. Also claim the frozen‑FM / cross‑scanner benchmark, and the negative result that nonlinear sliced OT (BLOT) loses information.
- **Do not claim:** novel mathematics, first OT stain normalisation, or first OD‑space normaliser.
- **Baselines to add:** Macenko, Vahadane, Nadeem barycenter (if code exists), and a feature‑space baseline (CORAL / per‑feature standardisation).
- **Before submission:** run the Google Scholar / PubMed / SPIE searches listed by the agent.

### R19.0 — 2026‑12‑10 — Pre‑registration: models trained from scratch, cross‑hospital transfer with GOT (user proposal)

User: "train a foundation model ourselves with and without GOT and show that models trained on 1 dataset transfers to another after passing it through our framework but not something like Reinhard … we need to find a dataset where there is clear batch effect".

**Stage 1 (this entry):** supervised training from scratch. It has the same transfer logic as an FM, at about 1 GPU‑hour per run. Stage 2, self‑supervised ViT‑S pretraining plus linear probe, is pre‑registered only if stage 1 shows a GOT effect.

**Data.** Camelyon17‑WILDS (CC0): 455,954 lymph‑node patches (96 × 96) from 5 hospitals, labelled tumour / normal.
- **Official split:** train = hospitals 0/3/4; ID‑val; OOD‑val = hospital 1; OOD‑test = hospital 2.
- **Published batch effect:** ERM DenseNet‑121 drops from ≈ 93% ID to ≈ 70% OOD‑test, with large seed variance.

**Arms** (all with flips / rot90; script `scripts/61_camelyon_wilds.py`):
1. raw;
2. **aug:** raw + HED stain jitter, σ = 0.05; the practitioner baseline;
3. **reinhard:** per slide → PLISM S60;
4. **got:** per slide → PLISM S60; the same target and per‑slide fitting as the VMR CLI.

**Training recipe:** DenseNet‑121 from scratch, WILDS ERM (SGD lr 1e‑3, momentum 0.9, wd 1e‑2, batch 32, 5 epochs). **5 seeds per arm**, about 20 GPU‑hours in total, run after the R11f and R16.3 queue.

**Rules.**
0. **Batch‑effect check (raw):** OOD‑test accuracy ≥ 5 points below ID‑val (mean over seeds). Otherwise report that there is no batch effect.
1. **Primary:** OOD‑test accuracy of got > reinhard **and** > aug, seed‑bootstrap CI lower > 0.
2. **Secondary:** OOD‑val accuracy; and ID‑val not lower than raw by > 1 point (no information loss).

**Expectation stated in advance.** Stain normalisation and augmentation are known to close much of the Camelyon17 gap. A GOT‑vs‑Reinhard difference may be small, and the test may be underpowered given seed variance. The result is reported as observed.

**R19.0 amendment A1 (2026‑12‑10, user correction before any R19 data processing).** User: "the training test was not for GOT but for our full pipeline GOT + Generative model --> the virtual microscope idea - where we preprocess all the data to a common virtual microscope before training a foundation model".

- **Primary arm becomes `vm`:** the full virtual‑microscope pre‑processing, r2cons_got. It is GOT colour, plus generated 1.8–3.7 µm scanner texture, plus a common finest band, rendered into the S60 profile.
- **Comparators:** raw, raw + HED augmentation, Reinhard, GOT alone.
- **Primary rule:** OOD accuracy of vm > reinhard **and** > aug, CI > 0.
- **Secondary:** vm vs got, which isolates the generative part.
- **Hypothesis (stated in advance):** models trained from scratch can exploit scanner‑specific fine texture (B4 / B5) as a shortcut. vm standardises that texture and GOT does not, so vm should transfer better than GOT for from‑scratch training, even though for frozen foundation models the two were equivalent (R11e).

**Data requirement.**
- The generator operates at 0.44 µm/px with a context halo (R14: ≥ 128 px). The 96 × 96 Camelyon17‑WILDS patches are likely unsuitable; their pixel size is to be confirmed after download.
- **If unsuitable:** use CAMELYON17 whole‑slide images. These are 5 hospitals on 3 scanner makes; the 50 slides with lesion annotations (10 per hospital), ≈ 100 GB, come from the public AWS bucket.
- Tiles are extracted at 0.44 µm/px (224 px + halo) with tumour / normal labels from the annotations.
- The VM is applied per slide with the WSI CLI machinery; then train on 3 hospitals and test on the held‑out ones.

**Stages.**
1. Supervised from scratch: fast, about 1 h per run.
2. If stage 1 shows a vm effect: self‑supervised (DINO‑style ViT‑S) pretraining per arm on the same pre‑processed tiles, then linear probes across hospitals. This is the actual "foundation model" test, at about 1–2 GPU‑days per arm.

**Status (2026‑12‑10):** the user asked to plan this rather than run it ("perhaps we should just plan it"). The full plan is in `reports/vm_pretraining_plan.md`. Nothing has been executed apart from the background Camelyon17‑WILDS download, kept as a backup. The CAMELYON17 WSI downloader `scripts/62_download_camelyon17.py` is written but has not been run.

**CLI v0.3 (`scripts/51_vmr_cli.py`).**
- `--mode got` (default): kidney_s0, 87 Mpx, in **5 s (0.06 s/Mpx)**; pointwise, so exact under any tiling.
- `--mode r2cons_got` (opt‑in, max consistency) and `--mode r2cons` (R13) use the fast R17b sampling.
- Visual check: `files/gallery/kidney_modes.png`. Reinhard tints white glass pink; GOT keeps it white.

### R17.0 — 2026‑12‑09 — Pre‑registration: rendering speed‑ups (user: "Speed up rendering")

**Benchmark:** `scripts/53_speed.py`, full kidney_s0 (87 Mpx). Reference = the R15 CLI output (16 steps, one tile per forward pass, 4.18 s/Mpx).

**Configurations** (batch = tiles per forward pass; skip = background tiles with < 1% tissue in tile + halo get a zero residual):

| Steps | Batch | Skip background |
|---|---|---|
| 16 | 1 | no |
| 16 | 4 | no |
| 16 | 4 | yes |
| 8 | 4 | yes |
| 4 | 4 | yes |
| 2 | 4 | yes |

**Rules.**
- **Exactness speed‑ups** (batching, background skip): must match the reference at p99.9 |Δ| ≤ 2 grey levels (the R14 standard).
- **Fewer steps** changes the ODE discretisation, so it is not expected to be bit‑close:
  - adopt if p99.9 ≤ 3 vs 16 steps;
  - otherwise, the fastest step count is re‑validated on SCORPION G2a + STHELAR G3b before adoption.

### R17 result — 2026‑12‑09 — fewer steps qualify; batching timings invalid → R17b re‑timing

`scripts/53_speed.py`, log `logs/speed_r17.log`, full kidney_s0 (87 Mpx), deviation vs the R15 reference:

| Steps | Batch | Skip bg | s/Mpx | max | p99.9 | mean |
|---|---|---|---|---|---|---|
| 16 | 1 | no | 4.23 | 0 | 0 | 0 |
| 16 | 4 | no | 14.6 | 1 | 1 | 0.001 |
| 16 | 4 | yes | 20.2 | 1 | 1 | 0.002 |
| 8 | 4 | yes | 6.87 | 7 | 1 | 0.057 |
| 4 | 4 | yes | 3.74 | 16 | 1 | 0.134 |
| 2 | 4 | yes | 2.31 | 27 | 2 | 0.214 |

- **Exactness:** batching and background skip are exact (p99.9 = 1 grey level). Fewer steps: p99.9 ≤ 2 at every step count → **all qualify under the pre‑registered ≤ 3 rule; 2 steps adopted.** Isolated pixels reach 27 grey levels at 2 steps (mean 0.21); report this with the CLI default.
- **Timing is not interpretable for batch 4.** It was 3.5× *slower* than batch 1 at the same work, and halving steps 16 → 8 cut time 3×. The likely cause is GPU memory pressure (peak 4.2 GB allocated, plus desktop / WDDM paging; cf. L1.51), not compute.
- **R17b (run next):** re‑time at batch 1 (16 steps ± skip, 4 and 2 steps with skip) plus 2 steps at batch 4. The fastest exact‑qualifying configuration becomes the CLI default.
- **Lesson L1.65:** on this 10 GB WDDM GPU, larger batches can be much slower. Benchmark the batch size rather than assuming it helps.

**R17b result (re‑timing).**

| Steps | Batch | Skip bg | s/Mpx | Speed‑up | p99.9 | max |
|---|---|---|---|---|---|---|
| 16 | 1 | no | 4.40 | 1× | 0 | 0 |
| 16 | 1 | yes | 3.87 | 1.1× | 1 | 1 |
| 4 | 1 | yes | 1.09 | 4.0× | 1 | 16 |
| **2** | **1** | **yes** | **0.63** | **7.0×** | 2 | 27 |
| 2 | 4 | yes | 2.85 | 1.5× | 2 | 27 |

- Batch 4 is confirmed 4.5× slower at identical work (L1.65).
- **Adopted CLI default: 2 steps, batch 1, background skip** → kidney_s0 (87 Mpx) in 55 s instead of 6.4 min.
- `--nfe 16` remains available for bit‑exact reproduction of the R15 output.

### R18 — 2026‑12‑09 — Dataset search (user: "check if there is another dataset … downstream task") + R11c pre‑registration

**Research agent findings** (V = verified by the agent; U = unverified):

| Dataset | Description | Notes |
|---|---|---|
| **PAR, BioStudies S‑BIAD2323** (V; CC BY 4.0) | 339 prostate biopsy slides / 185 patients, **same glass rescanned on 3 scanners** (Grundium Ocus, Hamamatsu NanoZoomer, Aperio; 0.22–0.26 µm/px), 1,017 WSIs; ISUP/Gleason labels from 3 pathologists | The only open same‑glass + labels set found. Published cross‑scanner κ > 0.90 (arXiv 2512.17499), so the grade task may be insensitive. Size ≈ several hundred GB–1 TB (U). |
| MIDOG 2021 / MIDOG++ / MIDOG 2022 (V) | 4–5 scanners, different cases per scanner | Documented drop. Key insight (arXiv 2611.37085, V abstract): foundation‑model teachers are robust in **AUROC**, but the **operating‑point F1** drops: the loss is largely a *calibration / threshold* shift. |
| Camelyon17‑WILDS (V; CC0) | 5 hospitals | Large drop (U: ≈ 93 → 70%), but site‑confounded, 96 px patches at ≈ 1 µm/px. |
| S‑BIAD1343 (V; CC BY 4.0) | 100 RCC cases on 6 scanner configurations | No labels: consistency only. |
| HEST‑1k (V; CC BY‑NC‑SA) | molecular readouts | No scanner metadata verified; site / patient shift dominates. |

- No open same‑glass multi‑scanner dataset with molecular labels was found.

**R11c (pre‑registered here, run immediately on the existing R11b features; CPU only).**
- MITOS AUROC was insensitive (R11b). Following the MIDOG++ evidence, the same predictions are re‑scored at a **fixed operating point**: the threshold that maximises F1 on the *training* scanner's training fold (in‑sample), applied unchanged to the test scanner.
- **Metrics:** F1, sensitivity, specificity (within vs cross).
- **Sensitivity rule:** the task counts as sensitive if the raw within − cross F1 gap is ≥ 0.02 for ≥ 2/3 encoders.
- **Benefit rule:** a normaliser shows a benefit if its cross‑scanner F1 beats raw **and** Reinhard with slide‑bootstrap CI lower > 0 for ≥ 2/3 encoders.
- **Next dataset if needed:** PAR (same glass, 3 scanners incl. a low‑cost Grundium), with a sensitivity pre‑test first.

**R11c result — operating‑point F1 is also insensitive.**
- **Raw F1, within → cross:** H‑optimus‑1 0.526 → 0.528; UNI2‑h 0.542 → 0.551; Virchow2 0.550 → 0.549. Gap ≤ 0.01 → **not sensitive** (rule: ≥ 0.02 on ≥ 2/3 encoders).
- The operating point transfers between Aperio XT and NanoZoomer without loss.
- **Normaliser effects are encoder‑dependent:**
  - H‑optimus‑1: cons / aflow / naf **+0.020 to +0.022 F1 vs raw** [CI lower ≈ +0.009]; vs Reinhard +0.003 to +0.005 (n.s.).
  - UNI2‑h: −0.044 to −0.052 (n.s.).
  - Virchow2: −0.019 to −0.025 (n.s.).
- No benefit claim is possible.
- The probe is weak (F1 ≈ 0.55 from centre tokens with linear regression), which limits sensitivity.
- **Conclusion:** MITOS‑ATYPIA‑14 cannot demonstrate a harmonisation benefit with frozen foundation models; this scanner pair is already compatible.
- **Next:** PAR (same glass, 3 scanners including Grundium), with the sensitivity pre‑test, pending the download decision.

### R11d.0 — 2026‑12‑09 — Pre‑registration: PAR same‑glass, 3‑scanner downstream test (written before extraction)

**Data.** PAR (BioStudies S‑BIAD2323, CC BY 4.0): 30 prostate biopsy slides, each on 3 scanners: Grundium Ocus (0.25 µm/px), Hamamatsu NanoZoomer (0.227 µm/px), Leica GT450 (≈ 0.26 µm/px). The third scanner is Leica GT450, not Aperio as assumed in R18.
- **Selection:** 6 slides per consensus‑ISUP stratum (benign, 1–2, 3, 4, 5); median of up to 3 raters, rounded; `subset_labels.csv`.
- **Download:** FTP, then Globus; 90 files, 55.2 GB, all size‑verified.

**Tiles.** 96 random tissue tiles per slide × scanner (`scripts/58_r11d_par.py`).
- Size 224 px at 0.44 µm/px, plus a 64‑px halo for the generator.
- Positions are *not* matched across scanners (no registration): this is a slide‑level task test, not a pixel test.
- Per‑slide colour statistics come from the slide's own tiles (Lab for Reinhard, OD moments for GOT, quantiles for μ).

**Conditions.** raw, Reinhard, GOT and r2cons_got, all with target PLISM S60.

**Readout.** Global embedding of 3 frozen foundation models (H‑optimus‑1, UNI2‑h, Virchow2).
- **Classifier:** standardised logistic regression (C = 0.05, balanced). The threshold maximises balanced accuracy on the training tiles.
- **Splits:** 5‑fold, grouped by case.
- **Train on one scanner, test on all three:** within = same scanner, cross = the other two.
- **Tasks:** cancer (ISUP ≥ 1) vs benign; high grade (ISUP ≥ 4) vs rest.
- **Slide‑level metrics:** AUROC of the mean tile probability; accuracy at the fixed threshold (fraction of a slide's tiles called correctly); and **slide_p_disagree**, the mean |Δ slide probability| for the same slide and classifier between two scanners. The last needs no labels and directly measures the scanner effect.

**Rules.**
1. **Sensitivity (raw only, checked first):** the task counts as scanner‑sensitive if within − cross ≥ 0.02 in slide accuracy or AUROC for ≥ 2/3 encoders in either task. If not, report as insensitive, as for MITOS.
2. **Benefit:** a normaliser shows a benefit if cross‑scanner slide accuracy (primary) is higher than both raw *and* Reinhard, with case‑bootstrap CI lower > 0, for ≥ 2/3 encoders in at least one task. Secondary: slide_p_disagree lower than raw and Reinhard (CI upper < 0).
3. **No information loss:** within‑scanner accuracy must not fall more than 0.02 below raw.

**Limitations stated in advance.**
- 30 slides give wide CIs.
- Slide labels are assigned to every tile (weak labels); this is the same for all conditions.
- The task has strong signal, and published human cross‑scanner κ is > 0.9.

### R11d result — 2026‑12‑09 — PAR is scanner‑sensitive, but no method meets the benefit rule; the probe is weak

`scripts/58_r11d_par.py`: extract 309 s, render 1,827 s; tables in `fig_aisn/r11d_par_*.csv`, log `logs/r11d_par.log`.

**1. Sensitivity: PASS (formally).**
- Raw cancer task, AUROC within → cross: H‑optimus‑1 0.651 → 0.638; **UNI2‑h 0.637 → 0.472; Virchow2 0.648 → 0.465**. Cross‑scanner ranking of slides drops to *chance* for 2/3 encoders.
- Raw high‑grade accuracy gap: 0.025 / 0.029 / 0.019 (2/3 ≥ 0.02).

**2. Benefit (primary: cross‑scanner accuracy beats raw *and* Reinhard, CI > 0, ≥ 2/3 encoders): NOT MET by any method.**
- GOT: cross‑accuracy no better than raw; worse than Reinhard on the cancer task for all encoders (−0.03 to −0.06).
- r2cons_got: beats raw on high grade for UNI2‑h (+0.059 [0.011, 0.103]) and Virchow2 (+0.023 [0.000, 0.049]), but not Reinhard.
- **Secondary (slide_p_disagree):** normalisation mostly *raised* cross‑scanner disagreement of slide probabilities. The exception is r2cons_got, Virchow2, high grade: lower than both raw (−0.023) and Reinhard (−0.044), CI < 0.

**3. Information:** within‑scanner accuracy is within 0.02 of raw for all methods, apart from noise.

**Exploratory (not a pre‑registered endpoint):**
- Any colour normalisation restores cross‑scanner **AUROC** on the cancer task: UNI2‑h raw 0.472 → Reinhard 0.596 / GOT 0.589 / r2cons_got 0.588; Virchow2 0.465 → 0.600 / 0.575 / 0.549. CIs vs raw exclude 0 for Reinhard (both encoders) and GOT (UNI2‑h).
- GOT ≈ Reinhard here: no detectable difference in AUROC. So the scanner shift that breaks slide ranking is global colour, and either map fixes it.
- Fixed‑threshold accuracy does not improve, because the probe barely separates the classes.

**Why this is weak evidence.** The probe is poor: within‑scanner slide AUROC is only 0.60–0.78.
- Cause: 96 random tiles per biopsy with slide‑level labels. Cancer slides contain mostly benign tissue, so mean‑pooled tile probabilities dilute the tumour signal.
- With 30 slides, CIs are ±0.05–0.15 in AUROC.

**Verdict.**
- PAR shows a real scanner effect on frozen foundation‑model readouts: raw cross‑scanner ranking collapses to chance on 2/3 encoders, which MITOS and PLISM never showed.
- Global colour normalisation repairs most of it.
- No method shows a pre‑registered benefit over Reinhard.

**Lesson L1.68:** a sensitive downstream test needs a probe that works within‑scanner first. Here a weak tile‑label probe left too little signal to separate normalisers.

**Next (R11e, to pre‑register):**
1. Stronger slide aggregation: top‑k tile pooling or attention‑MIL, trained within‑scanner.
2. More tiles per slide (≥ 512).
3. Optionally all 339 slides, with per‑slide labels via Globus (≈ 0.6 TB).
4. Keep the same endpoints and the same raw / Reinhard / GOT / r2cons_got conditions.

### R11e.0 — 2026‑12‑09 — Pre‑registration: PAR with a stronger slide probe (user chose: same 30 slides, stronger probe)

Written before any R11e extraction or evaluation. Run with `scripts/58_r11d_par.py --r11e`; outputs in `cache/par_r11e` and `fig_aisn/r11e_par_*`.

**Changes from R11d (everything else identical):**
- **Tiles:** 256 per slide × scanner (was 96); new extraction with the same rules.
- **Generator:** r2cons_got renders with 2 flow steps (R17b‑validated, p99.9 ≤ 2 grey levels vs 16).
- **Probe:** logistic tile classifier, then **one MIL refinement round**: retrain on all negative‑slide tiles plus the top 25% (by first‑round probability) of tiles from each positive training slide.
- **Slide score:** mean of the top 10% of tile probabilities.
- **Slide threshold:** chosen on the *training slides'* pooled scores (max balanced accuracy); accuracy is slide‑level.

**Rules.**
0. **Probe gate (new; checked first, raw only):** within‑scanner cancer‑task slide AUROC ≥ 0.80 for ≥ 2/3 encoders. If not met, the probe is declared insufficient and no normaliser comparison is claimed.
1. **Sensitivity:** as R11d (within − cross ≥ 0.02 in slide AUROC or accuracy, ≥ 2/3 encoders, either task).
2. **Benefit, primary now cross‑scanner slide AUROC** (accuracy is coarse with 30 slides): beats raw *and* Reinhard with case‑bootstrap CI lower > 0 for ≥ 2/3 encoders in at least one task. Secondary: cross‑scanner slide accuracy; slide_p_disagree.
3. **Information:** within‑scanner AUROC not more than 0.02 below raw.

### R11e result — 2026‑12‑09 — with a working probe, foundation models are scanner‑robust in ranking; no normaliser shows a downstream benefit

Run: `--r11e`, render 809 s; tables in `fig_aisn/r11e_par_*.csv`.

**0. Probe gate: PASS.** Raw within‑scanner cancer slide AUROC: H‑optimus‑1 0.921, UNI2‑h 0.824, Virchow2 0.919.

**1. Sensitivity: scanner affects the operating point, not the ranking.**
- Raw cancer AUROC within → cross: 0.921 → 0.934, 0.824 → 0.846, 0.919 → 0.911. **No ranking loss.**
- **R11d's "collapse to chance" was an artefact of the weak probe; it is corrected here.**
- Raw cancer slide accuracy within → cross: 0.744 → 0.650, 0.744 → 0.683, 0.800 → 0.728 (gap 0.06–0.09, 3/3 encoders). High‑grade accuracy gap is 2/3 ≥ 0.02.
- Formally sensitive, through accuracy: a threshold fitted on one scanner miscalls slides on another. This is the MIDOG++ pattern, a calibration shift.

**2. Benefit (primary: cross‑scanner AUROC beats raw and Reinhard, CI > 0, ≥ 2/3 encoders): NOT MET by any method.** Raw is already at ceiling for ranking.
- **Secondary, cross‑scanner accuracy vs raw:**
  - r2cons_got: H‑optimus‑1 cancer +0.050 [0.011, 0.089]; UNI2‑h high grade +0.067 [0.011, 0.133]; Virchow2 high grade +0.067 [−0.003, 0.144].
  - Reinhard: UNI2‑h high grade +0.078 [0.022, 0.144].
  - GOT: UNI2‑h high grade +0.083 [0.028, 0.147].
  - None beats Reinhard with CI > 0.
- **GOT reduces cancer‑task cross accuracy vs raw** on H‑optimus‑1 (−0.061) and Virchow2 (−0.067); its slide scores shift relative to the training threshold.
- **slide_p_disagree** is higher after every normaliser. Interpret with care: a different classifier is fitted per condition, so score scales differ.

**3. Information:** within‑scanner cancer AUROC falls more than 0.02 below raw for some normalisers:
- H‑optimus‑1: GOT −0.039, r2cons_got −0.026.
- Virchow2: GOT −0.030, Reinhard −0.030, r2cons_got −0.046.
- Within‑scanner high‑grade AUROC *rises* with every normaliser (+0.05 to +0.11).
- Net: no consistent information loss or gain.

**Verdict.**
- On the only open same‑glass multi‑scanner dataset with labels, frozen foundation models (H‑optimus‑1, UNI2‑h, Virchow2) rank slides equally well across Grundium, Hamamatsu and Leica GT450 without any harmonisation.
- What scanner change breaks is the **decision threshold** (6–9 accuracy points).
- No colour or generative normaliser repairs that reliably better than Reinhard. **GOT, the best method on retrieval and colour consistency, gives no downstream benefit here and slightly worsens threshold transfer for the cancer task.**

**Lesson L1.69:**
- Harmonisation gains in embedding space (retrieval, colour, PLISM/SCORPION consistency) did not translate into slide‑level task gains for modern foundation models.
- The task‑relevant scanner effect is a calibration shift. It is better addressed by per‑scanner threshold calibration or test‑time recalibration (e.g. matching score quantiles on unlabelled target slides) than by image normalisation.
- **Candidate next test (not yet pre‑registered):** unsupervised threshold transfer by score‑quantile matching, compared with image normalisation.

**Interpretation for the manuscript (agreed with the user, 2026‑12‑10).**
- **Scope of the PAR result.** PAR has only slide‑level labels (Gleason / ISUP from 2–3 raters, `annotations/slide_labels.tsv`); there are no region or cell annotations. A slide score pools hundreds of tiles, so per‑tile scanner shifts average out, especially for ranking (AUROC). PAR therefore tests the *least* scanner‑sensitive readout. It shows that slide‑level ranking by modern foundation models does not need harmonisation; it does **not** show that harmonisation is unnecessary.
- **Consistency with the rest of the programme.** The scanner signature is local and fine‑scale:
  - B5 is only ≈ 10% shared between scanners (R8.2).
  - Same‑spot tile retrieval is strongly scanner‑sensitive (SCORPION raw top‑1 0.35–0.81) and is repaired by GOT / r2cons_got (R16.2 / R16.1).
  - Cell‑level information is what learned colour models lose (G3b, R10).
  - Expect scanner effects, and the value of harmonisation, mainly at the tile, cell and molecular level, and in cross‑scanner pooling or comparison of embeddings.
- **The calibration point.** The slide‑level scanner effect is a shift in score level (decision threshold), not in ranking. It can be fixed after the classifier by label‑free recalibration on unlabelled target‑scanner slides, without changing the images. Present image harmonisation and score recalibration as complementary.
  - Harmonisation targets representation consistency.
  - Recalibration targets decision thresholds.
  - R11g tests recalibration directly.
- **Correction to report.** R11d's apparent cross‑scanner ranking collapse came from a weak probe (within AUROC 0.60–0.78). With a working probe (R11e: 0.82–0.92) the collapse disappears. Report R11e as the result, and R11d only as the methodological lesson L1.68.
- **Planned follow‑ups on PAR (same data, no annotations needed):**
  - **R11f:** register the three scans of each slide and test matched tiles and cells across scanners: embedding retrieval, tumour‑probability agreement, nuclear‑instance and morphology agreement.
  - **R11g:** label‑free score recalibration vs image normalisation for threshold transfer.

### R11g.0 — 2026‑12‑10 — Pre‑registration: label‑free score recalibration (user: "perhaps the recalibration too")

Written before the run. Uses the R11e features and probe unchanged (`58_r11d_par.py --r11e --recal --stage eval`).
- **Method.** For a classifier trained on scanner a, the tile scores of the target scanner b's *unlabelled* test‑fold batch are quantile‑matched to the training tiles' score distribution on a. They are then pooled (top‑10%) and thresholded with the unchanged training threshold. Within‑scanner predictions are left as they are.
- **Assumption, stated:** the target batch has a class mix similar to training. Here the folds differ in mix, which works against recalibration.

**Endpoints.**
1. **Recalibration gain:** cross‑scanner slide accuracy with − without recalibration, per condition (case bootstrap).
2. **Normaliser + recalibration vs raw + recalibration:** cross‑scanner slide accuracy.

**Rules.**
- **Recalibration works** if raw + recalibration beats raw cross‑accuracy with CI lower > 0 for ≥ 2/3 encoders in ≥ 1 task.
- **Image normalisation adds value beyond recalibration** if some normaliser + recalibration beats raw + recalibration with CI lower > 0 for ≥ 2/3 encoders in ≥ 1 task.

### R11g result — 2026‑12‑10 — label‑free recalibration repairs threshold transfer; image normalisation adds nothing beyond it

`logs/r11g_par.log`; tables in `fig_aisn/r11g_par_*.csv`.

**1. Recalibration works (rule met).** Raw cross‑scanner slide accuracy, without → with recalibration:

| Task | H‑optimus‑1 | UNI2‑h | Virchow2 |
|---|---|---|---|
| Cancer | 0.650 → **0.833** (+0.183 [0.117, 0.244]) | 0.683 → **0.789** (+0.106 [0.028, 0.192]) | 0.728 → **0.817** (+0.089 [0.006, 0.170]) |
| High grade | not significant | not significant | not significant |

- After recalibration, cancer cross‑scanner accuracy exceeds the within‑scanner accuracy (0.74 / 0.74 / 0.80, not recalibrated), so the scanner‑induced loss is fully recovered.
- Recalibration gains are similar for every normaliser: +0.08 to +0.20 on cancer.

**2. Image normalisation adds no value beyond recalibration.** Normaliser + recalibration vs raw + recalibration:
- No condition beats raw + recalibration for any encoder or task (all CIs include 0).
- Reinhard is worse on Virchow2 cancer (−0.039 [−0.075, −0.006]).

**Conclusion for the manuscript.**
- On PAR, the scanner effect on slide‑level foundation‑model readouts is a score shift.
- It is fully corrected by a label‑free quantile recalibration of the classifier's scores, using one unlabelled batch from the new scanner.
- Image‑level harmonisation (Reinhard, GOT, virtual microscope) neither helps beyond that nor is needed for slide‑level ranking.
- The case for harmonisation therefore rests on representation‑level and fine‑scale consistency (retrieval; tile, cell and molecular level; R11f) and on training data preparation (R19 plan), not on slide‑level decisions by frozen foundation models.

**Caveat.** The recalibration is transductive on the test batch and assumes a similar class mix between batches. That holds here (the same slides on each scanner, folds with mixed classes). In deployment, a batch of sufficient size from the new scanner is needed.

**Lesson L1.70:** for frozen‑FM classifiers, check post‑hoc score recalibration before attributing a cross‑scanner loss to the image.

### R11f.0 — 2026‑12‑10 — Pre‑registration: PAR registered same‑tile / same‑cell test (user: "yes setup these experiments")

Written after the 2‑slide registration smoke test and before any R11f rendering, encoding or evaluation. Script: `scripts/59_r11f_par_registered.py`.

**Registration.**
- Hamamatsu and Leica scans are registered to the Grundium scan: 8 µm/px OD thumbnails, best of 8 dihedral orientations by phase correlation, then per‑tile phase‑correlation refinement at 0.44 µm/px.
- Near‑black unscanned NDPI fill counts as background; this was fixed after the first diagnostic.
- **Smoke result:** orientation 180° for both scanners; matched‑tile OD NCC median 0.80 / 0.77 and 0.93 / 0.89 on 2 slides.

**Data.** 128 matched tile triplets per slide (224 px + 64 halo at 0.44 µm/px); 30 slides. Conditions: raw, Reinhard, GOT, r2cons_got (2 steps); target S60.

**QC rule.** Keep triplets with tile NCC ≥ 0.5 on both moving scanners. Exclude slides where < 80% of tiles pass.

**Endpoints** (three scanner pairs averaged; case bootstrap vs raw and vs Reinhard).
- **Tile level:**
  - same‑tile cross‑scanner retrieval top‑1 among all matched tiles (global embedding);
  - tumour‑probability |Δp| between scanners for the same tile;
  - tumour‑call agreement. Probe: logistic tile classifier trained on the R11e random tiles of the training scanner in case‑grouped folds; tile threshold = median training score.
- **Cell level:**
  - cross‑scanner nuclear‑instance F1 (OD‑threshold nuclei as in PLISM v2 M1; 3‑px matching);
  - median |relative nuclear area difference|;
  - median |relative mean nuclear OD (chromatin) difference|;
  - instance recall vs the same scanner's raw tile (guards against invented or removed nuclei).

**Rules.**
1. **Tile benefit:** retrieval top‑1 higher than raw *and* Reinhard (CI > 0) for ≥ 2/3 encoders. Secondary: |Δp| lower and call agreement higher.
2. **Cell benefit:** nuclear F1 higher and area / chromatin differences lower than raw *and* Reinhard (CI excludes 0).
3. **Fidelity guard:** instance recall vs own raw ≥ 0.90.
- **Caveat stated in advance:** the per‑tile adaptive nucleus threshold is itself partly colour‑invariant, so the cell‑level test is conservative for colour‑only maps.

### R11f result — 2026‑12‑10 — on new scanners, the full virtual microscope (r2cons_got) beats Reinhard and GOT on tile‑level consistency; cell level not met; fidelity guard mis‑specified

`logs/r11f_par.log`; `fig_aisn/r11f_par_registered_*.csv`.

**Registration and QC.**
- 3,754 matched tile triplets from 30 slides (Grundium / Hamamatsu / Leica GT450).
- 89.9% of triplets have NCC ≥ 0.5 on both moving scanners.
- Excluded slides (< 80% good tiles): c001a, c117a (registration failed: coarse NCC 0.2 / −0.29), c150a, c174b.

**Tile level** (mean over 3 scanner pairs; Δ vs Reinhard with case‑bootstrap CI):

| Endpoint | Model | raw | Reinhard | GOT | **r2cons_got** | r2cons_got − Reinhard |
|---|---|---|---|---|---|---|
| Same‑tile retrieval top‑1 | H‑optimus‑1 | 0.931 | 0.937 | 0.882 | 0.919 | −0.018 [−0.028, −0.009] |
| | UNI2‑h | 0.956 | 0.952 | 0.959 | **0.968** | **+0.016 [0.009, 0.025]** |
| | Virchow2 | 0.594 | 0.665 | 0.648 | **0.703** | **+0.038 [0.018, 0.059]** |
| Tumour‑probability \|Δp\| (lower is better) | H‑optimus‑1 | 0.144 | 0.132 | 0.135 | **0.091** | **−0.042 [−0.064, −0.022]** |
| | UNI2‑h | 0.145 | 0.109 | 0.098 | **0.091** | **−0.018 [−0.036, −0.005]** |
| | Virchow2 | 0.202 | 0.111 | 0.106 | **0.096** | −0.015 [−0.031, −0.000] |
| Tumour‑call agreement | H‑optimus‑1 | 0.771 | 0.810 | 0.795 | 0.814 | +0.004 (n.s.) |
| | UNI2‑h | 0.682 | 0.778 | 0.801 | **0.807** | **+0.028 [0.008, 0.051]** |
| | Virchow2 | 0.711 | 0.777 | **0.842** | 0.838 | **+0.061 [0.046, 0.076]** |

- **Rule 1 (tile benefit, retrieval > raw and Reinhard for ≥ 2/3 encoders):**
  - **r2cons_got: PASS** (UNI2‑h, Virchow2; H‑optimus‑1 worse).
  - **GOT: FAIL** (no better than Reinhard; H‑optimus‑1 −0.054).
- **Secondary:**
  - r2cons_got lowers cross‑scanner tumour‑probability disagreement vs Reinhard for 3/3 encoders and raises call agreement for 2/3.
  - GOT raises call agreement vs Reinhard for 2/3 encoders (UNI2‑h +0.023, Virchow2 +0.064) but not |Δp|.

**Cell level** (nuclear instances, OD‑threshold detector):

| | raw | Reinhard | GOT | r2cons_got |
|---|---|---|---|---|
| Cross‑scanner nuclear F1 | 0.626 | 0.705 | 0.692 | 0.705 |
| Area rel‑diff | 0.276 | 0.201 | 0.210 | **0.194** |
| Chromatin (mean nuclear OD) rel‑diff | 0.555 | 0.094 | 0.070 | **0.066** |
| Instance recall vs own raw | 1 | 0.838 | 0.848 | 0.799 |

- **Rule 2 (cell benefit: F1 higher and area / chromatin lower than raw and Reinhard): NOT MET** by any method.
  - r2cons_got F1 equals Reinhard (+0.0005, n.s.); area −0.006 and chromatin −0.028 are significant.
  - GOT: chromatin better (−0.024); F1 (−0.013) and area (+0.009) worse than Reinhard.
- **Rule 3 (fidelity guard, recall vs own raw ≥ 0.90): FAILED by every method, including colour‑only Reinhard (0.84).**
  - A pointwise colour map cannot add or remove nuclei. So the guard measures the instability of the percentile‑threshold detector under colour change, not invented structure; it is mis‑specified.
  - The informative contrast is r2cons_got − Reinhard = −0.040 [−0.049, −0.032]. Rendering changes about 4% more detected nuclei than a colour map does, consistent with generated 1.8–3.7 µm texture moving detector boundaries.
  - A structure‑aware guard (registered nuclear masks from a colour‑invariant segmenter, e.g. a deep nucleus model) is needed before any cell‑level claim.

**Interpretation for the manuscript.**
- This is the first test on a scanner never seen by the generator (Grundium Ocus), with true same‑glass registration. Here the generative virtual microscope standardises foundation‑model readouts of the *same tissue* across scanners better than Reinhard and GOT:
  - retrieval for 2/3 encoders;
  - tumour‑probability agreement for 3/3.
- GOT alone does not beat Reinhard on this embedding‑level consistency, unlike on SCORPION. Its advantage is colour fidelity (R16.2/R16.3), not representation consistency on new scanners.
- This complements R11e/R11g: slide‑level decisions do not need harmonisation (recalibration suffices), whereas tile‑level, same‑region agreement does benefit from the full VM.
- Costs: H‑optimus‑1 retrieval is worse for both GOT and VM, and nuclear‑detector stability falls by 4%.

**Lesson L1.72:** fidelity guards based on threshold detectors confound colour response with structure. Validate a guard on a colour‑only map, which must pass by construction, before using it as a gate.

### R2.0 — 2026‑12‑07 — Step 2 pre‑registration (G1; before any G1 training)

**Setup** (`scripts/32_aisn_step2_g1.py`):
- **Generator:** G1 (`normalize/g1.py`) on frozen μ, using 4 à‑trous bands with per‑pixel 3×3 Cholesky colouring of white noise.
- **Training:** heteroskedastic band pseudo‑likelihood of the residual $x_r-\mu$, 4,000 steps, batch 12, on the same train/validation cores as μ.
- **Calibration:** generated band variance is capped at the step‑0 target innovation (three‑cornered hat), never scaled up.

**Criteria** (validation cores, all 30 pairs, median):
- **(i) Texture recovery:** in B4 and B5, $|P(\mu+\rho)/P(x_r) - 1|$ is smaller than $|P(\mu)/P(x_r) - 1|$.
- **(ii) No overshoot:** $P(\mu+\rho)/P(x_r) \le 1.10$ in every band.
- **(iii) Random phase:** for the same input, two noise seeds produce outputs whose difference is uncorrelated with μ (|r| < 0.05). This is checked before any foundation‑model test.

Foundation‑model and biology tests (PLISM cross‑scanner retrieval and kNN Jaccard; STHELAR RNA probes; per‑cell chromatin) form step 3. They will be pre‑registered separately before being run.

### R3.0 — 2026‑12‑07 — Step 3 pre‑registration (written before any μ or G1 model existed)

**Setup** (`scripts/33_aisn_step3_eval.py`). This reuses the frozen DSC test machinery of `scripts/23_plism_dsc.py`, so AISN is scored exactly like Reinhard, CSN and DSC.
- **Conditions:** raw; Reinhard (pooled PLISM target, the established comparator per L0.4); `aisn_mu` (α = 0); `aisn` (α = 1, G1 noise from the global coordinate hash). Target code = S60, pending the user's AT2 decision.
- **PLISM test cores** (untouched so far by AISN), 7 scanners, GMH plus fresh stains LMH/KR/GVH.
  - Encoders: H‑optimus‑1, UNI2‑h, Virchow2.
  - Cross‑scanner top‑10 and mixing, bootstrapped over test cores.
  - 15‑NN Jaccard vs raw.
- **STHELAR exemplar crops:** frozen RNA cell‑type probes refitted as before, macro‑F1 Δ vs raw with section bootstrap; same‑section share.

**Main group:** GMH, pairs involving at least one *unseen* scanner (AT2, GT450, P).

**Pass rule** (per encoder and condition; the same rules DSC/CSN add‑ons had to meet):
1. top‑10 minus Reinhard, CI lower > 0;
2. GMH 15‑NN Jaccard vs raw ≥ Reinhard's − 0.05;
3. STHELAR ΔF1 vs raw, CI lower > −0.01.

**Exploratory only:** fresh stains (AISN has no colour code yet; it was trained on GMH only), training‑scanner pairs, and mixing.

**Scope decision A3.1 (before running; compute only):** this iteration evaluates **GMH only**, which is everything the pass rule uses. The fresh stains are not run, saving about 1.5 h of encoding. They become part of the colour‑code iteration.

**Expectation stated in advance:** criterion 3 is the hardest (L0.3, L0.4). A pass on 1 with a failure on 3 would repeat the DSC/CSN pattern and would be reported as such.

### R0.4 — 2026‑12‑07 — Step 0 full run: FAILURE of criterion (b) → per pre‑registered rule, fix estimation before training

**Run.** `scripts/30_aisn_step0_innovation.py` (log `logs/aisn_step0.out.log`). Outputs in `presentation/fig_aisn/step0_*`:
- 1,025 design locations, 892 kept (A0.1 saturation rule), 30 cores; about 3.5 min accumulation plus about 5 min bootstrap.

**Verdict:**

| Criterion | Result | Detail |
|---|---|---|
| (a) triplet consistency | PASS | median relative IQR B4 0.013, B5 0.057 |
| (b) registration sensitivity | **FAIL** | B5 rise under +0.25 px: GT450 +26%, S210 +29%, S360 +27%, SQ +19%, P +6%, S60 +0.4% → 2/6 < 20% |
| (c) non‑trivial innovation | PASS | 4/6 scanners have CI lower > 0.05 in both B4 and B5 |

**Results** (V1, innovation fraction N/S, point estimates):

| Scanner | B1–B3 | B4 | B5 |
|---|---|---|---|
| S60 | ≤ 0.04 | 0.12 | 0.42 |
| GT450 | ≤ 0.04 | 0.08 | 0.30 |
| S210 | ≤ 0.04 | 0.05 | 0.27 |
| S360 | ≤ 0.04 | 0.05 | 0.28 |
| SQ | ≤ 0.04 | 0.08 | 0.33 |
| P | 0.06 | 0.20 | 0.62 |
| AT2 (void, L0.5) | 0.11 | 0.28 | 0.53 |

Other results:
- **Controls:**
  - Linearisation makes no difference (V2 ≈ V1).
  - No registration inflates B5 to 0.68–0.99 (V4).
  - Local 96‑px registration lowers non‑reference B5 by about 0.02–0.04 (V5), so residual local warp matters slightly.
  - Low‑clipping locations ≈ V1 (V7), so clipping is not driving the estimates.
- **Decomposition vs S60 (panel c):**
  - In B4, the differences from S60 are mostly deterministic (Δsignal), except AT2 (registration).
  - In B5, GT450 carries +1.36× S60's total power as *deterministic* fine‑band signal (sharper rendering or sharpening), plus +0.40 innovation.
- **Offsets in Owkin tiles** (median |shift| to S60): AT2 12.6, P 11.7, GT450 6.5, S210 0.9, S360 0.9, SQ 1.2 px. 262 AT2 shifts exceeded the 15‑px window margin.

**Interpretation.**
- (1) At scales ≥ 3.7 µm scanner differences are essentially deterministic, so μ should handle them.
- (2) A non‑trivial stochastic component exists at 0.9–3.7 µm.
- (3) For non‑reference scanners the B5 estimate is inflated by residual registration error (≈ +25% per 0.25 px). The reference scanner's estimate is **immune**: all helpers are registered to it, so their errors cancel in $|S_{ij}||S_{ik}|/|S_{jk}|$, as S60's +0.4% under V3a shows.

**Lessons**
- **L1.4:** coarse (≥ 3.7 µm) cross‑scanner texture differences are deterministic (innovation ≤ 4%). Do not spend generative capacity there.
- **L1.5:** in the three‑cornered hat, the estimate for the scanner that everyone is registered to is registration‑robust; the others' estimates are not. **Fix: reference rotation** (register all scanners to scanner i in turn and estimate $f_i$ in i's frame).
- **L0.5 (corrected):** in Owkin's PLISM tiles, P and GT450 are also offset by 6.5–11.7 px, not only AT2. Always register, and size windows for ≥ 16 px offsets.
- **L1.6:** a pre‑registered sensitivity criterion caught a bias that the main estimate (with tight CIs and excellent triplet consistency) would have hidden. Tight CIs ≠ unbiased.

### R0.5 — 2026‑12‑07 — Step 0b pre‑registration: reference rotation (before computation)

**Method.** For each scanner $i$:
- register every other scanner to $i$ (same phase correlation; 192‑px windows, 16‑px margin, clips counted);
- accumulate spectra in $i$'s frame (V1 settings), plus a variant with +0.25 px random registration error on all non‑$i$ scanners (V3a′);
- estimate only $f_i$ by the three‑cornered hat.

Bootstrap B = 300 over design cores. Same locations as R0.4.

**Criteria.**
- **(a′)** In B4 and B5, the median over the 6 non‑AT2 scanners of the pair relative IQR is < 0.25.
- **(b′)** In B5, $f_i$ under V3a′ rises by < 20% relative to rotated V1 for ≥ 4 of the 6 non‑AT2 scanners.
- **(c′)** $f_i$ has CI lower bound > 0.05 in both B4 and B5 for ≥ 3 of the 6 non‑AT2 scanners.

**Decision rule.** Same as R0.0. If (a′)–(c′) pass, the rotated $f_i$ (and $N_i$) become the generation budget for G1.

### R0.6 — 2026‑12‑07 — Step 0b result: SUCCESS → proceed with G1 as designed

**Run.** `scripts/30b_aisn_step0b_rotation.py`, about 6.3 min accumulation plus bootstrap. Outputs in `presentation/fig_aisn/step0b_*`.

**Verdict:**
- **(a′) PASS:** pair relative IQR B4 0.018, B5 0.085.
- **(b′) PASS:** B5 change under +0.25 px helper error was −0.5% to +0.3% for all 6 non‑AT2 scanners (in the S60 frame it was +19% to +29%).
- **(c′) PASS:** 4/6 scanners (GT450, P, S60, SQ); S210 and S360 have B4 lower bounds of 0.04–0.05.

**Rotated innovation fractions** (B4 / B5):

| Scanner | B4 | B5 | Note |
|---|---|---|---|
| S60 | 0.12 | 0.42 | |
| GT450 | 0.08 | 0.29 | |
| P | 0.18 | 0.61 | |
| S210 | 0.05 | 0.26 | |
| S360 | 0.05 | 0.27 | |
| SQ | 0.08 | 0.32 | |
| **AT2** | 0.10 | **0.33** | was 0.28 / 0.53 in the S60 frame, inflated by its own misregistration |

B1–B3 are ≤ 0.06 for all scanners.

**Interpretation.**
- For the well‑registered scanners the S60‑frame estimates were already close (rotated ≈ S60‑frame). The R0.4 failure exposed *fragility*, not a large existing bias.
- AT2's earlier estimate was strongly biased. AT2's innovation spectrum is now identified **without pixel‑accurate registration**, which matters because the user's reference scanner is AT2.
- Clip counts are high when AT2 or P is the frame (1,252 and 963 windows exceed 16 px). These clips do not bias the frame scanner's own estimate, because helper errors cancel.
- The generation budget now comes from these rotated estimates (`31_aisn_step1_mu.innovation_per_bin`).

**Lesson L1.10:** in the three‑cornered hat, estimate each scanner in its own registration frame. The estimate then needs no pixel‑accurate alignment of that scanner to anything, which unlocks badly registered scanners such as AT2 for *statistics* (not for pixel losses).

