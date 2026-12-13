"""Building colour maps (JSON): the reference target, per-scanner batch maps and (prospective) paired calibration."""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

from . import __version__
from . import colour as C
from . import kernels as K
from .slide import Slide, ordered_map, tissue_tiles

MIN_SLIDES = 30


def _warn_n(name: str, n: int) -> None:
    if n < MIN_SLIDES:
        print(f"WARNING {name}: {n} slides; pooled maps need ~{MIN_SLIDES} slides per side (~1-2 dE extra error below ~12 "
              f"slides, ~0.6 dE at 24)", flush=True)


def _tiles_of(path: str, n: int) -> np.ndarray:
    s = Slide(path)
    try:
        return tissue_tiles(s, n)
    finally:
        s.close()


def pooled_source(paths: list[str], n: int = 100, threads: int = 8) -> np.ndarray:
    """Equal-slide-weight mixture of per-slide tissue-weighted OD moments (4, 3)."""
    parts = []
    t0 = time.time()
    for i, m in enumerate(ordered_map(lambda p: C.od_moments(_tiles_of(p, n)), paths, threads)):
        parts.append((1.0, m))
        print(f"  source {i + 1}/{len(paths)} {paths[i]} ({time.time() - t0:.0f} s)", flush=True)
    return C.mix_moments(parts)


# ---- reference target (Cellpose compartments, once) ----------------------------------------------------------------------
LAB_BG, LAB_NON, LAB_NUC, LAB_RING = 0, 1, 2, 3


def compartment_labels(x8: np.ndarray, model) -> np.ndarray:
    """(N, H, W) labels: glass 0, non-nuclear tissue 1, nucleus 2, nuclear rim (excluded) 3. Cellpose v3 'nuclei' on
    inverted greyscale (H&E nuclei are dark), diameter 17 px at ~0.44 um/px."""
    from scipy import ndimage

    # Nuclei are dark in H&E, so the greyscale is inverted. Done explicitly rather than with Cellpose's `invert=True`,
    # which returns no nuclei with cellpose 3.0.9 + numpy 2 (tests/test_maps.py). Equivalent: Cellpose's percentile
    # normalisation commutes with the inversion.
    grey = [255.0 - im.astype(np.float32).mean(-1) for im in x8]
    masks, *_ = model.eval(grey, diameter=17, channels=[0, 0], invert=False, batch_size=64)
    out = np.zeros(x8.shape[:3], np.int64)
    for j, im in enumerate(x8):
        tis = K.od(im).sum(-1) > 0.15
        m = masks[j] > 0
        nuc = ndimage.binary_erosion(m, iterations=1) & tis
        non = tis & ~ndimage.binary_dilation(m, iterations=2)
        lab = np.where(tis, LAB_RING, LAB_BG)
        lab[non] = LAB_NON
        lab[nuc] = LAB_NUC
        out[j] = lab
    return out


def reference_target(paths: list[str], n: int = 100, threads: int = 8, gpu: bool | None = None) -> dict:
    """Physics-fitted synthetic target from reference slides: Cellpose nuclear / non-nuclear / glass compartments
    (equal slide weights), projected onto the pooled H&E stain plane, mixed at the natural nuclear share."""
    from cellpose import models

    if gpu is None:
        import torch

        gpu = torch.cuda.is_available()
    model = models.Cellpose(gpu=gpu, model_type="nuclei")
    per = {k: [] for k in ("nuc", "non", "bg")}
    shares, pix = [], []
    t0 = time.time()
    for i, x8 in enumerate(ordered_map(lambda p: _tiles_of(p, n), paths, threads, window=2)):
        S = K.label_stats(x8, compartment_labels(x8, model), 4)
        for k, lab in (("nuc", LAB_NUC), ("non", LAB_NON), ("bg", LAB_BG)):
            per[k].append((1.0, C.moments_from_stats(S[lab])))
        shares.append(S[LAB_NUC, 0] / max(1.0, S[LAB_NUC, 0] + S[LAB_NON, 0]))
        o = K.od(x8[::4]).reshape(-1, 3)
        pix.append(o[o.sum(1) > 0.15][::20])
        print(f"  reference {i + 1}/{len(paths)} {paths[i]}: nuclear share {shares[-1]:.3f} ({time.time() - t0:.0f} s)",
              flush=True)
    m = {k: C.mix_moments(v) for k, v in per.items()}
    w = float(np.mean(shares))
    T = C.fitted_target(m["nuc"], m["non"], m["bg"], np.concatenate(pix), w)
    return {"target_kind": "physics-fitted synthetic target", "nuclear_share": w, "tgt_od_moments": T.tolist()}


def build_map(src: list[str], ref: list[str], target: str, out: str, empirical: bool = False, n: int = 100,
              threads: int = 8) -> dict:
    """Write a map JSON: reference target only (ref, no src), or per-scanner source + target (src with ref or target)."""
    if not ref and not target:
        raise SystemExit("give reference slides (--ref) or a saved target (--target)")
    for name, lst in (("source", src), ("reference", ref)):
        if lst:
            _warn_n(name, len(lst))
    d = {"tool": f"vmicroscope {__version__}"}
    if target:
        t = json.loads(Path(target).read_text())
        d.update({"target_from": target, "target_kind": t.get("target_kind", t.get("kind")),
                  "nuclear_share": t.get("nuclear_share"), "n_ref": t.get("n_ref"), "batch_ref": t.get("batch_ref"),
                  "tgt_od_moments": t["tgt_od_moments"]})
    elif empirical:
        d.update({"target_kind": "empirical pooled reference moments", "n_ref": len(ref), "batch_ref": ref,
                  "tgt_od_moments": pooled_source(ref, n, threads).tolist()})
    else:
        d.update(reference_target(ref, n, threads))
        d.update({"n_ref": len(ref), "batch_ref": ref})
    if src:
        d.update({"kind": "per-scanner pooled batch GOT -> reference target", "batch_src": src, "n_src": len(src),
                  "src_od_moments": pooled_source(src, n, threads).tolist()})
    else:
        d["kind"] = "reference target only"
    Path(out).write_text(json.dumps(d, indent=1))
    return d


# ---- prospective paired calibration (same glass on both scanners) --------------------------------------------------------
def _od_sum_cal(x8: np.ndarray) -> np.ndarray:
    o = (-np.log((x8[..., :3].astype(np.float32) + 1) / 256)).sum(-1)
    o[x8[..., :3].max(-1) < 40] = 0.0  # black unscanned fill = background
    return o


def _thumbnail(img: np.ndarray, f: int) -> np.ndarray:
    H, W = (img.shape[0] // f) * f, (img.shape[1] // f) * f
    rows = [_od_sum_cal(img[y:y + f, :W]).reshape(1, f, W // f, f).mean((1, 3)) for y in range(0, H, f)]
    return np.concatenate(rows, 0)


def _orient(img: np.ndarray, o: int) -> np.ndarray:
    out = np.rot90(img, o % 4)
    return out[:, ::-1] if o >= 4 else out


def _coarse(ref_t: np.ndarray, mov_t: np.ndarray):
    from skimage.registration import phase_cross_correlation

    best = (0, np.zeros(2), -1.0)
    for o in range(8):
        m = _orient(mov_t, o)
        H, W = max(ref_t.shape[0], m.shape[0]), max(ref_t.shape[1], m.shape[1])
        a, b = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
        a[:ref_t.shape[0], :ref_t.shape[1]] = ref_t
        b[:m.shape[0], :m.shape[1]] = m
        sh = phase_cross_correlation(a, b, normalization=None)[0]
        bs = np.roll(b, np.rint(sh).astype(int), (0, 1))
        msk = (a > 0.2) | (bs > 0.2)
        ncc = float(np.corrcoef(a[msk], bs[msk])[0, 1]) if msk.sum() > 100 else -1.0
        if ncc > best[2]:
            best = (o, sh, ncc)
    return best


def paired_tiles(ref: np.ndarray, mov: np.ndarray, n: int = 100, tile: int = 224, margin: int = 64, seed: int = 0,
                 min_ncc: float = 0.5):
    """Up to n registered tissue tile pairs (mov_tiles, ref_tiles) and QC (any 90-degree rotation / flip + shift)."""
    from skimage.registration import phase_cross_correlation

    f = max(1, int(np.ceil(max(*ref.shape[:2], *mov.shape[:2]) / 2048)))
    rt, mt = _thumbnail(ref, f), _thumbnail(mov, f)
    o, sh, ncc0 = _coarse(rt, mt)
    mo = _orient(mov, o)
    rng = np.random.default_rng(seed)
    tis = np.argwhere(rt > 0.3)
    A, B, nccs = [], [], []
    for _ in range(50 * n):
        if len(A) >= n or not len(tis):
            break
        ty, tx = tis[rng.integers(len(tis))]
        y, x = int(ty * f + rng.integers(f)), int(tx * f + rng.integers(f))
        r = ref[y:y + tile, x:x + tile, :3]
        if r.shape[:2] != (tile, tile) or (_od_sum_cal(r) > 0.15).mean() < 0.5:
            continue
        my, mx = int(round(y - sh[0] * f)) - margin, int(round(x - sh[1] * f)) - margin
        if my < 0 or mx < 0 or my + tile + 2 * margin > mo.shape[0] or mx + tile + 2 * margin > mo.shape[1]:
            continue
        w = np.ascontiguousarray(mo[my:my + tile + 2 * margin, mx:mx + tile + 2 * margin, :3])
        pad = np.zeros(w.shape[:2], np.float32)
        pad[margin:margin + tile, margin:margin + tile] = _od_sum_cal(r)
        d = np.rint(phase_cross_correlation(pad, _od_sum_cal(w), normalization=None)[0]).astype(int)
        y0, x0 = margin - d[0], margin - d[1]
        if y0 < 0 or x0 < 0 or y0 + tile > w.shape[0] or x0 + tile > w.shape[1]:
            continue
        m = w[y0:y0 + tile, x0:x0 + tile]
        c = float(np.corrcoef(_od_sum_cal(m).ravel(), _od_sum_cal(r).ravel())[0, 1])
        if c < min_ncc:
            continue
        A.append(m)
        B.append(r)
        nccs.append(c)
    if not A:
        raise RuntimeError(f"calibration registration failed (orientation {o}, coarse ncc {ncc0:.2f})")
    return np.stack(A), np.stack(B), {"orientation": int(o), "coarse_ncc": ncc0, "thumb_factor": f, "n_pairs": len(A),
                                      "tile_ncc_median": float(np.median(nccs))}


def _pooled_od(tiles: np.ndarray, block: int = 4) -> np.ndarray:
    o = K.od(tiles)
    N, H, W, _ = o.shape
    H, W = (H // block) * block, (W // block) * block
    return o[:, :H, :W].reshape(N, H // block, block, W // block, block, 3).mean((2, 4)).reshape(-1, 3)


def procrustes_map(xs: np.ndarray, xr: np.ndarray, block: int = 4, thr: float = 0.15):
    """A = Sr^1/2 R Ss^-1/2, b = mr - A ms: moments (scale) from tissue-weighted OD moments, the orthogonal factor R
    (det +1) from the paired whitened cross-covariance of block-averaged OD."""
    ms, mr = C.od_moments(xs), C.od_moments(xr)
    os_, or_ = _pooled_od(xs, block), _pooled_od(xr, block)
    t = or_.sum(1) > thr
    zs = (os_[t] - ms[0]) @ np.linalg.inv(C.sqrtm_psd(ms[1:])).T
    zr = (or_[t] - mr[0]) @ np.linalg.inv(C.sqrtm_psd(mr[1:])).T
    U, _, Vh = np.linalg.svd(zr.T @ zs / len(zs))
    D = np.eye(3)
    D[2, 2] = np.sign(np.linalg.det(U @ Vh))
    R = U @ D @ Vh
    A = C.sqrtm_psd(mr[1:]) @ R @ np.linalg.inv(C.sqrtm_psd(ms[1:]))
    return A, mr[0] - A @ ms[0], mr


def calibrate(src: list[str], ref: list[str], out: str) -> dict:
    """Paired Procrustes calibration from the SAME calibration slide(s) scanned on the new and the reference scanner."""
    if len(src) != len(ref):
        raise SystemExit("--src and --ref must list the same calibration slides in the same order")
    pairs, qc = [], []
    for ps, pr in zip(src, ref):
        m, r, q = paired_tiles(Slide(pr).level0(), Slide(ps).level0())
        pairs.append((m, r))
        qc.append({"src": ps, "ref": pr, **q})
        print(f"  registered {ps} -> {pr}: {q}", flush=True)
    A, b, mr = procrustes_map(np.concatenate([m for m, _ in pairs]), np.concatenate([r for _, r in pairs]))
    d = {"tool": f"vmicroscope {__version__}", "kind": "paired Procrustes calibration", "calib_src": src,
         "calib_ref": ref, "A": A.tolist(), "b": b.tolist(), "ref_od_moments": mr.tolist(), "registration": qc}
    Path(out).write_text(json.dumps(d, indent=1))
    return d
