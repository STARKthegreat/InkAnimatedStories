"""Horse, serpents, extras, small animated props. Same ink, same flat palette."""
from rig import *
from kit import _normals
from cast import barbed

# =============================================================== THE HORSE
def horse(door=False, night=False):
    W_, D_ = (COBALT_D, "#121c4a") if night else (GOLD, GOLD_D)
    def d(svg):
        sd = 11000
        # platform + wheels
        plat = [(60, 1010), (840, 1010), (850, 1060), (50, 1060)]
        blob(svg, plat, D_, sd, line=4.4, extra=lambda c: wood_grain((50, 1010, 850, 1060), sd + 1, seam=22))
        # legs (stiff planks)
        for k, x in enumerate([190, 280, 600, 690]):
            leg = [(x - 34, 600), (x + 34, 600), (x + 30, 1012), (x - 30, 1012)]
            blob(svg, leg, W_ if k % 2 else D_, sd + 10 + k, line=4.0, extra=lambda c, x=x: wood_grain((x - 40, 590, x + 40, 1012), sd + 20 + x, seam=30, vertical=True))
            hoof = [(x - 38, 975), (x + 38, 975), (x + 42, 1012), (x - 42, 1012)]
            blob(svg, hoof, INK if not night else COBALT_D, sd + 30 + k, line=3.0)
        # barrel body
        body = [(110, 470), (220, 400), (520, 390), (720, 420), (790, 520), (760, 650), (600, 700), (260, 700), (120, 640), (85, 560)]
        def btex(cid):
            e = [fillp(halfplane((0, 570), 0), D_)] + wood_grain((70, 380, 800, 710), sd + 40, seam=36)
            for k in range(40):
                x = 120 + (k % 10) * 70; y = 430 + (k // 10) * 72
                e.append('<circle cx="%d" cy="%d" r="4" fill="%s"/>' % (x, y, INK))
            if door:
                dp = np.array([(360, 560), (520, 560), (520, 690), (360, 690)])
                e.append(fillp(dp, MOUTH))
                e += ticks((360, 560, 520, 690), 12, sd + 41, ln=8, ang=90, spread=40, w=2, color=INK, op=0.9)
            return e
        blob(svg, body, W_, sd + 45, extra=btex, line=5.0, pieces=3)
        if door:
            # chopped door hanging open, splinters
            dr = [(520, 560), (560, 600), (566, 740), (522, 694)]
            blob(svg, dr, D_, sd + 46, line=4.0)
            for k in range(7):
                x = 360 + k * 24
                svg.add(ink([(x, 560), (x + 6, 548 - (k % 3) * 8), (x + 12, 560)], w=2.6, seed=sd + 47 + k))
                svg.add(ink([(x, 690), (x + 6, 702 + (k % 2) * 8), (x + 12, 690)], w=2.6, seed=sd + 55 + k))
        # neck (angled forward) + big head
        neck = [(600, 470), (660, 300), (760, 170), (860, 175), (830, 300), (760, 490)]
        blob(svg, neck, W_, sd + 60, shade_poly=halfplane((700, 300), 235), shade_col=D_, line=4.6,
             extra=lambda c: wood_grain((580, 140, 880, 500), sd + 61, seam=34, vertical=True))
        hs = lambda P: [(760 + (x - 760) * 1.35, 150 + (y - 150) * 1.35) for x, y in P]
        head = hs([(720, 150), (770, 80), (850, 80), (950, 150), (1000, 215), (980, 260), (900, 250), (820, 245), (740, 215)])
        blob(svg, head, W_, sd + 62, shade_poly=halfplane((800, 250), 0), shade_col=D_, line=4.8,
             extra=lambda c: wood_grain((680, 40, 1060, 300), sd + 63, seam=30))
        ex, ey = hs([(845, 135)])[0]
        svg.add(fillp(ellipse_pts(ex, ey, 26, 18, 12), CREAM), ink(ellipse_pts(ex, ey, 26, 18, 12), w=3.6, closed=True, seed=sd + 64))
        svg.add('<circle cx="%.1f" cy="%.1f" r="10" fill="%s"/>' % (ex + 7, ey + 2, INK))
        nx, ny = hs([(975, 225)])[0]
        svg.add(ink([(nx - 10, ny - 8), (nx + 8, ny)], w=3.4, seed=sd + 65))
        mx = hs([(900, 248), (990, 240)])
        svg.add(ink(mx, w=3.2, seed=sd + 66))
        for k, (x, y) in enumerate(hs([(770, 85), (810, 78)])):
            E = [(x - 16, y + 12), (x - 4, y - 70), (x + 20, y + 8)]
            blob(svg, E, D_, sd + 67 + k, line=3.4)
        for k in range(9):
            x = 700 - k * 14; y = 120 + k * 42
            sl = [(x + 30, y), (x - 40, y + 14), (x - 34, y + 40), (x + 34, y + 30)]
            blob(svg, sl, D_ if k % 2 else RED_D, sd + 70 + k, line=3.0)
        # tail of rope
        for k in range(6):
            svg.add(ink([(110, 500), (60 - k * 6, 560 + k * 10), (40 - k * 8, 680 + k * 16)], w=5, seed=sd + 90 + k, color=D_))
            svg.add(ink([(110, 500), (60 - k * 6, 560 + k * 10), (40 - k * 8, 680 + k * 16)], w=1.6, seed=sd + 95 + k, color=INK, op=0.7))
        svg.add(sparkle(560, 420, 12))
        if night:   # firelight rim on the edges facing the blaze
            for k, pts in enumerate([[(220, 402), (520, 392), (720, 422), (790, 520)], [(760, 170), (860, 175), (830, 300), (770, 480)],
                                     [(780, 72), (895, 72), (1030, 165), (1095, 238)], [(745, 610), (760, 1000)], [(655, 610), (670, 1000)]]):
                svg.add(ink(pts, w=11, seed=11500 + k, color=NIGHT_LIT, taper=0.15))
                svg.add(ink(pts, w=3, seed=11510 + k, color=NIGHT_LIT_L, taper=0.2))
        # wheels
        for k, x in enumerate([140, 330, 570, 760]):
            Wl = ellipse_pts(x, 1065, 42, 42, 16)
            blob(svg, Wl, D_, sd + 100 + k, line=4.0)
            for j in range(4):
                a = j * math.pi / 4
                svg.add(ink([(x - 38 * math.cos(a), 1065 - 38 * math.sin(a)), (x + 38 * math.cos(a), 1065 + 38 * math.sin(a))], w=3, seed=sd + 110 + j + k * 5))
        return {"door": (440, 640, 0), "head": (850, 150, 0)}
    return part("horse%s%s" % ("_door" if door else "", "_night" if night else ""), 1110, 1120, (450, 1100), d, pad=60, scale=1.6)

# =============================================================== SERPENT (v2: girth, wedge head, gums, fin, belly plates)
def serpent(pose=0, flip=False):
    def d(svg):
        sd = 12000 + pose * 50
        if pose == 0:   # rising, head reared back
            spine = [(120, 1060), (300, 930), (190, 760), (300, 560), (430, 430), (520, 360)]
        else:           # lunging forward
            spine = [(120, 1060), (330, 940), (250, 740), (420, 600), (600, 520), (760, 500)]
        C = cr(spine, step=4); n = _normals(C)
        t = np.linspace(0, 1, len(C)); wd = 190 * (1 - 0.42 * t) * (1 + 0.06 * np.sin(t * 9))
        L_ = C + n * wd[:, None] / 2; R_ = C - n * wd[:, None] / 2
        body = np.vstack([L_, R_[::-1]])
        # dorsal fin (red, barbed) along the outer edge
        fin = []
        for i in range(8, len(C) - 6, 3):
            k = (i // 3) % 2
            fin.append(R_[i] - n[i] * (34 if k else 8) * (1 - 0.5 * t[i]))
        fin = np.vstack([R_[8:len(C) - 6][::-1], np.array(fin)])
        blob(svg, fin, RED, sd + 1, shade_poly=halfplane(C.mean(0), 260), shade_col=RED_D, line=3.4)
        def tex(cid):
            belly = np.vstack([C + n * (wd[:, None] * 0.05), (C + n * wd[:, None] / 2)[::-1]])
            e = [fillp(halfplane(C.mean(0) + [60, 0], 95), COBALT_D), fillp(belly, CREAM), fillp(halfplane(C.mean(0) + [60, 0], 95), CREAM_D, 0.0)]
            for i in range(0, len(C), 7):   # belly plates
                p0 = C[i] + n[i] * wd[i] * 0.05; p1 = C[i] + n[i] * wd[i] * 0.5
                e.append(ink([p0, p1], w=2.6, seed=sd + 200 + i, wob=0.2, taper=0.2))
            e += dash_rows((0, 250, 900, 1100), sd + 2, gap=15, dash=11, slant=25, color=INK, op=0.55, w=2.2)
            e += dots((0, 250, 900, 1100), 60, sd + 3, r=2.4, color=COBALT_L, op=0.7)
            return e
        blob(svg, body, COBALT, sd + 4, extra=tex, line=5.0, pieces=3)
        # ---- head: wedge with brow ridge, gums, fangs, forked tongue
        hx, hy = C[-1]; tdir = C[-1] - C[-6]; ang = math.atan2(tdir[1], tdir[0])
        def rot(P):
            P = np.array(P, float); c, s_ = math.cos(ang), math.sin(ang)
            return np.stack([hx + P[:, 0] * c - P[:, 1] * s_, hy + P[:, 0] * s_ + P[:, 1] * c], 1)
        gape = 0.85 if pose == 0 else 1.0
        mouth_in = rot([(-10, -14), (190, -40 * gape), (205, 30 + 40 * gape), (10, 40)])
        svg.add(fillp(mouth_in, MOUTH))
        # gums top + bottom, teeth rows, fangs
        svg.add(fillp(rot([(0, -16), (190, -44 * gape), (190, -30 * gape), (10, -2)]), GUM))
        svg.add(fillp(rot([(10, 36), (196, 34 + 44 * gape), (196, 22 + 44 * gape), (10, 26)]), GUM))
        for k in range(7):
            x = 40 + k * 22; yt = -6 - (x / 190) * 34 * gape
            T_ = rot([(x, yt), (x + 9, yt + 12), (x + 16, yt)])
            svg.add(fillp(T_, CREAM), ink(T_, w=1.4, closed=True, seed=sd + 300 + k, color=FINE))
            yb = 30 + (x / 190) * 40 * gape
            T2 = rot([(x + 6, yb), (x + 14, yb - 11), (x + 21, yb)])
            svg.add(fillp(T2, CREAM), ink(T2, w=1.4, closed=True, seed=sd + 320 + k, color=FINE))
        for k, fx in enumerate([150, 176]):
            yt = -6 - (fx / 190) * 34 * gape
            F = rot([(fx, yt), (fx + 8, yt + 42), (fx + 18, yt)])
            svg.add(fillp(F, CREAM), ink(F, w=2.0, closed=True, seed=sd + 340 + k))
        tongue = rot([(20, 16), (170, 28), (240, 4), (226, 26), (252, 44), (172, 38), (20, 26)])
        svg.add(fillp(tongue, RED), ink(tongue, w=2.0, closed=True, seed=sd + 350, color=RED_D))
        upper = rot([(-70, -60), (40, -96), (150, -84), (220, -56), (236, -38), (190, -44 * gape - 6), (20, -18), (-60, 0)])
        lower = rot([(-60, 20), (20, 36), (200, 34 + 44 * gape), (206, 54 + 44 * gape), (130, 70 + 30 * gape), (0, 72), (-70, 56)])
        for k, Pp in enumerate((lower, upper)):
            blob(svg, Pp, COBALT, sd + 10 + k, shade_poly=halfplane(Pp.mean(0) + rot([(0, 14)])[0] - [hx, hy], math.degrees(ang)), shade_col=COBALT_D, line=4.6,
                 extra=dots((hx - 160, hy - 160, hx + 260, hy + 200), 40, sd + 20 + k, r=2.6, color=COBALT_L, op=0.7))
        # chin plates
        for k in range(4):
            svg.add(ink(rot([(10 + k * 40, 60 + k * 2 * gape), (24 + k * 40, 44 + k * 3 * gape)]), w=2.2, seed=sd + 30 + k, color=INK))
        # brow ridge (heavy, barbed) + eye with slit pupil and hooded lid
        brow_ = rot([(-10, -86), (60, -108), (120, -100), (118, -84), (60, -88), (0, -70)])
        blob(svg, brow_, COBALT_D, sd + 40, line=3.4)
        e = rot([(64, -66)])[0]
        E = ellipse_pts(e[0], e[1], 22, 15, 14, rot=ang)
        svg.add(fillp(E, GOLD), ink(E, w=3.0, closed=True, seed=sd + 41))
        pup = rot([(66, -78), (70, -66), (66, -54), (62, -66)])
        svg.add(fillp(pup, INK))
        svg.add(fillp(rot([(42, -84), (88, -86), (86, -70), (44, -70)]), COBALT))   # hooded lid
        svg.add(ink(rot([(42, -72), (66, -70), (88, -74)]), w=3.6, seed=sd + 42))
        svg.add(sparkle(e[0] + 8, e[1] - 4, 6))
        nos = rot([(200, -46)])[0]
        svg.add(ink([(nos[0] - 6, nos[1] - 3), (nos[0] + 6, nos[1] + 3)], w=3.2, seed=sd + 43))
        return {"head": (hx, hy, ang)}
    return part("serpent2_%d" % pose, 1000, 1100, (120, 1060), d, pad=220)

def splash(frame):
    """Splash crown where a serpent breaks the surface."""
    def d(svg):
        rng = np.random.default_rng(27000 + frame)
        h = [60, 140, 190, 150, 90][frame % 5]
        pts = [(0, 200)]
        for k in range(9):
            x = 30 + k * 30; pk = h * (0.6 + 0.4 * rng.random()) if k % 2 else h * 0.25
            pts.append((x, 200 - pk))
        pts.append((300, 200))
        blob(svg, pts, COBALT_L, 27100 + frame, shade_poly=halfplane((150, 180), 0), shade_col=COBALT, line=3.6,
             extra=dash_rows((0, 0, 300, 200), 27200 + frame, gap=16, dash=8, slant=90, color=CREAM, op=0.8))
        for k in range(6):
            x = 20 + k * 52; y = 200 - h - 20 - rng.uniform(0, 50)
            dr = ellipse_pts(x, y, 7, 10, 8)
            svg.add(fillp(dr, CREAM), ink(dr, w=2.2, closed=True, seed=27300 + k + frame))
    return part("splash%d" % (frame % 5), 300, 210, (150, 200), d, pad=80)

# =============================================================== EXTRAS (single drawings, fewer marks)
def soldier(kind="trojan", var=0, pose="stand"):
    """Extras: same line, fewer marks. kind trojan (cobalt tunic) / greek (red tunic, crest)."""
    tun, tund = (COBALT, COBALT_D) if kind == "trojan" else (RED, RED_D)
    def d(svg):
        sd = 13000 + var * 97 + (500 if kind == "greek" else 0) + {"stand": 0, "tumble": 31, "cheer": 61, "crouch": 91}[pose] * 3
        rng = np.random.default_rng(sd)
        if pose == "tumble":
            svg.add('<g transform="rotate(%d 150 230)">' % (int(rng.choice([-70, -40, 60, 95]))))
        # legs
        for k, lx in enumerate([110, 175]):
            leg = capsule((lx, 300), (lx + (k * 2 - 1) * (14 if pose != "tumble" else 40), 420), 32, 28)
            blob(svg, leg, SKIN, sd + k, shade_poly=halfplane((lx, 300), 265), shade_col=SKIN_D, line=3.4)
        tunic = [(90, 170), (200, 170), (225, 310), (60, 310)]
        blob(svg, tunic, tun, sd + 3, shade_poly=halfplane((120, 0), 262), shade_col=tund, line=3.8)
        # arms
        arms = {"stand": [(-0.2, 0.1)], "cheer": [(-2.6, -0.6), (-0.5, -2.6)], "tumble": [(-2.2, 0.6), (-0.9, -2.0)], "crouch": [(-0.6, 0.6)]}[pose]
        for k, (a1, a2) in enumerate(arms if len(arms) > 1 else arms * 2):
            sx = 92 if k == 0 else 198
            a1_ = a1 if k == 0 else math.pi - a1 if pose == "stand" else a2
            el = (sx + 60 * math.cos(a1_ + math.pi / 2), 190 + 60 * math.sin(a1_ + math.pi / 2))
            if pose == "stand":
                el = (sx + (-12 if k == 0 else 12), 250)
            A = capsule((sx, 190), el, 28, 24)
            blob(svg, A, SKIN, sd + 10 + k, shade_poly=halfplane((sx, 190), 265), shade_col=SKIN_D, line=3.2)
            svg.add(fillp(ellipse_pts(el[0], el[1], 14, 13, 10), SKIN), ink(ellipse_pts(el[0], el[1], 14, 13, 10), w=2.6, closed=True, seed=sd + 12 + k))
        # head: lumpy, small features, one varying feature
        hy = 105
        head = ellipse_pts(150, hy, 70 + var * 6, 74, 14, seed=sd, lump=0.07)
        blob(svg, head, SKIN, sd + 20, shade_poly=halfplane((115, 0), 262), shade_col=SKIN_D, line=3.8,
             extra=lambda c: ticks((100, 90, 210, 160), 10, sd + 21, ln=4, ang=100, w=1.4, op=0.5))
        ey = 92
        emode = {"stand": "open", "cheer": "joy", "tumble": "shock", "crouch": "fear"}[pose]
        if var == 1:    # monobrow
            svg.add(ink([(124, 74), (150, 80), (186, 72)], w=9, seed=sd + 5, taper=0.25))
        for k_, ex in enumerate((138, 172)):
            eye(svg, ex, ey, 8.5, emode, look=(0.4, 0), seed=sd + ex, bags=1, lash_w=3.6)
        if var != 1:
            for k_, ex in enumerate((138, 172)):
                tilt = -4 if pose in ("tumble", "crouch") else 2
                svg.add(ink([(ex - 11, ey - 14 + (tilt if k_ == 0 else -tilt)), (ex + 10, ey - 15 - (tilt if k_ == 0 else -tilt))], w=5, seed=sd + 50 + k_, taper=0.3))
        if pose in ("cheer", "tumble"):
            mouth(svg, 158, 146, 40, 0.8 if pose == "tumble" else 0.6, 0.0 if pose == "tumble" else 0.8, sd + 30,
                  gap_idx=(2,) if var == 2 else (), shape="O" if pose == "tumble" else "wide")
        else:
            mouth(svg, 158, 148, 34, 0.0, -0.3 if pose == "crouch" else 0.1, sd + 31)
        if var == 2:    # stubble
            svg.add(*dots((116, 128, 196, 172), 30, sd + 33, r=1.6, color=INK, op=0.7))
        if var == 3:    # scar + jug ears
            svg.add(ink([(176, 70), (190, 104)], w=3.2, seed=sd + 34, color=RED_D))
            for ex_ in (80, 222):
                E = ellipse_pts(ex_, 110, 14, 22, 10); blob(svg, E, SKIN, sd + 35 + ex_, line=3.0)
        noseL = [48, 30, 22, 30][var % 4]
        nose = [(156, 90), (158 + noseL, 120 + noseL * 0.2), (150, 132)]
        blob(svg, nose, SKIN, sd + 22, shade_poly=halfplane((156, 125), 200), shade_col=SKIN_D, line=3.4)
        if var % 2 == 0:
            Mm = barbed([(126, 132), (158, 126), (190, 132), (186, 140), (158, 136), (130, 140)], sd + 32, amp=3)
            svg.add(fillp(Mm, INK))
        # helmet
        helm = [(78, 92), (90, 40), (150, 20), (212, 40), (224, 92), (205, 80), (150, 64), (96, 80)]
        blob(svg, helm, GOLD, sd + 40, shade_poly=halfplane((130, 0), 262), shade_col=GOLD_D, line=3.6)
        if kind == "greek":
            cr_ = [(100, 40), (120, -20), (190, -30), (215, 20), (180, 10), (130, 30)]
            blob(svg, cr_, RED, sd + 41, line=3.0, extra=dash_rows((90, -40, 220, 50), sd + 42, gap=9, dash=7, slant=100, color=INK, op=0.5))
        if pose == "tumble":
            svg.add('</g>')
            for k in range(3):
                svg.add(ink([(40 + k * 20, 30 + k * 6), (20 + k * 20, 10 + k * 6)], w=3, seed=sd + 70 + k))
        return {}
    return part("sold_%s_%d_%s" % (kind, var, pose), 300, 430, (150, 425), d, pad=90)

def spear_extra():
    def d(svg):
        blob(svg, capsule((10, 10), (10, 560), 8, 7), GOLD_D, 1, line=2.6)
        blob(svg, [(0, 20), (10, -40), (20, 20)], CREAM, 2, line=2.6)
    return part("spear_x", 20, 600, (10, 400), d, pad=50)

def aeneas(oar=True):
    def d(svg):
        sd = 14000
        cloak = [(120, 150), (240, 150), (300, 420), (330, 560), (40, 560), (80, 400)]
        blob(svg, cloak, RED, sd, shade_poly=halfplane((150, 0), 262), shade_col=RED_D, line=4.2,
             extra=lambda c: [fine([(x, 200), (x - 20, 550)], seed=sd + x) for x in (110, 170, 230)])
        tun = [(140, 170), (220, 170), (240, 400), (120, 400)]
        blob(svg, tun, CREAM, sd + 1, shade_poly=halfplane((160, 0), 262), shade_col=CREAM_D, line=3.4, extra=meander(110, 370, 250, 26, sd + 2))
        head = ellipse_pts(180, 95, 62, 70, 14, seed=sd, lump=0.06)
        blob(svg, head, SKIN, sd + 3, shade_poly=halfplane((150, 0), 262), shade_col=SKIN_D, line=3.8)
        hair = barbed([(118, 90), (130, 40), (180, 22), (232, 40), (246, 90), (220, 60), (150, 60)], sd + 4, amp=6)
        svg.add(fillp(hair, INK))
        circ = [(122, 66), (240, 66), (238, 80), (124, 80)]
        blob(svg, circ, GOLD, sd + 5, line=2.6); svg.add(sparkle(200, 70, 7))
        for ex in (168, 204):
            svg.add('<circle cx="%d" cy="100" r="6" fill="%s"/>' % (ex, LILAC), '<circle cx="%d" cy="101" r="3" fill="%s"/>' % (ex + 1, INK))
            svg.add(ink([(ex - 9, 92), (ex + 8, 89)], w=4, seed=sd + ex))
        svg.add(*blob_n([(190, 100), (222, 128), (192, 134)], sd + 6))
        svg.add(ink([(170, 150), (192, 154), (212, 148)], w=3, seed=sd + 7))
        jaw = [(130, 130), (180, 168), (232, 130)]
        svg.add(fine(jaw, seed=sd + 8))
        if oar:
            blob(svg, capsule((300, 200), (60, 620), 10, 10), GOLD_D, sd + 9, line=2.8)
            blob(svg, [(50, 600), (80, 610), (40, 700), (14, 690)], GOLD, sd + 10, line=3.0)
        else:  # a roast leg in hand
            blob(svg, capsule((250, 290), (300, 200), 12, 10), CREAM, sd + 12, line=2.6)
            blob(svg, ellipse_pts(310, 180, 34, 26, 12, rot=-0.8), GOLD_D, sd + 13, shade_poly=halfplane((310, 185), 0), shade_col=RED_D, line=3.2)
        svg.add(fillp(ellipse_pts(250, 290, 18, 16, 10), SKIN), ink(ellipse_pts(250, 290, 18, 16, 10), w=2.6, closed=True, seed=sd + 11))
        return {}
    return part("aeneas" + ("" if oar else "_feast"), 360, 720, (180, 560), d, pad=60)

def blob_n(pts, seed):
    P = jitter_poly(pts, seed, 0.5)
    return [fillp(P, SKIN), outline(pts, w=3.2, seed=seed)]

def caesar(expr="smug"):
    def d(svg):
        sd = 15000
        toga = [(100, 200), (270, 200), (320, 420), (340, 620), (40, 620), (60, 420)]
        def tex(cid):
            return [fillp(halfplane((140, 0), 262), CREAM_D), fillp(np.array([(100, 200), (140, 200), (330, 600), (290, 610)]), RED)] + \
                   [fine([(x, 260), (x - 25, 610)], seed=sd + x) for x in (110, 200, 260)]
        blob(svg, toga, CREAM, sd, extra=tex, line=4.2)
        neck = capsule((185, 210), (185, 150), 40, 36)
        blob(svg, neck, SKIN, sd + 1, shade_poly=halfplane((185, 0), 262), shade_col=SKIN_D, line=3.4)
        head = [(110, 90), (140, 30), (200, 18), (250, 40), (268, 100), (262, 150), (240, 180), (190, 195), (140, 178), (115, 140)]
        blob(svg, head, SKIN, sd + 2, shade_poly=halfplane((150, 0), 262), shade_col=SKIN_D, line=4.0,
             extra=lambda c: [fine([(140, y), (200, y - 6), (250, y)], seed=sd + y) for y in (52, 66)])
        # big ears (the feature), comb-over, laurel
        for k, ex in enumerate([104, 268]):
            E = ellipse_pts(ex, 110, 20, 34, 10)
            blob(svg, E, SKIN, sd + 3 + k, shade_poly=halfplane((ex, 110), 265), shade_col=SKIN_D, line=3.4)
        for k in range(6):
            svg.add(ink([(130 + k * 6, 60 - k * 2), (190, 30 + k * 2), (250, 50 + k * 3)], w=2.4, seed=sd + 10 + k, color=INK))
        band = cr([(108, 76), (190, 50), (272, 76)])
        for i, p in enumerate(band[::4]):
            for sgn in (-1, 1):
                a = sgn * 0.8 - 1.57 * 0 + 0.3 * sgn
                lf = ellipse_pts(p[0] + sgn * 4, p[1] - 6, 10, 4, 8, rot=a)
                svg.add(fillp(lf, GOLD), ink(lf, w=1.6, closed=True, seed=sd + 30 + i * 2 + (sgn > 0)))
        eye(svg, 168, 104, 9, expr, look=(0.3, 0), seed=sd + 50)
        eye(svg, 216, 104, 9, expr, look=(0.3, 0), seed=sd + 60)
        brow(svg, [(152, 88), (168, 84), (184, 90)], sd + 70, w=6); brow(svg, [(200, 90), (216, 84), (232, 88)], sd + 71, w=6)
        nose = [(192, 98), (214, 142), (196, 150), (184, 140)]
        blob(svg, nose, SKIN, sd + 72, shade_poly=halfplane((196, 140), 200), shade_col=SKIN_D, line=3.4)
        mouth(svg, 194, 166, 40 if expr != "shock" else 34, 0.0 if expr != "shock" else 0.9, 0.5 if expr != "shock" else 0.0, sd + 73, shape="O" if expr == "shock" else "wide")
        svg.add(fine([(160, 140), (156, 166), (166, 182)], seed=sd + 74, w=2.4), fine([(226, 140), (232, 166), (222, 182)], seed=sd + 75, w=2.4))
        return {}
    return part("caesar_" + expr, 380, 640, (190, 620), d, pad=60)

def gull(frame):
    def d(svg):
        up = [(-1, 0.6), (0, 0), (1, 0.6)][frame % 3]
        a = 30 * up[1]
        pts = [(0, 30 - a), (30, 30 + a * 0.2), (50, 34), (70, 30 + a * 0.2), (100, 30 - a)]
        svg.add(ink(pts, w=4.4, seed=16000 + frame, taper=0.4))
        svg.add(fillp(ellipse_pts(50, 34, 9, 5, 8), CREAM))
    return part("gull%d" % frame, 100, 60, (50, 34), d, pad=30)

def flame(frame, s=1.0, night=True):
    def d(svg):
        rng = np.random.default_rng(17000 + frame)
        for layer, (col, sc) in enumerate([(RED, 1.0), (GOLD, 0.7), (GOLD_L, 0.42)]):
            pts = []
            for k in range(9):
                t = k / 8.0; x = 100 + (t - 0.5) * 160 * sc
                y = 300 - (180 + rng.uniform(0, 110)) * sc * (1 - abs(t - 0.5) * 1.3) if k % 2 else 300 - 30 * sc * rng.uniform(0, 1)
                pts.append((x, y))
            P = np.array([(100 - 85 * sc, 300)] + pts + [(100 + 85 * sc, 300)])
            svg.add(fillp(jitter_poly(P, 17000 + frame + layer, 1.2), col))
            if layer == 0:
                svg.add(ink(P, w=2.6, seed=17100 + frame, color=RED_D, op=0.8, closed=True))
    return part("flame%d" % frame, 200, 310, (100, 300), d, pad=40)

def food_table():
    def d(svg):
        sd = 18000
        top = [(0, 120), (900, 120), (920, 170), (-20, 170)]
        blob(svg, top, GOLD_D, sd, line=4.4, extra=wood_grain((-30, 110, 930, 175), sd + 1, seam=20))
        cloth = [(-20, 160), (920, 160), (900, 330), (0, 330)]
        blob(svg, cloth, CREAM, sd + 2, shade_poly=halfplane((0, 220), 0), shade_col=CREAM_D, line=4.0, extra=meander(-30, 290, 930, 30, sd + 3))
        # roast boar
        boar = [(300, 120), (330, 50), (420, 20), (520, 30), (590, 80), (600, 125)]
        blob(svg, boar, GOLD_D, sd + 4, shade_poly=halfplane((400, 100), 0), shade_col=RED_D, light_poly=ellipse_pts(470, 50, 40, 12, 10), light_col=GOLD_L, line=4.0)
        svg.add(*ticks((330, 40, 580, 110), 20, sd + 5, ln=8, ang=-20, w=2, color=INK, op=0.6))
        svg.add(fillp(ellipse_pts(600, 105, 14, 12, 10), RED), sparkle(470, 44, 8))
        # grapes
        for k in range(12):
            x = 130 + (k % 4) * 16 + (k // 4) * 8; y = 70 + (k // 4) * 15
            svg.add(fillp(ellipse_pts(x, y, 9, 9, 10), COBALT), ink(ellipse_pts(x, y, 9, 9, 10), w=1.8, closed=True, seed=sd + 10 + k))
        # bread loaves
        for k, x in enumerate([680, 760]):
            L = ellipse_pts(x, 100, 38, 22, 12, seed=sd + k, lump=0.05)
            blob(svg, L, GOLD, sd + 30 + k, shade_poly=halfplane((x, 105), 0), shade_col=GOLD_D, line=3.4)
            for j in range(3):
                svg.add(fine([(x - 20 + j * 16, 90), (x - 12 + j * 16, 108)], seed=sd + 35 + j + k * 4, w=2.4))
        # amphora
        amp = [(830, 120), (810, 60), (830, 0), (850, -20), (870, 0), (890, 60), (870, 120)]
        blob(svg, amp, RED, sd + 40, shade_poly=halfplane((850, 0), 268), shade_col=RED_D, line=3.6, extra=meander(800, 30, 900, 18, sd + 41, color=INK))
        return {}
    return part("food_table", 920, 340, (450, 330), d, pad=60)

def boat(night=False):
    def d(svg):
        sd = 19000
        hull = [(0, 100), (300, 100), (360, 40), (340, 140), (40, 160), (-30, 60)]
        blob(svg, hull, GOLD_D, sd, line=4.0, extra=wood_grain((-30, 40, 360, 160), sd + 1, seam=22))
        svg.add(fillp(ellipse_pts(320, 70, 8, 8, 8), CREAM), '<circle cx="320" cy="70" r="3" fill="%s"/>' % INK)
        blob(svg, capsule((160, 100), (160, -260), 10, 8), GOLD_D, sd + 2, line=2.8)
        sail = [(40, -240), (290, -250), (300, 40), (30, 50)]
        blob(svg, sail, CREAM, sd + 3, shade_poly=halfplane((160, -100), 270), shade_col=CREAM_D, line=3.6,
             extra=[fillp(np.array([(30, -120), (300, -125), (300, -80), (30, -75)]), RED)])
        return {}
    return part("boat", 380, 420, (160, 140), d, pad=60)


# =============================================================== FX parts
def waves_strip(night=False):
    def d(svg):
        svg.add(*dash_rows((0, 0, 1500, 260), 21000, gap=46, dash=28, slant=0, color=COBALT_L if not night else LILAC, op=0.8, w=3.0))
    return part("waves_strip", 1500, 260, (0, 0), d, pad=20, scale=1.4)

def ember(k):
    def d(svg):
        svg.add(fillp(ellipse_pts(10, 10, 5 + k % 3, 5 + k % 3, 8), GOLD_L if k % 2 else GOLD))
    return part("ember%d" % (k % 4), 20, 20, (10, 10), d, pad=10)

def mote():
    def d(svg):
        svg.add(fillp(ellipse_pts(6, 6, 3, 3, 8), CREAM, 0.9))
    return part("mote", 12, 12, (6, 6), d, pad=6)

def poof(k=0):
    def d(svg):
        rng = np.random.default_rng(22000 + k)
        for j in range(7):
            a = j * 2 * math.pi / 7; r = rng.uniform(60, 90)
            c = ellipse_pts(150 + math.cos(a) * 60, 150 + math.sin(a) * 50, r, r * 0.85, 12, seed=j, lump=0.1)
            blob(svg, c, CREAM, 22010 + j + k * 10, shade_poly=halfplane((150, 170), 0), shade_col=shade(CREAM, 0.3), line=3.4)
        for j in range(6):
            a = j * math.pi / 3 + 0.3
            svg.add(ink([(150 + math.cos(a) * 140, 150 + math.sin(a) * 120), (150 + math.cos(a) * 185, 150 + math.sin(a) * 160)], w=4, seed=22100 + j))
    return part("poof%d" % k, 300, 300, (150, 150), d, pad=60)

def burst(k=0):
    """Impact lines for knocks / bonks."""
    def d(svg):
        for j in range(8):
            a = j * math.pi / 4 + k * 0.2
            r0, r1 = 40, 90 + (j % 2) * 30
            svg.add(ink([(100 + math.cos(a) * r0, 100 + math.sin(a) * r0), (100 + math.cos(a) * r1, 100 + math.sin(a) * r1)], w=5, seed=23000 + j + k * 10))
    return part("burst%d" % k, 200, 200, (100, 100), d, pad=40)

def chip(k):
    def d(svg):
        P = [(0, 0), (30, 6), (34, 16), (4, 12)]
        blob(svg, P, GOLD if k % 2 else GOLD_D, 24000 + k, line=2.4)
    return part("chip%d" % (k % 3), 40, 20, (17, 8), d, pad=12)

def tablet(word, cracked=False, half=None):
    def d(svg):
        sd = 25000 + sum(map(ord, word))
        P = [(0, 0), (420, 0), (430, 180), (-10, 185)]
        def tex(cid):
            e = [fillp(halfplane((300, 0), 100), shade(CREAM, 0.35))] + dots((0, 0, 430, 185), 40, sd, r=2)
            e.append('<text x="210" y="118" text-anchor="middle" font-family="DejaVu Serif" font-weight="bold" font-size="74" fill="%s" letter-spacing="4">%s</text>' % (INK, word))
            if cracked:
                e += crack(205, 0, sd + 1, 190, 92, 2, 4.0)
            return e
        if half is not None:
            # one broken half (left or right) for the crumble
            x0, x1 = (-20, 212) if half == 0 else (200, 440)
            cid0 = svg.clip(pathd(np.array([(x0, -10), (x1, -10), (x1 + (14 if half == 0 else 0), 200), (x0, 200)])))
            svg.add('<g clip-path="url(#%s)">' % cid0)
        blob(svg, P, CREAM, sd + 2, extra=tex, line=4.6)
        if half is not None:
            svg.add('</g>')
    return part("tablet_%s_%s_%s" % (word, cracked, half), 440, 190, (210, 92), d, pad=40)

def cloud_part(k):
    def d(svg):
        rng = np.random.default_rng(26000 + k)
        pts = [(0, 90)] + [(j * 40, 90 - rng.uniform(25, 70)) for j in range(1, 8)] + [(320, 90)]
        blob(svg, pts, CREAM, 26000 + k, shade_poly=halfplane((160, 76), 0), shade_col=shade(CREAM, 0.25), line=3.0)
    return part("cloud%d" % k, 320, 100, (160, 90), d, pad=30)
