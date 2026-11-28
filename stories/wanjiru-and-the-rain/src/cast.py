"""Original cast for 'How One Song Brought Wanjiru Back From the Earth' (a Kikuyu legend).
WANJIRU  slim young woman. Recognised by huge beaded ear discs + beaded headband + cropped black hair.
WARRIOR  huge build, enormous square jaw, long ochre-coated braids, heavy brows.
ELDER    short, hunched, bald dome, giant pale barbed eyebrows, long carved staff.
MOTHER   wide and round, big green knotted headwrap, big collar of beads.
Designs are caricature in the shared ink style, inspired by Kikuyu dress and beadwork; not a documentary record."""
from rig import *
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
EXPR_LIST = ["neutral", "blink", "anger", "joy", "smug", "shock", "fear", "grief"]

def barbed(P, seed, amp=7, every=2):
    C = cr(P, closed=True, step=6); n = _normals(C); rng = np.random.default_rng(seed)
    cen = C.mean(0); out = []
    for i, (p, nn) in enumerate(zip(C, n)):
        if np.dot(p - cen, nn) < 0: nn = -nn
        k = rng.uniform(0.6, 1.3) * amp if i % every == 0 else -amp * 0.2
        out.append(p + nn * k)
    return np.array(out)

# ------------------------------------------------------------------ shared decoration kit
def tear(svg, x, y, s=1.0, seed=0):
    P = np.array([(x, y), (x + 7 * s, y + 15 * s), (x, y + 25 * s), (x - 7 * s, y + 15 * s)])
    svg.add(fillp(jitter_poly(P, seed, 0.3), COBALT_L), outline(P, w=2.2, seed=seed))

def sweat(svg, x, y, seed=0):
    tear(svg, x, y, 0.8, seed)

def bead_disc(svg, cx, cy, r, seed):
    svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, cy, r + 2.2, INK))
    for k, (rr, col) in enumerate([(r, GOLD), (r * 0.8, COBALT), (r * 0.6, CREAM), (r * 0.38, GREEN), (r * 0.16, GOLD_L)]):
        svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, cy, rr, col))
        if k < 4: svg.add(ink(ellipse_pts(cx, cy, rr, rr, 14), w=1.6, seed=seed + k, closed=True, color=FINE, op=0.7))
    for k in range(12):
        a = k * math.pi / 6
        svg.add(ink([(cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82), (cx + math.cos(a) * r * 0.97, cy + math.sin(a) * r * 0.97)], w=2.0, seed=seed + 10 + k, color=INK, op=0.8))
    svg.add(sparkle(cx + r * 0.35, cy - r * 0.4, 5))

def bead_arc(svg, cx, cy, rx, ry, a0, a1, r, seed, cols=None, gap=1.9):
    cols = cols or [CREAM, COBALT, GOLD, GREEN, CREAM, COBALT, GOLD_L]
    arc = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(a0, a1, 40)]
    arc = np.array(arc); d = np.hypot(*np.diff(arc, axis=0).T); s = np.concatenate([[0], np.cumsum(d)])
    n = int(s[-1] / (r * gap)); out = []
    for i in range(n):
        p = arc[min(np.searchsorted(s, i * r * gap), len(arc) - 1)]
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (p[0], p[1], r + 1.5, INK))
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (p[0], p[1], r, cols[i % len(cols)]))
    svg.add(*out)

def bead_collar(svg, cx, cy, rx, ry, rows, seed, r=6.5):
    for k in range(rows):
        bead_arc(svg, cx, cy, rx * (0.55 + 0.17 * k), ry * (0.55 + 0.2 * k), 0.12 * math.pi, 0.88 * math.pi, r, seed + k * 11,
                 cols=[[CREAM, COBALT, GOLD], [GOLD, GREEN, CREAM], [COBALT, CREAM, GOLD_L], [GREEN, GOLD, CREAM], [CREAM, GOLD, COBALT]][k % 5])

def band_strip(svg, pts, h, seed, base=GOLD, dcols=(COBALT, CREAM, GREEN)):
    top = cr(pts); bot = top + [0, h]
    poly = np.vstack([top, bot[::-1]])
    svg.add(fillp(jitter_poly(poly, seed, 0.4, closed=False) if False else poly, base))
    for i in range(3, len(top) - 3, 12):
        c = top[i] + [0, h / 2]; q = h * 0.32
        D = np.array([(c[0], c[1] - q), (c[0] + q * 0.9, c[1]), (c[0], c[1] + q), (c[0] - q * 0.9, c[1])])
        svg.add(fillp(D, dcols[(i // 12) % len(dcols)]))
    svg.add(ink(top, w=3.0, seed=seed + 1), ink(bot, w=3.0, seed=seed + 2))

def braid_rope(svg, p0, p1, w, seed, col=GOLD, shade_c=GOLD_D):
    C = capsule(p0, p1, w, w * 0.8)
    blob(svg, C, col, seed, shade_poly=halfplane(p0, 90 + 90), shade_col=shade_c, line=3.0)
    p0 = np.array(p0, float); p1 = np.array(p1, float); L = np.hypot(*(p1 - p0)); u = (p1 - p0) / L; nn = np.array([-u[1], u[0]])
    for k in range(int(L / 13)):
        c = p0 + u * (k * 13 + 8)
        svg.add(ink([c - nn * w * 0.38 - u * 3, c + nn * w * 0.38 + u * 3], w=2.0, seed=seed + 20 + k, color=FINE, op=0.8, taper=0.3))

def cloth_pattern(poly_bbox, seed, a=CREAM, b=GOLD, c=GREEN):
    """Geometric cloth: diamonds + dotted stripes."""
    x0, y0, x1, y1 = poly_bbox; out = []
    rng = np.random.default_rng(seed)
    for yy in np.arange(y0 + 20, y1, 54):
        for xx in np.arange(x0 + 16 + ((yy - y0) // 54 % 2) * 27, x1, 54):
            q = 13
            D = np.array([(xx, yy - q), (xx + q, yy), (xx, yy + q), (xx - q, yy)])
            out.append(fillp(D, [a, b, c][int((xx + yy) // 54) % 3]))
            out.append(ink(D, w=1.8, seed=int(xx * 7 + yy), closed=True, color=FINE, op=0.7))
    return out

# ================================================================== WANJIRU
def wanjiru_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    drop = mo * 40; MY = 318
    def d(svg):
        sd = 21000
        neck = np.array([(190, 326), (252, 326), (258, 440), (182, 440)])
        blob(svg, neck, SKIN, sd + 1, shade_poly=halfplane((205, 300), 262), shade_col=SKIN_D, line=3.6)
        # ears + the signature giant bead discs
        for k, ex in enumerate([108, 334]):
            E = ellipse_pts(ex, 255, 15, 27, 10, seed=sd + k)
            blob(svg, E, SKIN, sd + 2 + k, shade_poly=halfplane((ex, 255), 262), shade_col=SKIN_D, line=3.2)
        skull = [(124, 160), (150, 92), (220, 66), (292, 92), (318, 160), (330, 232), (318, 296), (282, 346), (242, 372), (198, 372), (158, 346), (122, 296), (110, 232)]
        skull = jaw_warp(skull, MY, drop, cx=221, band=50)
        def tex(cid):
            e = [fillp(halfplane((200, 0), 262), SKIN_D), fillp(ellipse_pts(268, 150, 26, 18, 12, rot=-0.3), SKIN_L),
                 fillp(ellipse_pts(160, 288, 24, 19, 12), SKIN_L), fillp(ellipse_pts(284, 288, 24, 19, 12), SKIN_L)]
            e += dots((140, 230, 300, 300), 14, sd + 6, r=1.4, op=0.4)
            return e
        blob(svg, skull, SKIN, sd + 7, extra=tex, line=4.4, pieces=3)
        for k, ex in enumerate([108, 334]):
            sgn = -1 if k == 0 else 1
            svg.add(ink([(ex, 280), (ex + sgn * 4, 292)], w=3, seed=sd + 8 + k))
            bead_disc(svg, ex + sgn * 6, 330, 34, sd + 20 + k * 40)
        # cropped black hair with tight-coil sheen + beaded headband
        hair = np.array([(104, 208), (104, 142), (130, 94), (188, 64), (252, 62), (308, 90), (336, 142), (336, 208), (318, 176), (284, 152), (221, 146), (158, 152), (124, 176)])
        svg.add(fillp(jitter_poly(hair, sd + 30, 0.7), INK))
        hc = svg.clip(pathd(hair))
        svg.clipped(hc, dots((100, 60, 340, 200), 80, sd + 31, r=1.8, color=COBALT_L, op=0.65))
        svg.add(outline(hair, w=3.4, seed=sd + 32))
        band_strip(svg, [(108, 172), (221, 150), (334, 172)], 30, sd + 33)
        # face
        for (x0, x1, base, sgn) in ((150, 206, 190, -1), (238, 292, 190, 1)):
            if sgn < 0:
                pts = [(x0, base + bdy - btilt * 4), ((x0 + x1) / 2, base + bdy - 6), (x1, base + bdy + btilt * 12)]
            else:
                pts = [(x0, base + bdy + btilt * 12), ((x0 + x1) / 2, base + bdy - 6), (x1, base + bdy - btilt * 4)]
            brow(svg, pts, sd + 40 + sgn, w=6.5)
        look = (0.2, 0.05)
        eye(svg, 178, 226, 12.5, eyes, look=look, seed=sd + 50, bags=1, lash_w=5.6, flip=-1)
        eye(svg, 264, 226, 12.5, eyes, look=look, seed=sd + 60, bags=1, lash_w=5.6, flip=1)
        nose = ellipse_pts(221, 274, 17, 14, 12, seed=sd, lump=0.05)
        blob(svg, nose, SKIN, sd + 70, shade_poly=halfplane((221, 280), 200), shade_col=SKIN_D, light_poly=ellipse_pts(227, 267, 6, 5, 8), light_col=SKIN_L, line=3.6)
        nostril(svg, 211, 282, 5.5, nf, sd + 71, flip=-1); nostril(svg, 231, 282, 5.5, nf, sd + 72)
        mouth(svg, 221, MY, 46 + sm * 14, open_=mo, smile=sm, seed=sd + 80, shape=shape)
        if sm > 0.5: svg.add(fine([(176, 300), (183, 312)], seed=sd + 90, w=2.2), fine([(266, 312), (274, 300)], seed=sd + 91, w=2.2))
        if expr == "grief":
            tear(svg, 168, 248, 1.0, sd + 92); tear(svg, 276, 252, 1.0, sd + 93)
        if expr in ("fear", "shock"):
            sweat(svg, 312, 190, sd + 94); sweat(svg, 130, 184, sd + 95)
        return {}
    return part("wan_head_" + expr, 440, 480, (221, 420), d)

def wanjiru_body():
    def d(svg):
        sd = 22000
        cloth = [(148, 112), (254, 112), (290, 156), (294, 330), (316, 620), (340, 950), (66, 950), (90, 620), (110, 330), (114, 156)]
        def tex(cid):
            e = [fillp(halfplane((190, 0), 268), COBALT_D)]
            e += cloth_pattern((60, 380, 350, 880), sd + 1, a=CREAM, b=GOLD, c=GREEN)
            e += meander(60, 900, 350, 44, sd + 2, color=GOLD)
            sash = np.array([(114, 170), (150, 150), (300, 430), (286, 480)])
            e += [fillp(sash, GOLD), fillp(sash, GOLD_D, 0.0), ink([(114, 170), (286, 480)], w=2.6, seed=sd + 3), ink([(150, 150), (300, 430)], w=2.6, seed=sd + 4)]
            e += ticks((60, 130, 350, 950), 40, sd + 5, ln=5, ang=95, spread=20, w=1.5, op=0.4)
            return e
        blob(svg, cloth, COBALT, sd, extra=tex, line=4.6, pieces=3)
        band_strip(svg, [(92, 372), (200, 392), (306, 372)], 30, sd + 10, base=CREAM, dcols=(GOLD, COBALT, GREEN))
        bead_collar(svg, 200, 116, 54, 34, 5, sd + 20, r=6)
        for k, fx in enumerate([128, 232]):
            ft = [(fx - 34, 946), (fx + 34, 944), (fx + 48, 966), (fx - 34, 974)]
            blob(svg, ft, SKIN, sd + 30 + k, shade_poly=halfplane((fx, 960), 0), shade_col=SKIN_D, line=3.4)
            svg.add(ink([(fx - 30, 948), (fx + 30, 946)], w=7, seed=sd + 36 + k, color=GOLD))
        return {"neck": (200, 120), "shL": (126, 166), "shR": (274, 166)}
    return part("wan_body", 400, 990, (200, 970), d)

def _bangles(svg, a, n=3, col=GOLD, w=34):
    wx, wy, ang = a["wrist"]
    for k in range(n):
        t = -10 - k * 9
        c = (wx + math.cos(ang) * t, wy + math.sin(ang) * t)
        nn = (-math.sin(ang), math.cos(ang))
        P = np.array([(c[0] - nn[0] * w / 2 - math.cos(ang) * 3, c[1] - nn[1] * w / 2 - math.sin(ang) * 3),
                      (c[0] + nn[0] * w / 2 - math.cos(ang) * 3, c[1] + nn[1] * w / 2 - math.sin(ang) * 3),
                      (c[0] + nn[0] * w / 2 + math.cos(ang) * 3, c[1] + nn[1] * w / 2 + math.sin(ang) * 3),
                      (c[0] - nn[0] * w / 2 + math.cos(ang) * 3, c[1] - nn[1] * w / 2 + math.sin(ang) * 3)])
        svg.add(fillp(P, [col, CREAM, COBALT][k % 3]), ink(P, w=2.0, closed=True, seed=900 + k))

def wanjiru_arm(bend, side="R"):
    def d(svg):
        a = limb(svg, (60, 50), 165, 150, bend, 38, 24, SKIN, SKIN_D, seed=23000 + int(bend) + (7 if side == "L" else 0))
        _bangles(svg, a, 3, w=30)
        return a
    return part("wan_arm%s_%d" % (side, bend), 420, 420, (60, 50), d, pad=200)

# ================================================================== WARRIOR
def warrior_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    drop = mo * 66; MY = 394
    def d(svg):
        sd = 24000
        # long ochre braids fall behind the head
        for k, (x0, x1) in enumerate([(138, 100), (156, 126), (176, 150), (364, 392), (384, 420), (402, 444)]):
            braid_rope(svg, (x0, 150), (x1, 440 + (k % 3) * 18), 24, sd + k * 3)
        neck = np.array([(200, 400), (340, 400), (352, 520), (188, 520)])
        blob(svg, neck, SKIN, sd + 10, shade_poly=halfplane((270, 400), 262), shade_col=SKIN_D, line=4.0)
        head = [(142, 168), (182, 100), (270, 74), (358, 100), (398, 168), (410, 258), (424, 346), (412, 414), (362, 456), (270, 470), (178, 456), (128, 414), (116, 346), (130, 258)]
        head = jaw_warp(head, MY, drop, cx=270, band=76)
        def tex(cid):
            e = [fillp(halfplane((236, 0), 262), SKIN_D), fillp(ellipse_pts(330, 160, 32, 20, 12, rot=-0.3), SKIN_L),
                 fillp(ellipse_pts(370, 360, 26, 38, 12), SKIN_L), fillp(ellipse_pts(172, 358, 20, 32, 12), SKIN_D, 0.0)]
            e += dots((150, 330, 392, 462), 70, sd + 12, r=1.8, color=INK, op=0.55)   # stubble
            e += ticks((150, 270, 392, 340), 24, sd + 13, ln=4, ang=100, w=1.5, op=0.45)
            e.append(fine([(270, 442 + drop), (270, 452 + drop)], seed=sd + 14, w=2.6))
            return e
        blob(svg, head, SKIN, sd + 15, extra=tex, line=5.0, pieces=3)
        # ears with small lilac rings
        for k, ex in enumerate([122, 418]):
            E = ellipse_pts(ex, 300, 14, 30, 10)
            blob(svg, E, SKIN, sd + 16 + k, shade_poly=halfplane((ex, 300), 262), shade_col=SKIN_D, line=3.2)
            svg.add(ink(ellipse_pts(ex + (-4 if k == 0 else 4), 338, 9, 9, 10), w=3.2, closed=True, seed=sd + 18 + k, color=CREAM))
        # ochre cap of braids + cobalt headband
        cap = np.array([(128, 214), (136, 140), (188, 84), (270, 62), (352, 84), (404, 140), (412, 214), (382, 158), (270, 134), (158, 158)])
        blob(svg, cap, GOLD, sd + 20, shade_poly=halfplane((236, 0), 262), shade_col=GOLD_D, line=4.0,
             extra=lambda c: [ink([(270, 66), (180 + k * 24, 190)], w=2.4, seed=sd + 21 + k, color=FINE, op=0.8) for k in range(1, 6)] + dots((130, 70, 410, 200), 50, sd + 22, r=1.6, color=FINE, op=0.5))
        band_strip(svg, [(126, 216), (270, 188), (414, 216)], 32, sd + 23, base=COBALT, dcols=(CREAM, GOLD, GREEN))
        # face: heavy brows, small crowded features
        for (x0, x1, base, sgn) in ((184, 252, 248, -1), (288, 356, 248, 1)):
            if sgn < 0:
                pts = [(x0, base + bdy - btilt * 4), ((x0 + x1) / 2, base + bdy - 8), (x1, base + bdy + btilt * 16)]
            else:
                pts = [(x0, base + bdy + btilt * 16), ((x0 + x1) / 2, base + bdy - 8), (x1, base + bdy - btilt * 4)]
            brow(svg, pts, sd + 30 + sgn, w=15)
        look = (0.2, 0.05)
        eye(svg, 220, 276, 11.5, eyes, look=look, seed=sd + 40, bags=2, lash_w=5.0, flip=-1)
        eye(svg, 322, 276, 11.5, eyes, look=look, seed=sd + 50, bags=2, lash_w=5.0, flip=1)
        nose = ellipse_pts(270, 332, 36, 28, 14, seed=sd, lump=0.06)
        blob(svg, nose, SKIN, sd + 60, shade_poly=halfplane((270, 340), 200), shade_col=SKIN_D, light_poly=ellipse_pts(282, 322, 12, 8, 8), light_col=SKIN_L, line=4.0)
        nostril(svg, 252, 344, 9, nf, sd + 61, flip=-1); nostril(svg, 288, 344, 9, nf, sd + 62)
        mouth(svg, 270, MY, 108 + sm * 22, open_=mo, smile=sm, seed=sd + 70, shape=shape)
        svg.add(ink([(190, 352), (200, 372), (214, 386)], w=2.6, seed=sd + 80, color=FINE, op=0.8), ink([(350, 352), (340, 372), (326, 386)], w=2.6, seed=sd + 81, color=FINE, op=0.8))
        svg.add(ink([(356, 288), (372, 330)], w=3.4, seed=sd + 82, color=SKIN_D))   # scar
        if expr in ("shock", "fear"):
            sweat(svg, 396, 210, sd + 90); sweat(svg, 140, 204, sd + 91)
        return {}
    return part("war_head_" + expr, 540, 560, (270, 505), d)

def warrior_body():
    def d(svg):
        sd = 25000
        for k, lx in enumerate([232, 372]):
            leg = capsule((lx, 620), (lx + (k * 2 - 1) * 8, 940), 100, 76, bulge=0.1)
            blob(svg, leg, SKIN, sd + 1 + k, shade_poly=halfplane((lx, 700), 262), shade_col=SKIN_D, line=4.0)
            for j in range(3):
                svg.add(fine([(lx - 22 + j * 20, 760 + j * 8), (lx - 18 + j * 20, 790 + j * 6)], seed=sd + 5 + j + k * 4, w=2.0))
            for j, yb in enumerate([890, 912]):
                B_ = np.array([(lx - 40, yb), (lx + 40, yb - 4), (lx + 40, yb + 14), (lx - 40, yb + 18)])
                blob(svg, B_, [COBALT_L, CREAM][j], sd + 8 + j + k * 3, line=3.0)
            ft = [(lx - 56, 936), (lx + 66, 934), (lx + 88, 962), (lx + 60, 984), (lx - 56, 984)]
            blob(svg, ft, GOLD_D, sd + 14 + k, shade_poly=halfplane((lx, 960), 0), shade_col=shade(GOLD_D), line=3.4)
        torso = [(176, 100), (424, 100), (506, 172), (520, 420), (474, 640), (126, 640), (80, 420), (94, 172)]
        def tex(cid):
            e = [fillp(halfplane((268, 0), 262), SKIN_D), fillp(ellipse_pts(396, 260, 54, 70, 14), SKIN_L)]
            e += [ink([(300, 160), (276, 240), (190, 262)], w=3.2, seed=sd + 20, color=FINE, op=0.8), ink([(300, 160), (330, 240), (420, 262)], w=3.2, seed=sd + 21, color=FINE, op=0.8)]
            for r_ in range(4):
                e.append(ink([(252, 330 + r_ * 56), (300, 340 + r_ * 56), (348, 330 + r_ * 56)], w=2.4, seed=sd + 22 + r_, color=FINE, op=0.7))
            e.append(ink([(300, 270), (300, 600)], w=2.4, seed=sd + 27, color=FINE, op=0.7))
            e += dots((100, 120, 520, 620), 40, sd + 28, r=1.6, op=0.45)
            return e
        blob(svg, torso, SKIN, sd + 30, extra=tex, line=5.0, pieces=3)
        # hide cape across one shoulder, hide skirt, wide belt
        cape = [(92, 150), (230, 100), (420, 380), (440, 560), (330, 520), (140, 330)]
        blob(svg, cape, GOLD_D, sd + 31, shade_poly=halfplane((200, 0), 262), shade_col=shade(GOLD_D, 0.5), line=4.2,
             extra=lambda c: dash_rows((60, 100, 460, 580), sd + 32, gap=14, dash=10, slant=70, color=INK, op=0.5, w=2.2) + dots((100, 120, 440, 560), 14, sd + 33, r=5, color=GOLD, op=0.9))
        for k in range(9):
            x = 126 + k * 45
            st = [(x, 600), (x + 45, 600), (x + 42, 800), (x + 2, 806)]
            blob(svg, st, GOLD if k % 2 else GOLD_D, sd + 40 + k, line=3.0)
        belt = np.vstack([cr([(122, 578), (300, 604), (478, 578)]), cr([(484, 630), (300, 658), (116, 630)])])
        blob(svg, belt, COBALT, sd + 50, shade_poly=halfplane((300, 650), 0), shade_col=COBALT_D, line=3.8,
             extra=[fillp(np.array([(160 + k * 56, 616 + 6 * math.sin((k / 5) * math.pi)), (182 + k * 56, 600 + 6 * math.sin((k / 5) * math.pi)), (204 + k * 56, 616 + 6 * math.sin((k / 5) * math.pi)), (182 + k * 56, 634 + 6 * math.sin((k / 5) * math.pi))]), [CREAM, GOLD, GREEN][k % 3]) for k in range(6)])
        return {"neck": (300, 130), "shL": (110, 190), "shR": (490, 190)}
    return part("war_body", 600, 1000, (300, 982), d)

def warrior_arm(bend, side="R"):
    def d(svg):
        a = limb(svg, (70, 60), 185, 170, bend, 74, 50, SKIN, SKIN_D, seed=26000 + int(bend) + (7 if side == "L" else 0))
        wx, wy, _ = a["elbow"]
        P = np.array([(wx - 40, wy - 70), (wx + 40, wy - 70), (wx + 42, wy - 48), (wx - 40, wy - 48)])
        _bangles(svg, a, 4, col=COBALT, w=52)
        return a
    return part("war_arm%s_%d" % (side, bend), 420, 420, (70, 60), d, pad=200)

# ================================================================== ELDER
def elder_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    drop = mo * 44; MY = 336
    def d(svg):
        sd = 27000
        neck = np.array([(184, 340), (260, 340), (268, 440), (176, 440)])
        blob(svg, neck, SKIN, sd + 1, shade_poly=halfplane((200, 340), 262), shade_col=SKIN_D, line=3.8,
             extra=lambda c: [fine([(196, 360), (200, 430)], seed=sd + 2), fine([(246, 360), (240, 430)], seed=sd + 3)])
        for k, ex in enumerate([98, 344]):   # big ears, stretched lobes with a ring
            E = ellipse_pts(ex, 250, 20, 42, 10)
            blob(svg, E, SKIN, sd + 4 + k, shade_poly=halfplane((ex, 250), 262), shade_col=SKIN_D, line=3.4)
            sg = -1 if k == 0 else 1
            L_ = [(ex - 12, 280), (ex + 12, 280), (ex + sg * 4 + 8, 340), (ex + sg * 4 - 8, 340)]
            blob(svg, L_, SKIN, sd + 6 + k, line=3.0)
            svg.add(ink(ellipse_pts(ex + sg * 4, 356, 14, 16, 12), w=4.2, closed=True, seed=sd + 8 + k, color=GOLD))
        skull = [(112, 210), (132, 122), (190, 72), (252, 66), (312, 98), (340, 172), (344, 250), (332, 312), (300, 356), (250, 374), (190, 372), (140, 340), (112, 290), (102, 246)]
        skull = jaw_warp(skull, MY, drop, cx=222, band=44)
        def tex(cid):
            e = [fillp(halfplane((170, 0), 262), SKIN_D), fillp(ellipse_pts(262, 112, 36, 22, 12, rot=-0.4), SKIN_L)]
            e += ticks((130, 200, 330, 330), 30, sd + 10, ln=4, ang=105, spread=50, w=1.5, op=0.55)
            e += dots((120, 90, 330, 330), 50, sd + 11, r=1.5, op=0.45)
            return e
        blob(svg, skull, SKIN, sd + 12, extra=tex, line=4.6, pieces=3)
        for k in range(4):   # wrinkles that follow the dome
            y = 116 + k * 15 + (bdy * 0.4 if expr in ("shock", "fear") else 0)
            svg.add(fine([(168, y + 12), (222, y - 2), (284, y + 8)], seed=sd + 13 + k, w=2.2))
        svg.add(fine([(124, 226), (118, 262)], seed=sd + 20, w=2.2), fine([(330, 226), (338, 262)], seed=sd + 21, w=2.2))
        svg.add(fine([(266, 280), (254, 316 + drop * 0.4), (252, 346 + drop * 0.8)], seed=sd + 22, w=2.6), fine([(178, 286), (190, 318 + drop * 0.4), (194, 346 + drop * 0.8)], seed=sd + 23, w=2.6))
        # wispy pale beard + side tufts (barbed)
        beard = [(154, 352), (196, 374), (250, 376), (294, 352), (276, 424), (224, 458), (172, 424)]
        beard = jaw_warp(beard, MY - 4, drop, cx=222)
        B_ = barbed(beard, sd + 24, amp=8)
        svg.add(fillp(B_, CREAM))
        bc = svg.clip(pathd(B_)); svg.clipped(bc, [fillp(halfplane((222, 380), 250), CREAM_D)] + dash_rows((140, 350, 300, 470), sd + 25, gap=11, dash=8, slant=80, color=FINE, op=0.5))
        svg.add(ink(np.vstack([B_, B_[:1]]), w=2.8, seed=sd + 26, wob=0.2))
        for k, P in enumerate([[(112, 196), (96, 150), (122, 164), (130, 220)], [(332, 196), (350, 150), (326, 164), (318, 220)]]):
            T_ = barbed(P, sd + 27 + k, amp=6); svg.add(fillp(T_, CREAM), ink(np.vstack([T_, T_[:1]]), w=2.4, seed=sd + 29 + k))
        mouth(svg, 222, MY + 4, 66 + sm * 10, open_=mo, smile=sm, seed=sd + 31, gap_idx=(1, 2, 4, 6), shape=shape)
        eye(svg, 172, 224, 9.5, eyes, look=(0.2, 0), seed=sd + 40, bags=3, flip=-1)
        eye(svg, 262, 224, 9.5, eyes, look=(0.2, 0), seed=sd + 50, bags=3, flip=1)
        # giant pale barbed eyebrows (the signature)
        for k, (pts, sg) in enumerate([([(116, 194), (158, 172), (202, 184), (194, 204), (158, 196), (122, 216)], -1), ([(244, 184), (286, 172), (330, 194), (322, 216), (286, 198), (248, 204)], 1)]):
            Bw = barbed([(x, y + bdy + (btilt * 8 if (sg < 0) == (x > 180) else -btilt * 8) * 0.0) for x, y in pts], sd + 60 + k, amp=10)
            svg.add(fillp(Bw, CREAM), ink(np.vstack([Bw, Bw[:1]]), w=2.6, seed=sd + 62 + k, wob=0.2))
            svg.add(*dash_rows((min(p[0] for p in pts), min(p[1] for p in pts) + bdy, max(p[0] for p in pts), max(p[1] for p in pts) + bdy), sd + 64 + k, gap=9, dash=7, slant=20, color=FINE, op=0.5, w=1.8))
        nose = [(210, 206), (246, 220), (258, 290), (242, 324), (208, 328), (192, 304), (198, 256)]
        blob(svg, nose, SKIN, sd + 70, shade_poly=halfplane((226, 320), 200), shade_col=SKIN_D, light_poly=ellipse_pts(240, 262, 8, 30, 10, rot=-0.1), light_col=SKIN_L, line=4.0)
        nostril(svg, 214, 318, 7, nf, sd + 71, flip=-1); nostril(svg, 240, 318, 7, nf, sd + 72)
        if expr in ("shock", "fear"):
            sweat(svg, 316, 120, sd + 90)
        return {}
    return part("eld_head_" + expr, 440, 480, (222, 408), d)

def elder_body():
    def d(svg):
        sd = 28000
        for k, fx in enumerate([160, 270]):
            ft = [(fx - 36, 600), (fx + 36, 598), (fx + 52, 618), (fx - 36, 626)]
            blob(svg, ft, SKIN, sd + k, shade_poly=halfplane((fx, 612), 0), shade_col=SKIN_D, line=3.4)
        cloak = [(150, 72), (290, 72), (352, 148), (388, 330), (408, 540), (312, 606), (136, 606), (36, 540), (56, 330), (92, 148)]
        def tex(cid):
            e = [fillp(halfplane((200, 0), 262), shade(GOLD_D, 0.5))]
            e += dash_rows((20, 70, 430, 610), sd + 1, gap=15, dash=11, slant=70, color=INK, op=0.5, w=2.2)
            e += dots((40, 90, 420, 590), 22, sd + 2, r=6, color=GOLD, op=0.8)
            e += meander(30, 560, 420, 34, sd + 3, color=CREAM)
            return e
        blob(svg, cloak, GOLD_D, sd + 4, extra=tex, line=4.6, pieces=3)
        under = [(170, 72), (270, 72), (292, 140), (150, 140)]
        blob(svg, under, CREAM, sd + 5, line=3.4)
        bead_collar(svg, 220, 78, 38, 24, 3, sd + 10, r=5)
        return {"neck": (220, 84), "shL": (92, 168), "shR": (348, 168)}
    return part("eld_body", 440, 640, (220, 616), d)

def elder_arm(bend, side="R"):
    def d(svg):
        a = limb(svg, (60, 50), 120, 110, bend, 46, 30, GOLD_D, shade(GOLD_D, 0.5), sleeve_len=1.45, seed=29000 + int(bend) + (7 if side == "L" else 0), fore_col=SKIN)
        return a
    return part("eld_arm%s_%d" % (side, bend), 320, 320, (60, 50), d, pad=180)

# ================================================================== MOTHER
def mother_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    drop = mo * 60; MY = 362
    def d(svg):
        sd = 30000
        neck = np.array([(200, 400), (320, 400), (336, 520), (184, 520)])
        blob(svg, neck, SKIN, sd + 1, shade_poly=halfplane((250, 400), 262), shade_col=SKIN_D, line=4.0)
        head = [(132, 204), (162, 124), (232, 86), (302, 88), (372, 126), (402, 204), (410, 294), (392, 374), (340, 432), (262, 454), (182, 432), (130, 374), (112, 294)]
        head = jaw_warp(head, MY, drop, cx=262, band=64)
        def tex(cid):
            e = [fillp(halfplane((220, 0), 262), SKIN_D), fillp(ellipse_pts(150, 322, 30, 24, 12), SKIN_L), fillp(ellipse_pts(372, 322, 30, 24, 12), SKIN_L), fillp(ellipse_pts(320, 150, 32, 18, 12, rot=-0.3), SKIN_L)]
            e += dots((140, 260, 390, 400), 24, sd + 2, r=1.4, op=0.4)
            return e
        blob(svg, head, SKIN, sd + 3, extra=tex, line=5.0, pieces=3)
        for k in range(2):  # double chin
            svg.add(fine([(180, 424 + drop + k * 12), (262, 446 + drop + k * 12), (344, 424 + drop + k * 12)], seed=sd + 4 + k, w=2.6))
        for k, ex in enumerate([118, 408]):
            E = ellipse_pts(ex, 298, 13, 24, 10); blob(svg, E, SKIN, sd + 6 + k, line=3.0)
            svg.add(ink(ellipse_pts(ex + (-3 if k == 0 else 3), 330, 11, 11, 10), w=3.6, closed=True, seed=sd + 8 + k, color=GOLD))
        # face
        for (x0, x1, base, sgn) in ((184, 236, 256, -1), (290, 342, 256, 1)):
            if sgn < 0:
                pts = [(x0, base + bdy - btilt * 4), ((x0 + x1) / 2, base + bdy - 6), (x1, base + bdy + btilt * 12)]
            else:
                pts = [(x0, base + bdy + btilt * 12), ((x0 + x1) / 2, base + bdy - 6), (x1, base + bdy - btilt * 4)]
            brow(svg, pts, sd + 20 + sgn, w=8.5)
        eye(svg, 220, 284, 12.5, eyes, look=(0.2, 0.1), seed=sd + 30, bags=2, flip=-1)
        eye(svg, 304, 284, 12.5, eyes, look=(0.2, 0.1), seed=sd + 40, bags=2, flip=1)
        nose = ellipse_pts(262, 336, 28, 24, 14, seed=sd, lump=0.06)
        blob(svg, nose, SKIN, sd + 50, shade_poly=halfplane((262, 344), 200), shade_col=SKIN_D, light_poly=ellipse_pts(272, 326, 9, 7, 8), light_col=SKIN_L, line=3.8)
        nostril(svg, 248, 346, 7, nf, sd + 51, flip=-1); nostril(svg, 276, 346, 7, nf, sd + 52)
        mouth(svg, 262, MY + 12, 84 + sm * 18, open_=mo, smile=sm, seed=sd + 60, shape=shape)
        # big green knotted headwrap with a geometric pattern
        wrap = np.array([(120, 238), (124, 146), (170, 92), (262, 66), (354, 92), (402, 146), (406, 238), (364, 196), (262, 176), (160, 196)])
        def wtex(cid):
            e = [fillp(halfplane((220, 0), 262), GREEN_D)] + cloth_pattern((110, 60, 420, 240), sd + 70, a=CREAM, b=GOLD, c=COBALT_L)
            return e
        blob(svg, wrap, GREEN, sd + 71, extra=wtex, line=4.4, pieces=3)
        knot = ellipse_pts(386, 78, 56, 38, 14, rot=-0.5, seed=sd + 72, lump=0.05)
        blob(svg, knot, GREEN, sd + 73, shade_poly=halfplane((380, 80), 262), shade_col=GREEN_D, line=4.2, extra=cloth_pattern((330, 30, 440, 120), sd + 74, a=CREAM, b=GOLD, c=COBALT_L))
        for k, P in enumerate([[(424, 60), (480, 20), (470, 74), (440, 90)], [(430, 96), (490, 100), (462, 130), (432, 112)]]):
            blob(svg, P, GREEN, sd + 75 + k, shade_poly=halfplane(P[0], 262), shade_col=GREEN_D, line=3.4)
        svg.add(ink([(160, 214), (262, 196), (364, 214)], w=3.4, seed=sd + 80, color=GOLD))
        if expr == "grief":
            tear(svg, 206, 312, 1.1, sd + 92); tear(svg, 318, 316, 1.1, sd + 93)
            tear(svg, 196, 340, 0.8, sd + 94)
        if expr in ("fear", "shock"):
            sweat(svg, 392, 178, sd + 95)
        return {}
    return part("mum_head_" + expr, 540, 560, (262, 500), d)

def mother_body():
    def d(svg):
        sd = 31000
        for k, fx in enumerate([220, 420]):
            ft = [(fx - 46, 742), (fx + 46, 740), (fx + 66, 764), (fx - 46, 774)]
            blob(svg, ft, SKIN, sd + k, shade_poly=halfplane((fx, 760), 0), shade_col=SKIN_D, line=3.6)
        wrap = [(204, 76), (436, 76), (536, 180), (588, 372), (600, 570), (566, 750), (76, 750), (40, 570), (52, 372), (104, 180)]
        def tex(cid):
            e = [fillp(halfplane((250, 0), 262), GREEN_D)] + cloth_pattern((40, 380, 600, 700), sd + 1, a=CREAM, b=GOLD, c=COBALT_L)
            e += meander(40, 690, 600, 52, sd + 2, color=COBALT)
            e += ticks((40, 100, 600, 740), 60, sd + 3, ln=5, ang=95, spread=20, w=1.5, op=0.35)
            e += [ink([(320, 400), (320, 690)], w=2.4, seed=sd + 4, color=FINE, op=0.6)]
            return e
        blob(svg, wrap, GREEN, sd + 5, extra=tex, line=5.0, pieces=3)
        top = cr([(66, 392), (320, 424), (574, 392)]); bot = cr([(574, 450), (320, 484), (66, 450)])
        sash = np.vstack([top, bot])
        blob(svg, sash, COBALT, sd + 6, shade_poly=halfplane((320, 470), 0), shade_col=COBALT_D, line=3.8,
             extra=[fillp(np.array([(108 + k * 58, 428 + 8 * math.sin((k / 8) * math.pi)), (132 + k * 58, 410 + 8 * math.sin((k / 8) * math.pi)), (156 + k * 58, 428 + 8 * math.sin((k / 8) * math.pi)), (132 + k * 58, 446 + 8 * math.sin((k / 8) * math.pi))]), [CREAM, GOLD][k % 2]) for k in range(8)])
        bead_collar(svg, 320, 88, 76, 46, 6, sd + 10, r=7)
        return {"neck": (320, 96), "shL": (110, 196), "shR": (530, 196)}
    return part("mum_body", 640, 790, (320, 776), d)

def mother_arm(bend, side="R"):
    def d(svg):
        a = limb(svg, (60, 50), 150, 130, bend, 82, 56, SKIN, SKIN_D, seed=32000 + int(bend) + (7 if side == "L" else 0))
        _bangles(svg, a, 4, col=GOLD, w=56)
        return a
    return part("mum_arm%s_%d" % (side, bend), 420, 420, (60, 50), d, pad=200)
