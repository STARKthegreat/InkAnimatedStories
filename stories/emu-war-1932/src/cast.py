"""Cast for 'The Emu War (1932)'.
MAJOR      (G.P.W. Meredith, a historical figure, drawn as a caricature): huge curled moustache under a cream pith helmet,
           square jaw, small eyes under heavy brows, a teal-blue tunic with mustard buttons.
FARMER     (a Great War veteran settled on marginal land): sun-creased face, wide-brimmed hat, a long brick-red shirt,
           hands cracked from the field. Recognised by the hat and the sagging shoulders.
EMU        a tall flightless bird: blue-grey neck, a shaggy brown body, long legs, a flat beak. Drawn at the same ink weight.
"""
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

def tear(svg, x, y, s=1.0, seed=0):
    P = np.array([(x, y), (x + 7 * s, y + 15 * s), (x, y + 25 * s), (x - 7 * s, y + 15 * s)])
    svg.add(fillp(jitter_poly(P, seed, 0.3), COBALT_L), outline(P, w=2.2, seed=seed))

def curl_moustache(svg, cx, cy, s, seed, lift):
    """Handlebar moustache: two thick curled wings with barbed edges."""
    for sg in (-1, 1):
        P = [(cx + sg * 6, cy - 6), (cx + sg * 40 * s, cy - 14 - lift), (cx + sg * 74 * s, cy - 22 - lift * 1.4),
             (cx + sg * 84 * s, cy - 8 - lift * 1.2), (cx + sg * 70 * s, cy + 2 - lift), (cx + sg * 44 * s, cy + 6), (cx + sg * 8, cy + 6)]
        B_ = barbed(P, seed + (sg > 0), amp=4 * s, every=2)
        svg.add(fillp(B_, INK), ink(np.vstack([B_, B_[:1]]), w=2.6, seed=seed + 5 + (sg > 0), wob=0.2))

# ================================================================== MAJOR
def major_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    drop = mo * 52; MY = 330
    def d(svg):
        sd = 50000
        neck = np.array([(192, 330), (262, 330), (272, 440), (182, 440)])
        blob(svg, neck, SKIN, sd + 1, shade_poly=halfplane((220, 300), 262), shade_col=SKIN_D, line=3.8)
        for k, ex in enumerate([112, 340]):
            E = ellipse_pts(ex, 260, 16, 28, 10, seed=sd + k)
            blob(svg, E, SKIN, sd + 2 + k, shade_poly=halfplane((ex, 260), 262), shade_col=SKIN_D, line=3.2)
        head = [(118, 170), (146, 110), (222, 88), (298, 110), (326, 170), (334, 240), (322, 306), (290, 344), (240, 366), (196, 362), (150, 340), (120, 300), (110, 236)]
        head = jaw_warp(head, MY, drop, cx=222, band=44)
        def tex(cid):
            e = [fillp(halfplane((200, 0), 262), SKIN_D), fillp(ellipse_pts(270, 170, 26, 16, 12, rot=-0.3), SKIN_L)]
            e += dots((130, 150, 320, 340), 16, sd + 6, r=1.4, op=0.4)
            return e
        blob(svg, head, SKIN, sd + 7, extra=tex, line=4.4, pieces=3)
        # pith helmet: cream dome with a mustard band
        helm = [(104, 136), (120, 58), (222, 14), (324, 58), (340, 136), (300, 118), (222, 106), (144, 118)]
        blob(svg, helm, CREAM, sd + 10, shade_poly=halfplane((200, 60), 262), shade_col=CREAM_D, line=4.0)
        svg.add(fillp(jitter_poly(np.array([(114, 118), (222, 100), (330, 118), (328, 138), (222, 120), (116, 138)]), sd + 11, 0.4), GOLD))
        svg.add(ink([(114, 118), (222, 100), (330, 118)], w=2.6, seed=sd + 12))
        # small eyes under heavy brows
        for (x0, x1, base, sgn) in ((160, 202, 206, -1), (242, 284, 206, 1)):
            if sgn < 0: pts = [(x0, base + bdy - btilt * 4), ((x0 + x1) / 2, base + bdy - 6), (x1, base + bdy + btilt * 12)]
            else: pts = [(x0, base + bdy + btilt * 12), ((x0 + x1) / 2, base + bdy - 6), (x1, base + bdy - btilt * 4)]
            brow(svg, pts, sd + 20 + sgn, w=8)
        eye(svg, 182, 240, 10, eyes, look=(0.2, 0), seed=sd + 30, bags=2, flip=-1)
        eye(svg, 262, 240, 10, eyes, look=(0.2, 0), seed=sd + 40, bags=2, flip=1)
        nose = ellipse_pts(222, 282, 22, 18, 12, seed=sd, lump=0.05)
        blob(svg, nose, SKIN, sd + 50, shade_poly=halfplane((222, 290), 200), shade_col=SKIN_D, line=3.6)
        nostril(svg, 208, 292, 5.5, nf, sd + 51, flip=-1); nostril(svg, 236, 292, 5.5, nf, sd + 52)
        curl_moustache(svg, 222, 316, 1.05, sd + 60, lift=sm * 8)
        mouth(svg, 222, MY - 12, 66 + sm * 12, open_=mo, smile=sm, seed=sd + 70, shape=shape)
        if expr == "grief":
            tear(svg, 170, 262, 0.9, sd + 80)
        return {}
    return part("maj_head_" + expr, 440, 480, (222, 420), d)

def major_body(legs=True):
    def d(svg):
        sd = 51000
        for k, lx in (enumerate([188, 260]) if legs else []):
            leg = capsule((lx, 600), (lx + (k * 2 - 1) * 6, 900), 58, 50, bulge=0.05)
            blob(svg, leg, COBALT_D, sd + k, shade_poly=halfplane((lx, 700), 262), shade_col=hexmix(COBALT_D, INK, 0.35), line=3.8)
            blob(svg, [(lx - 46, 896), (lx + 46, 896), (lx + 60, 930), (lx - 46, 936)], INK, sd + 5 + k, line=3.2)
        tunic = [(150, 110), (290, 110), (330, 160), (340, 360), (360, 600), (84, 600), (104, 360), (110, 160)]
        def tex(cid):
            e = [fillp(halfplane((200, 0), 262), COBALT_D)]
            e += [ink([(222, 170), (222, 560)], w=2.6, seed=sd + 8, color=INK, op=0.7)]
            for y in (210, 262, 314):
                for x in (196, 248):
                    e.append(fillp(ellipse_pts(x, y, 6, 6, 8), GOLD))
            return e
        blob(svg, tunic, COBALT, sd + 10, extra=tex, line=4.6, pieces=3)
        # sam browne belt + collar
        belt = np.vstack([cr([(92, 470), (222, 490), (352, 470)]), cr([(352, 500), (222, 520), (92, 500)])])
        blob(svg, belt, CREAM_D, sd + 20, shade_poly=halfplane((220, 500), 0), shade_col=CREAM, line=3.6)
        blob(svg, [(206, 460), (238, 460), (240, 512), (204, 512)], GOLD, sd + 21, line=3.0)
        col = [(176, 110), (268, 110), (246, 150), (198, 150)]
        blob(svg, col, CREAM, sd + 22, line=3.4)
        return {"neck": (222, 120), "shL": (120, 170), "shR": (322, 170)}
    return part("maj_body" if legs else "maj_body_nl", 440, 660, (222, 610), d)

def major_arm(bend, side="R"):
    def d(svg):
        a = limb(svg, (60, 50), 170, 150, bend, 40, 26, COBALT, COBALT_D, sleeve_len=1.0, seed=52000 + int(bend) + (7 if side == "L" else 0))
        return a
    return part("maj_arm%s_%d" % (side, bend), 420, 420, (60, 50), d, pad=200)

# ================================================================== FARMER
def farmer_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    # the farmer's features are drawn bigger and move further than the Major's, so the expressions read at small size
    bdy = bdy * 1.6; btilt = btilt * 1.9; sm = sm * 1.5; mo = min(1.0, mo * 1.2)
    er = 13.5 if eyes != "shock" else 17
    drop = mo * 50; MY = 330
    def d(svg):
        sd = 53000
        neck = np.array([(192, 330), (258, 330), (266, 440), (184, 440)])
        blob(svg, neck, SKIN, sd + 1, shade_poly=halfplane((220, 300), 262), shade_col=SKIN_D, line=3.8,
             extra=lambda c: [fine([(200, 360), (204, 428)], seed=sd + 2), fine([(246, 360), (240, 428)], seed=sd + 3)])
        for k, ex in enumerate([120, 322]):
            E = ellipse_pts(ex, 262, 14, 26, 10); blob(svg, E, SKIN, sd + 4 + k, line=3.0)
        head = [(136, 180), (152, 132), (222, 112), (292, 132), (308, 180), (312, 246), (300, 304), (272, 344), (222, 360), (172, 344), (144, 304), (134, 246)]
        head = jaw_warp(head, MY, drop, cx=222, band=44)
        def tex(cid):
            e = [fillp(halfplane((200, 0), 262), SKIN_D)]
            e += [fine([(170 + k * 28, 210 + (k % 2) * 6), (190 + k * 28, 214 + (k % 2) * 6)], seed=sd + 10 + k, w=1.6) for k in range(3)]   # sun creases
            e += ticks((150, 230, 300, 330), 26, sd + 13, ln=4, ang=100, spread=40, w=1.4, op=0.45)
            return e
        blob(svg, head, SKIN, sd + 14, extra=tex, line=4.4, pieces=3)
        # wide-brimmed hat, brick-red band
        hat = [(56, 178), (150, 118), (222, 96), (294, 118), (388, 178), (300, 160), (222, 150), (144, 160)]
        blob(svg, hat, CREAM_D, sd + 20, shade_poly=halfplane((200, 120), 262), shade_col=hexmix(CREAM_D, INK, 0.25), line=4.0)
        blob(svg, [(146, 124), (222, 112), (298, 124), (298, 146), (222, 134), (146, 146)], RED, sd + 21, line=3.0)
        for (x0, x1, base, sgn) in ((166, 204, 220, -1), (240, 278, 220, 1)):
            if sgn < 0: pts = [(x0, base + bdy - btilt * 4), ((x0 + x1) / 2, base + bdy - 6), (x1, base + bdy + btilt * 10)]
            else: pts = [(x0, base + bdy + btilt * 10), ((x0 + x1) / 2, base + bdy - 6), (x1, base + bdy - btilt * 4)]
            brow(svg, pts, sd + 30 + sgn, w=9)
        eye(svg, 184, 254, er, eyes, look=(0, 0.1), seed=sd + 40, bags=2, flip=-1)
        eye(svg, 260, 254, er, eyes, look=(0, 0.1), seed=sd + 50, bags=2, flip=1)
        nose = ellipse_pts(222, 292, 18, 16, 12, seed=sd, lump=0.05)
        blob(svg, nose, SKIN, sd + 60, shade_poly=halfplane((222, 300), 200), shade_col=SKIN_D, line=3.6)
        nostril(svg, 208, 302, 5, nf, sd + 61, flip=-1); nostril(svg, 236, 302, 5, nf, sd + 62)
        mouth(svg, 222, MY - 6, 76 + sm * 14, open_=mo, smile=sm, seed=sd + 70, gap_idx=(2,), shape=shape)
        # stubble
        svg.add(*dots((170, 320, 276, 344), 26, sd + 80, r=1.5, color=INK, op=0.55))
        if expr == "grief":
            tear(svg, 172, 270, 1.3, sd + 81); tear(svg, 270, 272, 1.3, sd + 82)
        return {}
    return part("far_head_" + expr, 440, 480, (222, 420), d)

def farmer_body(legs=True):
    def d(svg):
        sd = 54000
        for k, lx in (enumerate([192, 254]) if legs else []):
            leg = capsule((lx, 600), (lx + (k * 2 - 1) * 4, 900), 50, 42, bulge=0.06)
            blob(svg, leg, RED_D, sd + k, shade_poly=halfplane((lx, 700), 262), shade_col=hexmix(RED_D, INK, 0.3), line=3.8)
            blob(svg, [(lx - 40, 896), (lx + 40, 896), (lx + 52, 926), (lx - 40, 932)], INK, sd + 5 + k, line=3.2)
        shirt = [(164, 116), (280, 116), (318, 176), (330, 380), (340, 610), (104, 610), (114, 380), (126, 176)]
        def tex(cid):
            e = [fillp(halfplane((220, 0), 262), RED_D)]
            e += [ink([(222, 186), (222, 590)], w=2.4, seed=sd + 8, color=INK, op=0.6)]
            e += [fillp(np.array([(154, 380 + k * 40), (290, 380 + k * 40), (290, 392 + k * 40), (154, 392 + k * 40)]), CREAM_D, 0.8) for k in range(3)]   # patched
            return e
        blob(svg, shirt, RED, sd + 10, extra=tex, line=4.6, pieces=3)
        # overalls straps and pocket
        for sx in (176, 268):
            blob(svg, [(sx - 8, 170), (sx + 8, 170), (sx + 8, 330), (sx - 8, 330)], COBALT_D, sd + 20 + sx, line=3.0)
        blob(svg, [(180, 420), (262, 420), (264, 480), (178, 480)], COBALT_D, sd + 30, line=3.0)
        return {"neck": (222, 120), "shL": (120, 170), "shR": (324, 170)}
    return part("far_body" if legs else "far_body_nl", 440, 660, (222, 610), d)

def farmer_arm(bend, side="R"):
    def d(svg):
        a = limb(svg, (60, 50), 170, 156, bend, 40, 28, RED, RED_D, sleeve_len=1.0, seed=55000 + int(bend) + (7 if side == "L" else 0))
        return a
    return part("far_arm%s_%d" % (side, bend), 420, 420, (60, 50), d, pad=200)

# ================================================================== EMU
def emu_part(expr="neutral"):
    """A whole emu: thick blue-grey neck, a big shaggy brown body, long strong legs, a flat beak. One part, placed by the set."""
    def d(svg):
        sd = 56000
        # legs: long, thick, with three-toed feet
        for k, fx in enumerate([250, 350]):
            leg = capsule((fx, 560), (fx + (k * 2 - 1) * 6, 960), 34, 24, bulge=0.05)
            blob(svg, leg, COBALT_D, sd + k, shade_poly=halfplane((fx, 740), 262), shade_col=hexmix(COBALT_D, INK, 0.35), line=3.8,
                 extra=[ink([(fx - 12, 760), (fx - 10, 880)], w=2.2, seed=sd + 20 + k, color=INK, op=0.4)])
            for toe in (-1, 0, 1):
                blob(svg, capsule((fx + (k * 2 - 1) * 6, 960), (fx + (k * 2 - 1) * 6 + toe * 36 + 10, 972 + abs(toe) * 6), 14, 10), INK, sd + 5 + k * 3 + toe, line=2.6)
        # body: fat oval, shaggy feathers in two drab tones
        body = ellipse_pts(300, 470, 190, 124, 20, seed=sd, lump=0.035)
        def btex(cid):
            e = [fillp(halfplane((300, 380), 250), GOLD_D), fillp(ellipse_pts(230, 420, 110, 60, 14), shade(GOLD, 0.4), 0.5)]
            e += dash_rows((100, 340, 500, 600), sd + 3, gap=13, dash=14, slant=70, color=INK, op=0.6, w=2.6)
            e += dots((100, 340, 500, 600), 80, sd + 4, r=2.0, color=CREAM, op=0.5)
            return e
        blob(svg, body, GOLD_D, sd + 6, extra=btex, line=5.0, pieces=3)
        # tail: a few drab plumes at the back
        for k in range(4):
            svg.add(ink([(110, 430 + k * 22), (40 - k * 8, 440 + k * 26), (30 - k * 10, 480 + k * 30)], w=18, seed=sd + 40 + k, color=GOLD_D, taper=0.5))
        # neck: thick and sturdy, two tones
        neck_c = cr([(440, 400), (500, 240), (482, 110)])
        svg.add(ink(neck_c, w=86, seed=sd + 10, color=COBALT, taper=0.0), ink(neck_c, w=14, seed=sd + 11, color=COBALT_D, op=0.5, taper=0.0))
        for k in range(5):   # neck creases
            y = 150 + k * 50; x = 484 + (400 - y) * 0.06
            svg.add(ink([(x - 30, y), (x + 30, y + 4)], w=2.6, seed=sd + 30 + k, color=COBALT_D, op=0.5))
        # head: a big rounded head with a heavy brow ridge and a flat, hooked beak
        head = ellipse_pts(484, 96, 56, 40, 14, seed=sd + 12, lump=0.04)
        blob(svg, head, COBALT, sd + 13, shade_poly=halfplane((490, 90), 262), shade_col=COBALT_D, line=4.4)
        brow_ = [(428, 74), (470, 52), (520, 60), (528, 78), (480, 66), (440, 84)]
        blob(svg, brow_, COBALT_D, sd + 15, line=3.2)
        beak = [(528, 90), (578, 104), (584, 112), (528, 116)]
        blob(svg, beak, INK, sd + 14, line=3.0)
        eye_ = ellipse_pts(492, 80, 13, 11, 10)
        svg.add(fillp(eye_, GOLD_L), ink(eye_, w=2.8, closed=True, seed=sd + 16), '<circle cx="496" cy="81" r="5.5" fill="%s"/>' % INK, sparkle(489, 74, 3.6))
        return {}
    return part("emu", 680, 1000, (300, 600), d, pad=60)

def emu_chick():
    def d(svg):
        sd = 57000
        body = ellipse_pts(0, 0, 40, 28, 12, seed=sd, lump=0.03)
        blob(svg, body, GOLD, sd + 1, shade_poly=halfplane((0, 0), 262), shade_col=GOLD_D, line=3.2)
        for k in range(4): svg.add(ink([(-20 + k * 12, -4), (-14 + k * 12, 10)], w=2, seed=sd + 2 + k, color=INK, op=0.5))
    return part("emu_chick", 100, 70, (0, 0), d, pad=20)

