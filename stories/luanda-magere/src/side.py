"""Side-view cel rig (v6): the cast in true profile, for anything that walks, runs, throws, leans in or kneels.

body.py draws people facing us. Turning that drawing sideways is what made v5 look like a jointed puppet, so this is a
separate construction: profile heads, a spine that curves, limbs with a different front and back contour (thigh, calf,
kneecap, biceps), no ink across the joints, and gait cycles built from key poses (contact, down, passing, push-off, flight).
Everything is drawn facing right; facing=-1 mirrors it. Index 0 = near limb, 1 = far limb. Angles are radians, 0 = straight
down, + = forward. u = px per half head.
"""
import math
import numpy as np
from kit import *
from kit import _normals
from body import BUILD, HIDE, HIDE_D, ik, foot, small_hand, bangles, contour
from cast import EXPR, ex, feather, cowrie, fleece, barbed_edge

DRESS = hexmix(GOLD_D, SKIN, 0.45); DRESS_D = hexmix(DRESS, VIOLET, 0.52)
_T = [0, .15, .35, .55, .75, .9, 1.0]
FORM = {   # torso depth in front of and behind the spine, neck length, neck half width, resting spine curve
    "luanda":  dict(f=[.58, .56, .52, .78, 1.02, .8, .34], b=[.82, .62, .5, .72, .9, .82, .5], neck=.34, nw=.5, bend=.1),
    "bride":   dict(f=[.46, .4, .34, .56, .56, .32, .14], b=[.62, .5, .32, .38, .42, .36, .2], neck=.72, nw=.27, bend=.04),
    "elder":   dict(f=[.95, 1.08, 1.05, .92, .76, .52, .26], b=[.72, .6, .62, .76, .86, .7, .36], neck=.2, nw=.36, bend=.42),
    "warrior": dict(f=[.42, .42, .37, .5, .62, .48, .2], b=[.66, .5, .35, .44, .56, .5, .3], neck=.5, nw=.31, bend=.08),
}
FACE = {   # profile offsets: brow ridge, nose length, nose drop, lip fullness, chin, forehead slope
    "luanda":  dict(brow=.05, nose=.0, drop=.0, lip=.0, chin=.05, fore=.0),
    "bride":   dict(brow=-.04, nose=-.05, drop=-.04, lip=.008, chin=-.05, fore=.04),
    "elder":   dict(brow=.05, nose=.07, drop=.07, lip=-.02, chin=.02, fore=-.03),
    "warrior": dict(brow=.02, nose=.02, drop=.02, lip=.0, chin=.0, fore=-.02),
}


# ================================================================== motion
def cyc(keys, p):
    """Periodic smooth interpolation through (phase, value) keys."""
    p %= 1.0; K = sorted(keys); K = [(K[-2][0] - 1, K[-2][1]), (K[-1][0] - 1, K[-1][1])] + K + [(K[0][0] + 1, K[0][1]), (K[1][0] + 1, K[1][1])]
    for i in range(1, len(K) - 2):
        if K[i][0] <= p <= K[i + 1][0]:
            (a, va), (b, vb), (c, vc), (d, vd) = K[i - 1:i + 3]; h = c - b; x = (p - b) / h; m0, m1 = (vc - va) / (c - a) * h, (vd - vb) / (d - b) * h
            return (2 * x ** 3 - 3 * x ** 2 + 1) * vb + (x ** 3 - 2 * x ** 2 + x) * m0 + (-2 * x ** 3 + 3 * x ** 2) * vc + (x ** 3 - x ** 2) * m1
    return K[0][1]

D = math.radians
RUN = dict(th=[(0, 38), (.09, 24), (.2, -4), (.34, -34), (.45, -24), (.57, 10), (.7, 56), (.82, 72), (.92, 58)],
           kn=[(0, 16), (.09, 40), (.2, 32), (.34, 10), (.45, 62), (.57, 118), (.7, 112), (.82, 74), (.92, 30)],
           ft=[(0, -12), (.09, 0), (.2, 6), (.34, 52), (.45, 80), (.57, 70), (.7, 35), (.82, 10), (.92, -14)], stance=.34)
WALK = dict(th=[(0, 25), (.12, 19), (.3, 0), (.5, -21), (.6, -17), (.74, 14), (.87, 29)],
            kn=[(0, 4), (.12, 17), (.3, 5), (.5, 9), (.6, 40), (.74, 62), (.87, 26)],
            ft=[(0, -20), (.1, 0), (.36, 0), (.5, 28), (.6, 48), (.74, 14), (.87, -14)], stance=.6)

def _drop(b, a, k, ft, fs):
    """How far below the hip the sole reaches."""
    return b["th"] * math.cos(a) + b["sh"] * math.cos(a - k) + fs * max(.38 * math.cos(ft), .38 * math.cos(ft) + .72 * math.sin(ft))

def fsize(who): return .86 if who == "luanda" else .72

def _legs(G, p): return [tuple(D(cyc(G[c], p + o)) for c in ("th", "kn", "ft")) for o in (0, .5)]

def speed(who, gait, amp=1.0):
    """Ground covered per cycle, in u, so planted feet do not slide."""
    b = BUILD[who]; G = RUN if gait == "run" else WALK; e = G["stance"] - .1 if gait == "walk" else G["stance"] - .02
    def X(p): a, k, _ = _legs(G, p)[0]; a *= amp; return b["th"] * math.sin(a) + b["sh"] * math.sin(a - k)
    return (X(.04) - X(e)) / (e - .04)

def run(who, p, arms=True):
    """Run at phase p (cycles): landing, squash, drive, push-off, then a real moment in the air."""
    b = BUILD[who]; L = _legs(RUN, p); q = (p % .5); st = RUN["stance"]; fs = fsize(who)
    def h(pp): l = _legs(RUN, pp)[0]; return _drop(b, *l, fs)
    if q < st: H = h(q)
    else: k = (q - st) / (.5 - st); H = h(st) * (1 - k) + h(0) * k + 1.05 * k * (1 - k)
    s = math.cos(2 * math.pi * (p - .06)); r = dict(legs=L, height=H, lean=.27 + .05 * math.sin(4 * math.pi * p), bend=.1 + .05 * math.cos(4 * math.pi * p + .6), neck=-.16, bob=.05 * math.sin(4 * math.pi * p + 2.2))
    if arms: r["arms"] = [(D(-10 - 52 * s), D(88 - 14 * s)), (D(-10 + 52 * s), D(88 + 14 * s))]
    return r

def walk(who, p, amp=1.0, arms=True):
    b = BUILD[who]; fs = fsize(who); L = [(a * amp, k, f * amp) for a, k, f in _legs(WALK, p)]
    H = max(_drop(b, *l, fs) for l in L); s = math.cos(2 * math.pi * p)
    r = dict(legs=L, height=H, lean=.05 + .02 * math.sin(4 * math.pi * p), bend=.03, bob=.03 * math.sin(4 * math.pi * p + 2.4))
    if arms: r["arms"] = [(D(-3 - 25 * s * amp), D(20 - 10 * s)), (D(-3 + 25 * s * amp), D(20 + 10 * s))]
    return r

def mix(a, b, k):
    """Blend two poses (numbers, tuples, dicts)."""
    if isinstance(a, dict): return {q: mix(a.get(q, b.get(q)), b.get(q, a.get(q)), k) for q in {**a, **b}}
    if isinstance(a, (tuple, list)) and not isinstance(a[0], str): return type(a)(mix(x, y, k) for x, y in zip(a, b))
    if isinstance(a, tuple): return (a[0],) + tuple(mix(x, y, k) for x, y in zip(a[1:], b[1:]))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool): return a + (b - a) * k
    return b if k > .5 else a

def act_ease(x):
    """0..1 with a small wind-up before the move and a settle after it: anticipation and overshoot."""
    if x <= 0: return 0.0
    if x >= 1.9: return 1.0
    if x < .22: return -.09 * math.sin(math.pi * x / .22)
    k = (x - .22) / .55
    return k * k * (3 - 2 * k) if k < 1 else 1 + .1 * math.sin((x - .77) * 8.5) * math.exp(-(x - .77) * 5)

def poses(t, keys):
    """Pose-to-pose acting. keys = [(start, duration, pose), ...]; each pose is hit with anticipation and settled into."""
    cur = keys[0][2]
    for t0, dur, ps in keys[1:]:
        if t > t0: cur = mix(cur, ps, act_ease((t - t0) / dur))
    return cur


# ================================================================== parts
def head_side(svg, who, base, u, ang, e, light=-1, seed=0, flip=False, crown=True, stone=0.0, wind=0.0, t=0.0, scar=True, collars=True, mane=True):
    """Profile head. base = where the neck enters the skull; ang tips the head forward. flip looks back over the shoulder."""
    c, s = math.cos(ang), math.sin(ang); f = -1 if flip else 1; L = light * f; fc = FACE[who]; k = max(.42, min(1.35, (u / 380.0) ** .6)); lw = 5.0 * k * 1.12
    def T(q): return np.array([(base[0] + ((x + .22) * f * c - (y - .62) * s) * u, base[1] + ((x + .22) * f * s + (y - .62) * c) * u) for x, y in q])
    jaw = e["open"] * .3; o = np.array([-.18, .12]); cj, sj = math.cos(jaw), math.sin(jaw)
    def J(q): return [(o[0] + (x - o[0]) * cj - (y - o[1]) * sj, o[1] + (x - o[0]) * sj + (y - o[1]) * cj) for x, y in q]
    sm = e["smile"]; lip, ch, no, dr, br = fc["lip"], fc["chin"], fc["nose"], fc["drop"], fc["brow"]
    mc = (.5 - .05 * max(0, sm), .54 - .09 * sm)                    # mouth corner
    up = [(-.02, -1.0), (.3, -.93), (.52 + fc["fore"], -.74), (.6 + fc["fore"], -.52), (.64 + br, -.34), (.59, -.2), (.68 + no * .5, -.02), (.82 + no, .13 + dr), (.885 + no, .22 + dr), (.83 + no, .3 + dr), (.67, .325), (.67, .39), (.728 + lip, .455), (.722 + lip, .515)]
    lo = J([(.712 + lip, .54), (.706 + lip, .6), (.638, .665), (.685 + ch, .79), (.66 + ch, .9), (.52 + ch, .985), (.25, .93), (-.06, .74), (-.2, .5)])
    back = [(-.24, .2), (-.5, .42), (-.7, .2), (-.86, -.12), (-.88, -.48), (-.68, -.82), (-.38, -.98)]
    drag = -wind * .3 + wind * .1 * math.sin(t * 17); aft = lambda q, a: [(x - a * .3, y) for x, y in q]
    # -- behind the face
    if who == "warrior" and mane:
        M = [(-.05, -1.42), (.28, -1.28), (.34, -.98), (.1, -.7), (-.05, -.2), (-.1, .35), (.0, .82), (-.2, 1.12), (-.6, 1.0), (-.98, .55), (-1.16, -.1), (-1.08, -.75), (-.7, -1.25)]
        M = [(x - .16 * wind * (.5 + abs(y)) + .03 * wind * math.sin(t * 15 + y * 3), y) for x, y in M]; P = barbed_edge(cr(T(M), closed=True), seed + 5, amp=.1 * u, every=2); d = pathd(P); svg.add('<path d="%s" fill="%s"/>' % (d, GOLD)); cid = svg.clip(d); I = []
        I.append(fillp(cr(T([(-.3, 1.4), (-.5, .5), (-.75, -.1), (-.6, -1.0), (-.4, -1.6), (-1.6, -1.6), (-1.6, 1.4)] if L > 0 else [(-.15, 1.3), (-.35, .5), (-.4, -.2), (-.2, -.9), (.0, -1.5), (.8, -1.5), (.8, 1.4)]), closed=True), GOLD_D, .85)); rng = np.random.default_rng(seed + 6)
        for i in range(46): a = rng.uniform(1.2, 5.2); r0, r1 = rng.uniform(.55, .8), rng.uniform(.9, 1.2); I.append(fine(T([(-.32 + r0 * math.cos(a) * .8, -.15 + r0 * math.sin(a)), (-.36 + r1 * math.cos(a) * .85 - .1 * wind, -.15 + r1 * math.sin(a) * 1.1)]), w=lw * .5, seed=seed + 20 + i, op=.75))
        svg.clipped(cid, I); svg.add(ink(np.vstack([P, P[:1]]), w=lw * .7, seed=seed + 7, wob=.3, taper=.02))
    if who == "luanda" and crown:
        for i, (x, a, l, dark) in enumerate([(-.55, -.62, 1.25, False), (-.42, -.42, 1.5, True), (-.3, -.25, 1.62, False), (-.16, -.08, 1.55, True), (-.02, .06, 1.35, False)]):
            a = a - wind * .55 + .05 * math.sin(t * 9 - i * .7) * (.3 + wind); feather(svg, *T([(x, -1.02), (x + math.sin(a) * l, -1.02 - math.cos(a) * l)]), .17 * u, seed + 30 + i, k=k, dark=dark)
    # -- skull and face
    P = np.vstack([cr(T(up)), cr(T([up[-1], (mc[0] + .12, mc[1] - .01), mc]))[1:], cr(T([mc, (lo[0][0] - .16, lo[0][1] - .005), lo[0]]))[1:], cr(T(lo))[1:], cr(T([lo[-1]] + back + [up[0]]))[1:]]) if jaw > .015 else np.vstack([cr(T(up + lo)), cr(T([lo[-1]] + back + [up[0]]))[1:]])
    if jaw > .015:                                                  # inside of the mouth
        M = T([up[-1], (.6, .5), mc, (.6, .62), lo[0]]); svg.add(fillp(T([(.71 + lip, .5), mc, (lo[1][0], lo[1][1]), (lo[0][0] + .0, lo[0][1])]), MOUTH), fillp(T([(.7 + lip, .5), (.56, .515), (.57, .56), (.69 + lip, .56)]), CREAM))
        if e["open"] > .5: svg.add(fillp(cr(T(J([(.68, .56), (.56, .55), (.54, .6), (.68, .62)])), closed=True), TONGUE))
    svg.add(fillp(P, SKIN)); cid = svg.clip(pathd(P)); I = []
    if L > 0: sh = [(-1.2, -1.2), (-.35, -1.1), (-.3, -.6), (-.12, -.25), (-.2, .1), (.02, .4), (.2, .62), (.42, .86), (.5, 1.2), (-1.2, 1.2)]
    else: sh = [(.36, -1.1), (.42, -.7), (.5, -.4), (.4, -.18), (.55, .02), (.62, .2), (.5, .32), (.42, .5), (.52, .7), (.44, .9), (.3, 1.2), (1.3, 1.2), (1.3, -1.1)]
    I.append(fillp(cr(T(sh), closed=True), SKIN_D, .93))
    if L < 0: I.append(fillp(cr(T([(.66, -.0), (.8 + no, .14 + dr), (.76 + no, .18 + dr), (.63, .06)]), closed=True), SKIN, .55))
    I += [fillp(cr(T([(.24, -.3), (.6, -.3), (.58, -.12), (.44, .02), (.26, -.04)]), closed=True), SKIN_D, .5),          # eye socket
          fillp(cr(T([(.42, .06), (.24, .12), (.1, .08), (.26, .0)]) if L > 0 else T([(.16, .08), (.0, .16), (-.08, .1), (.06, .03)]), closed=True), SKIN_L, .55),
          fillp(cr(T(J([(.28, .8), (.6, .92), (.4, 1.1), (-.1, .9), (-.15, .6)])), closed=True), SKIN_D, .75)]
    if stone:
        rng = np.random.default_rng(seed + 300)
        for i in range(int(16 * stone)): x0, y0 = rng.uniform(-.6, .6), rng.uniform(-.7, .8); I.append(fine(T([(x0, y0), (x0 + rng.uniform(-.1, .1), y0 + rng.uniform(.06, .17))]), w=lw * .4, seed=seed + 310 + i, op=.6 * stone))
    svg.clipped(cid, I)
    svg.add(ink(cr(T(up)), w=lw, seed=seed + 1, taper=.08), ink(cr(T(lo)), w=lw * 1.15, seed=seed + 2, taper=.12))
    # -- lips, nose wing, folds
    svg.add(fillp(cr(T([(.665, .425), (.728 + lip, .457), (.724 + lip, .52), (.62, mc[1] - .015), mc, (.59, .485)]), closed=True), LIP_U), fillp(cr(T(J([(.712 + lip, .54), (.706 + lip, .597), (.64, .635), (.56, .59)]) + [mc]), closed=True), LIP_L))
    svg.add(ink(T([(.728 + lip, .52), (.62, mc[1] - .012), mc, (mc[0] - .05, mc[1] - .05 * sm)]), w=lw * .8, seed=seed + 3, taper=.2))
    fl = e["flare"] * .025
    svg.add(ink(T([(.69, .13 + dr), (.6, .2 + dr), (.61, .3 + dr * .6), (.7 + fl, .315 + dr * .5)]), w=lw * .75, seed=seed + 4, taper=.3), fillp(ellipse_pts(*T([(.765 + no * .6, .295 + dr * .8)])[0], .045 * u, .022 * u, 9, rot=ang), INK))
    svg.add(fine(T([(.52, .26), (.43, .38), (.41, .5)]), w=lw * .6, seed=seed + 8), fine(T([(.2, .02), (.3, .16), (.28, .34)]), w=lw * .55, seed=seed + 9, op=.6))
    if e["sneer"] > .15: svg.add(fine(T([(.63, .02), (.55, .1)]), w=lw * .55, seed=seed + 10))
    # -- eye
    lid, low = e["lid"], e["low"]; ex_, ey = .43, -.13; hy = .15; top = -hy * (1.02 - .98 * min(1, max(-.1, lid))); bot = hy * .52 * (1 - low * .75); W = [(ex_ - .19, ey + .035), (ex_ - .04, ey + top * .95), (ex_ + .095, ey + top * .75 - .01), (ex_ + .13, ey + .01), (ex_ + .09, ey + bot * .9), (ex_ - .06, ey + bot)]
    if lid < .93:
        E = cr(T(W), closed=True); svg.add(fillp(E, LILAC)); ec = svg.clip(pathd(E)); lx = e["look"][0] * (.5 if not flip else .5); q = T([(ex_ + .055 + .05 * lx, ey - .012 + e["look"][1] * .06)])[0]
        svg.clipped(ec, [fillp(ellipse_pts(q[0], q[1], .062 * u, .095 * u, 14, rot=ang), IRIS), fillp(ellipse_pts(q[0] + f * .008 * u, q[1], .033 * u, .055 * u, 12, rot=ang), INK), fillp(T([(ex_ - .25, ey - .3), (ex_ + .2, ey - .3), (ex_ + .16, ey + top + .055), (ex_ - .2, ey + top + .07)]), SKIN_D, .55)])
        svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff"/>' % (q[0] + f * .015 * u, q[1] - .035 * u, .017 * u))
        svg.add(ink(T([W[0], W[1], W[2], (ex_ + .15, ey - .015)]), w=lw * 1.35, seed=seed + 11, taper=.25), fine(T([W[0], W[5], W[4]]), w=lw * .7, seed=seed + 12, color=INK))
    else: svg.add(ink(T([(ex_ - .19, ey + .02), (ex_ - .02, ey + .075), (ex_ + .13, ey + .03)]), w=lw * 1.4, seed=seed + 11, taper=.25))
    if who == "bride":
        for j in range(3): svg.add(ink(T([(ex_ + .1 - j * .05, ey + top * .8 + lid * .05), (ex_ + .19 - j * .05, ey + top * .8 - .07 + lid * .09)]), w=lw * .55, seed=seed + 13 + j, taper=.6))
    svg.add(fine(T([(ex_ - .15, ey + top * .5 - .07), (ex_ + .02, ey + top - .06), (ex_ + .14, ey + top * .7 - .035)]), w=lw * .55, seed=seed + 16), fine(T([(ex_ - .14, ey + .13), (ex_ + .03, ey + .15)]), w=lw * .5, seed=seed + 17, op=.6))
    kn, by = e["knit"], -.36 - e["brow"]; th = .075 if who in ("luanda", "elder") else .05; Bc = CREAM if who == "elder" else HAIR
    Bp = [(.66 + br * .6, by + kn * 1.1 + .03), (.6 + br * .6, by - th * .5 + kn * .8), (.38, by - th - .03 + kn * .1), (.17, by - .01 - kn * .2), (.36, by + th * .15 + kn * .2), (.6, by + th * .7 + kn * 1.1)]; B = cr(T(Bp), closed=True); svg.add(fillp(B, Bc), ink(np.vstack([B, B[:1]]), w=lw * .45, seed=seed + 18, taper=.05))
    if kn > .03: svg.add(fine(T([(.5, by - .13), (.55, by - .22)]), w=lw * .6, seed=seed + 19), fine(T([(.3, -.62), (.52, -.6)]), w=lw * .5, seed=seed + 14))
    if who == "luanda" and scar and not flip: svg.add(ink(T([(.4, -.5), (.44, -.36), (.45, -.24)]), w=lw * .85, seed=seed + 45, color=RED_D))
    if who == "warrior":
        for j in (0, 1): svg.add(fillp(T([(.12, .1 + j * .09), (.47, .06 + j * .09), (.46, .11 + j * .09), (.13, .15 + j * .09)]), RED, .85 if mane else 0))
    if who == "elder":
        for j in range(3): svg.add(fine(T([(.22, -.1 + j * .06), (.1, -.16 + j * .1)]), w=lw * .5, seed=seed + 50 + j))
        for y0 in (-.55, -.63): svg.add(fine(T([(.1, y0 - .02), (.35, y0 - .03), (.55, y0 + .02)]), w=lw * .5, seed=seed + 54 + int(-y0 * 100)))
        svg.add(fine(T([(.3, .3), (.24, .55), (.32, .72)]), w=lw * .7, seed=seed + 57))
    # -- hair
    H = {"warrior": [(.42, -.84), (.46, -.98), (.1, -1.12), (-.4, -1.08), (-.78, -.84), (-.94, -.45), (-.88, -.1), (-.62, -.02), (-.34, -.2), (-.28, -.5), (.02, -.72), (.24, -.76)],
         "bride": [(.5, -.72), (.4, -.93), (.02, -1.08), (-.4, -1.05), (-.78, -.82), (-.94, -.45), (-.88, -.05), (-.66, .2), (-.42, .08), (-.34, -.25), (-.16, -.5), (.2, -.66)],
         "luanda": [(.5, -.7), (.42, -.95), (.02, -1.1), (-.4, -1.07), (-.78, -.84), (-.94, -.45), (-.88, -.02), (-.66, .22), (-.38, .12), (-.3, -.25), (-.12, -.5), (.2, -.64)],
         "elder": [(-.3, -.3), (-.5, -.55), (-.84, -.55), (-.92, -.3), (-.86, .0), (-.64, .22), (-.42, .1), (-.32, -.1)]}[who]
    G = cr(T(H), closed=True); svg.add(fillp(barbed_edge(G, seed + 60, amp=.016 * u), HAIR if who != "elder" else CREAM_D)); hc = svg.clip(pathd(G)); rng = np.random.default_rng(seed + 61); I = []
    for i in range(int(60 * k) + 14): x0, y0 = rng.uniform(-.9, .4), rng.uniform(-1.08, .15); I.append(ink(T([(x0, y0), (x0 - .06, y0 + .03)]), w=lw * .32, seed=seed + 62 + i, color=HAIR_L if who != "elder" else FINE, op=.8, wob=.1, taper=.5))
    I.append(fillp(cr(T([(-.1, -1.04), (.25, -.98), (.2, -.9), (-.12, -.95)]), closed=True), HAIR_L, .8 if who != "elder" else 0)); svg.clipped(hc, I)
    # -- ear
    er = T([(-.1, -.16), (-.25, -.2), (-.35, -.06), (-.3, .16), (-.18, .3), (-.1, .22), (-.12, .04)]); E = cr(er, closed=True); svg.add(fillp(E, SKIN), ink(np.vstack([E, E[:1]]), w=lw * .8, seed=seed + 70, taper=.05), ink(T([(-.13, -.08), (-.24, -.1), (-.27, .02), (-.2, .14)]), w=lw * .55, seed=seed + 71), fillp(cr(T([(-.15, .0), (-.21, .02), (-.18, .12), (-.13, .1)]), closed=True), SKIN_D))
    if who == "bride":                                              # stretched lobe and a hoop that swings behind the motion
        lb = T([(-.2, .27), (-.19, .4)]); sw = drag * 1.4 + .12 * math.sin(t * 8); hx, hy = lb[1] + np.array([math.sin(sw) * f * .14 * u, math.cos(sw) * .13 * u]); R_ = .13 * u
        svg.add(ink(lb, w=lw * 1.5, seed=seed + 72, color=SKIN_D), '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%.1f"/>' % (hx, hy, R_, INK, .055 * u + 2 * k), '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%.1f"/>' % (hx, hy, R_, RED, .04 * u), '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-dasharray="%.1f %.1f"/>' % (hx, hy, R_, COBALT_L, .04 * u, .06 * u, .1 * u))
        bd = cr(T([(.55, -.66), (.2, -.76), (-.3, -.74), (-.78, -.52)])); svg.add(ink(bd, w=.1 * u, seed=seed + 73, color=INK, taper=.02, wob=.1))
        for i in range(2, len(bd) - 1, max(2, int(.085 * u / 3))): svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (bd[i][0], bd[i][1], .036 * u, [GOLD, GOLD_L, RED, CREAM][i // max(2, int(.085 * u / 3)) % 4]))
    if who == "luanda":
        BD = J([(-.24, .1), (-.14, .12), (-.02, .4), (.14, .62), (.34, .69), (.5, .7), (.6, .7), (.72 + ch, .8), (.7 + ch, .95), (.54 + ch, 1.05), (.22, 1.0), (-.1, .8), (-.24, .5)]); Q = barbed_edge(cr(T(BD), closed=True), seed + 80, amp=.02 * u); svg.add(fillp(Q, HAIR)); qc = svg.clip(pathd(Q)); rng = np.random.default_rng(seed + 81)
        svg.clipped(qc, [ink(T([(x0, y0), (x0 + .02, y0 + .06)]), w=lw * .35, seed=seed + 82 + i, color=HAIR_L, op=.85, wob=.1, taper=.5) for i, (x0, y0) in enumerate(zip(rng.uniform(-.2, .75, int(70 * k) + 10), rng.uniform(.15, 1.0, int(70 * k) + 10)))])
        svg.add(fillp(barbed_edge(cr(T([(.7, .35), (.715 + lip, .435), (.6, .46), (.46, .53 - .04 * sm), (.5, .43)]), closed=True), seed + 83, amp=.014 * u), HAIR))
        BB = cr(T([(.6, -.62), (.2, -.72), (-.3, -.7), (-.86, -.44), (-.92, -.62), (-.4, -.9), (.15, -.93), (.56, -.8)]), closed=True); svg.add(fillp(BB, RED)); q = svg.clip(pathd(BB)); svg.clipped(q, [fillp(T([(-1.2, -1.2), (-.2, -1.2), (-.3, .0), (-1.2, 0)] if L > 0 else [(.2, -1.2), (1, -1.2), (1, 0), (.3, 0)]), RED_D, .85)]); svg.add(ink(np.vstack([BB, BB[:1]]), w=lw * .75, seed=seed + 84, taper=.02))
        for j in range(8): x0 = .46 - j * .17; q = T([(x0, -.78 + .16 * max(0, -x0 - .1) ** 1.3)])[0]; cowrie(svg, q[0], q[1], .052 * u, math.pi / 2 + ang, seed + 90 + j, k=k)
    if who == "elder":
        CP = cr(T([(.56, -.62), (.52, -.9), (.3, -1.14), (-.2, -1.24), (-.66, -1.12), (-.92, -.8), (-.94, -.46), (-.3, -.6), (.2, -.64)]), closed=True); svg.add(fillp(CP, CREAM)); q = svg.clip(pathd(CP)); svg.clipped(q, [fillp(cr(T([(-.1, -1.15), (.12, -1.1), (.1, -.86), (-.16, -.84)]), closed=True), RED_D), fillp(cr(T([(-.62, -.95), (-.45, -.9), (-.5, -.7), (-.7, -.72)]), closed=True), RED_D), fillp(T([(-1.2, -1.4), (-.35, -1.4), (-.5, -.3), (-1.2, -.3)] if L > 0 else [(.2, -1.4), (1, -1.4), (1, -.3), (.32, -.3)]), CREAM_D, .85)]); svg.add(ink(np.vstack([CP, CP[:1]]), w=lw * .85, seed=seed + 85, taper=.02))
        GT = J([(.52, .72), (.66 + ch, .76), (.76 + ch, .95), (.72, 1.28), (.6, 1.42), (.5, 1.2), (.42, .95)]); GT = [(x + drag * .4 * max(0, y - .8), y) for x, y in GT]; Q = barbed_edge(cr(T(GT), closed=True), seed + 86, amp=.03 * u); svg.add(fillp(Q, CREAM), ink(np.vstack([Q, Q[:1]]), w=lw * .6, seed=seed + 87, taper=.02))
    svg.add(ink(cr(T(up[2:6])), w=lw, seed=seed + 1, taper=.2)) if who == "elder" else None
    return T


def side(svg, who, x, y, u, e="neutral", eo=None, legs=None, arms=None, feet=None, hands=None, pitch=(0, 0), height=None, hip=(0, 0), lean=0.0, bend=0.0, neck=0.0, bob=0.0,
         facing=1, light=-1, look_back=False, kinds=("fist", "fist"), hand_ang=(None, None), items=None, wind=0.0, t=0.0, seed=0, stone=0.0, crown=True, collars=True, cloth_c=None, elbow=(1, 1), hike=0.0):
    """Full figure in profile. (x, y) = ground under the hips. Pose with joint angles (legs, arms) or with targets:
    feet relative to (x, y) in u; hands relative to their shoulder in u, or ("abs", px, py) in set coordinates."""
    if facing < 0: svg.add('<g transform="translate(%.1f 0) scale(-1 1)">' % (2 * x)); light = -light
    b = BUILD[who]; fm = FORM[who]; lw = max(2.6, 5.0 * min(1.25, (u / 110.0) ** .55)); fs = fsize(who); items = items or {}; tl = b["torso"]; bend = bend + fm["bend"]
    if height is None: height = b["th"] + b["sh"] + .38 * fs - .1
    H = np.array([x + hip[0] * u, y - (height - hip[1]) * u])
    # spine: integrate a curving direction from pelvis to neck
    N_ = 28; pts, th = [H], []
    for i in range(N_ + 1):
        a = lean + bend * (i / N_) ** 1.3; th.append(a)
        if i < N_: pts.append(pts[-1] + np.array([math.sin(a), -math.cos(a)]) * tl * u / N_)
    pts = np.array(pts); th = np.array(th)
    def B(px, k):                                                   # torso space: px forward of the spine, k 0 pelvis .. 1 neck
        q = max(0, min(1, k)) * N_; i = min(N_ - 1, int(q)); p = pts[i] + (pts[i + 1] - pts[i]) * (q - i); a = th[i]
        if k < 0: p = p - np.array([math.sin(a), -math.cos(a)]) * k * -tl * u
        if k > 1: p = p + np.array([math.sin(a), -math.cos(a)]) * (k - 1) * tl * u
        return p + np.array([math.cos(a), math.sin(a)]) * px * u
    # ---- solve limbs
    Lg = []
    for i in (0, 1):
        h = H + np.array([(-.06, .1)[i], .02]) * u
        if feet: tg = np.array([x + feet[i][0] * u, y + feet[i][1] * u - .38 * fs * u]); k, an = ik(h, tg, b["th"] * u, b["sh"] * u, -1); pt = pitch[i]
        else: a, kn, pt = legs[i] if legs else ((.05, .05, 0), (-.05, .05, 0))[i]; k = h + np.array([math.sin(a), math.cos(a)]) * b["th"] * u; an = k + np.array([math.sin(a - kn), math.cos(a - kn)]) * b["sh"] * u
        Lg.append((h, k, an, pt))
    Am = []
    for i in (0, 1):
        s0 = B((-.12, .2)[i] * (1.5 if who == "luanda" else 1), .86)
        if hands and hands[i] is not None:
            q = hands[i]; tg = np.array(q[1:], float) if q[0] == "abs" else s0 + np.array(q) * u
            if q[0] == "abs" and facing < 0: tg[0] = 2 * x - tg[0]
            el, w = ik(s0, tg, b["ua"] * u, b["fa"] * u, elbow[i])
        else: a, f_ = arms[i] if arms else ((-.08, .25), (.1, .25))[i]; a += th[-6] * .35; el = s0 + np.array([math.sin(a), math.cos(a)]) * b["ua"] * u; w = el + np.array([math.sin(a + f_), math.cos(a + f_)]) * b["fa"] * u
        Am.append((s0, el, w))
    LW, AW = b["lw"] * u, b["aw"] * u
    def leg(i):
        h, k, an, pt = Lg[i]; dim = .38 if i else 0; foot(svg, an, pt, fs * u, 1, lw * .95, seed + 20 + i * 5, dim)
        C = contour(svg, (h, k, an), np.array([.6, .7, .64, .5, .42, .36, .3, .25, .25]) * LW, np.array([.78, .66, .52, .44, .4, .6, .5, .3, .25]) * LW, SKIN, SKIN_D, lw, seed + 10 + i * 5, light, SKIN_L, dim, bump=.07 * LW)
        if who in ("luanda", "warrior"): bangles(svg, C, .9, LW * .56, [CREAM, CREAM] if who == "luanda" else [RED, CREAM], lw, seed + 25 + i)
    def arm(i):
        s0, el, w = Am[i]; dim = .34 if i else 0; a = math.atan2(*(w - el)[::-1]) if hand_ang[i] is None else hand_ang[i]
        C = contour(svg, (s0 - (el - s0) * .1, el, w), np.array([.52, .66, .6, .48, .42, .5, .42, .3, .26]) * AW, np.array([.6, .7, .56, .46, .46, .5, .38, .28, .26]) * AW, SKIN, SKIN_D, lw, seed + 40 + i * 5, light, SKIN_L, dim, cap=1.0)
        if who == "luanda": bangles(svg, C, .26, AW * 1.12, [CREAM] * 3, lw, seed + 50 + i)
        if who == "bride": bangles(svg, C, .8, AW * .66, [RED, CREAM, COBALT, GOLD], lw, seed + 50 + i)
        if i in items: items[i](svg, w, a)
        small_hand(svg, w, a, u * (.9 if who == "luanda" else .72), kinds[i], side=-1, lw=lw * .85, seed=seed + 60 + i * 9, col=hexmix(SKIN, SKIN_D, dim), col_d=SKIN_D)
    def shadow(): return ([B(-.2, 1.2), B(-.12, .8), B(-.3, .5), B(-.1, .2), B(-.15, -.4), B(-4, -.4), B(-4, 1.2)] if light > 0 else [B(.1, 1.2), B(.2, .8), B(.02, .5), B(.16, .2), B(.1, -.4), B(4, -.4), B(4, 1.2)])
    arm(1); leg(1); leg(0)
    F = [B(v, k) for v, k in zip(fm["f"], _T)]; K = [B(-v, k) for v, k in zip(fm["b"], _T)]
    TP = cr(np.array([B(-.45 * fm["b"][0], -.12)] + K + F[::-1] + [B(.8 * fm["f"][0], -.1)]), closed=True); svg.add(fillp(TP, SKIN)); tc = svg.clip(pathd(TP)); svg.clipped(tc, [fillp(cr(np.array(shadow()), closed=True), SKIN_D, .93)])
    if who in ("luanda", "warrior"):
        cd = fm["f"][4]; svg.clipped(tc, [ink([B(cd * 1.02, .62), B(cd * .6, .56), B(cd * .1, .66)], w=lw * .8, seed=seed + 70, taper=.3), fine([B(-.1, .5), B(.12, .36), B(.1, .2)], w=lw * .6, seed=seed + 71)] + [fine([B(cd * .1 + .05 * j, .5 - .07 * j), B(cd * .42, .47 - .07 * j)], w=lw * .55, seed=seed + 72 + j, op=.6) for j in range(3)] + [fine([B(-fm["b"][4] * .7, .8), B(-fm["b"][4] * .45, .6), B(-fm["b"][4] * .6, .45)], w=lw * .6, seed=seed + 76)])
        if stone:
            rng = np.random.default_rng(seed + 79)
            for q in range(int(6 * stone)): svg.clipped(tc, crack(*B(rng.uniform(-.6, .7), rng.uniform(.2, .9)), seed + 80 + q, length=.5 * u, ang=rng.uniform(40, 140), depth=1, w=lw * .45, color=FINE, op=.6))
    # ---- neck, then costume
    na = th[-1] * .55 + neck + bob; base = B(.02, 1.0) + np.array([math.sin(th[-1] * .75 + .22), -math.cos(th[-1] * .75 + .22)]) * fm["neck"] * u; E = ex(e, **(eo or {})); f_ = -1 if look_back else 1; nw = fm["nw"]
    ha = na * (f_ if look_back else 1)
    ca, sa = math.cos(ha), math.sin(ha); hp = lambda a, b_: base + np.array([a * ca - b_ * sa, a * sa + b_ * ca]) * u
    NP = cr(np.array([hp(-nw * 1.05, -.35), (hp(-nw, .1) + B(-nw * 1.15, 1.0)) / 2, B(-fm["b"][5] * .95, .93), B(fm["f"][5] * .8, .9), (hp(nw * .95, .12) + B(nw * .9, 1.0)) / 2, hp(nw * 1.15, -.1), hp(nw * .5, -.6)]), closed=True)
    svg.add(fillp(NP, SKIN)); nc = svg.clip(pathd(NP)); svg.clipped(nc, [fillp(np.array([hp(-.1, -.8), hp(1.2, -.8), hp(1.2, .22), hp(.2, .3), hp(-.2, .1)]), SKIN_D, .9), fillp(np.array([B(-.05, 1.6), B(-.12, .6), B(-3, .6), B(-3, 1.6)] if light > 0 else [B(.08, 1.6), B(.1, .6), B(3, .6), B(3, 1.6)]), SKIN_D, .9), fine([hp(-.12, -.1), B(.12, .96)], w=lw * .6, seed=seed + 88)])
    svg.add(ink([hp(-nw * 1.02, -.1), (hp(-nw, .1) + B(-nw * 1.15, 1.0)) / 2, B(-fm["b"][5] * .8, .95)], w=lw, seed=seed + 86, taper=.2), ink([hp(nw * 1.0, .0), (hp(nw * .95, .12) + B(nw * .9, 1.0)) / 2, B(fm["f"][5] * .6, .95)], w=lw * .9, seed=seed + 87, taper=.2))
    svg.add(ink(np.array(K[1:]), w=lw * (1.15 if light > 0 else .85), seed=seed + 82, taper=.1), ink(np.array(F[1:]), w=lw * (.85 if light > 0 else 1.15), seed=seed + 83, taper=.1))
    fl = lambda j, k=1.0: wind * k * np.array([-.55 - .22 * math.sin(t * 13 - j * 1.1), -.12 + .22 * math.sin(t * 15 - j * 1.3)]) * u      # cloth trails and ripples behind
    def cloth(P, col, col_d, sd, folds=(), hem=None):
        if cloth_c: col, col_d = cloth_c
        P = cr(np.array(P), closed=True); svg.add(fillp(P, col)); cd = svg.clip(pathd(P)); q = P[:, 1].max() + 9; a = [B(-.12, 1.1), B(-.3, .5), B(-.08, .1)] if light > 0 else [B(.12, 1.1), B(.04, .5), B(.22, .1)]; far = -9 if light > 0 else 9; bx = Lg[0][1][0] + (-.15 if light > 0 else .2) * u
        svg.clipped(cd, [fillp(np.array(list(cr(np.array(a + [(bx, (H[1] + q) / 2), (bx - .1 * u, q)]))) + [(a[0][0] + far * u, q), a[0] + np.array([far * u, 0])]), col_d, .93)] + [fine(g, w=lw * .75, seed=sd + 3 + i, op=.85) for i, g in enumerate(folds)] + ticks((P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), q), int(26 * min(1.4, u / 70)), sd + 20, ln=6 * u / 80, ang=82, spread=14, w=1.5, color=INK, op=.35))
        svg.add(ink(np.vstack([P, P[:1]]), w=lw, seed=sd, taper=.02))
        if hem is not None:
            hc = cr(np.array(hem)); svg.add(ink(hc, w=.13 * u, seed=sd + 30, color=RED, taper=.01, wob=.1))
            for g in range(2, len(hc) - 1, max(3, int(.12 * u / 3))): svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (hc[g][0], hc[g][1], .035 * u, CREAM))
    fr = 0 if Lg[0][1][0] > Lg[1][1][0] else 1; bk = 1 - fr                                    # which knee leads
    def on(i, a): h, k, an, _ = Lg[i]; return h + (k - h) * min(a, 1) + (an - k) * max(0, a - 1)
    out = np.array([1.0, 0]) * u
    if who == "luanda":
        hf, hb = on(fr, .82) + out * .52, on(bk, .74) - out * .55 + fl(0, .5); mid = (on(fr, .8) + on(bk, .8)) / 2 + np.array([0, .28 * u]) + fl(1, .3)
        cloth([B(-fm["b"][1] * 1.06, .2), B(0, .17), B(fm["f"][1] * 1.06, .2), B(fm["f"][0] * 1.12, 0), hf, mid, hb, B(-fm["b"][0] * 1.12, -.02)], HIDE, HIDE_D, seed + 90, folds=[[B(.2, .12), (hf + mid) / 2], [B(-.2, .12), mid], [B(-.5, .1), hb * .8 + mid * .2]])
        bl = cr(np.array([B(-fm["b"][1] * 1.08, .2), B(0, .165), B(fm["f"][1] * 1.08, .2)])); svg.add(ink(bl, w=.24 * u, seed=seed + 95, color=RED, taper=.01, wob=.1))
        for q in range(3, len(bl) - 2, max(4, len(bl) // 6)): cowrie(svg, bl[q][0], bl[q][1], .085 * u, 1.5, seed + 96 + q, k=lw / 5)
        S_ = cr(np.array([B(-.5, .98), B(-.05, 1.0), B(fm["f"][2] * 1.1, .24), B(fm["f"][2] * .4, .2)]), closed=True); svg.clipped(tc, [fillp(S_, RED), ink(np.vstack([S_, S_[:1]]), w=lw * .85, seed=seed + 97, taper=.02)])
        FL = [B(-.9, .72), B(-.75, .95), B(-.2, 1.04), B(.3, .96), B(.42, .74), B(.0, .52) + fl(2, .3), B(-.65, .46) + fl(3, .55)]; fleece(svg, cr(np.array(FL), closed=True), seed + 99, k=lw / 5, shade_poly=np.array([B(-.35, 1.3), B(-.4, .2), B(-3, .2), B(-3, 1.3)] if light > 0 else [B(.05, 1.3), B(.0, .2), B(3, .2), B(3, 1.3)]))
    elif who == "warrior":
        hf, hb = on(fr, .66) + out * .4, on(bk, .62) - out * .3 + fl(0, .95); mid = (on(fr, .72) + on(bk, .7)) / 2 + np.array([0, .3 * u]) + fl(1, .45)
        cloth([B(-.42, .97), B(.0, 1.0), B(.3, .82), B(.34, .5), B(fm["f"][1] * 1.1, .15), B(fm["f"][0] * 1.15, 0), hf, hf, mid, hb, hb, B(-fm["b"][0] * 1.12, .02) + fl(2, .12), B(-fm["b"][2] * 1.12, .35), B(-fm["b"][4] * 1.05, .75)], RED, RED_D, seed + 90, folds=[[B(-.2, .9), B(-.05, .3)], [B(-.1, .3), mid], [B(.15, .25), (hf + mid) / 2], [B(-.35, .2), hb * .8 + mid * .2]])
        kn_ = B(-.16, .97); svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (kn_[0], kn_[1], .17 * u, (cloth_c or (RED,))[0]), ink(ellipse_pts(kn_[0], kn_[1], .17 * u, .15 * u, 12), w=lw * .7, seed=seed + 98, closed=True))
        if wind > .3:                                               # loose end of the knot, snapping behind the shoulder
            for g_ in (0, 1): a = fl(1 + g_, .8 + .25 * g_); q = cr(np.array([kn_, kn_ + a * .5 + [0, -.05 * u], kn_ + a + [0, (.06 + .2 * g_) * u], kn_ + a * .5 + [0, .16 * u]]), closed=True); svg.add(fillp(q, (cloth_c or (RED, RED_D))[1 - g_]), ink(np.vstack([q, q[:1]]), w=lw * .6, seed=seed + 99 + g_, taper=.02))
    else:
        lo = (1.72 if who == "bride" else 1.62) - hike; w_ = .42 if who == "bride" else .55; hf = on(fr, lo) + out * w_; hb = on(bk, lo) - out * (w_ + .1) + fl(0, 1.1); hb[1] = min(hb[1], y - (.55 if hike == 0 else .9) * u); kf = on(fr, 1.0) + out * w_ * 1.05; mid = np.array([(hf[0] + hb[0]) / 2, max(hf[1], hb[1]) + .16 * u]); mid[1] = min(mid[1], y - .3 * u)
        bkn = on(bk, .9) - out * w_ + fl(1, .6); hem = [hb, mid, hf]; top = [B(-.36, .98), B(-.02, .97), B(fm["f"][5] * 1.08, .88)] if who == "bride" else [B(-.5, 1.02), B(0, 1.02), B(.4, .96)]
        cc = (DRESS, DRESS_D) if who == "bride" else (COBALT, COBALT_D)
        cloth(top + [B(fm["f"][4] * 1.07, .75), B(fm["f"][3] * 1.06, .55), B(fm["f"][2] * 1.08, .35), B(fm["f"][0] * 1.12, .02), kf, hf, mid, hb, bkn, B(-fm["b"][0] * 1.12, .02), B(-fm["b"][2] * 1.1, .35), B(-fm["b"][4] * 1.05, .75)], *cc, seed + 90, folds=[[B(.05, .3), mid], [B(.2, .2), (hf + mid) / 2], [B(-.3, .15), (hb + mid) / 2], [B(-.1, .6), B(.1, .42)]], hem=hem)
        if who == "bride": svg.add(ink([B(-fm["b"][2] * 1.1, .37), B(0, .34), B(fm["f"][2] * 1.1, .37)], w=.17 * u, seed=seed + 95, color=COBALT, taper=.01, wob=.1))
        else:
            for k_, cl in enumerate((RED, CREAM, RED)): svg.add(ink([B(-.42 + k_ * .13, .96), B(.25 + k_ * .13, .5), (hf * .55 + mid * .45) + np.array([(k_ - 1) * .13 * u, -.1 * u])], w=.07 * u, seed=seed + 96 + k_, color=cl, taper=.02, wob=.2))
    if who == "bride" and collars:
        for j, cl in enumerate((RED, CREAM, COBALT, GOLD, RED, CREAM)):
            g = j / 5.0; a = (hp(-nw * 1.12, .12) * (1 - g) + B(-.52, .95) * g); q = (hp(nw * 1.2, .3) * (1 - g) + B(.44, .93) * g); m_ = (a + q) / 2 + np.array([0, .1 * u]); svg.add(ink([a, m_, q], w=.115 * u + lw * .5, seed=seed + 110 + j, color=INK, taper=.02, wob=.1), ink([a, m_, q], w=.095 * u, seed=seed + 110 + j, color=cl, taper=.02, wob=.1))
    if who == "luanda":
        for j in range(6): g = j / 5; q = B(-.42 + .95 * g, .985 - .14 * math.sin(math.pi * g * .8)); cowrie(svg, q[0], q[1], .1 * u, math.pi / 2 - .6 + g, seed + 120 + j, k=lw / 5)
    head_side(svg, who, base, u, ha, E, light, seed + 1000, flip=look_back, crown=crown, stone=stone, wind=wind, t=t, collars=collars, mane=crown)
    arm(0)
    if facing < 0: svg.add("</g>")
    m = (lambda p: np.array([2 * x - p[0], p[1]])) if facing < 0 else (lambda p: p)
    return dict(head=m(base), hip=m(H), near=m(Am[0][2]), far=m(Am[1][2]))
