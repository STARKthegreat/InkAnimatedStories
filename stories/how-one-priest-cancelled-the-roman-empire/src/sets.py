"""Sets in depth layers (sky, back, mid, fore). Two flat light tones split by hard diagonals."""
import os
from rig import *
from kit import _normals
from PIL import ImageFilter

SW, SH = 1500, 2500   # every set's world size
LZ = 1.4              # raster zoom for set layers

class Layer:
    def __init__(self, img, depth):
        self.img = img; self.depth = depth; self._blur = {}
    def blurred(self, r):
        if r not in self._blur:
            self._blur[r] = self.img.filter(ImageFilter.GaussianBlur(r * LZ))
        return self._blur[r]

_sets = {}
def layer(name, fn, depth, z=LZ):
    key = name
    path = os.path.join(CACHE, "set_" + name + ".png")
    if os.environ.get("CEL_CACHE") == "1" and os.path.exists(path):
        return Layer(Image.open(path).convert("RGBA"), depth)
    svg = Svg(SW, SH); fn(svg); img = svg.raster(z); tmp = "%s.%d.tmp.png" % (path, os.getpid()); img.save(tmp); os.replace(tmp, path)
    return Layer(img, depth)

def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

def clouds(svg, seed, n=5, y0=150, y1=700, night=False):
    rng = np.random.default_rng(seed)
    for k in range(n):
        cx, cy = rng.uniform(0, SW), rng.uniform(y0, y1); w = rng.uniform(160, 320)
        pts = []
        for j in range(9):
            t = j / 8
            pts.append((cx - w / 2 + w * t, cy - (rng.uniform(20, 60) if 0 < j < 8 else 0)))
        pts += [(cx + w / 2, cy + 20), (cx - w / 2, cy + 20)]
        col = (COBALT_L if night else CREAM)
        blob(svg, pts, col, seed + k, shade_poly=halfplane((cx, cy + 4), 0), shade_col=(COBALT if night else shade(CREAM, 0.25)), line=3.0)

def towers_wall(svg, seed, x0, x1, ytop, ybot, lit, shd, gate=None, towers=(), big=True):
    """City wall with masonry, crenellations, towers; hard diagonal light split."""
    wall = rect(x0, ytop, x1, ybot)
    def tex(cid):
        e = [fillp(halfplane((x0 + (x1 - x0) * 0.62, ytop), 115), shd)]
        e += masonry((x0, ytop, x1, ybot), seed + 1, course=46 if big else 22, block=(70, 130) if big else (30, 60), w=2.6 if big else 1.8, ncracks=8 if big else 3)
        return e
    blob(svg, wall, lit, seed, extra=tex, line=4.4 if big else 3.0, pieces=3)
    mer = 46 if big else 22
    for k, x in enumerate(np.arange(x0, x1 - mer, mer * 1.8)):
        m = rect(x, ytop - mer * 0.8, x + mer, ytop + 2)
        blob(svg, m, lit if (k % 3) else shd, seed + 50 + k, line=3.2 if big else 2.2)
    for k, (tx, tw, th) in enumerate(towers):
        t = rect(tx, ytop - th, tx + tw, ybot)
        def ttex(cid, tx=tx, tw=tw, th=th, k=k):
            return [fillp(halfplane((tx + tw * 0.55, ytop - th), 100), shd)] + masonry((tx, ytop - th, tx + tw, ybot), seed + 200 + k, course=44 if big else 22, block=(50, 90) if big else (24, 40), w=2.4 if big else 1.6, ncracks=3)
        blob(svg, t, lit, seed + 100 + k, extra=ttex, line=4.4 if big else 3.0)
        for j, x in enumerate(np.arange(tx, tx + tw - mer * 0.6, mer * 1.5)):
            blob(svg, rect(x, ytop - th - mer * 0.8, x + mer * 0.8, ytop - th + 2), lit, seed + 150 + k * 10 + j, line=3.0 if big else 2.0)
        # window slit
        svg.add(fillp(rect(tx + tw / 2 - 8, ytop - th + 60, tx + tw / 2 + 8, ytop - th + 130), INK if big else MOUTH))
    if gate:
        gx, gw, gh = gate
        arch = [(gx, ybot), (gx, ybot - gh * 0.7), (gx + gw * 0.15, ybot - gh * 0.93), (gx + gw / 2, ybot - gh), (gx + gw * 0.85, ybot - gh * 0.93), (gx + gw, ybot - gh * 0.7), (gx + gw, ybot)]
        blob(svg, arch, MOUTH, seed + 300, line=5.0)
        # timber gate doors swung open
        for k, (a, b) in enumerate([(gx - 10, gx + gw * 0.28), (gx + gw * 0.72, gx + gw + 10)]):
            dr = rect(a, ybot - gh * 0.8, b, ybot)
            blob(svg, dr, GOLD_D, seed + 310 + k, line=4.0, extra=wood_grain((a, ybot - gh * 0.8, b, ybot), seed + 320 + k, seam=30, vertical=True))
            for j in range(3):
                svg.add(fillp(rect(a, ybot - gh * (0.7 - j * 0.25), b, ybot - gh * (0.7 - j * 0.25) + 14), INK))

def flag(frame, col=RED):
    def d(svg):
        ph = frame * 0.6
        top = [(0, 0)] + [(k * 30, math.sin(ph + k * 0.9) * 10) for k in range(1, 6)]
        bot = [(150, 80 + math.sin(ph + 5 * 0.9) * 10)] + [(k * 30, 80 + math.sin(ph + k * 0.9 + 0.4) * 10) for k in range(4, 0, -1)] + [(0, 80)]
        P = np.array(top + bot)
        blob(svg, P, col, 20000 + frame, shade_poly=halfplane((75, 40), 0), shade_col=RED_D if col == RED else GOLD_D, line=3.0)
        svg.add(*medallion(60, 40 + math.sin(ph + 2 * 0.9) * 10, 16, 20010))
    return part("flag%d_%s" % (frame, col), 160, 100, (0, 0), d, pad=40)

# ===================================================== BEACH (day)
def build_beach():
    def sky(svg):
        svg.add(fillp(rect(0, 0, SW, SH), SKY))
        # sun with soft halo
        svg.add('<circle cx="1150" cy="330" r="150" fill="%s" fill-opacity="0.35"/>' % CREAM)
        svg.add('<circle cx="1150" cy="330" r="80" fill="%s"/>' % CREAM)
        clouds(svg, 100, 6, 120, 650)
    def back(svg):
        # sea to horizon
        svg.add(fillp(rect(0, 1000, SW, SH), COBALT))
        svg.add(*dash_rows((0, 1010, SW, 1400), 101, gap=40, dash=24, slant=0, color=COBALT_L, op=0.7, w=2.6))
        # island Tenedos with tiny hidden sails (the Greeks are not gone)
        isl = [(1050, 1005), (1150, 930), (1280, 900), (1400, 950), (1480, 1005)]
        blob(svg, isl, CREAM_D, 102, shade_poly=halfplane((1280, 900), 60), shade_col=COBALT_L, line=3.0)
        for k in range(3):
            x = 1180 + k * 70
            svg.add(fillp(np.array([(x, 930), (x + 24, 930), (x + 12, 890)]), CREAM), ink([(x + 12, 935), (x + 12, 885)], w=2, seed=103 + k))
        # Troy on its hill
        hill = [(-40, 1010), (120, 860), (420, 820), (640, 900), (760, 1010)]
        blob(svg, hill, GOLD, 104, shade_poly=halfplane((420, 820), 60), shade_col=GOLD_D, line=3.4,
             extra=lambda c: ticks((0, 830, 760, 1010), 60, 105, ln=7, ang=-70, w=1.6, op=0.6))
        towers_wall(svg, 110, 60, 640, 760, 880, CREAM, shade(CREAM, 0.38), towers=[(110, 60, 70), (300, 70, 110), (520, 60, 60)], big=False)
    def mid(svg):
        sand = [(0, 1330), (400, 1290), (900, 1310), (1500, 1270), (1500, SH), (0, SH)]
        def tex(cid):
            e = [fillp(halfplane((0, 1700), -12), shade(CREAM, 0.22))]
            e += dots((0, 1280, SW, SH), 900, 120, r=1.6, op=0.5)
            e += ticks((0, 1300, SW, SH), 200, 121, ln=6, ang=10, spread=30, w=1.6, op=0.45)
            # footprints leading away to the sea
            for k in range(16):
                x = 200 + k * 60 + (k % 2) * 16; y = 2050 - k * 45
                e.append(fillp(ellipse_pts(x, y, 9, 15, 8, rot=0.5), shade(CREAM, 0.4)))
            return e
        blob(svg, sand, CREAM, 122, extra=tex, line=4.0)
        surf = cr([(0, 1330), (400, 1290), (900, 1310), (1500, 1270)])
        svg.add(ink(surf, w=4, seed=123, color=CREAM))
        # abandoned camp: broken tent poles, cold fire ring, broken pot
        for k, (x, y, a) in enumerate([(220, 1480, -20), (290, 1470, 25), (1200, 1450, -35)]):
            p = capsule((x, y), (x + 140 * math.sin(math.radians(a)), y - 140 * math.cos(math.radians(a))), 12, 10)
            blob(svg, p, GOLD_D, 124 + k, line=3.2)
        for k in range(8):
            a = k * math.pi / 4
            st = ellipse_pts(1050 + 50 * math.cos(a), 1620 + 20 * math.sin(a), 16, 11, 10, seed=k, lump=0.1)
            blob(svg, st, shade(CREAM, 0.3), 130 + k, line=3.0)
        svg.add(fillp(ellipse_pts(1050, 1620, 34, 12, 12), INK))
        pot = [(420, 1700), (400, 1640), (440, 1600), (490, 1610), (500, 1660), (470, 1700)]
        blob(svg, pot, RED, 140, shade_poly=halfplane((450, 1600), 268), shade_col=RED_D, line=3.6, extra=meander(390, 1640, 510, 16, 141, color=INK))
        svg.add(*crack(460, 1610, 142, 60, 90, 1, 2.2))
    def fore(svg):
        for k, (x, y, w, h) in enumerate([(-40, 2250, 380, 280), (1180, 2300, 420, 260)]):
            rock = [(x, y + h), (x + w * 0.1, y + h * 0.3), (x + w * 0.45, y), (x + w * 0.8, y + h * 0.2), (x + w, y + h)]
            blob(svg, rock, shade(CREAM, 0.3), 150 + k, shade_poly=halfplane((x + w * 0.45, y), 70), shade_col=COBALT_L, line=4.6,
                 extra=lambda c, x=x, y=y, w=w, h=h, k=k: crack(x + w * 0.45, y + 20, 160 + k, 120, 95, 2, 2.6) + dots((x, y, x + w, y + h), 30, 170 + k, r=2))
        for k in range(14):
            x = 300 + k * 70; y = 2420 + (k % 3) * 20
            for j in range(5):
                a = -1.57 + (j - 2) * 0.3
                svg.add(ink([(x, y), (x + 40 * math.cos(a) + j * 3, y + 50 * math.sin(a))], w=3.4, seed=180 + k * 7 + j, color=GOLD_D))
    return [layer("beach_sky", sky, 0.15), layer("beach_back", back, 0.45), layer("beach_mid", mid, 1.0), layer("beach_fore", fore, 1.35)]

# ===================================================== WALLS OF TROY (day)
def build_walls():
    def sky(svg):
        svg.add(fillp(rect(0, 0, SW, SH), SKY)); clouds(svg, 200, 6, 100, 600)
    def back(svg):
        hill = [(0, 1100), (500, 980), (1100, 1040), (1500, 960), (1500, 1400), (0, 1400)]
        blob(svg, hill, GOLD, 201, shade_poly=halfplane((900, 1000), 120), shade_col=GOLD_D, line=3.4)
        svg.add(*ticks((0, 980, SW, 1300), 100, 202, ln=8, ang=-70, w=1.6, op=0.5))
    def mid(svg):
        towers_wall(svg, 210, -20, 1520, 900, 1820, CREAM, shade(CREAM, 0.38), gate=(520, 460, 620),
                    towers=[(60, 260, 260), (1160, 280, 300)], big=True)
        ground = [(0, 1800), (SW, 1790), (SW, SH), (0, SH)]
        def gtex(cid):
            e = [fillp(halfplane((0, 2100), -8), shade(GOLD, 0.35))]
            # paving
            for r_ in range(6):
                y = 1830 + r_ * (40 + r_ * 18)
                e.append(ink([(0, y), (SW, y + 6)], w=2.6, seed=220 + r_))
                for c in range(12):
                    x = c * 140 + (r_ % 2) * 70
                    e.append(ink([(x, y), (x - 20 - r_ * 8, y + 40 + r_ * 18)], w=2.2, seed=230 + r_ * 20 + c))
            e += dots((0, 1800, SW, SH), 300, 240, r=1.6, op=0.5)
            return e
        blob(svg, ground, GOLD, 241, extra=gtex, line=4.0)
    def fore(svg):
        for k, x in enumerate([-60, 1330]):
            col = [(x, SH), (x, 1300), (x + 230, 1300), (x + 230, SH)]
            blob(svg, col, CREAM, 250 + k, shade_poly=halfplane((x + 140, 1300), 95), shade_col=shade(CREAM, 0.38), line=5.0,
                 extra=lambda c, x=x: [fine([(x + 40 + j * 40, 1300), (x + 40 + j * 40, SH)], seed=260 + j, w=2.6) for j in range(5)])
            cap = rect(x - 30, 1250, x + 260, 1310)
            blob(svg, cap, CREAM, 270 + k, extra=meander(x - 30, 1265, x + 260, 30, 271 + k), line=4.4)
    return [layer("walls_sky", sky, 0.15), layer("walls_back", back, 0.45), layer("walls_mid", mid, 1.0), layer("walls_fore", fore, 1.35)]

# ===================================================== TROY BURNING (night)
def build_night():
    def sky(svg):
        svg.add(fillp(rect(0, 0, SW, SH), COBALT_D))
        svg.add('<circle cx="380" cy="420" r="210" fill="%s" fill-opacity="0.18"/>' % LILAC)
        svg.add('<circle cx="380" cy="420" r="140" fill="%s" fill-opacity="0.25"/>' % LILAC)
        moon = ellipse_pts(380, 420, 86, 86, 18)
        blob(svg, moon, CREAM, 300, line=3.0, extra=dots((300, 340, 460, 500), 20, 301, r=6, color=CREAM_D, op=0.7))
        svg.add(*dots((0, 0, SW, 900), 80, 302, r=2.2, color=LILAC, op=0.8))
        # smoke columns (flat shapes)
        for k, x in enumerate([700, 1100]):
            sm = [(x - 60, 1200), (x - 120, 800), (x - 20, 500), (x + 150, 300), (x + 260, 380), (x + 120, 650), (x + 80, 1200)]
            blob(svg, sm, COBALT, 303 + k, line=3.0, shade_poly=halfplane((x, 800), 100), shade_col=VIOLET)
    def back(svg):
        towers_wall(svg, 310, -20, 1520, 900, 1820, NIGHT_LIT, COBALT, gate=(520, 460, 620),
                    towers=[(60, 260, 260), (1160, 280, 300)], big=True)
        # fire glow in the gate
        svg.add(fillp(np.array([(560, 1820), (600, 1340), (750, 1220), (900, 1340), (940, 1820)]), RED, 0.85))
    def mid(svg):
        ground = [(0, 1800), (SW, 1790), (SW, SH), (0, SH)]
        def gtex(cid):
            e = [fillp(halfplane((0, 2050), -14), COBALT)]
            for r_ in range(6):
                y = 1830 + r_ * (40 + r_ * 18)
                e.append(ink([(0, y), (SW, y + 6)], w=2.6, seed=320 + r_))
            e += dots((0, 1800, SW, SH), 200, 321, r=1.6, op=0.5)
            return e
        blob(svg, ground, NIGHT_LIT, 322, extra=gtex, line=4.0)
    def fore(svg):
        for k, x in enumerate([-60, 1330]):
            col = [(x, SH), (x, 1300), (x + 230, 1300), (x + 230, SH)]
            blob(svg, col, COBALT, 350 + k, shade_poly=halfplane((x + 140, 1300), 95), shade_col=COBALT_D, line=5.0)
    return [layer("night_sky", sky, 0.15), layer("night_back", back, 0.6), layer("night_mid", mid, 1.0), layer("night_fore", fore, 1.35)]

# ===================================================== FEAST HALL (interior, one window shaft)
def build_hall():
    def back(svg):
        wallp = rect(0, 0, SW, 1750)
        def tex(cid):
            e = [fillp(halfplane((0, 0), 0), shade(RED, 0.45))]
            e += meander(0, 330, SW, 60, 401, color=GOLD)
            for yy in range(500, 1700, 140):
                for xx in range(60, SW, 160):
                    e += scroll(xx + (yy // 140 % 2) * 80, yy, 22, 402 + xx + yy, color=shade(GOLD, 0.45))
            return e
        blob(svg, wallp, shade(RED, 0.3), 400, extra=tex, line=0.1, ink_on=False)
        # window high on the right
        win = [(1100, 420), (1300, 420), (1300, 720), (1100, 720)]
        blob(svg, win, SKY, 403, line=5.0, extra=[fillp(rect(1100, 560, 1300, 720), CREAM)])
        svg.add(ink([(1200, 420), (1200, 720)], w=6, seed=404))
        # columns
        for k, x in enumerate([120, 640, 1200]):
            c = rect(x, 380, x + 150, 1760)
            blob(svg, c, CREAM, 410 + k, shade_poly=halfplane((x + 95, 380), 92), shade_col=shade(CREAM, 0.45), line=4.6,
                 extra=lambda cid, x=x: [fine([(x + 25 + j * 25, 400), (x + 25 + j * 25, 1750)], seed=420 + j + x, w=2.4) for j in range(5)])
            blob(svg, rect(x - 30, 340, x + 180, 400), CREAM, 430 + k, extra=[*scroll(x - 5, 370, 22, 431 + k, color=GOLD), *scroll(x + 155, 370, 22, 432 + k, color=GOLD, flip=-1)], line=4.0)
        # torches with sparkle
        for k, x in enumerate([450, 1000]):
            blob(svg, rect(x - 10, 900, x + 10, 1080), GOLD_D, 440 + k, line=3.0)
            svg.add(sparkle(x, 880, 14))
    def mid(svg):
        floor = rect(0, 1720, SW, SH)
        def tex(cid):
            e = [fillp(rect(0, 1720, SW, SH), shade(CREAM, 0.55))]
            # warm shaft patch from the window (hard edges)
            e.append(fillp(np.array([(820, 1720), (1180, 1720), (1350, SH), (620, SH)]), CREAM))
            for r_ in range(8):
                y = 1760 + r_ * 100
                e.append(ink([(0, y), (SW, y)], w=2.4, seed=450 + r_, op=0.8))
            for c in range(14):
                e.append(ink([(c * 120, 1720), (c * 120 - 300 + c * 40, SH)], w=2.2, seed=470 + c, op=0.8))
            return e
        blob(svg, floor, CREAM, 451, extra=tex, line=0.1, ink_on=False)
        # the light shaft itself through the air (flat, translucent, hard edges)
        svg.add(fillp(np.array([(1100, 560), (1300, 560), (1180, 1720), (820, 1720)]), CREAM, 0.22))
    return [layer("hall_back", back, 0.6), layer("hall_mid", mid, 1.0)]

# ===================================================== ITALY + ROME (the twist)
def build_italy(temples=True):
    def sea(svg):
        svg.add(fillp(rect(0, 0, SW, SH), COBALT))
        svg.add(*dash_rows((0, 0, SW, SH), 501, gap=60, dash=26, slant=0, color=COBALT_L, op=0.6, w=2.6))
        # Italy's boot, cream land with gold shade
        boot = [(300, 250), (700, 180), (1000, 230), (1050, 380), (900, 420), (880, 560), (960, 760), (1120, 980), (1300, 1150), (1440, 1240),
                (1420, 1320), (1330, 1300), (1270, 1360), (1300, 1500), (1260, 1620), (1180, 1700), (1130, 1640), (1150, 1520), (1080, 1400),
                (940, 1260), (800, 1080), (640, 880), (560, 700), (420, 520), (330, 420)]
        blob(svg, boot, CREAM, 502, shade_poly=halfplane((900, 600), 60), shade_col=GOLD, line=5.0,
             extra=lambda c: ticks((440, 150, 1450, 1800), 160, 503, ln=8, ang=-60, w=1.8, op=0.5))
        # Sicily
        sic = [(980, 1900), (1180, 1860), (1240, 1960), (1080, 2040)]
        blob(svg, sic, CREAM, 504, line=4.0)
        # Troy across the sea, small, bottom right
        tr = [(1300, 2300), (1500, 2200), (1500, 2500), (1250, 2500)]
        blob(svg, tr, CREAM, 505, line=4.0)
        towers_wall(svg, 506, 1330, 1500, 2280, 2340, CREAM, shade(CREAM, 0.4), towers=[(1380, 40, 40)], big=False)
        # the spot where Rome would be
        svg.add(*medallion(760, 900, 26, 507))
        # dashed voyage path from Troy to Italy
        path = cr([(1330, 2270), (1100, 2150), (760, 2000), (520, 1600), (520, 1200), (700, 930)])
        for i in range(0, len(path) - 6, 14):
            svg.add(ink(path[i:i + 6], w=4, seed=510 + i, color=CREAM))
    def rome(svg):
        svg.add(fillp(rect(0, 0, SW, SH), SKY)); clouds(svg, 600, 5, 100, 700)
        rng = np.random.default_rng(601)
        for k in range(7):
            x = -100 + k * 250; y = 1150 + (k % 3) * 80
            hill = [(x - 220, 1800), (x - 60, y), (x + 160, y - 30), (x + 330, 1800)]
            blob(svg, hill, GOLD if k % 2 else shade(GOLD, 0.2), 610 + k, shade_poly=halfplane((x + 80, y), 60), shade_col=GOLD_D, line=4.0,
                 extra=lambda c, x=x, y=y: ticks((x - 200, y, x + 320, 1800), 40, 620 + x, ln=7, ang=-70, w=1.6, op=0.5))
            # temple on each hill
            tx, ty = x + 20, y - 10
            if not temples:
                continue
            blob(svg, [(tx - 80, ty - 120), (tx + 60, ty - 180), (tx + 200, ty - 120)], CREAM, 630 + k, line=3.4)
            for j in range(5):
                blob(svg, rect(tx - 70 + j * 62, ty - 120, tx - 50 + j * 62, ty), CREAM, 640 + k * 10 + j, line=2.6, shade_poly=halfplane((tx - 60 + j * 62, ty), 90), shade_col=shade(CREAM, 0.35))
            blob(svg, rect(tx - 90, ty - 6, tx + 210, ty + 12), CREAM, 700 + k, line=3.0)
        ground = rect(0, 1780, SW, SH)
        blob(svg, ground, GOLD, 710, shade_poly=halfplane((0, 2100), -10), shade_col=GOLD_D, line=4.0, extra=lambda c: dots((0, 1780, SW, SH), 300, 711, r=1.6))
    if not temples:
        return {"rome_empty": layer("italy_rome_empty", rome, 1.0)}
    return {"sea": layer("italy_sea", sea, 1.0), "rome": layer("italy_rome", rome, 1.0)}

def build_all():
    it = build_italy(); it.update(build_italy(False))
    return {"beach": build_beach(), "walls": build_walls(), "night": build_night(), "hall": build_hall(), "italy": it}
