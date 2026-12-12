"""Colour maths in optical density (numpy, no torch): tissue-weighted OD moments, Gaussian optimal-transport (GOT) maps,
moment mixtures and the physics-fitted synthetic target (projection onto the reference's H&E stain plane)."""

from __future__ import annotations

import numpy as np

from . import kernels as K

BG = 0.1  # glass weight in the fitted target and in tissue-weighted moments


def moments_from_stats(S: np.ndarray) -> np.ndarray:
    """(13,) sufficient statistics -> (4, 3) [mean; covariance] (NaN if empty)."""
    n = S[0]
    if n <= 0:
        return np.full((4, 3), np.nan)
    mu = S[1:4] / n
    return np.vstack([mu, S[4:].reshape(3, 3) / n - np.outer(mu, mu)])


def od_moments(tiles: np.ndarray, bg_share: float = BG) -> np.ndarray:
    """Tissue-weighted OD moments (4, 3) of uint8 tiles: tissue (OD-sum > 0.15) weight 1, glass down-weighted to
    bg_share of the tissue mass."""
    S = K.tissue_bg_stats(tiles)
    nt, nb = S[0, 0], S[1, 0]
    wb = min(1.0, bg_share * nt / max(nb, 1.0))
    W = nt + wb * nb
    m = (S[0, 1:4] + wb * S[1, 1:4]) / W
    M2 = (S[0, 4:] + wb * S[1, 4:]).reshape(3, 3) / W
    return np.vstack([m, M2 - np.outer(m, m)])


def mix_moments(parts: list[tuple[float, np.ndarray]]) -> np.ndarray:
    """(4, 3) moments of a mixture (weights renormalised; parts with non-finite moments are skipped)."""
    parts = [(w, np.asarray(m, np.float64)) for w, m in parts if np.isfinite(m).all()]
    w = np.array([p[0] for p in parts], np.float64)
    w = w / w.sum()
    mus = np.stack([p[1][0] for p in parts])
    covs = np.stack([p[1][1:] for p in parts])
    mu = (w[:, None] * mus).sum(0)
    cov = (w[:, None, None] * (covs + mus[:, :, None] * mus[:, None, :])).sum(0) - np.outer(mu, mu)
    return np.vstack([mu, cov])


def sqrtm_psd(s: np.ndarray) -> np.ndarray:
    w, v = np.linalg.eigh((s + s.T) / 2)
    return (v * np.sqrt(np.clip(w, 1e-12, None))) @ v.T


def got_params(src: np.ndarray, tgt: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Monge map between Gaussians in OD: A = Ss^-1/2 (Ss^1/2 St Ss^1/2)^1/2 Ss^-1/2, b = mt - A ms."""
    src, tgt = np.asarray(src, np.float64), np.asarray(tgt, np.float64)
    r = sqrtm_psd(src[1:])
    ri = np.linalg.inv(r)
    A = ri @ sqrtm_psd(r @ tgt[1:] @ r) @ ri
    return A, tgt[0] - A @ src[0]


def fitted_compartments(ref_m: dict, pix: np.ndarray) -> dict:
    """Project reference nuclear / non-nuclear compartment moments onto the H&E stain plane of tissue OD pixels pix
    (N, 3); the off-plane variance is kept isotropically. Returns {'H', 'E', 'nuc', 'non'}."""
    o = np.asarray(pix, np.float64)
    _, _, Vh = np.linalg.svd(o - o.mean(0), full_matrices=False)
    P2 = Vh[:2].T
    P2 = P2 * np.sign(P2.sum(0, keepdims=True))
    p = o @ P2
    ang = np.arctan2(p[:, 1], p[:, 0])
    lo, hi = np.quantile(ang, [0.01, 0.99])
    v1, v2 = P2 @ np.array([np.cos(lo), np.sin(lo)]), P2 @ np.array([np.cos(hi), np.sin(hi)])
    H, E = (v1, v2) if v1[0] > v2[0] else (v2, v1)
    S = np.stack([H / np.linalg.norm(H), E / np.linalg.norm(E)])  # 2 x 3
    Pinv = np.linalg.pinv(S.T)
    out = {"H": S[0], "E": S[1]}
    for k in ("nuc", "non"):
        m = np.asarray(ref_m[k], np.float64)
        cbar, Cc = Pinv @ m[0], Pinv @ m[1:] @ Pinv.T
        mu, cov = S.T @ cbar, S.T @ Cc @ S
        sig2 = float(np.trace(m[1:] - cov) / 3)
        out[k] = np.vstack([mu, cov + max(sig2, 0.0) * np.eye(3)])
    return out


def fitted_target(nuc: np.ndarray, non: np.ndarray, bg: np.ndarray, pix: np.ndarray, nuclear_share: float,
                  bg_weight: float = BG) -> np.ndarray:
    """Synthetic target (4, 3): fitted nuclear / non-nuclear compartments at the natural nuclear share, plus glass."""
    fit = fitted_compartments({"nuc": nuc, "non": non}, pix)
    tw = 1 / (1 + bg_weight)
    return mix_moments([(nuclear_share * tw, fit["nuc"]), ((1 - nuclear_share) * tw, fit["non"]), (bg_weight * tw, bg)])
