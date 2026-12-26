"""Full-body cel rig (v5): the same four characters as cast.py, head to foot, with jointed arms and legs.

Everything is solved from targets: give a hand or a foot a place to be and two-bone IK finds the elbow or knee,
so walking, throwing, stirring, kneeling and falling are all the same code with different targets.
Units: u = half a head height. Head centre sits 1.35u above the shoulder line; feet are about 8u below the head centre.
"""
import math
import numpy as np
from kit import *
from kit import _normals
from face import *
from cast import (luanda_head, bride_head, elder_head, warrior_head, cowrie, fleece, barbed_edge, ex, EXPR)

HIDE, HIDE_D = hexmix(GOLD_D, SKIN, 0.25), hexmix(GOLD_D, VIOLET, 0.5)

#            shoulder half, waist half, hip half, torso, thigh, shin, upper arm, forearm, arm w, leg w
BUILD = {
    "luanda":  dict(sw=1.62, ww=0.88, hw=0.82, torso=2.75, th=2.05, sh=2.05, ua=1.65, fa=1.55, aw=0.66, lw=0.86),
    "bride":   dict(sw=0.92, ww=0.62, hw=0.86, torso=2.55, th=2.15, sh=2.15, ua=1.45, fa=1.4, aw=0.36, lw=0.56),
    "elder":   dict(sw=1.22, ww=1.12, hw=1.05, torso=2.35, th=1.45, sh=1.5, ua=1.35, fa=1.3, aw=0.48, lw=0.6),
    "warrior": dict(sw=1.1, ww=0.66, hw=0.64, torso=2.5, th=2.15, sh=2.2, ua=1.55, fa=1.5, aw=0.42, lw=0.6),
}
HEADS = {"luanda": luanda_head, "bride": bride_head, "elder": elder_head, "warrior": warrior_head}


def ik(a, t, l1, l2, bend):
    """Two-bone IK: joint between a and t. bend = +1/-1 picks the side the joint points to."""
    a = np.array(a, float); t = np.array(t, float); d = t - a; D = np.hypot(*d) + 1e-6
    D2 = min(D, (l1 + l2) * 0.999); u = d / D; t = a + u * D2
    c = max(-1, min(1, (l1 * l1 + D2 * D2 - l2 * l2) / (2 * l1 * D2)))
    h = math.sqrt(max(0, 1 - c * c)) * l1
    return a + u * l1 * c + np.array([-u[1], u[0]]) * h * bend, t


def contour(svg, joints, front, back, col, col_d, lw, seed, light=-1, hi=None, dim=0.0, bump=0.0, cap=0.0, heavy=1.0):
    """Two-bone limb whose front and back edges have their own profile. The top is left open so it melts into the body."""
    a, j, b = [np.array(q, float) for q in joints]; la, lb = np.hypot(*(j - a)) + 1e-6, np.hypot(*(b - j)) + 1e-6; r = min(la, lb) * .26
    p0, p1 = j + (a - j) / la * r, j + (b - j) / lb * r; t = np.linspace(0, 1, 14)[:, None]
    C = np.vstack([a + (p0 - a) * np.linspace(0, 1, 26)[:-1, None], (1 - t) ** 2 * p0 + 2 * t * (1 - t) * j + t ** 2 * p1, p1 + (b - p1) * np.linspace(0, 1, 26)[1:, None]])
    n = -_normals(C); K = np.ones(7) / 7; n = np.stack([np.convolve(np.pad(n[:, q], 3, mode="edge"), K, mode="valid") for q in (0, 1)], 1); n /= np.hypot(n[:, 0], n[:, 1])[:, None]
    m = len(C); s = np.concatenate([np.linspace(0, .5, 32), np.linspace(.5, 1, m - 32)]); x = np.linspace(0, 1, 60)
    def prof(v):                                                   # smooth the widths through their keys
        k = np.linspace(0, 1, len(v)); y = np.interp(x, k, v); y = np.convolve(np.pad(y, 5, mode="edge"), np.ones(11) / 11, mode="valid"); return np.interp(s, x, y)
    wf, wb = prof(front), prof(back); wf = wf + bump * np.exp(-((s - .5) / .055) ** 2)
    if cap: q = np.sqrt(np.clip(np.linspace(.05, 1, 9) * (2 - np.linspace(.05, 1, 9)), 0, 1)); wf[:9] *= q; wb[:9] *= q
    F, B = C + n * wf[:, None], C - n * wb[:, None]
    if dim: col, col_d = hexmix(col, col_d, dim), hexmix(col_d, INK, dim * .4)
    P = np.vstack([F, B[::-1]]); svg.add(fillp(P, col)); cid = svg.clip(pathd(P))
    lit_front = (n * np.array([light, -.35])).sum(1).mean() > 0; W = wf + wb
    core = (B + n * (W * (.40 + .07 * np.sin(s * 11)))[:, None]) if lit_front else (F - n * (W * (.40 + .07 * np.sin(s * 11)))[:, None])
    inner = [fillp(np.vstack([(B - n * 6) if lit_front else (F + n * 6), core[::-1]]), col_d, .94)]
    if hi and not dim:
        e, sg = (F, -1) if lit_front else (B, 1); i, q = int(m * .1), int(m * .4); inner.append(fillp(np.vstack([(e + sg * n * (W * .1)[:, None])[i:q], (e + sg * n * (W * .2)[:, None])[i:q][::-1]]), hi, .6))
    svg.clipped(cid, inner)
    wl, wd = lw * (.8 if lit_front else 1.15) * heavy, lw * (1.15 if lit_front else .8) * heavy     # heavier line on the shadow side
    if cap: svg.add(ink(np.vstack([F[:9][::-1], B[:9]]), w=lw * .9, seed=seed + 5, taper=.25))
    svg.add(ink(F[2 if not cap else 6:][::2], w=wl, seed=seed, taper=.1), ink(B[2 if not cap else 6:][::2], w=wd, seed=seed + 1, taper=.1))
    bend = abs(math.atan2(*(j - a)[::-1]) - math.atan2(*(b - j)[::-1])); bend = min(bend, 2 * math.pi - bend)
    if bend > .5:                                                  # skin folds on the inside of the bend
        i = 32; sg = -1 if np.cross(np.append(j - a, 0), np.append(b - j, 0))[2] * 1 > 0 else 1; e, w = (F, wf) if sg < 0 else (B, wb); d = (C[i] - e[i]) / (np.hypot(*(C[i] - e[i])) + 1e-6)
        for q in (-3, 1): svg.add(fine([e[i + q], e[i + q] + d * w[i] * .75], w=lw * .6, seed=seed + 7 + q))
    return C


def small_hand(svg, p, ang, s, kind="fist", side=1, lw=3.0, seed=0, col=SKIN, col_d=SKIN_D):
    """Readable hand for full figures. ang = direction the forearm points. kinds: fist, open, point, flat."""
    c, sn = math.cos(ang), math.sin(ang)
    def T(q): return np.array([(p[0] + (x * c - y * side * sn) * s, p[1] + (x * sn + y * side * c) * s) for x, y in q])
    out = []
    if kind == "fist":
        B = cr(T([(-0.12, -0.24), (0.2, -0.32), (0.5, -0.26), (0.56, 0.02), (0.46, 0.27), (0.12, 0.28), (-0.12, 0.2)]), closed=True)
        out += [fillp(B, col), fillp(cr(T([(-0.1, 0.05), (0.52, 0.04), (0.46, 0.27), (0.12, 0.28), (-0.12, 0.2)]), closed=True), col_d, 0.85), ink(np.vstack([B, B[:1]]), w=lw, seed=seed, taper=0.03)]
        for k in range(3): out.append(fine(T([(0.26 + k * 0.01, -0.13 + k * 0.13), (0.55, -0.15 + k * 0.13)]), w=lw * 0.65, seed=seed + 2 + k, op=0.9))
        th = cr(T([(0.02, -0.26), (0.2, -0.4), (0.4, -0.34), (0.36, -0.2), (0.14, -0.18)]), closed=True)
        out += [fillp(th, col), ink(np.vstack([th, th[:1]]), w=lw * 0.8, seed=seed + 6, taper=0.03)]
    else:
        palm = cr(T([(-0.12, -0.2), (0.2, -0.28), (0.42, -0.24), (0.42, 0.24), (0.15, 0.27), (-0.12, 0.2)]), closed=True)
        fingers = {"open": [(-0.2, -0.32, 0.5), (-0.07, -0.1, 0.58), (0.07, 0.1, 0.56), (0.2, 0.3, 0.46)],
                   "flat": [(-0.18, -0.04, 0.5), (-0.06, 0.0, 0.56), (0.06, 0.0, 0.55), (0.18, 0.05, 0.46)],
                   "point": [(-0.17, 0.0, 0.66), (-0.04, 0, 0.16), (0.08, 0, 0.16), (0.19, 0, 0.14)]}[kind]
        for k, (y0, a, ln) in enumerate(fingers):
            e = (0.36 + math.cos(a) * ln, y0 + math.sin(a) * ln); q = (-math.sin(a) * 0.075, math.cos(a) * 0.075)
            F = cr(T([(0.3 + q[0], y0 + q[1]), (e[0] - 0.06 + q[0] * 0.9, e[1] + q[1] * 0.9), e, (e[0] - 0.06 - q[0] * 0.9, e[1] - q[1] * 0.9), (0.3 - q[0], y0 - q[1])]), closed=True)
            out += [fillp(F, col if k < 2 else hexmix(col, col_d, 0.4)), ink(np.vstack([F, F[:1]]), w=lw * 0.8, seed=seed + k, taper=0.03)]
        out += [fillp(palm, col), fillp(cr(T([(-0.1, 0.06), (0.42, 0.08), (0.42, 0.24), (0.15, 0.27), (-0.12, 0.2)]), closed=True), col_d, 0.8),
                ink(T([(-0.12, -0.2), (0.2, -0.28), (0.4, -0.25)]), w=lw * 0.9, seed=seed + 5), ink(T([(-0.12, 0.2), (0.15, 0.27), (0.4, 0.24)]), w=lw * 0.9, seed=seed + 6)]
        th = cr(T([(0.02, -0.2), (0.16, -0.46), (0.34, -0.52), (0.32, -0.36), (0.2, -0.2)]), closed=True)
        out += [fillp(th, col), ink(np.vstack([th, th[:1]]), w=lw * 0.8, seed=seed + 7, taper=0.03)]
    svg.add(*out)


def foot(svg, an, ang, s, f, lw, seed, dim=0.0):
    """Bare foot from the ankle: heel, arch and five toes. ang = pitch (0 flat, + = toes down), f = facing."""
    c, sn = math.cos(ang * f), math.sin(ang * f)
    def T(q): return np.array([(an[0] + (f * x * c - y * sn) * s, an[1] + (f * x * sn + y * c) * s) for x, y in q])
    col = hexmix(SKIN, SKIN_D, dim)
    for k in range(4, -1, -1):                                       # toes, little one first
        tx, r = 0.84 - k * 0.075, 0.115 - k * 0.012
        E = ellipse_pts(tx, 0.27 - k * 0.012, r * 1.15, r, 12); E = T(E)
        svg.add(fillp(E, col if k < 3 else hexmix(col, SKIN_D, 0.4)), ink(np.vstack([E, E[:1]]), w=lw * 0.75, seed=seed + 8 + k, taper=0.03))
        N = T(ellipse_pts(tx + r * 0.55, 0.23 - k * 0.012, r * 0.35, r * 0.28, 8)); svg.add(fillp(N, SKIN_L, 0.75))
    P = cr(T([(-0.24, -0.14), (-0.36, 0.12), (-0.36, 0.3), (-0.2, 0.38), (0.12, 0.34), (0.42, 0.375), (0.74, 0.36), (0.76, 0.17), (0.5, 0.03), (0.27, -0.1), (0.22, -0.18)]), closed=True)
    svg.add(fillp(P, col)); cid = svg.clip(pathd(P))
    svg.clipped(cid, [fillp(cr(T([(-0.5, 0.2), (0.0, 0.17), (0.4, 0.26), (0.9, 0.28), (0.9, 0.5), (-0.5, 0.5)]), closed=True), SKIN_D, 0.9)])
    svg.add(ink(T([(-0.24, -0.14), (-0.36, 0.12), (-0.36, 0.3), (-0.2, 0.38), (0.12, 0.34), (0.42, 0.375), (0.72, 0.37)]), w=lw, seed=seed, taper=0.06),
            ink(T([(0.22, -0.18), (0.27, -0.1), (0.5, 0.03), (0.74, 0.16)]), w=lw, seed=seed + 1, taper=0.1), fine(T([(-0.06, 0.02), (0.02, 0.09), (0.09, 0.02)]), w=lw * 0.6, seed=seed + 2))


def bangles(svg, C, t, w, cols, lw, seed):
    """Stack of rings around a limb centreline C at fraction t."""
    n = _normals(C)
    for k, col in enumerate(cols):
        i = min(len(C) - 1, int(t * len(C)) + k * 2); q = n[i] * w * 0.56; d = C[min(i + 2, len(C) - 1)] - C[max(i - 2, 0)]; d = d / (np.hypot(*d) + 1e-6) * w * 0.12
        svg.add(fillp(np.array([C[i] + q - d, C[i] + q + d, C[i] - q + d, C[i] - q - d]), col), ink([C[i] + q - d, C[i] - q - d], w=lw * 0.6, seed=seed + k), ink([C[i] + q + d, C[i] - q + d], w=lw * 0.6, seed=seed + 9 + k))


def figure(svg, who, x, y, u, e="neutral", eo=None, turn=0.25, light=-1, facing=1, lean=0.0, head_tilt=0.0, hip=(0, 0),
           hands=None, feet=None, foot_pitch=(0, 0), hand_kind=("fist", "fist"), elbow=(1, 1), knee=None, items=None,
           crown=True, stone=0.0, seed=0, front="R", hand_ang=(None, None), sway=0.0, cloth_c=None, collars=True):
    """Draw a full character. (x, y) = ground point under the hips; u = px per half-head.
    hands/feet: ((lx, ly), (rx, ry)) in u, screen-left limb first; hands are relative to their own shoulder,
    feet relative to (x, y). items: {"L": fn, "R": fn}, fn(svg, hand_xy, forearm_angle) drawn under the fist.
    front: which arm crosses in front of the torso ("L", "R", "both" or "none"). Returns useful anchor points."""
    b = BUILD[who]; f = facing; lw = max(2.2, 4.3 * min(1.2, (u / 110.0) ** 0.55))
    c, sn = math.cos(lean), math.sin(lean)
    stand = b["th"] + b["sh"] - 0.12
    H = np.array([x + hip[0] * u, y - (stand - hip[1]) * u - 0.3 * u])
    def B(px, py):                                                   # torso space: origin at hips, y up the spine
        return np.array([H[0] + (px * c + py * sn) * u, H[1] + (px * sn - py * c) * u])
    neck = B(0, b["torso"])
    sL, sR = B(-b["sw"] * 0.86, b["torso"] - 0.22), B(b["sw"] * 0.86, b["torso"] - 0.22)
    hL, hR = B(-b["hw"] * 0.48, 0.05), B(b["hw"] * 0.48, 0.05)
    hands = hands or ((-0.3, (b["ua"] + b["fa"]) * 0.955), (0.3, (b["ua"] + b["fa"]) * 0.955)); feet = feet or ((-0.55, 0), (0.55, 0))
    items = items or {}
    kn = knee or (f, f)
    robe = who in ("bride", "elder")

    # ---- legs (far leg first)
    order = (0, 1) if f > 0 else (1, 0)
    legs = {}
    for i in order:
        h = (hL, hR)[i]; t = np.array([x + feet[i][0] * u, y + feet[i][1] * u - 0.36 * u])
        k, t = ik(h, t, b["th"] * u, b["sh"] * u, -kn[i])
        dim = 0.35 if i == order[0] else 0.0
        LW = b["lw"] * u
        C = contour(svg, (h, k, t), np.array([.6, .64, .56, .46, .4, .46, .4, .27, .24]) * LW, np.array([.6, .58, .46, .4, .38, .5, .42, .27, .24]) * LW, SKIN, SKIN_D, lw, seed + 10 + i * 5, light, SKIN_L if not dim else None, dim, bump=0.05 * LW)
        foot(svg, t, foot_pitch[i], u * (0.72 if who != "luanda" else 0.86), f, lw * 0.9, seed + 20 + i * 5, dim)
        if who in ("luanda", "warrior"): bangles(svg, C, 0.9, LW * 0.5, [CREAM, CREAM] if who == "luanda" else [RED, CREAM], lw, seed + 25 + i)
        legs[i] = (k, t)

    # ---- arms
    def arm(i, dim):
        s0 = (sL, sR)[i]; t = np.array(hands[i][1:], float) if hands[i][0] == "abs" else s0 + np.array(hands[i]) * u
        el, t = ik(s0, t, b["ua"] * u, b["fa"] * u, elbow[i] * (1 if i == 0 else -1))
        AW = b["aw"] * u
        s1 = s0 + (s0 - el) / (np.hypot(*(s0 - el)) + 1e-6) * AW * 0.42
        C = contour(svg, (s1, el, t), np.array([.54, .66, .6, .48, .42, .5, .42, .3, .26]) * AW, np.array([.54, .66, .56, .46, .42, .5, .4, .29, .26]) * AW, SKIN, SKIN_D, lw, seed + 40 + i * 5, light, SKIN_L if not dim else None, dim, cap=1.0)
        if who == "luanda": bangles(svg, C, 0.26, AW * 0.98, [CREAM, CREAM, CREAM], lw, seed + 50 + i)
        if who == "bride": bangles(svg, C, 0.82, AW * 0.62, [RED, CREAM, COBALT, GOLD], lw, seed + 50 + i)
        a = math.atan2(*(t - el)[::-1]) if hand_ang[i] is None else hand_ang[i]
        key = "LR"[i]
        if key in items: items[key](svg, t, a)
        small_hand(svg, t, a, u * (0.86 if who == "luanda" else 0.66), hand_kind[i], side=1 if i else -1, lw=lw * 0.85, seed=seed + 60 + i * 9)
        return el, t
    joints = {}
    fr = {"L": (0,), "R": (1,), "both": (0, 1), "none": ()}[front]
    for i in (0, 1):
        if i not in fr: joints[i] = arm(i, 0.25)

    # ---- torso + costume
    sw, ww, hw, tl = b["sw"], b["ww"], b["hw"], b["torso"]
    TP = cr(np.array([B(-0.36, tl + 0.12), B(-sw * 0.62, tl), B(-sw, tl - 0.3), B(-sw * 0.9, tl - 0.95), B(-ww, tl * 0.38), B(-hw, 0.0), B(-hw * 0.7, -0.4),
                      B(hw * 0.7, -0.4), B(hw, 0.0), B(ww, tl * 0.38), B(sw * 0.9, tl - 0.95), B(sw, tl - 0.3), B(sw * 0.62, tl), B(0.36, tl + 0.12)]), closed=True)
    sh = -light
    def shadow(x0=0.25): return np.array([B(sh * (x0 + 0.1), tl + 0.4), B(sh * (x0 + 0.3), tl - 0.5), B(sh * (x0 + 0.02), tl - 1.1), B(sh * (x0 + 0.12), tl * 0.3), B(sh * (x0 - 0.05), -0.6), B(sh * 3.4, -0.6), B(sh * 3.4, tl + 0.4)])
    svg.add(fillp(TP, SKIN)); cid = svg.clip(pathd(TP))
    svg.clipped(cid, [fillp(cr(shadow(), closed=True), SKIN_D, 0.92)])
    if who in ("luanda", "warrior"):
        for s_ in (-1, 1):                                            # pecs, ribs, abdomen
            svg.add(ink([B(s_ * 0.08, tl - 1.02), B(s_ * sw * 0.4, tl - 1.18), B(s_ * sw * 0.72, tl - 0.88)], w=lw * 0.8, seed=seed + 70 + s_, taper=0.35))
            svg.add(fine([B(s_ * 0.1, tl - 0.3), B(s_ * sw * 0.62, tl - 0.2)], w=lw * 0.65, seed=seed + 72 + s_))
            svg.add(fine([B(s_ * ww * 0.75, tl * 0.5), B(s_ * ww * 0.45, tl * 0.38)], w=lw * 0.55, seed=seed + 74 + s_))
            svg.add(fine([B(s_ * ww * 0.35, tl * 0.44), B(s_ * ww * 0.1, tl * 0.41)], w=lw * 0.5, seed=seed + 76 + s_))
        svg.add(fine([B(0, tl - 1.1), B(0.02, tl * 0.2)], w=lw * 0.6, seed=seed + 78))
        if stone:
            rng = np.random.default_rng(seed + 79)
            for q in range(int(7 * stone)): svg.clipped(cid, crack(*B(rng.uniform(-sw * .8, sw * .8), rng.uniform(0.5, tl - 0.3)), seed + 80 + q, length=0.5 * u, ang=rng.uniform(40, 140), depth=1, w=lw * 0.45, color=FINE, op=0.6))

    def cloth(P, col, col_d, seed_, folds=(), hem=None):
        if cloth_c: col, col_d = cloth_c
        P = cr(np.array(P), closed=True); svg.add(fillp(P, col)); cd = svg.clip(pathd(P))
        inner = [fillp(cr(shadow(0.2), closed=True), col_d, 0.92)]
        mx = P[:, 1].max(); mn = P[:, 1].min(); xs = P[:, 0]
        inner.append(fillp(np.array([(x + sh * 0.25 * u, mn), (x + sh * 6 * u, mn), (x + sh * 6 * u, mx + 9), (x + sh * 0.1 * u, mx + 9)]), col_d, 0.0))
        inner += [fine(q, w=lw * 0.7, seed=seed_ + 3 + i, op=0.8) for i, q in enumerate(folds)]
        inner += ticks((xs.min(), mn, xs.max(), mx), int(26 * min(1.4, u / 70)), seed_ + 20, ln=6 * u / 80, ang=82, spread=14, w=1.5, color=INK, op=0.35)
        svg.clipped(cd, inner)
        if hem is not None:
            hc = cr(np.array(hem))
            svg.add(ink(hc, w=0.13 * u, seed=seed_ + 30, color=RED if who != "warrior" else CREAM, taper=0.01, wob=0.1))
            for q in range(2, len(hc) - 1, max(3, int(0.12 * u / 3))): svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (hc[q][0], hc[q][1], 0.035 * u, CREAM))
        svg.add(ink(np.vstack([P, P[:1]]), w=lw, seed=seed_, taper=0.02))

    kx = [legs[i][0][0] for i in (0, 1)]; ky = sum(legs[i][0][1] for i in (0, 1)) / 2; lp = b["lw"] * u * 0.62
    kneeL, kneeR = np.array([min(kx) - lp, ky]), np.array([max(kx) + lp, ky])
    fx_, sy = [(feet[i][0]) for i in (0, 1)], sway
    lo, hi_ = min(fx_), max(fx_)
    if who == "luanda":
        kL, kR = legs[0][0], legs[1][0]
        cloth([B(-ww * 1.02, 0.42), B(0, 0.34), B(ww * 1.02, 0.42), B(hw * 1.12, -0.35), kR * 0.72 + hR * 0.28 + [0.5 * u, 0], (kR * 0.6 + kL * 0.4) * 0.72 + H * 0.28 + [sy * u, 0.18 * u], kL * 0.72 + hL * 0.28 - [0.5 * u, 0], B(-hw * 1.12, -0.35)], HIDE, HIDE_D, seed + 90,
              folds=[[B(-0.4, 0.2), kL * 0.6 + hL * 0.4], [B(0.4, 0.2), kR * 0.6 + hR * 0.4], [B(0, 0.2), H + [sy * u * 0.7, 1.2 * u]]])
        belt = cr(np.array([B(-ww * 1.04, 0.44), B(0, 0.34), B(ww * 1.04, 0.44)]))
        svg.add(ink(belt, w=0.24 * u, seed=seed + 95, color=RED, taper=0.01, wob=0.1))
        for q in range(4, len(belt) - 3, max(4, len(belt) // 9)): cowrie(svg, belt[q][0], belt[q][1], 0.085 * u, 1.5, seed + 96 + q, k=lw / 4.4)
        S_ = cr(np.array([B(-sw * 0.8, tl - 0.02), B(-sw * 0.42, tl + 0.08), B(ww * 1.0, 0.42), B(ww * 0.55, 0.4)]), closed=True)
        sc = svg.clip(pathd(S_)); svg.clipped(cid, [fillp(S_, RED), '<g clip-path="url(#%s)">%s</g>' % (sc, fillp(cr(shadow(), closed=True), RED_D, 0.9)), ink(np.vstack([S_, S_[:1]]), w=lw * 0.85, seed=seed + 97, taper=0.02)]); svg.add(ink(TP, w=lw, seed=seed + 98, taper=0.02))
    elif who == "warrior":
        kL, kR = legs[0][0], legs[1][0]
        cloth([B(-sw * 0.95, tl - 0.1), B(-sw * 0.4, tl + 0.08), B(ww * 0.4, tl * 0.55), B(ww * 1.05, 0.5), B(hw * 1.2, -0.4), kR * 0.55 + hR * 0.45 + [0.34 * u, 0], H + [sy * u, 1.35 * u], kL * 0.55 + hL * 0.45 - [0.34 * u, 0], B(-hw * 1.25, -0.3), B(-ww * 1.1, tl * 0.4)], RED, RED_D, seed + 90,
              folds=[[B(-sw * 0.6, tl - 0.2), B(-0.1, 0.2)], [B(-0.3, tl * 0.5), kL * 0.4 + hL * 0.6], [B(0.3, 0.3), kR * 0.4 + hR * 0.6]])
        kn_ = B(-sw * 0.66, tl - 0.06); svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (kn_[0], kn_[1], 0.17 * u, cloth_c[0] if cloth_c else RED), ink(ellipse_pts(kn_[0], kn_[1], 0.17 * u, 0.15 * u, 12), w=lw * 0.7, seed=seed + 98, closed=True))
    elif who == "bride":
        hemy = y - 1.15 * u + min(0, hip[1]) * 0; hem = [(x + (lo - 0.52) * u, hemy + 0.02 * u), (x + (lo + hi_) / 2 * u + sy * u, hemy + 0.24 * u), (x + (hi_ + 0.52) * u, hemy + 0.02 * u)]
        cloth([B(-sw * 0.98, tl - 0.18), B(-sw * 0.5, tl + 0.06), B(0, tl - 0.45), B(sw * 0.5, tl + 0.06), B(sw * 0.98, tl - 0.18), B(sw * 0.82, tl - 0.9), B(ww * 1.04, tl * 0.4), B(hw * 1.12, -0.25), np.array([max(kneeR[0], B(hw * 1.1, -1)[0]), ky]), hem[2], hem[1], hem[0], np.array([min(kneeL[0], B(-hw * 1.1, -1)[0]), ky]), B(-hw * 1.12, -0.25), B(-ww * 1.04, tl * 0.4), B(-sw * 0.82, tl - 0.9)], hexmix(GOLD_D, SKIN, 0.45), hexmix(hexmix(GOLD_D, SKIN, 0.45), VIOLET, 0.52), seed + 90,
              folds=[[B(-0.3, 0.6), np.array(hem[0]) * 0.75 + np.array(hem[1]) * 0.25], [B(0.3, 0.6), np.array(hem[2]) * 0.7 + np.array(hem[1]) * 0.3], [B(0.0, 0.3), hem[1]]], hem=hem)
        svg.add(ink([B(-ww * 1.04, tl * 0.38), B(0, tl * 0.33), B(ww * 1.04, tl * 0.38)], w=0.17 * u, seed=seed + 95, color=COBALT, taper=0.01, wob=0.1))
    else:
        hemy = y - 0.95 * u; hem = [(x + (lo - 0.62) * u, hemy), (x + (lo + hi_) / 2 * u + sy * u, hemy + 0.22 * u), (x + (hi_ + 0.62) * u, hemy)]
        cloth([B(-sw * 1.06, tl - 0.35), B(-sw * 0.55, tl + 0.1), B(0.1, tl - 0.25), B(sw * 0.55, tl + 0.1), B(sw * 1.06, tl - 0.35), B(sw * 1.08, tl * 0.5), B(hw * 1.2, -0.2), np.array([max(kneeR[0], B(hw * 1.15, -.6)[0]), ky]), hem[2], hem[1], hem[0], np.array([min(kneeL[0], B(-hw * 1.15, -.6)[0]), ky]), B(-hw * 1.2, -0.2), B(-sw * 1.08, tl * 0.5)], COBALT, COBALT_D, seed + 90,
              folds=[[B(-sw * 0.4, tl - 0.1), B(0.2, tl * 0.4), hem[1]], [B(-0.7, tl * 0.4), hem[0]], [B(0.7, tl * 0.5), np.array(hem[2]) * 0.7 + np.array(hem[1]) * 0.3]], hem=hem)
        for k, col in enumerate((RED, CREAM, RED)): svg.add(ink([B(-sw * 0.74 + k * 0.13, tl - 0.1), B(0.32 + k * 0.13, tl * 0.2), (x + (0.5 + k * 0.13) * u, hemy + 0.1 * u)], w=0.07 * u, seed=seed + 96 + k, color=col, taper=0.02, wob=0.2))
    if who == "luanda":                                               # fleece mantle on his left shoulder
        fleece(svg, cr(np.array([B(sw * 0.34, tl + 0.14), B(sw * 0.8, tl + 0.1), B(sw * 1.16, tl - 0.3), B(sw * 1.1, tl - 1.15), B(sw * 0.72, tl - 1.25), B(sw * 0.5, tl - 0.55)]), closed=True), seed + 99, k=lw / 4.6,
               shade_poly=np.array([B(sw * 0.8, tl + 0.6), B(sw * 0.72, -1), B(4, -1), B(4, tl + 0.6)]) if light < 0 else None)

    # ---- head (rotates about the neck)
    head = neck + np.array([sn * 1.2 * u, -c * 1.28 * u]); E = ex(e, **(eo or {}))
    kw = dict(turn=turn, light=light, seed=seed + 1000)
    if who == "luanda": kw.update(crown=crown, stone=stone)
    if who == "warrior": kw.update(mane=crown)
    if who == "bride": kw.update(collars=collars)
    svg.add('<g transform="rotate(%.2f %.1f %.1f)">' % (math.degrees(lean * 0.4 + head_tilt), neck[0], neck[1]))
    HEADS[who](svg, head[0], head[1], u, E, **kw)
    svg.add("</g>")
    if who == "luanda":
        for j in range(11):
            a = (j - 5) / 5.0; q = B(a * 0.62, tl + 0.02 - 0.3 * (1 - a * a)); cowrie(svg, q[0], q[1], 0.095 * u, math.pi / 2 + a * 0.9, seed + 120 + j, k=lw / 4.4)

    for i in fr: joints[i] = arm(i, 0.0)
    return dict(head=head, neck=neck, hip=H, sL=sL, sR=sR, L=joints[0][1], R=joints[1][1], legs=legs, B=B)


# ------------------------------------------------------------------ motion helpers
def walk(p, stride=1.25, lift=0.55, facing=1):
    """Walk cycle at phase p (cycles). Returns feet, foot pitch, hip bob, counter-swinging hands."""
    feet, pitch = [], []
    for ph in (p, p + 0.5):
        q = ph % 1.0
        if q < 0.58:                                                  # stance: foot travels straight back on the ground
            k = q / 0.58; fx, fy, a = stride * (0.5 - k), 0.0, 0.55 * max(0, (k - 0.72) / 0.28)
        else:                                                         # swing
            k = (q - 0.58) / 0.42; e_ = k * k * (3 - 2 * k)
            fx, fy, a = stride * (-0.5 + e_), -lift * math.sin(math.pi * k), 0.55 * (1 - k) - 0.35 * k
        feet.append((facing * fx, fy)); pitch.append(a)
    s = math.sin(2 * math.pi * p)
    c = facing * 0.95 * math.cos(2 * math.pi * p)
    hands = ((-0.12 - c, 2.72 - 0.12 * abs(c)), (0.12 + c, 2.72 - 0.12 * abs(c)))
    return dict(feet=tuple(feet), foot_pitch=tuple(pitch), hip=(0, 0.1 * math.cos(4 * math.pi * p) + 0.1), hands=hands, sway=0.12 * s)


def run(p, facing=1):
    """Run cycle: longer stride, both feet off the ground twice a cycle, forward lean, pumping bent arms."""
    feet, pitch = [], []
    for ph in (p, p + 0.5):
        q = ph % 1.0
        if q < 0.36: k = q / 0.36; fx, fy, a = 1.5 * (0.6 - k * 1.2), 0.0, 0.9 * k * k
        else:
            k = (q - 0.36) / 0.64; e_ = k * k * (3 - 2 * k)
            fx, fy, a = 1.5 * (-0.6 + 1.2 * e_) + 0.3 * math.sin(math.pi * k), -1.75 * math.sin(math.pi * min(1, k * 1.12)) ** 1.2 if k < 0.893 else 0.0, 1.0 * (1 - k) - 0.3 * k
        feet.append((facing * fx, fy)); pitch.append(a)
    c = math.cos(2 * math.pi * p)
    hands = ((facing * (0.5 - 1.1 * c), 1.15 - 0.5 * abs(c)), (facing * (0.5 + 1.1 * c), 1.15 - 0.5 * abs(c)))
    return dict(feet=tuple(feet), foot_pitch=tuple(pitch), hip=(0, 0.28 - 0.28 * abs(math.sin(2 * math.pi * p + 0.6))), hands=hands, lean=0.2 * facing, sway=-0.35 * facing)
