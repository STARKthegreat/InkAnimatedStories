"""Original cast for 'How One Priest Cancelled the Roman Empire'.
LAOCOON: tall, thin, stooped priest. Recognised by a huge hooked nose + wild pale barbed beard + gold laurel.
PRIAM:   huge pear-shaped king. Recognised by hanging jowls, black curled moustache, gold teeth, tiny crown.
ODYSSEUS: short and squat. Recognised by a giant crest helmet, solid black curly beard, gap-toothed grin."""
from rig import *
from kit import _normals

EXPR = {
    #          eyes    brow_dy brow_tilt mouth_open smile  nostril  shape
    "neutral": ("open",   0,    0.0,     0.0,     -0.1,  0.0, "wide"),
    "blink":   ("blink",  2,    0.0,     0.0,     -0.1,  0.0, "wide"),
    "anger":   ("anger",  10,   0.7,     0.75,    -0.4,  0.9, "wide"),
    "joy":     ("joy",   -10,  -0.2,     0.7,      1.0,  0.2, "wide"),
    "smug":    ("smug",  -3,   -0.25,    0.0,      0.7,  0.1, "wide"),
    "shock":   ("shock", -18,  -0.35,    1.0,      0.0,  0.3, "O"),
    "fear":    ("fear",  -12,  -0.5,     0.35,    -0.5,  0.4, "wide"),
}

def barbed(P, seed, amp=7, every=2):
    """Spiky edge for facial hair: push alternate points outward."""
    C = cr(P, closed=True, step=6); n = _normals(C); rng = np.random.default_rng(seed)
    cen = C.mean(0); out = []
    for i, (p, nn) in enumerate(zip(C, n)):
        if np.dot(p - cen, nn) < 0: nn = -nn
        k = rng.uniform(0.6, 1.3) * amp if i % every == 0 else -amp * 0.2
        out.append(p + nn * k)
    return np.array(out)

# =============================================================== LAOCOON
def laocoon_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    drop = mo * 58
    MY = 334
    def d(svg):
        sd = 1000
        # neck (thin, tendons, adam's apple)
        neck = np.array([(168, 318), (222, 322), (226, 428), (160, 428)])
        blob(svg, neck, SKIN, sd + 1, shade_poly=halfplane((185, 300), 265), shade_col=SKIN_D, line=3.6)
        svg.add(fine([(176, 360), (180, 424)], seed=sd + 2), fine([(212, 365), (210, 424)], seed=sd + 3))
        svg.add(ink([(203, 385), (211, 393), (204, 403)], w=2.4, seed=sd + 4))
        # skull
        skull = [(95, 125), (140, 55), (205, 38), (262, 62), (298, 118), (306, 178), (298, 205), (300, 262), (292, 300),
                 (278, 330), (250, 352), (190, 352), (140, 335), (100, 290), (80, 215)]
        skull = jaw_warp(skull, MY, drop, cx=230)
        sh_poly = halfplane((150, 0), 262)
        def skin_tex(cid):
            e = [fillp(sh_poly, SKIN_D), fillp(ellipse_pts(250, 110, 34, 24, 12, rot=-0.4), SKIN_L),
                 fillp(ellipse_pts(268, 262, 16, 22, 10), SKIN_L)]
            e += ticks((200, 230, 300, 300), 26, sd + 5, ln=4, ang=110, spread=40, w=1.5, op=0.55)
            e += dots((120, 70, 290, 160), 18, sd + 6, r=1.2, op=0.45)
            return e
        blob(svg, skull, SKIN, sd + 7, extra=skin_tex, line=4.4, pieces=3)
        # forehead wrinkles following the dome
        for k in range(3):
            y = 128 + k * 13 + bdy * (0.3 if expr in ("shock", "fear") else 0)
            svg.add(fine([(175, y + 12), (225, y - 2), (278, y + 6)], seed=sd + 10 + k, w=2.2))
        # ear
        ear = [(112, 190), (132, 185), (140, 215), (130, 250), (112, 248), (102, 222)]
        blob(svg, ear, SKIN, sd + 11, shade_poly=halfplane((120, 200), 265), shade_col=SKIN_D, line=3.4)
        svg.add(fine([(124, 200), (130, 222), (122, 238)], seed=sd + 12))
        # laurel wreath
        band = cr([(92, 140), (150, 118), (215, 112), (275, 122), (303, 140)])
        for i, p in enumerate(band[::5]):
            for sgn in (-1, 1):
                a = -0.5 + sgn * 0.7 + i * 0.03
                leaf = ellipse_pts(p[0] + math.cos(a) * 9, p[1] + math.sin(a) * 9 - 2, 11, 4.5, 10, rot=a)
                svg.add(fillp(leaf, GOLD if (i + sgn) % 3 else GOLD_D), ink(leaf, w=1.8, closed=True, seed=sd + 30 + i * 2 + sgn))
        svg.add(sparkle(240, 108, 7))
        # cheek / nasolabial folds, jowl
        svg.add(fine([(268, 290), (255, 312 + drop * 0.4), (250, 335 + drop * 0.8)], seed=sd + 13, w=2.6))
        svg.add(fine([(200, 250), (215, 275), (212, 300)], seed=sd + 14, w=2.2))
        # beard (pale, barbed) -- warped with the jaw
        beard = [(196, 300), (232, 322), (262, 348), (316, 346), (338, 360), (328, 400), (304, 436), (280, 480), (252, 438), (218, 405), (194, 352)]
        beard = jaw_warp(beard, MY - 8, drop, cx=265)
        B = barbed(beard, sd + 15, amp=8)
        svg.add(fillp(B, CREAM))
        cid = svg.clip(pathd(B))
        svg.clipped(cid, [fillp(halfplane((240, 300), 250), CREAM_D)] + dash_rows((180, 300, 345, 490), sd + 16, gap=11, dash=7, slant=75, color=FINE, op=0.5))
        svg.add(ink(np.vstack([B, B[:1]]), w=2.8, seed=sd + 17, wob=0.2))
        # mouth over the beard (wide enough to clear the moustache)
        mouth(svg, 272, MY, 68 + sm * 14, open_=mo, smile=sm, seed=sd + 18, shape=shape)
        # moustache (pale barbed), lifts with smile
        lift = sm * 6
        mus = [(234, 304 - lift), (262, 296), (300, 299), (334, 310 - lift), (322, 320 - lift), (296, 314), (266, 313), (244, 322 - lift)]
        M = barbed(mus, sd + 19, amp=5)
        svg.add(fillp(M, CREAM), ink(np.vstack([M, M[:1]]), w=2.6, seed=sd + 20, wob=0.2))
        svg.add(*dash_rows((238, 296, 332, 318), sd + 21, gap=9, dash=6, slant=20, op=0.5))
        # eyes: small, crowded toward the nose
        look = (0.5, 0) if expr != "fear" else (-0.6, 0)
        eye(svg, 222, 210, 10.5, eyes, look=look, seed=sd + 40)
        eye(svg, 266, 206, 9.5, eyes, look=look, seed=sd + 50)
        # brows: pale, bushy, driven by expression
        for (x0, x1, base, sgn) in ((200, 240, 186, -1), (250, 288, 182, 1)):
            inner_y = base + bdy + btilt * 14 * (1 if sgn < 0 else 0) * 1
            yl = base + bdy - (btilt * 12 if sgn < 0 else -btilt * 12) * 0.0
            if sgn < 0:
                pts = [(x0, base + bdy - btilt * 4), ((x0 + x1) / 2, base + bdy - 5), (x1, base + bdy + btilt * 12)]
            else:
                pts = [(x0, base + bdy + btilt * 12), ((x0 + x1) / 2, base + bdy - 5), (x1, base + bdy - btilt * 4)]
            brow(svg, pts, sd + 60 + sgn, pale=True, w=7)
        if expr == "anger":
            svg.add(fine([(244, 184), (247, 198)], seed=sd + 70, w=2.4), fine([(238, 186), (240, 196)], seed=sd + 71, w=2.0))
        # THE NOSE: huge hook, drawn last so it overlaps
        nose = [(275, 198), (296, 212), (322, 244), (342, 276), (344, 296), (328, 306), (306, 300), (290, 290), (280, 276), (282, 240)]
        blob(svg, nose, SKIN, sd + 80, shade_poly=halfplane((300, 300), 200), shade_col=SKIN_D,
             light_poly=ellipse_pts(316, 246, 8, 26, 10, rot=-0.6), light_col=SKIN_L, line=4.2)
        nostril(svg, 304, 294, 9, nf, sd + 81)
        svg.add(*ticks((300, 255, 335, 290), 6, sd + 82, ln=3, ang=80, w=1.4, op=0.6))
        if expr in ("shock", "fear"):
            for k in range(3):
                svg.add(ink([(330 + k * 10, 150 + k * 6), (336 + k * 10, 160 + k * 6)], w=3, seed=sd + 90 + k, color="#5d8fd6"))
        return {}
    return part("lao_head_" + expr, 360, 500, (192, 424), d)

def laocoon_body():
    def d(svg):
        sd = 2000
        robe = [(150, 120), (250, 118), (292, 165), (296, 360), (305, 620), (330, 905), (335, 950), (75, 955), (92, 700), (112, 420), (120, 170)]
        def tex(cid):
            e = [fillp(halfplane((150, 0), 266), CREAM_D)]
            for k, x in enumerate([130, 170, 215, 255, 290]):
                e.append(fine([(x, 300 + k * 20), (x - 6 + k * 3, 620), (x - 14 + k * 6, 940)], w=2.2, seed=sd + 10 + k))
            e += meander(60, 880, 350, 34, sd + 20)
            sash = np.array([(120, 175), (160, 160), (300, 420), (296, 470)])
            e.append(fillp(sash, RED)); e.append(fillp(halfplane((150, 170), 248), RED_D, 0.0))
            e.append(ink([(120, 175), (296, 470)], w=2.6, seed=sd + 30)); e.append(ink([(160, 160), (300, 420)], w=2.6, seed=sd + 31))
            e += ticks((60, 120, 340, 950), 40, sd + 32, ln=5, ang=95, spread=20, w=1.5, op=0.4)
            return e
        blob(svg, robe, CREAM, sd, extra=tex, line=4.6, pieces=3)
        # rolled collar
        col = [(140, 118), (205, 135), (262, 115), (250, 140), (205, 158), (150, 140)]
        blob(svg, col, CREAM, sd + 40, shade_poly=halfplane((200, 150), 0), shade_col=CREAM_D, line=3.4)
        # sandalled feet
        for k, (fx, fl) in enumerate([(115, -1), (250, 1)]):
            ft = [(fx - 30, 948), (fx + 42, 944), (fx + 62, 962), (fx + 40, 975), (fx - 30, 975)]
            blob(svg, ft, SKIN, sd + 50 + k, shade_poly=halfplane((fx, 965), 0), shade_col=SKIN_D, line=3.4)
            for j in range(3):
                svg.add(ink([(fx - 5 + j * 18, 946), (fx + j * 18, 972)], w=3, seed=sd + 55 + j + k * 5, color=RED_D))
            for j in range(4):
                svg.add(fine([(fx + 44 + j * 4, 960 + j * 3), (fx + 48 + j * 4, 966 + j * 2)], w=1.6, seed=sd + 60 + j + k * 7))
        return {"neck": (200, 130), "shL": (140, 175), "shR": (272, 172)}
    return part("lao_body", 400, 990, (205, 970), d)

LAO_SPECIAL = {
    # name: (upper-arm direction deg, forearm direction deg)  -- drawn in final orientation
    "chop_up":   (-80, -150),
    "chop_down": (-20, -45),
}
def laocoon_special(name, side="R"):
    d1, d2 = LAO_SPECIAL[name]
    def d(svg):
        sh = (200, 200)
        a = limb(svg, sh, 175, 165, d1 - d2, 46, 26, CREAM, CREAM_D, seed=3500 + len(name), sleeve_len=1.0, direction=d1)
        el = a["elbow"][:2]
        if name == "chop_up":
            # loose sleeve drops toward the ground from the raised arm
            drape = [(sh[0] + 14, sh[1] - 20), (el[0] + 16, el[1] + 6), (el[0] + 44, el[1] + 70), (el[0] + 26, el[1] + 96), (sh[0] + 34, sh[1] + 30)]
            blob(svg, drape, CREAM, 3550, shade_poly=halfplane(el, 90), shade_col=CREAM_D, line=3.6)
            svg.add(fine([(el[0] + 22, el[1] + 20), (el[0] + 34, el[1] + 80)], seed=3551))
        else:
            # sleeve swept back by the swing
            sw = [(sh[0] - 6, sh[1] + 20), (el[0] - 6, el[1] + 26), (el[0] - 100, el[1] + 90), (sh[0] - 80, sh[1] + 70)]
            blob(svg, sw, CREAM, 3560, shade_poly=halfplane(sh, 200), shade_col=CREAM_D, line=3.6)
        return a
    return part("lao_special_%s_%s" % (name, side), 400, 400, (200, 200), d, pad=220)

def laocoon_arm(bend, side="R"):
    if isinstance(bend, str):
        return laocoon_special(bend, side)
    def d(svg):
        a = limb(svg, (60, 50), 175, 165, bend, 46, 26, CREAM, CREAM_D, seed=3000 + int(bend) + (7 if side == "L" else 0), sleeve_len=1.45)
        return a
    return part("lao_arm%s_%d" % (side, bend), 420, 420, (60, 50), d, pad=200)

# =============================================================== PRIAM
def priam_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    drop = mo * 70; MY = 318
    def d(svg):
        sd = 4000
        head = [(130, 120), (175, 62), (240, 48), (305, 62), (345, 118), (360, 190), (372, 262), (392, 330), (380, 392), (340, 425),
                (280, 440), (190, 440), (128, 422), (90, 385), (82, 320), (100, 255), (108, 185)]
        head = jaw_warp(head, MY, drop, cx=236, band=60)
        def tex(cid):
            e = [fillp(halfplane((140, 0), 258), SKIN_D),
                 fillp(ellipse_pts(268, 110, 40, 24, 12), SKIN_L), fillp(ellipse_pts(330, 345 + drop * 0.6, 26, 34, 12), SKIN_L)]
            e += ticks((110, 260, 380, 420), 50, sd + 3, ln=4, ang=100, spread=50, w=1.5, op=0.55)
            e += dots((100, 300, 380, 430), 40, sd + 4, r=1.6, op=0.5)  # stubble
            return e
        blob(svg, head, SKIN, sd + 1, extra=tex, line=4.6, pieces=3)
        # jowl and double-chin folds (structure)
        svg.add(fine([(118, 300), (112, 352 + drop * 0.3), (140, 398 + drop)], seed=sd + 5, w=2.8))
        svg.add(fine([(356, 300), (370, 352 + drop * 0.3), (342, 398 + drop)], seed=sd + 6, w=2.8))
        svg.add(fine([(178, 410 + drop), (236, 425 + drop), (296, 410 + drop)], seed=sd + 7, w=2.6))
        svg.add(fine([(165, 430 + drop), (236, 446 + drop), (310, 430 + drop)], seed=sd + 8, w=2.2))
        svg.add(fine([(190, 268), (172, 320), (180, 350 + drop * 0.5)], seed=sd + 9, w=2.8))
        svg.add(fine([(282, 268), (300, 320), (292, 350 + drop * 0.5)], seed=sd + 10, w=2.8))
        # black hair tufts at the sides (barbed)
        for k, P in enumerate([[(100, 170), (128, 130), (150, 150), (130, 220), (105, 240)], [(340, 130), (368, 168), (374, 230), (350, 215), (338, 160)]]):
            Bh = barbed(P, sd + 11 + k, amp=7)
            svg.add(fillp(Bh, INK))
        # ears
        for k, ex in enumerate([92, 380]):
            E = ellipse_pts(ex, 255, 16, 30, 10)
            blob(svg, E, SKIN, sd + 14 + k, shade_poly=halfplane((ex, 255), 265), shade_col=SKIN_D, line=3.4)
            svg.add('<circle cx="%d" cy="290" r="5" fill="%s"/>' % (ex, GOLD), sparkle(ex + 2, 288, 4))
        # tiny crown
        crown = [(198, 70), (204, 30), (218, 52), (236, 18), (254, 52), (268, 30), (276, 70), (240, 78)]
        blob(svg, crown, GOLD, sd + 20, shade_poly=halfplane((236, 60), 265), shade_col=GOLD_D, line=3.4)
        svg.add('<circle cx="236" cy="56" r="7" fill="%s"/>' % RED, sparkle(240, 30, 9))
        # brows: solid black, barbed
        for (x0, x1, sgn) in ((178, 222, -1), (250, 296, 1)):
            if sgn < 0:
                pts = [(x0, 180 + bdy - btilt * 6), ((x0 + x1) / 2, 172 + bdy), (x1, 178 + bdy + btilt * 14)]
            else:
                pts = [(x0, 178 + bdy + btilt * 14), ((x0 + x1) / 2, 172 + bdy), (x1, 180 + bdy - btilt * 6)]
            brow(svg, pts, sd + 25 + sgn, w=11)
        # small eyes in stacked bags
        look = (0, 0.1)
        eye(svg, 202, 205, 11, eyes, look=look, seed=sd + 30, bags=3)
        eye(svg, 272, 205, 11, eyes, look=look, seed=sd + 40, bags=3)
        # mouth with gold teeth
        mouth(svg, 236, MY + 4, 124 + sm * 24, open_=mo, smile=sm, seed=sd + 50, gold_idx=(2, 7), shape=shape)
        # bulbous nose
        nose = ellipse_pts(236, 258, 30, 26, 14, seed=sd, lump=0.06)
        blob(svg, nose, SKIN, sd + 55, shade_poly=halfplane((236, 268), 200), shade_col=SKIN_D,
             light_poly=ellipse_pts(246, 246, 10, 8, 8), light_col=SKIN_L, line=4.0)
        nostril(svg, 220, 272, 7, nf, sd + 56, flip=-1); nostril(svg, 252, 272, 7, nf, sd + 57)
        svg.add(*dots((215, 240, 260, 275), 10, sd + 58, r=1.2, op=0.6))
        # BLACK CURLED MOUSTACHE (lifts on a grin, clears open mouth)
        lift = sm * 10 + mo * 6
        mus = [(236, 282), (282, 284), (330, 296 - lift), (356, 270 - lift), (366, 286 - lift), (344, 312 - lift), (296, 306 - lift * 0.5),
               (236, 300 - mo * 4), (176, 306 - lift * 0.5), (128, 312 - lift), (106, 286 - lift), (116, 270 - lift), (142, 296 - lift), (190, 284)]
        Mm = barbed(mus, sd + 60, amp=5, every=3)
        svg.add(fillp(Mm, INK))
        svg.add(*ticks((150, 285, 320, 300), 10, sd + 61, ln=7, ang=0, spread=15, w=1.6, color=COBALT_L, op=0.5))
        if expr in ("shock", "fear"):
            for k in range(4):
                svg.add(ink([(110 + k * 85, 105 + (k % 2) * 10), (116 + k * 85, 120 + (k % 2) * 10)], w=3, seed=sd + 90 + k, color="#5d8fd6"))
        return {}
    return part("pri_head_" + expr, 480, 500, (240, 405), d)

def priam_body():
    def d(svg):
        sd = 5000
        robe = [(210, 70), (380, 70), (470, 150), (540, 330), (560, 520), (530, 680), (470, 740), (120, 740), (60, 680), (40, 520), (60, 330), (120, 150)]
        def tex(cid):
            e = [fillp(halfplane((190, 0), 262), RED_D)]
            rng = np.random.default_rng(sd)
            for yy in range(130, 740, 72):
                for xx in range(40, 580, 78):
                    ox = 39 if (yy // 72) % 2 else 0
                    if (yy // 72 + xx // 78) % 3 == 0:
                        e += medallion(xx + ox, yy, 17, sd + yy + xx)
                    else:
                        e += scroll(xx + ox, yy, 15, sd + yy * 3 + xx, flip=1 if (xx // 78) % 2 else -1)
            e += meander(30, 690, 570, 40, sd + 7, color=GOLD)
            for k, x in enumerate([150, 250, 340, 440]):
                e.append(fine([(x, 420), (x + (k - 1.5) * 10, 730)], w=2.4, seed=sd + 10 + k))
            return e
        blob(svg, robe, RED, sd + 1, extra=tex, line=5.0, pieces=3)
        # gold collar
        col = [(185, 65), (295, 95), (405, 65), (420, 110), (295, 150), (170, 110)]
        blob(svg, col, GOLD, sd + 2, shade_poly=halfplane((295, 130), 0), shade_col=GOLD_D, line=3.6)
        for k in range(7):
            x = 200 + k * 33
            svg.add('<circle cx="%d" cy="%d" r="6" fill="%s"/>' % (x, 105 + 18 * math.sin((k / 6) * math.pi), RED))
        svg.add(sparkle(330, 105, 8))
        # belt over the belly
        belt = [(70, 470), (300, 500), (528, 470), (532, 500), (300, 532), (66, 500)]
        blob(svg, belt, GOLD, sd + 3, shade_poly=halfplane((300, 520), 0), shade_col=GOLD_D, line=3.4)
        svg.add(*medallion(300, 515, 24, sd + 4, ring=GOLD_L))
        # feet
        for k, fx in enumerate([180, 400]):
            ft = [(fx - 50, 735), (fx + 50, 732), (fx + 72, 752), (fx + 40, 768), (fx - 50, 768)]
            blob(svg, ft, GOLD, sd + 20 + k, shade_poly=halfplane((fx, 755), 0), shade_col=GOLD_D, line=3.4)
        return {"neck": (295, 80), "shL": (135, 160), "shR": (455, 160)}
    return part("pri_body", 600, 780, (295, 768), d)

def priam_arm(bend, side="R"):
    def d(svg):
        return limb(svg, (80, 70), 170, 140, bend, 92, 50, RED, RED_D, seed=6000 + int(bend) + (7 if side == "L" else 0), sleeve_len=1.35)
    return part("pri_arm%s_%d" % (side, bend), 420, 420, (80, 70), d, pad=200)

# =============================================================== ODYSSEUS
def odysseus_head(expr):
    eyes, bdy, btilt, mo, sm, nf, shape = EXPR[expr]
    if expr == "smug": mo, sm = 0.35, 1.0
    drop = mo * 52; MY = 300
    def d(svg):
        sd = 7000
        head = [(110, 180), (150, 130), (215, 118), (278, 140), (305, 200), (312, 262), (300, 318), (268, 352), (215, 362), (160, 350), (120, 318), (100, 250)]
        head = jaw_warp(head, MY, drop, cx=210)
        def tex(cid):
            e = [fillp(halfplane((140, 0), 258), SKIN_D), fillp(ellipse_pts(270, 255, 18, 22, 10), SKIN_L)]
            e += ticks((130, 220, 300, 300), 30, sd + 2, ln=4, ang=100, spread=40, w=1.5, op=0.55)
            return e
        blob(svg, head, SKIN, sd + 1, extra=tex, line=4.4, pieces=3)
        # ears
        E = ellipse_pts(104, 250, 14, 24, 10)
        blob(svg, E, SKIN, sd + 3, shade_poly=halfplane((104, 250), 265), shade_col=SKIN_D, line=3.2)
        # SOLID BLACK CURLY BEARD, barbed edge, wraps the jaw; mouth cut through it
        beard = [(108, 250), (128, 300), (165, 318), (210, 318), (258, 318), (300, 300), (316, 252), (322, 320), (296, 380), (250, 410), (200, 418), (150, 400), (112, 352)]
        beard = jaw_warp(beard, MY, drop, cx=212)
        Bb = barbed(beard, sd + 4, amp=9, every=2)
        svg.add(fillp(Bb, INK))
        for k in range(9):
            cx_, cy_ = 135 + (k % 5) * 40, 345 + (k // 5) * 30 + drop * 0.9
            t_ = np.linspace(0, 4.5, 12); r_ = 7 * (1 - t_ / 6)
            svg.add(ink(np.stack([cx_ + r_ * np.cos(t_ * (1 if k % 2 else -1)), cy_ + r_ * np.sin(t_)], 1), w=1.8, seed=sd + 10 + k, color=COBALT_L, op=0.45, wob=0.1))
        # mouth: gap-toothed
        mouth(svg, 214, MY + 6, 90 + sm * 18, open_=mo, smile=sm, seed=sd + 20, gap_idx=(3,), shape=shape)
        # moustache
        mus = [(150, 292), (214, 276), (278, 292), (290, 306), (250, 296 - sm * 4), (214, 292), (176, 296 - sm * 4), (140, 306)]
        Mm = barbed(mus, sd + 21, amp=4, every=2)
        svg.add(fillp(Mm, INK))
        # eyes
        eye(svg, 180, 220, 10, eyes, look=(0.3, 0), seed=sd + 30)
        eye(svg, 246, 220, 10, eyes, look=(0.3, 0), seed=sd + 40)
        for (x0, x1, sgn) in ((160, 200, -1), (228, 268, 1)):
            if sgn < 0:
                pts = [(x0, 198 + bdy - btilt * 4), ((x0 + x1) / 2, 192 + bdy), (x1, 198 + bdy + btilt * 12)]
            else:
                pts = [(x0, 198 + bdy + btilt * 12), ((x0 + x1) / 2, 192 + bdy), (x1, 198 + bdy - btilt * 4)]
            brow(svg, pts, sd + 50 + sgn, w=10)
        # fleshy round nose
        nose = ellipse_pts(214, 258, 22, 20, 12, seed=sd, lump=0.08)
        blob(svg, nose, SKIN, sd + 60, shade_poly=halfplane((214, 266), 200), shade_col=SKIN_D,
             light_poly=ellipse_pts(222, 250, 7, 6, 8), light_col=SKIN_L, line=3.8)
        nostril(svg, 202, 272, 6, nf, sd + 61, flip=-1); nostril(svg, 226, 272, 6, nf, sd + 62)
        # GIANT CREST HELMET (bronze/gold) with red horsehair crest
        crest = [(118, 92), (128, 20), (180, -40), (250, -62), (318, -40), (352, 20), (330, 90), (300, 60), (250, 40), (200, 50), (160, 80)]
        def crest_tex(cid):
            return [fillp(halfplane((240, 40), 250), RED_D)] + dash_rows((100, -50, 390, 120), sd + 71, gap=10, dash=9, slant=100, color=INK, op=0.55)
        blob(svg, crest, RED, sd + 70, extra=crest_tex, line=3.8)
        helm = [(92, 190), (100, 120), (150, 75), (215, 62), (285, 80), (322, 130), (326, 190), (300, 182), (290, 150), (210, 140), (130, 160), (122, 230), (100, 240)]
        def helm_tex(cid):
            return [fillp(halfplane((200, 60), 258), GOLD_D), fillp(ellipse_pts(260, 95, 26, 10, 10, rot=0.3), GOLD_L)] + \
                   [ink([(110 + k * 0, 175), (316, 165)], w=2.6, seed=sd + 80, color=INK)] + dots((110, 150, 320, 185), 14, sd + 81, r=2.2, color=INK, op=0.8)
        blob(svg, helm, GOLD, sd + 75, extra=helm_tex, line=4.2)
        svg.add(sparkle(262, 92, 10))
        return {}
    return part("ody_head_" + expr, 420, 480, (212, 440), d, pad=80)

def odysseus_body():
    def d(svg):
        sd = 8000
        # stubby legs
        for k, lx in enumerate([130, 250]):
            leg = capsule((lx, 380), (lx + 5, 500), 52, 44)
            blob(svg, leg, SKIN, sd + 1 + k, shade_poly=halfplane((lx, 400), 265), shade_col=SKIN_D, line=3.8)
            ft = [(lx - 35, 490), (lx + 45, 488), (lx + 60, 508), (lx - 35, 512)]
            blob(svg, ft, RED_D, sd + 5 + k, line=3.4)
            for j in range(3):
                svg.add(ink([(lx - 22, 410 + j * 26), (lx + 26, 418 + j * 26)], w=3.0, seed=sd + 10 + j + k * 4, color=RED_D))
        tunic = [(110, 40), (290, 40), (330, 120), (340, 260), (330, 400), (60, 400), (50, 260), (60, 120)]
        def tex(cid):
            return [fillp(halfplane((140, 0), 262), COBALT_D)] + dash_rows((40, 40, 350, 410), sd + 20, gap=13, dash=6, slant=60, color=INK, op=0.35)
        blob(svg, tunic, COBALT, sd + 21, extra=tex, line=4.6)
        # gold breastplate
        plate = [(95, 60), (305, 60), (320, 200), (290, 290), (110, 290), (80, 200)]
        def ptex(cid):
            return [fillp(halfplane((200, 0), 262), GOLD_D), fillp(ellipse_pts(250, 130, 30, 42, 12), GOLD_L),
                    ink([(200, 80), (200, 280)], w=2.4, seed=sd + 30, color=FINE, op=0.7),
                    ink([(110, 170), (155, 160), (200, 175)], w=2.4, seed=sd + 31, color=FINE, op=0.7),
                    ink([(200, 175), (250, 160), (300, 170)], w=2.4, seed=sd + 32, color=FINE, op=0.7)]
        blob(svg, plate, GOLD, sd + 33, extra=ptex, line=4.2)
        svg.add(sparkle(255, 112, 9))
        # leather strip skirt
        for k in range(8):
            x = 70 + k * 33
            strip = [(x, 285), (x + 30, 285), (x + 31, 380), (x + 1, 382)]
            blob(svg, strip, RED if k % 2 else RED_D, sd + 40 + k, line=3.0)
        belt = [(70, 280), (330, 280), (332, 302), (68, 302)]
        blob(svg, belt, GOLD_D, sd + 50, line=3.0)
        return {"neck": (200, 50), "shL": (70, 90), "shR": (325, 88)}
    return part("ody_body", 400, 520, (195, 505), d)

def odysseus_arm(bend, side="R"):
    def d(svg):
        return limb(svg, (60, 50), 120, 110, bend, 56, 44, SKIN, SKIN_D, seed=9000 + int(bend) + (7 if side == "L" else 0), sleeve_len=1.0, fore_col=SKIN)
    return part("ody_arm%s_%d" % (side, bend), 320, 320, (60, 50), d, pad=180)
