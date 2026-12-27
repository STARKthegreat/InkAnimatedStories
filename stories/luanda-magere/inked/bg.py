"""Painted plain: soft gouache sky, a ground that really recedes, brushed scrub, all out of focus behind the ink."""
import math, functools
import numpy as np, cv2
from ink3d import W, H, bgr
import mh
GROUND = -8.33
def noise(shape, cell, seed, octv=3):
    r = np.random.default_rng(seed); o = np.zeros(shape, np.float32); a = 1.
    for k in range(octv):
        c = max(2, cell >> k); n = r.random((shape[0] // c + 1, shape[1] // c + 1)).astype(np.float32); n[-1] = n[0]; n[:, -1] = n[:, 0]; o += a * cv2.resize(n, shape[::-1], interpolation=cv2.INTER_CUBIC); a *= .55
    o -= o.min(); return o / o.max()

@functools.lru_cache(None)
def dabs(seed, n=5200, size=1024, lo=14, hi=70, asp=.20):
    """Tileable sheet of flat brush dabs; value per dab in 0..1."""
    r = np.random.default_rng(seed); im = np.full((size * 3, size * 3), .5, np.float32)
    im = np.full((size, size), .5, np.float32)
    for i in range(n):
        x, y = r.uniform(0, size, 2); l = r.uniform(lo, hi) * (1.5 - i / n); a = r.normal(0, 12); v = float(r.random())
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                if -hi * 2 < x + ox < size + hi * 2 and -hi * 2 < y + oy < size + hi * 2: cv2.ellipse(im, ((x + ox, y + oy), (l, l * asp), a), v, -1, cv2.LINE_AA)
    return im

@functools.lru_cache(None)
def scrub(i):
    """One dry-brushed bush: value image and alpha."""
    r = np.random.default_rng(900 + i); w, h = 420, 240; a = np.zeros((h, w), np.float32); v = np.zeros((h, w), np.float32)
    for k in range(210):
        t = r.normal(0, .5); an = math.radians(90 + t * 68); l = r.uniform(.45, 1) * h * .82 * (1 - .28 * abs(t)); x0 = w / 2 + r.normal(0, w * .10); y0 = h - 14 + r.uniform(-8, 6); c = r.uniform(-.25, .25); p = [(x0 + math.cos(an) * l * s + c * l * s * s, y0 - math.sin(an) * l * s) for s in np.linspace(0, 1, 8)]
        val = float(r.uniform(.15, 1)); th = r.uniform(3, 9)
        for j in range(7): q0, q1 = tuple(int(z * 8) for z in p[j]), tuple(int(z * 8) for z in p[j + 1]); tt = max(1, int(th * (1 - j / 7.5))); cv2.line(a, q0, q1, 1., tt, cv2.LINE_AA, 3); cv2.line(v, q0, q1, val, tt, cv2.LINE_AA, 3)
    return v, np.clip(a, 0, 1)

GOLDEN = dict(sky=[(-.02, "#f7b07a"), (.05, "#f3a177"), (.16, "#e79a8c"), (.34, "#b893b8"), (.60, "#7f95c6"), (1.0, "#5b82b8")], ridge="#a98bb4", ridge2="#c48f9a", far="#f0a04c", mid="#c8672f", near="#6f3a34", shade="#2f3a63", bush="#28406e", bushl="#6a6f8f", tree="#4a4a7c", sun="#ffe2a8")
DUSK = dict(sky=[(-.02, "#f58e5e"), (.06, "#ee7d5c"), (.20, "#e88868"), (.45, "#ec9573"), (.8, "#e88a70"), (1.0, "#d97e74")], ridge="#c77872", ridge2="#d98873", far="#f2a558", mid="#c96b3c", near="#5e3440", shade="#2b2f55", bush="#2b3560", bushl="#74617f", tree="#6d4a63", sun="#ffd79a")

class Plain:
    def __init__(s, pal=GOLDEN, seed=1, shade=None, sun_az=None, trees=9):
        s.pal, s.seed, s.shade, s.az = pal, seed, shade, sun_az; r = np.random.default_rng(seed); s.b = []
        for i in range(520):
            z = r.uniform(-230, 120); x = r.uniform(-90, 90); s.b.append((x, z, r.uniform(1.3, 3.0) * (1 + .5 * (abs(x) > 20)), int(r.integers(0, 14)), r.random(), r.random() < .5))
        s.tr = [(r.uniform(-420, 420), r.uniform(-1100, -520), r.uniform(34, 58), int(r.integers(0, 99))) for _ in range(trees)]
        s.n1, s.n2 = dabs(seed), dabs(seed + 7, 2600, 1024, 40, 190, .26); s.cl = noise((512, 1024), 128, seed + 3, 4); s.ridge = noise((1, 2048), 256, seed + 5, 5)[0]
    def render(s, cam, focus=26., blur=1.0, t=0.):
        p = {k: np.array(bgr(v), np.float32) for k, v in s.pal.items() if isinstance(v, str)}; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dx, dy = (xx + .5 - W / 2 - cam.shift[0]) / cam.f, -(yy + .5 - H / 2 - cam.shift[1]) / cam.f; R = cam.R.astype(np.float32); D = dx[..., None] * R[0] + dy[..., None] * R[1] + R[2]
        el = np.arctan2(D[..., 1], np.hypot(D[..., 0], D[..., 2])); az = np.arctan2(D[..., 0], -D[..., 2])
        e = [a for a, _ in s.pal["sky"]]; c = np.array([bgr(q) for _, q in s.pal["sky"]], np.float32); im = np.stack([np.interp(el, e, c[:, k]) for k in range(3)], -1).astype(np.float32)
        u, v = ((az / 1.4 + t * .004) * 1024) % 1024, (el * 900) % 512; cl = cv2.remap(s.cl, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); cl2 = cv2.remap(s.n2, (u * 1.0).astype(np.float32) % 1024, (el * 2600 % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); k = np.clip((cl - .52) * 2.6, 0, 1) * np.clip(1.2 - el * 1.1, 0, 1); warm = np.array(bgr(s.pal["sky"][0][1]), np.float32) * .55 + 255 * .42; im = im * (1 - .30 * k[..., None]) + warm * .30 * k[..., None]; im += ((cl2 - .5) * 7)[..., None]
        if s.az is not None: d2 = np.hypot(az - s.az[0], el - s.az[1]); g = np.exp(-(d2 / .30) ** 2)[..., None] * .55; im = im * (1 - g) + p["sun"] * g; m = np.clip((.062 - d2) / .004, 0, 1)[..., None]; im = im * (1 - m) + (p["sun"] * .5 + 127) * m
        for col, hgt, off in ((p["ridge2"], .060, 0), (p["ridge"], .040, 700)):
            rh = np.interp(((az / 2.2) * 2048 + off) % 2048, np.arange(2048), s.ridge) * hgt + .008; m = np.clip((rh - el) / .0022, 0, 1)[..., None]; im = im * (1 - m) + (col + (cl2 - .5)[..., None] * 12) * m
        # ground
        g = D[..., 1] < -1e-4; T = np.where(g, (GROUND - cam.pos[1]) / np.minimum(D[..., 1], -1e-4), 1e5); T = np.minimum(T, 6000); X_, Z_ = cam.pos[0] + D[..., 0] * T, cam.pos[2] + D[..., 2] * T; dist = T * np.hypot(D[..., 0], D[..., 2]).clip(1e-3)
        def tex(n, scale): return cv2.remap(n, ((X_ * scale) % 1024).astype(np.float32), ((Z_ * scale * .8) % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        f1, f2 = np.clip(1.15 - dist / 60, 0, 1), np.clip(1.2 - dist / 220, 0, 1); n = (tex(s.n1, 30.) - .5) * .5 * f1 + (tex(s.n2, 13.) - .5) * .55 * f2 + (tex(s.n2, 2.2) - .5) * .6 * np.clip(1.2 - dist / 900, .15, 1); q = np.clip(np.log(np.maximum(dist, 1) / 14) / math.log(500 / 14), 0, 1) + n * .22
        gc = np.stack([np.interp(q, [0, .38, .72, 1], [p["near"][k], p["mid"][k], p["far"][k], p["far"][k] * .6 + bgr(s.pal["sky"][0][1])[k] * .4]) for k in range(3)], -1); sh = np.clip((tex(s.n2, 3.1) * .55 + tex(s.n1, 9.) * .45 - .56) * 5, 0, 1) * np.clip(1.25 - dist / 130, 0, 1) * .62
        if s.shade: sh = np.maximum(sh, np.clip((s.shade(X_, Z_) + n * 6) / 3, 0, 1) * .80)
        gc = gc * (1 - sh[..., None]) + (p["shade"] + (n * 60)[..., None]) * sh[..., None]; m = np.clip(-D[..., 1] / .0016, 0, 1)[..., None]; im = im * (1 - m) + gc * m
        im = np.clip(im, 0, 255).astype(np.float32)
        def coc(d): return blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6
        # soft ground and sky: blur grows away from the focus distance
        big = cv2.GaussianBlur(im, (0, 0), max(.6, coc(1e4))); near = cv2.GaussianBlur(im, (0, 0), max(.6, coc(9.))); w = np.clip(np.abs(1 / np.maximum(dist, 4) - 1 / focus) * focus * 1.6, 0, 1); w = np.where(g, w, 1)[..., None]; im = im * (1 - w) + np.where((dist > focus)[..., None] | ~g[..., None], big, near) * w
        # far acacias, then scrub from back to front
        for x, z, h, sd in sorted(s.tr, key=lambda q: q[1]):
            c0 = cam.proj(np.array([[x, GROUND, z]]))[0]
            if c0[2] < 60 or not -300 < c0[0] < W + 300: continue
            k = cam.f / c0[2]; r = np.random.default_rng(sd); mk = np.zeros((H, W), np.float32); hh = h * k
            for lx, ly, lw in ((0, .95, 1.), (-.55, .80, .6), (.62, .84, .62), (.2, 1.06, .55)):
                for j in range(34): q = r.normal(0, .42) * lw; cv2.ellipse(mk, ((float(c0[0] + (lx + q * 1.35) * hh), float(c0[1] - hh * (ly + .09 * (1 - min(1, abs(q) * 1.4)) * r.uniform(-.2, 1)))), (float(hh * r.uniform(.14, .34)), float(hh * r.uniform(.05, .10))), float(r.normal(0, 14))), 1., -1, cv2.LINE_AA)
            for a_ in (-.52, -.12, .28, .60):
                pp = [(c0[0] + hh * (.05 * math.sin(3 * f) + a_ * f ** 1.9), c0[1] - hh * .90 * f) for f in np.linspace(0, 1, 9)]
                for j in range(8): cv2.line(mk, tuple(int(v) for v in pp[j]), tuple(int(v) for v in pp[j + 1]), 1., max(1, int(hh * .055 * (1 - j / 11))), cv2.LINE_AA)
            mk = cv2.GaussianBlur(mk, (0, 0), max(.7, coc(c0[2]) * .55))[..., None]; im = im * (1 - mk * .85) + p["tree"] * mk * .85
        for x, z, sz, i, tone, fl in sorted(s.b, key=lambda q: np.dot(np.array([q[0], 0, q[1]]) - cam.pos, cam.R[2]), reverse=True):
            c0 = cam.proj(np.array([[x, GROUND, z]]))[0]
            if c0[2] < 5 or c0[2] > 260: continue
            k = cam.f / c0[2]; wpx = sz * 1.9 * k; hpx = wpx * 240 / 420
            if wpx < 5 or c0[0] < -wpx or c0[0] > W + wpx or c0[1] - hpx > H or wpx > 2200: continue
            v, a = scrub(i); v, a = (v[:, ::-1], a[:, ::-1]) if fl else (v, a); b = max(.5, coc(c0[2])); pad = int(b * 3) + 2; ww, hh = max(3, int(wpx)), max(3, int(hpx)); v2, a2 = cv2.resize(v, (ww, hh), interpolation=cv2.INTER_AREA), cv2.resize(a, (ww, hh), interpolation=cv2.INTER_AREA)
            v2, a2 = cv2.copyMakeBorder(v2 * a2, pad, pad, pad, pad, cv2.BORDER_CONSTANT), cv2.copyMakeBorder(a2, pad, pad, pad, pad, cv2.BORDER_CONSTANT); v2, a2 = cv2.GaussianBlur(v2, (0, 0), b), cv2.GaussianBlur(a2, (0, 0), b); v2 = v2 / np.maximum(a2, 1e-3)
            x0, y0 = int(c0[0] - ww / 2) - pad, int(c0[1] - hh) - pad + int(.08 * hh); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + a2.shape[1]), min(H, y0 + a2.shape[0])
            if X1 <= X0 or Y1 <= Y0: continue
            v3, a3 = v2[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None], a2[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]; hz = np.clip(c0[2] / 240, 0, .75); warm = tone < .30; ca, cb = (p["mid"] * .75, p["far"]) if warm else (p["bush"], p["bushl"]); col = ca * (1 - v3 * .8) + cb * v3 * .8; col = col * (1 - hz) + p["mid"] * hz; R_ = im[Y0:Y1, X0:X1]; R_[:] = R_ * (1 - a3 * .92) + col * a3 * .92
        return np.clip(im, 0, 255) / 255

def over(b, layer, blur=0):
    if blur: layer = cv2.GaussianBlur(layer, (0, 0), blur)
    return b * (1 - layer[..., 3:]) + layer[..., :3]

def contact(b, cam, pts, r=1.5, dark=.55, col="#1b1c3a", stretch=(1.0, 0), blur=6):
    """Soft cast shadow on the ground: world-space ellipses under the feet, stretched along `stretch` (x, z)."""
    m = np.zeros((H, W), np.float32); th = np.linspace(0, 2 * np.pi, 28)
    for (x, z, rr) in pts:
        P = np.c_[x + rr * r * np.cos(th) + np.where(np.cos(th) > 0, stretch[0], 0) * np.cos(th), np.full(28, GROUND), z + rr * r * .8 * np.sin(th) + stretch[1] * np.cos(th)]; q = cam.proj(P)
        if q[:, 2].min() < 2: continue
        cv2.fillPoly(m, [np.round(q[:, :2] * 16).astype(np.int32)], 1., cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m, (0, 0), blur)[..., None] * dark; return b * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
