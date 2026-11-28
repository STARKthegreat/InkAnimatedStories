"""Props, extras and effects for the Wanjiru story. Same ink, same flat palette."""
from rig import *
from kit import _normals
from cast import barbed, tear, sweat, bead_disc, band_strip, braid_rope, cloth_pattern, bead_arc, bead_collar, bead_band, hide_texture

# =============================================================== HELD PROPS (drawn along +x from the grip)
def prop_part(name):
    if name == "spear":
        def d(svg):
            svg.add('<g transform="translate(0 30)">')
            blob(svg, capsule((-60, 0), (520, 0), 9, 8), GOLD_D, 11, line=3.0)
            svg.add(*ticks((-60, -4, 520, 4), 24, 12, ln=8, ang=0, spread=5, w=1.4))
            tip = [(520, -24), (640, 0), (520, 24), (498, 0)]
            blob(svg, tip, CREAM, 13, shade_poly=halfplane((520, 0), 0), shade_col=CREAM_D, line=3.2)
            svg.add(ink([(530, 0), (620, 0)], w=2.4, seed=14, color=FINE, op=0.7), sparkle(582, -4, 11))
            blob(svg, [(-60, -9), (-100, 0), (-60, 9)], CREAM_D, 15, line=2.6)
            svg.add('</g>')
        return part("prop_spear", 760, 60, (160, 30), d, pad=40)
    if name == "shield":
        def d(svg):
            pts = ellipse_pts(0, 0, 92, 190, 22, seed=3, lump=0.02)
            def tex(cid):
                e = [fillp(halfplane((0, 0), 262), shade(GOLD_D, 0.45))]
                e += [fillp(np.array([(-92, -40 + k * 80), (92, -40 + k * 80), (92, k * 80), (-92, k * 80)]), [COBALT, CREAM, GREEN][k % 3], 0.95) for k in range(-3, 4)]
                e += dash_rows((-100, -200, 100, 200), 5, gap=15, dash=9, slant=70, color=INK, op=0.4, w=2.0)
                e += [ink([(0, -190), (0, 190)], w=5, seed=6, color=INK)]
                return e
            blob(svg, pts, GOLD_D, 4, extra=tex, line=5.0, pieces=3)
            svg.add(sparkle(-34, -110, 11))
        return part("prop_shield", 200, 400, (0, 0), d, pad=40)
    if name == "staff":
        def d(svg):
            svg.add('<g transform="translate(0 60)">')
            blob(svg, capsule((-280, 0), (400, 0), 14, 12), GOLD_D, 21, line=3.4)
            svg.add(*ticks((-280, -6, 400, 6), 40, 22, ln=9, ang=0, spread=5, w=1.5))
            for k in range(5):
                svg.add(ink([(-120 + k * 40, -10), (-110 + k * 40, 10)], w=3, seed=23 + k, color=FINE))
            head = ellipse_pts(430, 0, 44, 38, 14, seed=2, lump=0.06)
            blob(svg, head, GOLD, 30, shade_poly=halfplane((430, 0), 262), shade_col=GOLD_D, line=4.0,
                 extra=[ink([(400, -30), (400, 30)], w=3, seed=31, color=FINE), ink([(430, -36), (430, 36)], w=3, seed=32, color=FINE), ink([(460, -30), (460, 30)], w=3, seed=33, color=FINE)])
            svg.add('<circle cx="472" cy="-6" r="5" fill="%s"/>' % INK, sparkle(446, -16, 8))
            svg.add('</g>')
        return part("prop_staff", 560, 120, (130, 60), d, pad=40)
    if name == "whisk":
        def d(svg):
            svg.add('<g transform="translate(0 70)">')
            blob(svg, capsule((-120, 0), (150, 0), 14, 12), GOLD_D, 61, line=3.4)
            svg.add(*ticks((-120, -5, 150, 5), 14, 62, ln=8, ang=0, spread=5, w=1.5))
            for k in range(5): svg.add(ink([(40 + k * 18, -9), (46 + k * 18, 9)], w=3, seed=63 + k, color=FINE))
            tail = [(150, -16), (230, -48), (330, -30), (380, 20), (330, 72), (240, 80), (150, 16)]
            blob(svg, tail, CREAM, 70, shade_poly=halfplane((250, 0), 0), shade_col=CREAM_D, line=3.8,
                 extra=lambda c: [ink([(160 + k * 14, -6 + (k % 3) * 8), (300 + k * 6, -30 + k * 11)], w=2.4, seed=71 + k, color=FINE, op=0.8, taper=0.5) for k in range(10)] + dash_rows((150, -50, 390, 90), 72, gap=11, dash=14, slant=10, color=FINE, op=0.4, w=1.8))
            svg.add('</g>')
        return part("prop_whisk", 420, 150, (60, 70), d, pad=40)
    if name == "calabash":
        def d(svg):
            body = ellipse_pts(0, 24, 44, 48, 16, seed=5, lump=0.03); neck = ellipse_pts(0, -34, 20, 28, 12, seed=6)
            blob(svg, neck, GREEN, 40, shade_poly=halfplane((0, -34), 262), shade_col=GREEN_D, line=3.6)
            blob(svg, body, GREEN, 41, shade_poly=halfplane((0, 20), 262), shade_col=GREEN_D, light_poly=ellipse_pts(16, 4, 9, 18, 8, rot=0.3), light_col=GREEN_L, line=4.0,
                 extra=[ink([(-30, 20), (0, 36), (30, 20)], w=2.6, seed=42, color=FINE, op=0.7), ink([(-26, 44), (0, 58), (26, 44)], w=2.6, seed=43, color=FINE, op=0.7)])
            svg.add(sparkle(-14, 2, 6))
        return part("prop_calabash", 110, 140, (0, 24), d, pad=30)
    raise KeyError(name)

def goat(frame=0, big=False):
    def d(svg):
        sd = 41000
        for k, x in enumerate([60, 90, 190, 220]):
            blob(svg, capsule((x, 150), (x + (2 if k % 2 else -2), 230), 15, 11), CREAM if k % 2 else CREAM_D, sd + k, line=3.0)
            blob(svg, [(x - 10, 226), (x + 10, 226), (x + 9, 238), (x - 9, 238)], INK, sd + 5 + k, line=1.0)
        body = ellipse_pts(150, 126, 108, 54, 18, seed=sd, lump=0.04)
        blob(svg, body, CREAM, sd + 10, shade_poly=halfplane((150, 126), 0), shade_col=CREAM_D, line=4.0,
             extra=dash_rows((40, 80, 260, 190), sd + 11, gap=12, dash=8, slant=60, color=FINE, op=0.5, w=1.8) + dots((60, 90, 240, 170), 20, sd + 12, r=5, color=GOLD, op=0.8))
        neck = [(236, 110), (276, 70), (308, 82), (270, 150), (240, 150)]
        blob(svg, neck, CREAM, sd + 13, shade_poly=halfplane((250, 110), 0), shade_col=CREAM_D, line=3.6)
        head = [(274, 66), (320, 52), (350, 82), (342, 106), (300, 100), (278, 94)]
        blob(svg, head, CREAM, sd + 14, shade_poly=halfplane((310, 80), 0), shade_col=CREAM_D, line=3.8)
        for k, P in enumerate([[(286, 62), (276, 20), (306, 54)], [(300, 56), (304, 14), (324, 52)]]):
            blob(svg, P, GOLD_D, sd + 15 + k, line=3.0)
        svg.add('<circle cx="318" cy="76" r="4.5" fill="%s"/>' % INK, ink([(338, 94), (344, 102)], w=3, seed=sd + 20))
        blob(svg, [(332, 100), (348, 104), (340, 132), (330, 120)], CREAM_D, sd + 21, line=2.4)
        blob(svg, [(44, 104), (14, 94), (24, 124), (48, 126)], CREAM, sd + 22, line=3.0)
        svg.add(sparkle(130, 100, 7))
    return part("goat", 360, 250, (180, 238), d, pad=40)

# =============================================================== EXTRAS (single drawings, fewer marks, same line)
VCOL = [(COBALT, COBALT_D), (GOLD, GOLD_D), (GREEN, GREEN_D), (CREAM, CREAM_D)]
VAR_NAMES = ["big ear discs", "knotted headwrap", "bald, giant brows", "feather band", "child", "huge nose"]

def villager(var=0, pose="stand"):
    col, cold = VCOL[var % 4]
    def d(svg):
        sd = 42000 + var * 97 + {"stand": 0, "sing": 31, "weep": 61, "cheer": 91, "clap": 121}[pose] * 3
        S_ = 0.78 if var == 4 else 1.0
        svg.add('<g transform="translate(150 430) scale(%.2f) translate(-150 -430)">' % S_)
        for k, lx in enumerate([116, 178]):
            blob(svg, capsule((lx, 300), (lx + (k * 2 - 1) * 6, 420), 32, 26), SKIN, sd + k, shade_poly=halfplane((lx, 300), 262), shade_col=SKIN_D, line=3.4)
        dress = [(92, 176), (208, 176), (236, 320), (62, 320)]
        blob(svg, dress, GOLD_D, sd + 3, shade_poly=halfplane((130, 0), 262), shade_col=shade(GOLD_D, 0.5), line=3.8,
             extra=lambda c: hide_texture((60, 180, 240, 320), sd + 4) + bead_band(58, 286, 242, 34, sd + 5, base=CREAM, cols=(col, GOLD, GREEN) if col != GOLD else (COBALT, GREEN, CREAM)))
        # arms by pose
        def arm(sx, up, side):
            if pose in ("sing", "cheer"):
                el = (sx + side * 40, 130 if up else 150); hnd = (sx + side * 30, 62)
            elif pose == "clap":
                el = (sx + side * 14, 240); hnd = (150 + side * 6, 190)
            elif pose == "weep":
                el = (sx + side * 8, 210); hnd = (150 + side * 20, 120)
            else:
                el = (sx + side * 12, 250); hnd = (sx + side * 16, 312)
            blob(svg, capsule((sx, 190), el, 28, 24), SKIN, sd + 10 + side, shade_poly=halfplane((sx, 190), 262), shade_col=SKIN_D, line=3.2)
            blob(svg, capsule(el, hnd, 24, 20), SKIN, sd + 12 + side, line=3.2)
            svg.add(fillp(ellipse_pts(hnd[0], hnd[1], 14, 13, 10), SKIN), ink(ellipse_pts(hnd[0], hnd[1], 14, 13, 10), w=2.6, closed=True, seed=sd + 14 + side))
        arm(96, True, -1)
        # head
        rx = 74 if var == 5 else 70
        head = ellipse_pts(150, 108, rx, 76, 14, seed=sd, lump=0.07)
        blob(svg, head, SKIN, sd + 20, shade_poly=halfplane((118, 0), 262), shade_col=SKIN_D, line=3.8, extra=lambda c: ticks((100, 90, 200, 170), 8, sd + 21, ln=4, ang=100, w=1.4, op=0.5))
        mode = {"stand": "open", "sing": "joy", "weep": "sad", "cheer": "joy", "clap": "joy"}[pose]
        eye(svg, 128, 100, 8.5, mode, look=(0.3, 0), seed=sd + 30, bags=1, lash_w=3.8, flip=-1)
        eye(svg, 172, 100, 8.5, mode, look=(0.3, 0), seed=sd + 40, bags=1, lash_w=3.8, flip=1)
        brow_dy = -4 if pose in ("sing", "cheer", "clap") else (3 if pose == "weep" else 0)
        svg.add(ink([(112, 82 + brow_dy), (146, 80 + brow_dy)], w=5, seed=sd + 50, taper=0.3), ink([(154, 80 + brow_dy), (188, 82 + brow_dy)], w=5, seed=sd + 51, taper=0.3))
        nl = 34 if var == 5 else 18
        nose = [(146, 98), (150 + nl, 128), (140, 130)]
        blob(svg, nose, SKIN, sd + 52, shade_poly=halfplane((148, 125), 200), shade_col=SKIN_D, line=3.0)
        if pose in ("sing", "cheer", "clap"):
            mouth(svg, 150, 146, 36, 0.55, 0.7, sd + 60)
        elif pose == "weep":
            mouth(svg, 150, 150, 28, 0.2, -0.8, sd + 61); tear(svg, 124, 116, 0.8, sd + 62); tear(svg, 178, 116, 0.8, sd + 63)
        else:
            mouth(svg, 150, 150, 28, 0.0, 0.1, sd + 64)
        # one distinct feature each
        if var == 0:
            hair = np.array([(82, 112), (86, 62), (120, 36), (180, 36), (214, 62), (218, 112), (200, 80), (150, 64), (100, 80)])
            svg.add(fillp(hair, INK), outline(hair, w=3, seed=sd + 70)); band_strip(svg, [(86, 86), (150, 70), (214, 86)], 20, sd + 71)
            for ex in (80, 220): bead_disc(svg, ex, 150, 22, sd + 72 + ex)
        elif var == 1:
            wrap = np.array([(78, 112), (84, 58), (120, 30), (180, 30), (216, 58), (222, 112), (196, 80), (150, 66), (104, 80)])
            blob(svg, wrap, col if col != GREEN else GOLD, sd + 74, shade_poly=halfplane((130, 0), 262), shade_col=cold if col != GREEN else GOLD_D, line=3.6, extra=cloth_pattern((70, 20, 230, 120), sd + 75, a=CREAM, b=COBALT_L, c=GREEN))
            blob(svg, ellipse_pts(214, 26, 36, 26, 12, rot=-0.5), col if col != GREEN else GOLD, sd + 76, line=3.4)
        elif var == 2:
            for k, sg in enumerate((-1, 1)):
                P = barbed([(150 + sg * 6, 74), (150 + sg * 40, 66), (150 + sg * 62, 74), (150 + sg * 40, 84)], sd + 80 + k, amp=7)
                svg.add(fillp(P, CREAM), ink(np.vstack([P, P[:1]]), w=2.2, seed=sd + 82 + k))
            svg.add(*ticks((96, 40, 204, 76), 10, sd + 84, ln=5, ang=100, w=1.6, op=0.6))
        elif var == 3:
            hair = np.array([(82, 108), (88, 62), (150, 36), (212, 62), (218, 108), (198, 80), (150, 66), (102, 80)])
            svg.add(fillp(hair, INK), outline(hair, w=3, seed=sd + 86)); band_strip(svg, [(86, 86), (150, 70), (214, 86)], 18, sd + 87, base=COBALT, dcols=(CREAM, GOLD, GREEN))
            from cast import feather
            for k, (dang, bd) in enumerate(((-26, -0.25), (0, 0.0), (26, 0.25))): feather(svg, 150 + dang * 1.5, 70, -90 + dang, 78, 13, sd + 88 + k * 20, CREAM if k % 2 else CREAM_D, CREAM_D, tip=INK, bend=bd)
        elif var == 4:
            svg.add(fillp(np.array([(100, 56), (150, 40), (200, 56), (196, 70), (150, 58), (104, 70)]), INK))
        elif var == 5:
            svg.add(ink([(96, 44), (150, 28), (204, 44)], w=7, seed=sd + 94, color=INK))
        svg.add('</g>')
        return {}
    return part("vill_%d_%s" % (var, pose), 300, 440, (150, 430), d, pad=70)

# =============================================================== ANIMALS / BONES / BIRDS
def cattle_bones():
    def d(svg):
        sd = 43000
        # two leg bones lying beside the ribcage
        for k, (p0, p1) in enumerate([((70, 300), (190, 268)), ((380, 292), (500, 316))]):
            blob(svg, capsule(p0, p1, 20, 17), CREAM, sd + k, shade_poly=halfplane(p0, 0), shade_col=CREAM_D, line=3.4)
            for q in (p0, p1): blob(svg, ellipse_pts(q[0], q[1], 17, 13, 10), CREAM, sd + 4 + int(q[0]), line=3.0)
        # spine along the top, then ribs curving down from it
        spine = cr([(80, 120), (230, 96), (390, 104), (520, 128)])
        svg.add(ink(spine, w=22, seed=sd + 10, color=INK), ink(spine, w=15, seed=sd + 11, color=CREAM))
        for k in range(14):
            i = int(k / 13 * (len(spine) - 1)); x, y = spine[i]
            svg.add(fillp(ellipse_pts(x, y, 9, 10, 8), CREAM_D), ink(ellipse_pts(x, y, 9, 10, 8), w=2.0, closed=True, seed=sd + 12 + k))
        for k in range(8):
            x0 = 130 + k * 44; y0 = 110 - math.sin((k / 7) * math.pi) * 4
            pts = [(x0, y0), (x0 + 30, y0 + 40), (x0 + 38, y0 + 110), (x0 + 22, y0 + 168)]
            svg.add(ink(pts, w=15, seed=sd + 30 + k, color=INK)); svg.add(ink(pts, w=9, seed=sd + 50 + k, color=CREAM)); svg.add(ink(pts, w=2.6, seed=sd + 70 + k, color=CREAM_D, op=0.9))
        # skull with long horns, facing left on the ground in front
        skull = [(540, 238), (600, 204), (690, 214), (736, 244), (716, 280), (650, 290), (572, 274)]
        blob(svg, skull, CREAM, sd + 90, shade_poly=halfplane((640, 240), 0), shade_col=CREAM_D, line=4.2)
        svg.add(fillp(ellipse_pts(606, 230, 14, 12, 8), INK), ink([(696, 248), (714, 260)], w=3.4, seed=sd + 91), ink([(700, 262), (714, 270)], w=3, seed=sd + 92))
        for k, P_ in enumerate([[(590, 212), (556, 150), (508, 130), (546, 172), (604, 220)], [(630, 206), (632, 138), (596, 100), (644, 142), (660, 208)]]):
            blob(svg, P_, CREAM, sd + 93 + k, shade_poly=halfplane(P_[0], 0), shade_col=CREAM_D, line=3.6)
        svg.add(*crack(300, 300, sd + 99, 120, 12, 1, 2.8))
    return part("cattle_bones", 760, 340, (320, 300), d, pad=40)

def vulture(frame):
    def d(svg):
        a = [-1, 0, 1][frame % 3] * 30
        for s in (-1, 1):
            wing = np.array([(0, 0), (s * 50, -22 - a), (s * 130, -34 - a * 1.5), (s * 190, -4 - a * 0.7), (s * 150, 6 - a * 0.2), (s * 110, 0), (s * 70, 10), (s * 30, 12)])
            blob(svg, wing, INK, 44000 + s + frame * 3, line=2.2)
            for k in range(4):
                x = s * (80 + k * 28); svg.add(ink([(x, -26 - a * 1.1 + k * 8), (x + s * 14, -2 - a * 0.5)], w=2.4, seed=44010 + k + frame * 5 + (s > 0) * 9, color=COBALT_D, op=0.9))
        blob(svg, ellipse_pts(0, 12, 22, 14, 10), INK, 44020, line=2.0)
        svg.add(ink([(0, 6), (6, -4)], w=7, seed=44023, color=INK))
        blob(svg, ellipse_pts(2, -8, 9, 9, 8), SKIN, 44021, line=2.4)
        svg.add(ink([(9, -8), (21, -2)], w=3.4, seed=44022, color=GOLD_D))
    return part("vulture%d" % (frame % 3), 420, 120, (0, 0), d, pad=50)

# =============================================================== GROUND / WEATHER FX
def hole(stage="back", rx=210, ry=64, seed=45000):
    """The opening in the earth: back = dark pit with an inner wall; front = crumbled lip drawn over her."""
    def d(svg):
        pit = ellipse_pts(0, 0, rx, ry, 22, seed=seed, lump=0.04)
        if stage == "back":
            blob(svg, pit, VIOLET, seed + 1, shade_poly=halfplane((0, -ry * 0.4), 0), shade_col=hexmix(VIOLET, INK, 0.55), line=5.0, pieces=3,
                 extra=lambda c: [fillp(ellipse_pts(0, ry * 0.25, rx * 0.8, ry * 0.7, 18), hexmix(VIOLET, INK, 0.7))] + dots((-rx, -ry, rx, ry), 30, seed + 2, r=2.2, color=COBALT_L, op=0.6))
        else:
            lip = np.array([(-rx - 30, 10)] + [(math.cos(a) * (rx + 12), math.sin(a) * (ry + 10)) for a in np.linspace(math.pi * 0.02, math.pi * 0.98, 22)][::-1] + [(rx + 30, 10), (rx + 40, 70), (-rx - 40, 70)])
            front = np.array([(math.cos(a) * (rx + 10), math.sin(a) * (ry + 8)) for a in np.linspace(0, math.pi, 28)])
            thick = front + [0, 26]
            poly = np.vstack([front, thick[::-1]])
            blob(svg, poly, GOLD, seed + 3, shade_poly=halfplane((0, 20), 0), shade_col=shade(GOLD, 0.42), line=4.6, pieces=3,
                 extra=lambda c: ticks((-rx, 10, rx, ry + 30), 40, seed + 4, ln=7, ang=10, w=1.8, op=0.5) + dots((-rx, 10, rx, ry + 30), 60, seed + 5, r=2.2, op=0.5))
            for k in range(14):
                a = math.pi * (0.06 + k * 0.065); c = (math.cos(a) * (rx + 20), math.sin(a) * (ry + 18) + 22)
                svg.add(fillp(ellipse_pts(c[0], c[1], 9 + (k % 3) * 3, 6 + (k % 2) * 3, 8, seed=k), GOLD_D), ink(ellipse_pts(c[0], c[1], 9 + (k % 3) * 3, 6 + (k % 2) * 3, 8, seed=k), w=2.2, closed=True, seed=seed + 20 + k))
    return part("hole_%s_%d_%d" % (stage, rx, ry), rx * 2 + 160, ry * 2 + 160, (0, 0), lambda s: (s.add('<g transform="translate(%d %d)">' % (rx + 80, ry + 80)), d(s), s.add('</g>')) and None, pad=40) if False else _hole_part(stage, rx, ry, d)

def _hole_part(stage, rx, ry, d):
    def d2(svg):
        svg.add('<g transform="translate(%d %d)">' % (rx + 60, ry + 60)); d(svg); svg.add('</g>')
    return part("hole_%s_%d_%d" % (stage, rx, ry), rx * 2 + 120, ry * 2 + 120, (rx + 60, ry + 60), d2, pad=30)

def crackset(k):
    """Branching cracks radiating from a point; k = growth stage (0..3)."""
    def d(svg):
        rng = np.random.default_rng(46000)
        n = 7
        for i in range(n):
            a = i * 2 * math.pi / n + rng.uniform(-0.2, 0.2)
            L = [90, 160, 240, 320][k] * rng.uniform(0.8, 1.2)
            svg.add(*crack(300 + math.cos(a) * 20, 120 + math.sin(a) * 8, 46100 + i, L, math.degrees(a), 2, 3.6 - k * 0.3, INK, 0.9))
    return part("crackset%d" % k, 640, 240, (300, 120), d, pad=60)

def rain_tile():
    def d(svg):
        rng = np.random.default_rng(47000)
        for k in range(120):
            x, y = rng.uniform(0, 700), rng.uniform(0, 1100); L = rng.uniform(40, 90)
            svg.add(ink([(x, y), (x - L * 0.22, y + L)], w=rng.uniform(2.4, 4.0), seed=47100 + k, color=[CREAM, COBALT_L, "#ffffff"][k % 3], op=0.85, wob=0.1, taper=0.5))
    return part("rain_tile", 700, 1100, (0, 0), d, pad=20)

def lightning(k=0):
    def d(svg):
        pts = [(160, 0), (120, 90), (170, 130), (96, 250), (150, 290), (60, 440), (210, 250), (150, 210), (232, 100), (176, 70)]
        svg.add(fillp(np.array(pts), "#ffffff"), ink(pts + [pts[0]], w=4, seed=48000 + k, color=COBALT_L, closed=False))
    return part("lightning%d" % k, 300, 460, (160, 0), d, pad=60)

def ring(kind="chant", k=0):
    """Concentric broken arcs: sound of the chant / a splash ring on the ground."""
    def d(svg):
        for j in range(3):
            r = 60 + j * 46
            for q in range(6):
                a0 = q * math.pi / 3 + j * 0.4 + k * 0.2; a1 = a0 + 0.7
                pts = [(300 + r * math.cos(a), 160 + r * 0.7 * math.sin(a)) for a in np.linspace(a0, a1, 8)]
                svg.add(ink(pts, w=7 - j, seed=49000 + j * 10 + q, color=GOLD_L if kind == "chant" else COBALT_L, op=0.95 - j * 0.15, taper=0.3))
    return part("ring_%s_%d" % (kind, k), 600, 320, (300, 160), d, pad=40)

def drop_splash(k):
    """A single raindrop hitting dust: crown of dust and a ring."""
    def d(svg):
        n = 7
        for i in range(n):
            a = -math.pi + (i + 0.5) * math.pi / n; L = [30, 54, 78][k % 3]
            svg.add(ink([(150, 140), (150 + math.cos(a) * L * 0.6, 140 + math.sin(a) * L * 0.9), (150 + math.cos(a) * L, 140 + math.sin(a) * L)], w=6, seed=50000 + i + k * 9, color=GOLD_D, taper=0.5))
        for j in range(2 + k % 3):
            svg.add(ink(ellipse_pts(150, 142, 24 + j * 22 + k * 6, 8 + j * 7 + k * 2, 14), w=4, seed=50100 + j + k * 5, closed=True, color=COBALT_L, op=0.85))
        svg.add(fillp(ellipse_pts(150, 80 - [0, 20, 40][k % 3], 7, 11, 8), COBALT_L), ink(ellipse_pts(150, 80 - [0, 20, 40][k % 3], 7, 11, 8), w=2, closed=True, seed=50200 + k))
    return part("drop_splash%d" % (k % 3), 300, 200, (150, 142), d, pad=30)

def dust_puff(k=0):
    def d(svg):
        rng = np.random.default_rng(51000 + k)
        for j in range(6):
            c = ellipse_pts(100 + (j - 3) * 34 + rng.uniform(-10, 10), 110 + rng.uniform(-14, 14), rng.uniform(30, 52), rng.uniform(22, 36), 12, seed=j, lump=0.1)
            svg.add(fillp(jitter_poly(c, 51010 + j + k * 7, 1.4), GOLD_L, 0.72))           # soft flat puff, no heavy outline
            svg.add(fillp(ellipse_pts(c[:, 0].mean(), c[:, 1].mean() + 8, 24, 10, 10), GOLD, 0.35))
    return part("dust%d" % (k % 3), 240, 180, (120, 110), d, pad=30)

def mud_splash():
    def d(svg):
        for i in range(8):
            a = -math.pi + (i + 0.5) * math.pi / 8
            svg.add(ink([(120, 100), (120 + math.cos(a) * 50, 100 + math.sin(a) * 70)], w=8, seed=52000 + i, color=GOLD_D, taper=0.5))
    return part("mud_splash", 240, 160, (120, 100), d, pad=30)
