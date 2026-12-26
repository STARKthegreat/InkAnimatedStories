"""Stroke-based painter: repaints an underpainting with individual bristle dabs, coarse to fine.
Each dab takes its colour from the blurred underpainting, follows the shapes (across the local gradient), and is
jittered a little in hue and value; finer passes only touch places the coarse ones got wrong. That is what gives
the sets a hand-painted surface instead of a texture filter over flat shapes."""
import math
import numpy as np
from PIL import Image, ImageFilter

_st = {}
def stamps(length, rng_seed=1, n_ang=20, variants=3):
    """Bristle masks: a tapered dab with streaks along its length, at n_ang angles."""
    key = (length, n_ang, variants)
    if key in _st: return _st[key]
    rng = np.random.default_rng(rng_seed + length); out = []
    L, Wd = length, max(3, length * 0.36)
    R = int(L * 0.62) + 2; yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    for v in range(variants):
        streak = np.convolve(rng.uniform(0.35, 1.0, 64), np.ones(3) / 3, mode="same").astype(np.float32); row = []
        for a in range(n_ang):
            t = math.pi * a / n_ang; u = xx * math.cos(t) + yy * math.sin(t); w = -xx * math.sin(t) + yy * math.cos(t)
            w = w + 0.10 * Wd * np.sin(u / L * 3 + v)
            m = np.clip((1 - np.abs(u) / (L * 0.5)) * 5, 0, 1) * np.clip((1 - np.abs(w) / (Wd * 0.5)) * 2.5, 0, 1)
            m *= streak[np.clip(((w / Wd + 0.5) * 63), 0, 63).astype(int)]
            row.append((m * 0.92).astype(np.float32)[..., None])
        out.append(row)
    _st[key] = (out, R); return _st[key]

def repaint(img, sizes=(64, 30, 15, 8), seed=0, jitter=7.0, thresh=(0, 26, 30, 36), flow=0.0, keep=0.0):
    """RGBA in, RGBA out. flow: how strongly strokes stay horizontal (skies, water). keep: how much of the
    underpainting's own detail to leave showing."""
    rng = np.random.default_rng(seed)
    src = np.asarray(img).astype(np.float32); H, W = src.shape[:2]; al = src[..., 3:] / 255
    # bleed colour outward under transparent areas so edge dabs don't pick up black
    f = 8; small = Image.fromarray(src.astype(np.uint8), "RGBA").resize((W // f, H // f), Image.BOX); s = np.asarray(small).astype(np.float32)
    num, den = s[..., :3] * s[..., 3:] / 255, s[..., 3:] / 255
    for r in (2, 6, 18, 60):
        g = lambda z: np.stack([np.asarray(Image.fromarray(np.clip(z[..., i], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) for i in range(z.shape[2])], 2)
        n2, d2 = g(num), g(den * 255) / 255; fill = n2 / np.maximum(d2, 1e-4); hole = np.clip(1 - den * 3, 0, 1) * (d2 > 1e-3)
        num = num * (1 - hole) + fill * hole; den = np.maximum(den, hole)
    bg = np.asarray(Image.fromarray(np.clip(num / np.maximum(den, 1e-3), 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    ref = src[..., :3] * al + bg * (1 - al); refi = Image.fromarray(ref.astype(np.uint8))
    cv = np.asarray(refi.filter(ImageFilter.GaussianBlur(sizes[0] * 0.6))).astype(np.float32).copy()
    near = np.asarray(img.getchannel("A").filter(ImageFilter.MaxFilter(9))) > 8
    for k, sz in enumerate(sizes):
        g = np.asarray(refi.filter(ImageFilter.GaussianBlur(max(0.8, sz * 0.16)))).astype(np.float32)
        lum = np.asarray(refi.convert("L").filter(ImageFilter.GaussianBlur(max(1.5, sz * 0.3)))).astype(np.float32)
        gy, gx = np.gradient(lum); st, R = stamps(sz)
        step = sz * (0.30 if k == 0 else 0.34); ys = np.arange(0, H, step); xs = np.arange(0, W, step)
        X, Y = np.meshgrid(xs, ys); X = (X + rng.uniform(-.5, .5, X.shape) * step * 1.4).ravel(); Y = (Y + rng.uniform(-.5, .5, Y.shape) * step * 1.4).ravel()
        xi, yi = np.clip(X, 0, W - 1).astype(int), np.clip(Y, 0, H - 1).astype(int)
        ok = near[yi, xi]
        if thresh[k]:
            err = np.asarray(Image.fromarray(np.clip(np.abs(g - cv).sum(2), 0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(max(1, sz * 0.25))))
            ok &= err[yi, xi] > thresh[k]
        xi, yi = xi[ok], yi[ok]; o = rng.permutation(len(xi)); xi, yi = xi[o], yi[o]
        ang = np.arctan2(gy[yi, xi], gx[yi, xi]) + np.pi / 2; mag = np.hypot(gy[yi, xi], gx[yi, xi])
        weak = np.clip(1 - mag / 1.2, 0, 1); base = rng.normal(0, 0.35 + 0.5 * (1 - flow), len(xi))
        ang = np.where(rng.random(len(xi)) < np.maximum(weak, flow * 0.6), base, ang + rng.normal(0, 0.18, len(xi)))
        ai = np.round((ang % np.pi) / np.pi * 20).astype(int) % 20; vi = rng.integers(0, 3, len(xi))
        jt = rng.normal(0, 1, (len(xi), 1)) * jitter * (1.0 if k < 2 else 0.7) + rng.normal(0, 1, (len(xi), 3)) * jitter * 0.35
        cols = np.clip(g[yi, xi] + jt, 0, 255).astype(np.float32)
        for x, y, a, v, c in zip(xi, yi, ai, vi, cols):
            x0, x1, y0, y1 = x - R, x + R + 1, y - R, y + R + 1
            m = st[v][a]; cx0, cy0 = max(0, -x0), max(0, -y0); m = m[cy0:m.shape[0] - max(0, y1 - H), cx0:m.shape[1] - max(0, x1 - W)]
            r = cv[max(0, y0):y1, max(0, x0):x1]; r += (c - r) * m
    if keep: cv = cv * (1 - keep) + ref * keep
    # ragged painted silhouette: wobble the alpha edge by the bristle scale
    a = al[..., 0]
    if a.min() < 0.99:
        n = np.asarray(Image.fromarray((rng.random((H // 5, W // 9)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255 - 0.5
        soft = np.asarray(img.getchannel("A").filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) / 255
        a = np.clip((soft + n * 0.55 * (4 * soft * (1 - soft)) - 0.5) * 2.4 + 0.5, 0, 1)
    return Image.fromarray(np.dstack([np.clip(cv, 0, 255), a * 255]).astype(np.uint8), "RGBA")

def fbm(shape, seed, base=(5, 3), octaves=5, gain=0.55):
    """Fractal noise in 0..1; base = cells across (x, y) of the coarsest octave."""
    rng = np.random.default_rng(seed); H, W = shape; out = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        nx, ny = base[0] * 2 ** o + 3, base[1] * 2 ** o + 3
        out += amp * np.asarray(Image.fromarray(rng.random((ny, nx)).astype(np.float32)).resize((W, H), Image.BICUBIC)); tot += amp; amp *= gain
    out /= tot; return (out - out.min()) / (out.max() - out.min())
