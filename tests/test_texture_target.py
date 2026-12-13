import os

import numpy as np
import pytest

torch = pytest.importorskip("torch")
from vmicroscope import weights as Wt  # noqa: E402


def _vm(tex):
    from vmicroscope.render import VirtualMicroscope

    try:
        Wt.weights_dir()
    except SystemExit:
        pytest.skip("weights not available (vmicroscope download-weights)")
    return VirtualMicroscope(device="cpu", tile=64, halo=32, batch=1, texture_target=tex)


def test_texture_target_validated_and_changes_texture_not_colour():
    with pytest.raises(SystemExit):
        _vm("P")  # P was never a training target
    rng = np.random.default_rng(0)
    x8 = np.clip(rng.normal((200, 150, 190), 25, (1, 128, 128, 3)), 0, 255).astype(np.uint8)
    out = {}
    for tex in ("S60", "GT450"):
        vm = _vm(tex)
        src = torch.tensor(np.vstack([[0.4, 0.7, 0.4], 0.05 * np.eye(3)]), dtype=torch.float32)[None]
        q = torch.full((1, 21, 1, 1), 0.5)
        with torch.no_grad():
            out[tex] = vm._run(x8, [(0, 0)], src, q)[0][0].astype(float)
    assert np.abs(out["S60"] - out["GT450"]).mean() > 0.2  # texture differs
    assert np.abs(out["S60"].mean((0, 1)) - out["GT450"].mean((0, 1))).max() < 3  # colour (means) unchanged
