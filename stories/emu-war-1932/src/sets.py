"""Sets for The Emu War in depth layers (sky, back, mid, fore), two flat light tones split by hard diagonals.
wheat: the wheat field under a hot pale sky (the emus' domain). farm: the veteran's homestead, with a machine-gun post on the rise."""
import os
from rig import *
from kit import _normals
from PIL import ImageFilter

SW, SH = 1500, 2500
LZ = 1.4
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache"); os.makedirs(CACHE, exist_ok=True)

class Layer:
    def __init__(self, img, depth):
        self.img = img; self.depth = depth; self._blur = {}
    def blurred(self, r):
        if r not in self._blur: self._blur[r] = self.img.filter(ImageFilter.GaussianBlur(r * LZ))
        return self._blur[r]

def layer(name, fn, depth, z=LZ):
    path = os.path.join(CACHE, "set_" + name + ".png")
    svg = Svg(SW, SH); fn(svg); img = svg.raster(z)
    tmp = "%s.%d.tmp.png" % (path, os.getpid()); img.save(tmp); os.replace(tmp, path)
    return Layer(img, depth)

def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

def wheat_rows(svg, y0, y1, seed, step=34):
    """Rows of wheat: short stalks with a seed head, drawn as ticks."""
    rng = np.random.default_rng(seed)
    for y in np.arange(y0, y1, step):
        for x in np.arange(-20, SW + 20, 22):
            jx, jy = x + rng.uniform(-6, 6), y + rng.uniform(-6, 6)
            h = rng.uniform(26, 44) * (0.6 + (y - y0) / max(1, (y1 - y0)))
            svg.add(ink([(jx, jy), (jx + rng.uniform(-3, 3), jy - h)], w=3.2 * (0.6 + (y - y0) / max(1, (y1 - y0))), seed=seed + int(x) + int(y), color=GOLD_D, op=0.85, taper=0.5))
            svg.add(fillp(ellipse_pts(jx + 1, jy - h - 3, 3.2, 6, 8), GOLD_L))

def build_wheat():
    def sky(svg):
        svg.add(fillp(rect(0, 0, SW, SH), SKY))
        svg.add('<circle cx="1140" cy="380" r="200" fill="%s" fill-opacity="0.35"/>' % CREAM)
        svg.add('<circle cx="1140" cy="380" r="110" fill="%s"/>' % "#fff8e8")
        for k, (cx, cy, w) in enumerate([(380, 260, 340), (940, 520, 420)]):
            pts = [(cx - w / 2, cy + 60)] + [(cx - w / 2 + w * j / 6, cy - (24 + (j % 2) * 22)) for j in range(1, 6)] + [(cx + w / 2, cy + 60)]
            blob(svg, pts, CREAM, 300 + k, shade_poly=halfplane((cx, cy), 0), shade_col=CREAM_D, line=3.2)
    def back(svg):
        hills = [(-40, 1100), (320, 1030), (760, 1080), (1140, 1020), (1560, 1090), (1560, 1400), (-40, 1400)]
        blob(svg, hills, COBALT_L, 310, shade_poly=halfplane((900, 1100), 100), shade_col=COBALT, line=3.6)
        ring = rect(-40, 1180, 1560, 1400)
        blob(svg, ring, GOLD_L, 311, extra=lambda c: [], line=0.1, ink_on=False)
    def mid(svg):
        field = [(0, 1260), (1500, 1220), (1500, SH), (0, SH)]
        blob(svg, field, GOLD, 320, shade_poly=halfplane((0, 1900), -12), shade_col=GOLD_D, line=4.0,
             extra=lambda c: [fillp(rect(0, 1260, SW, SH), GOLD)])
        wheat_rows(svg, 1300, 2050, 330, step=40)
        # the emus' footprints and a torn path through the crop
        for k in range(10):
            x, y = 600 + k * 48, 2180 - k * 18
            svg.add(fillp(ellipse_pts(x, y, 14, 9, 8, rot=-0.3), GOLD_D, 0.7))
    def fore(svg):
        for k in range(22):
            x = -20 + k * 72; y = 2420 + (k % 4) * 16
            svg.add(ink([(x, y), (x + 14, y - 80 - (k % 3) * 14)], w=6, seed=340 + k, color=GOLD_D, taper=0.5))
    return [layer("wheat_sky", sky, 0.15), layer("wheat_back", back, 0.45), layer("wheat_mid", mid, 1.0), layer("wheat_fore", fore, 1.35)]

def build_farm():
    def sky(svg):
        svg.add(fillp(rect(0, 0, SW, SH), SKY))
        svg.add('<circle cx="300" cy="300" r="190" fill="%s" fill-opacity="0.3"/>' % CREAM)
        svg.add('<circle cx="300" cy="300" r="105" fill="%s"/>' % "#fff8e8")
    def back(svg):
        hill = [(-40, 1060), (500, 980), (1000, 1050), (1560, 960), (1560, 1400), (-40, 1400)]
        blob(svg, hill, COBALT_L, 400, shade_poly=halfplane((900, 1000), 100), shade_col=COBALT, line=3.6)
    def mid(svg):
        # homestead: one long low house with a sloping corrugated roof and a veranda
        house = rect(300, 1420, 1240, 1640)
        blob(svg, house, CREAM, 410, shade_poly=halfplane((800, 1420), 100), shade_col=CREAM_D, line=4.4,
             extra=lambda c: [ink([(300 + k * 94, 1420), (300 + k * 94, 1640)], w=2.2, seed=420 + k, color=INK, op=0.5) for k in range(1, 10)])
        roof = [(260, 1420), (420, 1330), (1120, 1330), (1280, 1420)]
        blob(svg, roof, RED, 411, shade_poly=halfplane((760, 1330), 100), shade_col=RED_D, line=4.4)
        for k in range(6):
            svg.add(ink([(300 + k * 150, 1348), (300 + k * 150, 1410)], w=2.2, seed=430 + k, color=RED_D, op=0.6))
        svg.add(fillp(rect(640, 1500, 760, 1640), MOUTH), fillp(rect(820, 1480, 920, 1560), COBALT_D))   # door, window
        # gun post on the rise: sandbag ring with a tripod
        for k in range(8):
            blob(svg, ellipse_pts(1340 + (k % 4) * 46, 1580 - (k // 4) * 40, 34, 24, 10), CREAM_D, 440 + k, line=3.0)
        svg.add(ink([(1380, 1560), (1420, 1420)], w=7, seed=450, color=INK), ink([(1400, 1560), (1460, 1420)], w=7, seed=451, color=INK))
        blob(svg, [(1400, 1420), (1480, 1400), (1490, 1420), (1400, 1436)], COBALT_D, 452, line=3.0)
        # dead acacia and a water tank
        svg.add(ink([(180, 1640), (200, 1400), (150, 1260)], w=10, seed=460, color=GOLD_D))
        for k, (dx, dy) in enumerate([(-40, -90), (30, -100)]): svg.add(ink([(190, 1380), (190 + dx, 1380 + dy)], w=5, seed=461 + k, color=GOLD_D))
        tank = ellipse_pts(1030, 1500, 60, 80, 14)
        blob(svg, tank, COBALT_D, 470, shade_poly=halfplane((1030, 1500), 200), shade_col=INK, line=4.0)
    def fore(svg):
        ground = [(0, 1640), (1500, 1620), (1500, SH), (0, SH)]
        blob(svg, ground, GOLD, 480, shade_poly=halfplane((0, 2000), -12), shade_col=GOLD_D, line=4.0)
        for k in range(14):
            x = 40 + k * 110; y = 2300 + (k % 3) * 40
            svg.add(ink([(x, y), (x + 20, y - 60)], w=4, seed=490 + k, color=GOLD_D, taper=0.5))
    return [layer("farm_sky", sky, 0.15), layer("farm_back", back, 0.45), layer("farm_mid", mid, 1.0), layer("farm_fore", fore, 1.35)]

def build_all():
    return {"wheat": build_wheat(), "farm": build_farm()}
