"""Multiplane sets. Each set = list of Layer(depth, RGBA image). Sets are drawn larger than the frame
(SW x SH, centred on the frame) so camera pans/zooms/whips never expose void.
depth: 0 = sky (barely moves), 1 = character plane, >1 = foreground (moves faster than the camera)."""
import os, math
import numpy as np
from PIL import Image, ImageFilter
from kit import *

W, H = 1080, 1920
SW, SH = 1500, 2500          # set canvas, frame sits in the middle
OX, OY = (SW - W) // 2, (SH - H) // 2
CACHE = os.path.join(os.path.dirname(__file__), "cache")
os.makedirs(CACHE, exist_ok=True)

class Layer:
    def __init__(self, depth, img, blur=0.0, name=""):
        self.depth, self.img, self.blur, self.name = depth, img, blur, name

# ---------------------------------------------------------------- painterly pass
def _hex(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

def _brush(seed, shape, coarse=(70, 12), fine=(180, 40)):
    """Horizontal brush-stroke texture in -1..1: stretched noise at two scales."""
    rng = np.random.default_rng(seed); h, w = shape; out = np.zeros(shape, np.float32)
    for (ny, nx), amp in ((coarse, 0.65), (fine, 0.35)):
        n = rng.normal(0, 1, (ny, nx)).astype(np.float32)
        img = Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += (np.asarray(img).astype(np.float32) / 128.0 - 1) * amp
    return out

PAINT = {   # per-layer painterly treatment: gradient blur, haze toward horizon, brush texture, light bloom
    "battle_sky": dict(blur=45, tex=0.05, glow=((1020, 1180), 520, GOLD_L, 0.45), sun=(1020, 1180, 105, "#fff4d8")),
    "battle_far": dict(tex=0.04, haze=(1250, 1420, SKY, 0.35)),
    "battle_mid": dict(tex=0.07, haze=(1380, 1650, hexmix(GOLD_L, SKY, 0.4), 0.22), glow=((1020, 1250), 700, GOLD_L, 0.22), depth=(1400, 0.2)),
    "night_sky": dict(blur=50, tex=0.05, sun=(1050, 560, 84, "#fbf1da")),
    "night_far": dict(tex=0.04, haze=(1250, 1380, COBALT, 0.3)),
    "night_mid": dict(tex=0.08, haze=(1360, 1700, hexmix(COBALT, COBALT_L, 0.4), 0.25), glow=((1180, 1350), 300, GOLD, 0.2), depth=(1380, 0.25)),
    "hut_back": dict(tex=0.07, glow=((750, 1950), 900, GOLD_L, 0.28)),
    "hut_mid": dict(tex=0.05),
    "river_sky": dict(blur=45, tex=0.05, glow=((380, 1180), 600, hexmix(GOLD_L, CREAM, 0.5), 0.5), sun=(380, 1180, 72, "#fff6e0")),
    "river_far": dict(tex=0.04, haze=(1200, 1360, SKY, 0.4)),
    "river_mid": dict(tex=0.07, haze=(1340, 1650, hexmix(SKY, CREAM, 0.5), 0.22), glow=((380, 1300), 700, CREAM, 0.22), depth=(1650, 0.2)),
    "ground": dict(tex=0.08, glow=((300, 300), 1400, GOLD_L, 0.25)),
}

def paint(img, name, seed=0):
    P = PAINT.get(name)
    if not P: return img
    if P.get("blur"):
        a0 = np.asarray(img).astype(np.float32)
        b = np.asarray(img.filter(ImageFilter.GaussianBlur(P["blur"]))).astype(np.float32)
        img = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), "RGBA")
    a = np.asarray(img).astype(np.float32); rgb = a[..., :3]; h, w = rgb.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if P.get("haze"):
        y0, y1, col, amt = P["haze"]
        k = np.clip(1 - (yy - y0) / max(1, (y1 - y0)), 0, 1) * (yy >= y0 - 200) * amt
        rgb[:] = rgb * (1 - k[..., None]) + _hex(col) * k[..., None]
    if P.get("glow"):
        (gx, gy), R, col, amt = P["glow"]
        k = np.exp(-(((xx - gx) ** 2 + (yy - gy) ** 2) / (R * R))) * amt
        rgb[:] = rgb + (_hex(col) - rgb) * k[..., None] * 0.8 + 12 * k[..., None]
    if P.get("depth"):
        y0, amt = P["depth"]
        k = np.clip((yy - y0) / 1000.0, 0, 1) * amt
        rgb[:] = rgb * (1 - k[..., None]) + _hex(VIOLET) * 0.35 * k[..., None]
    if P.get("sun"):
        sx_, sy_, sr, sc = P["sun"]
        d = np.sqrt((xx - sx_) ** 2 + (yy - sy_) ** 2)
        k = np.clip((sr - d) / 2.0, 0, 1)
        rgb[:] = rgb * (1 - k[..., None]) + _hex(sc) * k[..., None]
    if P.get("tex"):
        t = _brush(abs(hash(name)) % 9999 + seed, (h, w))
        rgb[:] = rgb * (1 + P["tex"] * t[..., None])
    a[..., :3] = rgb
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def _layer(name, depth, draw, blur=0.0):
    fn = os.path.join(CACHE, "set_%s.png" % name)
    if os.environ.get("CEL_CACHE") == "1" and os.path.exists(fn):
        img = Image.open(fn).convert("RGBA")
    else:
        svg = Svg(SW, SH); draw(svg)
        img = paint(svg.raster(1.0), name)
        if blur: img = img.filter(ImageFilter.GaussianBlur(blur))
        img.save(fn)
    return Layer(depth, img, blur, name)

def rect(x0, y0, x1, y1, c, op=1.0):
    return fillp(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), c, op)

def ridge(svg, y, amp, seed, color, n=9, line=True, w=3.0, x0=-50, x1=SW + 50, bottom=SH + 50, op=1.0):
    rng = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, n); ys = y - amp * rng.uniform(0.2, 1.0, n)
    top = cr(list(zip(xs, ys)))
    poly = np.vstack([top, [(x1, bottom), (x0, bottom)]])
    svg.add(fillp(poly, color, op))
    if line: svg.add(ink(top, w=w, seed=seed, wob=0.8, op=0.8))
    return top

def acacia(svg, x, y, s, seed, canopy=COBALT_D, rim=None, trunk=HAIR):
    """Umbrella acacia: forked trunk, flat layered canopy with a lit rim."""
    rng = np.random.default_rng(seed)
    tr = [(x - 6 * s, y), (x - 4 * s, y - 60 * s), (x - 30 * s, y - 120 * s), (x - 24 * s, y - 124 * s), (x + 2 * s, y - 70 * s), (x + 30 * s, y - 128 * s), (x + 36 * s, y - 124 * s), (x + 8 * s, y - 60 * s), (x + 8 * s, y)]
    svg.add(fillp(cr(tr, closed=True), trunk))
    svg.add(ink(tr, w=2.6 * max(s, 0.6), seed=seed, closed=False, op=0.9))
    for k in range(3):
        cy = y - (125 + k * 14) * s; rx = (120 - k * 30) * s; ry = 18 * s
        P = ellipse_pts(x + rng.uniform(-10, 10) * s, cy, rx, ry, 22, seed=seed + k, lump=0.12)
        svg.add(fillp(P, canopy))
        if rim:
            Q = P.copy(); Q = Q[Q[:, 1] < cy]
            if len(Q) > 3: svg.add(ink(Q, w=4 * s, seed=seed + 10 + k, color=rim, op=0.9))
        svg.add(ink(np.vstack([P, P[:1]]), w=2.4 * max(s, 0.6), seed=seed + 20 + k, op=0.85))
        svg.add(*ticks((x - rx * 0.8, cy - ry * 0.4, x + rx * 0.8, cy + ry * 0.6), int(14 * s + 4), seed + 30 + k, ln=6 * s, ang=10, spread=25, w=1.4, color=COBALT_L if not rim else rim, op=0.5))

def grass_field(svg, y0, y1, seed, base=GOLD, shade_c=GOLD_D, rows=10, ln=14, w=1.8, op=0.6):
    svg.add(rect(-50, y0, SW + 50, y1, base))
    rng = np.random.default_rng(seed)
    for r in range(rows):
        yy = y0 + (y1 - y0) * (r / rows) ** 1.6
        sc = 0.4 + 1.6 * (r / rows) ** 1.4
        x = rng.uniform(0, 30)
        while x < SW:
            svg.add(ink([(x, yy), (x + rng.uniform(-3, 3) * sc, yy - ln * sc)], w=w * (0.6 + 0.5 * sc), seed=int(rng.integers(1e9)), color=shade_c, op=op, wob=0.1, taper=0.5))
            x += rng.uniform(10, 26) * sc

def grass_tuft(svg, x, y, s, seed, col=GOLD_D, ink_c=INK, n=11):
    rng = np.random.default_rng(seed)
    for i in range(n):
        a = math.radians(-90 + rng.uniform(-38, 38)); L = s * rng.uniform(0.6, 1.0)
        bend = rng.uniform(-0.3, 0.3)
        tip = (x + math.cos(a) * L, y + math.sin(a) * L)
        mid = (x + math.cos(a) * L * 0.5 + bend * L * 0.3, y + math.sin(a) * L * 0.5)
        C = cr([(x, y), mid, tip]); nn = np.gradient(C, axis=0); nn = np.stack([-nn[:, 1], nn[:, 0]], 1); nn /= (np.hypot(nn[:, 0], nn[:, 1])[:, None] + 1e-9)
        wd = np.linspace(s * 0.05, 0.5, len(C))[:, None]
        poly = np.vstack([C + nn * wd, (C - nn * wd)[::-1]])
        svg.add(fillp(poly, col))
        svg.add(ink(C, w=2.0, seed=seed + i, color=ink_c, op=0.85, taper=0.6))

def moon(svg, x, y, r, glow=True):
    if glow:
        for k, op in enumerate((0.07, 0.1, 0.14)):
            svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%.2f"/>' % (x, y, r * (3.2 - k * 0.8), CREAM, op))
    svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, r, "#fbf1da"))
    svg.add(fillp(ellipse_pts(x + r * 0.25, y + r * 0.1, r * 0.3, r * 0.22, 10, seed=3, lump=0.2), CREAM_D, 0.5))
    svg.add(fillp(ellipse_pts(x - r * 0.35, y - r * 0.3, r * 0.15, r * 0.12, 10, seed=4, lump=0.2), CREAM_D, 0.5))
    svg.add(ink(ellipse_pts(x, y, r, r, 24), w=2.4, seed=5, closed=True, op=0.6))


# =============================================================== SET A: savannah battlefield, golden hour
def set_battle():
    def sky(svg):
        bands = [(0, SKY), (500, hexmix(SKY, GOLD_L, 0.35)), (850, hexmix(GOLD_L, CREAM, 0.4)), (1150, GOLD_L)]
        for i, (y, c) in enumerate(bands):
            svg.add(rect(-50, y, SW + 50, SH + 50, c))
        svg.add('<circle cx="%d" cy="%d" r="%d" fill="%s" fill-opacity="0.35"/>' % (1020, 1180, 260, CREAM))
        svg.add('<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (1020, 1180, 120, "#fff4d8"))
        for i in range(5):   # long flat clouds with a gold underside
            cx, cy = 200 + i * 290, 380 + (i % 3) * 140
            P = ellipse_pts(cx, cy, 160, 26, 18, seed=i, lump=0.15)
            svg.add(fillp(P, CREAM, 0.9), fillp(ellipse_pts(cx + 10, cy + 10, 140, 12, 14, seed=i + 9), GOLD_L, 0.9))
            svg.add(ink(P[P[:, 1] > cy], w=2.2, seed=40 + i, op=0.5))
    def far(svg):
        ridge(svg, 1300, 120, 11, hexmix(COBALT_L, GOLD_L, 0.35), n=8, w=2.2)
        ridge(svg, 1380, 60, 12, hexmix(COBALT_L, GOLD, 0.45), n=10, w=2.4)
        for i, x in enumerate((180, 520, 1240)):
            acacia(svg, x, 1395, 0.55, 60 + i, canopy=hexmix(COBALT, GOLD_L, 0.25), rim=None, trunk=hexmix(COBALT, GOLD_L, 0.25))
    def mid(svg):
        grass_field(svg, 1390, SH + 50, 21)
        # cool shadow streaks across the plain (cloud shadows)
        for i in range(3):
            y = 1500 + i * 260
            svg.add(fillp(cr([(-50, y), (500, y - 40), (1000, y + 10), (SW + 50, y - 50), (SW + 50, y + 40), (900, y + 80), (400, y + 50), (-50, y + 70)], closed=True), hexmix(GOLD_D, VIOLET, 0.3), 0.22))
        acacia(svg, 1180, 1520, 1.35, 70, canopy=COBALT_D, rim=GOLD_L)
        acacia(svg, 240, 1470, 1.0, 71, canopy=COBALT_D, rim=GOLD_L)
        # distant warriors: two loose lines with shields, plumes and spears at varied heights
        rng = np.random.default_rng(5)
        for row, (y0, s, n, col) in enumerate([(1425, 0.8, 11, hexmix(COBALT_D, GOLD_D, 0.3)), (1470, 1.15, 8, COBALT_D)]):
            for i in range(n):
                x = 330 + i * (760 / n) + rng.uniform(-18, 18) + row * 30; y = y0 + rng.uniform(-8, 8); h_ = rng.uniform(0.85, 1.1) * s
                body = [(x - 6 * h_, y), (x - 8 * h_, y - 34 * h_), (x - 5 * h_, y - 46 * h_), (x + 5 * h_, y - 46 * h_), (x + 8 * h_, y - 34 * h_), (x + 6 * h_, y)]
                svg.add(fillp(cr(body, closed=True), col), '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y - 53 * h_, 7 * h_, col))
                svg.add(fillp(ellipse_pts(x - 9 * h_, y - 30 * h_, 7 * h_, 17 * h_, 12), CREAM if row else hexmix(CREAM, GOLD, 0.4)), ink(ellipse_pts(x - 9 * h_, y - 30 * h_, 7 * h_, 17 * h_, 12), w=1.4, seed=300 + i + row * 20, closed=True, op=0.8))
                svg.add(ink([(x + 10 * h_, y + 4), (x + 15 * h_ + rng.uniform(-4, 4), y - 82 * h_)], w=1.8 * h_, seed=200 + i + row * 20, color=col))
                for k in (-1, 0, 1):
                    svg.add(ink([(x, y - 58 * h_), (x + k * 6 * h_, y - 74 * h_)], w=2.2 * h_, seed=260 + i * 3 + k, color=col, taper=0.6))
    def fore(svg):
        for i, x in enumerate(range(-40, SW + 80, 120)):
            grass_tuft(svg, x, SH - 120 - (i % 3) * 30, 220 + (i % 4) * 30, 300 + i)
    return [_layer("battle_sky", 0.08, sky), _layer("battle_far", 0.3, far, blur=1.2), _layer("battle_mid", 0.75, mid), _layer("battle_fore", 1.35, fore)]


# =============================================================== SET A2: same plain at night (escape run)
def set_plain_night():
    def sky(svg):
        svg.add(rect(-50, -50, SW + 50, SH + 50, COBALT_D))
        svg.add(rect(-50, 900, SW + 50, SH + 50, hexmix(COBALT_D, COBALT, 0.5)))
        svg.add(rect(-50, 1200, SW + 50, SH + 50, COBALT))
        moon(svg, 1050, 560, 90)
        rng = np.random.default_rng(3)
        for i in range(90):
            svg.add(sparkle(rng.uniform(0, SW), rng.uniform(0, 1100), rng.uniform(2, 5), color=CREAM))
    def far(svg):
        ridge(svg, 1330, 110, 31, hexmix(COBALT_D, VIOLET, 0.3), n=8, w=2.2)
        for i, x in enumerate((260, 900)):
            acacia(svg, x, 1360, 0.6, 80 + i, canopy=COBALT_D, rim=hexmix(CREAM, COBALT_L, 0.4), trunk=COBALT_D)
    def mid(svg):
        grass_field(svg, 1360, SH + 50, 41, base=hexmix(COBALT, GOLD_D, 0.25), shade_c=COBALT_D, op=0.7)
        # moonlit path
        svg.add(fillp(cr([(700, 1360), (760, 1360), (900, 1700), (1150, SH + 50), (500, SH + 50), (640, 1700)], closed=True), hexmix(COBALT_L, CREAM, 0.3), 0.22))
        acacia(svg, 200, 1600, 1.3, 90, canopy=hexmix(COBALT_D, INK, 0.3), rim=hexmix(CREAM, COBALT_L, 0.3), trunk=hexmix(COBALT_D, INK, 0.4))
        # distant Nandi homestead fire
        svg.add('<circle cx="1180" cy="1350" r="40" fill="%s" fill-opacity="0.3"/>' % GOLD, '<circle cx="1180" cy="1350" r="9" fill="%s"/>' % GOLD_L)
    def fore(svg):
        for i, x in enumerate(range(-40, SW + 80, 130)):
            grass_tuft(svg, x, SH - 120 - (i % 3) * 30, 230 + (i % 4) * 30, 400 + i, col=hexmix(COBALT_D, INK, 0.3), ink_c=INK)
    return [_layer("night_sky", 0.05, sky), _layer("night_far", 0.3, far, blur=1.0), _layer("night_mid", 0.75, mid), _layer("night_fore", 1.35, fore)]


# =============================================================== SET B: Luo hut interior, night, firelight
def set_hut():
    MUD, MUD_D = hexmix(GOLD_D, SKIN, 0.35), hexmix(GOLD_D, COBALT_D, 0.55)
    def back(svg):
        svg.add(rect(-50, -50, SW + 50, SH + 50, MUD_D))
        # curved mud wall with plaster smears
        svg.add(fillp(cr([(-50, 500), (SW / 2, 420), (SW + 50, 500), (SW + 50, 1700), (-50, 1700)], closed=True), MUD))
        svg.add(*crack(300, 900, 1, length=120, ang=70), *crack(1200, 1000, 2, length=90, ang=100))
        svg.add(*ticks((0, 520, SW, 1650), 260, 9, ln=10, ang=0, spread=10, w=1.6, color=FINE, op=0.35, curve=0.2))
        # firelight pool on the wall (hard-edged warm ellipse) and cool shadow edges
        svg.add(fillp(ellipse_pts(SW / 2, 1200, 620, 520, 30), hexmix(MUD, GOLD_L, 0.45), 0.9))
        svg.add(fillp(ellipse_pts(SW / 2, 1250, 380, 330, 30), hexmix(MUD, GOLD_L, 0.65), 0.8))
        svg.add(fillp(np.array([(-50, 400), (260, 400), (120, 1700), (-50, 1700)]), COBALT_D, 0.55))
        svg.add(fillp(np.array([(SW + 50, 400), (SW - 240, 400), (SW - 110, 1700), (SW + 50, 1700)]), COBALT_D, 0.55))
        # doorway with night sky + moon, and the moonlight shaft falling across the floor
        door = cr([(980, 1700), (970, 1080), (1060, 980), (1160, 1080), (1150, 1700)], closed=True)
        svg.add(fillp(door, COBALT_D)); moon(svg, 1080, 1120, 28, glow=False)
        for i in range(10): svg.add(sparkle(990 + (i * 37) % 160, 1180 + (i * 53) % 300, 2.5, color=CREAM))
        svg.add(ink(door, w=5, seed=7, op=0.95))
        # shelf with pots and gourds
        svg.add(rect(150, 980, 620, 1000, HAIR), ink([(150, 980), (620, 980)], w=3, seed=8))
        for i, (x, r, c) in enumerate([(220, 46, SKIN_D), (330, 36, GOLD_D), (430, 52, RED_D), (540, 34, CREAM_D)]):
            P = cr([(x - r, 980), (x - r * 1.1, 980 - r), (x - r * 0.35, 980 - r * 1.9), (x + r * 0.35, 980 - r * 1.9), (x + r * 1.1, 980 - r), (x + r, 980)], closed=True)
            svg.add(fillp(P, c), fillp(np.vstack([P[P[:, 0] > x]]), VIOLET, 0.3), ink(P, w=2.8, seed=20 + i, closed=True))
            svg.add(sparkle(x - r * 0.5, 980 - r * 1.3, 5, color=GOLD_L))
        # hanging shield + spears on the wall (Luanda's)
        sh = ellipse_pts(330, 1260, 90, 190, 28)
        svg.add(fillp(sh, CREAM), fillp(ellipse_pts(330, 1260, 50, 150, 20), RED), ink(sh, w=4, seed=30, closed=True))
        svg.add(*dash_rows((260, 1080, 400, 1440), 31, gap=14, dash=5, slant=90, color=FINE, op=0.4))
        for i in range(2):
            svg.add(ink([(470 + i * 30, 1500), (520 + i * 30, 920)], w=5, seed=40 + i, color=HAIR))
            svg.add(fillp(np.array([(520 + i * 30, 920), (510 + i * 30, 870), (528 + i * 30, 800), (540 + i * 30, 870)]), CREAM_D), ink([(520 + i * 30, 920), (528 + i * 30, 800)], w=2, seed=50 + i))
        # thatch underside: rafters + straw ticks
        svg.add(fillp(cr([(-50, -50), (SW + 50, -50), (SW + 50, 520), (SW / 2, 430), (-50, 520)], closed=True), hexmix(GOLD_D, INK, 0.45)))
        for i in range(-6, 7):
            svg.add(ink([(SW / 2, -200), (SW / 2 + i * 160, 520)], w=7, seed=60 + i, color=HAIR, op=0.95))
        svg.add(*ticks((0, 0, SW, 500), 500, 61, ln=18, ang=70, spread=30, w=1.6, color=GOLD_D, op=0.6))
        # floor
        svg.add(fillp(cr([(-50, 1700), (SW + 50, 1700), (SW + 50, SH + 50), (-50, SH + 50)], closed=True), hexmix(MUD_D, MUD, 0.4)))
        svg.add(fillp(np.array([(1000, 1700), (1130, 1700), (1500, SH + 50), (700, SH + 50)]), hexmix(COBALT_L, CREAM, 0.3), 0.35))
        svg.add(fillp(ellipse_pts(SW / 2, 1950, 700, 220, 30), hexmix(MUD, GOLD_L, 0.4), 0.7))
        svg.add(*ticks((0, 1720, SW, SH), 200, 70, ln=9, ang=0, spread=8, w=1.5, color=FINE, op=0.35))
    def mid(svg):
        # sleeping hide on the floor
        P = cr([(200, 1900), (640, 1860), (720, 2040), (260, 2100)], closed=True)
        svg.add(fillp(P, CREAM_D), *dash_rows((200, 1860, 720, 2100), 80, gap=13, dash=5, slant=60, color=FINE, op=0.4), ink(P, w=3.4, seed=81, closed=True))
        # hearth stones
        for i in range(5):
            a = i / 5 * 2 * math.pi
            P = ellipse_pts(SW / 2 + 110 * math.cos(a), 2050 + 30 * math.sin(a), 42, 26, 12, seed=90 + i, lump=0.15)
            svg.add(fillp(P, hexmix(COBALT, CREAM_D, 0.4)), fillp(P[P[:, 1] < P[:, 1].mean()], GOLD_L, 0.5), ink(P, w=3, seed=95 + i, closed=True))
    return [_layer("hut_back", 0.55, back), _layer("hut_mid", 0.85, mid)]

def fire(svg, x, y, s, t, seed=0):
    """Animated cel fire: three flame tongues that flicker with t."""
    rng = np.random.default_rng(seed)
    for k, (col, sc) in enumerate([(RED, 1.0), (GOLD, 0.72), (CREAM, 0.42)]):
        pts = [(x - 60 * s * sc, y)]
        for j in range(5):
            ph = t * (7 + j) + j * 1.7 + k
            hx = x + (-45 + j * 22) * s * sc + math.sin(ph) * 6 * s
            hy = y - (110 + 60 * math.sin(j * 1.3 + 0.5) ** 2) * s * sc - math.sin(ph * 1.3) * 18 * s * sc
            pts += [(hx, hy), (x + (-35 + j * 22) * s * sc, y - 40 * s * sc)]
        pts += [(x + 60 * s * sc, y)]
        P = cr(pts, closed=True)
        svg.add(fillp(P, col))
        if k == 0: svg.add(ink(P, w=3.0, seed=seed + 1, closed=True, op=0.9))
    for j in range(6):   # embers
        ph = (t * 0.6 + j * 0.17) % 1
        ex = x + math.sin(j * 2.1 + t * 2) * 50 * s; ey = y - 120 * s - ph * 400 * s
        svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%.2f"/>' % (ex, ey, 3.5 * s * (1 - ph), GOLD_L, 1 - ph))


# =============================================================== SET C: Sondu river rock, dawn
def set_river():
    ROCK, ROCK_D, ROCK_L = hexmix(COBALT_L, CREAM_D, 0.45), hexmix(COBALT, VIOLET, 0.35), hexmix(CREAM, COBALT_L, 0.25)
    def sky(svg):
        for y, c in [(0, hexmix(COBALT_L, SKY, 0.4)), (500, SKY), (850, hexmix(SKY, CREAM, 0.6)), (1100, hexmix(CREAM, GOLD_L, 0.45))]:
            svg.add(rect(-50, y, SW + 50, SH + 50, c))
        svg.add('<circle cx="380" cy="1180" r="200" fill="%s" fill-opacity="0.35"/>' % CREAM, '<circle cx="380" cy="1180" r="80" fill="#fff6e0"/>')
        for i in range(4):
            P = ellipse_pts(300 + i * 330, 520 + (i % 2) * 160, 180, 22, 16, seed=i + 30, lump=0.15)
            svg.add(fillp(P, CREAM, 0.85), fillp(ellipse_pts(300 + i * 330 + 10, 532 + (i % 2) * 160, 160, 9, 14, seed=i), GOLD_L, 0.7))
    def far(svg):
        ridge(svg, 1240, 100, 51, hexmix(COBALT_L, SKY, 0.3), n=8, w=2)
        ridge(svg, 1300, 50, 52, hexmix(COBALT_L, COBALT, 0.3), n=12, w=2.2)
        # treeline
        rng = np.random.default_rng(53)
        for i in range(30):
            x = i * 52 + rng.uniform(-10, 10); r = rng.uniform(28, 50)
            P = ellipse_pts(x, 1310 - r * 0.5, r, r * 0.8, 14, seed=i, lump=0.15)
            svg.add(fillp(P, hexmix(COBALT, COBALT_D, 0.4)))
        svg.add(rect(-50, 1310, SW + 50, 1350, hexmix(COBALT, COBALT_D, 0.4)))
    def mid(svg):
        # river: bands of water with ripple dashes and dawn reflections
        svg.add(rect(-50, 1340, SW + 50, SH + 50, hexmix(COBALT, COBALT_L, 0.4)))
        svg.add(fillp(np.array([(300, 1340), (460, 1340), (620, SH + 50), (140, SH + 50)]), CREAM, 0.35))
        rng = np.random.default_rng(54)
        for r in range(24):
            y = 1360 + (r / 24) ** 1.5 * 1150
            for j in range(int(6 + r * 0.6)):
                x = rng.uniform(0, SW); L = 20 + r * 4
                svg.add(ink([(x, y), (x + L, y + rng.uniform(-1, 1))], w=1.4 + r * 0.1, seed=int(rng.integers(1e9)), color=CREAM if rng.random() < 0.5 else COBALT_D, op=0.6, wob=0.2, taper=0.45))
        # far bank + near bank with reeds
        svg.add(fillp(cr([(-50, 1700), (400, 1640), (900, 1660), (SW + 50, 1620), (SW + 50, SH + 50), (-50, SH + 50)], closed=True), hexmix(GOLD_D, COBALT_D, 0.35)))
        svg.add(ink(cr([(-50, 1700), (400, 1640), (900, 1660), (SW + 50, 1620)]), w=3.4, seed=55))
        svg.add(*ticks((0, 1660, SW, SH), 300, 56, ln=12, ang=-80, spread=15, w=1.6, color=GOLD_D, op=0.6))
        # THE ROCK: a long boulder shaped like a fallen man (head, shoulder, body)
        R = cr([(250, 1705), (262, 1630), (300, 1585), (350, 1572), (395, 1590), (420, 1620), (470, 1600), (540, 1560), (640, 1545), (800, 1550), (950, 1530), (1090, 1555), (1190, 1620), (1235, 1705)], closed=True)
        svg.add(fillp(R, ROCK))
        cid = svg.clip(pathd(R))
        svg.clipped(cid, [fillp(cr([(200, 1650), (500, 1640), (900, 1625), (1300, 1640), (1300, 1800), (200, 1800)], closed=True), ROCK_D, 0.8),
                          fillp(cr([(290, 1600), (350, 1578), (390, 1600), (470, 1610), (560, 1570), (800, 1560), (960, 1540), (1080, 1565), (960, 1572), (700, 1580), (480, 1630), (360, 1620)], closed=True), ROCK_L, 0.9)] +
                      crack(330, 1640, 66, length=50, ang=60) + crack(560, 1575, 61, length=90, ang=95) + crack(820, 1555, 62, length=110, ang=80) + crack(1050, 1565, 63, length=80, ang=110) +
                      dots((250, 1530, 1240, 1705), 300, 64, r=1.6, color=FINE, op=0.45))
        svg.add(ink(R, w=5, seed=65, closed=True))
        # water lapping at the rock
        for i in range(6):
            svg.add(ink([(300 + i * 160, 1705 + (i % 2) * 6), (380 + i * 160, 1700)], w=3, seed=70 + i, color=CREAM, op=0.9))
    def fore(svg):
        rng = np.random.default_rng(80)
        for i in range(16):
            x = i * 100 + rng.uniform(-20, 20); y = SH - 60
            for j in range(4):
                a = math.radians(-90 + rng.uniform(-14, 14)); L = rng.uniform(380, 620)
                tip = (x + math.cos(a) * L, y + math.sin(a) * L)
                svg.add(ink([(x, y), ((x + tip[0]) / 2 + rng.uniform(-15, 15), (y + tip[1]) / 2), tip], w=9, seed=int(rng.integers(1e9)), color=hexmix(COBALT_D, INK, 0.3), taper=0.5, wob=0.6))
            # reed head
            svg.add(fillp(ellipse_pts(tip[0], tip[1] + 30, 9, 40, 10, rot=0.05), hexmix(GOLD_D, INK, 0.4)))
    return [_layer("river_sky", 0.05, sky), _layer("river_far", 0.3, far, blur=1.4), _layer("river_mid", 0.8, mid), _layer("river_fore", 1.4, fore, blur=2.0)]


# =============================================================== SET D: top-down grass (shadow + spear insert)
def set_ground():
    def g(svg):
        svg.add(rect(-50, -50, SW + 50, SH + 50, GOLD))
        rng = np.random.default_rng(91)
        for i in range(1800):
            x, y = rng.uniform(0, SW), rng.uniform(0, SH)
            a = rng.uniform(-0.6, 0.6) + 0.9; L = rng.uniform(14, 30)
            svg.add(ink([(x, y), (x + math.cos(a) * L, y - math.sin(a) * L)], w=2.2, seed=i, color=GOLD_D if i % 3 else INK, op=0.6 if i % 3 else 0.35, wob=0.1, taper=0.5))
        for i in range(60):
            x, y = rng.uniform(0, SW), rng.uniform(0, SH)
            svg.add(fillp(ellipse_pts(x, y, rng.uniform(8, 18), rng.uniform(5, 10), 10, seed=i, lump=0.2), GOLD_L, 0.8))
    return [_layer("ground", 1.0, g)]


SETS = {"ground": set_ground, "battle": set_battle, "night": set_plain_night, "hut": set_hut, "river": set_river}

def flat(name, t=0.0):
    """Flattened set at camera rest (for design sheet / tests)."""
    layers = SETS[name]()
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 255))
    for L in layers:
        img.alpha_composite(L.img)
    if name == "hut":
        svg = Svg(SW, SH); fire(svg, SW / 2, 2040, 1.2, t); img.alpha_composite(svg.raster(1.0))
    return img.crop((OX, OY, OX + W, OY + H))
