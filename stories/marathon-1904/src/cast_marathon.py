"""Cast for 'He Drank Rat Poison for Gold' (1904 Olympic marathon). Historical people drawn as caricatures.
HICKS   wiry lead, gaunt pear-shaped head, wild hair tufts, stacked eye bags, long pinched nose, drooping barbed moustache.
LUCAS   tall trainer, towering skull, straw boater, cobalt coat with a gold vest.
LORZ    rival, huge square lantern jaw, slicked pompadour, broad striped singlet.
CARVAJAL postman, round lumpy face, tilted cobalt beret, plaid shirt.
DOG     stray dog, barbed fur outline, heavy jaw, pointed ears, snapping teeth.
Heads are drawn in a 440 x 440 box; shoulders sit at the bottom of the box."""
import numpy as np
from kit import *
from kit import _normals

EXPR = {
    #          eyes    brow_dy brow_tilt mouth_open smile  nostril  shape
    "neutral": ("open",   0,    0.0,     0.0,     -0.05, 0.0, "wide"),
    "blink":   ("blink",  2,    0.0,     0.0,     -0.05, 0.0, "wide"),
    "anger":   ("anger",  10,   0.7,     0.75,    -0.4,  0.9, "wide"),
    "joy":     ("joy",   -10,  -0.2,     0.7,      1.0,  0.2, "wide"),
    "smug":    ("smug",  -3,   -0.25,    0.0,      0.7,  0.1, "wide"),
    "shock":   ("shock", -18,  -0.35,    1.0,      0.0,  0.3, "O"),
    "fear":    ("fear",  -12,  -0.5,     0.35,    -0.5,  0.4, "wide"),
    "grief":   ("sad",    8,   -0.75,    0.28,    -0.95, 0.2, "wide"),
}
# the dog's two states reuse the face table
DOG_EXPR = {"snarl": dict(eyes="anger", mo=0.95, sm=-0.6, brow=(8, 0.6)), "friendly": dict(eyes="joy", mo=0.35, sm=1.0, brow=(-6, -0.2))}

CHARACTERS = {
    "hicks":    ["neutral", "blink", "anger", "smug", "shock", "grief"],
    "lucas":    ["neutral", "anger", "smug", "shock", "grief"],
    "lorz":     ["neutral", "anger", "joy", "smug", "shock"],
    "carvajal": ["neutral", "joy", "smug", "fear", "grief"],
    "dog":      ["snarl", "friendly"],
}

def barbed(P, seed, amp=7, every=2):
    """Barbed outline: every other point pushed out along its normal."""
    C = cr(P, closed=True, step=6); n = _normals(C); rng = np.random.default_rng(seed)
    cen = C.mean(0); out = []
    for i, (p, nn) in enumerate(zip(C, n)):
        if np.dot(p - cen, nn) < 0: nn = -nn
        k = rng.uniform(0.6, 1.3) * amp if i % every == 0 else -amp * 0.2
        out.append(p + nn * k)
    return np.array(out)

def _brows(svg, lx, rx, y, bdy, btilt, w, seed):
    """Two brows over the eyes; tilt raises the inner end for anger/fear and drops it for grief/smug."""
    yy = y + bdy
    brow(svg, [(lx - 30, yy - btilt * 12), (lx, yy - 4), (lx + 30, yy + btilt * 10)], seed, w=w)
    brow(svg, [(rx - 30, yy + btilt * 10), (rx, yy - 4), (rx + 30, yy - btilt * 12)], seed + 1, w=w)

def _shoulders(svg, pts, fill, seed, stripes=None, trim=None):
    extra = None
    if stripes is not None:
        def extra(cid): return stripes()
    blob(svg, pts, fill, seed, extra=extra, line=4.2, pieces=2)
    if trim is not None:
        for poly, col in trim: svg.add(fillp(poly, col))

# ================================================================== HICKS
def hicks_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    MY = 336; drop = mo * 46
    def d(svg):
        sd = 61000
        # shoulders: cream singlet with gold trim
        _shoulders(svg, [(120, 440), (126, 362), (170, 336), (270, 336), (314, 362), (320, 440)], CREAM, sd + 1,
                   trim=[(np.array([(170, 336), (182, 336), (220, 440), (204, 440)]), GOLD), (np.array([(258, 336), (270, 336), (236, 440), (220, 440)]), GOLD_D)])
        # wild hair tufts behind the head
        hair = [(146, 136), (122, 92), (158, 104), (146, 62), (182, 96), (196, 50), (214, 92), (236, 46), (248, 92), (280, 60), (272, 106), (308, 98), (292, 136)]
        blob(svg, hair, FINE, sd + 2, line=3.4, pieces=2)
        # gaunt pear-shaped head: wide cheeks, sunken temples
        head = [(172, 110), (220, 98), (270, 110), (294, 170), (302, 240), (298, 300), (272, 330), (220, 346), (168, 330), (142, 300), (138, 240), (146, 170)]
        head = jaw_warp(head, MY, drop, cx=220, band=44)
        def tex(cid):
            return [fillp(halfplane((176, 220), 230), SKIN_D), fillp(ellipse_pts(270, 200, 24, 16, 10, rot=-0.2), SKIN_L)]
        blob(svg, head, SKIN, sd + 3, extra=tex, line=4.2, pieces=3)
        # long pinched nose
        nose = [(214, 226), (228, 262), (224, 280), (212, 282), (204, 262)]
        blob(svg, nose, SKIN, sd + 4, shade_poly=halfplane((222, 260), 200), shade_col=SKIN_D, line=3.4)
        nostril(svg, 210, 280, 4.5, nf, sd + 5, flip=-1); nostril(svg, 228, 280, 4.5, nf, sd + 6)
        # eyes with stacked bags
        eye(svg, 186, 222, 10, eyes, look=(0, 0), seed=sd + 10, bags=3, flip=-1)
        eye(svg, 254, 222, 10, eyes, look=(0, 0), seed=sd + 20, bags=3, flip=1)
        _brows(svg, 186, 254, 194, bdy, btilt, 7, sd + 30)
        # drooping barbed walrus moustache, sits above the mouth
        P = [(168, 284), (220, 274), (272, 284), (288, 314), (262, 322), (228, 300), (220, 308), (212, 300), (178, 322), (152, 314)]
        B_ = barbed(np.array(P, float), sd + 40, amp=4, every=2)
        svg.add(fillp(B_, INK))
        mouth(svg, 220, MY - 6, 58 + sm * 10, open_=mo, smile=sm, seed=sd + 50, shape=shape)
    return part_svg(d)

# ================================================================== LUCAS
def lucas_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    MY = 300; drop = mo * 42
    def d(svg):
        sd = 62000
        _shoulders(svg, [(112, 440), (122, 356), (170, 332), (270, 332), (318, 356), (328, 440)], COBALT, sd + 1,
                   trim=[(np.array([(180, 336), (260, 336), (236, 440), (204, 440)]), GOLD),
                         (np.array([(160, 352), (200, 352), (196, 440), (170, 440)]), COBALT_D)])
        # dash-row texture on the coat
        svg.add(*[ink(np.array([(x, y), (x + 14, y + 2)], float).tolist(), w=2.2, seed=sd + 7 + i, color=COBALT_D, op=0.7)
                  for i, (x, y) in enumerate([(132, 380), (146, 400), (288, 380), (300, 404), (126, 420), (300, 426)])])
        head = [(176, 80), (264, 80), (292, 140), (296, 230), (278, 312), (220, 340), (162, 312), (144, 230), (148, 140)]
        head = jaw_warp(head, MY, drop, cx=220, band=44)
        blob(svg, head, SKIN, sd + 3, shade_poly=halfplane((176, 240), 240), shade_col=SKIN_D, line=4.2, pieces=3)
        # gold straw boater
        crown = [(168, 112), (180, 56), (260, 56), (272, 112)]
        blob(svg, crown, GOLD_L, sd + 10, shade_poly=halfplane((230, 60), 210), shade_col=GOLD, line=3.4)
        svg.add(fillp(np.array([(170, 96), (270, 96), (272, 112), (168, 112)], float), GOLD_D))
        svg.add(fillp(jitter_poly(ellipse_pts(220, 112, 96, 14, 18), sd + 11, 0.4), GOLD), ink(ellipse_pts(220, 112, 96, 14, 18), w=3.0, seed=sd + 12, closed=True))
        # long nose and eyes set deep
        nose = [(214, 218), (234, 262), (224, 272), (210, 262)]
        blob(svg, nose, SKIN, sd + 20, shade_poly=halfplane((224, 262), 200), shade_col=SKIN_D, line=3.4)
        eye(svg, 184, 220, 9, eyes, look=(0, 0), seed=sd + 30, bags=2, flip=-1)
        eye(svg, 256, 220, 9, eyes, look=(0, 0), seed=sd + 40, bags=2, flip=1)
        _brows(svg, 184, 256, 190, bdy, btilt, 6, sd + 50)
        mouth(svg, 220, MY + 6, 56 + sm * 10, open_=mo, smile=sm, seed=sd + 60, shape=shape)
    return part_svg(d)

# ================================================================== LORZ
def lorz_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    MY = 304; drop = mo * 48
    def d(svg):
        sd = 63000
        def stripes():
            out = []
            for i in range(6):
                y = 344 + i * 20
                out.append(fillp(np.array([(40, y), (400, y), (400, y + 10), (40, y + 10)], float), COBALT))
            return out
        _shoulders(svg, [(60, 440), (78, 352), (160, 330), (280, 330), (362, 352), (380, 440)], CREAM, sd + 1, stripes=stripes)
        # slicked pompadour
        pomp = [(148, 140), (156, 66), (220, 34), (286, 66), (296, 140), (268, 128), (220, 118), (172, 128)]
        blob(svg, pomp, FINE, sd + 2, line=3.4)
        # huge square lantern jaw
        head = [(128, 122), (312, 122), (322, 200), (314, 286), (276, 340), (164, 340), (126, 286), (118, 200)]
        head = jaw_warp(head, MY, drop, cx=220, band=44)
        blob(svg, head, SKIN, sd + 3, shade_poly=halfplane((130, 300), 220), shade_col=SKIN_D, line=4.4, pieces=3)
        # small eyes under a flat heavy brow
        eye(svg, 182, 222, 8, eyes, look=(0, 0), seed=sd + 10, bags=1, flip=-1)
        eye(svg, 258, 222, 8, eyes, look=(0, 0), seed=sd + 20, bags=1, flip=1)
        _brows(svg, 182, 258, 196, bdy * 0.6, btilt * 0.4, 12, sd + 30)
        blob(svg, ellipse_pts(220, 266, 26, 18, 14, seed=sd + 40, lump=0.04), SKIN, sd + 41, line=3.4)
        mouth(svg, 220, MY, 70 + sm * 12, open_=mo, smile=sm, seed=sd + 50, shape=shape)
    return part_svg(d)

# ================================================================== CARVAJAL
def carvajal_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    MY = 296; drop = mo * 44
    def d(svg):
        sd = 64000
        def stripes():
            out = []
            for x in range(110, 350, 40):
                out.append(fillp(np.array([(x, 330), (x + 14, 330), (x + 14, 440), (x, 440)], float), COBALT_L))
            for y in range(360, 440, 34):
                out.append(fillp(np.array([(90, y), (350, y), (350, y + 8), (90, y + 8)], float), CREAM))
            return out
        _shoulders(svg, [(96, 440), (110, 352), (170, 330), (270, 330), (330, 352), (344, 440)], RED, sd + 1, stripes=stripes)
        # tilted cobalt beret
        beret = ellipse_pts(206, 104, 108, 40, 22, rot=-0.22, seed=sd + 2, lump=0.03)
        blob(svg, beret, COBALT, sd + 3, shade_poly=halfplane((210, 90), 240), shade_col=COBALT_D, line=3.6)
        svg.add(ink([(214, 66), (222, 52)], w=4.0, seed=sd + 4, color=INK))
        # round lumpy face
        head = ellipse_pts(220, 214, 112, 116, 26, seed=sd + 5, lump=0.09)
        head = jaw_warp(head, MY, drop, cx=220, band=44)
        blob(svg, head, SKIN, sd + 6, shade_poly=halfplane((250, 300), 240), shade_col=SKIN_D, line=4.2, pieces=3)
        eye(svg, 184, 212, 10, eyes, look=(0, 0), seed=sd + 10, bags=2, flip=-1)
        eye(svg, 256, 212, 10, eyes, look=(0, 0), seed=sd + 20, bags=2, flip=1)
        _brows(svg, 184, 256, 186, bdy, btilt, 8, sd + 30)
        blob(svg, ellipse_pts(220, 250, 18, 14, 12, seed=sd + 40, lump=0.05), SKIN, sd + 41, line=3.2)
        mouth(svg, 220, MY, 60 + sm * 10, open_=mo, smile=sm, seed=sd + 50, shape=shape)
    return part_svg(d)

# ================================================================== STRAY DOG
def dog_head(expr):
    cfg = DOG_EXPR[expr]
    eyes = cfg["eyes"]
    def d(svg):
        sd = 65000
        # barbed fur outline around the head and ears
        ear_l = [(124, 170), (96, 40), (196, 130)]; ear_r = [(316, 170), (344, 40), (244, 130)]
        for ear in (ear_l, ear_r):
            blob(svg, np.array(ear, float), GOLD_D, sd + 1, line=3.6)
        fur = barbed(ellipse_pts(220, 220, 118, 96, 28, seed=sd + 2, lump=0.02), sd + 3, amp=9, every=2)
        blob(svg, fur, GOLD, sd + 4, shade_poly=halfplane((200, 330), 220), shade_col=GOLD_D, line=4.0, pieces=3)
        # heavy jaw and muzzle
        muzzle = [(196, 252), (330, 246), (358, 286), (332, 326), (196, 318)]
        blob(svg, np.array(muzzle, float), GOLD_L, sd + 5, line=3.6)
        eye(svg, 176, 196, 9, eyes, look=(0, 0), seed=sd + 10, bags=1, flip=-1)
        eye(svg, 254, 196, 9, eyes, look=(0, 0), seed=sd + 20, bags=1, flip=1)
        brow(svg, [(146, 170 + cfg["brow"][0] * -1), (176, 176), (206, 184 + cfg["brow"][1] * 8)], sd + 30, w=8)
        brow(svg, [(234, 184 + cfg["brow"][1] * 8), (264, 176), (294, 170 + cfg["brow"][0] * -1)], sd + 31, w=8)
        blob(svg, ellipse_pts(352, 270, 16, 12, 10, seed=sd + 40, lump=0.05), INK, sd + 41, line=2.6)
        mouth(svg, 280, 300, 92, open_=cfg["mo"], smile=cfg["sm"], seed=sd + 50, shape="wide")
    return part_svg(d)

# ================================================================== helpers
def part_svg(drawfn):
    """Return a (drawfn) to be rasterised by portrait()."""
    return drawfn

def portrait(drawfn, scale=1.0):
    svg = Svg(440, 440)
    drawfn(svg)
    return svg.raster(scale)

def head_for(who, expr):
    return {"hicks": hicks_head, "lucas": lucas_head, "lorz": lorz_head, "carvajal": carvajal_head, "dog": dog_head}[who](expr)
