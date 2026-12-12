"""Numba kernels for the per-pixel work: uint8 sRGB -> optical density (OD) -> affine OD map -> uint8 sRGB, and OD
sufficient statistics. Kernels are serial and release the GIL; parallelism comes from threads over tiles/slides, which is
safe with every numba threading layer."""

from __future__ import annotations

import math

import numpy as np
from numba import njit

EPS = np.float32(1.0 / 255)
_V = np.arange(256, dtype=np.float64) / 255.0
SRGB_TO_LIN = np.where(_V <= 0.04045, _V / 12.92, ((_V + 0.055) / 1.055) ** 2.4).astype(np.float32)
# OD of linear light, -log(clip(lin, 1/255, 1)), evaluated in float32 like the reference torch implementation
OD_LUT = (-np.log(np.maximum(SRGB_TO_LIN, EPS))).astype(np.float32).astype(np.float64)
_ENC_N = 1 << 16


def _encode_lut() -> np.ndarray:
    y = np.arange(_ENC_N, dtype=np.float64) / (_ENC_N - 1)
    s = np.where(y <= 0.0031308, 12.92 * y, 1.055 * y ** (1 / 2.4) - 0.055)
    return np.clip(np.floor(s * 255 + 0.5), 0, 255).astype(np.uint8)


def _level_bounds() -> np.ndarray:
    """BOUNDS[k] = smallest linear value whose exact sRGB code is k (k = 1..255); -inf / +inf sentinels at 0 / 256."""
    s = (np.arange(1, 256) - 0.5) / 255
    y = np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
    return np.concatenate([[-np.inf], y, [np.inf]])


LIN_TO_SRGB8 = _encode_lut()  # linear [0, 1] on a 2^16 grid -> approximate uint8 sRGB code (off by <= 1)
LEVEL_BOUNDS = _level_bounds()  # exact correction of the table code: identical to the closed-form sRGB encode


@njit(nogil=True, cache=True, fastmath=True)
def _affine_u8(img, A, b, od_lut, enc, bounds, out):
    H, W = img.shape[0], img.shape[1]
    scale = enc.shape[0] - 1
    for i in range(H):
        for j in range(W):
            o0 = od_lut[img[i, j, 0]]
            o1 = od_lut[img[i, j, 1]]
            o2 = od_lut[img[i, j, 2]]
            for c in range(3):
                y = math.exp(-(A[c, 0] * o0 + A[c, 1] * o1 + A[c, 2] * o2 + b[c]))
                if y > 1.0:
                    y = 1.0
                v = enc[int(y * scale + 0.5)]
                while y < bounds[v]:
                    v -= 1
                while y >= bounds[v + 1]:
                    v += 1
                out[i, j, c] = v


@njit(nogil=True, cache=True)
def _add(out, k, o0, o1, o2):
    out[k, 0] += 1.0
    out[k, 1] += o0
    out[k, 2] += o1
    out[k, 3] += o2
    out[k, 4] += o0 * o0
    out[k, 5] += o0 * o1
    out[k, 6] += o0 * o2
    out[k, 7] += o1 * o0
    out[k, 8] += o1 * o1
    out[k, 9] += o1 * o2
    out[k, 10] += o2 * o0
    out[k, 11] += o2 * o1
    out[k, 12] += o2 * o2


@njit(nogil=True, cache=True)
def _tissue_bg_stats(tiles, od_lut, thr, out):
    N, H, W = tiles.shape[0], tiles.shape[1], tiles.shape[2]
    for n in range(N):
        for i in range(H):
            for j in range(W):
                o0 = od_lut[tiles[n, i, j, 0]]
                o1 = od_lut[tiles[n, i, j, 1]]
                o2 = od_lut[tiles[n, i, j, 2]]
                _add(out, 0 if o0 + o1 + o2 > thr else 1, o0, o1, o2)


@njit(nogil=True, cache=True)
def _label_stats(tiles, labels, od_lut, out):
    N, H, W = tiles.shape[0], tiles.shape[1], tiles.shape[2]
    for n in range(N):
        for i in range(H):
            for j in range(W):
                _add(out, labels[n, i, j], od_lut[tiles[n, i, j, 0]], od_lut[tiles[n, i, j, 1]], od_lut[tiles[n, i, j, 2]])


def apply_affine(img: np.ndarray, A: np.ndarray, b: np.ndarray, out: np.ndarray | None = None) -> np.ndarray:
    """Map uint8 sRGB (H, W, >=3) through OD' = A OD + b; returns uint8 sRGB (H, W, 3)."""
    img = np.ascontiguousarray(img[..., :3])
    if out is None:
        out = np.empty(img.shape, np.uint8)
    _affine_u8(img, np.ascontiguousarray(A, np.float64), np.ascontiguousarray(b, np.float64), OD_LUT, LIN_TO_SRGB8,
               LEVEL_BOUNDS, out)
    return out


def tissue_bg_stats(tiles: np.ndarray, thr: float = 0.15) -> np.ndarray:
    """(2, 13) OD sufficient statistics [count, sum(3), sum of outer products(9)] of tissue (OD-sum > thr) and
    background pixels of uint8 tiles (N, H, W, >=3)."""
    out = np.zeros((2, 13), np.float64)
    _tissue_bg_stats(np.ascontiguousarray(tiles[..., :3]), OD_LUT, float(thr), out)
    return out


def label_stats(tiles: np.ndarray, labels: np.ndarray, n_labels: int) -> np.ndarray:
    """(n_labels, 13) OD sufficient statistics per integer label (labels (N, H, W) in [0, n_labels))."""
    out = np.zeros((n_labels, 13), np.float64)
    _label_stats(np.ascontiguousarray(tiles[..., :3]), np.ascontiguousarray(labels, np.int64), OD_LUT, out)
    return out


def od(x8: np.ndarray) -> np.ndarray:
    """Linear-light OD of uint8 sRGB (float64)."""
    return OD_LUT[x8[..., :3]]


def srgb_to_linear(x8: np.ndarray) -> np.ndarray:
    return SRGB_TO_LIN[x8[..., :3]]


def warmup() -> None:
    """Compile (or load cached) kernels once."""
    t = np.zeros((1, 2, 2, 3), np.uint8)
    apply_affine(t[0], np.eye(3), np.zeros(3))
    tissue_bg_stats(t)
    label_stats(t, np.zeros((1, 2, 2), np.int64), 1)
