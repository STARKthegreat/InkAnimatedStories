"""East African shorthorn/Sanga-style cattle in cel ink: shoulder hump, dewlap, lyre horns, jointed legs with a real gait."""
import math
import numpy as np
from kit import *

COATS = [("#8a3a26", "#4d1a22", CREAM), ("#e7d6b8", "#a48f92", "#8a3a26"), ("#3a211d", "#1c0f14", CREAM), ("#c98a3c", "#7c4a2c", None), ("#a9532f", "#5f2630", None)]

def _gait(p, run):
    """Hoof x offset, lift and cannon angle for one leg at phase p."""
    p %= 1.0; st, A = (0.62, 0.2) if not run else (0.38, 0.42)
    if p < st: k = p / st; return A * (0.5 - k) * 2, 0.0, 0.0
    k = (p - st) / (1 - st); e = k * k * (3 - 2 * k); return A * (-0.5 + e) * 2, (0.11 if not run else 0.3) * math.sin(math.pi * k), math.sin(math.pi * k)

def cow(svg, x, y, h, facing=1, seed=0, phase=0.0, run=False, graze=0.0, light=-1, coat=None):
    """(x, y) = ground under the belly; h = height at the withers in px. graze 0..1 lowers the head to the grass."""
    c, cd, patch = COATS[(seed if coat is None else coat) % len(COATS)]; f = facing; rng = np.random.default_rng(seed + 7); lw = max(2.0, h / 75.0)
    bob = (0.02 if not run else 0.07) * math.sin(4 * math.pi * phase); pitch = 0.0 if not run else 0.07 * math.sin(2 * math.pi * phase)
    def T(q, r=pitch, dy=bob):
        cr_, sr = math.cos(r), math.sin(r); return np.array([(x + f * (px * cr_ - py * sr) * h, y + (px * sr + py * cr_ + dy) * h) for px, py in q])
    offs = (0.0, 0.5, 0.25, 0.75) if not run else (0.0, 0.12, 0.52, 0.64)            # walk / gallop footfalls: near-hind, far-hind, near-fore, far-fore
    def leg(hx, fore, ph, far):
        dx, lift, fl = _gait(phase + ph, run); col, cold = (hexmix(c, cd, 0.6), hexmix(cd, INK, 0.25)) if far else (c, cd)
        top = np.array([hx, -0.52]); hoof = np.array([hx + dx, -0.035 - lift]); L = hoof - top
        if fore: kn = top + L * 0.52 + np.array([0.035 + 0.1 * fl, -0.02 * fl]); an = top + L * 0.86 + np.array([-0.012 - 0.05 * fl, 0])
        else: kn = top + L * 0.5 + np.array([-0.075 - 0.07 * fl, 0.0]); an = top + L * 0.86 + np.array([-0.005 - 0.06 * fl, 0])
        C = cr([top, kn, an, hoof], step=0.012); g = np.gradient(C, axis=0); n = np.stack([-g[:, 1], g[:, 0]], 1); n /= np.hypot(n[:, 0], n[:, 1])[:, None] + 1e-9
        w = np.interp(np.linspace(0, 1, len(C)), [0, 0.28, 0.5, 0.58, 0.82, 0.9, 1], [0.13 if fore else 0.19, 0.085 if fore else 0.12, 0.056, 0.042, 0.036, 0.05, 0.045])[:, None] / 1.75
        A, B = T(C + n * w, 0, bob * 0.3), T(C - n * w, 0, bob * 0.3); P = np.vstack([A, B[::-1]]); svg.add(fillp(P, col)); cid = svg.clip(pathd(P))
        svg.clipped(cid, [fillp(np.vstack([T(C, 0, bob * 0.3), (B if f * light > 0 else A)[::-1]]), cold, 0.85)])
        svg.add(ink(A[::2], w=lw, seed=seed + 1, taper=0.05), ink(B[::2], w=lw, seed=seed + 2, taper=0.05))
        H = T([(hoof[0] - 0.03, hoof[1] - 0.012), (hoof[0] + 0.03, hoof[1] - 0.012), (hoof[0] + 0.048, hoof[1] + 0.035), (hoof[0] - 0.034, hoof[1] + 0.035)], 0, bob * 0.3); svg.add(fillp(H, HAIR), ink(np.vstack([H, H[:1]]), w=lw * 0.6, seed=seed + 3, taper=0.03))
    leg(-0.5, False, offs[1], True); leg(0.4, True, offs[3], True)
    sw = math.sin(2 * math.pi * phase * (1 if run else 2) + seed)                       # tail
    tl = T([(-0.69, -0.9), (-0.77 - (0.16 if run else 0.0), -0.72 - (0.12 if run else 0)), (-0.75 + 0.06 * sw - (0.28 if run else 0), -0.44 - (0.2 if run else 0))]); svg.add(ink(tl, w=lw * 2.4, seed=seed + 4, color=cd, taper=0.1), ink([tl[-1], tl[-1] + [(-4 * f + 6 * sw) * h / 100, 15 * h / 100]], w=lw * 5.5, seed=seed + 5, color=HAIR, taper=0.4))
    body = [(-0.66, -0.92), (-0.5, -0.965), (-0.2, -0.925), (0.12, -0.945), (0.26, -1.05), (0.37, -1.12), (0.47, -1.06), (0.56, -0.96), (0.62, -0.8), (0.6, -0.62), (0.5, -0.49), (0.3, -0.43), (0.0, -0.4), (-0.3, -0.42), (-0.5, -0.5), (-0.66, -0.56), (-0.725, -0.72)]
    P = cr(T(body), closed=True); svg.add(fillp(P, c)); cid = svg.clip(pathd(P)); I = []
    if patch:
        for k in range(3): cx, cy = rng.uniform(-0.55, 0.4), rng.uniform(-0.9, -0.55); I.append(fillp(cr(T([(cx + rng.uniform(.09, .19) * math.cos(a), cy + rng.uniform(.07, .15) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8)[:-1]]), closed=True), patch))
    I += [fillp(cr(T([(-0.8, -0.6), (-0.45, -0.66), (-0.1, -0.58), (0.2, -0.6), (0.42, -0.7), (0.52, -0.86), (0.75, -0.8), (0.7, -0.3), (-0.8, -0.3)]), closed=True), cd, 0.8),
          fillp(cr(T([(-0.52, -0.955), (-0.2, -0.915), (0.1, -0.93), (0.3, -1.06), (0.36, -1.1), (0.3, -0.98), (0.1, -0.885), (-0.2, -0.875), (-0.5, -0.91)]), closed=True), hexmix(c, "#ffe2a8", 0.55), 0.7)]
    I += [fine(T([(-0.05 + k * 0.075, -0.8), (-0.07 + k * 0.08, -0.68), (-0.04 + k * 0.08, -0.55)]), w=lw * 0.8, seed=seed + 8 + k, op=0.55) for k in range(5)] + [ink(T([(-0.5, -0.88), (-0.56, -0.74), (-0.48, -0.6)]), w=lw * 0.8, seed=seed + 14, op=0.6), ink(T([(0.36, -0.95), (0.3, -0.78), (0.38, -0.62)]), w=lw * 0.8, seed=seed + 15, op=0.6)]
    I += ticks((P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()), int(min(60, h / 5)), seed + 16, ln=h * 0.03, ang=20 if f > 0 else 160, spread=20, w=lw * 0.5, op=0.45)
    svg.clipped(cid, I); svg.add(outline(P, w=lw * 1.25, seed=seed + 17, pieces=3))
    leg(-0.55, False, offs[0], False); leg(0.45, True, offs[2], False)
    # neck + head: swing from the shoulder, level when moving, down when grazing
    g = graze * (1 + 0.05 * math.sin(phase * 13)); na = -0.62 + 1.5 * g + (0.08 * math.sin(4 * math.pi * phase + 0.7)); nx, ny = 0.5, -0.86; L = 0.42; hx, hy = nx + math.cos(na) * L, ny + math.sin(na) * L * 0.9
    N = cr(T([(0.4, -1.04), ((0.4 + hx) / 2 + 0.05, (-1.04 + hy) / 2 - 0.09), (hx - 0.03, hy - 0.09), (hx + 0.02, hy + 0.1), ((0.55 + hx) / 2 + 0.01, (-0.5 + hy) / 2 + 0.07), (0.6, -0.52), (0.44, -0.6)]), closed=True)
    svg.add(fillp(N, c)); cid = svg.clip(pathd(N)); svg.clipped(cid, [fillp(cr(T([(0.44, -0.7), ((0.5 + hx) / 2, (-0.72 + hy) / 2 + 0.02), (hx, hy + 0.03), (hx + 0.1, hy + 0.3), (0.6, -0.3), (0.4, -0.4)]), closed=True), cd, 0.85)] + [fine(T([(0.56 + k * 0.035, -0.8 + k * 0.03), (0.58 + k * 0.03, -0.62)]), w=lw * 0.7, seed=seed + 20 + k) for k in range(3)])
    svg.add(ink(T([(0.38, -1.05), ((0.4 + hx) / 2 + 0.05, (-1.04 + hy) / 2 - 0.09), (hx - 0.03, hy - 0.09)]), w=lw * 1.2, seed=seed + 23, taper=0.1), ink(T([(hx + 0.02, hy + 0.1), ((0.55 + hx) / 2 + 0.01, (-0.5 + hy) / 2 + 0.07), (0.6, -0.52)]), w=lw * 1.2, seed=seed + 24, taper=0.1))
    ha = 0.72 + 0.55 * g; ch, sh_ = math.cos(ha), math.sin(ha); HT = lambda q: T([(hx + px * ch - py * sh_, hy + px * sh_ + py * ch) for px, py in q])
    def horn(o, col):
        q = [(o, -0.07), (o - 0.12, -0.2), (o - 0.14, -0.38), (o - 0.03, -0.54), (o + 0.05, -0.6)] if o < 0.03 else [(o, -0.07), (o + 0.1, -0.17), (o + 0.16, -0.33), (o + 0.09, -0.49), (o + 0.02, -0.56)]
        inv = lambda q: [(a * math.cos(0.72) + b * math.sin(0.72), -a * math.sin(0.72) + b * math.cos(0.72)) for a, b in q]; Q = HT(inv(q)) if g < 0.3 else HT(q); svg.add(ink(Q, w=lw * 6.2, seed=seed + 25, color=INK, taper=0.75, taper_px=h, wob=0.1), ink(Q, w=lw * 4.0, seed=seed + 25, color=col, taper=0.75, taper_px=h, wob=0.1), ink(Q[2:], w=lw * 1.6, seed=seed + 26, color=HAIR, taper=0.5, wob=0.1))
    horn(0.06, CREAM_D)
    E = cr(HT([(-0.03, -0.03), (-0.14, -0.1), (-0.2, -0.06), (-0.13, 0.0)]), closed=True); svg.add(fillp(E, cd), ink(np.vstack([E, E[:1]]), w=lw * 0.9, seed=seed + 27, taper=0.03))
    HD = cr(HT([(-0.05, -0.08), (0.06, -0.115), (0.2, -0.085), (0.34, -0.055), (0.4, 0.0), (0.385, 0.075), (0.3, 0.1), (0.16, 0.115), (0.02, 0.13), (-0.06, 0.05)]), closed=True); svg.add(fillp(HD, c)); cid = svg.clip(pathd(HD))
    svg.clipped(cid, [fillp(cr(HT([(-0.1, 0.05), (0.1, 0.03), (0.3, 0.04), (0.45, 0.04), (0.4, 0.2), (-0.1, 0.2)]), closed=True), cd, 0.85), fillp(cr(HT([(0.3, -0.1), (0.29, 0.02), (0.31, 0.14), (0.5, 0.14), (0.5, -0.1)]), closed=True), "#c98f7c" if patch != CREAM else "#3a2226")])
    svg.add(outline(HD, w=lw * 1.2, seed=seed + 28), fillp(ellipse_pts(*HT([(0.365, -0.005)])[0], h * 0.014, h * 0.02, 8), INK), ink(HT([(0.29, 0.085), (0.35, 0.055), (0.39, 0.06)]), w=lw * 0.9, seed=seed + 29))
    ex_, ey = HT([(0.085, -0.035)])[0]; svg.add(fillp(ellipse_pts(ex_, ey, h * 0.027, h * 0.02, 12), "#efe5d6"), fillp(ellipse_pts(ex_ + f * h * 0.004, ey, h * 0.018, h * 0.018, 10), INK), '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff"/>' % (ex_ - h * 0.004, ey - h * 0.006, h * 0.0055), ink(HT([(0.045, -0.045), (0.085, -0.068), (0.125, -0.04)]), w=lw * 1.3, seed=seed + 30))
    horn(-0.01, CREAM)
