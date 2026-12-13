import numpy as np
import pytest

from vmicroscope import maps

models = pytest.importorskip("cellpose.models")


def _synthetic_he(seed: int = 0) -> np.ndarray:
    """Pink stroma with dark purple discs of nuclear size at ~0.44 um/px."""
    rng = np.random.default_rng(seed)
    im = np.full((224, 224, 3), (225, 180, 205), np.int64)
    yy, xx = np.mgrid[:224, :224]
    for _ in range(25):
        cy, cx = rng.integers(15, 209, 2)
        r = rng.integers(6, 9)
        im[(yy - cy) ** 2 + (xx - cx) ** 2 < r * r] = (70, 50, 130)
    return np.clip(im + rng.integers(-8, 9, im.shape), 0, 255).astype(np.uint8)


def test_compartment_labels_finds_dark_nuclei():
    """Regression: Cellpose's `invert=True` found no nuclei (cellpose 3.0.9 + numpy 2), leaving the target's nuclear
    compartment empty."""
    model = models.Cellpose(gpu=False, model_type="nuclei")
    lab = maps.compartment_labels(_synthetic_he()[None], model)
    nuclear_share = (lab == maps.LAB_NUC).mean()
    assert nuclear_share > 0.03, f"nuclear share {nuclear_share:.4f}: nuclei not detected"
    assert (lab == maps.LAB_NON).mean() > 0.3
