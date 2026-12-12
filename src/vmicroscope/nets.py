"""Virtual-microscope networks (torch). Architectures are identical to the training code so the published checkpoints load
unchanged: the anchor operator mu (CondUNet / BandOperator) and the rectified-flow texture generator (VMRNet)."""

from __future__ import annotations

import math

import torch
import torch.nn.functional as F
from torch import nn

EPS = 1.0 / 255


# ---- colour (torch twins of colour.py / kernels.py, used inside the generator path) ---------------------------------------
def to_od(x: torch.Tensor) -> torch.Tensor:
    return -torch.log(x.clamp(EPS, 1.0))


def from_od(o: torch.Tensor) -> torch.Tensor:
    return torch.exp(-o).clamp(0, 1)


def _sqrtm(s: torch.Tensor) -> torch.Tensor:
    w, v = torch.linalg.eigh((s + s.transpose(-1, -2)) / 2)
    return (v * w.clamp_min(1e-12).sqrt()[..., None, :]) @ v.transpose(-1, -2)


def got(x: torch.Tensor, src: torch.Tensor, tgt: torch.Tensor) -> torch.Tensor:
    """Gaussian-OT map per sample. x (B,3,H,W) linear; src, tgt (B,4,3) OD moments."""
    ss, sr = src[:, 1:].double(), tgt[:, 1:].double()
    r = _sqrtm(ss)
    ri = torch.linalg.inv(r)
    a = ri @ _sqrtm(r @ sr @ r) @ ri
    b = tgt[:, 0].double() - (a @ src[:, 0].double()[..., None])[..., 0]
    B, C, H, W = x.shape
    o = to_od(x.float()).reshape(B, 3, -1).double()
    return from_od((a @ o + b[..., None]).float()).reshape(B, C, H, W)


def to_srgb8(x: torch.Tensor):
    x = x.clamp(0, 1)
    y = torch.where(x <= 0.0031308, 12.92 * x, 1.055 * x.pow(1 / 2.4) - 0.055)
    return (y * 255 + 0.5).clamp(0, 255).byte().permute(0, 2, 3, 1).cpu().numpy()


# ---- a-trous bands and coordinate-hash noise ------------------------------------------------------------------------------
B3 = torch.tensor([1.0, 4.0, 6.0, 4.0, 1.0]) / 16.0


def atrous_smooth(x: torch.Tensor, level: int) -> torch.Tensor:
    d = 2 ** level
    k = B3.to(x)
    C = x.shape[1]
    pad = 2 * d
    kh = k.view(1, 1, 1, 5).repeat(C, 1, 1, 1)
    kv = k.view(1, 1, 5, 1).repeat(C, 1, 1, 1)
    x = F.conv2d(F.pad(x, (pad, pad, 0, 0), mode="reflect"), kh, groups=C, dilation=(1, d))
    return F.conv2d(F.pad(x, (0, 0, pad, pad), mode="reflect"), kv, groups=C, dilation=(d, 1))


def atrous_bands(x: torch.Tensor, levels: int) -> list[torch.Tensor]:
    out, a = [], x
    for j in range(levels):
        s = atrous_smooth(a, j)
        out.append(a - s)
        a = s
    return out


def band(x: torch.Tensor, j: int) -> torch.Tensor:
    return atrous_bands(x, j + 1)[j]


def _mix(z: torch.Tensor) -> torch.Tensor:
    z = z & 0x7FFFFFFFFFFFFFFF
    z = (z ^ (z >> 30)) * 0x3F58476D1CE4E5B9 & 0x7FFFFFFFFFFFFFFF
    z = (z ^ (z >> 27)) * 0x14D049BB133111EB & 0x7FFFFFFFFFFFFFFF
    return z ^ (z >> 31)


def _u01(z: torch.Tensor) -> torch.Tensor:
    return ((z >> 11).double() + 0.5) / float(1 << 52)


def hash_noise(slide_id: int, y0: int, x0: int, h: int, w: int, levels: int, device="cpu") -> torch.Tensor:
    """White noise as a function of global pixel coordinates (tiling-independent)."""
    ys = torch.arange(y0, y0 + h, dtype=torch.int64, device=device)[:, None]
    xs = torch.arange(x0, x0 + w, dtype=torch.int64, device=device)[None, :]
    out = torch.empty(levels, 3, h, w, device=device)
    for j in range(levels):
        for c in range(3):
            key = (slide_id * 1_000_003 + j * 97 + c) & 0x7FFFFFFF
            u1 = _u01(_mix(ys * 0x1F123BB5 + xs * 0x5DEECE66D + key * 0x9E3779B9))
            u2 = _u01(_mix(ys * 0x2545F491 + xs * 0x4F6CDD1D + key * 0x632BE59B + 0x1234567))
            out[j, c] = torch.sqrt(-2 * torch.log(u1)) * torch.cos(2 * math.pi * u2)
    return out


# ---- networks --------------------------------------------------------------------------------------------------------------
class FiLMBlock(nn.Module):
    def __init__(self, ch_in: int, ch_out: int, code_dim: int, pad_mode: str = "zeros"):
        super().__init__()
        self.c1 = nn.Conv2d(ch_in, ch_out, 3, padding=1, padding_mode=pad_mode)
        self.c2 = nn.Conv2d(ch_out, ch_out, 3, padding=1, padding_mode=pad_mode)
        self.film = nn.Linear(code_dim, 2 * ch_out)
        self.skip = nn.Conv2d(ch_in, ch_out, 1) if ch_in != ch_out else nn.Identity()

    def forward(self, x: torch.Tensor, code: torch.Tensor) -> torch.Tensor:
        h = F.silu(self.c1(x))
        g, b = self.film(code).chunk(2, -1)
        h = h * (1 + g[..., None, None]) + b[..., None, None]
        return self.skip(x) + self.c2(F.silu(h))


class CondUNet(nn.Module):
    def __init__(self, n_codes: int, code_dim: int = 32, base: int = 32, mult=(1, 2, 4), in_ch: int = 3,
                 out_ch: int = 3, extra_in: int = 0):
        super().__init__()
        self.embed = nn.Embedding(n_codes, code_dim)
        self.extra_in = extra_in
        chs = [base * m for m in mult]
        self.inp = nn.Conv2d(in_ch + extra_in, chs[0], 3, padding=1)
        self.down_blocks, self.downs = nn.ModuleList(), nn.ModuleList()
        for i, c in enumerate(chs):
            self.down_blocks.append(FiLMBlock(chs[i - 1] if i else chs[0], c, code_dim))
            if i < len(chs) - 1:
                self.downs.append(nn.Conv2d(c, c, 3, stride=2, padding=1))
        self.mid = FiLMBlock(chs[-1], chs[-1], code_dim)
        self.up_blocks = nn.ModuleList()
        for i in range(len(chs) - 1, 0, -1):
            self.up_blocks.append(FiLMBlock(chs[i] + chs[i - 1], chs[i - 1], code_dim))
        self.out = nn.Conv2d(chs[0], out_ch, 3, padding=1)
        self.stride = 2 ** (len(chs) - 1)

    def forward(self, x: torch.Tensor, ids: torch.Tensor, extra: torch.Tensor | None = None) -> torch.Tensor:
        code = self.embed(ids)
        h = self.inp(x if extra is None else torch.cat([x, extra], 1))
        skips = []
        for i, blk in enumerate(self.down_blocks):
            h = blk(h, code)
            if i < len(self.downs):
                skips.append(h)
                h = self.downs[i](h)
        h = self.mid(h, code)
        for blk in self.up_blocks:
            h = F.interpolate(h, scale_factor=2, mode="nearest")
            h = blk(torch.cat([h, skips.pop()], 1), code)
        return x + self.out(h)


class BandOperator(nn.Module):
    """Constrained anchor operator: pointwise colour map with low-resolution context + smooth a-trous detail gains."""

    def __init__(self, n_codes: int, extra_in: int = 0, code_dim: int = 32, ctx: int = 48, hidden: int = 64,
                 levels: int = 4, pool: int = 8, gmax: float = 2.0, sep_ctx: bool = False):
        super().__init__()
        self.embed = nn.Embedding(n_codes, code_dim)
        self.extra_in, self.levels, self.pool, self.stride = extra_in, levels, pool, pool
        self.lgmax = math.log(gmax)
        self.sep_ctx = sep_ctx
        self.ctx_in = nn.Conv2d(3 + extra_in, ctx, 3, padding=1, padding_mode="replicate")
        self.ctx_blocks = nn.ModuleList([FiLMBlock(ctx, ctx, code_dim, pad_mode="replicate") for _ in range(2)])
        if sep_ctx:
            self.gctx_in = nn.Conv2d(3 + extra_in, ctx, 3, padding=1, padding_mode="replicate")
            self.gctx_blocks = nn.ModuleList([FiLMBlock(ctx, ctx, code_dim, pad_mode="replicate") for _ in range(2)])
        self.gain = nn.Conv2d(ctx, 3 * levels, 1)
        self.pw = nn.Sequential(nn.Conv2d(3 + ctx, hidden, 1), nn.SiLU(), nn.Conv2d(hidden, hidden, 1), nn.SiLU(),
                                nn.Conv2d(hidden, 3, 1))

    def context(self, x, ids, extra, gain: bool = False):
        inp = x if extra is None else torch.cat([x, extra], 1)
        first, blocks = (self.gctx_in, self.gctx_blocks) if (gain and self.sep_ctx) else (self.ctx_in, self.ctx_blocks)
        h = F.silu(first(F.avg_pool2d(inp, self.pool)))
        code = self.embed(ids)
        for blk in blocks:
            h = blk(h, code)
        return h

    def forward(self, x: torch.Tensor, ids: torch.Tensor, extra: torch.Tensor | None = None) -> torch.Tensor:
        h = self.context(x, ids, extra)
        hu = F.interpolate(h, size=x.shape[-2:], mode="bilinear", align_corners=False)
        y = x + self.pw(torch.cat([x, hu], 1))
        hg = self.context(x, ids, extra, gain=True) if self.sep_ctx else h
        lg = torch.tanh(F.interpolate(self.gain(hg), size=x.shape[-2:], mode="bilinear", align_corners=False)) * self.lgmax
        out = y
        for j, d in enumerate(atrous_bands(y, self.levels)):
            out = out + (torch.exp(lg[:, 3 * j:3 * j + 3]) - 1) * d
        return out


def build_mu(info: dict, n_codes: int) -> nn.Module:
    n_extra = info.get("n_extra", 21 if info.get("slide_stats") else 0)
    if info.get("arch") == "bandop":
        return BandOperator(n_codes=n_codes, extra_in=n_extra, gmax=info.get("gmax", 2.0), sep_ctx=info.get("sep_ctx", False))
    return CondUNet(n_codes=n_codes, extra_in=n_extra)


def t_embed(t: torch.Tensor, dim: int = 64) -> torch.Tensor:
    half = dim // 2
    f = torch.exp(-math.log(1000.0) * torch.arange(half, device=t.device) / half)
    a = t[:, None] * 1000.0 * f[None]
    return torch.cat([a.sin(), a.cos()], 1)


class VMRNet(nn.Module):
    """Rectified-flow texture generator: FiLM U-Net conditioned on the source image, the anchor and a scanner code."""

    def __init__(self, n_codes: int, extra_in: int = 0, base: int = 64, mult=(1, 2, 4, 4), cond_dim: int = 128,
                 blocks: int = 2, cond_ch: int = 3):
        super().__init__()
        self.code = nn.Embedding(n_codes, cond_dim)
        self.tmlp = nn.Sequential(nn.Linear(64, cond_dim), nn.SiLU(), nn.Linear(cond_dim, cond_dim))
        chs = [base * m for m in mult]
        self.inp = nn.Conv2d(3 + cond_ch + extra_in, chs[0], 3, padding=1)
        self.down, self.pool = nn.ModuleList(), nn.ModuleList()
        c_prev, skip_ch = chs[0], []
        for i, c in enumerate(chs):
            lvl = nn.ModuleList()
            for _ in range(blocks):
                lvl.append(FiLMBlock(c_prev, c, cond_dim))
                c_prev = c
            self.down.append(lvl)
            skip_ch.append(c)
            if i < len(chs) - 1:
                self.pool.append(nn.Conv2d(c, c, 3, stride=2, padding=1))
        self.mid = nn.ModuleList([FiLMBlock(c_prev, c_prev, cond_dim) for _ in range(2)])
        self.up = nn.ModuleList()
        for i in range(len(chs) - 1, -1, -1):
            lvl = nn.ModuleList()
            for b in range(blocks):
                lvl.append(FiLMBlock(c_prev + (skip_ch[i] if b == 0 else 0), chs[i], cond_dim))
                c_prev = chs[i]
            self.up.append(lvl)
        self.out = nn.Conv2d(c_prev, 3, 3, padding=1)
        self.stride = 2 ** (len(chs) - 1)

    def forward(self, zt, t, zs, ids, extra=None):
        cond = self.code(ids) + self.tmlp(t_embed(t))
        h = self.inp(torch.cat([zt, zs] + ([extra] if extra is not None else []), 1))
        skips = []
        for i, lvl in enumerate(self.down):
            for blk in lvl:
                h = blk(h, cond)
            skips.append(h)
            if i < len(self.pool):
                h = self.pool[i](h)
        for blk in self.mid:
            h = blk(h, cond)
        for j, lvl in enumerate(self.up):
            if j > 0:
                h = F.interpolate(h, scale_factor=2, mode="nearest")
            h = torch.cat([h, skips.pop()], 1)
            for blk in lvl:
                h = blk(h, cond)
        return self.out(F.silu(h))
