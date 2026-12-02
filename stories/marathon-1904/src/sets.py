"""Sets for 'He Drank Rat Poison for Gold', in depth layers (back, mid, fore), flat tones split by hard diagonals.
FIELD    Francis Field start line: stone wall, wooden stand, bunting, crimson finish tape on a dirt track.
ROAD     St Louis dirt road: blazing dirt with cracks, dust, fence posts, weeds.
ORCHARD  roadside orchard: a diagonal light shaft through leaves, gnarled bark, crimson apples.
ROADSTER the manager's open 1904 touring car on the road, brass glint and exhaust puffs."""
import os
from rig import *
from kit import _normals, masonry, wood_grain, crack, ticks, dash_rows, dots, sparkle
from PIL import ImageFilter

SW, SH = 1500, 2500
LZ = 1.4
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache"); os.makedirs(CACHE, exist_ok=True)

class Layer:
    def __init__(self, img, depth):
        self.img = img; self.depth = depth

def layer(name, fn, depth, z=LZ):
    path = os.path.join(CACHE, "mset_" + name + ".png")
    svg = Svg(SW, SH); fn(svg); img = svg.raster(z)
    tmp = "%s.%d.tmp.png" % (path, os.getpid()); img.save(tmp); os.replace(tmp, path)
    return Layer(img, depth)

def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)

def bunting(svg, x0, x1, y, seed, sag=40):
    """A string of flags between two posts, alternating crimson and midnight blue."""
    xs = np.linspace(x0, x1, 9)
    svg.add(ink([(x, y + sag * math.sin(math.pi * (x - x0) / (x1 - x0))) for x in xs], w=3.0, seed=seed, color=INK, taper=0.2))
    for k in range(8):
        a = (xs[k] + xs[k + 1]) / 2; ya = y + sag * math.sin(math.pi * (a - x0) / (x1 - x0))
        flag = [(a - 26, ya), (a + 26, ya), (a, ya + 52)]
        svg.add(fillp(np.array(flag, float), RED if k % 2 == 0 else COBALT), ink(flag + [flag[0]], w=2.6, seed=seed + k, color=INK, closed=True))

# ------------------------------------------------------------------ FIELD
def field_back(svg):
    svg.add(fillp(rect(0, 0, SW, SH), SKY))
    # stone wall with branching cracks
    wall = rect(0, 560, SW, 1200)
    svg.add(fillp(wall, CREAM_D))
    svg.add(*masonry((0, 560, SW, 1200), 401, course=54, block=(110, 190)))
    # wooden grandstand with planks and bunting
    stand = rect(180, 760, 1320, 1080)
    svg.add(fillp(stand, GOLD_D))
    svg.add(*wood_grain((180, 760, 1320, 1080), 402, seam=44))
    bunting(svg, 200, 1300, 780, 403)
    # small crowd heads in the stand
    for k in range(12):
        x = 240 + k * 90
        svg.add(fillp(ellipse_pts(x, 1010, 24, 26, 12, seed=410 + k), CREAM))

def field_mid(svg):
    # dirt track in perspective with a hard diagonal shadow across it
    track = [(0, 1200), (SW, 1200), (SW, SH), (0, SH)]
    svg.add(fillp(np.array(track, float), GOLD))
    svg.add(fillp(np.array([(0, 1500), (SW, 1260), (SW, 1420), (0, 1700)], float), GOLD_D, 0.55))
    svg.add(*dash_rows((0, 1200, SW, SH), 420, gap=40, dash=18, slant=10, color=GOLD_D, op=0.4))
    # crimson finish tape across the track, on two posts
    svg.add(fillp(rect(120, 1700, 1380, 1728), RED), ink([(120, 1700), (1380, 1700)], w=3.0, seed=430, color=INK))
    for x in (120, 1380):
        svg.add(fillp(rect(x - 10, 1660, x + 10, 1900), CREAM_D), ink([(x - 10, 1660), (x + 10, 1660), (x + 10, 1900), (x - 10, 1900)], w=2.4, seed=431 + x, color=INK, closed=True))

def field_fore(svg):
    svg.add(*ticks((0, 2200, SW, SH), 140, 440, ln=14, ang=70, spread=18, w=2.4, op=0.6))

# ------------------------------------------------------------------ ROAD
def road_back(svg):
    svg.add(fillp(rect(0, 0, SW, SH), SKY))
    svg.add(fillp(np.array([(0, 1080), (400, 960), (900, 1040), (1500, 930), (1500, 1300), (0, 1300)], float), GREEN_L))
    svg.add('<circle cx="1180" cy="420" r="150" fill="%s"/>' % "#fff8e8")

def road_mid(svg):
    road = [(0, 1260), (SW, 1180), (SW, SH), (0, SH)]
    svg.add(fillp(np.array(road, float), GOLD))
    svg.add(fillp(np.array([(0, 1800), (SW, 1600), (SW, SH), (0, SH)], float), GOLD_D, 0.5))
    for k, (x, y) in enumerate([(360, 1500), (980, 1700), (640, 2050)]):
        svg.add(*crack(x, y, 450 + k, length=260, ang=-20 + 60 * k, depth=3, w=3.2))
    # dust clouds on the road
    for k, (x, y, r) in enumerate([(260, 1400, 170), (1200, 1560, 210), (700, 1280, 130)]):
        svg.add(fillp(ellipse_pts(x, y, r, r * 0.6, 14, seed=460 + k, lump=0.08), CREAM, 0.7))
    # fence posts along the verge
    for x in (120, 420, 720, 1020, 1320):
        svg.add(fillp(rect(x - 14, 1120, x + 14, 1400), GOLD_D), ink([(x - 14, 1120), (x + 14, 1120), (x + 14, 1400), (x - 14, 1400)], w=2.6, seed=470 + x, color=INK, closed=True))

def road_fore(svg):
    svg.add(*ticks((0, 2100, SW, SH), 160, 480, ln=12, ang=65, spread=20, w=2.2, op=0.6))
    svg.add(*dash_rows((0, 2250, SW, SH), 481, gap=28, dash=10, slant=20, color=FINE, op=0.4))

# ------------------------------------------------------------------ ORCHARD
# the palette has no leaf green, so the foliage is a warm olive mixed from slate teal and sand gold
LEAF = hexmix(GREEN, GOLD, 0.5); LEAF_D = hexmix(GREEN_D, GOLD_D, 0.5); LEAF_L = hexmix(GREEN_L, GOLD_L, 0.5)
BARK = hexmix(RED_D, GOLD_D, 0.35)

def orchard_back(svg):
    svg.add(fillp(rect(0, 0, SW, SH), SKY))
    # warm light on the far ground
    svg.add(fillp(np.array([(0, 1500), (SW, 1300), (SW, SH), (0, SH)], float), GOLD_L, 0.6))
    # trunk runs up into the canopy, so the leaves cover its top and no stem shows separately
    blob(svg, np.array([(600, 560), (770, 560), (830, 2300), (560, 2300)], float), BARK, 510, line=5.0,
         shade_poly=halfplane((700, 1500), 90), shade_col=hexmix(BARK, INK, 0.3),
         extra=lambda c: ticks((560, 900, 830, 2300), 120, 511, ln=12, ang=90, spread=10, w=2.6, op=0.7))
    # foliage clusters with lit and shaded halves
    for k, (x, y, r) in enumerate([(240, 380, 280), (760, 300, 320), (1280, 420, 270), (520, 760, 260), (1100, 800, 280)]):
        blob(svg, ellipse_pts(x, y, r, r * 0.82, 18, seed=500 + k, lump=0.12), LEAF, 500 + k,
             shade_poly=halfplane((x, y), 230), shade_col=LEAF_D, line=5.0,
             extra=lambda c, x=x, y=y, r=r, k=k: [fillp(ellipse_pts(x - r * 0.3, y - r * 0.3, r * 0.4, r * 0.25, 10, seed=520 + k), LEAF_L)])

def orchard_mid(svg):
    # trunk with gnarled bark
    # diagonal light shaft through the leaves
    svg.add(fillp(np.array([(900, 0), (1180, 0), (620, 1900), (360, 1900)], float), CREAM, 0.28))
    # crimson apples
    for k, (x, y) in enumerate([(440, 1200), (980, 1260), (560, 1600), (1040, 1700)]):
        svg.add(fillp(ellipse_pts(x, y, 30, 28, 12, seed=520 + k), RED), ink(ellipse_pts(x, y, 30, 28, 12, seed=520 + k), w=3.0, seed=521 + k, color=INK, closed=True))
        svg.add(fillp(ellipse_pts(x - 10, y - 10, 8, 6, 8), "#f4a090"))

def orchard_fore(svg):
    svg.add(*dash_rows((0, 2200, SW, SH), 530, gap=18, dash=12, slant=60, color=GREEN_D, op=0.7))

# ------------------------------------------------------------------ ROADSTER
def roadster_back(svg):
    svg.add(fillp(rect(0, 0, SW, SH), SKY))
    svg.add(fillp(np.array([(0, 1200), (SW, 1100), (SW, SH), (0, SH)], float), GOLD))

def roadster_mid(svg):
    # open touring car body in midnight blue, bevelled
    body = [(220, 1500), (1280, 1500), (1320, 1700), (1180, 1820), (340, 1820), (200, 1700)]
    blob(svg, np.array(body, float), COBALT, 540, shade_poly=halfplane((760, 1500), 90), shade_col=COBALT_D, line=5.0)
    # seat and wind-screen frame
    svg.add(fillp(rect(520, 1260, 980, 1500), COBALT_D), ink(rect(520, 1260, 980, 1500).tolist() + [(520, 1260)], w=3.4, seed=541, color=INK))
    # brass radiator and headlamp glint
    blob(svg, rect(200, 1500, 320, 1690), GOLD, 542, line=4.0, extra=lambda c: [fillp(rect(220, 1520, 240, 1680), GOLD_L)])
    svg.add(fillp(ellipse_pts(260, 1500, 40, 40, 14, seed=543), GOLD_L), sparkle(252, 1488, 16))
    # wheels with spokes
    for x in (420, 1080):
        svg.add(fillp(ellipse_pts(x, 1860, 118, 118, 22, seed=544 + x), INK))
        svg.add(fillp(ellipse_pts(x, 1860, 84, 84, 18, seed=545 + x), GOLD_D))
        svg.add(ink([(x - 80, 1860), (x + 80, 1860)], w=4.0, seed=546 + x, color=INK), ink([(x, 1780), (x, 1940)], w=4.0, seed=547 + x, color=INK))
    # exhaust puffs
    for k, (x, y, r) in enumerate([(180, 1420, 46), (120, 1350, 60), (70, 1260, 74)]):
        svg.add(fillp(ellipse_pts(x, y, r, r, 14, seed=550 + k, lump=0.1), CREAM))

def roadster_fore(svg):
    svg.add(*ticks((0, 2100, SW, SH), 120, 560, ln=12, ang=65, spread=20, w=2.2, op=0.6))

# ------------------------------------------------------------------ build
def build_all():
    return {
        "field":    [layer("field_back", field_back, 0.7), layer("field_mid", field_mid, 1.0), layer("field_fore", field_fore, 1.0)],
        "road":     [layer("road_back", road_back, 0.7), layer("road_mid", road_mid, 1.0), layer("road_fore", road_fore, 1.0)],
        "orchard":  [layer("orchard_back", orchard_back, 0.7), layer("orchard_mid", orchard_mid, 1.0), layer("orchard_fore", orchard_fore, 1.0)],
        "roadster": [layer("roadster_back", roadster_back, 0.7), layer("roadster_mid", roadster_mid, 1.0), layer("roadster_fore", roadster_fore, 1.0)],
    }
