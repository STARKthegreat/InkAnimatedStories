"""Poses and movement for any member of the cast, written in the figure's own terms: out, up, forward."""
import math, json, os
import numpy as np
import mh
from mh import nrm, rot, euler, X, Y, Z, Pose
from draw import GROUND

def ease(x, a=0., b=1.): x = np.clip((x - a) / (b - a), 0, 1); return float(x * x * (3 - 2 * x))
def pop(x, a=0., b=1., over=.12): u = float(np.clip((x - a) / (b - a), 0, 1)); return 1 - (1 - u) ** 3 * math.cos(u * math.pi * 1.4) * 1. if over else ease(x, a, b)
def lerp(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def spring(t, f=2.6, d=4.): return 0. if t < 0 else math.exp(-d * t) * math.sin(2 * math.pi * f * t)
def keys(t, *ks):
    """Eased track through (time, value) keys; values may be tuples."""
    if t <= ks[0][0]: return np.asarray(ks[0][1], float) + 0.
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t < b: return lerp(u, v, ease(t, a, b))
    return np.asarray(ks[-1][1], float) + 0.

class Act:
    """A figure at (x, z) facing `yaw` degrees (0 = +z). Lengths: arms in arm lengths, feet in world units."""
    def __init__(s, actor, x=0., z=0., yaw=0., lift=0., R=None):
        s.a, s.b = actor, actor.D["b"]; s.p = Pose(s.b); s.F = rot(Y, yaw) if R is None else R; s.k = 0.; s.o = np.array([x, lift, z], float); h = s.b.head
        s.La = np.linalg.norm(h["lowerarm01.L"] - h["upperarm01.L"]) + np.linalg.norm(h["wrist.L"] - h["lowerarm01.L"]); s.Lt = np.linalg.norm(h["lowerleg01.L"] - h["upperleg01.L"]); s.Ls = np.linalg.norm(h["foot.L"] - h["lowerleg01.L"]); s.ank = h["foot.L"][1]; s.fx = abs(h["foot.L"][0]) * .85; s.hipy = h["upperleg01.L"][1]
    def sink(s, k, off=0.):
        """Go down on the knees by k (0 standing, 1 kneeling): toes stay put, knees come forward. Call before torso and feet."""
        s.k = k; s.o = s.o + s.F @ np.array([0, 0, k * (s.Ls * .93 + 2.) + off]); return s
    def torso(s, side=0., drop=0., fwd=0., hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0)):
        F = s.F; s.p.torso(s.o + F @ np.array([side, 0, fwd]) - [0, drop + s.k * s.kdrop(), 0], F @ euler(*hips), F @ euler(*chest), F @ euler(*head)); s.sh = s.b.solve(s.p.G, s.p.root)[1]; return s
    def shoulder(s, S): return s.sh["upperarm01." + S]
    def L2W(s, S, v): return s.F @ (np.asarray(v, float) * [1 if S == "L" else -1, 1, 1])
    def hand(s, S, to, pole=(.6, -.4, -.6), f=(0, -1, .3), n=(1, 0, .2), curl=30, spread=3, thumb=(16, 8), w=None):
        """`to`: (out, up, forward) from the shoulder, or w= a world point for the wrist."""
        t = np.asarray(w, float) if w is not None else s.shoulder(S) + s.L2W(S, to) * s.La; s.p.arm(S, t, s.L2W(S, pole), s.p.hand_R(S, s.L2W(S, f), s.L2W(S, n))); c = curl if hasattr(curl, "__len__") else (curl, curl + 3, curl + 7, curl + 11); s.p.fingers(S, c, spread, thumb); return s
    def fist(s, S, to, pole=(.6, -.4, -.6), f=(0, -1, .3), n=(1, 0, .2), w=None): return s.hand(S, to, pole, f, n, (66, 70, 74, 78), 0, (42, 30), w)
    def grip(s, S, at, shaft, back, pole=(.7, -.5, -.5), flip=1, world=False, **k): c = np.asarray(at, float) if world else s.shoulder(S) + s.L2W(S, at) * s.La; d = np.asarray(shaft, float) if world else s.F @ np.asarray(shaft, float); s.p.grip(S, c, d, s.L2W(S, back), s.L2W(S, pole), flip=flip, **k); return c, nrm(d)
    def foot(s, S, out=0., fwd=0., yaw=10., lift=0., pitch=0., pole=None, w=None):
        if s.k > 0 and w is None: fwd = fwd * (1 - s.k) - s.k * (s.Ls * .93 + 2.); pitch = pitch + s.k * 82
        sx = 1 if S == "L" else -1; ball = GROUND + .25; R = s.F @ euler(pitch, sx * yaw, 0); fz = s.F @ euler(0, sx * yaw, 0); piv = np.array([0, ball - s.ank, 2.0 if pitch > 0 else -.35]); a = s.o * [1, 0, 1] + s.F @ np.array([sx * (s.fx + out), 0, fwd]) + [0, s.ank + s.o[1], 0]
        if abs(pitch) > .1: a = a + fz @ piv - R @ piv
        a[1] += lift; s.p.leg(S, a if w is None else np.asarray(w, float), s.L2W(S, pole or lerp((.22 + .02 * yaw, 0, 1), (.10 + .004 * yaw, -1, .5), min(1, s.k * 1.3))), R)
        if pitch > 0 and w is None:
            tb = mh.slerp(R.T @ fz, .92)
            for q in s.b.order:
                if q.startswith("toe") and q.endswith("-1." + S): s.p.G[q] = R @ tb
        return s
    def stand(s, wide=0., stag=0., yaw=12.): return s.foot("L", wide, stag, yaw).foot("R", wide, -stag, yaw)
    def kdrop(s): return s.hipy - (GROUND + s.Lt * .97 + .55)
    def done(s): return s.p.solve()

def walk(actor, dist, x=0., z0=0., yaw=0., step=None, heavy=1., drop=None, width=None, arms=True, clench=66, lean=0., head=(0, 0, 0), cadence=0.):
    """A walk, `dist` units along the heading. Feet are pinned to the ground while they carry weight."""
    s = Act(actor, x, z0, yaw); b = s.b; Lg = (s.Lt + s.Ls) / 8.95; step = step or 7.4 * Lg; drop = .85 * Lg if drop is None else drop; width = width or s.fx * .57; cyc = 2 * step; ph = dist / cyc + cadence; h = b.head; stance = .62; ank = s.ank; ball = GROUND + .25; F = s.F; o = s.o
    bob = .30 * heavy * Lg * math.cos(4 * math.pi * (ph - .10)); sway = .42 * heavy * math.sin(2 * math.pi * (ph + .16)); yw = 9 * math.sin(2 * math.pi * (ph - .02)); s.p.torso(o + F @ np.array([sway, -drop - bob * .5, dist]), F @ euler(4, -yw, 3.2 * math.sin(2 * math.pi * (ph + .16))), F @ euler(7 + lean + 1.5 * math.cos(4 * math.pi * ph), yw * 1.25, -2.6 * math.sin(2 * math.pi * (ph + .16))), F @ euler(2 + head[0] - 1.2 * math.cos(4 * math.pi * (ph - .06)), yw * .15 + head[1], head[2])); s.sh = b.solve(s.p.G, s.p.root)[1]
    for side, off in (("L", 0.), ("R", .5)):
        q = ph - cadence * 0 + off; k = math.floor(q); u = q - k; sx = 1 if side == "L" else -1; land = lambda k: (k - off - cadence) * cyc + step * .56
        if u < stance: z = land(k); c = u / stance; pitch = -18 * (1 - ease(c, 0, .16)) + 46 * ease(c, .62, 1) ** 1.3; lift = 0.
        else: c = (u - stance) / (1 - stance); e = ease(c) * .75 + c * .25; z = land(k) + cyc * e; pitch = 46 * (1 - ease(c, 0, .5)) - 18 * ease(c, .55, 1); lift = 1.05 * Lg * math.sin(math.pi * min(1, c * 1.05)) ** 1.2
        R = euler(pitch, sx * 9, 0); piv = np.array([0, ball - ank, 2.0]) if pitch > 0 else np.array([0, ball - ank, -.35]); fz = euler(0, sx * 9, 0); a = np.array([sx * width, ank, z]) + fz @ piv - R @ piv; a[1] += lift; s.p.leg(side, o + F @ a, F @ np.array([sx * .22, 0, 1.]), F @ R); tb = mh.slerp(R.T @ fz, .92) if pitch > 0 else np.eye(3)
        for q_ in b.order:
            if q_.startswith("toe") and q_.endswith("-1." + side): s.p.G[q_] = F @ R @ tb
        if arms is True or arms == side:
            sw = math.sin(2 * math.pi * (ph + off + .48)); s.hand(side, (.30, -.84 + .07 * abs(sw), .10 + .42 * sw), (.9, -.1, -1), (-.05, -1, .34 + .28 * sw), (1, .1, .25), clench, 0 if clench > 50 else 3, (42, 30) if clench > 50 else (18, 8))
    s.p.ph = ph; return s

def run(actor, dist, x=0., z0=0., yaw=0., step=13., lean=20., arms=True, head=(0, 0, 0), phase=0., bounce=1., width=None):
    """A sprint with a moment in the air. Feet grip while they push."""
    s = Act(actor, x, z0, yaw); b = s.b; Lg = (s.Lt + s.Ls) / 8.95; step = step * Lg; cyc = 2 * step; ph = dist / cyc + phase; ank = s.ank; ball = GROUND + .25; F = s.F; o = s.o; st = .26; width = width or s.fx * .42
    up = math.cos(4 * math.pi * (ph - st * .5)); hop = bounce * Lg * (.62 * (1 - up) * .5); yw = 17 * math.sin(2 * math.pi * (ph + .12)); s.p.torso(o + F @ np.array([.22 * math.sin(2 * math.pi * (ph + .1)), -1.45 * Lg + hop, dist]), F @ euler(lean * .55, -yw * .8, 4 * math.sin(2 * math.pi * (ph + .1))), F @ euler(lean + 3 * up, yw, -3 * math.sin(2 * math.pi * (ph + .1))), F @ euler(lean * .25 + head[0] - 3 * up, head[1], head[2])); s.sh = b.solve(s.p.G, s.p.root)[1]
    for side, off in (("L", 0.), ("R", .5)):
        q = ph + off; k = math.floor(q); u = q - k; sx = 1 if side == "L" else -1; land = (k - off - phase) * cyc + step * .20
        if u < st: c = u / st; z = land; pitch = 6 * (1 - c) + 58 * ease(c, .35, 1); lift = 0.
        else: c = (u - st) / (1 - st); e = c * c * (3 - 2 * c) * .55 + c * .45; z = land + cyc * e; pitch = 58 + 42 * math.sin(math.pi * min(1, c * 1.5)) if c < .5 else 100 * (1 - ease(c, .45, .95)) ; pitch = pitch * (1 - ease(c, .5, 1)) + 6 * ease(c, .5, 1); lift = Lg * (3.6 * math.sin(math.pi * min(1, c * 1.12)) ** 1.2 * (1 - .25 * c) + .9 * math.sin(math.pi * c))
        R = euler(pitch, sx * 5, 0); piv = np.array([0, ball - ank, 2.0]); fz = euler(0, sx * 5, 0); a = np.array([sx * width, ank, z]) + (fz @ piv - R @ piv) * (1 if u < st else max(0, 1 - 4 * c)); a[1] += max(lift, 0); s.p.leg(side, o + F @ a, F @ np.array([sx * .12, .1, 1.]), F @ R)
        if u < st:
            tb = mh.slerp(R.T @ fz, .92)
            for q_ in b.order:
                if q_.startswith("toe") and q_.endswith("-1." + side): s.p.G[q_] = F @ R @ tb
        if arms is True or arms == side:
            sw = math.sin(2 * math.pi * (ph + off + .60)); s.hand(side, (.12 - .12 * max(0, sw), -.42 + .34 * max(0, sw) - .06 * max(0, -sw), .10 + .50 * sw), (.55, -.35, -1), lerp((0, -.5, .8), (0, .35 + .5 * max(0, sw), 1), ease(sw, -.45, .45)), (1, 0, 0), 62, 0, (40, 28))
    s.p.ph = ph; return s

def dance(actor, x, z, yaw, t, seed=0, up=1., jump=.0):
    """On the spot: knees and shoulders on the beat, arms high."""
    s = Act(actor, x, z, yaw); r = np.random.default_rng(seed); w = 2 * math.pi * (t * 2.35 + r.random()); b = abs(math.sin(w / 2)); s.o[1] = 0; sw = math.sin(w / 2); s.torso(.45 * sw, .75 - .55 * b, 0, (0, 8 * sw, 4 * sw), (-4 + 5 * b, -8 * sw, -5 * sw), (-8 + 8 * b, 6 * sw, 6 * sw))
    for S, q in (("L", 0), ("R", 1.2)): h = math.sin(w + q); s.hand(S, (.42 + .10 * h, (.62 + .14 * h) * up - .55 * (1 - up), .30 + .1 * math.cos(w + q)), (1, -.2, -.2), (.1, 1, .1), (.3, .1, -1), 14 + 10 * h, 7)
    s.foot("L", .15, .2, 14, pitch=26 * max(0, sw)).foot("R", .15, -.2, 14, pitch=26 * max(0, -sw)); return s

_W = None
def say(T, amt=1.):
    """Mouth opening for the narrator's words at film time T, softened over a few frames so the jaw never flickers."""
    return sum(w * _say(T + d, amt) for d, w in ((-.10, .12), (-.067, .2), (-.033, .24), (0, .2), (.033, .14), (.067, .1)))
def _say(T, amt):
    global _W
    if _W is None: _W = [(w["s"], w["e"], w["w"]) for w in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio", "words.json")))]
    for a, b, w in _W:
        if a - .03 <= T <= b + .05:
            n = max(1, len([1 for i, c in enumerate(w.lower()) if c in "aeiouy" and (i == 0 or w.lower()[i - 1] not in "aeiouy")])); u = np.clip((T - a) / max(b - a, .08), 0, 1); return amt * (.25 + .75 * abs(math.sin(math.pi * u * n)))
    return 0.
