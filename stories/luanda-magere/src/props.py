"""Props + FX in the shared ink/cel style: spears, arrows, knife, sparks, blood, shadow silhouettes, running figure."""
import math
import numpy as np
from kit import *
from kit import _normals

IRON, IRON_D, IRON_L = hexmix(COBALT_L, CREAM_D, 0.5), hexmix(COBALT, INK, 0.35), "#f4f1ea"
WOOD, WOOD_D = hexmix(GOLD_D, SKIN_D, 0.35), hexmix(GOLD_D, INK, 0.5)

def _dir(p0, p1):
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0; L = np.hypot(*d) + 1e-9
    u = d / L; return p0, p1, L, u, np.array([-u[1], u[0]])

def shaft(svg, p0, p1, w, seed, col=WOOD, col_d=WOOD_D):
    p0, p1, L, u, n = _dir(p0, p1)
    P = np.array([p0 + n * w / 2, p1 + n * w * 0.4, p1 - n * w * 0.4, p0 - n * w / 2])
    svg.add(fillp(P, col), fillp(np.array([p0, p1, p1 - n * w * 0.4, p0 - n * w / 2]), col_d, 0.9))
    svg.add(ink([p0 + n * w / 2, p1 + n * w * 0.4], w=2.6, seed=seed, wob=0.3, taper=0.1), ink([p0 - n * w / 2, p1 - n * w * 0.4], w=2.6, seed=seed + 1, wob=0.3, taper=0.1))
    for k in range(int(L / 60)):   # grain ticks
        q = p0 + u * (30 + k * 60)
        svg.add(ink([q - n * w * 0.15, q + u * 14 - n * w * 0.1], w=1.4, seed=seed + 5 + k, color=FINE, op=0.6, taper=0.5))

def spear(svg, tail, tip, w=12, seed=0, blade=1.0, bind=RED):
    """Long-bladed spear: wooden shaft, leaf-shaped iron blade with a midrib, binding at the socket."""
    tail, tip, L, u, n = _dir(tail, tip)
    bl = min(L * 0.32, 260 * blade)
    base = tip - u * bl
    shaft(svg, tail, base + u * 6, w, seed)
    B = cr([base, base + u * bl * 0.3 + n * w * 1.7, base + u * bl * 0.7 + n * w * 1.0, tip, base + u * bl * 0.7 - n * w * 1.0, base + u * bl * 0.3 - n * w * 1.7], closed=True)
    svg.add(fillp(B, IRON))
    half = np.array([base, base + u * bl * 0.3 - n * w * 1.7, base + u * bl * 0.7 - n * w * 1.0, tip])
    svg.add(fillp(cr(half, closed=True), IRON_D, 0.85))
    svg.add(ink(np.vstack([B, B[:1]]), w=3.0, seed=seed + 2, wob=0.2, taper=0.05))
    svg.add(ink([base, tip - u * 10], w=2.0, seed=seed + 3, color=INK, op=0.8, taper=0.4))
    svg.add(ink([base + u * bl * 0.25 + n * w * 0.9, tip - u * bl * 0.25 + n * w * 0.3], w=3, seed=seed + 4, color=IRON_L, op=0.9, taper=0.5))
    for k in range(4):   # binding wraps
        q = base - u * (8 + k * 9)
        svg.add(ink([q + n * w * 0.75, q - n * w * 0.75], w=5.5, seed=seed + 10 + k, color=bind, taper=0.05, wob=0.1))
        svg.add(ink([q + n * w * 0.75 + u * 3, q - n * w * 0.75 + u * 3], w=1.4, seed=seed + 20 + k, color=INK, op=0.8, taper=0.05))
    svg.add(sparkle(*(base + u * bl * 0.55 + n * w * 0.5), r=7))

def arrow(svg, tail, tip, seed=0, w=6):
    tail, tip, L, u, n = _dir(tail, tip)
    shaft(svg, tail, tip - u * 30, w, seed, col=CREAM_D, col_d=WOOD)
    H = np.array([tip, tip - u * 36 + n * 12, tip - u * 30, tip - u * 36 - n * 12])
    svg.add(fillp(H, IRON_D), ink(np.vstack([H, H[:1]]), w=2.2, seed=seed + 1, taper=0.05))
    for s in (-1, 1):   # fletching
        F = np.array([tail + u * 6, tail + u * 46, tail + u * 30 + n * s * 16, tail + n * s * 14])
        svg.add(fillp(F, RED), ink(np.vstack([F, F[:1]]), w=2, seed=seed + 2 + s, taper=0.05))

def broken_arrow(svg, at, ang, spread, rot, seed=0):
    """Two halves of a snapped arrow flying apart from `at`."""
    u = np.array([math.cos(ang), math.sin(ang)])
    for s, length in ((-1, 120), (1, 90)):
        a2 = ang + s * rot
        c = np.array(at, float) + np.array([math.cos(ang + s * 1.4), math.sin(ang + s * 1.4)]) * spread
        v = np.array([math.cos(a2), math.sin(a2)])
        p0, p1 = c - v * length / 2, c + v * length / 2
        shaft(svg, p0, p1, 6, seed + (s > 0) * 7, col=CREAM_D, col_d=WOOD)
        # splintered end
        svg.add(ink([p1, p1 + v * 10 + np.array([-v[1], v[0]]) * 5], w=2, seed=seed + 30 + s, taper=0.6))

def sparks(svg, x, y, t, seed=0, n=12, R=120, col=GOLD_L):
    """Burst of hard-edged sparks; t in 0..1 (life)."""
    if t <= 0 or t >= 1: return
    rng = np.random.default_rng(seed)
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi); sp = rng.uniform(0.5, 1.0) * R
        r0 = sp * t; r1 = sp * min(1, t + 0.18)
        p0 = (x + math.cos(a) * r0, y + math.sin(a) * r0 + 60 * t * t); p1 = (x + math.cos(a) * r1, y + math.sin(a) * r1 + 60 * t * t)
        svg.add(ink([p0, p1], w=5 * (1 - t) + 1, seed=seed + i, color=col if i % 3 else CREAM, taper=0.4, wob=0.1))
    if t < 0.35:
        svg.add(sparkle(x, y, 60 * (1 - t / 0.35) + 10, color="#fff6d6"))

def dust(svg, x, y, t, seed=0, n=7, R=90, col=CREAM_D):
    if t <= 0 or t >= 1: return
    rng = np.random.default_rng(seed)
    for i in range(n):
        a = rng.uniform(math.pi, 2 * math.pi); d = rng.uniform(0.3, 1) * R * (0.3 + t)
        r = rng.uniform(16, 30) * (0.5 + t)
        P = ellipse_pts(x + math.cos(a) * d, y + math.sin(a) * d * 0.5, r, r * 0.8, 12, seed=seed + i, lump=0.2)
        svg.add(fillp(P, col, 0.75 * (1 - t)), ink(np.vstack([P, P[:1]]), w=2, seed=seed + 20 + i, op=0.5 * (1 - t)))

def knife(svg, grip, tip, seed=0):
    grip, tip, L, u, n = _dir(grip, tip)
    hb = grip + u * L * 0.35
    shaft(svg, grip - u * 10, hb, 22, seed, col=WOOD, col_d=WOOD_D)
    B = np.array([hb + n * 15, tip, hb - n * 11, hb - n * 13 - u * 4, hb + n * 17 - u * 4])
    svg.add(fillp(B, IRON), fillp(np.array([hb, tip, hb - n * 11]), IRON_D, 0.9), ink(np.vstack([B, B[:1]]), w=2.6, seed=seed + 1, taper=0.05))
    svg.add(ink([hb + n * 8 + u * 20, tip - u * 30 + n * 2], w=3, seed=seed + 2, color=IRON_L, taper=0.5))
    svg.add(sparkle(*(hb + u * (L * 0.3)), r=9))

def blood(svg, pts, t, seed=0, w=14):
    """Crimson ooze along a cut, with drips that lengthen with t (0..1)."""
    if t <= 0: return
    C = cr(pts); n = _normals(C)
    m = max(2, int(len(C) * min(1, t * 1.6)))
    C = C[:m]; n = n[:m]
    wd = w * np.sin(np.linspace(0.15, np.pi - 0.15, m))[:, None]
    poly = np.vstack([C + n * wd * 0.5, (C - n * wd * 0.5)[::-1]])
    svg.add(fillp(poly, RED), ink(np.vstack([poly, poly[:1]]), w=2.2, seed=seed, taper=0.05, color=RED_D))
    rng = np.random.default_rng(seed)
    for i in range(6):
        j = int(rng.uniform(0.15, 0.85) * (m - 1)); p = C[j]
        L = 120 * (w / 14) * max(0, t - 0.25 - i * 0.08) * rng.uniform(0.6, 1.2)
        if L < 2: continue
        dw = 5 * (w / 14) ** 0.6
        D = np.array([p + [-dw, 0], p + [dw, 0], p + [dw * 0.6, L], p + [0, L + dw * 1.8], p + [-dw * 0.6, L]])
        svg.add(fillp(cr(D, closed=True), RED), ink(cr(D, closed=True), w=1.8, seed=seed + 5 + i, color=RED_D, closed=True))
        svg.add(sparkle(p[0] - 2, p[1] + L * 0.5, 4, color="#ffd9c8"))

def luanda_shadow(svg, x, y, s, rot=0.0, col=None, op=0.92, skew=0.0, seed=0, cut=None):
    """Silhouette of Luanda (head with plume crown, broad shoulders, upper body) as a cast shadow.
    (x, y) = shoulder centre. skew stretches it (long evening shadow)."""
    col = col or hexmix(COBALT_D, VIOLET, 0.3)
    pts = [(-1.9, 2.2), (-1.85, 0.4), (-1.4, 0.0), (-0.5, -0.15), (-0.45, -0.9), (-0.62, -1.4), (-0.6, -1.95), (-0.35, -2.25), (0.35, -2.25), (0.6, -1.95), (0.62, -1.4), (0.45, -0.9), (0.5, -0.15), (1.4, 0.0), (1.85, 0.4), (1.9, 2.2)]
    c, s_ = math.cos(rot), math.sin(rot)
    def T(px, py):
        px, py = px * s, py * s * (1 + skew)
        return (x + px * c - py * s_, y + px * s_ + py * c)
    P = cr([T(*q) for q in pts], closed=True)
    svg.add(fillp(P, col, op))
    for i, a in enumerate((-0.6, -0.3, 0.0, 0.3, 0.6)):   # plumes
        b = T(a * 0.4, -2.2); t = T(a * 1.3, -3.9 + abs(a) * 0.5)
        F = cr([(b[0] - 8 * s / 60, b[1]), ((b[0] + t[0]) / 2 - 18 * s / 60, (b[1] + t[1]) / 2), t, ((b[0] + t[0]) / 2 + 18 * s / 60, (b[1] + t[1]) / 2), (b[0] + 8 * s / 60, b[1])], closed=True)
        svg.add(fillp(F, col, op))
    return P

def man_shadow(svg, x, y, s, rot=0.0, skew=0.0, col=None, op=0.85, sway=0.0):
    """Full-figure cast shadow of Luanda (top-down view of a long evening shadow): legs apart, spear arm raised, plume crown.
    (x, y) = feet. The figure extends 'up' along -y before rotation."""
    col = col or hexmix(COBALT_D, VIOLET, 0.2)
    c, s_ = math.cos(rot), math.sin(rot)
    def Tp(px, py):
        px, py = px * s, py * s * (1 + skew)
        return (x + px * c - py * s_, y + px * s_ + py * c)
    def poly(pts): return fillp(cr([Tp(*q) for q in pts], closed=True), col, op)
    sw = sway
    svg.add(poly([(-0.55, 0), (-0.25, -3.2), (0.25, -3.2), (0.55, 0), (0.3, 0), (0, -2.6), (-0.3, 0)]))           # legs
    svg.add(poly([(-0.6, -3.0), (-0.85, -5.0), (-0.55, -5.4), (0.55, -5.4), (0.85, -5.0), (0.6, -3.0)]))           # torso
    svg.add(poly([(-0.8, -5.1), (-1.5, -4.1 + sw), (-1.35, -3.6 + sw), (-1.2, -3.6 + sw), (-1.25, -4.2 + sw), (-0.6, -4.8)]))   # arm down
    svg.add(poly([(0.8, -5.1), (1.4, -6.0 - sw), (1.3, -6.7 - sw), (1.15, -6.7 - sw), (1.1, -6.1 - sw), (0.6, -4.9)]))          # arm up
    svg.add(poly([(-0.2, -5.4), (-0.42, -5.7), (-0.4, -6.25), (0, -6.45), (0.4, -6.25), (0.42, -5.7), (0.2, -5.4)]))  # head
    for a in (-0.5, -0.25, 0.0, 0.25, 0.5):   # ostrich plumes: slim, curving outward, drooping tips
        bx = a * 0.45; tx = a * 2.0 + a * a * 0.8; ty = -8.3 + abs(a) * 1.1
        mx = bx + (tx - bx) * 0.5 + a * 0.35; my = -6.35 + (ty + 6.35) * 0.55
        svg.add(poly([(bx - 0.03, -6.35), (mx - 0.1, my), (tx - 0.04, ty + 0.15), (tx + a * 0.25, ty - 0.05), (mx + 0.1, my - 0.05), (bx + 0.03, -6.35)]))
    svg.add(ink([Tp(1.25, -6.6 - sw), Tp(1.5, -8.6 - sw)], w=7, seed=3, color=col, op=op, taper=0.4))            # his own spear shaft
    return Tp(0.15, -4.4)   # back / heart point


def runner(svg, x, y, s, phase, col=None, rim=None, seed=0, facing=-1):
    """Small full-figure running silhouette (the bride at night): cel body, swinging limbs, cape flapping, rim light."""
    col = col or hexmix(COBALT_D, INK, 0.25); rim = rim or hexmix(CREAM, COBALT_L, 0.3)
    f = facing
    sw = math.sin(phase * 2 * math.pi)
    hip = (x, y - 95 * s); sh = (x + f * 10 * s, y - 165 * s)
    def leg(a, k):
        kn = (hip[0] + f * math.sin(a) * 45 * s, hip[1] + math.cos(a) * 45 * s)
        ft = (kn[0] + f * math.sin(a - 0.9 - k) * 48 * s, kn[1] + math.cos(a - 0.9 - k) * 48 * s)
        svg.add(ink([hip, kn, ft], w=15 * s, seed=seed, color=col, taper=0.05))
    leg(0.9 * sw, 0.3 * (1 + sw)); leg(-0.9 * sw, 0.3 * (1 - sw))
    def arm(a):
        el = (sh[0] + f * math.sin(a) * 34 * s, sh[1] + math.cos(a) * 34 * s)
        hd = (el[0] + f * math.sin(a + 1.2) * 30 * s, el[1] + math.cos(a + 1.2) * 30 * s)
        svg.add(ink([sh, el, hd], w=11 * s, seed=seed + 1, color=col, taper=0.05))
    arm(-0.9 * sw)
    T = cr([(hip[0] - 16 * s, hip[1] + 6 * s), (sh[0] - 20 * s, sh[1]), (sh[0] + 18 * s, sh[1] - 2 * s), (hip[0] + 14 * s, hip[1] + 6 * s)], closed=True)
    svg.add(fillp(T, col))
    cape = cr([(sh[0] - f * 4 * s, sh[1]), (sh[0] - f * 70 * s, sh[1] + (30 + 12 * sw) * s), (sh[0] - f * 60 * s, sh[1] + 60 * s), (hip[0] - f * 10 * s, hip[1])], closed=True)
    svg.add(fillp(cape, hexmix(GOLD_D, COBALT_D, 0.6)))
    hd = (sh[0] + f * 10 * s, sh[1] - 32 * s)
    svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (hd[0], hd[1], 17 * s, col))
    for j in range(4):   # collar stack glints
        svg.add(ink([(sh[0] - 9 * s, sh[1] - 12 * s + j * 4 * s), (sh[0] + 11 * s, sh[1] - 12 * s + j * 4 * s)], w=3 * s, seed=seed + 5 + j, color=[RED, CREAM, COBALT_L, GOLD][j], taper=0.1))
    arm(0.9 * sw)
    # moon rim on the back edge
    svg.add(ink([(hd[0] - f * 15 * s, hd[1] - 8 * s), (sh[0] - f * 18 * s, sh[1] + 10 * s), (hip[0] - f * 14 * s, hip[1])], w=3 * s, seed=seed + 9, color=rim, taper=0.3))

def big_fist(svg, x, y, s, rot=0.0, seed=0, stone=0.0, clench=1.0, point=False, lit=True):
    """Front-view clenched fist for inserts: knuckle ridge, four curled fingers with lit tops and shaded
    undersides, crease ticks, thumb wrapped across with a short nail. (x, y) = wrist centre; fist points up."""
    c, s_ = math.cos(rot), math.sin(rot)
    def P(pts): return np.array([(x + (px * c - py * s_) * s, y + (px * s_ + py * c) * s) for px, py in pts])
    g = []
    # back of hand / palm mass
    back = P([(-128, 0), (-140, -120), (-130, -215), (130, -225), (142, -120), (124, 0)])
    g.append(fillp(cr(back, closed=True), SKIN))
    g.append(fillp(cr(P([(40, 0), (60, -120), (142, -120), (124, 0)]), closed=True), SKIN_D, 0.9))
    # curled fingers (middle phalanges facing camera)
    xs = [(-140, -72), (-70, 0), (2, 70), (72, 136)]
    for i, (a, b) in enumerate(xs):
        if point and i == 0:
            # extended index finger, back view: lit/shaded planes, two knuckle crease sets, short nail inside the tip
            F = cr(P([(a + 2, -150), (a - 2, -330), (a + 4, -470), ((a + b) / 2, -505), (b - 4, -470), (b - 2, -330), (b, -150)]), closed=True)
            g.append(fillp(F, SKIN))
            g.append(fillp(cr(P([((a + b) / 2 + 6, -495), (b - 4, -470), (b - 2, -330), (b, -150), ((a + b) / 2 + 10, -150)]), closed=True), SKIN_D, 0.9))
            g.append(fillp(cr(P([(a + 10, -440), (a + 18, -470), (a + 26, -440), (a + 20, -300), (a + 12, -300)]), closed=True), SKIN_L, 0.8))
            N = cr(P([(a + 16, -488), ((a + b) / 2, -497), (b - 16, -488), (b - 18, -452), ((a + b) / 2, -446), (a + 18, -452)]), closed=True)
            g.append(fillp(N, hexmix(SKIN_L, CREAM, 0.45))); g.append(ink(np.vstack([N, N[:1]]), w=2.0, seed=seed + 80, taper=0.05))
            g.append(ink(np.vstack([F, F[:1]]), w=4.2, seed=seed + 81, taper=0.05, wob=0.4))
            for yy in (-262, -384):
                for j in range(3):
                    g.append(fine(P([(a + 16, yy + j * 7), ((a + b) / 2, yy + j * 7 + 4), (b - 16, yy + j * 7)]), w=2.0, seed=seed + 82 + j - yy))
            continue
        top = -300 + abs(i - 1.5) * 14 + (1 - clench) * 40
        F = cr(P([(a, top + 30), (a + 6, top + 4), ((a + b) / 2, top - 6), (b - 6, top + 4), (b, top + 30), (b - 2, -150), ((a + b) / 2, -140), (a + 2, -150)]), closed=True)
        g.append(fillp(F, SKIN))
        g.append(fillp(cr(P([(a + 4, -205), (b - 4, -205), (b - 2, -150), ((a + b) / 2, -140), (a + 2, -150)]), closed=True), SKIN_D, 0.85))   # underside shade
        g.append(fillp(cr(P([(a + 14, top + 12), ((a + b) / 2, top + 2), (b - 18, top + 14), ((a + b) / 2, top + 26)]), closed=True), SKIN_L, 0.9))   # knuckle highlight
        g.append(ink(np.vstack([F, F[:1]]), w=4.2, seed=seed + i, taper=0.05, wob=0.4))
        for j in range(2):   # crease ticks across the middle joint
            yy = -215 + j * 10
            g.append(fine(P([(a + 14 + j * 4, yy), ((a + b) / 2, yy + 5), (b - 16, yy)]), w=2.4, seed=seed + 10 + i * 3 + j))
        g.append(fine(P([((a + b) / 2 - 8, top + 40), ((a + b) / 2 + 6, top + 48)]), w=2.0, seed=seed + 30 + i))
    # thumb wrapped across the front, nail short and inside the tip
    th = cr(P([(-150, -60), (-120, -128), (-30, -150), (40, -150), (62, -130), (40, -108), (-60, -96), (-120, -30)]), closed=True)
    g.append(fillp(th, SKIN)); g.append(fillp(cr(P([(-120, -30), (-60, -96), (40, -108), (62, -130), (55, -112), (-40, -88), (-110, -20)]), closed=True), SKIN_D, 0.9))
    g.append(fillp(cr(P([(-40, -145), (30, -146), (40, -132), (-30, -128)]), closed=True), SKIN_L, 0.85))
    nail = cr(P([(6, -147), (44, -146), (52, -132), (40, -122), (8, -124)]), closed=True)
    g.append(fillp(nail, hexmix(SKIN_L, CREAM, 0.4))); g.append(ink(np.vstack([nail, nail[:1]]), w=2.2, seed=seed + 40, taper=0.05))
    g.append(ink(np.vstack([th, th[:1]]), w=4.4, seed=seed + 41, taper=0.05, wob=0.4))
    g.append(fine(P([(-70, -126), (-62, -104)]), w=2.2, seed=seed + 42)); g.append(fine(P([(-84, -124), (-78, -106)]), w=1.8, seed=seed + 43))
    # outer contour of the hand mass
    g.append(ink(P([(-128, 0), (-140, -120), (-146, -180)]), w=4.6, seed=seed + 44, taper=0.2))
    g.append(ink(P([(124, 0), (142, -120), (138, -200)]), w=4.6, seed=seed + 45, taper=0.2))
    if not lit:
        g.append(fillp(cr(back, closed=True), VIOLET, 0.0))
    if stone > 0:
        rng = np.random.default_rng(seed + 50)
        for i in range(int(8 * stone)):
            q = P([(rng.uniform(-120, 120), rng.uniform(-260, -40))])[0]
            g += crack(q[0], q[1], seed + 60 + i, length=60 * s, ang=rng.uniform(30, 150), depth=1, w=2.4 * s, color=INK, op=0.85)
        g += dots((back[:, 0].min(), back[:, 1].min() - 90 * s, back[:, 0].max(), back[:, 1].max()), int(220 * stone), seed + 70, r=2 * s, color=FINE, op=0.5)
    svg.add(*g)


def forearm(svg, wrist, ang, length, w, seed=0, sleeve=None):
    """Forearm running from the wrist back along `ang` (radians, pointing from wrist toward the elbow)."""
    wr = np.array(wrist, float); u = np.array([math.cos(ang), math.sin(ang)]); n = np.array([-u[1], u[0]])
    el = wr + u * length
    F = cr([wr + n * w * 0.42, el + n * w * 0.55, el - n * w * 0.55, wr - n * w * 0.42], closed=True)
    svg.add(fillp(F, SKIN), fillp(cr([wr, el, el - n * w * 0.55, wr - n * w * 0.42], closed=True), SKIN_D, 0.9))
    svg.add(ink([wr + n * w * 0.42, el + n * w * 0.55], w=4.2, seed=seed, taper=0.1), ink([wr - n * w * 0.42, el - n * w * 0.55], w=4.2, seed=seed + 1, taper=0.1))
    svg.add(fine([wr + u * w * 0.5 + n * w * 0.1, wr + u * w * 1.6 + n * w * 0.18], w=2.4, seed=seed + 2))
    if sleeve:
        c0 = wr + u * length * 0.55
        S_ = np.array([c0 + n * w * 0.6, el + n * w * 0.7, el - n * w * 0.7, c0 - n * w * 0.6])
        svg.add(fillp(S_, sleeve), ink(np.vstack([S_, S_[:1]]), w=3.6, seed=seed + 3, taper=0.05))


def grip_fist(svg, centre, item_ang, s, seed=0, arm_side=1, arm_len=900, sleeve=None, lit=True):
    """Fist wrapped around a shaft/handle that runs along item_ang through `centre` (draw the item first).
    The forearm leaves perpendicular to the item, toward arm_side (+1/-1)."""
    rot = item_ang + (math.pi / 2 if arm_side > 0 else -math.pi / 2)
    up = np.array([math.sin(rot), -math.cos(rot)])          # wrist -> knuckles direction
    c = np.array(centre, float)
    wrist = c - up * 150 * s
    forearm(svg, wrist + up * 10 * s, math.atan2(-up[1], -up[0]), arm_len * s, 300 * s, seed=seed + 5, sleeve=sleeve)
    big_fist(svg, wrist[0], wrist[1], s, rot=rot, seed=seed, lit=lit)


def point_hand(svg, wrist, ang_up, s, seed=0, arm_len=800, sleeve=None):
    up = np.array([math.cos(ang_up), math.sin(ang_up)])
    forearm(svg, np.array(wrist) - up * 10 * s, ang_up + math.pi, arm_len * s, 300 * s, seed=seed + 5, sleeve=sleeve)
    big_fist(svg, wrist[0], wrist[1], s, rot=ang_up + math.pi / 2, seed=seed, point=True)


def fist_arm(svg, x, y, s, ang, clench=1.0, stone=0.0, seed=0, t=0.0):
    """Huge forearm + fist rising from the frame bottom, ivory armlet, stone cracks creeping (stone 0..1)."""
    u = np.array([math.cos(ang), math.sin(ang)]); n = np.array([-u[1], u[0]])
    wr = np.array([x, y]); el = wr - u * 520 * s
    F = cr([el + n * 125 * s, wr + n * 120 * s, wr + u * 40 * s, wr - n * 120 * s, el - n * 125 * s], closed=True)
    d = pathd(F); svg.add('<path d="%s" fill="%s"/>' % (d, SKIN)); cid = svg.clip(d)
    inner = [fillp(np.array([el - n * 10 * s, wr - n * 5 * s, wr - n * 200 * s, el - n * 200 * s]), SKIN_D, 0.92),
             fillp(np.array([el + n * 80 * s, wr + n * 60 * s, wr + n * 45 * s, el + n * 60 * s]), SKIN_L, 0.7)]
    rng = np.random.default_rng(seed)
    for i in range(int(16 * stone)):
        q = el + u * rng.uniform(80, 480) * s + n * rng.uniform(-90, 90) * s
        inner += crack(q[0], q[1], seed + 10 + i, length=110 * s, ang=math.degrees(ang) + rng.uniform(-70, 70), depth=2, w=2.6 * s, color=INK, op=0.85)
    inner += dots((F[:, 0].min(), F[:, 1].min(), F[:, 0].max(), F[:, 1].max()), int(500 * stone), seed + 3, r=2.2 * s, color=FINE, op=0.45)
    svg.clipped(cid, inner)
    svg.add(ink(F[: len(F) // 2 + 1], w=5, seed=seed + 1, taper=0.1), ink(F[len(F) // 2:], w=5, seed=seed + 2, taper=0.1))
    for j in range(3):   # tendons + veins
        a = el + u * (180 + j * 90) * s + n * (30 - j * 25) * s
        svg.add(fine([a, a + u * 130 * s + n * 8 * s], w=2.6, seed=seed + 40 + j))
    # ivory armlet bands
    for j in range(3):
        c0 = el + u * (120 + j * 34) * s
        B = np.array([c0 + n * 125 * s, c0 + n * 125 * s + u * 24 * s, c0 - n * 125 * s + u * 24 * s, c0 - n * 125 * s])
        svg.add(fillp(B, CREAM), fillp(np.array([c0, c0 + u * 24 * s, c0 - n * 125 * s + u * 24 * s, c0 - n * 125 * s]), CREAM_D, 0.9), ink(np.vstack([B, B[:1]]), w=3, seed=seed + 50 + j, taper=0.05))
        svg.add(sparkle(*(c0 + n * 70 * s + u * 10 * s), r=8 * s))
    big_fist(svg, wr[0], wr[1] + 20 * s, s * 1.15, rot=ang + math.pi / 2, seed=seed + 60, stone=stone, clench=clench)
