"""The shots. Times inside a shot are seconds since its cut."""
from inkedkit import *
from inkedkit import mh
from inkedkit.mh import euler
from sets import *
from things import *
from cast import WEAR

# ---------------------------------------------------------------- the camera never stands still
_Cam, _shot, NOW = Cam, shot, [0]
def Cam(pos, look, fov=35, roll=0, shift=(0, 0)): c = _Cam(pos, look, fov, roll, shift); c.arg = (np.asarray(pos, float), np.asarray(look, float), fov, roll, shift); return c
def shot(n):
    def d(f):
        def g(t, c): NOW[0] = n; return f(t, c)
        return _shot(n)(g)
    return d
def track(u, v): return float(np.interp(u, [q[0] for q in v], [q[1] for q in v])) if isinstance(v[0], tuple) else lerp(v[0], v[1], .7 * u + .3 * ease(u)).item()
MOVES = {
    5: dict(hold=0.), 6: dict(az=(-46, 22), y=(-1.0, 1.5), z=(1.12, .80), roll=(-8, 5), hold=.35), 7: dict(az=(26, -20), z=(1.18, .94), x=(0, -.8)), 8: dict(x=(-2.4, .9), az=(-22, 16), z=[(0, .82), (.36, .94), (.44, 1.12), (1, 1.16)], hold=.2),
    9: dict(az=(-38, 14), el=(-8, 4), z=(1.22, .94), x=(-.4, -1.1)), 10: dict(az=(22, -20), y=(-2.4, .8), z=(1.08, .94), x=(-1.6, -.6)), 11: dict(az=(30, 8), z=(1.12, .90), x=(-1.2, -1.0), hold=.2), 12: dict(az=(-30, 26), z=(1.02, .90), x=(0, -1.6)), 13: dict(az=(-24, 16), z=[(0, 1.2), (.55, .94), (1, .80)]),
    14: dict(az=(26, -20), el=(-2, 5), z=(1.14, .90), x=(0, 1.8), hold=.2), 15: dict(az=(30, -26), z=(1.16, .94), x=(-1.5, 1.2)), 16: dict(az=(70, -26), z=(1.3, .92), roll=(8, -4)), 17: dict(az=(-34, 22), el=(16, -8), z=(1.35, .84)), 18: dict(az=(-20, 14), z=[(0, 1.2), (.3, .98), (1, .86)], hold=.3),
    19: dict(az=(-20, 12), z=[(0, 1.12), (.28, .96), (.36, 1.10), (1, .90)], hold=.35), 20: dict(az=(-34, 16), z=[(0, 1.12), (.46, 1.0), (.62, .74), (1, .66)], y=[(0, 0), (.46, 0), (.62, 1.6), (1, 2.0)], hold=.25), 21: dict(az=(-34, 26), z=(1.15, .90), y=(-2, 1.5), hold=.4), 22: dict(az=(12, -14), y=(-2, 13), z=(.84, 1.14), hold=.2),
    23: dict(az=(-32, 24), z=(1.12, .76), hold=.45), 24: dict(az=(30, -16), el=(14, -3), z=(1.25, .90)), 25: dict(y=(-4, 9), az=(7, -8), z=(1.0, 1.0), low=1.), 26: dict(az=(-34, 18), z=(1.0, 1.1)), 27: dict(az=(24, -16), z=(.98, 1.14)), 28: dict(y=(-6, 26), z=(.86, 1.35), ly=(3, -8)),
    29: dict(az=(-46, 30), el=(12, -2), z=(1.15, .74)), 30: dict(az=(-44, 26), y=(-1.5, .4), z=(1.05, .94)), 31: dict(az=(-30, 12), z=(1.25, .84)), 32: dict(az=(-4, 6), z=(.98, 1.14), ly=[(0, -11), (.28, -4), (.5, 2), (1, 3)], hold=.3),
    33: dict(az=(-44, 34), y=(-1.5, 1.5), z=(1.0, .82), hold=.2), 34: dict(az=(42, -36), y=(3, -1), z=(1.05, .82)), 35: dict(az=(-32, 20), y=(-3, 3), z=(.82, 1.06), hold=.2), 36: dict(az=(48, -14), el=(34, -2), z=(1.5, .84)), 37: dict(az=(-36, 14), el=(-14, 2), z=(1.25, .80)),
    38: dict(az=(-40, 24), y=(-1, 4), z=(1.15, .82), hold=.3), 39: dict(az=(-7, 0), y=(6, -.5), z=(1.30, 1.04), x=(0, -1.4), roll=(-6, 2)), 40: dict(az=(-28, 20), el=(8, -2), y=(0, .7), z=(1.2, .92))}
# shot: what the camera does on top of its framing (see moved)
def moved(cam, t):
    """The camera's own travel: az, el = degrees round the subject, z = times the distance, x = sideways, y = up, ly = the look point up, roll, fov = times the lens, hold = how shaky the hand is. (start, end) or [(when 0..1, value), ..]."""
    n = NOW[0]; m = MOVES.get(n)
    if m is None or not hasattr(cam, "arg"): return cam
    D = dur(n); u = float(np.clip(t / D, 0, 1)); g = lambda k, o: track(u, m[k]) if k in m else o; p, l, fov, roll, sh = cam.arg; r = p - l; r = rot(Y, g("az", 0.)) @ r; sd = nrm(np.cross(r, Y)); r = rot(sd, -g("el", 0.)) @ r * g("z", 1.); w = m.get("hold", .10); L_ = float(np.linalg.norm(r)) / 30.
    q = t + n * 3.7; hand = np.array([math.sin(q * 2.9) + .5 * math.sin(q * 6.1 + 1), math.sin(q * 3.7 + 2) + .5 * math.sin(q * 7.3), 0]) * w * L_; tr = -sd * g("x", 0.) + Y * g("y", 0.); l2 = l + tr + Y * g("ly", 0.); p2 = l + tr + r + hand; p2[1] = max(p2[1], G + m.get("low", .9)); return Cam(p2, l2, fov * g("fov", 1.), roll + g("roll", 0.) + w * 1.6 * math.sin(q * 2.3), sh)

def idle(t, s=0., amt=1.): return .10 * amt * math.sin(t * 2.6 + s), .08 * amt * math.sin(t * 2.6 + s)
def bump(t, a, w=.06): return math.exp(-((t - a) / w) ** 2)
def said(t, W): return max([0.] + [math.sin(math.pi * (t - a) / (b - a)) for a, b in W if a <= t < b])
class Who(Fig):
    def __init__(s, look, a, ex=None, t=0., extra=(), **k): a.done(); s.t = t; w = WEAR.get(look); super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=list(extra) + (w(a.p, t) if w else []), **k)
def scene(cam, bg, items, t, focus=26., blur=.8, **k):
    cam = moved(cam, t); return dict(cam=cam, bg=lambda c: bg.render(c, focus=focus, blur=blur, t=t), items=items, **k)
def chain_(*f):
    def g(im, cam):
        for q in f: im = q(im, cam) if q else im
        return im
    return g
SUN = (.45, .75, .55); SH = dict(blur=4, dark=.42, col="#4a2a30"); LOWSUN = dict(blur=5, dark=.46, col="#2a1f30"); MOON = dict(blur=5, dark=.5, col="#040a18"); STSH = dict(blur=5, dark=.50, col="#0c0812"); SOFT = dict(blur=8, dark=.30, col="#2a2834")
NG = (.56, .66, .94); DG = (1.02, .82, .74); MG = (1.05, .95, .86); SG_ = (.90, .72, .72); FG = (1.14, .74, .56); AG = (.84, .84, .88)          # night, dusk, morning, the storm, firelight, ash. (Colours are r, g, b.)
def jitter(t, T0, amp=.5): d = sum(math.exp(-(t - a) * 9) * (t >= a) for a in T0); return np.array([math.sin(t * 91) * d, math.cos(t * 77) * d, 0]) * amp
def warm(g, f): return tuple(np.array(g) + np.array([.30, .32, .36]) * f)
SG, SGB = "sango", "sangobare"

# ---------------------------------------------------------------- shared staging
def down(a, S, k=1.): return a.hand(S, (.25, -.84, .08), curl=26)
def hips(a, S): return a.hand(S, (.46, -.52, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44)
def tochest(a, S, up=-.34): return a.hand(S, (-.18, up, .42), (1, -.6, -.2), (-.8, .25, .3), (.2, -.2, 1), 14, 3)
def tomouth(a, S, o=0.): return a.hand(S, (0, 0, 0), (1, -.6, -.2), (-.55, .8, .1), (0, -.2, -1), 16, 3, w=a.sh["head"] + a.F @ V3((1 if S == "L" else -1) * 1.5, -.95 - o, 1.75))
def clasp(a): a.hand("L", (-.02, -.60, .40), (1, -.4, -.3), (-.85, -.25, .4), (.3, .3, .8), 24, 2); return a.hand("R", (.02, -.62, .44), (1, -.4, -.3), (-.85, -.25, .4), (.3, .3, .8), 24, 2)
def stander(look, x, z, yaw, t, s=0, arms="down", ex=None, head=(0, 0, 0), lean=0., crouch=0., extra=(), wide=.12, **k):
    a = Act(actor(look), x, z, yaw); br, dr = idle(t, s * 1.7); q = t * 2.1 + s * 1.9; a.torso(br, dr + crouch, .10 * math.sin(q * .7), (0, 0, 0), (lean + 2.0 * math.sin(q), 3.5 * math.sin(q * .8 + 1), 1.5 * math.sin(q * .6)), tuple(np.array(head, float) + [2.5 * math.sin(q * 1.3 + 2), 6 * math.sin(q * .9), 2 * math.sin(q)])); a.stand(wide, .1 + .1 * (s % 2))
    if callable(arms): extra = list(extra) + list(arms(a) or [])
    elif arms == "hips": hips(a, "L"); hips(a, "R")
    elif arms == "clasp": clasp(a)
    elif arms == "chest": tochest(a, "L"); down(a, "R")
    elif arms == "mouth": tomouth(a, "L"); down(a, "R")
    elif arms == "mouths": tomouth(a, "L"); tomouth(a, "R", .25)
    else: down(a, "L"); down(a, "R")
    return Who(look, a, dict(dict(lid=.27), **(ex or {})), t, extra=extra, sk=k.pop("sk", f"{look}{x:.0f}{z:.0f}"), **k)
def shock(o=.3, **k): return dict(dict(lid=.08, brow=.07, knit=-.4, open=o, round=.5, look=(0, -.45)), **k)
def spearman(a, S="R"):
    """A spear held upright beside him."""
    h, d = a.grip(S, (.46, -.26, .40), (.02, 1, 0), (1, .2, .1), pole=(1, -.6, -.4)); down(a, "L" if S == "R" else "R"); return spear(h - d * (h[1] - G - .1) / d[1], h + d * 9.)
def cutoff(ms, y=G + .02):
    """Hide what is below the ground (or the water): everything lower is pressed flat onto it."""
    o = []
    for m in ms: m2 = copy.copy(m); V = m.V.copy(); V[:, 1] = np.maximum(V[:, 1], y); m2.V = V; o.append(m2)
    return o
def sitter(look, x, z, yaw, seat=4.4, reach=0., apart=.7, br=0., dr=0., chest=(0, 0, 0), head=(0, 0, 0), fwd=0., side=0.):
    """Somebody sitting with both feet on the floor. seat: how high the seat is."""
    a = Act(actor(look), x, z, yaw); hy = G + seat + 1.15; a.torso(br + side, a.hipy - hy + dr, fwd, (0, 0, 0), chest, head)
    for S, sx in (("L", 1), ("R", -1)): a.foot(S, yaw=12, pole=(.12, .7, 1), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + apart), 0, a.Lt * (1.0 + reach)) + V3(0, a.ank, 0))
    return a
def onknees(a, S, y, dx=1.9, dz=3.5): sx = 1 if S == "L" else -1; return a.hand(S, (0, 0, 0), (1, -.4, -.5), (-.1 * sx, -.12, 1), (0, 1, .1), 22, 5, w=a.o * [1, 0, 1] + a.F @ V3(sx * dx, 0, dz) + V3(0, G + y + .45, 0))
def kneeler(look, x, z, yaw, t, low=3.4, lean=20., head=(26, 0, 0), arms=True):
    """Down on both knees, sitting back on the heels."""
    a = Act(actor(look), x, z, yaw); a.sink(1., -(a.Ls * .93 + 2.)); a.torso(.04 * math.sin(t * 2), low * .5, -low * .35, (0, 0, 0), (lean, 0, 0), head); a.foot("L", .3, 0, 6); a.foot("R", .3, 0, 8)
    if arms: [a.hand(S, (0, 0, 0), (1, -.2, -.6), (-.45, -.75, .5), (0, .5, 1), 26, 4, w=a.sh["upperarm01." + S] * [0, 1, 0] + a.o * [1, 0, 1] + a.F @ V3((1 if S == "L" else -1) * .95, -4.6, 2.9)) for S in "LR"]
    return a
def onground(look, x, z, yaw, br=0., lean=10., head=(0, 0, 0), side=0., out=.9, reach=.88, limp=0., turn=0.):
    """Sitting on the ground, legs loose in front, knees out."""
    a = Act(actor(look), x, z, yaw); k = a.Lt / 4.4; a.torso(br + side, a.hipy - (G + 1.45 * k) - br * .2, 0, (-8, 0, 0), (lean, turn, 0), head)
    for S, sx in (("L", 1), ("R", -1)): a.foot(S, yaw=38 + 8 * limp, pitch=-34, pole=(.9, 1, .2), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + out * k) + .5 * limp, 0, (a.Lt + a.Ls) * reach + .4 * limp * sx) + V3(0, G + .75 * k, 0))
    return a
def flat(a, S, dx, dz, curl=8, spread=9, f=None): sx = 1 if S == "L" else -1; return a.hand(S, (0, 0, 0), (1, -.1, -.6), f or (.25 * sx, -.18, 1), (0, 1, .12), curl, spread, w=a.o * [1, 0, 1] + a.F @ V3(sx * dx, 0, dz) + V3(0, G + .42, 0))
def crawl(look, d, x, z, yaw, t, head=(0, 0, 0), step=2.6, low=0.):
    """On the hands and knees, the legs dragged along."""
    a = Act(actor(look), x, z, yaw); a.o = a.o + a.F @ V3(0, 0, d); ph = d / (2 * step); sw = math.sin(2 * math.pi * ph); a.torso(.25 * sw, a.hipy - (G + a.Lt * .96 + .30 - low), 0, (62, 4 * sw, 5 * sw), (74, -5 * sw, 0), head)
    def cyc(u): u = u % 1; return (1 - 2 * u / .62, 0.) if u < .62 else (-1 + 2 * (u - .62) / .38, math.sin(math.pi * (u - .62) / .38))
    for S, sx, o in (("L", 1, 0.), ("R", -1, .5)):
        q, up = cyc(ph + o); sh = a.F.T @ (a.sh["upperarm01." + S] - a.o); a.hand(S, (0, 0, 0), (1, -.1, -.5), (.18 * sx, -.10 - .4 * up, 1), (0, 1, .10), 10 + 20 * up, 8, w=a.o * [1, 0, 1] + a.F @ V3(sh[0] * 1.08, 0, sh[2] + .35 + q * step * .5 * .9) + V3(0, G + .42 + .9 * up, 0)); hp = a.F.T @ (a.p.G and a.sh.get("upperleg01." + S, a.o) - a.o); q2, up2 = cyc(ph + .5 + o)
        a.foot(S, yaw=6, pitch=78, pole=(.05 * sx, -1, .35), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + .15), 0, -a.Ls * .96 + q2 * step * .40) + V3(0, G + .62 + .12 * up2, 0))
    return a



# ================================================================ A: the strike
ROOF = V3(0, G - 130 + 40, -300 + 34 * 1.25)                         # the front roof of the palace, seen from the hill
def hallfire(x, z, w, d, h, rise, base=G): return [(V3(x - w * .30, base + h + rise * .96, z), V3(x + w * .30, base + h + rise * .96, z), 1., 0.), (V3(x - w * .42, base + h + rise * .52, z + d * .33), V3(x + w * .42, base + h + rise * .52, z + d * .33), .82, .18), (V3(x - w * .52, base + h + rise * .10, z + d * .62), V3(x + w * .52, base + h + rise * .10, z + d * .62), .62, .42)]
FROMHILL = hallfire(0, -300 + 42.5, 85 + 17.5, 21, 18.7, 21, G - 130)
def onscreen(cam, p): return cam.proj(np.asarray(p, float)[None])[0]
# ---------------------------------------------------------------- 1 "This king called down lightning."
def orbit(at, az, y, d): return np.asarray(at, float) * [1, 0, 1] + V3(math.sin(math.radians(az)) * d, y, math.cos(math.radians(az)) * d)
def rising(t, seed=3, n=16, r=(4., 11.), sp=9., grade=(1, 1, 1)):
    """Small stones lifting off the rock round him."""
    g = np.random.default_rng(seed); o = []
    for i in range(n): u = g.random(6); an = u[0] * 6.283 + t * (.5 + u[1]); d = lerp(r[0], r[1], u[2]).item(); h = max(0., t - .25 * u[3]) * sp * (.35 + .9 * u[4]); o.append(ball(V3(math.sin(an) * d, G + .2 + h, math.cos(an) * d), .22 + .42 * u[5], "granite", (1.2, .8, 1.), rot(nrm(g.random(3) - .5), 200 * t * u[1] + 90 * u[3]), n=8))
    return Obj(o, at=V3(0, G, -2), grade=grade, shadow=False)
@shot(1)
def s1(t, c):
    D = dur(1); H1, H2 = .62, 1.86; up = pop(t, .22, .58); th = ease(t, 2.12, 2.46); f = max(.7 * flicker(t, (-.02,)), .8 * flicker(t, (H1,)), flicker(t, (H2, H2 + .22)), (.26 + .16 * math.sin(t * 47)) * (H1 < t < H2 + .5)); sk = .07 * math.sin(t * 57) * (H1 < t < H2 + .4)
    a = Act(actor(SG), 0, 0, 0); a.torso(.05 * math.sin(t * 3) + sk, 1.9 * (1 - min(1, up)) + .5 * th, -.5 * (1 - min(1, up)) + .8 * th, (0, 0, 0), (26 * (1 - up) - 14 * up * (1 - th) + 16 * th, 30 * (1 - up) - 10 * th, 0), (18 * (1 - up) - 22 * up * (1 - th), -8 * (1 - up), 0)); a.foot("L", .6, 1.3 + 1.6 * th, 14).foot("R", .6, -1.1, 28)
    h, d = a.grip("R", lerp(lerp((-.35, -.75, .55), (.20, 1.0, .10), up), (.30, -.16, 1.02), th), lerp(lerp((.6, .1, 1), (-.05, 1, .10), up), (-.02, .50, 1), th), lerp((1, .1, .3), (.2, .3, 1), th), pole=(1, -.4, -.4)); a.hand("L", lerp(lerp((.5, -.5, .5), (.90, .28, .15), up), (.72, -.30, -.42), th), (1, -.3, -.3), lerp((.6, .7, .2), (.6, -.5, -.6), th), (.1, .3, 1), 6, 15); tip = h + d * 3.6
    M = Who(SG, a, dict(lid=.22 - .12 * bump(t, H1 + .1, .2), knit=.85, open=.15 + .60 * bump(t, .55, .35) + .75 * ease(t, 1.7, 1.95), teeth=.4, brow=-.01, look=(0, .35 * up * (1 - th))), t, sk="s1", extra=charm(h + d * .3 - V3(0, 0, .5 * th), d, a.F @ X, 1.2), sdir=(.5, .4, .7), grade=warm(SG_, .75 * f))
    e = 1 - (1 - min(1, t / 2.3)) ** 2.2; pos = orbit((0, 0, 0), lerp(104, -14, e).item(), lerp(-6.9, -5.4, e).item(), lerp(33, 20.5, e).item() - 4.0 * th) + jitter(t, [H1, H2], .5); tgt = lerp(V3(0, 1.2, 0), V3(-.2, 5.6, 0), ease(t, .05, .7)) + V3(.0, -1.4 * th, 2 * th); q = t * 1.; cam = _Cam(pos + .10 * V3(math.sin(q * 9), math.sin(q * 11), 0), tgt, 58 - 3 * e, roll=16 * (1 - e) - 5 * th + 3 * math.sin(t * 5) * (H1 < t))
    def pre(im, cam): im = stormring(im, cam, t, min(1, f), 1, 78, (90, 300), (330, 460), 1.25, speed=5.); im = bolt(im, 960, -20, 1180, 5 + int(t * 7), .9 * flicker(t, (.0, .30, 1.25)), 6); im = bolt(im, 90, -20, 1240, 23, f if t >= H2 else 0, 15); return lightup(im, min(1, f), .5)
    def post(im, cam):
        q = onscreen(cam, tip)
        if t >= H1: a_ = max(.75 * (t < H2 + .30), flicker(t, (H1, H2))); im = bolt(im, int(q[0]) + int(170 * math.sin(int(t * 15) * 1.7)), -20, int(q[1]), 60 + int(t * 15), a_, 12 + 16 * flicker(t, (H1, H2)), int(q[0])); im = lampglow(im, cam, [tip], 4 + 3 * f, .55, "#cfe0ff"); im = embers(im, cam, tip - V3(0, 1, 0), t * 3, 26, 5, 5, 4, .05, .9)
        return white(lightup(rain(im, t, .5, .2), .30 * f), .75 * (H1 <= t < H1 + .05) + .6 * (H2 <= t < H2 + .067) + .8 * ease(t, D - .10, D))
    return scene(cam, crest("storm"), [M, rising(t, grade=warm(SG_, .6 * f))], t, 24, 1., light=(-.4, .8, -.5), shadow=STSH, pre=pre, post=post)

# ---------------------------------------------------------------- 2 "It hit his own home."
@shot(2)
def s2(t, c):
    D = dur(2); k = ease(t, 0, D); hit = .07; f = flicker(t, (hit, hit + .34)); a = Act(actor(SG), -2.6, 1.0, 172); dr = ease(t, .55, 1.2); a.torso(0, .15, 0, (0, 0, 0), (4 - 6 * bump(t, .2, .12), 0, 0), (6, -4, 0)); a.foot("L", .5, .6, 14).foot("R", .5, -.7, 20); h, d = a.grip("R", lerp((.10, .16, .98), (.24, -.22, .80), dr), lerp((0, .15, 1), (0, .2, 1), dr), (0, 1, 0), pole=(1, -.6, -.2)); a.hand("L", (.62, -.42 + .2 * bump(t, .2, .15), .2), (1, -.3, -.3), (.3, -.6, .5), (.1, .3, 1), 8, 14)
    M = Who(SG, a, dict(lid=.1), t, sk="s2", extra=charm(h + d * .3, d, Y, 1.2), sdir=(-.3, .3, -.7), grade=warm(SG_, .5 * f)); dv = ease(t, .30, D + .35); dv = .35 * dv + .65 * dv * dv; cam = _Cam(lerp(V3(5.5 - 3 * k, 14.5, 27 - 7 * k), V3(5, -34, -128), dv) + jitter(t, [hit], .8 + 2 * dv), lerp(V3(1.4, -13.5, -32), V3(1, -92, -262), min(1, 1.5 * dv)), 50 + 6 * dv, roll=7 - 5 * k - 10 * dv); am = .95 * ease(t, hit + .05, 1.7)
    def pre(im, cam): q = onscreen(cam, ROOF + V3(0, 6, 0)); im = bolt(im, 620, -20, int(q[1]), 41, max(f, .95 * (hit <= t < hit + .12)), 18, int(q[0])); im = burning(im, cam, FROMHILL, t, 20, am, .8, .6, 2.6, 34, tw=8.); return lightup(im, f, .6)
    return scene(cam, crest("storm"), [M], t, 34, .7, light=(.1, .8, .5), shadow=dict(STSH, dark=.5 * (1 - ease(t, .45, .70))), pre=pre, post=lambda im, cam: white(rain(im, t, .35, .2), .8 * (hit <= t < hit + .05) + .35 * (hit + .05 <= t < hit + .1)))

# ---------------------------------------------------------------- 3 "And he is the one who aimed it."
@shot(3)
def s3(t, c):
    D = dur(3); k = ease(t, 0, D); g = ease(t, .15, .60); lo = ease(t, 1.62, 2.2); f = .5 * flicker(t, (1.10,)); fl = 1 + .05 * math.sin(t * 19) + .04 * math.sin(t * 31); a = Act(actor(SG), 0, 0, -6); br = .06 * math.sin(t * 7) * g; a.torso(0, .1 + br, 0, (0, 0, 0), (3, -4, 0), (3 + 3 * g, 3, -2 * g)); a.stand(.3, .2); h, d = a.grip("R", lerp((-.42, -.30, .93), (-.30, -.58, .70), lo), lerp((-.10, .75, .8), (-.1, .9, .6), lo), (.2, 1, 0), pole=(1, -.5, -.2)); down(a, "L"); a.done(); hd = a.sh["head"]
    M = Who(SG, a, dict(lid=.24 - .16 * g, brow=.10 * g, knit=.5 - 1.3 * g, look=(0, -.12 - .1 * g), smile=.75 * (1 - g) - .25 * g, open=.28 * (1 - g) + .20 * g + .18 * bump(t, 1.0, .3), round=.5 * g, sweat=g), t, sk="s3", extra=charm(h + d * .3, d, Y, 1.25), sdir=(.35, -.5, .8), grade=tuple(np.array(FG) * fl + .2 * f)); u = ease(t, .10, .95); q_ = h + d * 1.2; e = min(1, t / D); cam = _Cam(lerp(q_ + V3(-6.5, -1.5, 7.5), hd + orbit((0, 0, 0), 30 - 44 * e, -.8, 16.5 - 5.0 * e), u) + .12 * V3(math.sin(t * 7), math.sin(t * 9 + 1), 0) + jitter(t, [1.10], .25), lerp(q_, hd + V3(.1, -.75 + .45 * k, 0), u), 41, roll=-14 * (1 - u) + 5 * e)
    def pre(im, cam): im = anvil(im, cam, t + 3, f, 3, 22, (30, 200), (-460, -330), 420, 1.2, col="#8a4a44", dark="#26141f"); im = bolt(im, 840, -20, 900, 9, f * 1.6, 6); return lightup(im, f, .4)
    return scene(cam, crest("blaze", .5), [M], t, 15, 1.6, light=(.2, .8, .4), shadow=STSH, pre=pre, post=lambda im, cam: embers(lampglow(im, cam, [hd + V3(-1, -9, 6)], 7, .30 * fl, "#ff7a2a"), cam, hd + V3(0, -7, 3), t, 34, 14, 14, 7, .045, .9, .1))

# ---------------------------------------------------------------- 4 "His name is Sango,"
def panel(a, w=1.75, low=4.6, t=0.):
    """The broad embroidered cloth that falls from the belt over the lap and between the knees."""
    o = a.o; f = lambda y, z: o + a.F @ V3(0, 0, z) + V3(0, y, 0); P = [f(2.25, 1.35), f(1.75, 1.9), f(1.45, 2.8), f(1.15, 3.9), f(.55, 4.65), f(-.6, 4.95), f(-2.2, 4.9 + .1 * math.sin(t * 2)), f(-low, 4.8 + .2 * math.sin(t * 2 + 1))]; m = plump(P, [w * .72, w * .9, w, w, w, w, w * 1.02, w * 1.04], np.full(8, .10), "alari", 40, 5, up=-(a.F @ Z) + Y * .4); L = float(m.A[:, 1].max()); m.V = m.V
    def pt(q): u, v = np.sin(q[:, 0] * 2 * math.pi), L - q[:, 1]; i = np.full(len(q), ID["alari"]); i[np.abs(np.abs(u) - .80) < .10] = ID["wht"]; z_ = np.abs(((v / 1.5) % 1) - .5); d_ = z_ + np.abs(u) * .9; i[(d_ < .46) & (np.abs(u) < .62)] = ID["wht"]; i[(d_ < .24)] = ID["alari"]; i[v < .55] = ID["bras"]; i[(v > .55) & (v < .80)] = ID["wht"]; return i
    m.paint = pt; m.edges = [ID["wht"], ID["bras"], ID["alari_d"]]; return m
def throne(x, z): return Obj(dais(x, z - 1, 13, 9), at=V3(x, G + 1, z - 1)), Obj(seat(x, z - .8, 3.16, 4.8, 6.6), at=V3(x, G + 5, z - 1.4))
def ruling(look, x, z, yaw, t, chest=(-3, 0, 0), head=(0, 0, 0)):
    a = sitter(look, x, z, yaw, seat=8.0, apart=.9, br=.05 * math.sin(t * 2), chest=chest, head=head); [a.foot(S, yaw=16, pole=(.3, .6, 1), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + .9), 0, a.Lt * 1.02) + V3(0, a.ank + 3.1, 0)) for S, sx in (("L", 1), ("R", -1))]; return a
@shot(4)
def s4(t, c):
    D = dur(4); k = ease(t, 0, D); g = ease(t, .15, .62); a = ruling("sangoseat", 0, 0, 6, t, (-4, -12 + 14 * g, 0), (4 - 7 * g, -26 + 24 * g, 0)); sl = ease(t, .42, .62); gp = V3(-3.6, G + 11.0 + 3.4 * ease(t, .05, .36) * (1 - sl), 4.0); a.grip("R", gp, V3(-.04, 1, .02), (.2, .2, 1), pole=(1, -.4, -.5), world=True); onknees(a, "L", 9.0, 2.0, 3.4)
    M = Who("sangoseat", a, dict(lid=.30, look=(.25 * (1 - g), -.02), knit=.35, smirk=.55 * ease(t, .75, 1.2), brow=-.01), t, sk="s4", extra=oshe(gp, V3(-.04, 1, .02), X, 1.25, 6.4, 4.9) + [panel(a, t=t)], sdir=(.55, .5, .6)); it = [*throne(0, -1.4)]
    for i, (l, x, z, y) in enumerate((("elder", -10.4, -6.5, 20), ("lad", 10.2, -6.0, -20))): it.append(stander(l, x, z, y, t, i, ("clasp", "hips")[i], dict(lid=.30, look=(.25 * (1 if x < 0 else -1), 0)), lean=26 * ease(t, .7, 1.2), head=(20 * ease(t, .7, 1.2), 10 * (1 if x < 0 else -1), 0), sk=f"f4{i}", blur=.5))
    u = ease(t, .0, .95); e = t / D; ax = gp + V3(0, 6.0, 0); cam = _Cam(lerp(ax + V3(-7, -3.0, 10), orbit((0, 0, -1), 34 - 40 * e, -3.6 + 2.6 * e, 35 - 6 * e), u) + jitter(t, [.62], .55), lerp(ax, V3(-.2, 3.3, -1), u), 46, roll=-10 * (1 - u) + 3 - 3 * e); dst = [(gp[0] + 2.2 * math.cos(i * 1.05) * (.4 + 3 * w_), gp[2] + 1.6 * math.sin(i * 1.05) * (.4 + 3 * w_), w_, i) for i in range(6) for w_ in [(t - .60) / .55] if 0 < w_ < 1]; return scene(cam, yard("day"), it + [M], t, 30, 1.1, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, dst, '#dcb27e') if dst else im, post=lambda im, cam: glint(im, cam, gp + V3(2.6, 6.8, .4), .9 * bump(t, .22, .10), 1.0, rot_=t * 20))

# ================================================================ B: who he was
# ---------------------------------------------------------------- 5 "king of Oyo."
@shot(5)
def s5(t, c):
    D = dur(5); k = ease(t, -.4, D + .3); e = t / D; k = .7 * e + .3 * ease(e); cam = Cam((-190 + 190 * k, 160 - 74 * k, 20 - 66 * k), (-30 + 34 * k, -4 - 26 * k, -318), 50, roll=13 - 20 * k)
    return scene(cam, oyo("day"), [], t, 300, .45, post=lambda im, cam: birds(im, cam, t, 9, 5, (-20, 96, -160), (.97, .97, .95)))

# ---------------------------------------------------------------- 6 "For seven years he fought,"
@shot(6)
def s6(t, c):
    D = dur(6); v = 22.; k = ease(t, 0, D); it = []; dp = []; sl = ease(t, 1.15, 1.42); W_ = ((SG, 0, -39, 0), ("tm1", -7.6, -43, 1), ("tm2", 7.8, -45, 2), ("lad", -14.5, -56, 3), ("tm1", 15.0, -58, 4), ("tm2", -3.6, -62, 5))
    for l, x, z0, i in W_:
        d = v * t; M = i == 0; a = run(actor(l), d, x, z0, 0, lean=15, phase=.23 * i, head=(-8, 0, 0)); z = z0 + d; dp += [(x + 1.6 * math.sin(j * 2.1 + i), z - 3 - 5 * u, u * .8, j + i) for j in range(3) for u in [((t * 1.9 + j / 3 + i * .3) % 1)]]
        if M: h, d_ = a.grip("R", lerp((.34, .80, .05), (-.10, .10, .95), sl), lerp((.30, 1, -.35), (-.45, .35, 1), sl), (.2, .2, 1), pole=(1, -.2, -.5)); a.hand("L", (.60, -.25, .5), (1, -.3, -.3), (.3, .2, 1), (.1, 1, .1), 12, 10); ex = oshe(h, d_, a.F @ X, 1.12, 2.2, 5.0)
        else: h, d_ = a.grip("R", (.30, .62, .10), (.10, .45, 1), (.2, .2, 1), pole=(1, -.2, -.5)); ex = spear(h - d_ * 5, h + d_ * 9)
        it.append(Who(l, a, dict(lid=.22, knit=.9, open=.55 + .15 * math.sin(t * 9 + i), look=(0, 0), brow=-.01), t, extra=ex, sk=f"w6{i}", blur=0 if M else .4, sdir=(.6, .5, .6)))
    z = -34 + v * min(t, D); zm = -39 + v * t; cam = Cam((0, -4.6 + 1.6 * k, zm + 30), (.4, 3.8, zm), 47)
    return scene(cam, savanna("day", "war"), it, t, 30, 1.0, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, dp, "#dcb27e"), post=lambda im, cam: glint(im, cam, V3(.2, 11.2, z - 4), .9 * bump(t, .75, .10), 1.2))

# ---------------------------------------------------------------- 7 "and people said that"
@shot(7)
def s7(t, c):
    D = dur(7); k = ease(t, 0, D); g = ease(t, .10, .40); w = ease(t, .55, .85); a = Act(actor("tw1"), -3.2, .4, 58); a.torso(*idle(t), .2 * g, (0, 0, 0), (12 * g, 0, 0), (6 * g, 16 * g, 0)); a.stand(.1, .2); down(a, "L"); a.hand("R", (0, 0, 0), (1, -.7, -.1), lerp((0, -1, .1), (.25, .9, .35), g), lerp((1, 0, .2), (.5, .1, -1), g), 14, 3, w=lerp(a.shoulder("R") + a.F @ V3(-.4, -4.6, .6), a.sh["head"] + a.F @ V3(-1.05, -1.75, 1.55), g))
    A = Who("tw1", a, dict(lid=.30, look=(.45, 0), open=.22 + .16 * math.sin(t * 21), round=.3, knit=-.2, arch=(.04, .02)), t, sk="a7", sdir=(.6, .5, .6)); b = Act(actor("ma"), 3.0, -.6, -44 + 14 * w); b.torso(*idle(t, 2), 0, (0, 0, 0), (4 - 8 * w, 0, 0), (4 - 6 * w, 14, 6 * (1 - w))); b.stand(.1); tochest(b, "L", -.30) if w > .02 else down(b, "L"); down(b, "R")
    B = Who("ma", b, dict(lid=.34 - .24 * w, brow=.08 * w, look=(-.45 * (1 - w), .0), open=.24 * w, round=.6 * w), t, sk="b7", sdir=(.6, .5, .6)); it = [stander("tm3", 11.5, -15, -30, t, 3, "hips", dict(lid=.3, look=(-.4, 0)), sk="c7", blur=.7)]
    cam = Cam((.8 - .6 * k, 3.2, 25 - 3 * k), (.1, 3.0, 0), 44, roll=-2 + 2 * k); return scene(cam, street("day"), it + [B, A], t, 24, 1.4, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 8 "when he spoke, fire came out of his mouth."
def breath(im, cam, at, d, t, t0, t1, L=13., seed=4):
    """Fire out of his mouth, as people told it: rolling, drawn, hot at the lips."""
    if t < t0: return im
    r = np.random.default_rng(seed); at, d = np.asarray(at, float), nrm(np.asarray(d, float)); P1, P2, P3 = [], [], []
    for i in range(46):
        b = t0 + (t1 - t0) * i / 46; u = (t - b) / .62
        if not 0 < u < 1: continue
        q = r.random(3); p = at + d * L * u ** .8 + Y * (2.6 * u * u + (q[0] - .5) * 2.6 * u) + Z * (q[1] - .5) * 2 * u; s_ = (.28 + 2.5 * u ** .9) * (1 - max(0, u - .7) / .3 * .7); P1.append((p, s_, i, .9)); u < .8 and P2.append((p - d * .3 + Y * -.1, s_ * .68, i + 60, .9)); u < .55 and P3.append((p - d * .5, s_ * .40, i + 120, .9))
    im = lampglow(im, cam, [at + d * 4], 9, .55 * min(1, len(P1) / 6), "#ff8a2a"); im = smoke(im, cam, P1, "#ef5a22", "#9c2418"); im = smoke(im, cam, P2, "#ff9f2e", "#f07420", False); return smoke(im, cam, P3, "#ffe98a", "#ffc84a", False)
@shot(8)
def s8(t, c):
    D = dur(8); k = ease(t, 0, D); th = .80; g = ease(t, .45, .82) * (1 - ease(t, 1.95, 2.3)); w = ease(t, th, th + .22); inh = bump(t, .60, .16); a = Act(actor(SG), -5.4, .6, 78); a.torso(0, .1, .3 * g - .3 * inh, (0, 0, 0), (-8 * inh + 12 * g, 0, 0), (-4 - 8 * inh + 4 * g, -4, 0)); a.foot("L", .2, 1.2, 12).foot("R", .3, -1.0, 24); a.hand("L", lerp((.3, -.6, .4), (.34, -.12, .86), g), (1, -.4, -.4), (.2, .3, 1), (.1, 1, .1), 12, 8); a.fist("R", (.36, -.62, -.12), (1, -.2, -.6)); a.done(); mo = a.p.at("head", (0, -.50, 1.05)); d = V3(1, .02, .16)
    M = Who(SG, a, dict(lid=.26, knit=.7, open=.10 + .75 * g, round=.2, puff=.5 * inh, look=(0, 0)), t, sk="s8", sdir=(.6, .4, .6), grade=tuple(1 + np.array([.10, .0, -.08]) * w * g)); it = [M]
    for i, (l, x, z, y) in enumerate((("tm1", 8.2, -4.0, -80), ("tw1", 11.6, .6, -84), ("stout", 10.4, -9.5, -70), ("tm3", 15.5, -6, -80))):
        b = Act(actor(l), x + 1.4 * w, z, y); b.torso(*idle(t, i), -1.0 * w, (-6 * w, 0, 0), (-16 * w, 0, 0), (-6 * w, 0, 0)); b.foot("L", .2, .8, 12).foot("R", .2, -1.6 * w, 22); [b.hand(S, lerp((.25, -.8, .1), (.10, .30, .62), w), (1, -.3, -.3), lerp((0, -1, .1), (.1, 1, .3), w), lerp((1, 0, .2), (0, 0, 1), w), 12, 10) for S in "LR"]; it.append(Who(l, b, dict(shock(.35 * w, look=(0, .05)), lid=.28 - .18 * w, knit=-.3 * w) if w > .02 else dict(lid=.28), t, sk=f"c8{i}", blur=.3, sdir=(-.7, .3, .5)))
    cam = Cam((-.4 + 1.6 * k, .8, 38 - 2 * k) + jitter(t, [th], .25), (1.2 + .4 * k, 2.6, 0), 47, roll=-2 + 2 * k); return scene(cam, yard("dusk"), it, t, 32, 1.1, light=(.5, .5, .4), shadow=LOWSUN, post=lambda im, cam: breath(im, cam, mo, d, t, th, 2.05, 10.5))

# ---------------------------------------------------------------- 9 "He also had a charm,"
def cupped(a, at, d=(0, 1, .2)):
    """The charm held up in the right hand, the left hand open under it."""
    h, d_ = a.grip("R", at, d, (.2, -.2, 1), pole=(1, -.6, -.2)); return h, d_
@shot(9)
def s9(t, c):
    D = dur(9); k = ease(t, 0, D); g = ease(t, .30, .80); a = Act(actor(SG), 0, 0, -4); a.torso(*idle(t), 0, (0, 0, 0), (2, 0, 0), (12 - 4 * g, -6, 3)); a.stand(.1); h, d = a.grip("R", lerp((-.05, -.62, .52), (-.02, -.16, .74), g), lerp((.3, 1, .2), (-.12, 1, .10), g), (.3, -.1, 1), pole=(1, -.7, -.1)); a.hand("L", lerp((.30, -.62, .5), (.02, -.44, .76), g), (1, -.5, -.3), (-.7, .1, .7), (0, 1, .1), 18, 5) if 0 else hips(a, "L"); a.done(); hd = a.sh["head"]; p = h + d * .4 - V3(-.1, 0, .85)
    M = Who(SG, a, dict(lid=.36, look=(-.12, -.32), smirk=.7 * g, arch=(.03 * g, 0)), t, sk="s9", extra=charm(p, d, V3(.8, 0, .5), 1.0), sdir=(.6, .5, .6)); cam = Cam(hd + V3(-.8 + .4 * k, -.4, 19.5 - 3.0 * k), hd + V3(-.7, -2.1 + .2 * k, 0), 40, roll=2 - 2 * k)
    return scene(cam, yard("dusk"), [M], t, 13, 1.7, light=(.5, .5, .4), shadow=LOWSUN, post=lambda im, cam: glint(im, cam, p + d * 1.4 + V3(.1, 0, .4), 1.0 * bump(t, .98, .12), .55, rot_=t * 30))

# ---------------------------------------------------------------- 10 "one that could call a storm."
def pocketstorm(im, cam, p, t, amt, f):
    """A storm no bigger than a pot, over the horn: his boast, drawn."""
    if amt <= .02: return im
    P = [(p + V3(1.55 * math.cos(i * 2.4 + t * 1.6) * (.3 + .11 * i), 2.6 + .38 * math.sin(i * 1.7) + .15 * math.sin(t * 3 + i), .7 * math.sin(i * 2.4 + t * 1.6)), (.55 + .22 * math.sin(i * 3.1) ** 2) * amt, i, .15 + .6 * (math.sin(i * 1.7) > 0)) for i in range(9)]
    im = lampglow(im, cam, [p + V3(0, 2.2, 0)], 3.4, .20 * amt + .5 * f, "#bcd4ff"); q0, q1 = onscreen(cam, p + V3(.1, 2.2, 0)), onscreen(cam, p + V3(0, .5, 0)); im = np.ascontiguousarray(im).astype(np.float32)
    if amt > .6:
        for i in range(14): u = (t * 2.6 + i * .37) % 1; x = (i % 7 - 3) * .30; a, b = onscreen(cam, p + V3(x, 2.1 - 1.7 * u, .2)), onscreen(cam, p + V3(x - .03, 1.85 - 1.7 * u, .2)); cv2.line(im, tuple(int(v * 8) for v in a[:2]), tuple(int(v * 8) for v in b[:2]), (.95, .86, .78), 3, cv2.LINE_AA, 3)
    im = bolt(im, int(q0[0]), int(q0[1]), int(q1[1]), 3 + int(t * 9), f, 5, int(q1[0])); return smoke(im, cam, P, "#8a90a8", "#363a56")
@shot(10)
def s10(t, c):
    D = dur(10); k = ease(t, 0, D); g = ease(t, .35, .95); f = flicker(t, (1.02, 1.45)); a = Act(actor(SG), -1.4, 0, 22); a.torso(*idle(t), 0, (0, 0, 0), (-3, 0, 0), (-6 - 4 * g, 14, 0)); a.stand(.1); h, d = a.grip("R", (.42, -.06, .74), (.03, 1, .10), (.3, -.1, 1), pole=(1, -.7, -.1)); hips(a, "L"); a.done(); p = h + d * .4 - V3(0, 0, .45)
    M = Who(SG, a, dict(lid=.30, look=(.20, .30), smile=.5 * g, open=.14 * g, arch=(.05, .02), brow=.02), t, sk="s10", extra=charm(p, d, V3(.8, 0, .5), 1.0), sdir=(.6, .5, .6), grade=tuple(np.array(DG) * .95 + .22 * f)); cam = Cam((.4 - .8 * k, 5.4, 23 - 1.5 * k), (-1.3, 6.9, 0), 42, roll=-2 + 2 * k)
    it = [stander("lad", 9.6, -9.0, -30, t, 2, "mouth", dict(shock(.2 * g, look=(-.4, .1))), sk="l10", blur=1.0, grade=DG)]; return scene(cam, yard("dusk"), it + [M], t, 18, 1.6, light=(.5, .5, .4), shadow=LOWSUN, post=lambda im, cam: pocketstorm(lightup(im, .3 * f), cam, p + d * 2.4, t, g, f))

# ---------------------------------------------------------------- 11 "He just didn't know if it really worked."
@shot(11)
def s11(t, c):
    D = dur(11); k = ease(t, 0, D); sh_ = ease(t, .15, .35) * (1 - ease(t, 1.05, 1.25)); r = math.sin(t * 36) * sh_; lk = ease(t, 1.1, 1.4); sr = ease(t, 1.85, 2.15); a = Act(actor(SG), -2.0, .4, 14); a.torso(*idle(t), 0, (0, 0, 0), (0, 0, 0), (10 * lk - 10 * sr, -10 - 8 * sh_ + 14 * lk + 14 * sr, 8 * sh_)); a.stand(.1, .1); at = lerp(lerp((.04, -.08, .74), (.12, .42 + .06 * r, .42), sh_), (.02, -.10, .74), lk); h, d = a.grip("R", at, lerp(lerp((.03, 1, .1), (.1, 1, .1 + .3 * r), sh_), (.10, -.25, -1), lk * (1 - sr)), (.3, -.1, 1), pole=(1, -.6, -.2)); a.hand("L", lerp((.28, -.8, .1), (.62, -.20, .42), sr), (1, -.4, -.3), lerp((0, -1, .1), (.8, .15, .6), sr), lerp((1, 0, .2), (0, 1, .1), sr), 14, 9)
    M = Who(SG, a, dict(lid=.30 - .06 * lk, look=(-.30 * sh_ + .55 * sr, .05 - .15 * lk), knit=.55 * lk * (1 - sr) - .45 * sr, brow=.04 * sr, arch=(.06 * sh_ + .04 * sr, 0), smile=-.30 * lk, open=.10 * sr), t, sk="s11", extra=charm(h + d * .4 - V3(0, 0, .5 * (1 - lk * (1 - sr))), d, V3(.8, 0, .5), 1.0), sdir=(.6, .5, .6), grade=DG)
    b = Act(actor("lad"), 6.0, -2.4, -34); b.torso(*idle(t, 2), 0, (0, 0, 0), (4, 0, 0), (4, 16, 5 * ease(t, .8, 1.1))); b.stand(.1); hips(b, "L"); hips(b, "R"); L_ = Who("lad", b, dict(lid=.36, look=(-.4, .05), arch=(.07 * ease(t, .7, 1.0), -.02), smirk=.4), t, sk="l11", blur=.4, grade=DG); puff = [(h + d * 2.8 + V3(.5 * math.sin(i * 2.1) * t * 4, 1.6 + t * 3 + .3 * i, 0), .62 * max(0, 1 - t * 3.2), i, .5) for i in range(5)]
    cam = Cam((-.2 - .4 * k, 4.2, 28 - 1.5 * k), (-.3, 4.0, 0), 44, roll=1.5 - 1.5 * k); return scene(cam, yard("dusk"), [L_, M], t, 21, 1.5, light=(.5, .5, .4), shadow=LOWSUN, post=lambda im, cam: smoke(im, cam, puff, "#8a90a8", "#4a4e6a") if t < .32 else im)

# ================================================================ C: the boast and the climb
# ---------------------------------------------------------------- 12 "You know that moment, when you've talked so big"
@shot(12)
def s12(t, c):
    D = dur(12); k = ease(t, 0, D); g = ease(t, .75, 1.35); w = .05 * math.sin(t * 6); sp = .28 + .22 * abs(math.sin(t * 7.5)); a = Act(actor(SG), -5.8, 1.0, 40); a.torso(*idle(t), 0, (0, 0, 0), (-8 * g, 0, 0), (-8 * g, 0, 3 * math.sin(t * 3))); a.stand(.35, .2); [a.hand(S, lerp((.36, -.30, .62), (.92, .34 + w, .30), g), (1, -.3, -.3), lerp((-.2, .4, 1), (.7, .8, .25), g), (0, .2, 1), 6, 12) for S in "LR"]
    M = Who(SG, a, dict(lid=.33 + .3 * bump(t, 1.5, .1), smile=.6, open=sp, look=(.2, .1), arch=(.03, .03)), t, sk="s12", sdir=(.6, .5, .6)); it = [M]
    for i, (l, x, z, y) in enumerate((("elder", 6.2, -4.6, -58), ("stout", 10.4, .8, -66), ("lad", 12.0, -8.6, -58))): it.append(stander(l, x, z, y, t, i, ("clasp", "hips", "chest")[i], dict(lid=(.38, .30, .22)[i], smile=(.15, .6, .5)[i], open=(0, .16, .2)[i] * g, look=(-.05, .12), arch=((.06, 0), (0, 0), (.04, .04))[i]), head=(-6 * g, -4, (4, -4, 0)[i]), sk=f"f12{i}", sdir=(.6, .5, .6)))
    cam = Cam((2.0 - 1.4 * k, 1.0, 41 - 2.5 * k), (1.8, 2.0, -1), 49, roll=-2 + 2 * k); return scene(cam, yard("day"), it, t, 34, 1.0, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 13 "that now you have to prove it?"
@shot(13)
def s13(t, c):
    D = dur(13); k = ease(t, 0, D); g = ease(t, .35, .8); pt = ease(t, 1.05, 1.35); a = Act(actor(SG), 0, 0, 0); a.torso(.03 * math.sin(t * 26) * g, .1, 0, (0, 0, 0), (-3 * g, 0, 0), (-2, 5 * pt, 0)); a.stand(.1); tochest(a, "L", -.42); down(a, "R"); a.done(); hd = a.sh["head"]
    M = Who(SG, a, dict(lid=.28 - .10 * g, smile=.75 - .15 * g, teeth=.85 * g, open=.10, look=((-.5 + 1.0 * ease(t, .9, 1.05)) * g * (1 - pt) + .1 * pt, .35 * pt), knit=-.6 * g, brow=.04 * g, sweat=g), t, sk="s13", sdir=(.6, .5, .6)); it = []
    for i, (l, x, z, y, r) in enumerate((("elder", -5.0, -1.2, 62, 6), ("stout", 5.3, -1.4, -62, -6), ("lad", 2.2, -6.2, -12, -8))):
        b = Act(actor(l), x * (1.14 - .14 * g), z, y); b.torso(*idle(t, i), .4 * g, (0, 0, 0), (10 * g, 0, 0), (4 * g, 0, r * g)); b.stand(.1); [down(b, S) for S in "LR"]
        if i < 2: S = "R" if i == 0 else "L"; b.hand(S, lerp((.25, -.8, .1), (.40, .62, .46), pt), (1, -.3, -.4), lerp((0, -1, .1), (.2, 1, .35), pt), lerp((1, 0, .2), (0, -.2, 1), pt), (30 - 26 * pt, 40 + 30 * pt, 44 + 30 * pt, 46 + 32 * pt), 2)
        it.append(Who(l, b, dict(lid=.38, look=((0, 0, 0)[i], .05), arch=((.07 * g, 0), (0, .06 * g), (.05 * g, .05 * g))[i], smile=(.05, .3, .45)[i]), t, sk=f"f13{i}", sdir=(.6, .5, .6), blur=(0, 0, .5)[i]))
    cam = Cam(hd + V3(.6 - .5 * k, -.2, 21 - 4.5 * k), hd + V3(0, -.55, 0), 41, roll=2 - 2 * k); return scene(cam, yard("day"), it + [M], t, 19, 1.5, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 14 "So he climbed the hill above his palace,"
@shot(14)
def s14(t, c):
    D = dur(14); k = t / D; v = 8.2; it = []
    for i, (l, x0, z) in enumerate(((SG, 1.0, 0), ("lad", -9.6, -2.2), ("elder", -18.6, .6), ("stout", -27.6, -1.6))):
        a = walk(actor(l), v * t + .6 * i, x0, z, 90, heavy=1.35, lean=16, arms="L" if i == 0 else True, cadence=.23 * i, head=(-10, 0, 0)); ex = []
        if i == 0: h, d = a.grip("R", (.16, -.42, .56), (.1, 1, .3), (.3, -.1, 1), pole=(1, -.6, -.3)); ex = charm(h + d * .3, d, V3(.8, 0, .5), 1.05)
        if i == 2: h, d = a.grip("R", (.24, -.30, .72), (0, 1, .10), (1, .2, .1), pole=(1, -.6, -.4)); ex = [tube([V3(h[0], G, h[2]) + d * .1, h + d * 2.2], [.16, .19], "stock_l", n=10)]
        it.append(Who(l, a, dict(lid=.30, knit=.35 if i == 0 else -.2, sweat=i == 3, open=.18 * (i == 3), look=(0, .1)), t, extra=ex, sk=f"h14{i}", grade=DG, sdir=(.7, .4, .4)))
    X0 = -2.2 + v * t; cam = Cam((X0 - 1.0, 1.2, 52), (X0 - 1.2, 2.6, -2), 48, roll=-19); return scene(cam, slope("dusk"), it, t, 44, 1.0, light=(.6, .55, .4), shadow=LOWSUN)

# ---------------------------------------------------------------- 15 "with his friends watching."
def rocksit(look, x, z, yaw, seat=2.6, **k): return sitter(look, x, z, yaw, seat=seat, reach=.25, apart=.5, **k)
@shot(15)
def s15(t, c):
    D = dur(15); k = ease(t, 0, D); it = []; ch = abs(math.sin(t * 7)); bl = [ball(V3(x, G + .6, -.4), 1., "granite", (3.0, 2.1, 2.2), rot(Y, 20 * i), n=16) for i, x in enumerate((-6.0, .4, 6.6))]; [setattr(m, "V", np.maximum(m.V, [-1e9, G + .02, -1e9])) for m in bl]; it.append(Obj(bl, at=V3(0, G + 1, -2.2), grade=SG_))
    for i, (l, x) in enumerate((("eldersit", -6.4), ("stoutsit", .4), ("lad", 7.0))):
        a = rocksit(l, x, .6, (10, 0, -10)[i], 2.4, br=.05 * math.sin(t * 2 + i), chest=(10, 0, 0), head=(-10, 0, (3, 0, -4)[i])); ex = []
        if i == 0: g_ = V3(x + 1.0, G + 5.6, 4.8); a.grip("L", g_, V3(0, 1, 0), (.2, .2, 1), pole=(1, -.6, -.3), world=True); a.hand("R", (0, 0, 0), (1, -.4, -.4), (-.2, -.5, 1), (0, 1, .1), 40, 2, w=g_ + V3(-.5, .9, -.2)); ex = [tube([V3(g_[0], G, g_[2]), g_ + Y * 1.4], [.16, .19], "stock_l", n=10)]
        elif i == 1: onknees(a, "L", 3.6, 1.9, 3.4); u = ease((t * 1.1) % 1, .1, .4) * (1 - ease((t * 1.1) % 1, .55, .8)); a.done(); mo = a.sh["head"] + a.F @ V3(-.35, -.55, 1.5); lapp = a.o + a.F @ V3(-1.6, .8, 3.2); w = lerp(lapp, mo, u); a.hand("R", (0, 0, 0), (1, -.5, -.2), (-.4, .7, .2), (0, -.2, -1), 34, 3, w=w - V3(0, .5, -.2)); ex = [*nuts([w + V3(.35, .35, .3)], .34, 3), basket(0, 0, 1.3, 1.0, at=a.o + a.F @ V3(1.4, .6, 2.9)), *heap(a.o + a.F @ V3(1.4, 1.5, 2.9), 1.0, .4, 12, 4, .34)]
        else: [a.hand(S, (0, 0, 0), (1, -.8, .1), (-.5, .8, .2), (0, -.3, -1), 58, 2, w=a.sh["head"] + a.F @ V3((1 if S == "L" else -1) * .62, -1.62, 1.05)) for S in "LR"]
        it.append(Who(l, a, dict(lid=(.40, .26, .18)[i], look=((.25, 0, -.25)[i], .28), smile=(-.1, .2, .5)[i], open=.10 * ch * (i == 1), puff=.35 * (i == 1), arch=((.05, 0), (0, 0), (.03, .03))[i]), t, extra=ex, sk=f"f15{i}", grade=SG_, sdir=(-.4, .5, .6)))
    cam = Cam((-1.6 + 1.6 * k, 1.2, 36 - 2.5 * k), (.3, .8, 0), 47, roll=1.5 - 1.5 * k); return scene(cam, crest("storm"), it, t, 28, 1.1, light=(-.3, .7, .5), shadow=STSH, pre=lambda im, cam: stormring(im, cam, t, 0, 5, 56, (60, 190), k=1.0))

# ---------------------------------------------------------------- 16 "And he tested it,"
@shot(16)
def s16(t, c):
    D = dur(16); k = t / D; up = pop(t, .12, .42); f = .6 * flicker(t, (.62,)); a = Act(actor(SG), .6, 0, 128); a.torso(0, .2 - .2 * up, 0, (0, 0, 0), (-6 * up, 0, 0), (-16 * up, -14, 0)); a.foot("L", .3, .8, 16).foot("R", .3, -.8, 24); h, d = a.grip("R", lerp((.10, -.40, .6), (.10, .98, .30), min(1, up)), lerp((0, 1, .4), (0, 1, .25), min(1, up)), (.2, .1, 1), pole=(1, -.3, -.4)); a.hand("L", (.62, -.35, -.1), (1, -.2, -.4), (.5, -.7, .1), (.1, .3, 1), 8, 14)
    M = Who(SG, a, dict(lid=.18, knit=.6, open=.5 * bump(t, .7, .3), look=(0, .3)), t, sk="s16", extra=charm(h + d * .3, d, a.F @ X, 1.25), grade=warm(SG_, .5 * f), sdir=(.4, .4, .7)); cam = Cam((-5.0 + 2 * k, -6.4, 22), (.2, 5.6 + .8 * k, 0), 55, roll=6 - 5 * k)
    return scene(cam, crest("storm"), [M], t, 24, 1., light=(-.4, .8, -.5), shadow=STSH, pre=lambda im, cam: lightup(stormring(im, cam, t * 3.2, f, 2, 84, (90, 310), k=1.2 + .25 * k, speed=4.), f, .5), post=lambda im, cam: rain(im, t, .25, .3))

# ---------------------------------------------------------------- 17 "on his own house."
@shot(17)
def s17(t, c):
    D = dur(17); k = ease(t, 0, D); it = []; ST = dict(grade=(.86, .74, .78), sdir=(-.4, .5, .5)); wv = math.sin(t * 13)
    for i, (l, x, z, y) in enumerate((("boy", -3.4, -14.5, 6), ("girl", 2.2, -13.6, -4))): a = Act(actor(l), x, z, y); a.torso(.06 * wv, .1 + .1 * abs(wv), 0, (0, 0, 0), (-10, 0, 0), (-26, 0, 4 * wv)); a.stand(.12); a.hand("R", (.38 + .22 * wv, .88, .14), (1, -.1, -.3), (.35 * wv, 1, .1), (0, -.1, 1), 6, 12); down(a, "L") if i else a.hand("L", (.5, .5, .2), (1, -.2, -.3), (.5, 1, 0), (0, 0, 1), 8, 12); it.append(Who(l, a, dict(lid=.16, smile=.85, open=.3, look=(0, .3)), t, sk=f"k17{i}", **ST))
    b = stander("wife2", 9.2, -20.5, -12, t, 2, lambda q: (hips(q, "R"), q.hand("L", (.14, .66, .62), (1, -.3, -.3), (-.8, .3, .3), (0, .9, .3), 8, 3))[:0], dict(lid=.38, smile=.35, look=(0, .3)), head=(-22, 0, 0), sk="w17", **ST); w3 = stander("wife1", -10.6, -23.0, 14, t, 1, lambda q: [], dict(lid=.34, smile=.3, look=(0, .3)), head=(-20, 0, 0), sk="v17", **ST); it += [b, w3, Obj([pot(-7.0, -17.5, 1.25), pot(-8.8, -16.6, .95), basket(13.2, -15.6, 2.0, 1.6), stool(6.8, -11.0, 3.0, 1.7)], at=V3(0, G + 1, -17), grade=(.86, .74, .78))]
    cam = Cam((-1.8 + 1.6 * k, 16.5 - 1.0 * k, 21 - 3 * k), (0, -2.6, -15), 50, roll=-2 + 2 * k); return scene(cam, yard("storm", z=-52.), it, t, 36, .8, light=(.4, .8, .4), shadow=STSH, post=lambda im, cam: falling(im, cam, t + 1, 12, (0, 2, -14), (30, 14, 20), 6, "#a8904a", "#5a4a30", 3.0))

# ---------------------------------------------------------------- 18 "Cover your ears."
def ears(a, k=1.):
    a.done(); E = {S: a.p.at("head", (sx * 1.10, -.12, .05)) for S, sx in (("L", 1), ("R", -1))}
    for S, sx in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, .1, -.2), (-.35 * 1, .85, .15), (-1, 0, .1), 10, 4, w=lerp(a.shoulder(S) + a.F @ V3(sx * 1.4, -3.0, 1.0), E[S], k))
    return a
@shot(18)
def s18(t, c):
    D = dur(18); k = ease(t, 0, D); it = []
    for i, (l, x, z, y) in enumerate((("elder", -6.4, -.6, 12), ("stout", .2, -2.2, 0), ("lad", 6.4, -.4, -12))): g = ease(t, .16 + .09 * i, .42 + .09 * i); a = Act(actor(l), x, z, y); a.torso(.04 * math.sin(t * 24 + i) * g, .1 + .5 * g, 0, (0, 0, 0), (6 * g, 0, 0), (4 * g, 0, (3, 0, -3)[i])); a.stand(.1); ears(a, g); it.append(Who(l, a, dict(lid=.26 + (.75 * ease(t, 1.1, 1.3) if i != 1 else 0), knit=-.5 * g, look=(0, 0), teeth=.6 * g, open=.08 * g, smile=-.2 * g), t, sk=f"f18{i}", grade=SG_, sdir=(-.4, .5, .6)))
    cam = Cam((.8 - .7 * k, 2.6, 36 - 6 * k), (.1, 3.0, 0), 45, roll=-1.5 + 1.5 * k); return scene(cam, crest("storm"), it, t, 25, 1.2, light=(-.3, .7, .5), shadow=STSH, pre=lambda im, cam: stormring(im, cam, t + 4, 0, 5, 60, (50, 200), k=1.05, speed=2.), post=lambda im, cam: rain(im, t, .25, .3))

# ---------------------------------------------------------------- 19 the strike itself
HIT = .45
@shot(19)
def s19(t, c):
    D = dur(19); f = flicker(t, (HIT, HIT + .26, HIT + .52)); top = V3(0, G + 23 * 1.22 + 27, -84 + 20); k = max(0, t - HIT)
    cam = Cam(V3(-5 + 3 * t / D, -4.6, 34 - 5 * t / D) + jitter(t, [HIT], 1.1), (0, 13.5, -60), 57, roll=3 - 3 * t / D); u = k / .8; rs = np.random.default_rng(4).random((26, 5)); straw = [(top + V3((4 + 34 * k) * math.cos(6.283 * q[0]) * (.25 + q[1]), 34 * k * (.35 + .9 * q[2]) - 30 * k * k * (.5 + q[3]), 16 * k * q[3]), (.8 + 2.0 * q[4]) * max(0, 1 - u), i, .4) for i, q in enumerate(rs)] if 0 < u < 1 else []
    def pre(im, cam):
        q = onscreen(cam, top); im = anvil(im, cam, t + 2, f, 7, 26, (235, 420), (-460, -330), 460, 1.2); on = t >= HIT; im = bolt(im, 420, -20, int(q[1]), 77, max(f, (t < HIT + .13) * on), 26, int(q[0])) if on else im; im = bolt(im, 960, -20, 900, 31, f * .8 * on, 9) if t > HIT + .2 else im; return im
    def post(im, cam):
        im = burning(im, cam, hallfire(0, -84, 96, 30, 23, 27), t, 17, 1.0 * ease(k, .06, .9), .8, .6, 1.8, 44) if k > .06 else im; im = smoke(im, cam, straw, "#e8a04a", "#7a4028") if straw else im; im = lightup(im, f, .7); im = embers(im, cam, top, t, int(60 * min(1, k * 3)), 60, 40, 5, .3, 1.) if k > 0 else im
        return white(im, 1. if 0 <= t - HIT < .05 else .6 if .05 <= t - HIT < .1 else 0)
    return scene(cam, yard("storm", z=-84.), [], t, 90, .5, pre=pre, post=post)

# ---------------------------------------------------------------- 20 "It worked."
@shot(20)
def s20(t, c):
    D = dur(20); k = ease(t, 0, D); g = ease(t, .52, .78); up = pop(t, -.05, .22); fl = 1 + .05 * math.sin(t * 21); a = Act(actor(SG), -.8, 1.0, 10); a.torso(0, .1, 0, (0, 0, 0), (-8 * (1 - g), 0, 0), (-10 * (1 - g) + 6 * g, 8 * g, 0)); a.stand(.3, .2); h, d = a.grip("R", lerp((.40, .84, .22), (.20, -.22, .62), g), (.05, 1, .15), (.2, .1, 1), pole=(1, -.3, -.4)); a.hand("L", lerp((.52, .74, .2), (.44, -.32, .4), g), (1, -.3, -.4), (.2, 1, .2), (.1, 0, 1), 60 * (1 - g) + 16, 3)
    M = Who(SG, a, dict(lid=.24 - .14 * g, smile=.95 * (1 - g) - .3 * g, open=.45 * (1 - g) + .16 * g, look=(-.05, -.25 * g), knit=-.9 * g, brow=.07 * g), t, sk="s20", extra=charm(h + d * .3 - V3(-.1, 0, .75 * g), d, a.F @ X, 1.05), grade=tuple(np.array(FG) * fl), sdir=(.2, -.4, .8)); it = []
    for i, (l, x, z, y) in enumerate((("stout", 7.2, -5.2, -8), ("elder", -7.6, -6.0, 10))): b = Act(actor(l), x, z, y); b.torso(*idle(t, i), 0, (0, 0, 0), (4, 0, 0), (6, 0, 0)); b.stand(.1); [tomouth(b, "L"), tomouth(b, "R", .2)] if i == 0 else [b.hand(S, (.10, .74, .30), (1, .1, -.2), (-.5, .8, 0), (0, -.4, -1), 14, 6) for S in "LR"]; it.append(Who(l, b, shock(.4 * i, look=(0, -.3)), t, sk=f"f20{i}", blur=.5, grade=tuple(np.array(FG) * .85), sdir=(.2, -.4, .8)))
    cam = Cam((1.2 - 1.4 * k, 2.4, 30 - 4 * k), (-.8, 4.4 - .2 * k, 0), 45, roll=-3 + 3 * k); return scene(cam, crest("blaze", .5), it + [M], t, 23, 1.3, light=(.2, .8, .4), shadow=STSH, pre=lambda im, cam: stormring(im, cam, t + 3, 0, 3, 64, (50, 220), k=1.1, col="#8a4a44", dark="#26141f"), post=lambda im, cam: embers(lampglow(im, cam, [V3(-1, G - 2, 9)], 10, .4 * fl, "#ff7a2a"), cam, V3(0, -9, 4), t, 34, 18, 18, 7, .05, .9, .1))

# ================================================================ D: the fire and the road
RUINLINES = hallfire(0, -104, 96, 30, 23, 27)
def drain(im, amt=.75, lift=0.):
    """Take the colour out of everything but red cloth."""
    b, g, r = im[..., 0], im[..., 1], im[..., 2]; k = np.clip((r / (np.maximum(g, b) + .02) - 2.5) / 1.0, 0, 1) * np.clip((r - .22) / .2, 0, 1); m = (.11 * b + .59 * g + .30 * r)[..., None]; a = amt * (1 - k[..., None]); return np.clip(im * (1 - a) + (m * np.array([1.03, 1., .97], np.float32) + lift) * a, 0, 1)
# ---------------------------------------------------------------- 21 "Before he could get back down the hill,"
@shot(21)
def s21(t, c):
    D = dur(21); v = 25.; d = v * t; k = t / D; fl = 1 + .06 * math.sin(t * 19); a = run(actor(SG), d, 4.0, -26, -14, lean=16, head=(-6, 6, 0), phase=.35); M = Who(SG, a, dict(lid=.10, brow=.07, knit=-.7, look=(0, -.1), smile=-.45, sweat=1), t, sk="s21", grade=tuple(np.array(FG) * .96 * fl), sdir=(-.3, -.1, .9)); o = a.o + a.F @ V3(0, 0, d); it = [M]
    for i, (l, x, z0) in enumerate((("lad", 12, -44), ("tm1", 0, -52))): b = run(actor(l), 23 * t, x, z0, -12, lean=8, phase=.3 * i + .2); it.append(Who(l, b, dict(lid=.12, knit=-.5, smile=-.3), t, sk=f"r21{i}", blur=.8, grade=tuple(np.array(FG) * .78)))
    cam = Cam((o[0] + 1.6, -3.0, o[2] + 27), (o[0] - .5, 1.7, o[2]), 47, roll=13 + .8 * math.sin(t * 23)); P = [(o[0] + 2 + math.sin(j * 2.1), o[2] - 3 - 5 * u, u * .8, j) for j in range(5) for u in [((t * 1.9 + j / 5) % 1)]]
    return scene(cam, slope("blaze"), it, t, 23, 1.3, light=(.3, .5, .8), shadow=STSH, mid=lambda im, cam: dust(im, cam, P, "#8a5a50"), post=lambda im, cam: embers(im, cam, V3(o[0], -9, o[2] + 4), t, 30, 26, 22, 3, .05, .9, .3))

# ---------------------------------------------------------------- 22 "the palace was burning."
@shot(22)
def s22(t, c):
    D = dur(22); k = ease(t, -.2, D + .2); z = -104; cam = Cam((-7 + 5 * k, -4.4 + 2.0 * k, 40 - 6 * k), (0, 12.5, -70), 55, roll=2 - 2 * k); fl = 1 + .06 * math.sin(t * 17); LN = hallfire(0, z, 96, 30, 23, 27) + [(V3(-66 + 8, G + 19 + 8, z + 64), V3(-66 + 4, G + 19 + 8, z + 16), .8, .1), (V3(66 - 8, G + 19 + 8, z + 64), V3(66 - 4, G + 19 + 8, z + 16), .8, .1)]
    it = [stander(l, x, zz, y, t, i, "down", {}, sk=f"p22{i}", grade=(.34, .20, .24), sdir=(0, .2, -1.)) for i, (l, x, zz, y) in enumerate((("tm1", -11.0, -16, 172), ("tw1", -6.4, -20, 184), ("tm3", 11.6, -22, 190)))]
    a = Act(actor(SG), 2.6, 1.0, 182); a.torso(.06 * math.sin(t * 9), .3, 0, (0, 0, 0), (4, 0, 0), (-6, 0, 0)); a.stand(.3, .3); [a.hand(S, (.50, -.52 + .22 * ease(t, .5, 1.1), .25), (1, -.2, -.4), (.3, -.3, 1), (.1, .4, 1), 10, 12) for S in "LR"]; it.append(Who(SG, a, {}, t, sk="s22", grade=(.62, .36, .32), sdir=(0, .2, -1.)))
    return scene(cam, yard("blaze", "burn", .8, z=z), it, t, 60, .6, light=(0, .35, -1), shadow=dict(blur=6, dark=.5, col="#0c0812"), pre=lambda im, cam: burning(im, cam, LN, t + 1, 19, 1.25, 1.2, .8 * fl, 1.9, 60))

# ---------------------------------------------------------------- 23 "And his family was inside."
@shot(23)
def s23(t, c):
    D = dur(23); k = ease(t, 0, D); g = ease(t, 1.35, 2.2); fl = 1 + .07 * math.sin(t * 17) + .04 * math.sin(t * 29); pull = (.5 + .5 * math.sin(t * 5.5)) * (1 - g); GR = tuple(np.array(FG) * fl); a = Act(actor(SG), 0, .8 + 1.0 * pull, 0); a.torso(.18 * math.sin(t * 6) * (1 - g), .5 + .5 * g, .7 * pull - .2 * g, (4 * pull, 0, 0), (16 * pull - 2 + 12 * g, 5 * math.sin(t * 5) * (1 - g), 0), (-10 * pull + 20 * g, 0, 0)); a.foot("L", 0., 1.2 + .3 * pull, 10).foot("R", 0., -1.2, 18, pitch=14 * pull)
    a.hand("L", lerp((.40, .10 + .06 * pull, .86), (.46, -.62, .36), g), (1, -.4, -.4), lerp((.1, .35, 1), (.1, -.9, .4), g), lerp((.1, 1, -.3), (1, 0, .2), g), 8 + 12 * g, 13 - 6 * g); a.hand("R", lerp((.36, .20 - .06 * pull, .86), (.46, -.62, .36), g), (1, -.4, -.4), lerp((.1, .35, 1), (.1, -.9, .4), g), lerp((.1, 1, -.3), (1, 0, .2), g), 8 + 12 * g, 13 - 6 * g); a.done()
    M = Who(SG, a, dict(lid=.10 + .16 * g, brow=.10, knit=-1., look=(0, .05 - .25 * g), open=.55 * (1 - g) + .10, round=.25, smile=-.6, wide=.2), t, sk="s23", group="q", grade=GR, sdir=(.1, -.1, 1.)); it = [M]
    for l, sx, S in (("elder", -1, "L"), ("stout", 1, "R")):
        T_ = "R" if sx < 0 else "L"; b = Act(actor(l), 4.7 * sx, -1.6 + .5 * pull, -38 * sx); b.torso(0, .5 + .5 * g, -.6 * pull, (0, 0, 0), (-10 * pull + 8 * g, 0, 0), (4 + 8 * g, -14 * sx * 0, 0)); b.foot("L", .2, .9, 12).foot("R", .2, -.9, 22); up = lerp(a.p.P["upperarm01." + T_], a.p.P["lowerarm01." + T_], .62); fo = lerp(a.p.P["upperarm01." + T_], a.p.P["lowerarm01." + T_], .30); b.hand(S, (0, 0, 0), (1, -.5, -.3), (-.4, .1, 1), (0, .9, .4), 50, 3, w=up + V3(.55 * sx, .1, .75)); O_ = "R" if S == "L" else "L"; b.hand(O_, (0, 0, 0), (1, -.5, -.3), (-.4, .1, 1), (0, .9, .4), 46, 4, w=fo + V3(.4 * sx, .55, -.6))
        it.insert(0, Who(l, b, dict(lid=.24 + .14 * g, knit=-.8, look=(.35 * sx * -1 * (1 - g), -.05 - .3 * g), smile=-.4, teeth=.5 * pull), t, sk=f"{l}23", group="q", grade=tuple(np.array(GR) * .92), sdir=(.1, -.1, 1.)))
    cam = Cam((-1.4 + 1.3 * k, 1.8, 32 - 6 * k), (0, 2.6 - .4 * g, 0), 46, roll=2 - 2 * k); return scene(cam, street("blaze"), it, t, 24, 1.5, light=(.05, .5, -1.), shadow=STSH, post=lambda im, cam: embers(lampglow(im, cam, [V3(0, G - 4, 12)], 12, .34 * fl, "#ff7a2a"), cam, V3(0, -10, 6), t, 34, 24, 20, 7, .05, .8, -.1))

# ---------------------------------------------------------------- 24 "He gave up the throne,"
def ashes(im, cam, t, n=26, seed=4, col="#cfcac8", dark="#6a666e"): return falling(im, cam, t, n, (0, 6, -2), (24, 18, 16), seed, col, dark, 1.5, .7)
@shot(24)
def s24(t, c):
    D = dur(24); k = ease(t, 0, D); dn = ease(t, .05, .55); off = ease(t, .72, 1.2); top = V3(0, G + 5.75, 3.0); cr = top + V3(0, 2.0 * (1 - dn), -.6 * (1 - dn)); a = Act(actor(SGB), 0, -2.8, 0); a.sink(1., -(a.Ls * .93 + .3)); a.torso(0, 1.0, 0, (0, 0, 0), (20, 0, 0), (24, 0, 0)); a.foot("L", .5, 1.4, 14); a.foot("R", .4, -2.2, 14, pitch=60)
    for S, sx in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.5, -.3), (-.25 * sx * sx, .05, 1), (-1, .1, .1), 26, 6, w=cr + V3(sx * (1.55 + 1.5 * off), .3 - 1.2 * off, -1.0 - 1.4 * off))
    M = Who(SGB, a, dict(lid=.62, look=(0, -.4), knit=-.8, smile=-.45), t, sk="s24", grade=AG, sdir=(-.3, .6, .4)); st_ = Obj(seat(0, 3.0, 0, 4.6, 6.6), at=V3(0, G + 3, 3.0), grade=AG, shadow=True); cam = Cam((1.4 - 1.0 * k, 1.2, 25 - 3.5 * k), (0, -.4, 0), 41, roll=-2 + 2 * k)
    return scene(cam, ruin("ash"), [M, st_, Obj(crownprop(cr, k=1.12), at=cr + V3(0, 0, .6), grade=(.95, .92, .88), shadow=False)], t, 22, 1.4, light=(-.2, .9, .3), shadow=SOFT, post=lambda im, cam: ashes(drain(im, .55), cam, t + 2))

# ---------------------------------------------------------------- 25 "and he walked out of Oyo."
@shot(25)
def s25(t, c):
    D = dur(25); v = 8.4; k = t / D; it = []
    for i, (l, x, z0) in enumerate(((SGB, 0, 8), ("elder", -6.6, 12.5), ("lad", 6.4, 13.0), ("stout", 10.6, 17.0))): a = walk(actor(l), v * t * (1 if i == 0 else .97), x, z0, 180, heavy=1.2, lean=4, cadence=.31 * i, head=(8, 0, 0)); it.append(Who(l, a, {}, t, sk=f"g25{i}", grade=AG, sdir=(-.3, .6, .4)))
    for i, (l, x, z, y) in enumerate((("ma", -11.5, -4, 78), ("tm1", -13.5, -13, 80), ("tw1", 11.8, -7, -78), ("tm3", 13.6, 0, -84), ("tm2", 13.0, -19, -70))): it.append(stander(l, x, z, y, t, i, ("chest", "down", "clasp", "down", "down")[i], dict(lid=.55, look=(0, -.3), smile=-.3), head=(22, 0, 0), sk=f"t25{i}", grade=AG, sdir=(-.3, .6, .4)))
    cam = Cam((.6, 3.2 + 1.5 * k, 44 - 5 * k), (0, 3.4, -20), 47, roll=1 - k); return scene(cam, gateway("ash"), it, t, 40, .8, light=(-.2, .9, .3), shadow=SOFT, post=lambda im, cam: ashes(drain(im, .6), cam, t + 5, 14))

# ---------------------------------------------------------------- 26 "His friends turned back,"
ROAD = lambda name="road", **k: savanna("ash", name, k.pop("plants", (("bare", -34, -70, 34, 1), ("tree", 40, -110, 34, 3), ("tree", -70, -150, 38, 5), ("bare", 60, -60, 28, 7))), **k)
@shot(26)
def s26(t, c):
    D = dur(26); v = 7.6; k = t / D; g = ease(t, .55, 1.0); a = walk(actor(SGB), v * t, 1.8, -1, 0, heavy=1.2, lean=5, head=(8, 0, 0)); it = [Who(SGB, a, dict(lid=.46, look=(0, -.25), knit=-.6, smile=-.35), t, sk="s26", grade=AG, sdir=(-.3, .6, .4))]
    b = Act(actor("stout"), -6.6, -15, 10 + 150 * ease(t, .85, 1.5)); b.torso(*idle(t), 0, (0, 0, 0), (10 * g, 0, 0), (18 * g, 0, 0)); b.stand(.1, .2); hips(b, "L"); b.hand("R", lerp((.25, -.8, .1), (.10, .52, .46), g * (1 - ease(t, 1.0, 1.4))), (1, -.2, -.3), lerp((0, -1, .1), (-.6, .8, 0), g), lerp((1, 0, .2), (0, 0, -1), g), 18, 4); it.append(Who("stout", b, dict(lid=.5, look=(0, -.35), smile=-.4, knit=-.5), t, sk="o26", blur=.4, grade=AG))
    for i, (l, x, z0) in enumerate((("elder", 7.6, -9.5), ("lad", -2.2, -11))): q = walk(actor(l), v * t * .92, x, z0, 0, heavy=1.1, cadence=.3 + .2 * i, head=(8, 0, 0)); it.append(Who(l, q, dict(lid=.44, look=(-.2, -.1), knit=-.4, smile=-.3), t, sk=f"w26{i}", blur=.3, grade=AG))
    cam = Cam((-1.4 + .8 * k, .8, 32 + 4 * k), (.4, 1.6, -2), 47, roll=-1.5 + 1.5 * k); return scene(cam, ROAD(), it, t, 33, 1.1, light=(-.2, .9, .3), shadow=SOFT, post=lambda im, cam: drain(im, .65))

# ---------------------------------------------------------------- 27 "one by one,"
@shot(27)
def s27(t, c):
    D = dur(27); v = 6.6; k = t / D; r = ease(t, .10, .40); a = walk(actor(SGB), v * t, 1.5, .6, 78, heavy=1.2, lean=5, head=(12, 0, 0)); a.done(); M = Who(SGB, a, dict(lid=.55, look=(0, -.3), knit=-.7, smile=-.4), t, sk="s27", group="q", grade=AG, sdir=(-.3, .6, .4)); b = Act(actor("elder"), -4.3, -1.0, 80); b.torso(0, .15, .5 * (1 - r), (0, 0, 0), (8 * (1 - r) + 4, 0, 0), (6 + 12 * r, 0, 0)); b.foot("L", .1, 1.0, 10).foot("R", .1, -.8, 20); sh_ = a.p.P["upperarm01.R"]; b.hand("R", (0, 0, 0), (1, -.4, -.2), lerp((.1, .1, 1), (.1, -.3, 1), r), (0, 1, .1), 12, 6, w=lerp(sh_ + V3(-1.3, .9, .4), b.shoulder("R") + b.F @ V3(-.2, -1.6 - 1.4 * ease(t, .6, 1.1), 3.6), r)); down(b, "L")
    it = [Who("elder", b, dict(lid=.5, look=(0, -.1), knit=-.8, smile=-.4), t, sk="e27", group="q", grade=AG, sdir=(-.3, .6, .4)), M]; q = walk(actor("lad"), 6 * t, -12.5, -9, -100, heavy=1.1, head=(14, 0, 0)); it.append(Who("lad", q, dict(lid=.5), t, sk="l27", blur=.6, grade=AG))
    cam = Cam((1.0 + 3.0 * k, 3.4, 33), (.8 + 3.6 * k, 2.4, 0), 45, roll=1 - k); return scene(cam, ROAD(), it, t, 26, 1.4, light=(-.2, .9, .3), shadow=SOFT, post=lambda im, cam: drain(im, .72))

# ---------------------------------------------------------------- 28 "until he was walking alone."
def footprints(z0, z1, x=0., n=60):
    """A line of prints behind him in the dust."""
    def f(im, cam):
        im = np.ascontiguousarray(im).astype(np.float32); zs = np.linspace(z0, z1, max(2, int(abs(z1 - z0) / 3.6)))
        for i, z in enumerate(zs):
            q = cam.proj(np.array([[x + .55 * (1 if i % 2 else -1), G + .02, z]]))[0]
            if q[2] > 6: s_ = cam.f / q[2]; cv2.ellipse(im, ((float(q[0]), float(q[1])), (float(max(1.5, s_ * .62)), float(max(1., s_ * 1.5 * .16))), 0.), (.36, .33, .33), -1, cv2.LINE_AA)
        return im
    return f
@shot(28)
def s28(t, c):
    D = dur(28); k = ease(t, -.3, D + .3); v = 7.6; z0 = -26; a = walk(actor(SGB), v * t, 0, z0, 180, heavy=1.2, lean=6, head=(10, 0, 0)); cam = Cam((-3.0 + 2 * k, 5.0 + 7.0 * k, 22 + 5 * k), (0, 3.0 - 1.0 * k, -40), 46, roll=1 - k)
    return scene(cam, ROAD("alone", plants=(("bare", -30, -96, 40, 1), ("tree", 66, -210, 40, 3))), [Who(SGB, a, {}, t, sk="s28", grade=(1.08, .96, .96), sdir=(-.3, .6, .4))], t, 60, .7, light=(.5, .5, .5), shadow=SOFT, mid=footprints(14, z0 - v * t), post=lambda im, cam: birds(drain(im, .82, .02), cam, t, 5, 6, (-20, 70, -260), (.25, .24, .26)))

# ---------------------------------------------------------------- 29 "He never came home."
@shot(29)
def s29(t, c):
    D = dur(29); k = ease(t, -.2, D + .2); it = [Obj(dais(0, -9, 15, 9, 3, .8), at=V3(0, G + 1, -9)), Obj(seat(0, -9, 2.5, 4.6, 6.6), at=V3(0, G + 4, -9)), Obj(crownprop(V3(.1, G + 7.95, -8.6), rot(Y, 14) @ rot(Z, 4), 1.12), at=V3(0, G + 8.4, -8.3), shadow=False)]
    it.append(Obj([box(V3(-9.5, G + .5, 1.5), (13, .8, .8), "bark_d", rot(Y, 24)), box(V3(10.5, G + .5, -3), (12, .7, .7), "bark_d", rot(Y, -34))], at=V3(0, G + .5, 0))); cam = Cam((4.5 - 4.5 * k, 1.0 + .6 * k, 36 - 7 * k), (0, 2.6, -8), 44, roll=1.5 - 1.5 * k)
    return scene(cam, ruin("morn", bushes=420), it, t, 38, 1.0, light=(-.6, .5, .5), shadow=LOWSUN, mid=lambda im, cam: dust(im, cam, [(-10 + 24 * u, 2 - 3 * i, u * .8, i) for i in range(5) for u in [((t * .5 + i * .21) % 1)]], "#e6c6a0"), post=lambda im, cam: drain(falling(im, cam, t + 3, 12, (0, 4, -4), (30, 14, 14), 6, "#b8944e", "#5a4a30", 2.6), .25))

# ================================================================ E: the thunder
# ---------------------------------------------------------------- 30 "But the people who loved him said"
def gather(t, f, up): 
    it = [Obj(campfire(0, 0, 1.15), at=V3(0, G + .6, 0), shadow=False, grade=(1.1, .8, .6))]; W_ = (("ma", -7.0, .6, 74), ("tm3", -4.6, -6.4, 38), ("tw1", 3.8, -6.8, -30), ("tm2", 7.4, .4, -72))
    for i, (l, x, z, y) in enumerate(W_): a = stander(l, x, z, y, t, i, ("chest", "down", "clasp", "down")[i], dict(lid=.34 - .12 * up, look=(0, .35 * up - .2 * (1 - up)), smile=.1 * up, brow=.03 * up, open=.12 * up * (i % 2)), head=(10 - 38 * up, (10 * (1 if x < 0 else -1)) * (1 - up), 0), sk=f"n30{i}", grade=tuple(np.array((1.0, .72, .62)) * (.80 + .05 * math.sin(t * 17 + i)) + .4 * f), sdir=(-.5 * np.sign(x), -.2, .7)); it.append(a)
    return it
@shot(30)
def s30(t, c):
    D = dur(30); k = ease(t, 0, D); up = ease(t, .85, 1.2); f = .8 * flicker(t, (.80,)); cam = Cam((-2.2 + 2 * k, .6, 40 - 4 * k), (0, 2.6 + 1.6 * up, -2), 46, roll=1.5 - 1.5 * k)
    return scene(cam, street("night"), gather(t, f, up), t, 36, 1.0, light=(-.3, .8, -.3), shadow=MOON, pre=lambda im, cam: lightup(anvil(im, cam, t, f, 6, 20, (210, 380), (-460, -330), 420, 1.2, col="#4a5478", dark="#161c38"), f, .5), post=lambda im, cam: embers(lampglow(flame(im, cam, V3(0, G + .9, .2), t, 1.0, 5), cam, [V3(0, G + 3, 0)], 7, .5 + .04 * math.sin(t * 19), "#ff9a4a"), cam, V3(0, G + 2, 0), t, 24, 2.5, 15, 3, .05))

# ---------------------------------------------------------------- 31 "he isn't gone."
@shot(31)
def s31(t, c):
    D = dur(31); k = ease(t, 0, D); f = .9 * flicker(t, (.48,)); g = ease(t, .2, .8); a = Act(actor("ma"), 0, 0, 16); a.torso(*idle(t), 0, (0, 0, 0), (-4 * g, 0, 0), (-10 * g, -4, 0)); a.stand(.1); tochest(a, "L", -.32); down(a, "R"); a.done(); hd = a.sh["head"]
    M = Who("ma", a, dict(lid=.36 - .06 * g, smile=.85 * g, open=.16 * said(t, ((.05, .2), (.28, .55))), look=(-.05, .35 * g), brow=.03 * g), t, sk="m31", grade=tuple(np.array((1.0, .74, .64)) * .9 + .45 * f), sdir=(-.5, .1, .7)); it = [stander("tw1", 6.6, -5, -20, t, 2, "clasp", dict(lid=.3, look=(0, .3), smile=.3), head=(-14, 0, 0), sk="t31", blur=.9, grade=tuple(np.array((.8, .6, .6)) + .3 * f))]
    cam = Cam(hd + V3(1.4 - 1.0 * k, -.6, 17 - 3 * k), hd + V3(.15, -.9, 0), 41, roll=2 - 2 * k); return scene(cam, street("night"), it + [M], t, 15, 1.7, light=(-.3, .8, -.3), shadow=MOON, pre=lambda im, cam: lightup(im, f, .5), post=lambda im, cam: lampglow(im, cam, [V3(-7, G + 1, 6)], 7, .35, "#ff9a4a"))

# ---------------------------------------------------------------- 32 "He is the thunder."
def giant(t, up, f):
    """Sango as the storm: the pose of a man with a double axe raised, built out of cloud. Returns the puffs and the points that matter."""
    a = Act(actor(SG), 0, 0, 6); a.torso(.1 * math.sin(t * 1.4), 0, 0, (0, 0, 0), (-4, 0, 0), (4, 0, 0)); a.stand(.4); h, d = a.grip("R", (.52, .72 + .10 * up, .20), (.10, 1, .1), (.2, .2, 1), pole=(1, -.4, -.4)); a.hand("L", (.60, -.30, .5), (1, -.3, -.3), (.2, .3, 1), (0, 1, 0), 20, 6); a.done(); K_ = 15.; org = V3(-4, 128, -420); W3 = lambda p: org + (np.asarray(p, float) - V3(0, 1.2, 0)) * K_; P = []; g = np.random.default_rng(5)
    def limb(p, q, r0, r1, n, li):
        for i in range(n): u = (i + .5) / n; j = g.normal(0, .16, 3); P.append((W3(lerp(p, q, u) + j * [1, 1, .3]) + V3(1.6 * math.sin(t * 1.2 + i), 1.2 * math.sin(t * 1.5 + i * 2), 0), lerp(r0, r1, u) * K_ * 1.16, int(g.integers(0, 999)), li + .10 * math.sin(i * 1.7)))
    B = a.p.P; hd = a.sh["head"]; limb(B["root"] - Y * 3.0, B["neck01"] - Y * 1.0, 2.7, 1.9, 9, .55); [limb(B["neck01"] + V3(sx * .5, -.6, 0), B["upperarm01." + S], 1.2, 1.2, 3, .6) for S, sx in (("L", 1), ("R", -1))]
    for S in "LR": limb(B["upperarm01." + S], B["lowerarm01." + S], 1.05, .85, 5, .62); limb(B["lowerarm01." + S], B["wrist." + S], .85, .68, 5, .68); limb(B["wrist." + S], B["wrist." + S] + V3(0, .4, 0), .75, .7, 2, .72)
    limb(hd - Y * .9, hd + Y * .5, 1.05, 1.1, 4, .80); top = h + d * 5.2; limb(h - d * 3.0, top, .30, .34, 16, .70); X_ = nrm(np.cross(d, Z)); [limb(top + X_ * sg * u - d * w, top + X_ * sg * u + d * w, .46, .46, n, .92) for sg in (-1, 1) for u, w, n in ((.7, .45, 3), (1.4, .8, 4), (2.1, 1.35, 6), (2.7, 1.75, 7))]
    crown = [W3(hd + V3(math.sin(q) * 1.15, 1.35 + .1 * math.cos(q), math.cos(q))) for q in np.linspace(-1.35, 1.35, 7)]; eyes = [W3(hd + V3(sx * .40 + .05, .02, 1.1)) for sx in (-1, 1)]; return P, crown, eyes, W3(top)
def stormking(im, cam, t, up, f, seen=1.):
    P, cr, ey, top = giant(t, up, f); hot = np.array(bgr("#ffe9d2"), float); m = lambda c, q: "#%02x%02x%02x" % tuple(int(v) for v in (np.array(bgr(c), float) * (1 - q) + hot * q)[::-1]); im = smoke(im, cam, P, m("#8d93b4", .75 * f), m("#2c3354", .35 * f), True, seen); im = np.ascontiguousarray(im).astype(np.float32); e = .55 + .45 * max(f, .5 + .5 * math.sin(t * 9))
    q = np.array([onscreen(cam, p) for p in cr]); s_ = cam.f / q[0][2] * 15
    for i in range(7): x, y = q[i][:2]; L = s_ * (1.25 - .16 * abs(i - 3)); cv2.polylines(im, [np.round(np.array([(x - s_ * .12, y), (x + s_ * .04 * (-1) ** i, y - L * .5), (x - s_ * .05 * (-1) ** i, y - L * .55), (x, y - L)]) * 8).astype(np.int32)], False, tuple(np.array([.72, .92, 1.]) * e), 6, cv2.LINE_AA, 3)
    cv2.polylines(im, [np.round(q[:, :2] * 8).astype(np.int32)], False, tuple(np.array([.72, .92, 1.]) * e), 9, cv2.LINE_AA, 3)
    for i, p in enumerate(ey): x, y = onscreen(cam, p)[:2]; sx = -1 if i == 0 else 1; cv2.fillPoly(im, [np.round(np.array([(x - s_ * .20, y + s_ * .05 * sx), (x, y - s_ * .13), (x + s_ * .20, y - s_ * .05 * sx), (x, y + s_ * .07)]) * 8).astype(np.int32)], (1., .98, .95), cv2.LINE_AA, 3)
    return lampglow(im, cam, ey, 6, .16 * e, "#cfe0ff"), top
@shot(32)
def s32(t, c):
    D = dur(32); k = ease(t, -.1, D + .1); hit = .82; f = max(.7 * flicker(t, (.10,)), flicker(t, (hit, hit + .3, hit + .62))); up = pop(t, .35, .8); cam = Cam(V3(1.5 - 1.5 * k, -4.6, 40 - 4 * k) + jitter(t, [hit], .5), (0, 22.0, -40), 63, roll=-2 + 2 * k); it = []
    for i, (l, x, z, y) in enumerate((("ma", -5.6, -4, 176), ("tm3", -1.4, -8, 186), ("tw1", 3.4, -5, 180), ("tm2", 8.0, -9, 172))): it.append(stander(l, x, z, y, t, i, (lambda q: [q.hand(S, (.42, .52, .30), (1, -.2, -.3), (.2, 1, .1), (0, .1, 1), 8, 9) for S in "LR"][:0]) if i in (1, 2) else "down", {}, head=(-24, 0, 0), sk=f"b32{i}", grade=tuple(np.array((.34, .38, .58)) + .5 * f), sdir=(.1, .5, -.8)))
    def pre(im, cam):
        im = anvil(im, cam, t, .6 * f, 9, 34, (60, 330), (-560, -500), 640, 1.5, col="#3c4468", dark="#12172e"); im, top = stormking(im, cam, t, up, f); q = onscreen(cam, top); a_ = f if t >= hit else 0; im = bolt(im, int(q[0]), int(q[1]), 1500, 12, a_, 15, 300); im = bolt(im, int(q[0]) + 20, int(q[1]), 1420, 37, a_ * .8, 10, 940); return lightup(im, f, .35)
    return scene(cam, savanna("night", "storm", (), stars=False, moon=None), it, t, 60, .7, light=(0, .5, .9), shadow=MOON, pre=pre, post=lambda im, cam: white(rain(im, t, .5, .2), .5 * (hit <= t < hit + .05)))

# ---------------------------------------------------------------- 33 "And from Nigeria"
def drummer(look, x, z, yaw, t, s=0, blur=0., red=True):
    b = math.sin(t * 2 * math.pi * 2.35 + s); a = Act(actor(look), x, z, yaw); a.torso(.25 * math.sin(t * 7.4 + s), .25 + .15 * abs(b), 0, (0, 0, 0), (6, 6 * b, 3 * b), (-4, 0, 6 * b)); a.stand(.25, .2); c = a.o + a.F @ V3(0, 1.75, 2.6); d = a.F @ nrm(V3(1, .12, 0)); m = batadrum(c, d, .95, red)
    a.hand("L", (0, 0, 0), (1, -.5, -.4), (-1, -.1, .5), (-1, 0, 0), 12, 7, w=c + d * (2.9 + 1.1 * max(0, b)) + a.F @ V3(0, .1, .1)); a.hand("R", (0, 0, 0), (1, -.5, -.4), (-1, -.1, .5), (-1, 0, 0), 12, 7, w=c - d * (3.0 + 1.1 * max(0, -b)) + a.F @ V3(0, .1, .1)); m.append(tube([a.o + a.F @ V3(1.6, 1.9, 1.9), a.o + a.F @ V3(1.0, 5.6, 1.1), a.sh["upperarm01.L"] + Y * .55, a.sh["upperarm01.R"] * .5 + a.sh["upperarm01.L"] * .5 + a.F @ V3(0, .5, -1.2), a.sh["upperarm01.R"] + Y * .55 , a.o + a.F @ V3(-1.0, 5.6, 1.1), a.o + a.F @ V3(-1.6, 1.9, 1.9)], .10, "wht", "spear", 8))
    return Who(look, a, dict(lid=.30, smile=.75, open=.25 + .1 * b, look=(0, 0)), t, extra=m, sk=f"d{look}{s}", blur=blur, sdir=(.6, .5, .6))
def dancer(look, x, z, yaw, t, s=0, axe_=False, blur=0., up=1.):
    a = dance(actor(look), x, z, yaw, t, s, up=up); ex = []
    if axe_: h, d = a.grip("R", (.36, .72 + .10 * math.sin(t * 7), .22), (.12 * math.sin(t * 7), 1, .1), (.2, .2, 1), pole=(1, -.4, -.4)); ex = oshe(h, d, a.F @ X, .72, 2.4, 3.6)
    return Who(look, a, dict(lid=.32, smile=.85, open=.30, look=(0, .05)), t, extra=ex, sk=f"n{look}{s}", blur=blur, sdir=(.6, .5, .6))
@shot(33)
def s33(t, c):
    D = dur(33); k = ease(t, 0, D); it = [dancer("priest", 0, 1.5, 8 + 26 * math.sin(t * 3), t, 1, True), drummer("dr1", -7.8, -4.0, 26, t, 0), drummer("dr2", 7.8, -4.4, -26, t, 2, red=False)]
    cam = Cam((2.4 - 2.2 * k, -.4, 38 - 4 * k), (0, 2.4, -1), 46, roll=2 - 2 * k); return scene(cam, lagos("day"), it, t, 36, 1.0, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, [(q, 2, (t * 1.4 + i * .3) % 1 * .7, i) for i, q in enumerate((-2, 0, 2))], "#d8b088"))

# ---------------------------------------------------------------- 34 "to Brazil,"
@shot(34)
def s34(t, c):
    D = dur(34); k = ease(t, 0, D); it = []
    for i, (l, x, z, w0) in enumerate((("br1", 0, 2.0, 0), ("br2", -8.2, -4.0, 60), ("br3", 8.0, -4.4, -70))):
        y = w0 + 150 * (t - .7) * (1 if i != 1 else -1) if i else 42 - 78 * t / D + 62 * math.cos(math.pi * t / D); a = Act(actor(l), x, z, y); b = math.sin(t * 7.4 + i); a.torso(.25 * b, .3 + .15 * abs(b), 0, (0, 0, 3 * b), (-2, 0, -3 * b), (-6, 0, 3 * b)); a.stand(.1, .3 * b); [a.hand(S, (.58, -.18 + .10 * b * (1 if S == "L" else -1), .30), (1, -.2, -.2), (.7, .1, .6), (0, 1, .1), 12, 7) for S in "LR"]; it.append(Who(l, a, dict(lid=.34, smile=.85, open=.25), t, sk=f"z34{i}", blur=0 if i == 0 else .3, sdir=(.6, .5, .6)))
    cam = Cam((-2.4 + 2.2 * k, .6, 40 - 4 * k), (0, 1.8, -1), 46, roll=-2 + 2 * k); return scene(cam, bahia("day"), it, t, 38, 1.0, light=SUN, shadow=SH, post=lambda im, cam: falling(im, cam, t + 1, 26, (0, 9, -2), (26, 20, 14), 5, "#fdf8ee", "#c0322a", 3.0, .8))

# ---------------------------------------------------------------- 35 "people still call his name."
@shot(35)
def s35(t, c):
    D = dur(35); k = ease(t, 0, D); g = pop(t, .15, .5); f = .7 * flicker(t, (.95,)); a = Act(actor("priest"), 0, 1.0, -8); a.torso(*idle(t), 0, (0, 0, 0), (-8 * g, 0, 0), (-16 * g, 4, 0)); a.stand(.2, .2); h, d = a.grip("R", lerp((.30, -.1, .5), (.22, .92, .16), min(1, g)), (.02, 1, .1), (.2, .2, 1), pole=(1, -.3, -.4)); a.hand("L", lerp((.3, -.6, .3), (.60, .66, .20), min(1, g)), (1, -.2, -.3), (.3, 1, .1), (0, .1, 1), 8, 11)
    M = Who("priest", a, dict(lid=.28, open=.55 * said(t, ((.35, .75), (.85, 1.25))) + .1, smile=.4, look=(0, .3)), t, sk="p35", extra=oshe(h, d, a.F @ X, .82, 2.6, 3.8), sdir=(.5, .4, .7), grade=tuple(np.array(DG) + .35 * f)); it = []
    for i, (l, x, z, y) in enumerate((("br1", -7.4, -3.5, 14), ("dr1", 7.2, -3.8, -14), ("dr2", -4.2, -9.0, 6), ("br2", 4.6, -9.4, -8), ("br3", 12.5, -8.5, -16), ("tm3", -12.6, -8.5, 16))): b = dance(actor(l), x, z, y, t * .8, i, up=1.); it.append(Who(l, b, dict(lid=.30, smile=.7, open=.35 * said(t, ((.35, .75), (.85, 1.25))) + .08, look=(0, .3)), t, sk=f"c35{i}", blur=.3, sdir=(.5, .4, .7), grade=tuple(np.array(DG) + .35 * f)))
    cam = Cam((-1.8 + 1.6 * k, -1.4, 34 - 3 * k), (0, 4.6, -1), 48, roll=2 - 2 * k); return scene(cam, savanna("dusk", "call", (("tree", -46, -90, 40, 2), ("tree", 50, -110, 44, 4))), it + [M], t, 33, 1.0, light=(.4, .5, .4), shadow=LOWSUN, pre=lambda im, cam: lightup(bolt(anvil(im, cam, t, f, 6, 18, (170, 330), (-460, -330), 420, 1.0, col="#8a5a72", dark="#3a2444"), 770, -20, 900, 15, f, 10), f, .4))

# ================================================================ F: the question
# ---------------------------------------------------------------- 36 "So did he lose everything?"
@shot(36)
def s36(t, c):
    D = dur(36); k = ease(t, 0, D); a = onground(SGB, 0, 0, 14, .05 * math.sin(t * 2), 26, (20, 0, 0), out=1.4, reach=.62); [a.hand(S, (0, 0, 0), (1, -.5, -.3), (-.5, -.45, 1), (0, 1, .1), 34, 4, w=a.o * [1, 0, 1] + a.F @ V3((1 if S == "L" else -1) * 1.0, 0, 4.4) + V3(0, G + 4.0, 0)) for S in "LR"]; a.done(); hd = a.sh["head"]
    M = Who(SGB, a, dict(lid=.50, look=(0, -.4), knit=-.9, smile=-.4), t, sk="s36", grade=(1.0, .98, 1.04), sdir=(-.3, .7, .3)); cam = Cam((3.6 - 2.6 * k, -2.0, 29 - 6 * k), (0, -3.6, 0), 43, roll=-1.5 + 1.5 * k)
    return scene(cam, ROAD(), [M], t, 26, 1.3, light=(-.2, .9, .3), shadow=SOFT, post=lambda im, cam: rain(drain(im * .86, .74), t, .55 * ease(t, .4, 1.6), .10, 2))

# ---------------------------------------------------------------- 37 "Or did he become the one thing"
@shot(37)
def s37(t, c):
    D = dur(37); k = ease(t, 0, D); g = ease(t, .10, .75); f = flicker(t, (.98,)); a = Act(actor(SGB), 0, 0, 8); a.torso(*idle(t), 0, (0, 0, 0), (6 - 12 * g, 0, 0), (22 - 44 * g, 0, 0)); a.stand(.2); down(a, "L"); down(a, "R"); a.done(); hd = a.sh["head"]
    M = Who(SGB, a, dict(lid=.55 - .25 * g, look=(0, -.3 + .65 * g), knit=-.8 * (1 - g), smile=-.3 + .45 * g, open=.08 * g), t, sk="s37", grade=tuple(np.array((.74, .76, .88)) + .55 * f), sdir=(-.3, .8, .2)); cam = Cam(hd + V3(2.4 - 2.0 * k, -2.2, 16.5 - 2.5 * k), hd + V3(0, -.35, 0), 42, roll=-3 + 3 * k)
    return scene(cam, ROAD(), [M], t, 15, 1.7, light=(-.2, .9, .3), shadow=SOFT, pre=lambda im, cam: lightup(stormring(im, cam, t, f, 4, 70, (150, 340), k=1.1, col="#8c8ea2", dark="#3a3c50", speed=2.), f, .5), post=lambda im, cam: rain(drain(lightup(im, .3 * f), .5), t + 2, .7, .10, 2))

# ---------------------------------------------------------------- 38 "nobody can touch?"
@shot(38)
def s38(t, c):
    D = dur(38); k = ease(t, 0, D); up = ease(t, .10, .70); H1 = (.42, 1.02, 1.62); f = flicker(t, H1); gl = ease(t, .4, 2.0); a = Act(actor(SGB), 0, 0, 176); w = .04 * math.sin(t * 19) * up; a.torso(0, .1 - .1 * up, 0, (0, 0, 0), (-8 * up, 0, 0), (-18 * up, 0, 0)); a.foot("L", .5, .3, 16).foot("R", .5, -.3, 16); [a.hand(S, lerp((.30, -.84, .1), (.74, .66 + w, .06), up), (1, -.2, -.3), lerp((0, -1, .1), (.6, .8, .1), up), lerp((1, 0, .2), (0, .1, 1), up), 10, 12) for S in "LR"]; a.done()
    M = Who(SGB, a, {}, t, sk="s38", grade=tuple(np.array((.60, .62, .80)) * (1 - .4 * gl) + 1.0 * gl * np.array((1., 1.02, 1.15)) + .8 * f), sdir=(0, .6, -.8)); hands = [a.p.P["wrist." + S] + Y * .9 for S in "LR"]; cam = Cam(V3(-2 + 2 * k, -5.0, 34 - 3 * k) + jitter(t, H1, .35), (0, 5.0, 0), 50, roll=3 - 3 * k)
    def pre(im, cam): im = stormring(im, cam, t, f, 8, 84, (110, 380), k=1.3, col="#5a5f86", dark="#1a1f3a", speed=3.); im = bolt(im, 180, -20, 1240, 14, f * (t < 1.0 or t > 1.6), 10); im = bolt(im, 930, -20, 1200, 28, f * (t > .95), 11); return lightup(im, f, .45)
    def post(im, cam):
        for i, (T0, S) in enumerate(zip(H1, (1, 0, 1))): q = onscreen(cam, hands[S]); b = flicker(t, (T0,)); im = bolt(im, int(q[0]) + (90 if i % 2 else -90), -20, int(q[1]), 51 + i, b, 13, int(q[0]))
        im = lampglow(im, cam, [a.sh["head"], a.o + Y * 2], 6 + 3 * gl, .26 * gl + .16 * f, "#cfe0ff"); return white(rain(im, t, .8, .12), .45 * any(T0 <= t < T0 + .04 for T0 in H1) + .6 * ease(t, D - .22, D))
    return scene(cam, savanna("night", "storm", (), stars=False, moon=None), [M], t, 33, .8, light=(0, .5, .9), shadow=MOON, pre=pre, post=post)

# ---------------------------------------------------------------- 39 "Never test your power"
@shot(39)
def s39(t, c):
    D = dur(39); k = ease(t, 0, D); dn = ease(t, .95, 1.55); a = Act(actor(SG), -2.6, 1.0, 172); a.torso(*idle(t), 0, (0, 0, 0), (2, 0, 0), (6 + 4 * dn, -4 + 10 * dn, 0)); a.foot("L", .5, .6, 14).foot("R", .5, -.7, 20); h, d = a.grip("R", lerp((.10, .16, .98), (.20, -.56, .50), dn), lerp((0, .15, 1), (0, -.2, 1), dn), (0, 1, 0), pole=(1, -.6, -.2)); down(a, "L")
    M = Who(SG, a, {}, t, sk="s39", extra=charm(h + d * .3, d, Y, 1.2), sdir=(-.3, .5, -.6), grade=MG); W_ = [V3(-22 + 11 * i, G - 130 + 8, -300 + 53) for i in range(5)]; cam = Cam((2.2 - .8 * k, 13.5 - .5 * k, 25 - 3 * k), (2.2, -13.5, -32), 46, roll=2 - 2 * k)
    return scene(cam, crest("dusk"), [M], t, 34, .7, light=(.5, .5, .4), shadow=LOWSUN, pre=lambda im, cam: lampglow(im, cam, W_, 7, .55, "#ffc06a"), post=lambda im, cam: birds(im, cam, t, 6, 5, (10, -60, -220), (.24, .16, .24)))

# ---------------------------------------------------------------- 40 "on your own house."
@shot(40)
def s40(t, c):
    D = dur(40); k = ease(t, 0, D); g = ease(t, .15, .7); a = Act(actor(SG), .6, .4, 6); a.torso(*idle(t), .0, (0, 0, 0), (8, 0, 0), (18 - 6 * g, -18 + 6 * g, 4)); a.stand(.2, .1); it = []; b = Act(actor("boy"), -4.4, 2.2, 58); b.torso(.1 * math.sin(t * 5), .15 * abs(math.sin(t * 5)), 0, (0, 0, 0), (-6, 0, 0), (-26, 6, 0)); b.stand(.1); b.hand("L", (.20, .62, .62), (1, -.3, -.3), (0, .8, .7), (0, -.1, 1), 8, 9); b.hand("R", (.28, .52, .66), (1, -.3, -.3), (0, .8, .7), (0, -.1, 1), 8, 9)
    e = Act(actor("girl"), 4.6, 1.8, -52); e.torso(*idle(t, 1), 0, (0, 0, 0), (-4, 0, 0), (-24, 0, 4)); e.stand(.1); e.hand("R", (.10, .30, .66), (1, -.4, -.2), (-.1, .6, .9), (0, .4, -1), 16, 5); down(e, "L"); h, d = a.grip("R", (.36, -.36, .42), (.1, 1, .25), (.3, -.1, 1), pole=(1, -.6, -.3)); a.hand("L", (0, 0, 0), (1, -.5, -.3), (-.1, -.3, 1), (0, 1, .1), 14, 7, w=e.sh["head"] + V3(-.35, 1.55, -.5))
    it += [Who("boy", b, dict(lid=.18, smile=.85, open=.25, look=(.1, .4)), t, sk="b40", grade=MG, sdir=(.6, .4, .6)), Who("girl", e, dict(lid=.22, smile=.8, open=.12, look=(-.1, .4)), t, sk="g40", grade=MG, sdir=(.6, .4, .6)), stander("wife1", -9.2, -5.4, 30, t, 1, "clasp", dict(lid=.34, smile=.55, look=(.2, 0)), sk="v40", blur=.5, grade=MG), stander("wife2", 9.8, -6.0, -30, t, 2, "hips", dict(lid=.34, smile=.5, look=(-.2, 0)), sk="w40", blur=.5, grade=MG)]
    M = Who(SG, a, dict(lid=.36, smile=.7 * g, look=(-.2 + .5 * ease(t, .9, 1.1), -.35)), t, sk="s40", extra=charm(h + d * .3, d, V3(-.8, 0, .5), .95), grade=MG, sdir=(.6, .4, .6)); cam = Cam((-1.6 + 1.4 * k, .8, 33 - 4.5 * k), (.2, 1.8, 0), 45, roll=1.5 - 1.5 * k)
    return scene(cam, yard("dusk"), it + [M], t, 30, 1.2, light=(.5, .5, .4), shadow=LOWSUN, post=lambda im, cam: lampglow(im, cam, [V3(-18, G + 12, -90), V3(18, G + 12, -90)], 10, .35, "#ffc06a"))
