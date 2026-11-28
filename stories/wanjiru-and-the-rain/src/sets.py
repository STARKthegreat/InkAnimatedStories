"""Sets in depth layers (sky, back, mid, fore). Two flat light tones split by hard diagonals.
village (dry / storm / green) shares one drawing so the same place can be seen before and after the rain."""
import os
from rig import *
from kit import _normals
from PIL import ImageFilter
from cast import barbed

SW, SH = 1500, 2500
LZ = 1.4

class Layer:
    def __init__(self, img, depth):
        self.img = img; self.depth = depth; self._blur = {}
    def blurred(self, r):
        if r not in self._blur:
            self._blur[r] = self.img.filter(ImageFilter.GaussianBlur(r * LZ))
        return self._blur[r]

def layer(name, fn, depth, z=LZ):
    path = os.path.join(CACHE, "set_" + name + ".png")
    if os.environ.get("CEL_CACHE") == "1" and os.path.exists(path):
        return Layer(Image.open(path).convert("RGBA"), depth)
    svg = Svg(SW, SH); fn(svg); img = svg.raster(z)
    tmp = "%s.%d.tmp.png" % (path, os.getpid()); img.save(tmp); os.replace(tmp, path)
    return Layer(img, depth)

def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

MODES = {
    # sky, wall(lit, shade), thatch(lit, shade), ground(lit, shade)
    "dry":   dict(sky=SKY, wl=GOLD, ws=shade(GOLD, 0.45), tl=GOLD_D, ts=shade(GOLD_D, 0.5), gl=GOLD, gs=shade(GOLD, 0.45), hill=GOLD_D, hills=shade(GOLD_D, 0.5)),
    "storm": dict(sky=COBALT_D, wl=COBALT_L, ws=COBALT_D, tl=COBALT, ts=hexmix(COBALT_D, INK, 0.35), gl=shade(GOLD_D, 0.3), gs=hexmix(COBALT_D, INK, 0.2), hill=COBALT, hills=COBALT_D),
    "green": dict(sky=hexmix(SKY, COBALT_L, 0.45), wl=GOLD, ws=shade(GOLD, 0.45), tl=GOLD_D, ts=shade(GOLD_D, 0.5), gl=GREEN, gs=GREEN_D, hill=GREEN, hills=GREEN_D),
}

def mountain(svg, x, y, s, mode, seed):
    """Twin-peaked mountain (Mount Kenya's distant silhouette)."""
    m = MODES[mode]
    pts = [(-340, 0), (-250, -70), (-170, -120), (-100, -250), (-50, -300), (-10, -250), (20, -340), (60, -440), (110, -330), (150, -270), (190, -300), (260, -200), (360, -120), (480, -50), (600, 0)]
    P = [(x + px * s, y + py * s) for px, py in pts]
    col = COBALT_L if mode != "storm" else COBALT
    blob(svg, P, col, seed, shade_poly=halfplane((x + 40 * s, y - 300 * s), 78), shade_col=COBALT if mode != "storm" else COBALT_D, line=4.0,
         extra=lambda c: ticks((x - 340 * s, y - 440 * s, x + 600 * s, y), 70, seed + 1, ln=8, ang=-60, w=1.7, op=0.5))
    snow = [(x + 60 * s - 74 * s, y - 330 * s), (x + 60 * s, y - 440 * s), (x + 60 * s + 56 * s, y - 330 * s), (x + 60 * s + 20 * s, y - 360 * s), (x + 60 * s - 30 * s, y - 346 * s)]
    sn2 = [(x - 50 * s - 40 * s, y - 262 * s), (x - 50 * s, y - 300 * s), (x - 50 * s + 38 * s, y - 252 * s), (x - 50 * s, y - 270 * s)]
    for k, Pp in enumerate((snow, sn2)):
        blob(svg, Pp, CREAM, seed + 5 + k, shade_poly=halfplane(Pp[1], 78), shade_col=CREAM_D, line=3.0)

def hut(svg, x, y, s, mode, seed, door=True):
    m = MODES[mode]
    w, h = 120 * s, 170 * s
    wall = [(x - w, y), (x + w, y), (x + w * 0.94, y - h), (x - w * 0.94, y - h)]
    def tex(cid):
        e = [fillp(halfplane((x - w * 0.1, y - h), 100), m["ws"])]
        e += ticks((x - w, y - h, x + w, y), int(60 * s), seed + 1, ln=7, ang=10, spread=40, w=1.7, op=0.45)
        e += dots((x - w, y - h, x + w, y), int(40 * s), seed + 2, r=1.8, op=0.5)
        e += [ink([(x - w, y - h * 0.55), (x, y - h * 0.5), (x + w, y - h * 0.58)], w=2.2, seed=seed + 3, color=FINE, op=0.5)]
        return e
    blob(svg, wall, m["wl"], seed, extra=tex, line=4.4, pieces=3)
    if door:
        d_ = [(x - 36 * s, y), (x - 36 * s, y - 90 * s), (x - 20 * s, y - 118 * s), (x + 20 * s, y - 118 * s), (x + 36 * s, y - 90 * s), (x + 36 * s, y)]
        blob(svg, d_, MOUTH if mode != "storm" else INK, seed + 4, line=3.6)
    # painted band
    svg.add(*[fillp(np.array([(x - w * 0.9 + k * 40 * s, y - h * 0.3), (x - w * 0.9 + k * 40 * s + 20 * s, y - h * 0.3 - 14 * s), (x - w * 0.9 + k * 40 * s + 40 * s, y - h * 0.3), (x - w * 0.9 + k * 40 * s + 20 * s, y - h * 0.3 + 14 * s)]), [CREAM, COBALT, GREEN][k % 3], 0.9) for k in range(int(w * 1.8 / (40 * s)))] if mode != "storm" else [])
    roof = [(x - w * 1.28, y - h + 8 * s), (x - w * 0.4, y - h - 90 * s), (x, y - h - 180 * s), (x + w * 0.4, y - h - 90 * s), (x + w * 1.28, y - h + 8 * s)]
    def rtex(cid):
        e = [fillp(halfplane((x - w * 0.05, y - h - 100 * s), 100), m["ts"])]
        e += dash_rows((x - w * 1.3, y - h - 190 * s, x + w * 1.3, y - h + 20 * s), seed + 6, gap=int(14 * s) + 6, dash=int(10 * s) + 4, slant=75, color=INK, op=0.55, w=2.0)
        return e
    blob(svg, roof, m["tl"], seed + 5, extra=rtex, line=4.6, pieces=3)
    svg.add(ink([(x - w * 1.28, y - h + 8 * s), (x - w * 0.4, y - h + 20 * s), (x + w * 0.5, y - h + 18 * s), (x + w * 1.28, y - h + 8 * s)], w=5, seed=seed + 7))
    svg.add(sparkle(x + w * 0.2, y - h - 70 * s, 9 * s)) if mode == "dry" else None

def acacia(svg, x, y, s, mode, seed, dead=True):
    m = MODES[mode]
    trunk = [(x - 16 * s, y), (x - 10 * s, y - 220 * s), (x - 70 * s, y - 330 * s), (x - 20 * s, y - 280 * s), (x + 8 * s, y - 420 * s), (x + 30 * s, y - 280 * s), (x + 90 * s, y - 340 * s), (x + 30 * s, y - 220 * s), (x + 16 * s, y)]
    col = GOLD_D if mode != "storm" else COBALT_D
    blob(svg, trunk, col, seed, shade_poly=halfplane((x, y), 262), shade_col=hexmix(col, INK, 0.45), line=4.4, pieces=3,
         extra=lambda c: ticks((x - 90 * s, y - 430 * s, x + 90 * s, y), 24, seed + 1, ln=8, ang=95, w=1.6, op=0.6))
    for k, (dx, dy) in enumerate([(-70, -330), (90, -340), (8, -420)]):
        for j in range(3):
            svg.add(ink([(x + dx * s, y + dy * s), (x + (dx + (j - 1) * 34) * s, y + (dy - 40 - j * 8) * s)], w=5 * s + 2, seed=seed + 10 + k * 3 + j, color=col, taper=0.5))
    if not dead:
        crown = ellipse_pts(x + 6 * s, y - 380 * s, 170 * s, 46 * s, 18, seed=seed, lump=0.08)
        blob(svg, crown, GREEN if mode == "green" else GREEN_D, seed + 30, shade_poly=halfplane((x, y - 380 * s), 262), shade_col=GREEN_D, line=4.0)

def granary(svg, x, y, s, mode, seed):
    m = MODES[mode]
    for k, lx in enumerate([x - 54 * s, x + 54 * s]):
        blob(svg, capsule((lx, y), (lx, y - 70 * s), 14 * s, 12 * s), GOLD_D if mode != "storm" else COBALT_D, seed + k, line=3.0)
    body = ellipse_pts(x, y - 140 * s, 82 * s, 82 * s, 18, seed=seed, lump=0.03)
    blob(svg, body, m["wl"], seed + 3, shade_poly=halfplane((x, y - 140 * s), 100), shade_col=m["ws"], line=4.0,
         extra=lambda c: [ink([(x - 82 * s, y - 140 * s + k * 26 * s), (x, y - 128 * s + k * 26 * s), (x + 82 * s, y - 140 * s + k * 26 * s)], w=2.2, seed=seed + 5 + k, color=FINE, op=0.6) for k in range(-3, 4)])
    roof = [(x - 104 * s, y - 190 * s), (x, y - 290 * s), (x + 104 * s, y - 190 * s)]
    blob(svg, roof, m["tl"], seed + 20, shade_poly=halfplane((x, y - 240 * s), 100), shade_col=m["ts"], line=4.0, extra=dash_rows((x - 110 * s, y - 290 * s, x + 110 * s, y - 190 * s), seed + 21, gap=12, dash=9, slant=75, color=INK, op=0.5, w=2.0))

def ground(svg, y0, mode, seed, cracks=True):
    m = MODES[mode]
    g = [(0, y0), (360, y0 - 18), (800, y0 + 6), (1160, y0 - 24), (1500, y0 - 6), (1500, SH), (0, SH)]
    def tex(cid):
        e = [fillp(np.array([(0, y0 + 760), (980, SH), (0, SH)]), m["gs"])]
        if mode == "dry":
            rng = np.random.default_rng(seed + 9)
            for k in range(16):
                e += crack(rng.uniform(40, 1460), rng.uniform(y0 + 30, SH - 100), seed + 100 + k, rng.uniform(120, 300), rng.uniform(0, 180), 2, 3.4, INK, 0.9)
            e += dots((0, y0, SW, SH), 700, seed + 20, r=1.8, op=0.5)
            e += ticks((0, y0, SW, SH), 240, seed + 21, ln=8, ang=10, spread=40, w=1.7, op=0.45)
        elif mode == "storm":
            e += dots((0, y0, SW, SH), 400, seed + 22, r=2.0, color=COBALT_L, op=0.6)
            rng = np.random.default_rng(seed + 23)
            for k in range(11):
                cx, cy = rng.uniform(60, 1440), rng.uniform(y0 + 120, SH - 80); rx = rng.uniform(70, 190)
                e += [fillp(ellipse_pts(cx, cy, rx, rx * 0.22, 16, seed=k), COBALT_L), ink(ellipse_pts(cx, cy, rx, rx * 0.22, 16, seed=k), w=3, closed=True, seed=seed + 24 + k)]
        else:
            rng = np.random.default_rng(seed + 25)
            for k in range(260):
                x, y = rng.uniform(0, SW), rng.uniform(y0, SH)
                for j in range(3):
                    e.append(ink([(x, y), (x + (j - 1) * 6, y - rng.uniform(14, 34))], w=2.6, seed=seed + 26 + k * 3 + j, color=GREEN_L if (k + j) % 2 else GREEN_D, taper=0.5, op=0.9))
            e += [fillp(ellipse_pts(rng.uniform(100, 1400), rng.uniform(y0 + 200, SH - 100), 5, 5, 6), [CREAM, GOLD_L, COBALT_L][k % 3]) for k in range(90)]
        return e
    blob(svg, g, m["gl"], seed, extra=tex, line=4.2)

def build_village(mode):
    m = MODES[mode]
    def sky(svg):
        svg.add(fillp(rect(0, 0, SW, SH), m["sky"]))
        if mode == "dry":
            svg.add('<circle cx="1100" cy="360" r="240" fill="%s" fill-opacity="0.28"/>' % CREAM)
            svg.add('<circle cx="1100" cy="360" r="150" fill="%s" fill-opacity="0.5"/>' % CREAM)
            svg.add('<circle cx="1100" cy="360" r="86" fill="%s"/>' % "#fff6dc")
            for k in range(7):   # heat shimmer bands
                svg.add(ink([(0, 880 + k * 36), (400, 872 + k * 36), (800, 884 + k * 36), (1500, 876 + k * 36)], w=3, seed=60 + k, color=GOLD_L, op=0.35))
        elif mode == "storm":
            rng = np.random.default_rng(77)
            for k in range(9):
                cx, cy = rng.uniform(-100, 1600), rng.uniform(60, 880); w = rng.uniform(380, 620)
                pts = [(cx - w / 2, cy + 90)] + [(cx - w / 2 + w * j / 8, cy - rng.uniform(20, 140)) for j in range(1, 8)] + [(cx + w / 2, cy + 90)]
                blob(svg, pts, COBALT if k % 2 else VIOLET, 80 + k, shade_poly=halfplane((cx, cy + 20), 0), shade_col=hexmix(COBALT_D, INK, 0.3), line=3.6)
        else:
            svg.add('<circle cx="380" cy="360" r="220" fill="%s" fill-opacity="0.25"/>' % CREAM)
            svg.add('<circle cx="380" cy="360" r="80" fill="%s"/>' % "#fff6dc")
            rng = np.random.default_rng(78)
            for k in range(6):
                cx, cy = rng.uniform(0, 1500), rng.uniform(120, 760); w = rng.uniform(220, 420)
                pts = [(cx - w / 2, cy + 40)] + [(cx - w / 2 + w * j / 6, cy - rng.uniform(10, 70)) for j in range(1, 6)] + [(cx + w / 2, cy + 40)]
                blob(svg, pts, CREAM, 90 + k, shade_poly=halfplane((cx, cy + 16), 0), shade_col=CREAM_D, line=3.2)
    def back(svg):
        mountain(svg, 360, 1080, 1.05, mode, 100)
        hill = [(-40, 1180), (300, 1100), (700, 1140), (1100, 1090), (1560, 1150), (1560, 1400), (-40, 1400)]
        blob(svg, hill, m["hill"], 110, shade_poly=halfplane((900, 1100), 100), shade_col=m["hills"], line=3.8,
             extra=lambda c: ticks((0, 1090, SW, 1400), 80, 111, ln=8, ang=-70, w=1.6, op=0.5))
        acacia(svg, 1240, 1250, 0.7, mode, 120, dead=(mode != "green"))
        for k, (hx, hy, hs) in enumerate([(160, 1290, 0.55), (560, 1270, 0.5), (900, 1296, 0.6)]):
            hut(svg, hx, hy, hs, mode, 130 + k * 20)
    def mid(svg):
        ground(svg, 1360, mode, 150)
        hut(svg, 250, 1560, 1.15, mode, 200)
        hut(svg, 1230, 1520, 1.0, mode, 230)
        granary(svg, 760, 1480, 0.85, mode, 260)
        acacia(svg, 60, 1640, 0.9, mode, 280, dead=(mode != "green"))
        if mode == "dry":
            for k in range(3):   # dry grass tufts
                for j in range(6):
                    svg.add(ink([(500 + k * 260, 1700), (500 + k * 260 + (j - 3) * 14, 1640 - j % 2 * 14)], w=4, seed=290 + k * 7 + j, color=GOLD_D, taper=0.5))
    def fore(svg):
        if mode == "dry":
            for k, (x, y, w, h) in enumerate([(-40, 2250, 360, 280), (1180, 2300, 420, 260)]):
                rock = [(x, y + h), (x + w * 0.1, y + h * 0.3), (x + w * 0.45, y), (x + w * 0.8, y + h * 0.2), (x + w, y + h)]
                blob(svg, rock, GOLD_D, 300 + k, shade_poly=halfplane((x + w * 0.45, y), 70), shade_col=shade(GOLD_D, 0.5), line=4.6,
                     extra=lambda c, x=x, y=y, w=w, h=h, k=k: crack(x + w * 0.45, y + 20, 310 + k, 120, 95, 2, 2.6) + dots((x, y, x + w, y + h), 30, 320 + k, r=2))
            for k in range(14):
                x = 300 + k * 70; y = 2430 + (k % 3) * 20
                for j in range(5):
                    a = -1.57 + (j - 2) * 0.3
                    svg.add(ink([(x, y), (x + 40 * math.cos(a) + j * 3, y + 50 * math.sin(a))], w=3.4, seed=340 + k * 7 + j, color=GOLD_D))
        elif mode == "storm":
            for k, (x, y, w, h) in enumerate([(-40, 2260, 360, 270), (1180, 2300, 420, 250)]):
                rock = [(x, y + h), (x + w * 0.1, y + h * 0.3), (x + w * 0.45, y), (x + w * 0.8, y + h * 0.2), (x + w, y + h)]
                blob(svg, rock, COBALT, 350 + k, shade_poly=halfplane((x + w * 0.45, y), 70), shade_col=COBALT_D, line=4.6)
        else:
            for k in range(26):
                x = -20 + k * 62; y = 2480
                for j in range(5):
                    svg.add(ink([(x, y), (x + (j - 2) * 14, y - 90 - (k * j) % 50)], w=6, seed=360 + k * 7 + j, color=GREEN if (k + j) % 2 else GREEN_L, taper=0.5))
            for k in range(8):
                svg.add(fillp(ellipse_pts(120 + k * 180, 2380 - (k % 3) * 30, 12, 12, 8), [CREAM, GOLD_L][k % 2]), ink(ellipse_pts(120 + k * 180, 2380 - (k % 3) * 30, 12, 12, 8), w=2.4, closed=True, seed=380 + k))
    return [layer("village_%s_sky" % mode, sky, 0.15), layer("village_%s_back" % mode, back, 0.45), layer("village_%s_mid" % mode, mid, 1.0), layer("village_%s_fore" % mode, fore, 1.35)]

def build_riverbed():
    mode = "dry"; m = MODES[mode]
    def sky(svg):
        svg.add(fillp(rect(0, 0, SW, SH), SKY))
        svg.add('<circle cx="380" cy="380" r="240" fill="%s" fill-opacity="0.28"/>' % CREAM)
        svg.add('<circle cx="380" cy="380" r="150" fill="%s" fill-opacity="0.5"/>' % CREAM)
        svg.add('<circle cx="380" cy="380" r="86" fill="%s"/>' % "#fff6dc")
    def back(svg):
        mountain(svg, 1000, 1060, 0.95, mode, 400)
        bank = [(-40, 1160), (400, 1120), (900, 1150), (1560, 1100), (1560, 1330), (-40, 1330)]
        blob(svg, bank, GOLD_D, 410, shade_poly=halfplane((700, 1150), 100), shade_col=shade(GOLD_D, 0.5), line=4.0, extra=lambda c: ticks((0, 1110, SW, 1330), 70, 411, ln=8, ang=-70, w=1.6, op=0.5))
        acacia(svg, 220, 1320, 0.8, mode, 420); acacia(svg, 1320, 1300, 0.65, mode, 440)
    def mid(svg):
        bed = [(0, 1340), (500, 1310), (1000, 1340), (1500, 1300), (1500, SH), (0, SH)]
        def tex(cid):
            e = [fillp(np.array([(0, 1900), (1100, SH), (0, SH)]), m["gs"])]
            rng = np.random.default_rng(460)
            for k in range(46):   # branching mud cracks
                e += crack(rng.uniform(0, 1500), rng.uniform(1380, SH - 40), 470 + k, rng.uniform(140, 340), rng.uniform(0, 180), 2, 4.0, INK, 0.92)
            for k in range(34):   # curled plate edges: a short lit lip beside each crack
                x, y = rng.uniform(0, 1500), rng.uniform(1400, SH)
                e.append(ink([(x, y), (x + 40, y + 8), (x + 84, y + 2)], w=5, seed=520 + k, color=GOLD_L, op=0.9, taper=0.5))
            e += dots((0, 1340, SW, SH), 500, 461, r=1.8, op=0.5)
            return e
        blob(svg, bed, GOLD, 450, extra=tex, line=4.2)
        # a thin dry channel winding through
        ch = cr([(-40, 1560), (400, 1500), (760, 1560), (1100, 1500), (1560, 1560)])
        svg.add(ink(ch, w=40, seed=480, color=shade(GOLD, 0.5), op=0.9, wob=2.0, taper=0.0), ink(ch, w=6, seed=481, color=INK, op=0.8, wob=1.5, taper=0.0))
    def fore(svg):
        for k, (x, y, w, h) in enumerate([(-40, 2260, 360, 270), (1180, 2300, 420, 250)]):
            rock = [(x, y + h), (x + w * 0.1, y + h * 0.3), (x + w * 0.45, y), (x + w * 0.8, y + h * 0.2), (x + w, y + h)]
            blob(svg, rock, GOLD_D, 490 + k, shade_poly=halfplane((x + w * 0.45, y), 70), shade_col=shade(GOLD_D, 0.5), line=4.6, extra=lambda c, x=x, y=y, w=w: crack(x + w * 0.45, y + 20, 495, 120, 95, 2, 2.6))
    return [layer("river_sky", sky, 0.15), layer("river_back", back, 0.45), layer("river_mid", mid, 1.0), layer("river_fore", fore, 1.35)]

def build_all():
    return {"village_dry": build_village("dry"), "village_storm": build_village("storm"), "village_green": build_village("green"), "riverbed": build_riverbed()}
