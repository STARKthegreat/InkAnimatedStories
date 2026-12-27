"""Painted plain: soft gouache sky, a ground that really recedes, brushed scrub, all out of focus behind the ink."""
import math, functools
import numpy as np, cv2
from .ink3d import W, H, bgr, raster, _interp
from . import mh
GROUND = -8.33
BG = None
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

NIGHT = dict(sky=[(-.02, "#4a5c9c"), (.05, "#3f4f8e"), (.18, "#2d3a72"), (.45, "#1c2551"), (1.0, "#0e1330")], ridge="#26315f", ridge2="#303d72", far="#3a4a80", mid="#2a3765", near="#161d3e", shade="#0b0f22", bush="#0f1631", bushl="#33457c", tree="#141b3a", sun="#fff3cf")
VILLAGE = dict(sky=[(-.02, "#ffd9a0"), (.05, "#f9c48f"), (.16, "#e9b39c"), (.34, "#b9afc8"), (.60, "#86a6d0"), (1.0, "#6a94c6")], ridge="#b79bb6", ridge2="#cfa39f", far="#f0a75c", mid="#cf7238", near="#8a4430", shade="#3c3a66", bush="#3c5a55", bushl="#8a9a62", tree="#4c5a5e", sun="#ffe7b0")
DAWN = dict(sky=[(-.02, "#ffd3b0"), (.05, "#fbbfa6"), (.15, "#e3a9b4"), (.32, "#b0a3cc"), (.58, "#8199cc"), (1.0, "#5f7fb8")], ridge="#8f8bb8", ridge2="#b196b4", far="#c99a78", mid="#8a6656", near="#4a3a4c", shade="#26304f", bush="#26405a", bushl="#6f86a0", tree="#3f4a78", sun="#ffe9c0")
RAID = dict(GOLDEN, sky=[(-.02, "#ffc27a"), (.06, "#f7a768"), (.20, "#ee9268"), (.45, "#d98a86"), (.8, "#a583a8"), (1.0, "#8a7bb0")])
STONEDAY = dict(DUSK, sky=[(-.02, "#e9927a"), (.06, "#d9807a"), (.20, "#b87488"), (.45, "#8d6b96"), (.8, "#655c93"), (1.0, "#4b4d85")], far="#d98a5a", mid="#a4553f", near="#4a2c3e")

class Plain:
    def __init__(s, pal=GOLDEN, seed=1, shade=None, sun_az=None, trees=9, moon=None, stars=False, water=None, bushes=520, keep=None, ridge=1., huts=None):
        s.pal, s.seed, s.shade, s.az = pal, seed, shade, sun_az; r = np.random.default_rng(seed); s.b = []; s.moon, s.stars, s.water, s.rk = moon, stars, water, ridge
        for i in range(bushes):
            z = r.uniform(-230, 120); x = r.uniform(-90, 90); q = (x, z, r.uniform(1.3, 3.0) * (1 + .5 * (abs(x) > 20)), int(r.integers(0, 14)), r.random(), r.random() < .5)
            if keep is None or keep(x, z): s.b.append(q)
        s.tr = [(r.uniform(-420, 420), r.uniform(-1100, -520), r.uniform(34, 58), int(r.integers(0, 99))) for _ in range(trees)]
        s.n1, s.n2 = dabs(seed), dabs(seed + 7, 2600, 1024, 40, 190, .26); s.cl = noise((512, 1024), 128, seed + 3, 4); s.ridge = noise((1, 2048), 256, seed + 5, 5)[0]; s.huts = huts or []
    def render(s, cam, focus=26., blur=1.0, t=0., turn=0.):
        """turn: swings the whole landscape (sky, far trees) round, so any shot can face any way."""
        p = {k: np.array(bgr(v), np.float32) for k, v in s.pal.items() if isinstance(v, str)}; h2, w2 = H // 2, W // 2; yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32); yy, xx = yy * 2 + 1, xx * 2 + 1
        dx, dy = (xx - W / 2 - cam.shift[0]) / cam.f, -(yy - H / 2 - cam.shift[1]) / cam.f; R = cam.R.astype(np.float32); D = dx[..., None] * R[0] + dy[..., None] * R[1] + R[2]
        el = np.arctan2(D[..., 1], np.hypot(D[..., 0], D[..., 2])); az = np.arctan2(D[..., 0], -D[..., 2]) + turn; az = (az + np.pi) % (2 * np.pi) - np.pi
        im = s._sky(el, az, p, t)
        for col, hgt, off in ((p["ridge2"], .060, 0), (p["ridge"], .040, 700)):
            rh = np.interp(((az / 2.2) * 2048 + off) % 2048, np.arange(2048), s.ridge) * hgt * s.rk + .008; m = np.clip((rh - el) / .0030, 0, 1)[..., None]; im = im * (1 - m) + (col + (s._c2 - .5)[..., None] * 12) * m
        # ground
        g = D[..., 1] < -1e-4; T = np.where(g, (GROUND - cam.pos[1]) / np.minimum(D[..., 1], -1e-4), 1e5); T = np.minimum(T, 6000); X_, Z_ = (cam.pos[0] + D[..., 0] * T).astype(np.float32), (cam.pos[2] + D[..., 2] * T).astype(np.float32); dist = T * np.hypot(D[..., 0], D[..., 2]).clip(1e-3); dist = np.maximum(dist, .7 * T)
        def tex(n, scale, ox=0): return cv2.remap(n, ((X_ * scale + ox) % 1024).astype(np.float32), ((Z_ * scale * .8) % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        f1, f2 = np.clip(1.15 - dist / 60, 0, 1), np.clip(1.2 - dist / 220, 0, 1); n = (tex(s.n1, 30.) - .5) * .5 * f1 + (tex(s.n2, 13.) - .5) * .55 * f2 + (tex(s.n2, 2.2) - .5) * .6 * np.clip(1.2 - dist / 900, .15, 1); q = np.clip(np.log(np.maximum(dist, 1) / 14) / math.log(500 / 14), 0, 1) + n * .22
        gc = np.stack([np.interp(q, [0, .38, .72, 1], [p["near"][k], p["mid"][k], p["far"][k], p["far"][k] * .6 + bgr(s.pal["sky"][0][1])[k] * .4]) for k in range(3)], -1); sh = np.clip((tex(s.n2, 3.1) * .55 + tex(s.n1, 9.) * .45 - .56) * 5, 0, 1) * np.clip(1.25 - dist / 130, 0, 1) * .62
        if s.shade: sh = np.maximum(sh, np.clip((s.shade(X_, Z_) + n * 6) / 3, 0, 1) * .80)
        gc = gc * (1 - sh[..., None]) + (p["shade"] + (n * 60)[..., None]) * sh[..., None]
        if s.water:                                              # river: sky lying down, broken by drifting strokes
            w = s.water(X_, Z_) + (tex(s.n1, 9.) - .5) * 3.; m = np.clip(w / .8, 0, 1)[..., None]; e2 = -el * .9 + .03; sky = s._sky(e2, az, p, t)
            st = cv2.remap(s.n2, ((X_ * 5 + t * 16) % 1024).astype(np.float32), ((Z_ * 26) % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); st = np.clip((st - .60) * 5, 0, 1) * np.clip(1.3 - dist / 420, .25, 1); wc = sky * .80 + p["shade"] * .20; wc = wc * (1 - .55 * st[..., None]) + (p["shade"] * .55 + sky * .45) * (.55 * st[..., None])
            gl = cv2.remap(s.n2, ((X_ * 4 - t * 22 + 300) % 1024).astype(np.float32), ((Z_ * 34 + 77) % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); gl = np.clip((gl - .80) * 9, 0, 1)[..., None] * .6; wc = wc * (1 - gl) + (p["sun"] * .8 + 40) * gl; bank = np.exp(-(w / 2.2) ** 2)[..., None]; gc = gc * (1 - .55 * bank) + p["shade"] * .55 * bank; gc = gc * (1 - m) + wc * m
        m = np.clip(-D[..., 1] / .0024, 0, 1)[..., None]; im = np.clip(im * (1 - m) + gc * m, 0, 255).astype(np.float32)
        def coc(d): return blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6
        # soft ground and sky: blur grows away from the focus distance
        big = cv2.GaussianBlur(im, (0, 0), max(.4, coc(1e4) / 2)); near = cv2.GaussianBlur(im, (0, 0), max(.4, coc(9.) / 2)); w = np.clip(np.abs(1 / np.maximum(dist, 4) - 1 / focus) * focus * 1.6, 0, 1); w = np.where(g, w, 1)[..., None]; im = im * (1 - w) + np.where((dist > focus)[..., None] | ~g[..., None], big, near) * w; im = cv2.resize(im.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        # far acacias, then scrub from back to front
        ct, st_ = math.cos(turn), math.sin(turn)
        for x, z, h, sd in sorted(s.tr, key=lambda q: q[1]):
            x, z = x * ct + z * st_ * 1., -x * st_ + z * ct; c0 = cam.proj(np.array([[x, GROUND, z]]))[0]
            if c0[2] < 60 or not -300 < c0[0] < W + 300: continue
            k = cam.f / c0[2]; hh = h * k; acacia(im, c0, hh, sd, p["tree"], max(.7, coc(c0[2]) * .55), .85)
        if s.huts: im = np.clip(paint3d(im / 255, cam, s.huts, p, coc), 0, 1) * 255
        zs = np.array([[q[0], GROUND, q[1]] for q in s.b]) if s.b else np.zeros((0, 3)); pr = cam.proj(zs) if len(zs) else zs
        for i in np.argsort(-pr[:, 2]) if len(zs) else []:
            x, z, sz, i_, tone, fl = s.b[i]; c0 = pr[i]
            if c0[2] < 5 or c0[2] > 260: continue
            k = cam.f / c0[2]; wpx = sz * 1.9 * k; hpx = wpx * 240 / 420
            if wpx < 5 or c0[0] < -wpx or c0[0] > W + wpx or c0[1] - hpx > H or wpx > 2200: continue
            hz = np.clip(c0[2] / 240, 0, .75); warm = tone < .30; ca, cb = (p["mid"] * .75, p["far"]) if warm else (p["bush"], p["bushl"]); bush(im, c0, wpx, hpx, i_, fl, max(.5, coc(c0[2])), ca * (1 - hz) + p["mid"] * hz, cb * (1 - hz) + p["mid"] * hz)
        return np.clip(im, 0, 255) / 255
    def _sky(s, el, az, p, t):
        e = [a for a, _ in s.pal["sky"]]; c = np.array([bgr(q) for _, q in s.pal["sky"]], np.float32); im = np.stack([np.interp(el, e, c[:, k]) for k in range(3)], -1).astype(np.float32)
        u, v = ((az / 1.4 + t * .004) * 1024) % 1024, (el * 900) % 512; cl = cv2.remap(s.cl, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); cl2 = s._c2 = cv2.remap(s.n2, (u * 1.0).astype(np.float32) % 1024, (el * 2600 % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); k = np.clip((cl - .52) * 2.6, 0, 1) * np.clip(1.2 - el * 1.1, 0, 1); warm = np.array(bgr(s.pal["sky"][0][1]), np.float32); warm = warm * .55 + 255 * .42 if not s.stars else warm * 1.15; im = im * (1 - .30 * k[..., None]) + warm * .30 * k[..., None]; im += ((cl2 - .5) * 7)[..., None]
        if s.stars:
            for i in range(130): r = np.random.default_rng(i); a_, e_ = r.uniform(-3.14, 3.14), .10 + r.random() ** 1.4 * 1.1; d = np.hypot((az - a_) * math.cos(e_), el - e_); im += (np.clip(1 - d / (.0024 * r.uniform(.7, 1.6)), 0, 1) * 170 * (.75 + .25 * math.sin(t * 5 + i)))[..., None] if d.min() < .01 else 0
        for q, rad, glow in ((s.az, .062, .55), (s.moon, .058, .40)):
            if q is None: continue
            d2 = np.hypot((az - q[0]) * math.cos(q[1]), el - q[1]); g = np.exp(-(d2 / (.30 if q is s.az else .17)) ** 2)[..., None] * glow; im = im * (1 - g) + p["sun"] * g * (1 if q is s.az else .75) + (im * g * .25 if q is not s.az else 0); m = np.clip((rad - d2) / .004, 0, 1)[..., None]; im = im * (1 - m) + (p["sun"] * .5 + 127) * m
        return im

def acacia(im, c0, hh, sd, col, blur, alpha):
    r = np.random.default_rng(sd); pad = int(blur * 3) + 4; x0, x1 = int(max(0, c0[0] - 1.6 * hh - pad)), int(min(W, c0[0] + 1.7 * hh + pad)); y0, y1 = int(max(0, c0[1] - 1.35 * hh - pad)), int(min(H, c0[1] + pad))
    if x1 - x0 < 3 or y1 - y0 < 3: return
    mk = np.zeros((y1 - y0, x1 - x0), np.float32); cx, cy = c0[0] - x0, c0[1] - y0
    for lx, ly, lw in ((0, .95, 1.), (-.55, .80, .6), (.62, .84, .62), (.2, 1.06, .55)):
        for j in range(34): q = r.normal(0, .42) * lw; cv2.ellipse(mk, ((float(cx + (lx + q * 1.35) * hh), float(cy - hh * (ly + .09 * (1 - min(1, abs(q) * 1.4)) * r.uniform(-.2, 1)))), (float(hh * r.uniform(.14, .34)), float(hh * r.uniform(.05, .10))), float(r.normal(0, 14))), 1., -1, cv2.LINE_AA)
    for a_ in (-.52, -.12, .28, .60):
        pp = [(cx + hh * (.05 * math.sin(3 * f) + a_ * f ** 1.9), cy - hh * .90 * f) for f in np.linspace(0, 1, 9)]
        for j in range(8): cv2.line(mk, tuple(int(v) for v in pp[j]), tuple(int(v) for v in pp[j + 1]), 1., max(1, int(hh * .055 * (1 - j / 11))), cv2.LINE_AA)
    mk = cv2.GaussianBlur(mk, (0, 0), blur)[..., None] * alpha; R_ = im[y0:y1, x0:x1]; R_[:] = R_ * (1 - mk) + col * mk

def bush(im, c0, wpx, hpx, i, fl, b, ca, cb, alpha=.92):
    v, a = scrub(i); v, a = (v[:, ::-1], a[:, ::-1]) if fl else (v, a); pad = int(b * 3) + 2; ww, hh = max(3, int(wpx)), max(3, int(hpx)); x0, y0 = int(c0[0] - ww / 2) - pad, int(c0[1] - hh) - pad + int(.08 * hh)
    if x0 > W or y0 > H or x0 + ww + 2 * pad < 0 or y0 + hh + 2 * pad < 0: return
    v2, a2 = cv2.resize(v, (ww, hh), interpolation=cv2.INTER_AREA), cv2.resize(a, (ww, hh), interpolation=cv2.INTER_AREA); v2, a2 = cv2.copyMakeBorder(v2 * a2, pad, pad, pad, pad, cv2.BORDER_CONSTANT), cv2.copyMakeBorder(a2, pad, pad, pad, pad, cv2.BORDER_CONSTANT); v2, a2 = cv2.GaussianBlur(v2, (0, 0), b), cv2.GaussianBlur(a2, (0, 0), b); v2 = v2 / np.maximum(a2, 1e-3)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + a2.shape[1]), min(H, y0 + a2.shape[0])
    if X1 <= X0 or Y1 <= Y0: return
    v3, a3 = v2[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None], a2[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]; col = ca * (1 - v3 * .8) + cb * v3 * .8; R_ = im[Y0:Y1, X0:X1]; R_[:] = R_ * (1 - a3 * alpha) + col * a3 * alpha

# ---------------------------------------------------------------- painted solids: huts, pots, walls
class Solid:
    """V, T plus per-vertex attributes (u, v, ...) and a paint function paint(a, world, normal) -> BGR 0..255."""
    def __init__(s, V, T, A, paint, two=False): s.V, s.T, s.A, s.paint = np.asarray(V, float), np.asarray(T, np.int64), np.asarray(A, float), paint; n = np.cross(s.V[s.T[:, 1]] - s.V[s.T[:, 0]], s.V[s.T[:, 2]] - s.V[s.T[:, 0]]); s.c = s.V.mean(0)

def raster_solids(cam, solids, k=1.):
    """Colour image, coverage and depth of painted solids at scale k."""
    w, h = int(W * k), int(H * k); zb = np.full((h, w), 1e9); ib = np.full((h, w), -1, np.int64); off = 0; Ps = []; offs = []
    for s in solids: P = cam.proj(s.V); P[:, :2] *= k; raster(P, s.T, .5, zb, ib, off); Ps.append(P); offs.append(off); off += len(s.T)
    im = np.zeros((h, w, 3), np.float32)
    for s, P, o in zip(solids, Ps, offs):
        ys, xs = np.where((ib >= o) & (ib < o + len(s.T)))
        if not len(ys): continue
        VN = np.zeros_like(s.V); n = np.cross(s.V[s.T[:, 1]] - s.V[s.T[:, 0]], s.V[s.T[:, 2]] - s.V[s.T[:, 0]]); [np.add.at(VN, s.T[:, j], n) for j in range(3)]; VN = mh.nrm(VN)
        A = np.ascontiguousarray(np.c_[s.A, s.V, VN]); out = np.zeros((len(ys), A.shape[1])); _interp(ib, P, s.T, A, o, out, ys, xs); m = s.A.shape[1]; im[ys, xs] = s.paint(out[:, :m], out[:, m:m + 3], out[:, m + 3:])
    return im, (zb < 1e8), zb

def paint3d(im, cam, solids, p, coc):
    """Solids drawn far to near over a 0..1 image, each blurred for its distance."""
    for s in sorted(solids, key=lambda s: -np.dot(s.c - cam.pos, cam.R[2])):
        d = float(np.dot(s.c - cam.pos, cam.R[2]))
        if d < 4: continue
        q = cam.proj(s.V); q = q[q[:, 2] > 1]
        if not len(q) or q[:, 0].max() < 0 or q[:, 0].min() > W or q[:, 1].max() < 0 or q[:, 1].min() > H: continue
        c, a, _ = raster_solids(cam, [s]); b = max(.8, coc(d)); a = a.astype(np.float32); c = cv2.GaussianBlur(c * a[..., None], (0, 0), b); a = cv2.GaussianBlur(a, (0, 0), b); im = im * (1 - a[..., None]) + c / 255
    return im

def lookup(tex, u, v): return tex[(v.astype(int)) % tex.shape[0], (u.astype(int)) % tex.shape[1]]
def hut(x, z, r=20., wall=15., apex=40., eave=27., seed=0, pal=None, sun=(.75, .55, .35), door=0.):
    """A round house: mud wall, painted band, conical thatch."""
    sun = mh.nrm(np.array(sun, float)); tx = dabs(seed + 31, 4200, 1024, 20, 90, .16); n = 48; th = np.linspace(0, 2 * np.pi, n, endpoint=False); pal = pal or {}
    col = {k: np.array(bgr(pal.get(k, v)), np.float32) for k, v in dict(wall="#b4623a", wall_d="#4a2f4e", band="#ecd9b4", straw="#d9a24a", straw_d="#6b4358", dark="#2a1a2c").items()}
    def ring(rs, hs): V, A = [], []; [(V.append((x + q * math.sin(t), GROUND + h, z + q * math.cos(t))), A.append((i / n if 1 else 0, j / (len(rs) - 1)))) for j, (q, h) in enumerate(zip(rs, hs)) for i, t in enumerate(th)]; T = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rs) - 1) for i in range(n)]; Q = np.array(T); return np.array(V), np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), np.array(A)
    def ang(w): return np.arctan2(w[:, 0] - x, w[:, 2] - z)
    def pw(a, w, nn):
        an, y = ang(w), w[:, 1] - GROUND; t = (lookup(tx, an * 260, y * 34) - .5); l = np.clip(nn @ sun * 1.6 + .35 + t * .35, 0, 1); l = l * l * (3 - 2 * l); c = col["wall_d"] * (1 - l[:, None]) + (col["wall"] + t[:, None] * 40) * l[:, None]; b = (np.abs(((an * r / 5.) % 1) - .5) * 5 < (y - wall * .30)) & (y > wall * .30) & (y < wall * .50); c[b] = c[b] * .45 + col["band"] * .55 * (.35 + .65 * l[b, None]); c *= (1 - .45 * np.clip((y - wall * .72) / (wall * .28), 0, 1))[:, None]
        dd = np.abs((an - door + np.pi) % (2 * np.pi) - np.pi) * r; c[(dd < 3.6) & (y < 11.5)] = col["dark"]; return c
    def pr(a, w, nn):
        an, y = ang(w), w[:, 1] - GROUND; t = lookup(tx, y * 14, an * 520) - .5; t2 = lookup(tx, y * 30, an * 1100) - .5; l = np.clip(nn @ sun * 1.5 + .30 + t * .5 + t2 * .3, 0, 1); lay = ((y + t * 1.6) % 4.6) / 4.6; return (col["straw_d"] * (1 - l[:, None]) + (col["straw"] + t[:, None] * 70) * l[:, None]) * (.72 + .28 * lay[:, None])
    Vw, Tw, Aw = ring([r, r], [0, wall]); hs = np.linspace(0, 1, 9); jag = np.random.default_rng(seed).uniform(-1, 1, n); Vr, Tr, Ar = ring([eave * (1 - h) ** .92 + .3 for h in hs], [wall * .80 + (apex - wall * .80) * h for h in hs]); Vr[:n, 1] += jag * .7
    return [Solid(Vw, Tw, Aw, pw), Solid(Vr, Tr, Ar, pr)]

def put(b, cv, blur=0, alpha=1.):
    """Composite a figure canvas (drawn in its own box) over the picture."""
    if cv is None: return b
    l = cv.out(); x0, y0, x1, y1 = cv.sc.box
    if blur > .3:
        p = int(blur * 3) + 2; l = cv2.copyMakeBorder(l, p, p, p, p, cv2.BORDER_REPLICATE if 0 else cv2.BORDER_CONSTANT)
        if x0 == 0: l[:, :p] = l[:, p:p + 1]
        if x1 == W: l[:, -p:] = l[:, -p - 1:-p]
        if y0 == 0: l[:p] = l[p:p + 1]
        if y1 == H: l[-p:] = l[-p - 1:-p]
        l = cv2.GaussianBlur(l, (0, 0), blur); X0, Y0 = max(0, x0 - p), max(0, y0 - p); X1, Y1 = min(W, x1 + p), min(H, y1 + p); l = l[Y0 - y0 + p:Y1 - y0 + p, X0 - x0 + p:X1 - x0 + p]; x0, y0, x1, y1 = X0, Y0, X1, Y1
    r = b[y0:y1, x0:x1]; r[:] = r * (1 - l[..., 3:] * alpha) + l[..., :3] * alpha; return b

def cast(b, cam, Vs, Ts, light, plane=None, dark=.62, col="#14142c", blur=5., point=False):
    """The shadow a figure throws, projected on the ground (or through `plane`: points, light -> points) and drawn in perspective."""
    k = .5; m = np.zeros((int(H * k), int(W * k)), np.float32); zb = np.full(m.shape, 1e9); ib = np.full(m.shape, -1, np.int64); L = np.asarray(light, float)
    for V, T in zip(Vs, Ts):
        if plane: P = plane(V, L)
        elif point: d = V - L; P = L + d * ((GROUND + .02 - L[1]) / np.minimum(d[:, 1], -.05))[:, None]
        else: P = V - L * ((V[:, 1] - GROUND - .02) / L[1])[:, None]
        q = cam.proj(P); q[:, :2] *= k; raster(q, T, .8, zb, ib, 0)
    m = cv2.GaussianBlur((ib >= 0).astype(np.float32), (0, 0), max(.6, blur * k)); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * dark; return b * (1 - m) + np.array(bgr(col), np.float32) / 255 * m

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
