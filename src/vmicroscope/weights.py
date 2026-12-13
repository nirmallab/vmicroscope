"""Locating, downloading and loading the virtual-microscope weights (kept outside the package).

Directory resolution: --weights-dir, else $VMICROSCOPE_WEIGHTS, else ~/.cache/vmicroscope/weights. Expected files:
  r2_cons_got.pt        rectified-flow texture generator (+ per-scanner anchor statistics)
  step1_mu_v5_loP.pt    anchor operator mu (finest band)
`vmicroscope download-weights` fetches them from the GitHub release and verifies their SHA-256.
"""

from __future__ import annotations

import hashlib
import os
import urllib.request
from pathlib import Path

GENERATOR = "r2_cons_got.pt"
ANCHOR_MU = "step1_mu_v5_loP.pt"
SHA256 = {GENERATOR: "020f97ae99e04e5966ead7183f8698e4e78c34f67ef5012641f2d48d412b9307",
          ANCHOR_MU: "24a0a36dd5d7dbafd4884890b3d6b82e00805953ecefcee155dfa2bade4bcabe"}
RELEASE_URL = "https://github.com/nirmallab/vmicroscope/releases/download/weights-v0.8.0"
DEFAULT_DIR = Path.home() / ".cache" / "vmicroscope" / "weights"
SCANNERS = ["GT450", "P", "S210", "S360", "S60", "SQ"]  # PLISM scanner codes, in the networks' embedding order
COLOUR_PROFILE = "S60"  # colour anchor (fixed); the texture target is selectable (--texture-target)
TEXTURE_DEFAULT = "S210"  # R16.44: sharpest target that passes the biology gate (nucleus F1/count/area/OD)
RS = 8.0


def weights_dir(arg: str = "") -> Path:
    d = arg or os.environ.get("VMICROSCOPE_WEIGHTS", "") or str(DEFAULT_DIR)
    p = Path(d).expanduser()
    missing = [f for f in (GENERATOR, ANCHOR_MU) if not (p / f).exists()]
    if missing:
        raise SystemExit(f"{p}: missing {', '.join(missing)} - run `vmicroscope download-weights` (or pass --weights-dir "
                         "/ set VMICROSCOPE_WEIGHTS)")
    return p


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(dest: str = "", url: str = RELEASE_URL) -> Path:
    """Download both weight files (skipping verified ones) and check their SHA-256."""
    d = Path(dest or os.environ.get("VMICROSCOPE_WEIGHTS", "") or DEFAULT_DIR).expanduser()
    d.mkdir(parents=True, exist_ok=True)
    for f, h in SHA256.items():
        p = d / f
        if p.exists() and sha256(p) == h:
            print(f"  {f}: present, sha256 OK")
            continue
        tmp = p.with_suffix(".part")
        print(f"  downloading {url}/{f}", flush=True)
        urllib.request.urlretrieve(f"{url}/{f}", tmp)
        if sha256(tmp) != h:
            tmp.unlink()
            raise SystemExit(f"{f}: SHA-256 mismatch after download")
        os.replace(tmp, p)
        print(f"  {f}: sha256 OK")
    return d


def load(d: Path, device: str):
    """(generator, mu, generator anchor statistics (n, 4, 3), info) on device."""
    import torch

    from .nets import VMRNet, build_mu

    gk = torch.load(d / GENERATOR, map_location=device)
    if gk["info"].get("anchor", "reinhard") != "got":
        raise SystemExit(f"{GENERATOR}: expected a GOT-anchored generator")
    n_codes = gk["ema"]["code.weight"].shape[0]
    net = VMRNet(n_codes=n_codes, extra_in=0, cond_ch=6).to(device).eval()
    net.load_state_dict(gk["ema"])
    mk = torch.load(d / ANCHOR_MU, map_location=device)
    mu = build_mu(mk["info"], n_codes).to(device).eval()
    mu.load_state_dict(mk["model"])
    trained = sorted(set(gk["info"].get("train", [])) & set(mk["info"].get("train", [])))
    return net, mu, gk["stats"].to(device), {"generator": str(d / GENERATOR), "anchor_mu": str(d / ANCHOR_MU),
                                             "texture_targets": trained}
