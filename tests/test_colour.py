import numpy as np
import pytest

from vmicroscope import colour as C
from vmicroscope import kernels as K


def _ref_affine(img, A, b):
    """Exact float64 reference: linear OD -> affine -> exact sRGB encode."""
    o = K.OD_LUT[img]
    y = np.clip(np.exp(-(o @ A.T + b)), 0, 1)
    s = np.where(y <= 0.0031308, 12.92 * y, 1.055 * y ** (1 / 2.4) - 0.055)
    return np.clip(np.floor(s * 255 + 0.5), 0, 255).astype(np.uint8)


def test_affine_kernel_matches_exact_formula():
    rng = np.random.default_rng(0)
    img = rng.integers(0, 256, (200, 300, 3), dtype=np.uint8)
    A = np.array([[1.1, 0.05, -0.02], [0.03, 0.9, 0.04], [-0.01, 0.02, 1.2]])
    b = np.array([0.05, -0.03, 0.02])
    assert np.array_equal(K.apply_affine(img, A, b), _ref_affine(img, A, b))


def test_identity_map_preserves_all_but_the_darkest_values():
    img = np.arange(256, dtype=np.uint8).repeat(3).reshape(16, 16, 3)
    out = K.apply_affine(img, np.eye(3), np.zeros(3))
    keep = img >= 14  # OD is clipped at lin = 1/255 (~ sRGB 13), as in the reference implementation
    assert np.array_equal(out[keep], img[keep])


def test_stats_kernels_match_numpy():
    rng = np.random.default_rng(1)
    tiles = rng.integers(0, 256, (3, 40, 50, 3), dtype=np.uint8)
    o = K.OD_LUT[tiles].reshape(-1, 3)
    t = o.sum(1) > 0.15
    S = K.tissue_bg_stats(tiles)
    for k, sel in ((0, t), (1, ~t)):
        assert S[k, 0] == sel.sum()
        np.testing.assert_allclose(S[k, 1:4], o[sel].sum(0), rtol=1e-12)
        np.testing.assert_allclose(S[k, 4:].reshape(3, 3), o[sel].T @ o[sel], rtol=1e-12)
    lab = rng.integers(0, 4, tiles.shape[:3])
    L = K.label_stats(tiles, lab, 4)
    for k in range(4):
        sel = lab.ravel() == k
        np.testing.assert_allclose(L[k, 1:4], o[sel].sum(0), rtol=1e-12)


def test_od_moments_weighting_and_got_moment_matching():
    rng = np.random.default_rng(2)
    tiles = rng.integers(0, 256, (2, 64, 64, 3), dtype=np.uint8)
    tiles[:, :20] = 250  # glass
    o = K.OD_LUT[tiles].reshape(-1, 3)
    t = o.sum(1) > 0.15
    w = np.where(t, 1.0, min(1.0, 0.1 * t.sum() / (~t).sum()))
    w /= w.sum()
    m = (w[:, None] * o).sum(0)
    np.testing.assert_allclose(C.od_moments(tiles), np.vstack([m, (w[:, None] * (o - m)).T @ (o - m)]), atol=1e-10)
    src = np.vstack([[0.5, 0.8, 0.4], [[0.20, 0.05, 0.02], [0.05, 0.30, 0.04], [0.02, 0.04, 0.10]]])
    tgt = np.vstack([[0.6, 0.9, 0.5], [[0.10, 0.02, 0.01], [0.02, 0.25, 0.03], [0.01, 0.03, 0.15]]])
    A, b = C.got_params(src, tgt)
    np.testing.assert_allclose(A @ src[1:] @ A.T, tgt[1:], atol=1e-10)
    np.testing.assert_allclose(A @ src[0] + b, tgt[0], atol=1e-12)
    np.testing.assert_allclose(A, A.T, atol=1e-10)  # Monge map between Gaussians is symmetric positive definite


def test_mix_moments_equals_pooled_moments():
    rng = np.random.default_rng(3)
    a, b = rng.normal(0.5, 0.2, (1000, 3)), rng.normal(0.9, 0.3, (3000, 3))
    mom = lambda x: np.vstack([x.mean(0), np.cov(x.T, bias=True)])  # noqa: E731
    np.testing.assert_allclose(C.mix_moments([(1000, mom(a)), (3000, mom(b)), (1.0, np.full((4, 3), np.nan))]),
                               mom(np.concatenate([a, b])), atol=1e-12)


def test_fitted_target_keeps_compartment_means_on_the_stain_plane():
    rng = np.random.default_rng(4)
    H, E = np.array([0.65, 0.70, 0.29]), np.array([0.07, 0.99, 0.11])
    c = rng.gamma(2.0, 0.4, (20000, 2))
    pix = c[:, :1] * H + c[:, 1:] * E + rng.normal(0, 0.01, (20000, 3))
    nuc = np.vstack([1.2 * H + 0.3 * E, 0.02 * np.eye(3)])
    non = np.vstack([0.2 * H + 0.8 * E, 0.03 * np.eye(3)])
    fit = C.fitted_compartments({"nuc": nuc, "non": non}, pix)
    np.testing.assert_allclose(fit["nuc"][0], nuc[0], atol=0.03)
    np.testing.assert_allclose(np.trace(fit["non"][1:]), np.trace(non[1:]), rtol=1e-6)  # variance preserved
    T = C.fitted_target(nuc, non, np.vstack([np.full(3, 0.02), 1e-4 * np.eye(3)]), pix, 0.1)
    assert np.isfinite(T).all() and T.shape == (4, 3)


def test_numba_map_matches_torch_got():
    torch = pytest.importorskip("torch")
    from vmicroscope import nets

    rng = np.random.default_rng(5)
    img = rng.integers(0, 256, (128, 128, 3), dtype=np.uint8)
    src = C.od_moments(img[None])
    tgt = src.copy()
    tgt[0] += [0.1, -0.05, 0.08]
    tgt[1:] *= 1.3
    A, b = C.got_params(src, tgt)
    x = torch.from_numpy(K.srgb_to_linear(img)).permute(2, 0, 1)[None]
    ref = nets.to_srgb8(nets.got(x, torch.tensor(src, dtype=torch.float32)[None],
                                 torch.tensor(tgt, dtype=torch.float32)[None]))[0]
    d = np.abs(K.apply_affine(img, A, b).astype(int) - ref.astype(int))
    assert d.max() <= 1 and (d == 0).mean() > 0.99
