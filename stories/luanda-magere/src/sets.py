"""Multiplane sets (v5). Each layer is an underpainting (gradients, cloud noise, vector shapes without ink lines) that
paint.repaint() then covers in brush dabs. Layers are larger than the frame (SW x SH) so the camera never finds an edge.
depth: 0 = sky (barely moves), 1 = character plane, >1 = foreground (moves faster than the camera)."""
import os, math
import numpy as np
from PIL import Image, ImageFilter
from kit import *
from kit import ink as _ink
from paint import repaint, fbm

W, H = 1080, 1920
SW, SH = 1500, 2500          # set canvas, frame sits in the middle
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")
os.makedirs(CACHE, exist_ok=True)

class Layer:
    def __init__(self, depth, img, blur=0.0, name=""):
        self.depth, self.img, self.blur, self.name = depth, img, blur, name

def ink(pts, color=INK, op=1.0, **k):
    """Backgrounds carry no black outline: dark lines become a soft sepia underdrawing the paint half covers."""
    if color == INK: color, op = FINE, op * 0.45
    return _ink(pts, color=color, op=op, **k)

def _hex(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def rect(x0, y0, x1, y1, c, op=1.0): return fillp(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), c, op)

def _layer(name, depth, under, blur=0.0, sizes=(64, 30, 15, 8), flow=0.0, jitter=7.0, seed=0):
    """under: fn(svg) for vector layers, or fn() -> RGBA image."""
    fn = os.path.join(CACHE, "v5_%s.png" % name)
    if os.environ.get("CEL_CACHE") == "1" and os.path.exists(fn): return Layer(depth, Image.open(fn).convert("RGBA"), blur, name)
    img = under()
    img = repaint(img, sizes=sizes, seed=seed or (sum(map(ord, name)) % 997), jitter=jitter, flow=flow)
    tmp = "%s.%d.png" % (fn, os.getpid()); img.save(tmp, compress_level=1); os.replace(tmp, fn)
    return Layer(depth, img, blur, name)

def vec(draw):
    s = Svg(SW, SH); draw(s); return s.raster(1.0)

def grade(img, y0, y1, top, bot, amt0, amt1, glow=None):
    """Aerial light over a vector layer: blend to `top` near y0 fading to `bot` at y1, plus an optional light bloom."""
    a = np.asarray(img).astype(np.float32).copy(); yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    k = np.clip((yy - y0) / (y1 - y0), 0, 1)[..., None]
    a[..., :3] = a[..., :3] * (1 - (amt0 * (1 - k) + amt1 * k)) + _hex(top) * amt0 * (1 - k) + _hex(bot) * amt1 * k
    if glow:
        gx, gy, R, col, g = glow; e = np.exp(-(((xx - gx) / R) ** 2 + ((yy - gy) / (R * 0.7)) ** 2))[..., None] * g
        a[..., :3] = a[..., :3] * (1 - e) + _hex(col) * e
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

def sky(stops, seed, sun=None, cloud=(0.52, 0.8), lit=CREAM, dark="#a9a3bd", y1=1500, stars=0):
    """Gradient sky with noise clouds lit from the sun's side. stops = [(y, hex)], sun = (x, y, r, disc, glow, R, amt)."""
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32); ys = [s[0] for s in stops]; cs = np.array([_hex(s[1]) for s in stops])
    a = np.stack([np.interp(yy[:, 0], ys, cs[:, i]) for i in range(3)], 1)[:, None, :].repeat(SW, 1).astype(np.float32)
    if sun:
        x, y, r, disc, glow, R, amt = sun; d = np.hypot(xx - x, (yy - y) * 1.15)
        for q, m in ((R, amt), (R * 0.38, amt * 0.8)): e = np.exp(-(d / q) ** 2)[..., None] * m; a = a * (1 - e) + _hex(glow) * e
    if cloud:
        n = fbm((SH, SW), seed, base=(3, 11), octaves=6); th, op = cloud
        band = np.clip((y1 - yy) / 500, 0, 1) * np.clip((yy + 200) / 300, 0, 1)
        d = np.clip((n - th) / 0.16, 0, 1) * band
        sx = -26 if (sun and sun[0] < SW / 2) else 26
        rim = np.clip((n - np.roll(np.roll(n, sx, 1), -22, 0)) * 7 + 0.45, 0, 1)[..., None]      # which side of the puff faces the light
        col = _hex(dark) * (1 - rim) + _hex(lit) * rim
        a = a * (1 - d[..., None] * op) + col * d[..., None] * op
    if stars:
        rng = np.random.default_rng(seed + 5)
        for i in range(stars):
            x, y = int(rng.uniform(4, SW - 4)), int(rng.uniform(4, 1250)); v = rng.uniform(.3, 1); a[y - 1:y + 2, x - 1:x + 2] = a[y - 1:y + 2, x - 1:x + 2] * (1 - v * .7) + _hex(CREAM) * v * .7
    img = Image.fromarray(np.clip(np.dstack([a, np.full((SH, SW), 255.0)]), 0, 255).astype(np.uint8), "RGBA")
    return img

def disc(name, x, y, r, col):
    """Crisp sun/moon laid over a painted sky layer."""
    def f(L):
        yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32); k = np.clip((r - np.hypot(xx - x, yy - y)) / 3 + 0.5, 0, 1)[..., None]
        a = np.asarray(L.img).astype(np.float32).copy(); a[..., :3] = a[..., :3] * (1 - k) + _hex(col) * k; L.img = Image.fromarray(a.astype(np.uint8), "RGBA"); return L
    return f

# ------------------------------------------------------------------ painted props of the landscape
def ridge(svg, y, amp, seed, color, n=9, lit=None, bottom=SH + 50):
    rng = np.random.default_rng(seed); xs = np.linspace(-60, SW + 60, n); top = cr(list(zip(xs, y - amp * rng.uniform(0.15, 1.0, n))))
    svg.add(fillp(np.vstack([top, [(SW + 60, bottom), (-60, bottom)]]), color))
    if lit:                                                          # light catching the shoulders of the hill
        for i in range(n * 3):
            q = top[int(rng.uniform(0.02, 0.96) * len(top))]; w, h = rng.uniform(60, 170), rng.uniform(16, 50)
            svg.add(fillp(cr([(q[0], q[1] + 4), (q[0] + w * 0.4, q[1] + h * 0.7), (q[0] + w * 0.2, q[1] + h * 1.7), (q[0] - w * 0.5, q[1] + h)], closed=True), lit, 0.5))
    return top

def escarpment(svg, y, h, seed, face, top_c, gully):
    """The Nandi escarpment: a long flat-topped wall with gullies running down its face."""
    rng = np.random.default_rng(seed); xs = np.linspace(-60, SW + 60, 14); ty = y - h + np.cumsum(rng.uniform(-14, 14, 14)) - np.linspace(0, 40, 14)
    top = cr(list(zip(xs, ty)), step=8)
    svg.add(fillp(np.vstack([top, [(SW + 60, y + 60), (-60, y + 60)]]), face))
    svg.add(fillp(np.vstack([top, top[::-1] + [0, 16]]), top_c))
    for i in range(34):
        q = top[int(rng.uniform(0, len(top) - 1))]; w = rng.uniform(10, 34); l = rng.uniform(0.5, 1.0) * h
        svg.add(fillp(cr([(q[0], q[1] + 14), (q[0] + w, q[1] + l * 0.5), (q[0] + w * 1.7, q[1] + l), (q[0] - w * 0.7, q[1] + l), (q[0] - w * 0.3, q[1] + l * 0.4)], closed=True), gully if i % 3 else top_c, 0.55 if i % 3 else 0.35))

def acacia(svg, x, y, s, seed, dark="#2b2c50", mid="#474a72", rim=GOLD_L, trunk=HAIR, light=-1):
    """Umbrella thorn: forked trunk, canopy built from many leaf clumps, lit on the sun's side."""
    rng = np.random.default_rng(seed); mid = mid or hexmix(dark, COBALT, 0.6)
    for tx, ty, w in ((-62, -150, 9), (-22, -168, 8), (30, -165, 9), (74, -146, 8)):
        svg.add(_ink([(x, y), (x + tx * 0.12 * s, y - 70 * s), (x + tx * 0.6 * s, y - 118 * s), (x + tx * s, y + ty * s)], w=w * s * 1.5, seed=seed, color=trunk, taper=0.03, wob=0.4))
    svg.add(_ink([(x - 4 * s, y + 4 * s), (x, y - 80 * s)], w=20 * s, seed=seed + 1, color=trunk, taper=0.03))
    for tier in range(3):
        for i in range(26 - tier * 4):
            t = rng.uniform(-1, 1); rx = (150 - tier * 30); cx = x + t * rx * s; cy = y - (150 + tier * 17 + (1 - t * t) * 16) * s + rng.uniform(-6, 6) * s; r = rng.uniform(17, 30) * s
            svg.add(fillp(ellipse_pts(cx, cy, r * 1.5, r * 0.62, 12, seed=seed + i, lump=0.2), [dark, mid, mid][tier], 0.95))
    for i in range(30):
        t = rng.uniform(-1, 0.6) * -light * -1; cx = x + t * 120 * s; cy = y - (190 + (1 - t * t) * 18) * s + rng.uniform(-5, 12) * s; r = rng.uniform(8, 17) * s
        svg.add(fillp(ellipse_pts(cx, cy, r * 1.7, r * 0.45, 10, seed=seed + 60 + i, lump=0.2), rim, 0.8))

def tufts(svg, y0, y1, n, seed, cols, s0=0.4, s1=1.8, ln=34):
    """Clumps of standing grass that get larger toward the camera."""
    rng = np.random.default_rng(seed); ys = np.sort(y0 + (y1 - y0) * rng.random(n) ** 1.25)
    for i, y in enumerate(ys):
        k = (y - y0) / (y1 - y0); sc = s0 + (s1 - s0) * k; x = rng.uniform(-20, SW + 20)
        for j in range(int(5 + 3 * k)):
            a = rng.normal(0, 0.32); L = ln * sc * rng.uniform(0.6, 1.25)
            svg.add(_ink([(x + j * 3 * sc, y), (x + j * 3 * sc + a * L * 0.4, y - L * 0.6), (x + j * 3 * sc + a * L, y - L)], w=3.2 * sc, seed=int(rng.integers(1e9)), color=cols[int(rng.integers(len(cols)))], op=0.85, wob=0.1, taper=0.55))

def fore_grass(svg, seed, cols, lines, base=SH - 40, n=70, h=(230, 420)):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = rng.uniform(-40, SW + 40); c = cols[int(rng.integers(len(cols)))]
        for j in range(5):
            a = rng.normal(0, 0.24); L = rng.uniform(*h); w = rng.uniform(9, 17)
            C = cr([(x, base), (x + a * L * 0.35, base - L * 0.55), (x + a * L, base - L)], step=14); g = np.gradient(C, axis=0); nn = np.stack([-g[:, 1], g[:, 0]], 1); nn /= np.hypot(nn[:, 0], nn[:, 1])[:, None] + 1e-6
            wd = (np.linspace(1, 0.04, len(C)) * w / 2)[:, None]; svg.add(fillp(np.vstack([C + nn * wd, (C - nn * wd)[::-1]]), c), _ink(C - nn * wd * 0.5, w=2.2, seed=i * 9 + j, color=lines, op=0.5, taper=0.5))

def hut(svg, x, y, s, seed, wall, wall_d, th, th_d, th_l, door=HAIR, light=-1, glow=False):
    """Luo round house (ot): mud wall, low door, deep conical thatch with a topknot, lit from the sun's side."""
    rng = np.random.default_rng(seed); w, h = 130 * s, 120 * s
    svg.add(fillp(ellipse_pts(x - light * 60 * s, y + 6 * s, w * 1.5, 20 * s, 20), hexmix(wall_d, VIOLET, 0.5), 0.5))
    svg.add(fillp(cr([(x - w, y - h), (x + w, y - h), (x + w * 1.02, y - 6 * s), (x + w * 0.6, y + 10 * s), (x - w * 0.6, y + 10 * s), (x - w * 1.02, y - 6 * s)], closed=True, step=8), wall))
    svg.add(fillp(cr([(x - light * w * 0.15, y - h), (x - light * w, y - h), (x - light * w * 1.02, y - 6 * s), (x - light * w * 0.5, y + 10 * s), (x - light * w * 0.02, y + 10 * s)], closed=True, step=8), wall_d, 0.85))
    dx = x + light * 22 * s; svg.add(fillp(cr([(dx - 30 * s, y + 8 * s), (dx - 30 * s, y - 78 * s), (dx, y - 92 * s), (dx + 30 * s, y - 78 * s), (dx + 30 * s, y + 8 * s)], closed=True, step=6), GOLD if glow else door))
    T = cr([(x, y - 330 * s), (x + 60 * s, y - 255 * s), (x + 190 * s, y - 92 * s), (x + 90 * s, y - 78 * s), (x, y - 74 * s), (x - 90 * s, y - 78 * s), (x - 190 * s, y - 92 * s), (x - 60 * s, y - 255 * s)], closed=True, step=8)
    svg.add(fillp(T, th)); c = svg.clip(pathd(T)); inner = [fillp(np.array([(x - light * 12 * s, y - 340 * s), (x - light * 260 * s, y - 340 * s), (x - light * 260 * s, y), (x + light * 24 * s, y)]), th_d, 0.8)]
    for i in range(int(110)):                                         # straw courses fanning from the peak
        a = rng.uniform(-0.52, 0.52); r0 = rng.uniform(20, 270) * s; r1 = r0 + rng.uniform(26, 60) * s
        p = lambda r: (x + math.sin(a) * r * 1.18, y - 330 * s + math.cos(a) * r); inner.append(_ink([p(r0), p(r1)], w=5 * s, seed=i, color=[th_l, th_d, FINE][i % 3], op=0.55, taper=0.4, wob=0.2))
    for r in (110, 170, 225): inner.append(_ink([(x + math.sin(a) * r * 1.2 * s, y - 330 * s + math.cos(a) * r * s) for a in np.linspace(-0.6, 0.6, 9)], w=6 * s, seed=r, color=th_d, op=0.6))
    svg.clipped(c, inner); svg.add(fillp(ellipse_pts(x, y - 334 * s, 13 * s, 22 * s, 10), th_d))

def granary(svg, x, y, s, light=-1):
    for q in (-34, 0, 34): svg.add(_ink([(x + q * s, y), (x + q * 0.9 * s, y - 52 * s)], w=9 * s, seed=1, color=HAIR, taper=0.02))
    B = cr([(x - 46 * s, y - 46 * s), (x - 62 * s, y - 105 * s), (x - 48 * s, y - 160 * s), (x + 48 * s, y - 160 * s), (x + 62 * s, y - 105 * s), (x + 46 * s, y - 46 * s)], closed=True, step=6); svg.add(fillp(B, GOLD_D)); c = svg.clip(pathd(B))
    svg.clipped(c, [fillp(np.array([(x - light * 5 * s, y - 170 * s), (x - light * 80 * s, y - 170 * s), (x - light * 80 * s, y), (x - light * 5 * s, y)]), hexmix(GOLD_D, VIOLET, 0.5), 0.8)] + [_ink([(x - 70 * s, y - (55 + i * 13) * s), (x, y - (49 + i * 13) * s), (x + 70 * s, y - (55 + i * 13) * s)], w=3.4 * s, seed=i, color=GOLD_L if i % 2 else FINE, op=0.6) for i in range(9)])
    svg.add(fillp(cr([(x, y - 236 * s), (x + 84 * s, y - 150 * s), (x, y - 140 * s), (x - 84 * s, y - 150 * s)], closed=True, step=6), hexmix(GOLD, GOLD_D, 0.5)), fillp(np.array([(x, y - 234 * s), (x - light * 84 * s, y - 150 * s), (x, y - 142 * s)]), hexmix(GOLD_D, VIOLET, 0.4), 0.8))

def ground_img(y0, near, far, seed, patch, amt=0.5, sun=None):
    """Rolling ground: near/far gradient broken by stretched noise patches (short grass, bare earth, cloud shadow)."""
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32); k = np.clip((yy - y0) / (SH - y0), 0, 1) ** 0.7
    a = _hex(far) * (1 - k[..., None]) + _hex(near) * k[..., None]
    n1, n2 = fbm((SH, SW), seed, base=(2, 16), octaves=5), fbm((SH, SW), seed + 1, base=(2, 9), octaves=3)
    m = np.clip((n1 - 0.5) * 4, 0, 1)[..., None] * amt; a = a * (1 - m) + _hex(patch) * m
    m = np.clip((n2 - 0.56) * 5, 0, 1)[..., None] * 0.34 * np.clip((yy - y0) / 200, 0, 1)[..., None]; a = a * (1 - m) + _hex(hexmix(patch, VIOLET, 0.6)) * m
    if sun: e = np.exp(-(((xx - sun[0]) / 420) ** 2 + ((yy - y0) / 330) ** 2))[..., None] * 0.55; a = a * (1 - e) + _hex(sun[1]) * e
    al = (yy > y0 + 7 * np.sin(xx / 170 + seed) + 4 * np.sin(xx / 61)).astype(np.float32) * 255
    return Image.fromarray(np.clip(np.dstack([a, al]), 0, 255).astype(np.uint8), "RGBA")

def over(base, draw):
    base = base.copy(); base.alpha_composite(vec(draw)); return base


# =============================================================== the Kano plain, golden hour
SUN = (420, 1075)
def _dusk_sky(name, seed):
    L = _layer(name, 0.06, lambda: sky([(0, "#93a4d2"), (420, "#c3c2da"), (800, "#efd3bd"), (1080, "#f7d58f"), (1300, "#f6cf7c")], seed,
               sun=SUN + (0, 0, "#fff0c4", 560, 0.85), cloud=(0.5, 0.85), lit="#fff0d2", dark="#b79db4", y1=1350), sizes=(96, 48, 24), flow=0.8, jitter=5)
    return disc(name, *SUN, 98, "#fff8e4")(L)

def set_battle():
    def far():
        im = vec(lambda s: (escarpment(s, 1385, 215, 11, "#8b8cb8", "#c9b0ba", "#6f74aa"), ridge(s, 1392, 60, 12, "#a98f9a", n=11, lit="#dcb48e")))
        im = grade(im, 1140, 1420, "#f3d2a8", "#e9bd86", 0.42, 0.25, glow=(SUN[0], 1250, 430, "#ffe6ae", 0.6))
        return over(im, lambda s: (s.add(fillp(cr([(690, 1390), (1000, 1378), (1540, 1376), (1540, 1398), (980, 1399)], closed=True), "#fbe9c0")),   # the lake, a strip of light
                                   [acacia(s, x, 1402, q, 60 + i, dark="#6a6c97", mid="#8583a2", rim="#e8c592", trunk="#6d5a6c") for i, (x, q) in enumerate(((150, 0.42), (610, 0.34), (905, 0.4), (1330, 0.46)))]))
    def mid():
        im = ground_img(1392, "#bd8428", "#ecc06a", 21, "#a06a22", sun=(SUN[0], "#ffe7a6"))
        def d(s):
            tufts(s, 1430, SH, 620, 22, [GOLD_D, "#7d4d16", GOLD, GOLD_L, "#c98f30"])
            acacia(s, 1290, 1560, 1.35, 70); acacia(s, 130, 1500, 0.95, 71)
            for x, y, q in ((980, 1500, 1.0), (560, 1475, 0.6)):        # termite mounds
                s.add(fillp(cr([(x - 34 * q, y), (x - 20 * q, y - 60 * q), (x - 2 * q, y - 105 * q), (x + 16 * q, y - 70 * q), (x + 36 * q, y)], closed=True), "#a35a34"), fillp(cr([(x + 2 * q, y), (x, y - 100 * q), (x + 16 * q, y - 70 * q), (x + 36 * q, y)], closed=True), SKIN_D, 0.8))
        return over(im, d)
    fore = lambda: vec(lambda s: fore_grass(s, 300, ["#a86d1c", "#c58a2c", "#7e4d18", "#dba846"], GOLD_L))
    return [_dusk_sky("dusk_sky", 4), _layer("plain_far", 0.28, far, sizes=(40, 20, 10, 6)), _layer("plain_mid", 0.75, mid), _layer("plain_fore", 1.35, fore, sizes=(30, 15, 8))]


# =============================================================== Luo homestead
def set_village():
    def far():
        im = vec(lambda s: (escarpment(s, 1385, 190, 15, "#9490b6", "#d3b5b4", "#7a7aac"), ridge(s, 1400, 55, 16, "#b0938f", n=10, lit="#e2ba8e")))
        im = grade(im, 1150, 1420, "#f3d2a8", "#e9bd86", 0.42, 0.25, glow=(SUN[0], 1250, 430, "#ffe6ae", 0.6))
        return over(im, lambda s: [acacia(s, x, 1405, q, 80 + i, dark="#6a6c97", mid="#8583a2", rim="#e8c592", trunk="#6d5a6c") for i, (x, q) in enumerate(((330, 0.5), (820, 0.4), (1230, 0.55)))])
    def mid():
        im = ground_img(1400, "#b06a38", "#e3ac6c", 31, "#8f5230", amt=0.4, sun=(SUN[0], "#ffe0a4"))
        def d(s):
            rng = np.random.default_rng(33)
            for x in range(-30, SW + 40, 17):                         # euphorbia fence round the compound
                h = rng.uniform(56, 104); c = ["#3d4470", "#2f3358", "#5b628f"][int(rng.integers(3))]
                for a in (-0.25, 0, 0.22): s.add(_ink([(x, 1470), (x + a * h * .5, 1470 - h * .55), (x + a * h, 1470 - h)], w=11, seed=abs(x) + 99, color=c, taper=0.3))
                s.add(_ink([(x - 5, 1465), (x - 6, 1475 - h * .8)], w=4, seed=abs(x) + 9, color=GOLD_L, op=0.7, taper=0.4))
            W_, WD, T_, TD, TL = "#b5683c", SKIN_D, "#cf9a45", "#7c4a2c", GOLD_L
            hut(s, 1180, 1610, 1.35, 41, W_, WD, T_, TD, TL); hut(s, 250, 1570, 1.05, 42, W_, WD, T_, TD, TL); hut(s, 640, 1500, 0.62, 43, W_, WD, T_, TD, TL); granary(s, 880, 1560, 0.95)
            tufts(s, 1620, SH, 150, 34, [GOLD_D, "#7d4d16", GOLD])
            for i in range(70): x, y = rng.uniform(0, SW), rng.uniform(1650, SH); s.add(fillp(ellipse_pts(x, y, rng.uniform(4, 12), rng.uniform(2, 6), 8, seed=i, lump=.2), ["#d8a06a", SKIN_D][i % 2], 0.7))
        return over(im, d)
    fore = lambda: vec(lambda s: fore_grass(s, 305, ["#a86d1c", "#c58a2c", "#7e4d18"], GOLD_L, n=26, h=(170, 330)))
    return [_dusk_sky("village_sky", 9), _layer("village_far", 0.28, far, sizes=(40, 20, 10, 6)), _layer("village_mid", 0.75, mid), _layer("village_fore", 1.35, fore, sizes=(30, 15, 8))]


# =============================================================== night plain
MOON = (1050, 560)
def set_plain_night():
    def sky_():
        return sky([(0, "#0e1a48"), (700, "#1c2f74"), (1150, "#37509c"), (1330, "#5a6fb4")], 14, sun=MOON + (0, 0, "#a9b8e6", 420, 0.6), cloud=(0.55, 0.6), lit="#8a9bd6", dark="#1b2a66", stars=230)
    def far():
        im = vec(lambda s: (escarpment(s, 1385, 205, 11, "#26387c", "#5b70b4", "#1b2a66"), ridge(s, 1396, 55, 12, "#223272", n=11, lit="#3b52a0")))
        return over(grade(im, 1150, 1420, "#5a6fb4", "#33468e", 0.35, 0.2), lambda s: [acacia(s, x, 1402, q, 60 + i, dark="#17245a", mid="#22347a", rim="#7f93d4", trunk="#141c44", light=1) for i, (x, q) in enumerate(((190, 0.5), (640, 0.36), (1360, 0.5)))])
    def mid():
        im = ground_img(1392, "#1a2658", "#4a5ea4", 24, "#131c46", sun=(MOON[0], "#93a5de"))
        return over(im, lambda s: (tufts(s, 1430, SH, 560, 25, ["#131b44", "#2b3c80", "#6f84c8", "#1c2860"]), acacia(s, 175, 1590, 1.3, 90, dark="#0f1840", mid="#1b2a66", rim="#8fa2dd", trunk="#0d1334", light=1)))
    fore = lambda: vec(lambda s: fore_grass(s, 400, ["#0f173c", "#17224f", "#0b112e"], "#6f84c8"))
    return [disc("n", *MOON, 86, "#fbf3df")(_layer("night_sky", 0.05, sky_, sizes=(96, 48, 24), flow=0.7, jitter=4)), _layer("night_far", 0.28, far, sizes=(40, 20, 10, 6)), _layer("night_mid", 0.75, mid, jitter=5), _layer("night_fore", 1.35, fore, sizes=(30, 15, 8), jitter=5)]


# =============================================================== inside the hut, firelight
def set_hut():
    FX, FY = 750, 1980
    def back():
        yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
        d = np.hypot((xx - FX) / 1.0, (yy - FY + 420) / 1.25); k = np.clip(1 - d / 1050, 0, 1)[..., None] ** 1.1      # firelight falling off up the wall
        a = _hex("#3a2440") * (1 - k) + _hex("#d08a45") * k; k2 = np.clip(1 - d / 480, 0, 1)[..., None] * 0.55; a = a * (1 - k2) + _hex("#f3bf6c") * k2
        n = fbm((SH, SW), 61, base=(6, 9), octaves=5)[..., None]; a = a * (0.8 + 0.4 * n)
        im = Image.fromarray(np.clip(np.dstack([a, np.full((SH, SW), 255.0)]), 0, 255).astype(np.uint8), "RGBA")
        def d_(s):
            door = cr([(1010, 1760), (1000, 1120), (1085, 1010), (1175, 1110), (1175, 1760)], closed=True)
            s.add(fillp(door + (door - door.mean(0)) * 0.09, "#5a3026"), fillp(door, "#1c2f74")); c = s.clip(pathd(door))
            s.clipped(c, [fillp(np.array([(990, 1560), (1190, 1540), (1190, 1770), (990, 1770)]), "#33468e"), '<circle cx="1112" cy="1160" r="46" fill="#8fa2dd" fill-opacity="0.4"/><circle cx="1112" cy="1160" r="27" fill="#fbf3df"/>'])
            s.add(fillp(cr([(1172, 1110), (1200, 1120), (1204, 1760), (1174, 1760)], closed=True), "#8fa2dd", 0.55))
            s.add(rect(120, 1008, 640, 1032, "#4a2418"), rect(120, 1004, 640, 1012, "#d29a55"))
            for x, r, col in ((205, 56, "#8a3f2c"), (330, 44, "#b9772f"), (450, 64, "#732a26"), (580, 42, "#c2a276")):   # pots and gourds on the shelf
                P = cr([(x - r * .7, 1006), (x - r, 1006 - r * .8), (x - r * .4, 1006 - r * 1.6), (x - r * .45, 1006 - r * 1.95), (x + r * .45, 1006 - r * 1.95), (x + r * .4, 1006 - r * 1.6), (x + r, 1006 - r * .8), (x + r * .7, 1006)], closed=True)
                s.add(fillp(P, col)); cc = s.clip(pathd(P)); s.clipped(cc, [fillp(ellipse_pts(x - r * .75, 1006 - r * .8, r * .9, r * 1.8, 16), "#2c1626", 0.55), fillp(ellipse_pts(x + r * .55, 1006 - r * .75, r * .2, r * .45, 10), GOLD_L, 0.7), _ink([(x - r, 1006 - r * 1.25), (x + r, 1006 - r * 1.25)], w=5, seed=3, color=CREAM, op=0.5)])
            shield(s, 330, 1330, 1.25, 0.06, seed=30)
            for i in range(2):
                x = 520 + i * 46; s.add(_ink([(x, 1740), (x + 40, 1130)], w=11, seed=40 + i, color="#4a2418", taper=0.02), fillp(np.array([(x + 40, 1135), (x + 27, 1090), (x + 48, 985), (x + 60, 1090)]), "#cbb99d"))
            T = cr([(-60, -60), (SW + 60, -60), (SW + 60, 640), (1150, 505), (750, 455), (350, 505), (-60, 640)], closed=True); s.add(fillp(T, "#2f1b26")); c = s.clip(pathd(T)); rng = np.random.default_rng(62)
            s.clipped(c, [_ink([(750 + math.sin(a) * r, -260 + math.cos(a) * r), (750 + math.sin(a) * (r + l), -260 + math.cos(a) * (r + l))], w=6, seed=i, color=["#7c4a2c", "#a86d34", "#1d1020"][i % 3], op=0.8, taper=0.4) for i, (a, r, l) in enumerate(zip(rng.uniform(-1.2, 1.2, 620), rng.uniform(250, 1100, 620), rng.uniform(50, 130, 620)))] +
                      [_ink([(750, -260), (750 + math.sin(a) * 1500, -260 + math.cos(a) * 1500)], w=22, seed=int(a * 90 + 200), color="#1d1020", taper=0.02) for a in np.linspace(-1.15, 1.15, 13)] + [_ink([(750 + math.sin(a) * r, -260 + math.cos(a) * r) for a in np.linspace(-1.2, 1.2, 15)], w=13, seed=r, color="#1d1020") for r in (420, 600, 770)])
            s.add(fillp(cr([(-60, 640), (350, 505), (750, 455), (1150, 505), (SW + 60, 640), (SW + 60, 668), (1150, 530), (750, 480), (350, 530), (-60, 668)], closed=True), "#e0a258", 0.8))
        return over(im, d_)
    def mid():
        yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32); d = np.hypot((xx - FX) / 1.5, (yy - FY - 60)); k = np.clip(1 - d / 520, 0, 1)[..., None]
        a = _hex("#40243a") * (1 - k) + _hex("#dc9a50") * k; al = (yy > 1745 + 14 * np.sin(xx / 260)).astype(np.float32) * 255
        im = Image.fromarray(np.clip(np.dstack([a * (0.85 + 0.3 * fbm((SH, SW), 63, base=(5, 14)))[..., None], al]), 0, 255).astype(np.uint8), "RGBA")
        return over(im, lambda s: s.add(fillp(np.array([(1015, 1755), (1165, 1755), (1420, SH), (930, SH)]), "#8fa2dd", 0.32)))
    return [_layer("hut_back", 0.55, back), _layer("hut_mid", 0.85, mid)]


def shield(svg, x, y, s, rot=0.0, seed=0, who="luo", outline_=False):
    """Hide shields. Luo (okumba): tall curved cow or buffalo hide with white geometric lines, after period photographs.
    Nandi: narrower pointed oval with a painted crimson half and a cream spine (design choice)."""
    w, h = (74, 178) if who == "luo" else (54, 172); c, sn = math.cos(rot), math.sin(rot)
    T = lambda q: np.array([(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in q])
    if who == "luo": P = [(0, -h), (w * 0.72, -h * 0.82), (w, -h * 0.3), (w * 0.9, h * 0.35), (w * 0.55, h * 0.86), (0, h), (-w * 0.55, h * 0.86), (-w * 0.9, h * 0.35), (-w, -h * 0.3), (-w * 0.72, -h * 0.82)]
    else: P = [(0, -h * 1.06), (w * 0.62, -h * 0.66), (w, 0), (w * 0.62, h * 0.66), (0, h * 1.06), (-w * 0.62, h * 0.66), (-w, 0), (-w * 0.62, -h * 0.66)]
    Q = cr(T(P), closed=True); svg.add(fillp(Q, "#7a4524" if who == "luo" else RED)); cc = svg.clip(pathd(Q)); I = []
    if who == "luo":
        for k in (-0.58, -0.2, 0.2, 0.58): I.append(_ink(T([(-w * 1.1, k * h - 24), (0, k * h + 22), (w * 1.1, k * h - 24)]), w=7.5 * s, seed=seed + 3, color=CREAM, taper=0.01, wob=0.4))
        I += [_ink(T([(0, -h), (0, h)]), w=6 * s, seed=seed + 1, color=CREAM, taper=0.01, wob=0.3)] + [fillp(ellipse_pts(*T([(sx * w * 0.46, k * h)])[0], 7 * s, 7 * s, 10), CREAM) for sx in (-1, 1) for k in (-0.4, 0.0, 0.4)]
    else: I += [fillp(T([(0, -h * 1.1), (w * 1.1, -h * 1.1), (w * 1.1, h * 1.1), (0, h * 1.1)]), CREAM), fillp(T([(-9, -h * 1.1), (9, -h * 1.1), (9, h * 1.1), (-9, h * 1.1)]), HAIR)] + [_ink(T([(12, k * h), (w, k * h - 20)]), w=6 * s, seed=seed + 5, color=HAIR, op=0.8) for k in (-0.5, -0.2, 0.1, 0.4)]
    I.append(fillp(T([(w * 0.35, -h * 1.2), (w * 1.3, -h * 1.2), (w * 1.3, h * 1.2), (w * 0.15, h * 1.2)]), VIOLET, 0.34)); svg.clipped(cc, I)
    svg.add(_ink(np.vstack([Q, Q[:1]]), w=(4.6 if outline_ else 3) * max(0.6, s), seed=seed, taper=0.02, color=INK, op=1.0 if outline_ else 0.5))


def fire(svg, x, y, s, t, seed=0):
    """Animated cel fire: nested flame tongues that flicker with t, throwing embers."""
    for k, (col, sc) in enumerate([(RED, 1.0), ("#e8722a", 0.82), (GOLD, 0.62), (CREAM, 0.34)]):
        pts = [(x - 64 * s * sc, y)]
        for j in range(5):
            ph = t * (7 + j) + j * 1.7 + k; hx = x + (-46 + j * 23) * s * sc + math.sin(ph) * 7 * s; hy = y - (105 + 75 * math.sin(j * 0.78) ** 2) * s * sc - math.sin(ph * 1.3) * 18 * s * sc
            pts.append((hx, hy));
            if j < 4: pts.append((x + (-34 + j * 23) * s * sc, y - 52 * s * sc))
        P = cr(pts + [(x + 64 * s * sc, y), (x, y + 10 * s * sc)], closed=True); svg.add(fillp(P, col))
        if k == 0: svg.add(_ink(np.vstack([P, P[:1]]), w=3.4, seed=seed + 1, op=0.9, taper=0.02))
    for q, a in ((-50, 0.25), (44, -0.3), (0, 0.04)): svg.add(_ink([(x + (q - 70) * s, y + (14 - a * 70) * s), (x + (q + 70) * s, y + (14 + a * 70) * s)], w=17 * s, seed=seed + 7, color=HAIR, taper=0.03))
    for j in range(8):
        ph = (t * 0.6 + j * 0.13) % 1; svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%.2f"/>' % (x + math.sin(j * 2.1 + t * 2) * 56 * s, y - 120 * s - ph * 420 * s, 4 * s * (1 - ph), GOLD_L, 1 - ph))


# =============================================================== the Nyando at dawn, with the stone
STONE = [(395, 1712), (402, 1640), (440, 1560), (505, 1492), (590, 1452), (690, 1440), (790, 1458), (872, 1505), (930, 1572), (966, 1645), (975, 1712)]
def set_river():
    SX = (380, 1085)
    def far():
        im = vec(lambda s: (escarpment(s, 1330, 190, 51, "#8f9ac8", "#d9c3c6", "#7583ba"), ridge(s, 1336, 40, 52, "#8790bd", n=12, lit="#d4b9b4")))
        def d(s):
            rng = np.random.default_rng(53)
            for i in range(120):
                x = rng.uniform(-20, SW + 20); r = rng.uniform(16, 44); y = 1352 - r * rng.uniform(0.1, 0.9); s.add(fillp(ellipse_pts(x, y, r * 1.2, r * 0.8, 12, seed=i, lump=0.2), ["#3d5199", "#4f63a8", "#2f4288"][i % 3])); 
                if i % 2: s.add(fillp(ellipse_pts(x - r * 0.5, y - r * 0.4, r * 0.5, r * 0.28, 10, seed=i, lump=.2), "#d9bd9c", 0.7))
        return over(grade(im, 1100, 1360, "#f0d9cf", "#d9c8d6", 0.4, 0.25, glow=(SX[0], 1220, 380, "#ffeec6", 0.6)), d)
    def mid():
        yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32); k = np.clip((yy - 1345) / 420, 0, 1)[..., None]
        a = _hex("#c9cbe2") * (1 - k) + _hex("#3f5aa8") * k; r = fbm((SH, SW), 54, base=(2, 60), octaves=4)[..., None]; m = np.clip((r - 0.5) * 5, 0, 1)
        a = a * (1 - m * 0.45) + _hex("#93a6dc") * m * 0.45; e = np.exp(-(((xx - SX[0]) / (90 + (yy - 1345).clip(0) * 0.25)) ** 2))[..., None] * (0.45 + 0.5 * m); a = a * (1 - e) + _hex("#ffe9bd") * e
        im = Image.fromarray(np.clip(np.dstack([a, (yy > 1345).astype(np.float32) * 255]), 0, 255).astype(np.uint8), "RGBA")
        def d(s):
            bank = cr([(-60, 1742), (260, 1716), (700, 1724), (1100, 1708), (SW + 60, 1690), (SW + 60, SH + 60), (-60, SH + 60)], closed=True); s.add(fillp(bank, "#94603a")); rng = np.random.default_rng(57)
            c = s.clip(pathd(bank)); s.clipped(c, [fillp(ellipse_pts(rng.uniform(0, SW), rng.uniform(1730, SH), rng.uniform(70, 260), rng.uniform(16, 50), 16, seed=i, lump=.25), ["#b8824e", "#6e4430", "#a86f3e", "#5a3a3e"][i % 4], 0.6) for i in range(60)])
            tufts(s, 1760, SH, 300, 58, ["#6e4a1c", GOLD_D, "#c99a45", "#4d3420"], s0=0.8)
            stone(s)
        return over(im, d)
    def fore():
        def d(s):
            rng = np.random.default_rng(80)
            for i in range(44):
                x = rng.uniform(-30, SW + 30)
                if 330 < x < 1130 and rng.random() < 0.75: continue
                a = rng.normal(0, 0.1); L = rng.uniform(420, 760); tip = (x + a * L, SH - 40 - L); s.add(_ink([(x, SH - 30), (x + a * L * .4, SH - 40 - L * .55), tip], w=13, seed=i, color=["#2a2c4c", "#3c4163", "#54506a"][i % 3], taper=0.4))
                if i % 2: s.add(fillp(ellipse_pts(tip[0], tip[1] + 34, 12, 48, 12, rot=a), "#7a4a26"), fillp(ellipse_pts(tip[0] - 4, tip[1] + 30, 4, 36, 10, rot=a), "#d9a05a", 0.7))
        return vec(d)
    L0 = disc("r", *SX, 74, "#fffaf0")(_layer("river_sky", 0.05, lambda: sky([(0, "#8b9fd6"), (450, "#b9c1e2"), (800, "#ead6da"), (1080, "#fbe0b8"), (1300, "#fbdba4")], 17, sun=SX + (0, 0, "#fff2d0", 480, 0.8), cloud=(0.52, 0.8), lit="#fff0dc", dark="#a9a6cc", y1=1300), sizes=(96, 48, 24), flow=0.8, jitter=5))
    return [L0, _layer("river_far", 0.28, far, sizes=(40, 20, 10, 6)), _layer("river_mid", 0.8, mid, sizes=(56, 28, 14, 7)), _layer("river_fore", 1.4, fore, blur=2.0, sizes=(30, 15, 8))]

def stone(svg):
    """The stone: a great boulder half sunk in the bank. Tellings call it his head, so its planes only just suggest
    a sleeping face in profile (brow, nose, lips), and blade-sharpening grooves score the near shoulder."""
    P = cr(np.array(STONE, float), closed=True); svg.add(fillp(ellipse_pts(700, 1722, 380, 34, 24), "#3a2a3c", 0.6), fillp(P, "#a79a9c")); c = svg.clip(pathd(P)); rng = np.random.default_rng(64); I = []
    I += [fillp(cr([(700, 1430), (900, 1470), (1000, 1720), (640, 1730), (720, 1600), (650, 1520)], closed=True), "#6a6890", 0.85), fillp(cr([(395, 1720), (420, 1660), (560, 1680), (760, 1672), (1000, 1690), (1000, 1740), (380, 1740)], closed=True), "#4a4468", 0.85),
          fillp(cr([(430, 1600), (505, 1500), (600, 1458), (690, 1448), (640, 1490), (560, 1530), (500, 1590)], closed=True), "#efdcc4", 0.9), fillp(cr([(560, 1560), (650, 1540), (690, 1580), (640, 1620), (570, 1610)], closed=True), "#c6b3aa", 0.7)]
    I += [fillp(ellipse_pts(rng.uniform(400, 970), rng.uniform(1450, 1710), rng.uniform(14, 44), rng.uniform(8, 20), 10, seed=i, lump=.3), ["#8b8398", "#c3b3ac", "#5d5a80"][i % 3], 0.4) for i in range(46)]
    svg.clipped(c, I)
    for q in ([(505, 1560), (545, 1545), (590, 1556)], [(480, 1600), (462, 1632), (490, 1644)], [(496, 1672), (540, 1664), (572, 1672)], [(720, 1452), (742, 1520), (716, 1580)], [(850, 1500), (838, 1570), (872, 1640)]): svg.add(_ink(q, w=7, seed=66, color="#3a2f4c", op=0.75, taper=0.35))
    for i in range(7): svg.add(_ink([(742 + i * 21, 1530 + i * 7), (764 + i * 21, 1612 + i * 6)], w=7, seed=67 + i, color="#3a2f4c", op=0.8, taper=0.4), _ink([(748 + i * 21, 1532 + i * 7), (770 + i * 21, 1612 + i * 6)], w=3, seed=77 + i, color="#efdcc4", op=0.8, taper=0.4))


# =============================================================== looking straight down at the grass
def set_ground():
    def g():
        im = ground_img(-400, "#c98f35", "#dba548", 91, "#a87028", amt=0.55); 
        def d(s):
            rng = np.random.default_rng(92)
            for i in range(1500):
                x, y, a, L = rng.uniform(0, SW), rng.uniform(0, SH), rng.uniform(0.3, 1.5), rng.uniform(22, 60); s.add(_ink([(x, y), (x + math.cos(a) * L * .5 + 4, y - math.sin(a) * L * .5), (x + math.cos(a) * L, y - math.sin(a) * L)], w=5, seed=i, color=[GOLD_D, GOLD_L, "#7d4d16", GOLD, "#efc566"][i % 5], op=0.8, taper=0.5, wob=0.1))
            for i in range(40): s.add(fillp(ellipse_pts(rng.uniform(0, SW), rng.uniform(0, SH), rng.uniform(7, 20), rng.uniform(5, 12), 10, seed=i, lump=.2), ["#b98a5a", "#8a5a4a"][i % 2]))
        return over(im, d)
    return [_layer("ground", 1.0, g)]


SETS = {"battle": set_battle, "village": set_village, "night": set_plain_night, "hut": set_hut, "river": set_river, "ground": set_ground}

def flat(name):
    im = Image.new("RGBA", (SW, SH), (0, 0, 0, 255))
    for L in SETS[name](): im.alpha_composite(L.img)
    return im.crop(((SW - W) // 2, (SH - H) // 2, (SW + W) // 2, (SH + H) // 2))
