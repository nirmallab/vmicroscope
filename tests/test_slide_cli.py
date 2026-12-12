import json

import numpy as np
import pytest
import tifffile

from vmicroscope import cli
from vmicroscope.slide import Slide, glass_tissue, ordered_map, tissue_tiles


def _srgb8(lin: np.ndarray) -> np.ndarray:
    y = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    return (y * 255 + 0.5).astype(np.uint8)


def _thumb(glass_lin, tissue_lin=(0.25, 0.08, 0.30), fill_cols=40):
    img = np.empty((200, 300, 3), np.float32)
    img[:] = glass_lin
    img[60:140, 80:200] = tissue_lin
    img[:, -fill_cols:] = 1.0  # pure-white unscanned fill
    return _srgb8(img)


def test_grey_glass_is_not_tissue_and_sets_i0():
    glass = np.array([0.85, 0.78, 0.84], np.float32)  # Hamamatsu-like grey glass, OD-sum ~0.6
    tissue, i0 = glass_tissue(_thumb(glass))
    truth = np.zeros((200, 300), bool)
    truth[60:140, 80:200] = True
    assert (tissue == truth).mean() > 0.99
    np.testing.assert_allclose(i0, glass, atol=0.02)


def test_all_tissue_view_falls_back_to_white_i0():
    img = _srgb8(np.full((100, 100, 3), (0.25, 0.08, 0.30), np.float32))
    img[:50] = _srgb8(np.full((50, 100, 3), (0.10, 0.03, 0.15), np.float32))
    np.testing.assert_allclose(glass_tissue(img)[1], 1.0)


def test_ordered_map_keeps_order_with_bounded_window():
    assert list(ordered_map(lambda v: v * v, range(100), threads=4, window=3)) == [v * v for v in range(100)]


@pytest.fixture()
def synthetic_slide(tmp_path):
    """Pyramidal tiled TIFF: grey glass with textured tissue blobs."""
    rng = np.random.default_rng(0)
    H, W = 1536, 2048
    lin = np.empty((H, W, 3), np.float32)
    lin[:] = (0.86, 0.80, 0.85)
    yy, xx = np.mgrid[:H, :W]
    for cy, cx, r in ((500, 600, 300), (1000, 1400, 350)):
        blob = (yy - cy) ** 2 + (xx - cx) ** 2 < r * r
        lin[blob] = np.clip(np.array([0.35, 0.12, 0.40]) * rng.uniform(0.5, 1.5, (blob.sum(), 1)), 0, 1)
    img = _srgb8(lin)
    p = tmp_path / "slide.tif"
    with tifffile.TiffWriter(p, bigtiff=True) as tw:
        tw.write(img, tile=(256, 256), photometric="rgb", subifds=1, resolution=(1e4 / 0.44, 1e4 / 0.44),
                 resolutionunit="CENTIMETER")
        tw.write(img[::4, ::4], tile=(256, 256), photometric="rgb", subfiletype=1)
    return p, img


def test_slide_reader_and_tissue_sampling(synthetic_slide):
    p, img = synthetic_slide
    s = Slide(str(p))
    assert (s.H, s.W) == img.shape[:2] and abs(s.mpp - 0.44) < 1e-6
    assert np.array_equal(s.read(100, 200, 50, 60), img[100:150, 200:260])
    t = tissue_tiles(s, n=10)
    assert len(t) == 10 and (t.astype(int).sum(-1) < 600).mean() > 0.5  # sampled tiles are tissue, not glass


def test_cli_batch_and_colour_render_tiling_invariant(synthetic_slide, tmp_path):
    p, img = synthetic_slide
    tgt = {"tgt_od_moments": [[0.55, 0.85, 0.45], [0.2, 0.25, 0.15], [0.25, 0.35, 0.2], [0.15, 0.2, 0.15]]}
    (tmp_path / "t.json").write_text(json.dumps(tgt))
    cli.main(["batch", "--src", str(p), "--target", str(tmp_path / "t.json"), "--out", str(tmp_path / "m.json"),
              "--tiles", "10", "--threads", "2"])
    m = json.loads((tmp_path / "m.json").read_text())
    assert m["n_src"] == 1 and "src_od_moments" in m
    outs = []
    for tile in (256, 512):
        o = tmp_path / f"out_{tile}.tif"
        cli.main(["render", "--map", str(tmp_path / "m.json"), "--input", str(p), "--output", str(o), "--mode", "colour",
                  "--tile", str(tile), "--threads", "3"])
        outs.append(tifffile.imread(o))
        assert json.loads((tmp_path / f"out_{tile}.tif.json").read_text())["mode"] == "colour"
    assert outs[0].shape == img.shape and np.array_equal(outs[0], outs[1])
    assert not np.array_equal(outs[0], img)
