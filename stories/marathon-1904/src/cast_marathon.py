"""Cast for 'He Drank Rat Poison for Gold' (1904 Olympic marathon). Historical people drawn as caricatures.
HICKS     wiry lead, gaunt pear-shaped head, wild hair tufts, stacked eye bags, long pinched nose, drooping barbed moustache.
LUCAS     tall trainer, towering skull, straw boater, cobalt coat with a gold vest.
LORZ      rival, huge square lantern jaw, slicked pompadour, broad striped singlet.
CARVAJAL  postman, round lumpy face, tilted cobalt beret, plaid shirt.
DOG       stray dog, barbed fur outline, heavy jaw, pointed ears, snapping teeth.
Heads are drawn in a 440 x 440 box, enlarged by portrait() so the head fills the frame; shoulders sit at the bottom."""
import numpy as np
from kit import *
from kit import _normals
from rig import capsule

EXPR = {
    #          eyes    brow_dy brow_tilt mouth_open smile  nostril  shape
    "neutral": ("open",   0,    0.0,     0.0,     -0.05, 0.0, "wide"),
    "blink":   ("blink",  2,    0.0,     0.0,     -0.05, 0.0, "wide"),
    "anger":   ("anger",  16,   1.2,     0.9,     -0.7,  1.1, "wide"),
    "joy":     ("joy",   -14,  -0.3,     0.9,      1.3,  0.3, "wide"),
    "smug":    ("smug",  -4,   -0.45,    0.25,     1.4,  0.2, "wide"),
    "shock":   ("shock", -24,  -0.5,     1.2,      0.0,  0.4, "O"),
    "fear":    ("fear",  -16,  -0.8,     0.5,     -0.8,  0.5, "wide"),
    "grief":   ("sad",    12,  -1.2,     0.7,     -1.4,  0.3, "wide"),
}
DOG_EXPR = {"snarl": dict(eyes="anger", mo=0.95, sm=-0.6, brow=(8, 0.6)), "friendly": dict(eyes="joy", mo=0.35, sm=1.0, brow=(-6, -0.2))}

CHARACTERS = {
    "runner":   ["neutral", "grief", "joy"],
    "crowd":    ["joy"],
    "trainer2": ["neutral", "anger", "fear"],
    "doctor":   ["neutral", "fear"],
    "hicks":    ["neutral", "blink", "anger", "smug", "shock", "grief"],
    "lucas":    ["neutral", "anger", "smug", "shock", "grief"],
    "lorz":     ["neutral", "anger", "joy", "smug", "shock"],
    "carvajal": ["neutral", "joy", "smug", "fear", "grief"],
    "dog":      ["snarl", "friendly"],
}

# ------------------------------------------------------------------ texture helpers
def barbed(P, seed, amp=7, every=2):
    """Barbed outline: every other point pushed out along its normal."""
    C = cr(P, closed=True, step=6); n = _normals(C); rng = np.random.default_rng(seed)
    cen = C.mean(0); out = []
    for i, (p, nn) in enumerate(zip(C, n)):
        if np.dot(p - cen, nn) < 0: nn = -nn
        k = rng.uniform(0.6, 1.3) * amp if i % every == 0 else -amp * 0.2
        out.append(p + nn * k)
    return np.array(out)

_grad_n = [0]
def _grad(svg, stops):
    """Soft linear gradient (light top-left to shade bottom-right), added to the SVG defs once per call."""
    _grad_n[0] += 1; gid = "g%d" % _grad_n[0]
    st = "".join('<stop offset="%.2f" stop-color="%s"/>' % (o, c) for o, c in stops)
    svg.defs.append('<linearGradient id="%s" x1="0" y1="0" x2="1" y2="1">%s</linearGradient>' % (gid, st))
    return "url(#%s)" % gid

def skin_grad(svg):
    return _grad(svg, [(0.0, SKIN_L), (0.5, SKIN), (1.0, SKIN_D)])

def gold_grad(svg):
    return _grad(svg, [(0.0, GOLD_L), (0.5, GOLD), (1.0, GOLD_D)])

def hatch(bbox, spacing=10, slant=0.5, color=FINE, w=2.4, op=0.8, seed=0):
    """Diagonal ink hatching across a bounding box; returned as ink strings to be clipped by blob()."""
    x0, y0, x1, y1 = bbox; out = []; k = 0
    for x in np.arange(x0 - (y1 - y0), x1, spacing):
        p0 = (x, y0); p1 = (x + (y1 - y0) * slant, y1)
        out.append(ink([p0, p1], w=w, seed=seed + k, color=color, op=op, taper=0.4)); k += 1
    return out

def wrinkles(svg, segs, seed, w=2.6):
    """Short ink lines for forehead, eye-bag and cheek creases. segs is a list of point lists."""
    for k, s in enumerate(segs):
        svg.add(ink(s, w=w, seed=seed + k, color=FINE, op=0.85, taper=0.5))

HAND_S = 0.8
def _xf(pts, x, y, flip):
    return [(x + flip * HAND_S * px, y + HAND_S * py) for px, py in pts]

def hand_drawn(svg, x, y, flip, seed, pose="open"):
    """Hand drawn as separate shapes: a palm with a wrist, four fingers that curl slightly toward the tips, and a thumb.
    Local frame: palm centre at (0,0), wrist at (0,44), fingers point up. flip=-1 mirrors it for the other side."""
    # thumb first, so the palm overlaps its base
    th = capsule((-18, 6), (-32, -10), 9, 7, bulge=0.1)
    blob(svg, _xf(th, x, y, flip), skin_grad(svg), seed + 1, line=3.6, pieces=1)
    palm = [(-22, -6), (-22, -30), (-8, -42), (12, -42), (24, -30), (24, -6), (18, 18), (16, 46), (-16, 46), (-18, 18)]
    blob(svg, _xf(palm, x, y, flip), skin_grad(svg), seed + 2, line=4.6, pieces=2)
    if pose == "fist":
        # four curled fingers: short rounded knuckles across the top of the palm
        for k, (fx, fy) in enumerate([(-14, -38), (-4, -43), (6, -43), (16, -38)]):
            blob(svg, _xf(ellipse_pts(fx, fy, 7, 8, 10, seed=seed + k, lump=0.02), x, y, flip), skin_grad(svg), seed + 10 + k, line=3.6, pieces=1)
            svg.add(ink(_xf([(fx - 4, fy + 6), (fx + 4, fy + 6)], x, y, flip), w=2.2, seed=seed + 30 + k, color=FINE, op=0.8))
    else:
        # fingers: index to pinky, lengths and curl so the tips fold toward the palm
        fingers = [((-16, -38), (-22, -70), 9), ((-5, -42), (-6, -80), 9.5), ((7, -42), (9, -76), 9), ((18, -36), (26, -62), 8)]
        for k, (b, t, w) in enumerate(fingers):
            if pose == "point" and k > 0:
                # curled fingers of a pointing hand
                blob(svg, _xf(ellipse_pts(b[0], b[1] - 4, 7, 8, 10, seed=seed + k, lump=0.02), x, y, flip), skin_grad(svg), seed + 10 + k, line=3.6, pieces=1)
                continue
            cap = capsule(b, t, w, w * 0.8, bulge=0.12)
            blob(svg, _xf(cap, x, y, flip), skin_grad(svg), seed + 10 + k, line=3.8, pieces=1)
            svg.add(ink(_xf([(b[0] - 4, b[1] + 4), (b[0] + 4, b[1] + 4)], x, y, flip), w=2.2, seed=seed + 30 + k, color=FINE, op=0.8))

def hand_simple(svg, x, y, flip, seed):
    """Palm, four fingers and a thumb, inked like the heads. flip=-1 mirrors it for the right-hand side."""
    palm = ellipse_pts(x, y, 26, 30, 14, seed=seed, lump=0.03)
    blob(svg, palm, SKIN, seed, shade_poly=halfplane((x, y), 230), shade_col=SKIN_D, line=4.4)
    for k in range(4):
        fx = x + flip * (-13 + k * 9); fy = y - 34 + abs(k - 1.5) * 2
        blob(svg, ellipse_pts(fx, fy, 6, 14, 10, seed=seed + k + 1, lump=0.02), SKIN, seed + k + 5, line=3.4)
    blob(svg, ellipse_pts(x - flip * 26, y - 6, 9, 15, 10, seed=seed + 9, lump=0.02), SKIN, seed + 10, line=3.4)

def hands(svg, seed, left="open", right="open"):
    """Two hands in front of the lower sides of the shoulders, each in its own pose: open, fist or point."""
    hand_drawn(svg, 120, 404, 1, seed, left)
    hand_drawn(svg, 320, 404, -1, seed + 20, right)

def _brows(svg, lx, rx, y, bdy, btilt, w, seed):
    """Two brows over the eyes; tilt raises the inner end for anger/fear and drops it for grief/smug."""
    yy = y + bdy
    brow(svg, [(lx - 30, yy - btilt * 12), (lx, yy - 4), (lx + 30, yy + btilt * 10)], seed, w=w)
    brow(svg, [(rx - 30, yy + btilt * 10), (rx, yy - 4), (rx + 30, yy - btilt * 12)], seed + 1, w=w)

def _shoulders(svg, pts, fill, seed, stripes=None, trim=None, hatch_box=None):
    extra = None
    if stripes is not None or hatch_box is not None:
        def extra(cid):
            out = []
            if stripes is not None: out += stripes()
            if hatch_box is not None: out += hatch(hatch_box, seed=seed)
            return out
    blob(svg, pts, fill, seed, extra=extra, line=6.0, pieces=2)
    if trim is not None:
        for poly, col in trim: svg.add(fillp(poly, col))

# ------------------------------------------------------------------ Hicks: custom expression shapes
# Each expression is drawn with its own eye shapes, brow angles and mouth, not the shared parameter table.
HICKS_POSE = {
    #          eye_open inner_brow_dy outer_brow_dy  look   mouth
    "neutral": dict(open=0.55, inner=0,   outer=0,   look=0, mouth="line"),
    "blink":   dict(open=0.0,  inner=-6,  outer=-6,  look=0, mouth="line"),
    "anger":   dict(open=0.35, inner=14,  outer=-6,  look=0, mouth="clench"),
    "smug":    dict(open=0.3,  inner=-2,  outer=-10, look=3, mouth="grin"),
    "shock":   dict(open=1.0,  inner=-16, outer=-16, look=0, mouth="O", round=True),
    "grief":   dict(open=0.45, inner=-12, outer=6,   look=-2, mouth="sad"),
}

def _almond(cx, cy, w, h, open_):
    """Eye outline: top lid bows up by open_*h, bottom lid bows down by a little."""
    top = [(cx - w, cy), (cx - w * 0.4, cy - h * open_), (cx + w * 0.4, cy - h * open_), (cx + w, cy)]
    bot = [(cx + w, cy), (cx, cy + h * 0.5), (cx - w, cy)]
    return cr(top + bot[1:], closed=True, step=3)

def hicks_face(svg, expr, sd):
    P = HICKS_POSE[expr]
    for side, cx in ((-1, 186), (1, 254)):
        o = P["open"]
        if P.get("round"):
            # wide-open shock: round whites with a small pupil, lids high
            C = ellipse_pts(cx, 222, 15, 16, 16, seed=sd + side + 5, lump=0.02)
            svg.add(fillp(C, LILAC), ink(C, w=3.6, seed=sd + side + 7, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx, 224, 5.5, 5.5, 10, seed=sd + side + 8), INK))
            svg.add(ink(cr([(cx - 16, 210), (cx, 204), (cx + 16, 210)]), w=3.0, seed=sd + side + 9, color=INK, taper=0.4))
        elif o < 0.1:
            # closed lid: a single curved ink line with lashes
            svg.add(ink(cr([(cx - 13, 222), (cx, 226), (cx + 13, 222)]), w=4.6, seed=sd + side + 9, color=INK, taper=0.3))
        else:
            W = _almond(cx, 222, 13, 16, o)
            svg.add(fillp(W, LILAC), ink(W, w=3.4, seed=sd + side + 11, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx + P["look"] * side, 222, 4.8, 5.2, 10, seed=sd + side), INK))
            svg.add(ink(cr([(cx - 14, 219 - 3 * o), (cx, 216 - 8 * o), (cx + 14, 219 - 3 * o)]), w=5.0, seed=sd + side + 13, color=INK, taper=0.4))
            # heavy lower lid in shades of ink
            svg.add(ink(cr([(cx - 9, 230), (cx, 232), (cx + 9, 230)]), w=1.8, seed=sd + side + 15, color=FINE, op=0.7))
        # brow: inner end nearest the nose
        inner_x, outer_x = cx + side * -22 * -1, cx - side * -22 * -1
        inner_x = cx + 22; outer_x = cx - 24
        yi = 190 + P["inner"]; yo = 190 + P["outer"]
        brow(svg, [(outer_x, yo), (cx - 2, (yi + yo) / 2 - 2), (inner_x, yi)], sd + side + 20, w=8 if side < 0 else 9)
    # mouth under the moustache: each state has its own shape
    m = P["mouth"]
    if m == "line":
        svg.add(ink(cr([(196, 336), (220, 338), (244, 336)]), w=3.6, seed=sd + 40, color=INK, taper=0.4))
    elif m == "clench":
        blob(svg, np.array([(200, 330), (240, 330), (238, 344), (202, 344)], float), MOUTH, sd + 41, line=3.0, pieces=1,
             extra=lambda cid: [fillp(np.array([(204, 334), (236, 334), (236, 338), (204, 338)], float), CREAM)])
    elif m == "grin":
        svg.add(ink(cr([(196, 340), (216, 334), (234, 330), (250, 322)]), w=4.2, seed=sd + 42, color=INK, taper=0.3))
        svg.add(ink(cr([(200, 334), (222, 338), (244, 332)]), w=2.2, seed=sd + 43, color=FINE, op=0.7))
    elif m == "O":
        blob(svg, ellipse_pts(220, 340, 15, 13, 14, seed=sd + 44, lump=0.03), MOUTH, sd + 45, line=3.6, pieces=2)
    elif m == "sad":
        svg.add(ink(cr([(196, 344), (210, 336), (220, 334), (230, 336), (244, 344)]), w=4.2, seed=sd + 46, color=INK, taper=0.3))
        svg.add(fillp(ellipse_pts(220, 348, 9, 3, 8), MOUTH, 0.8))

# ================================================================== HICKS
def hicks_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    MY = 336; drop = mo * 46
    def d(svg):
        sd = 61000
        _shoulders(svg, [(140, 440), (146, 362), (178, 336), (262, 336), (294, 362), (300, 440)], CREAM, sd + 1,
                   trim=[(np.array([(170, 336), (182, 336), (220, 440), (204, 440)]), GOLD), (np.array([(258, 336), (270, 336), (236, 440), (220, 440)]), GOLD_D)],
                   hatch_box=(130, 380, 310, 440))
        # wild hair tufts, larger and darker
        hair = [(144, 140), (110, 96), (152, 106), (134, 56), (178, 94), (192, 36), (214, 90), (238, 32), (250, 90), (290, 52), (276, 106), (318, 96), (294, 140)]
        blob(svg, hair, FINE, sd + 2, line=5.0, pieces=2, extra=lambda cid: hatch((120, 40, 310, 120), spacing=12, seed=sd + 90))
        # gaunt pear-shaped head: wide cheeks, sunken temples
        head = [(178, 104), (220, 94), (262, 104), (286, 150), (292, 210), (276, 262), (286, 300), (252, 340), (220, 352), (188, 340), (154, 300), (164, 262), (148, 210), (154, 150)]
        head = jaw_warp(head, MY, drop, cx=220, band=44)
        def tex(cid):
            return [fillp(halfplane((176, 220), 230), SKIN_D), fillp(ellipse_pts(270, 200, 24, 16, 10, rot=-0.2), SKIN_L)]
        blob(svg, head, skin_grad(svg), sd + 3, line=5.6, pieces=3)
        # forehead and cheek wrinkles, under-eye bags
        wrinkles(svg, [[(176, 150), (200, 146), (222, 150), (244, 146), (266, 150)], [(160, 164), (186, 162)], [(254, 162), (280, 164)],
                       [(164, 254), (150, 276)], [(286, 254), (298, 276)]], sd + 10)
        nose = [(214, 226), (228, 262), (224, 280), (212, 282), (204, 262)]
        blob(svg, nose, SKIN, sd + 4, shade_poly=halfplane((222, 260), 200), shade_col=SKIN_D, line=4.6)
        nostril(svg, 210, 280, 4.5, nf, sd + 5, flip=-1); nostril(svg, 228, 280, 4.5, nf, sd + 6)
        hicks_face(svg, expr, sd + 100)
        # drooping barbed moustache, hatched, sits above the mouth
        P = [(168, 284), (220, 274), (272, 284), (288, 314), (262, 322), (228, 300), (220, 308), (212, 300), (178, 322), (152, 314)]
        B_ = barbed(np.array(P, float), sd + 50, amp=5, every=2)
        blob(svg, B_, INK, sd + 51, line=3.0, pieces=1, extra=lambda cid: hatch((150, 270, 290, 326), spacing=7, slant=0.3, color=FINE, w=1.8, op=0.7, seed=sd + 60))
        hands(svg, sd + 80, "fist", "fist")
    return d

# ------------------------------------------------------------------ Lucas: custom expression shapes
LUCAS_POSE = {
    #          eye_open inner_brow_dy outer_brow_dy mouth
    "neutral": dict(open=0.5,  inner=0,   outer=0,   mouth="flat"),
    "anger":   dict(open=0.3,  inner=20,  outer=-10, mouth="snarl"),
    "smug":    dict(open=0.25, inner=-2,  outer=-10, mouth="smirk"),
    "shock":   dict(open=1.0,  inner=-16, outer=-16, mouth="O", round=True),
    "grief":   dict(open=0.45, inner=-12, outer=6,   mouth="sad"),
}

def lucas_face(svg, expr, sd):
    P = LUCAS_POSE[expr]
    for side, cx in ((-1, 184), (1, 256)):
        o = P["open"]
        if P.get("round"):
            C = ellipse_pts(cx, 220, 14, 15, 16, seed=sd + side + 5, lump=0.02)
            svg.add(fillp(C, LILAC), ink(C, w=3.4, seed=sd + side + 7, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx, 222, 5, 5, 10, seed=sd + side + 8), INK))
            svg.add(ink(cr([(cx - 15, 208), (cx, 202), (cx + 15, 208)]), w=2.8, seed=sd + side + 9, color=INK, taper=0.4))
        else:
            W = cr([(cx - 12, 220), (cx - 5, 220 - 14 * o), (cx + 5, 220 - 14 * o), (cx + 12, 220)] + [(cx + 6, 224), (cx, 226), (cx - 6, 224)], closed=True, step=3)
            svg.add(fillp(W, LILAC), ink(W, w=3.2, seed=sd + side + 11, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx + (3 if expr == "smug" else 0), 221, 4.4, 4.8, 10, seed=sd + side), INK))
            svg.add(ink(cr([(cx - 13, 218 - 3 * o), (cx, 214 - 7 * o), (cx + 13, 218 - 3 * o)]), w=4.6, seed=sd + side + 13, color=INK, taper=0.4))
        # brows: inner end nearest the nose
        inner_x = cx + 20; outer_x = cx - 22
        yi = 188 + P["inner"]; yo = 188 + P["outer"]
        brow(svg, [(outer_x, yo), (cx - 1, (yi + yo) / 2 - 2), (inner_x, yi)], sd + side + 20, w=7)
    m = P["mouth"]
    if m == "flat":
        svg.add(ink(cr([(206, 308), (220, 310), (234, 308)]), w=3.4, seed=sd + 40, color=INK, taper=0.4))
    elif m == "snarl":
        blob(svg, np.array([(202, 298), (238, 298), (236, 316), (204, 316)], float), MOUTH, sd + 41, line=3.0, pieces=1,
             extra=lambda cid: [fillp(np.array([(206, 300), (234, 300), (234, 306), (206, 306)], float), CREAM)])
    elif m == "smirk":
        svg.add(ink(cr([(204, 312), (220, 314), (236, 308), (246, 298)]), w=3.8, seed=sd + 42, color=INK, taper=0.3))
    elif m == "O":
        blob(svg, ellipse_pts(220, 312, 13, 12, 14, seed=sd + 44, lump=0.03), MOUTH, sd + 45, line=3.4, pieces=2)
    elif m == "sad":
        svg.add(ink(cr([(204, 316), (212, 310), (220, 308), (228, 310), (236, 316)]), w=3.8, seed=sd + 46, color=INK, taper=0.3))

# ================================================================== LUCAS
def lucas_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    MY = 300; drop = mo * 42
    def d(svg):
        sd = 62000
        _shoulders(svg, [(140, 440), (148, 356), (178, 332), (262, 332), (292, 356), (300, 440)], COBALT, sd + 1,
                   trim=[(np.array([(180, 336), (260, 336), (236, 440), (204, 440)]), GOLD),
                         (np.array([(160, 352), (200, 352), (196, 440), (170, 440)]), COBALT_D)],
                   hatch_box=(124, 370, 176, 440))
        svg.add(*[ink(np.array([(x, y), (x + 14, y + 2)], float).tolist(), w=3.2, seed=sd + 7 + i, color=COBALT_D, op=0.8)
                  for i, (x, y) in enumerate([(132, 380), (146, 400), (288, 380), (300, 404), (126, 420), (300, 426)])])
        # towering skull
        head = [(184, 52), (256, 52), (284, 120), (292, 220), (274, 326), (220, 364), (166, 326), (148, 220), (156, 120)]
        head = jaw_warp(head, MY, drop, cx=220, band=44)
        blob(svg, head, skin_grad(svg), sd + 3, line=5.6, pieces=3)
        wrinkles(svg, [[(186, 130), (220, 126), (254, 130)], [(170, 262), (186, 286)], [(270, 262), (254, 286)]], sd + 9)
        # gold straw boater, larger
        crown = [(160, 116), (172, 40), (268, 40), (280, 116)]
        blob(svg, crown, GOLD_L, sd + 10, shade_poly=halfplane((230, 50), 210), shade_col=GOLD, line=4.6)
        svg.add(fillp(np.array([(162, 96), (278, 96), (280, 114), (160, 114)], float), GOLD_D))
        blob(svg, ellipse_pts(220, 116, 108, 16, 18), GOLD, sd + 11, line=4.6)
        nose = [(214, 218), (234, 262), (224, 272), (210, 262)]
        blob(svg, nose, SKIN, sd + 20, shade_poly=halfplane((224, 262), 200), shade_col=SKIN_D, line=4.6)
        lucas_face(svg, expr, sd + 100)
        hands(svg, sd + 70, "open", "point")
    return d

# ------------------------------------------------------------------ Lorz: custom expression shapes
LORZ_POSE = {
    #          eye_open inner_brow_dy outer_brow_dy mouth
    "neutral": dict(open=0.35, inner=0,   outer=0,   mouth="flat"),
    "anger":   dict(open=0.25, inner=18,  outer=-8,  mouth="snarl"),
    "joy":     dict(open=0.15, inner=-6,  outer=-6,  mouth="grin"),
    "smug":    dict(open=0.2,  inner=-2,  outer=-10, mouth="smirk"),
    "shock":   dict(open=1.0,  inner=-18, outer=-18, mouth="O", round=True),
}

def lorz_face(svg, expr, sd):
    P = LORZ_POSE[expr]
    for side, cx in ((-1, 182), (1, 258)):
        o = P["open"]
        if P.get("round"):
            C = ellipse_pts(cx, 222, 13, 14, 16, seed=sd + side + 5, lump=0.02)
            svg.add(fillp(C, LILAC), ink(C, w=3.4, seed=sd + side + 7, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx, 224, 4.6, 4.6, 10, seed=sd + side + 8), INK))
            svg.add(ink(cr([(cx - 14, 210), (cx, 204), (cx + 14, 210)]), w=3.0, seed=sd + side + 9, color=INK, taper=0.4))
        else:
            W = cr([(cx - 11, 222), (cx - 4, 222 - 12 * o), (cx + 4, 222 - 12 * o), (cx + 11, 222), (cx + 5, 226), (cx - 5, 226)], closed=True, step=3)
            svg.add(fillp(W, LILAC), ink(W, w=3.0, seed=sd + side + 11, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx, 222, 3.8, 4.2, 10, seed=sd + side), INK))
            svg.add(ink(cr([(cx - 12, 218 - 3 * o), (cx, 214 - 6 * o), (cx + 12, 218 - 3 * o)]), w=4.4, seed=sd + side + 13, color=INK, taper=0.4))
        # heavy flat brows, the inner end dropping for anger
        inner_x = cx + 22; outer_x = cx - 26
        yi = 196 + P["inner"]; yo = 196 + P["outer"]
        brow(svg, [(outer_x, yo), (cx - 2, (yi + yo) / 2 - 2), (inner_x, yi)], sd + side + 20, w=13)
    m = P["mouth"]
    if m == "flat":
        svg.add(ink(cr([(200, 318), (220, 320), (240, 318)]), w=4.0, seed=sd + 40, color=INK, taper=0.4))
    elif m == "snarl":
        blob(svg, np.array([(196, 306), (244, 306), (242, 326), (198, 326)], float), MOUTH, sd + 41, line=3.4, pieces=1,
             extra=lambda cid: [fillp(np.array([(200, 308), (240, 308), (240, 316), (200, 316)], float), CREAM)])
    elif m == "grin":
        blob(svg, np.array([(192, 304), (248, 304), (236, 330), (204, 330)], float), MOUTH, sd + 42, line=3.6, pieces=2,
             extra=lambda cid: [fillp(np.array([(196, 306), (244, 306), (242, 314), (198, 314)], float), CREAM)])
    elif m == "smirk":
        svg.add(ink(cr([(200, 320), (220, 322), (238, 314), (252, 302)]), w=4.2, seed=sd + 43, color=INK, taper=0.3))
    elif m == "O":
        blob(svg, ellipse_pts(220, 318, 15, 14, 14, seed=sd + 44, lump=0.03), MOUTH, sd + 45, line=3.6, pieces=2)

# ================================================================== LORZ
def lorz_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    MY = 304; drop = mo * 48
    def d(svg):
        sd = 63000
        def stripes():
            return [fillp(np.array([(40, 344 + i * 20), (400, 344 + i * 20), (400, 354 + i * 20), (40, 354 + i * 20)], float), COBALT) for i in range(6)]
        _shoulders(svg, [(92, 440), (106, 352), (170, 330), (270, 330), (334, 352), (348, 440)], CREAM, sd + 1, stripes=stripes,
                   hatch_box=(70, 380, 150, 440))
        # huge slicked pompadour
        pomp = [(142, 140), (150, 52), (220, 18), (292, 52), (302, 140), (268, 124), (220, 112), (172, 124)]
        blob(svg, pomp, FINE, sd + 2, line=5.0, extra=lambda cid: hatch((140, 20, 300, 130), spacing=11, slant=0.4, color=INK, w=2.0, op=0.6, seed=sd + 90))
        # huge square lantern jaw
        head = [(108, 124), (332, 124), (344, 204), (336, 292), (284, 348), (156, 348), (100, 292), (92, 204)]
        head = jaw_warp(head, MY, drop, cx=220, band=44)
        blob(svg, head, skin_grad(svg), sd + 3, line=5.8, pieces=3,
             extra=lambda cid: hatch((150, 290, 300, 340), spacing=8, slant=0.6, color=FINE, w=1.8, op=0.6, seed=sd + 95))
        wrinkles(svg, [[(160, 150), (220, 146), (280, 150)], [(160, 176), (280, 176)]], sd + 9)
        lorz_face(svg, expr, sd + 100)
        blob(svg, ellipse_pts(220, 266, 26, 18, 14, seed=sd + 40, lump=0.04), SKIN, sd + 41, line=4.6)

        hands(svg, sd + 60, "fist", "open")
    return d

# ------------------------------------------------------------------ Carvajal: custom expression shapes
CARV_POSE = {
    #          eye_open inner_brow_dy outer_brow_dy mouth
    "neutral": dict(open=0.5,  inner=0,   outer=0,   mouth="flat"),
    "joy":     dict(open=0.12, inner=-8,  outer=-10, mouth="grin"),
    "smug":    dict(open=0.3,  inner=-2,  outer=-8,  mouth="smirk"),
    "fear":    dict(open=1.0,  inner=-10, outer=-14, mouth="wobble", round=True),
    "grief":   dict(open=0.4,  inner=-14, outer=4,   mouth="sad"),
}

def carv_face(svg, expr, sd):
    P = CARV_POSE[expr]
    for side, cx in ((-1, 184), (1, 256)):
        o = P["open"]
        if P.get("round"):
            C = ellipse_pts(cx, 212, 14, 15, 16, seed=sd + side + 5, lump=0.02)
            svg.add(fillp(C, LILAC), ink(C, w=3.4, seed=sd + side + 7, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx, 214, 5, 5, 10, seed=sd + side + 8), INK))
            svg.add(ink(cr([(cx - 15, 200), (cx, 194), (cx + 15, 200)]), w=2.8, seed=sd + side + 9, color=INK, taper=0.4))
        elif o < 0.2 and expr == "joy":
            # squeezed-shut happy eyes: a curved arc
            svg.add(ink(cr([(cx - 13, 214), (cx, 208), (cx + 13, 214)]), w=4.6, seed=sd + side + 9, color=INK, taper=0.3))
        else:
            W = cr([(cx - 12, 212), (cx - 5, 212 - 13 * o), (cx + 5, 212 - 13 * o), (cx + 12, 212), (cx + 5, 216), (cx - 5, 216)], closed=True, step=3)
            svg.add(fillp(W, LILAC), ink(W, w=3.2, seed=sd + side + 11, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx + (3 if expr == "smug" else 0), 212, 4.6, 4.8, 10, seed=sd + side), INK))
            svg.add(ink(cr([(cx - 13, 208 - 3 * o), (cx, 204 - 7 * o), (cx + 13, 208 - 3 * o)]), w=4.6, seed=sd + side + 13, color=INK, taper=0.4))
        inner_x = cx + 20; outer_x = cx - 24
        yi = 186 + P["inner"]; yo = 186 + P["outer"]
        brow(svg, [(outer_x, yo), (cx - 2, (yi + yo) / 2 - 2), (inner_x, yi)], sd + side + 20, w=8)
    m = P["mouth"]
    if m == "flat":
        svg.add(ink(cr([(204, 298), (220, 300), (236, 298)]), w=3.6, seed=sd + 40, color=INK, taper=0.4))
    elif m == "grin":
        blob(svg, np.array([(190, 292), (250, 292), (238, 318), (202, 318)], float), MOUTH, sd + 42, line=3.6, pieces=2,
             extra=lambda cid: [fillp(np.array([(194, 294), (246, 294), (242, 302), (198, 302)], float), CREAM)])
    elif m == "smirk":
        svg.add(ink(cr([(204, 302), (220, 304), (234, 298), (248, 288)]), w=4.0, seed=sd + 43, color=INK, taper=0.3))
    elif m == "wobble":
        blob(svg, ellipse_pts(220, 300, 11, 9, 12, seed=sd + 44, lump=0.06), MOUTH, sd + 45, line=3.2, pieces=2)
    elif m == "sad":
        svg.add(ink(cr([(204, 306), (212, 300), (220, 298), (228, 300), (236, 306)]), w=3.8, seed=sd + 46, color=INK, taper=0.3))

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
        _shoulders(svg, [(120, 440), (132, 352), (176, 330), (264, 330), (308, 352), (320, 440)], RED, sd + 1, stripes=stripes,
                   hatch_box=(250, 360, 330, 440))
        # tilted cobalt beret, larger
        beret = ellipse_pts(206, 96, 120, 46, 22, rot=-0.22, seed=sd + 2, lump=0.03)
        blob(svg, beret, COBALT, sd + 3, shade_poly=halfplane((210, 80), 240), shade_col=COBALT_D, line=5.0)
        svg.add(ink([(214, 56), (224, 40)], w=5.0, seed=sd + 4, color=INK))
        head = ellipse_pts(220, 212, 124, 122, 28, seed=sd + 5, lump=0.13)
        head = jaw_warp(head, MY, drop, cx=220, band=44)
        blob(svg, head, skin_grad(svg), sd + 6, line=5.6, pieces=3,
             extra=lambda cid: hatch((120, 260, 200, 330), spacing=9, slant=0.5, color=FINE, w=1.8, op=0.55, seed=sd + 97))
        wrinkles(svg, [[(162, 176), (184, 172)], [(256, 172), (278, 176)], [(150, 246), (138, 268)], [(290, 246), (302, 268)]], sd + 9)
        carv_face(svg, expr, sd + 100)
        blob(svg, ellipse_pts(220, 250, 18, 14, 12, seed=sd + 40, lump=0.05), SKIN, sd + 41, line=4.6)

        hands(svg, sd + 60, "fist", "open")
    return d

# ------------------------------------------------------------------ Dog: custom expression shapes
DOG_POSE = {
    #          eye_open inner_brow_dy outer_brow_dy mouth
    "snarl":    dict(open=0.3,  inner=14,  outer=-4,  mouth="snarl"),
    "friendly": dict(open=0.0,  inner=-6,  outer=-6,  mouth="pant"),
}

def dog_face(svg, expr, sd):
    P = DOG_POSE[expr]
    for side, cx in ((-1, 176), (1, 254)):
        if expr == "friendly":
            # happy closed eyes: a bright arc
            svg.add(ink(cr([(cx - 17, 202), (cx, 190), (cx + 17, 202)]), w=7.0, seed=sd + side + 9, color=INK, taper=0.3))
        else:
            W = cr([(cx - 12, 196), (cx - 5, 196 - 12 * P["open"]), (cx + 5, 196 - 12 * P["open"]), (cx + 12, 196), (cx + 5, 200), (cx - 5, 200)], closed=True, step=3)
            svg.add(fillp(W, LILAC), ink(W, w=3.2, seed=sd + side + 11, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx, 196, 4.4, 4.6, 10, seed=sd + side), INK))
        # brows: the snarl brows slant down to the nose; friendly brows sit soft and raised
        inner_x = cx + 22 * side * -1 if False else (cx + 20); outer_x = cx - 22
        yi = 178 + P["inner"]; yo = 178 + P["outer"]
        brow(svg, [(outer_x, yo), (cx - 2, (yi + yo) / 2 - 2), (inner_x, yi)], sd + side + 20, w=9)
    if P["mouth"] == "snarl":
        # wide open snarl: dark mouth with two fangs and a row of teeth
        blob(svg, np.array([(248, 282), (340, 282), (344, 318), (300, 336), (250, 318)], float), MOUTH, sd + 42, line=3.6, pieces=2,
             extra=lambda cid: [fillp(np.array([(254, 284), (262, 296), (270, 284)], float), CREAM),
                                fillp(np.array([(326, 284), (334, 296), (340, 284)], float), CREAM)])
    else:
        # open panting mouth with a tongue
        blob(svg, np.array([(256, 290), (336, 286), (340, 316), (300, 332), (258, 316)], float), MOUTH, sd + 43, line=3.6, pieces=2)
        blob(svg, ellipse_pts(300, 320, 18, 10, 12, seed=sd + 44, lump=0.03), TONGUE, sd + 45, line=3.0, pieces=1)

# ================================================================== STRAY DOG
def dog_head(expr):
    cfg = DOG_EXPR[expr]
    eyes = cfg["eyes"]
    def d(svg):
        sd = 65000
        ear_l = [(124, 170), (92, 30), (196, 130)]; ear_r = [(316, 170), (348, 30), (244, 130)]
        for ear in (ear_l, ear_r):
            blob(svg, np.array(ear, float), GOLD_D, sd + 1, line=5.0)
        fur = barbed(ellipse_pts(220, 220, 118, 96, 28, seed=sd + 2, lump=0.02), sd + 3, amp=12, every=2)
        blob(svg, fur, gold_grad(svg), sd + 4, line=5.6, pieces=3,
             extra=lambda cid: hatch((110, 100, 330, 340), spacing=10, slant=0.4, color=FINE, w=2.0, op=0.6, seed=sd + 98))
        muzzle = [(196, 252), (334, 246), (358, 286), (336, 326), (196, 318)]
        blob(svg, np.array(muzzle, float), GOLD_L, sd + 5, line=5.0)
        dog_face(svg, expr, sd + 100)

        blob(svg, ellipse_pts(352, 270, 16, 12, 10, seed=sd + 40, lump=0.05), INK, sd + 41, line=3.4)

    return d

# ================================================================== SECOND TRAINER (bowler hat, thin moustache)
TRAINER2_POSE = {
    #          eye_open brow_dy   mouth
    "neutral": dict(open=0.5, brow=0,   mouth="flat"),
    "anger":   dict(open=0.3, brow=14,  mouth="snarl"),
    "fear":    dict(open=1.0, brow=-12, mouth="O"),
}

def trainer2_head(expr):
    P = TRAINER2_POSE[expr]
    def d(svg):
        sd = 66000
        _shoulders(svg, [(136, 440), (144, 356), (178, 332), (262, 332), (296, 356), (304, 440)], GREEN, sd + 1,
                   trim=[(np.array([(178, 336), (262, 336), (236, 440), (204, 440)]), CREAM)], hatch_box=(150, 380, 290, 440))
        head = [(170, 150), (220, 132), (270, 150), (286, 220), (280, 300), (250, 344), (220, 352), (190, 344), (160, 300), (154, 220)]
        blob(svg, head, skin_grad(svg), sd + 3, line=5.4, pieces=3)
        # bowler: a dark dome and a wide brim
        blob(svg, np.array([(180, 130), (184, 62), (256, 62), (260, 130)], float), INK, sd + 4, line=4.0)
        blob(svg, np.array(ellipse_pts(220, 132, 84, 14, 18), float), INK, sd + 5, line=4.0)
        svg.add(fillp(np.array([(184, 118), (256, 118), (256, 126), (184, 126)], float), RED))
        wrinkles(svg, [[(186, 176), (220, 172), (254, 176)], [(170, 232), (182, 246)], [(270, 232), (258, 246)]], sd + 9)
        # small eyes with heavy lids
        if P["open"] < 0.2:
            svg.add(ink(cr([(172, 214), (186, 218), (200, 214)]), w=4.6, seed=sd + 10, color=INK, taper=0.3))
            svg.add(ink(cr([(240, 214), (254, 218), (268, 214)]), w=4.6, seed=sd + 11, color=INK, taper=0.3))
        else:
            for cx in (186, 254):
                W = cr([(cx - 11, 214), (cx - 4, 214 - 11 * P["open"]), (cx + 4, 214 - 11 * P["open"]), (cx + 11, 214), (cx + 5, 218), (cx - 5, 218)], closed=True, step=3)
                svg.add(fillp(W, LILAC), ink(W, w=3.2, seed=sd + int(cx), color=INK, closed=True))
                svg.add(fillp(ellipse_pts(cx, 215, 4.2, 4.4, 10, seed=sd + cx), INK))
        brow(svg, [(160, 196 + P["brow"]), (186, 190), (206, 196 + P["brow"] * 0.4)], sd + 20, w=7)
        brow(svg, [(234, 196 + P["brow"] * 0.4), (254, 190), (280, 196 + P["brow"])], sd + 21, w=7)
        # thin waxed moustache
        svg.add(ink(cr([(192, 286), (220, 280), (248, 286)]), w=5.0, seed=sd + 30, color=INK, taper=0.2))
        svg.add(ink(cr([(186, 280), (176, 288)]), w=3.2, seed=sd + 31, color=INK), ink(cr([(254, 280), (264, 288)]), w=3.2, seed=sd + 32, color=INK))
        if P["mouth"] == "snarl":
            blob(svg, np.array([(204, 306), (236, 306), (232, 318), (208, 318)], float), MOUTH, sd + 40, line=3.0)
        elif P["mouth"] == "O":
            blob(svg, ellipse_pts(220, 312, 10, 10, 12, seed=sd + 41, lump=0.03), MOUTH, sd + 42, line=3.0)
        else:
            svg.add(ink(cr([(204, 312), (220, 314), (236, 312)]), w=3.6, seed=sd + 43, color=INK, taper=0.3))
    return d

# ================================================================== DOCTOR (white coat, round glasses)
DOCTOR_POSE = {
    #          eye_open brow_dy
    "neutral": dict(open=0.5, brow=0),
    "fear":    dict(open=1.0, brow=-12),
}

def doctor_head(expr):
    P = DOCTOR_POSE[expr]
    def d(svg):
        sd = 67000
        _shoulders(svg, [(128, 440), (138, 356), (176, 332), (264, 332), (302, 356), (312, 440)], CREAM, sd + 1,
                   trim=[(np.array([(206, 336), (234, 336), (226, 440), (214, 440)]), CREAM_D)], hatch_box=(150, 380, 290, 440))
        head = ellipse_pts(220, 220, 96, 112, 24, seed=sd + 2, lump=0.05)
        blob(svg, head, skin_grad(svg), sd + 3, line=5.4, pieces=3)
        # short hair at the sides only
        svg.add(*hatch((120, 130, 320, 170), spacing=9, slant=0.3, color=FINE, w=2.0, op=0.7, seed=sd + 4))
        # round wire glasses over the eyes
        for cx in (186, 254):
            svg.add(ink(ellipse_pts(cx, 214, 22, 22, 14, seed=sd + 10 + cx), w=3.2, seed=sd + 20 + cx, color=INK, closed=True))
            W = cr([(cx - 10, 214), (cx - 4, 214 - 9 * P["open"]), (cx + 4, 214 - 9 * P["open"]), (cx + 10, 214), (cx + 5, 218), (cx - 5, 218)], closed=True, step=3)
            svg.add(fillp(W, LILAC), ink(W, w=2.8, seed=sd + cx, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx, 215, 4, 4, 10, seed=sd + cx + 1), INK))
        svg.add(ink([(208, 212), (232, 212)], w=2.8, seed=sd + 30, color=INK))
        brow(svg, [(160, 186 + P["brow"]), (186, 180), (206, 186 + P["brow"] * 0.4)], sd + 31, w=6)
        brow(svg, [(234, 186 + P["brow"] * 0.4), (254, 180), (280, 186 + P["brow"])], sd + 32, w=6)
        svg.add(ink(cr([(200, 284), (220, 288), (240, 284)]), w=3.4, seed=sd + 33, color=INK, taper=0.3))
        if P["brow"] < -5:
            blob(svg, ellipse_pts(220, 304, 10, 12, 12, seed=sd + 40, lump=0.03), MOUTH, sd + 41, line=3.0)
    return d

# ================================================================== RUNNER (singlet, headband, sweat)
RUNNER_POSE = {
    #          eye_open brow_dy  mouth
    "neutral": dict(open=0.5, brow=0,   mouth="flat"),
    "grief":   dict(open=0.4, brow=-10, mouth="sad"),
    "joy":     dict(open=0.15, brow=-6, mouth="grin"),
}

def runner_head(expr):
    P = RUNNER_POSE[expr]
    def d(svg):
        sd = 68000
        _shoulders(svg, [(120, 440), (130, 356), (176, 332), (264, 332), (310, 356), (320, 440)], CREAM, sd + 1,
                   trim=[(np.array([(186, 336), (254, 336), (220, 440), (206, 440)]), RED)], hatch_box=(140, 380, 300, 440))
        head = [(176, 120), (220, 104), (264, 120), (284, 200), (278, 290), (250, 336), (220, 346), (190, 336), (162, 290), (156, 200)]
        blob(svg, head, skin_grad(svg), sd + 2, line=5.4, pieces=3)
        # red headband with a knot at the side
        blob(svg, np.array([(160, 150), (220, 132), (280, 150), (282, 168), (220, 150), (158, 168)], float), RED, sd + 3, line=3.6)
        svg.add(fillp(ellipse_pts(286, 162, 9, 7, 10), RED))
        # sweat drops
        svg.add(fillp(ellipse_pts(150, 230, 5, 8, 8), LILAC), fillp(ellipse_pts(292, 268, 5, 8, 8), LILAC))
        wrinkles(svg, [[(186, 186), (220, 182), (254, 186)], [(170, 244), (182, 256)], [(270, 244), (258, 256)]], sd + 9)
        for cx in (186, 254):
            W = cr([(cx - 11, 224), (cx - 4, 224 - 11 * P["open"]), (cx + 4, 224 - 11 * P["open"]), (cx + 11, 224), (cx + 5, 228), (cx - 5, 228)], closed=True, step=3)
            svg.add(fillp(W, LILAC), ink(W, w=3.2, seed=sd + cx, color=INK, closed=True))
            svg.add(fillp(ellipse_pts(cx, 225, 4.2, 4.4, 10, seed=sd + cx + 2), INK))
        brow(svg, [(160, 202 + P["brow"]), (186, 198), (206, 202 + P["brow"] * 0.4)], sd + 20, w=6)
        brow(svg, [(234, 202 + P["brow"] * 0.4), (254, 198), (280, 202 + P["brow"])], sd + 21, w=6)
        m = P["mouth"]
        if m == "sad":
            svg.add(ink(cr([(200, 300), (210, 292), (220, 290), (230, 292), (240, 300)]), w=3.8, seed=sd + 30, color=INK, taper=0.3))
        elif m == "grin":
            blob(svg, np.array([(192, 290), (248, 290), (238, 314), (202, 314)], float), MOUTH, sd + 31, line=3.4, pieces=2)
        else:
            svg.add(ink(cr([(200, 296), (220, 298), (240, 296)]), w=3.6, seed=sd + 32, color=INK, taper=0.3))
    return d

# ================================================================== CROWD (small cheering heads)
def crowd_head(expr):
    def d(svg):
        sd = 69000
        hair = [INK, FINE, GOLD_D, INK, FINE]
        for k, cx in enumerate([148, 184, 220, 256, 292]):
            cy = 180 + (k % 2) * 30
            blob(svg, ellipse_pts(cx, cy + 40, 40, 52, 14, seed=sd + k, lump=0.04), SKIN, sd + 10 + k, line=4.0)
            svg.add(fillp(ellipse_pts(cx, cy - 26, 40, 18, 12, seed=sd + 20 + k), hair[k]))
            svg.add(fillp(ellipse_pts(cx - 14, cy + 30, 5, 5, 8), INK), fillp(ellipse_pts(cx + 14, cy + 30, 5, 5, 8), INK))
            blob(svg, np.array([(cx - 16, cy + 62), (cx + 16, cy + 62), (cx + 10, cy + 80), (cx - 10, cy + 80)], float), MOUTH, sd + 40 + k, line=2.6, pieces=1)
    return d

# ================================================================== helpers
HEAD_FNS = {"hicks": hicks_head, "lucas": lucas_head, "lorz": lorz_head, "carvajal": carvajal_head, "dog": dog_head,
            "trainer2": trainer2_head, "doctor": doctor_head, "runner": runner_head, "crowd": crowd_head}
ZOOM = 1.30   # head fills the frame: scale about the head centre

def portrait(drawfn, scale=1.0):
    """Head and shoulders at ZOOM, cropped to a 380 x 600 frame so the figure fills most of the picture."""
    svg = Svg(440, 600)
    svg.add('<g transform="translate(220 260) scale(%.2f) translate(-220 -200)">' % ZOOM)
    drawfn(svg)
    svg.add('</g>')
    img = svg.raster(scale)
    w, h = img.size
    return img.crop((int(30 * scale), 0, int(410 * scale), h))

def head_for(who, expr):
    fn = HEAD_FNS[who]
    return fn(expr)
