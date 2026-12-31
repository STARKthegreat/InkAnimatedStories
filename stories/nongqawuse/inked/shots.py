"""The shots. Times inside a shot are seconds since its cut."""
from inkedkit import *
from inkedkit import mh
from inkedkit.mh import euler
from sets import *
from things import *
from herd import *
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
MOVES = {}                                                           # filled in at the end of the file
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
DG, MG, KG, RG, AG = (1.02, .84, .82), (.80, .92, 1.10), (.62, .60, .86), (1.10, .62, .60), (.88, .88, .92)          # dusk, the misty river, before dawn, the red sky, afterwards. (Colours are r, g, b.)
GG = (1.06, .98, .84); SK = (.90, .92, .82)                          # evening gold, the sick year
def jitter(t, T0, amp=.5): d = sum(math.exp(-(t - a) * 9) * (t >= a) for a in T0); return np.array([math.sin(t * 91) * d, math.cos(t * 77) * d, 0]) * amp
def warm(g, f): return tuple(np.array(g) + np.array([.30, .32, .36]) * f)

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



def onscreen(cam, p): return cam.proj(np.asarray(p, float)[None])[0]
def orbit(at, az, y, d): return np.asarray(at, float) * [1, 0, 1] + V3(math.sin(math.radians(az)) * d, y, math.cos(math.radians(az)) * d)
def drain(im, amt=.75, lift=0.):
    """Take the colour out of the picture."""
    g = im @ np.array([.11, .59, .30], np.float32); return np.clip(im * (1 - amt) + (g[..., None] * np.array([1.02, 1., .98], np.float32) + lift) * amt, 0, 1)
def hug(a, S, w, d=(0, 0, 1), curl=16): return a.hand(S, (0, 0, 0), (1, -.3, -.5), d, (0, 1, .2), curl, 6, w=np.asarray(w, float))
def cow3(x, z, yaw, t, sd=0, coat=0, y=0., neck=0., head=0., turn=0., pitch=0., feet=None, **k): return Beast(CowPose((x, y, z), yaw, pitch, feet, neck=neck + 2.0 * math.sin(t * 1.9 + sd), head=head + 1.5 * math.sin(t * 2.7 + sd * 2), turn=turn + 4 * math.sin(t * 1.1 + sd), tail=math.sin(t * 2.6 + sd * 1.7)), coat, seed=sd, **k)
ALLP = ("w1", "w2", "w3", "w4", "m1", "m2", "m3", "war", "father", "youth", "gran")
def people(P, el=8, pose=None, face=None, down_=0, looks=ALLP): return [(mancard(looks[sd % len(looks)], near_yaw(yw if face is None else face), pose(sd) if pose else ("chest" if sd % 4 == 0 else "stand"), el, down_), V3(x, y, z), .94 + .1 * ((sd * 13) % 10) / 10, bool(sd % 2) and face == 0, 1.) for x, y, z, yw, sd in P]

# ================================================================ A: what happened
HILL = once("hill", lambda: Hill([(0, -330, 120, 330, 210), (-260, -430, 90, 260, 170), (280, -460, 105, 280, 180)], "gold", 3, paths=[[(-10, -118), (12, -180), (-18, -240), (6, -310)]]))
def nation(name="nation", **k): return place(name, "gold", [lambda: HILL.solid, lambda: village([(-120, -262, 1.1, 3, .2), (-92, -300, 1.0, 4, 0), (-150, -310, 1.1, 5, .3), (128, -270, 1.1, 6, -.2), (160, -318, 1.1, 7, -.3), (96, -330, 1., 8, 0)], "gold", HILL)], (), **dict(dict(bushes=150, keep=lambda x, z: abs(x) > 34 or z > 60), **k))
# ---------------------------------------------------------------- 1 "A girl of about fifteen"
LANE = [(-7.2, 92, 22, 0), (7.6, 84, -18, 1), (-8.4, 74, 40, 2), (7.0, 66, -30, 3), (-7.0, 57, 16, 4), (8.4, 49, -46, 0), (-7.6, 41, 30, 5), (7.2, 34, -20, 2), (-8.8, 26, 52, 1), (9.4, 19, -58, 3)]
OUT = scatter(90, (-95, 95, -60, 100), 4, 13, keep=lambda x, z: abs(x) > 14)
@shot(1)
def s1(t, c):
    D = dur(1); e = 1 - (1 - min(1, t / 2.15)) ** 2.1; up = ease(t, 1.35, 1.9)
    a = Act(actor("nong"), 0, 0, 0); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (4 - 3 * up, 0, 0), (20 * (1 - up) - 5 * up, -14 * (1 - up), 0)); down(a, "L"); down(a, "R"); a.stand(.10, .1)
    N = Who("nong", a, dict(lid=.20 + .25 * (1 - up), brow=.02, knit=-.15, look=(0, .1 - .5 * (1 - up))), t, sk="s1", sdir=(-.6, .5, .6), grade=GG, group="n")
    z = lerp(128, 13.8, e).item(); pos = V3(.9 * math.sin(e * 6.5) * (1 - e), G + lerp(4.6, 15.2, ease(e, .55, 1)).item() + .25 * math.sin(t * 19) * (1 - e), z); tgt = V3(.0, lerp(1.5, 6.2, ease(e, .5, 1)).item(), 0); cam = _Cam(pos, tgt, lerp(66, 40, ease(e, .62, 1)).item(), roll=7 * math.sin(e * 7) * (1 - e))
    it = [N]
    for i, (x, zz, yw, co) in enumerate(LANE):
        d = z - zz
        if 8.5 < d < 75: near = ease(26 - d, 0, 16); it.append(cow3(x * (1 + .10 * near), zz, yw + 26 * near * np.sign(-x), t, i, co, neck=-6 + 20 * (i % 2) * (1 - near), turn=-20 * near * np.sign(x), horn=.78, blur=max(0, (17 - d) * .7), grade=GG, sdir=(-.6, .5, .6)))
        elif d >= 75: pass
    def pre(im, cam): L = herd([q for q in OUT if z - q[2] > 20], t); L += [(cowcard(co, near_yaw(yw), "look" if i % 2 else "graze"), V3(x, G, zz), 1., False, 1.) for i, (x, zz, yw, co) in enumerate(LANE) if z - zz >= 75]; return cards(im, cam, L, "#ffdf9e", light=GG)
    return scene(cam, nation(), it, t, lerp(40, 14, e).item(), .8, light=(-.62, .5, .45), shadow=dict(blur=5, dark=.40, col="#2a2430"), pre=pre)
# ---------------------------------------------------------------- 2 "told a whole nation to kill its cattle."
CROWD = scatter(900, (-170, 170, -360, -62), 11, 6.3, h=HILL.h, yaw=lambda x, z, r: 0)
KINE = scatter(150, (-250, 250, -400, -120), 12, 15, h=HILL.h, keep=lambda x, z: abs(x) > 60 or z < -240)
@shot(2)
def s2(t, c):
    D = dur(2); e = ease(t, -.2, D * .92); az = lerp(222, 372, e).item(); a = Act(actor("nong"), 0, 0, 180); br, dr = idle(t); lift = ease(t, .95, 1.55); a.torso(br, dr, 0, (0, 0, 0), (-3 * lift, 0, 0), (-6 * lift, 0, 0)); a.stand(.12, .15)
    [a.hand(S, lerp((.25, -.84, .08), (.80, .42, .38), min(1, lift)), (1, -.2, -.2), lerp((0, -1, .1), (.55, .25, .7), min(1, lift)), (0, .9, .3), 14, 8) for S in "LR"]; w = [(0, 0)]; N = Who("nong", a, dict(lid=.2, open=.12 + .32 * said(t, [(.0, .24), (.3, .7), (.78, 1.2), (1.35, 1.6), (1.65, 1.95)]), knit=.2), t, sk="s2", sdir=(.6, .5, -.2), grade=GG)
    pos = orbit((0, 0, 0), az, lerp(4.2, 13.5, e).item(), lerp(15, 34, e).item()); tgt = V3(0, lerp(5.6, 11.5, e).item(), 0) + V3(0, 0, -20) * ease(e, .72, 1); cam = _Cam(pos, tgt, lerp(46, 52, e).item(), roll=-8 * (1 - e))
    def pre(im, cam): return cards(im, cam, herd(KINE, t) + people(CROWD, face=0), "#ffdf9e", far=900, light=GG)
    return scene(cam, nation(), [N], t, 26, .75, light=(-.62, .5, .45), shadow=dict(blur=5, dark=.40, col="#2a2430"), pre=pre)
# ---------------------------------------------------------------- 3 "And they did."
GONE = scatter(150, (-120, 120, -330, 4), 21, 13.5, h=HILL.h, yaw=lambda x, z, r: r.uniform(-60, 60), keep=lambda x, z: abs(x) < 26 + abs(z) * .5)
@shot(3)
def s3(t, c):
    D = dur(3); u = t / D; cam = _Cam((lerp(-4, 3, u).item(), G + 13 - 3 * u, 40 - 13 * u), (0, 4.5, -40), 50, roll=3 - 5 * u)
    def pre(im, cam):
        L, O = [], []
        for q, (x, y, z, yw, sd) in zip(herd(GONE, t), GONE):
            g = (t - .10 - .62 * (z - 4) / -334 * .8 - .12 * ((sd * 7) % 10) / 10) / .30; al = float(np.clip(1 - g, 0, 1)); L.append(q[:4] + (al,))
            if 0 < g < 2.6: O.append((ghost(q[0]), V3(x, y + 2.2 * max(0, g - .6), z), 1., False, float(np.clip(g * 2, 0, 1) * np.clip(1.4 - g * .55, 0, 1)) * .9))
        return cards(cards(im, cam, L, "#ffdf9e", light=GG), cam, O, amt=0., shadow=0.)
    return scene(cam, nation(), [], t, 60, .5, pre=pre, post=lambda im, cam: drain(im, .45 * ease(t, .5, D)))
# ---------------------------------------------------------------- 4 "But those cattle were already dying."
def sickland(name="sick", **k): return place(name, "sick", [lambda: Hill([(-90, -230, 50, 190, 120), (150, -260, 64, 210, 130)], "sick", 5).solid, lambda: fold(8, -58, 30, 5.2, seed=2, mood="sick", face=.2), lambda: village([(-52, -96, 1.1, 3, .4), (-84, -120, 1.0, 5, .5), (66, -112, 1.1, 6, -.5)], "sick")], (("tree", 40, -90, 18, 2),), **dict(dict(bushes=160), **k))
@shot(4)
def s4(t, c):
    D = dur(4); u = t / D; k = ease(t, .30, 1.5); sh = .10 * math.sin(t * 9) * (1 - k); feet = {S: (-2.6 * k, .1 * k, 66 * k) for S in ("fL", "fR")}
    B = cow3(-4.5, 0, 82, t, 3, 1, y=-3.5 * k + sh, pitch=14 * k, neck=4 + 4 * k, head=14 - 16 * k, feet=feet, grade=SK, eye=.55, group="b", horn=.30); mz = B.p.at("head", (0, 10.4, 11.2)); br = B.p.at("head", (0, 12.0, 9.2))
    a = Act(actor("boy"), mz[0] + 3.0 - .5 * k, mz[2] + .6, -86); lo = 1 - np.clip((br[1] - G) / 13, 0, 1); a.torso(.05 * math.sin(t * 2), .3 + 1.6 * k, -.3, (0, 0, 0), (6 + 22 * k, 0, 0), (10 + 14 * k, 0, 4)); a.foot("L", .35, .9, 10).foot("R", .35, -.8, 16)
    hug(a, "L", B.p.at("head", (-1.0, 10.9, 9.6)), (0, .4, -1)); hug(a, "R", B.p.at("head", (1.05, 10.3, 10.2)), (0, .5, -1)); K = Who("boy", a, dict(lid=.40, knit=-.75, brow=.06, smile=-.4, look=(-.1, -.35)), t, sk="s4", grade=SK, group="b")
    cam = _Cam(orbit((1.5, 0, 0), lerp(-34, 30, .8 * u + .2 * ease(u)).item(), lerp(-3.8, -1.5, u).item(), lerp(52, 40, u).item()), (lerp(-2.0, 1.6, u).item(), lerp(-1.6, -2.6, u).item(), 0), 40, roll=3 - 5 * u); others = [cow3(-24, -30, 40, t, 5, 5, neck=16, head=12, grade=SK, blur=1.2, eye=.6), cow3(24, -36, -40, t, 8, 2, neck=20, head=10, grade=SK, blur=1.6, eye=.6)]
    return scene(cam, sickland(), [B, K] + others, t, 38, .9, light=(-.3, .9, .4), shadow=dict(blur=7, dark=.36, col="#22262c"))
# ---------------------------------------------------------------- 5 "It is 1856,"
SHORE = lambda z: 26 + 22 * np.sin(np.asarray(z) * .010 + .6) + 9 * np.sin(np.asarray(z) * .027)
COASTH = once("coasth", lambda: Hill([(-150, -210, 46, 120, 120), (-230, -420, 74, 190, 190), (-190, -40, 34, 110, 110), (-120, -640, 60, 120, 130)], "day", 7))
CK = scatter(70, (-150, 0, -520, -40), 31, 17, h=COASTH.h, keep=lambda x, z: not (-125 < x < -30 and (-190 < z < -80 or -330 < z < -225)))
def coast(): return place("coast", "day", [lambda: COASTH.solid, lambda: village([(-52, -120, 1.1, 2, 1.2), (-78, -140, 1.0, 3, 1.0), (-60, -158, 1.1, 4, 1.3), (-96, -112, 1.1, 5, .9), (-88, -250, 1.1, 6, 1.), (-60, -268, 1., 7, 1.2), (-110, -276, 1.1, 8, 1.)], "day", COASTH), lambda: fold(-28, -148, 17, 4.2, y=COASTH.h, seed=4, mood="day", face=1.5)], (), bushes=330, keep=lambda x, z: x < SHORE(z) - 16, water=lambda X_, Z_: X_ - (26 + 22 * np.sin(Z_ * .010 + .6) + 9 * np.sin(Z_ * .027)), wild=(), hill=.5)
@shot(5)
def s5(t, c):
    D = dur(5); u = t / D; z = 96 - 92 * (.35 * u + .65 * ease(u, -.3, 1.1)); cam = _Cam((lerp(34, 12, u).item(), G + lerp(74, 42, u).item(), z), (lerp(10, -10, u).item(), G + lerp(2, 12, u).item(), z - 130), 52, roll=lerp(-13, 5, u).item())
    def pre(im, cam): im = surf(im, cam, SHORE, t, -900, z - 20); return cards(im, cam, herd(CK, t, el=8), "#dfe8d8", far=600)
    return scene(cam, coast(), [], t, 120, .3, pre=pre, post=lambda im, cam: birds(im, cam, t, 9, 4, at=(6, G + 40, z - 90), col=(.97, .97, .95)))
# ---------------------------------------------------------------- 6 "in the land of the Xhosa."
HOMEH = once("homeh", lambda: Hill([(0, -300, 74, 260, 170), (-210, -330, 90, 190, 170), (220, -360, 80, 220, 190)], "day", 9, fields=[(-60, -210, 30, 12, .2, "#8a6a42"), (20, -232, 34, 12, -.1, "#a8873c"), (96, -222, 28, 12, -.3, "#7c8c3a")]))
def home(name="home", mood="day", hill=HOMEH, cold=0., **k): return place(name, mood, [lambda: hill.solid, lambda: village([(-26, -44, 1.15, 1, .35), (28, -52, 1.15, 2, -.3), (-54, -84, 1.1, 3, .4), (4, -104, 1.1, 4, 0), (58, -96, 1.1, 5, -.4), (-22, -130, 1.1, 6, .1), (-84, -124, 1.1, 7, .5), (92, -132, 1.1, 8, -.5)], mood, None, cold), lambda: fold(34, -160, 27, 5, seed=3, mood=mood, face=-.4)], (("tree", -46, -66, 16, 3), ("tree", 54, -70, 18, 5)), **dict(dict(bushes=110, keep=lambda x, z: abs(x) > 34 or z < -150), **k))
HK = scatter(16, (16, 52, -180, -142), 5, 9)
@shot(6)
def s6(t, c):
    D = dur(6); u = t / D; cam = _Cam((lerp(-10, 6, u).item(), G + lerp(26, 9.5, ease(u, -.2, 1)).item(), lerp(58, 33, u).item()), (lerp(6, 1, u).item(), G + lerp(6, 9.5, u).item(), -14), 46, roll=lerp(6, -2, u).item())
    a = walk(actor("w4"), 6.5 * t, -9.5, 2, 78, step=6.2, arms="R", clench=30, lean=1); p = pot(0, 0, .72, at=a.sh["head"] + V3(0, 1.75, -.1)); a.hand("L", (0, 0, 0), (1, .2, -.2), (-.2, 1, .1), (0, 0, 1), 14, 6, w=a.sh["head"] + a.F @ V3(1.7, 3.4, .3)); W4 = Who("w4", a, dict(lid=.25, smile=.35), t, extra=p, sk="s6a")
    it = [W4, stander("w2", 13.5, -11, -34, t, 3, "clasp", dict(smile=.3)), stander("gran", 5.2, -17, 12, t, 5, "down", dict(smile=.2, lid=.35)), stander("nomb", -13, -14, 40, t, 7, "hips", dict(smile=.4))]
    return scene(cam, home(), it, t, 34, .8, light=(-.5, .8, .4), shadow=dict(blur=5, dark=.36, col="#26363a"), pre=lambda im, cam: smoke(cards(im, cam, herd(HK, t)), cam, [(V3(4 + 1.5 * i + math.sin(t + i), G + 12 + 4.2 * i + 2 * (t % 1), -104), 1.4 + .8 * i, i, .8) for i in range(6)], "#d6dcd8", "#a6b2b2", False, .5))
# ---------------------------------------------------------------- 7 "They have been fighting for their land for generations."
def warden(look, x, z, yaw, t, up, coat, sd, sk, **k):
    a = Act(actor(look), x, z, yaw); br, dr = idle(t, sd); a.torso(br, dr + .5 * up, .3 * up, (0, 0, 0), (6 * up, -6 * up, 0), (-4 * up, 6 * up, 0)); a.foot("L", .35, 1.5 * up, 12).foot("R", .35, -1.1 * up, 24)
    h, d = a.grip("R", lerp((.44, -.40, .30), (.42, .30, .34), up), lerp((.03, 1, .02), (-.10, 1, .30), up), (1, .2, .1), pole=(1, -.5, -.4)); sp = spear(h - d * 7.5, h + d * 9.5); a.hand("L", lerp((.62, -.55, .30), (.44, -.52, .56), up), (1, -.4, -.4), (-.5, .1, 1), (0, 1, 0), 60); a.done(); hl = a.p.at("wrist.L", a.b.head["wrist.L"]) if False else a.sh["upperarm01.L"] + a.F @ (lerp((.62, -.55, .30), (.44, -.52, .56), up) * (a.La if hasattr(a, "La") else 5.6)); R = a.F @ rot(X, -4) @ rot(Z, 6 - 8 * up); return Who(look, a, dict(dict(lid=.24, knit=.55 * up, open=.0), **k.pop("ex", {})), t, extra=sp + hideshield(hl + a.F @ V3(.2, -.4, 1.1), R, 6.4, 2.35, coat, sd), sk=sk, **k)
RANK = scatter(46, (-70, 70, -120, -26), 41, 9, yaw=lambda x, z, r: 0)
@shot(7)
def s7(t, c):
    D = dur(7); u = t / D; g = dict(grade=DG, sdir=(-.7, .4, .4)); x = track(u, [(0, -13.5), (.30, -11.5), (.44, -1.4), (.64, .8), (.78, 9.6), (1, 10.2)]); z = track(u, [(0, 26), (.3, 23), (.44, 25), (.64, 22.5), (.78, 25), (1, 20)]); cam = _Cam((x + 2.5 * math.sin(u * 7), G + track(u, [(0, 15.5), (.5, 11), (1, 9.0)]), z), (x, G + 12.6, -1), 47, roll=5 * math.sin(u * 9.4))
    it = [warden("gran", -11.5, 0, 8, t, ease(t, .1, .45), 4, 1, "s7a", **g), warden("war", 0, -1, 0, t, ease(t, 1.15, 1.45), 1, 2, "s7b", **g), warden("youth", 11.5, 0, -8, t, ease(t, 2.35, 2.65), 0, 3, "s7c", **g)]
    return scene(cam, place("ridge", "dusk", [lambda: Hill([(-60, -260, 70, 200, 150), (150, -300, 90, 220, 160)], "dusk", 12).solid]), it, t, 23, .9, light=(-.7, .55, .3), shadow=LOWSUN, pre=lambda im, cam: cards(im, cam, people(RANK, face=0, looks=("m1", "m2", "m3", "war", "father", "youth")), "#a8687a", far=170, amt=.8, light=(.62, .50, .62)))
# ---------------------------------------------------------------- 8 "And now a cattle sickness"
@shot(8)
def s8(t, c):
    D = dur(8); u = t / D; H_ = (.42, 1.12); k = sum(math.exp(-max(0, t - a) * 7) * (t >= a) for a in H_); B = cow3(0, 0, 38, t, 2, 4, y=-.35 * k, neck=26 + 10 * k, head=14 - 26 * k, grade=SK, eye=.45, horn=.55, sdir=(-.3, .9, .3)); m = B.p.at("head", (0, 9.8, 11.3)); d = nrm(B.p.Rg["head"] @ Z * [1, 0, 1]) + V3(0, -.12, 0)
    cam = _Cam((lerp(16, 9.5, u).item(), G + lerp(12, 7.6, u).item(), lerp(34, 21, u).item()), (m[0] * .75, m[1] * .8 + .4, m[2] * .5), 40, roll=-5 + 8 * u); P = [(m + d * (1.2 + 7 * (t - a) + .8 * i) + V3(.8 * math.sin(i * 2 + a * 9), -.25 * i * (t - a) + .5 * math.cos(i * 3), 0), (.35 + 1.3 * (t - a)) * (1 - .10 * i), i + int(a * 10), .8) for a in H_ if 0 < t - a < .75 for i in range(5)]; f = max([0.] + [1 - (t - a) / .75 for a in H_ if 0 < t - a < .75])
    return scene(cam, sickland(), [B, cow3(-13, -16, 60, t, 4, 0, neck=34, head=20, grade=SK, blur=1.3, eye=.5), cow3(13, -26, -30, t, 7, 5, neck=30, head=20, grade=SK, blur=1.8, eye=.5)], t, 24, 1., light=(-.3, .9, .4), shadow=dict(blur=7, dark=.36, col="#22262c"), post=lambda im, cam: smoke(im, cam, P, "#d9dcc6", "#a9ae96", False, .62 * f))
# ---------------------------------------------------------------- 9 "has come in on a ship from Europe."
@shot(9)
def s9(t, c):
    D = dur(9); u = t / D; bg = place("sea", "day", bushes=0, wild=(), water=lambda X_, Z_: 0 * X_ + 9., hill=.0, ridge=.0, tint=dict(wat="#4f8a9c", shade="#1f4454")); cam = _Cam((lerp(-26, 14, u).item(), G + lerp(5, 13, u).item() + .5 * math.sin(t * 2.2), lerp(30, 4, u).item()), (lerp(6, 2, u).item(), G + lerp(17, 24, u).item(), -110), 50, roll=5 * math.sin(t * 1.5 + .5) - 2)
    def pre(im, cam): return birds(ship(im, cam, lerp(20, -8, u).item(), -104 + 12 * u, 1.05, t, 180 - 16 * u, .10, "#cfe0de"), cam, t, 7, 5, at=(-4, G + 58, -120), col=(.97, .97, .95))
    return scene(cam, bg, [], t, 100, .35, pre=pre)
# ---------------------------------------------------------------- 10 "One chief had two thousand five hundred cattle."
VALE = scatter(760, (-190, 190, -430, -34), 51, 12.5); LEFT = [q for i, q in enumerate(VALE) if i % 25 == 3]; UP = 44.
KNOLL = {m: once("knoll" + m, lambda m=m: Hill([(0, 8, UP + .3, 46, 40)], m, 14)) for m in ("gold", "sick")}
def vale(mood): return place("vale", mood, [lambda: Hill([(-230, -520, 110, 260, 170), (200, -560, 130, 300, 190)], mood, 15).solid], (), bushes=90, keep=lambda x, z: abs(x) > 60 or z > 40)
def onknoll(im, cam, mood): return np.clip(paint3d(im, cam, [KNOLL[mood].solid], None, lambda d: 26 * .8 * abs(1 / max(d, 3.) - 1 / 26.) * 26 / 6), 0, 1)
@shot(10)
def s10(t, c):
    D = dur(10); e = ease(t, .35, D * .92); a = Act(actor("chief"), 0, 0, lerp(8, -20, e).item(), lift=UP); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (-3, 10 * e, 0), (-3, 8 - 22 * e, 0)); [a.foot(S, sx * .35, .9 * sx, 14, w=None) for S, sx in (("L", 1), ("R", -1))]; hips(a, "L"); h, d = a.grip("R", lerp((.40, -.55, .45), (.62, -.10, .30), e), (.05, 1, .04), (1, .2, .1), pole=(1, -.5, -.4))
    M = Who("chief", a, dict(lid=.30, smile=.45, brow=.03, look=(-.2 * e, 0)), t, extra=[tube([h - d * 9.4, h + d * 2.2], .26, "stock"), ball(h + d * 2.6, .55, "stock_l")], sk="s10", grade=GG, sdir=(-.6, .5, .5), shadow=False); o = V3(0, UP, 0)
    pos = o + orbit((0, 0, 0), lerp(-26, 14, e).item(), lerp(4.5, 19, e).item(), lerp(15, 39, e).item()); cam = _Cam(pos, o + V3(lerp(0, -1.5, e).item(), lerp(6.6, -4.5, e).item(), -10 * e), lerp(42, 54, e).item(), roll=lerp(-6, 2, e).item())
    return scene(cam, vale("gold"), [M], t, 26, .55, pre=lambda im, cam: onknoll(cards(im, cam, herd(VALE, t), "#ffdf9e", far=700, light=GG), cam, "gold"))
# ---------------------------------------------------------------- 11 "A hundred were left."
@shot(11)
def s11(t, c):
    D = dur(11); u = t / D; e = ease(t, .1, 1.1); a = Act(actor("chief"), 0, 0, -20 - 8 * e, lift=UP); br, dr = idle(t, 1); a.torso(br, dr + .5 * e, 0, (0, 0, 0), (8 * e, 10, 0), (4 + 20 * e, -14, 0)); down(a, "L"); h, d = a.grip("R", (.50, -.30 - .15 * e, .42), (.05, 1, .04), (1, .2, .1), pole=(1, -.5, -.4)); M = Who("chief", a, dict(lid=.36 + .2 * e, smile=-.35 * e, knit=-.6 * e, brow=.02), t, extra=[tube([h - d * 9.0, h + d * 2.2], .26, "stock"), ball(h + d * 2.6, .55, "stock_l")], sk="s11", grade=SK, shadow=False); o = V3(0, UP, 0)
    pos = o + orbit((0, 0, 0), 14 + 10 * u, 19 - 6 * u, 39 - 8 * u); cam = _Cam(pos, o + V3(-1.5, -4.5 + 3 * u, -10), 54 - 4 * u, roll=2 - 4 * u); keep = {id(q) for q in LEFT}
    def pre(im, cam):
        L, O = [], []
        for q, p in zip(herd(VALE, t), VALE):
            if id(p) in keep: L.append(q); continue
            g = (t - .06 - .45 * ((p[4] * 7) % 100) / 100) / .30; al = float(np.clip(1 - g, 0, 1))
            if al > 0: L.append(q[:4] + (al,))
            if 0 < g < 2.2: O.append((ghost(q[0]), q[1] + V3(0, 1.8 * max(0, g - .6), 0), 1., False, float(np.clip(g * 2, 0, 1) * np.clip(1.3 - g * .6, 0, 1)) * .8))
        return onknoll(cards(cards(im, cam, L, "#cfd0b0", far=700, light=SK), cam, O, amt=0., shadow=0.), cam, "sick")
    return scene(cam, vale("sick"), [M], t, 30, .55, pre=pre)
# ---------------------------------------------------------------- 12 "Then Nongqawuse says two strangers spoke to her,"
ROWS = [(x + .8 * math.sin(z * 3 + x), z + .9 * math.sin(x * 5), int(abs(x * 7 + z * 13)) % 7) for z in np.arange(-86, 24, 6.5) for x in np.arange(-46, 47, 4.6)]
def crops(t, near=8., ripe=1, keep=None, sway=1.): return [(stalk(i, ripe), V3(x + .25 * sway * math.sin(t * 2.2 + x), G, z), .92 + .05 * (i % 4), bool(i % 2), 1.) for x, z, i in ROWS if keep is None or keep(x, z)]
def field(mood="gold", name="field", **k): return place(name, mood, [lambda: Hill([(-110, -250, 60, 200, 120), (130, -280, 78, 220, 140)], mood, 17).solid, lambda: village([(-40, -128, 1.1, 2, .3), (-70, -140, 1.1, 4, .4), (46, -134, 1.1, 5, -.3)], mood)], (), **dict(dict(bushes=60, keep=lambda x, z: abs(x) > 60 or z < -96), **k))
@shot(12)
def s12(t, c):
    D = dur(12); u = t / D; w = 9 * t
    def flap(a, s): [a.hand(S, (.72 + .15 * math.sin(t * 13 + s), .45 + .40 * math.sin(t * 13 + s + (S == "L")), .22), (1, -.2, -.2), (.4 * (1 if S == "L" else -1) * 1, 1, .2), (0, .1, 1), 10, 9) for S in "LR"]; return a
    a = run(actor("nong"), w, 2.4, -16, 4, step=8, lean=7, arms=False, bounce=.5); flap(a, 0); b = run(actor("nomb"), w * 1.05, -4.6, -13, 8, step=7, lean=7, arms=False, bounce=.6); flap(b, 2)
    it = [Who("nong", a, dict(lid=.24, smile=.6, open=.25, look=(.1, .3)), t, sk="s12a", grade=GG, sdir=(-.6, .5, .5), group="k"), Who("nomb", b, dict(lid=.18, smile=.6, open=.5, look=(.1, .4)), t, sk="s12b", grade=GG, sdir=(-.6, .5, .5), group="k")]; zc = -14 + w; cam = _Cam((lerp(9, -7, u).item(), G + lerp(6.5, 15, u).item(), zc + lerp(27, 33, u).item()), (lerp(-.6, 1.2, u).item(), G + lerp(11.5, 9, u).item(), zc), 53, roll=6 - 10 * u)
    lane = lambda x, z: not (-8 < x < 6.4 and z > -20) or z < -22; cz = cam.pos[2]
    def pre(im, cam): return cards(im, cam, crops(t, keep=lambda x, z: lane(x, z) and z < zc + 2), "#ffdf9e", far=420, light=GG, shadow=.2)
    def post(im, cam): im = cards(im, cam, crops(t, keep=lambda x, z: lane(x, z) and zc + 2 <= z < cz - 7), light=(.86, .78, .62), shadow=0., focus=26, amt=0.); return birds(im, cam, t * 1.6, 13, 8, at=(-4, G + 46 + 22 * t, zc - 170), col=(.14, .15, .20))
    return scene(cam, field(), it, t, 28, .8, light=(-.6, .6, .4), shadow=dict(blur=5, dark=.36, col="#2a2a24"), pre=pre, post=post)
# ---------------------------------------------------------------- 13 "by the river."
def riverside(name="river", **k): return place(name, "misty", [lambda: Hill([(-120, -200, 60, 170, 110), (120, -230, 74, 190, 130)], "misty", 19).solid], (("tree", -42, -80, 26, 2), ("tree", 50, -86, 30, 4), ("bare", 26, -70, 22, 3)), **dict(dict(bushes=240, keep=lambda x, z: z < -64 or z > 4, water=lambda X_, Z_: np.minimum(Z_ + 58 + 3 * np.sin(X_ * .08), -2 - Z_ + 1.5 * np.sin(X_ * .14)), hill=.9), **k))
NOFACE = (.30, .42, .66)
def stranger(n, x, z, yaw, t, arms="down", lift=0., head=(0, 0, 0), **k): return stander(f"str{n}", x, z, yaw, t, n * 3, arms, dict(lid=1., brow=0., knit=0.), head=head, grade=NOFACE, sdir=(0, .4, -1), **k)
def halo(im, cam, P, r, k=.55, col="#e8f6ff"): return lampglow(im, cam, P, r, k, col)
@shot(13)
def s13(t, c):
    D = dur(13); u = t / D; f = ease(t, .15, 1.1); a = Act(actor("nong"), 1.6, 2, 184); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), (0, 8 * (1 - f), 0)); tochest(a, "L"); down(a, "R"); a.stand(.12, .1); b = Act(actor("nomb"), -4.4, 1.2, 176); b.torso(br, dr + .2, 0, (0, 0, 0), (0, 0, 0), (-4, 0, 0)); b.stand(.1, .1); down(b, "R"); b.hand("L", (0, 0, 0), (1, -.4, -.4), (-.6, -.2, .6), (0, .2, 1), 30, w=V3(-1.4, G + 8.2, 1.2))
    cam = _Cam((lerp(12, 3.5, u).item(), G + lerp(9.5, 13.2, u).item(), lerp(30, 19, u).item()), (lerp(-4, .0, u).item(), G + lerp(12, 10.2, u).item(), -24), 48, roll=-5 + 6 * u); S = [stranger(1, -3.4, -66, 4, t, shadow=False), stranger(2, 5.6, -69, -6, t, shadow=False)]
    def pre(im, cam): im = drifting(im, cam, t, "#e6f2f8", .55, 0, 9, (-120, -56), 4, 24, 3.5); return halo(im, cam, [V3(1, G + 11, -72)], 26, .9 * f)
    def mid(im, cam): return im
    def post(im, cam): m = drifting(im, cam, t + 4, "#e2f0f8", .40, 0, 4, (-50, -8), 7, 16, 5.); return m
    bgd = riverside(); items = [Who("nong", a, dict(lid=.2), t, sk="s13a", grade=MG), Who("nomb", b, dict(lid=.2), t, sk="s13b", grade=MG)]
    def ghosts(im, cam):                                          # they come out of the mist
        im2 = stage(im.copy(), cam, S, c["skirts"], 0, 1); im2 = drifting(im2, cam, t, "#e6f2f8", .55, 0, 5, (-66, -56), 9, 10, 3.); return im * (1 - .92 * f) + im2 * .92 * f
    return scene(cam, bgd, items, t, 30, .8, pre=chain_(pre, ghosts), post=post)
# ---------------------------------------------------------------- 14 "Kill the cattle."
@shot(14)
def s14(t, c):
    D = dur(14); u = t / D; p = ease(t, .10, .55)
    def arm(a): a.hand("R", lerp((.30, -.80, .15), (.30, .05, .95), p), (1, -.4, -.2), lerp((0, -1, .2), (.25, .05, 1), p), (0, 1, 0), 36); down(a, "L")
    S = [stranger(1, -3.0, 0, 14, t, arm), stranger(2, 5.4, -4.5, -4, t)]; cam = _Cam((lerp(-9, -2, u).item(), G + lerp(3.0, 6.5, u).item(), lerp(34, 27, u).item()), (lerp(-.8, -.4, u).item(), G + 12.5, 0), 48, roll=-9 + 6 * u)
    H2 = [(x, G, z, yw, sd) for x, y, z, yw, sd in scatter(26, (-60, 60, -110, -46), 61, 15)]
    def pre(im, cam): im = halo(drifting(im, cam, t, "#e6f2f8", .5, 0, 9, (-120, -20), 4, 24, 4.), cam, [V3(1, G + 13, -14)], 20, .85); return cards(im, cam, [(ghost(q[0], "#4f78ac"), q[1] + V3(0, 3, 0), 1.1, False, float(np.clip(1.1 - 1.3 * ease(t, .5 + .02 * i, .8 + .02 * i), 0, 1))) for i, q in enumerate(herd(H2, t))], amt=0., shadow=0.)
    return scene(cam, riverside("riverb", water=None, bushes=120), S, t, 24, .8, light=(0, .5, -1), shadow=dict(blur=9, dark=.35, col="#14263a"), pre=pre, post=lambda im, cam: drifting(im, cam, t + 2, "#e2f0f8", .42, 0, 4.5, (2, 16), 7, 9, 7.))
# ---------------------------------------------------------------- 15 "Stop planting."
@shot(15)
def s15(t, c):
    D = dur(15); u = t / D; L_ = .42; q = min(1, max(0, t - .06) / (L_ - .06)); fall = q * q; th = lerp(78, 4, fall).item() + (6 * math.exp(-(t - L_) * 9) * abs(math.sin((t - L_) * 26)) if t > L_ else 0); b0 = V3(2.8, G + .55 + 2.6 * (1 - fall), 4.4); d = V3(-math.cos(math.radians(th)) * .94, math.sin(math.radians(th)), -.34 * math.cos(math.radians(th))); H = Obj(hoe(b0 + d * 13, b0, (0, 1, .3)), at=V3(0, G, 4)); w = walk(actor("w1"), 7.5 * t + 2, 1.5, -5, 158, step=6, lean=2)
    W1 = Who("w1", w, {}, t, sk="s15", grade=SK); cam = _Cam((lerp(8.5, 3.0, u).item(), G + lerp(2.6, 5.2, u).item(), lerp(20, 17, u).item()), (lerp(1.4, .2, u).item(), G + lerp(3.6, 6.2, u).item(), 0), 50, roll=lerp(11, -4, u).item())
    seeds = [ball(V3(1.2 + 2.6 * math.sin(i * 2.4) * (.3 + .7 * min(1, t * 2.4)), G + .15 + max(0, 2.6 * (1 - ((t - .02 * (i % 7)) / .34) ** 2)), 7.4 + 1.8 * math.cos(i * 1.7)), .10, "ochrey" if i % 2 else "shell", (1.3, 1, 1), n=7) for i in range(80)]
    return scene(cam, field("sick", "fieldsick"), [H, W1, Obj(seeds, at=V3(1, G, 7.5))], t, 18, 1., light=(-.3, .9, .4), shadow=dict(blur=4, dark=.40, col="#22262c"), pre=lambda im, cam: cards(im, cam, crops(t, ripe=0, keep=lambda x, z: z < -24), "#cfd0b0", far=300, light=SK, shadow=.2), post=lambda im, cam: smoke(im, cam, [(V3(2.8 + 1.3 * i, G + .5 + 2 * (t - L_), 5.5), .5 + 2.2 * (t - L_), i, .7) for i in (-1, 0, 1)], "#a89a78", "#6e6450", False, max(0., .7 - 1.4 * (t - L_))) if t > L_ else im)
# ---------------------------------------------------------------- 16 "And the dead will rise,"
RISE = scatter(300, (-130, 130, -330, -30), 71, 8, h=HILL.h); LIGHT = "#fff6d8"
def dawnland(name="dawn", **k): return place(name, "gold", [lambda: HILL.solid], (), **dict(dict(bushes=60, sun_az=(0., .20)), **k))
@shot(16)
def s16(t, c):
    D = dur(16); u = t / D; a = Act(actor("nong"), -4.5, 0, 186); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (-4 * u, 0, 0), (-8, 0, 0)); tochest(a, "L"); tochest(a, "R", -.42); a.stand(.12, .1); N = Who("nong", a, {}, t, sk="s16", grade=GG, shadow=False)
    cam = _Cam((lerp(7, -1, u).item(), G + lerp(3.2, 13, ease(u)).item(), lerp(25, 31, u).item()), (lerp(1, .5, u).item(), G + lerp(12, 17, u).item(), -30), 52, roll=6 - 7 * u)
    def pre(im, cam):
        L = []
        for (x, y, z, yw, sd) in RISE:
            g = np.clip((t + .25 - .8 * (-z - 30) / 300 - .25 * ((sd * 7) % 10) / 10) / .55, 0, 1); up = 1 - (1 - g) ** 3; q = mancard(ALLP[sd % 11], (0, 30, 330)[sd % 3], ("stand", "chest", "up")[sd % 3]); L.append((ghost(q, LIGHT), V3(x, y - 9 * (1 - up), z), 1., False, float(up)))
        im = im * .80; im = cards(im, cam, L, amt=0., shadow=0.); return halo(im, cam, [V3(0, G + 40, -300)], 170, .75, "#fff0c0")
    return scene(cam, dawnland(), [N], t, 30, .6, pre=pre, post=lambda im, cam: motes(im, cam, t, 46, 3))
def motes(im, cam, t, n=40, seed=1, col="#fff3c8", v=5., z=(-60, 14), k=1.):
    """Specks of light floating up."""
    im = np.ascontiguousarray(im).astype(np.float32); m = np.zeros((H, W), np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); p = V3((u[0] - .5) * 60 + 1.5 * math.sin(t * 2 + i), G + ((u[1] * 34 + t * v * (.5 + u[2])) % 34), lerp(z[0], z[1], u[3]).item()); q = cam.proj(p[None])[0]
        if q[2] > 5 and 0 < q[0] < W and 0 < q[1] < H: cv2.circle(m, (int(q[0]), int(q[1])), max(2, int(cam.f / q[2] * .12 * (1 + u[4]) * k)), .55 + .45 * math.sin(t * 7 + i), -1, cv2.LINE_AA)
    m = np.clip(m + cv2.GaussianBlur(m, (0, 0), 9) * 1.6, 0, 1)[..., None] * .85; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
# ---------------------------------------------------------------- 17 "with new herds and full grain pits."
def pitgrain(t, up):
    """A grain pit in the ground, filling until it runs over."""
    g = np.random.default_rng(8); o = [loft([(0, G + .1, 0), (0, G + .55, 0), (0, G + .9, 0)], [6.6, 6.3, 5.7], [6.6, 6.3, 5.7], "soil", 40, up=Z)]; h = lerp(.6, 4.2, up).item(); o.append(loft([(0, G + .2, 0), (0, G + h * .5, 0), (0, G + h * .85, 0), (0, G + h, 0)], [5.6, 4.0, 2.0, .2], [5.6, 4.0, 2.0, .2], "ochrey", 40, up=Z))
    for i in range(330): r_, an = 5.7 * math.sqrt(g.random()), g.uniform(0, 6.283); y = h * (1 - (r_ / 5.7) ** 1.25) * .97; o.append(ball(V3(r_ * math.sin(an), G + .25 + y, r_ * math.cos(an)), g.uniform(.17, .25), ("ochrey", "honey_l", "honey", "shell")[int(g.integers(0, 4))], (1.25, .9, 1), rot(Y, g.uniform(0, 180)), n=7))
    for i in range(46): an = g.uniform(0, 6.283); q = (t * .55 + g.random()) % 1; r_ = 5.6 + 3.6 * q; o.append(ball(V3(r_ * math.sin(an), G + .2 + .75 * max(0, 1 - q * 2.2), r_ * math.cos(an)), .21, "honey", (1.25, .9, 1), n=7))
    return Obj(o, at=V3(0, G + 1, 0), grade=GG)
@shot(17)
def s17(t, c):
    D = dur(17); u = t / D; e = ease(u, .05, .95); up = ease(t, 0, 1.6); j = abs(math.sin(t * 6.2)); b = Act(actor("nomb"), -9.6, -7.5, 34); b.torso(0, -1.1 * j, 0, (0, 0, 0), (-6, 0, 0), (-12, 0, 0), ) if False else b.torso(0, .6 * (1 - j), 0, (0, 0, 0), (-6, 0, 0), (-12, 0, 0)); b.stand(.2, .1); [b.hand(S, (.42, .86 + .1 * j, .25), (1, -.2, -.2), (0, 1, .1), (0, 0, 1), 8, 9) for S in "LR"]
    it = [pitgrain(t, up), Who("nomb", b, dict(smile=.8, open=.6, lid=.25), t, sk="s17", grade=GG), stander("w4", 10.4, -9.5, -28, t, 2, "chest", dict(smile=.7, open=.2, lid=.3), grade=GG), stander("w2", 5.2, -14.5, -12, t, 5, "clasp", dict(smile=.6, lid=.3), grade=GG)]
    cam = _Cam(orbit((0, 0, 0), lerp(-42, 24, e).item(), lerp(-4.0, 14, e).item(), lerp(16, 40, e).item()), (0, G + lerp(3.0, 11.5, e).item(), -6 * e), lerp(46, 52, e).item(), roll=8 - 9 * e)
    def pre(im, cam):
        L = []
        for i in range(74): r = np.random.default_rng(900 + i).random(4); z = -52 - 170 * r[0]; s_ = 1 if i % 2 else 1; x = -150 + (300 * r[1] + 15 * t) % 300; L.append((cowcard(CO[i % 6], 90, str((int(t * 8 + i)) % 6)), V3(x, G, z), 1., False, 1.))
        return halo(cards(im, cam, L, "#ffdf9e", light=(1.12, 1.02, .84), far=600), cam, [V3(0, G + 60, -300)], 150, .5, "#fff0c0")
    return scene(cam, dawnland(), it, t, 26, .7, light=(-.4, .8, .4), shadow=dict(blur=5, dark=.32, col="#3a2c1c"), pre=pre, post=lambda im, cam: motes(im, cam, t, 40, 5))
# ---------------------------------------------------------------- 18 "You know that feeling,"
def emptyfold(mood="dusk", name="efold", **k): return place(name, mood, [lambda: Hill([(-100, -260, 56, 210, 130), (140, -290, 80, 230, 150)], mood, 21).solid, lambda: fold(0, -30, 27, 5.4, seed=9, mood=mood, face=.0, gap=.5), lambda: village([(-50, -110, 1.1, 3, .4), (52, -120, 1.1, 6, -.4)], mood)], (("bare", 36, -72, 24, 2),), **dict(dict(bushes=90, keep=lambda x, z: math.hypot(x, z + 30) > 34), **k))
def rockat(x, z, k=1.): return Obj([ball(V3(x, G + .7 * k, z), 2.5 * k, "granite", (1.15, .72, 1.0), rot(Y, 20), n=16)], at=V3(x, G, z), grade=DG)
def rocksit(look, x, z, yaw, seat=2.2, **k): return sitter(look, x, z, yaw, seat=seat, reach=.25, apart=.5, **k)
def grieving(t, lift, yaw=0., ex=None, sk="s18", glow=0.):
    br, dr = idle(t, 0, .8); a = rocksit("father", 0, 0, yaw, br=br, dr=dr, chest=(26 - 20 * lift, 0, 0), head=(30 - 40 * lift, 0, 0), fwd=.2); onknees(a, "L", 4.6, 1.5, 3.6); onknees(a, "R", 4.6, 1.5, 3.6); g = tuple(np.array(DG) + np.array([.34, .28, .12]) * glow); return Who("father", a, dict(dict(lid=.42 - .22 * lift, knit=-.7 + .3 * lift, smile=-.3 + .25 * lift, brow=.03 + .05 * lift, look=(0, -.4 + .7 * lift)), **(ex or {})), t, sk=sk, grade=g, sdir=nrm(V3(-.5, .6, .8 * glow - .1)))
@shot(18)
def s18(t, c):
    D = dur(18); u = t / D; e = .75 * u + .25 * ease(u); cam = _Cam(orbit((0, 0, 0), lerp(158, 14, e).item(), lerp(8.5, .2, e).item(), lerp(44, 20, e).item()), (0, lerp(-3.0, 1.2, e).item(), 0), lerp(50, 42, e).item(), roll=lerp(-5, 3, e).item())
    return scene(cam, emptyfold(), [grieving(t, .0), rockat(0, -.6)], t, 26, .8, light=(-.6, .5, .3), shadow=LOWSUN, pre=lambda im, cam: drifting(im, cam, t, "#6a6480", .25, 0, 3, (-60, 10), 5, 12, 6.))
# ---------------------------------------------------------------- 19 "when things get so bad that the impossible starts to sound like a plan."
@shot(19)
def s19(t, c):
    D = dur(19); u = t / D; l = ease(t, .7, 2.3); cam = _Cam(orbit((0, 0, 0), lerp(26, -16, u).item(), lerp(1.0, -.8, u).item(), lerp(17.5, 10.8, u).item()), (0, lerp(2.4, 4.9, l).item(), .6), 42, roll=4 - 6 * u)
    def pre(im, cam): return halo(im, cam, [V3(18 - 10 * l, G + 26, -90)], 46, .35 * l, "#ffd89a")
    def post(im, cam): im = motes(im, cam, t, 46, 9, z=(-14, 7), k=.6) if l > .98 else im * (1 - l) + motes(im, cam, t, 46, 9, z=(-14, 7), k=.6) * l; return np.clip(im * (1 + .10 * l) + np.array([.0, .025, .05], np.float32) * l, 0, 1)
    return scene(cam, emptyfold(), [grieving(t, l, 0, dict(open=.10 * l), "s19", l), rockat(0, -.6)], t, 14, .9, light=(-.6, .5, .3), shadow=LOWSUN, pre=pre, post=post)
# ---------------------------------------------------------------- 20 "So choose, right now."
def millet(at, r=1.9): return leafless(at, r)
def leafless(at, r=1.9):
    """A flat basket heaped with grain."""
    g = np.random.default_rng(4); at = np.asarray(at, float); o = basket(0, 0, r, r * .62, at=at); o = list(o) if isinstance(o, (list, tuple)) else [o]
    for i in range(120): q, an = r * .92 * math.sqrt(g.random()), g.uniform(0, 6.283); o.append(ball(at + V3(q * math.sin(an), r * .60 + .55 * (1 - (q / r) ** 2) * r * .6, q * math.cos(an)), .15, ("ochrey", "honey_l", "honey")[i % 3], (1.25, .9, 1), n=6))
    return o
@shot(20)
def s20(t, c):
    D = dur(20); u = t / D; e = 1 - (1 - min(1, t / .9)) ** 3; p = pop(t, .05, .5); q = pop(t, .72, .5); a = Act(actor("nong"), 0, 0, 0); br, dr = idle(t); a.torso(br, dr, .5 * p, (0, 0, 0), (3, 0, 0), (-2, 6 * math.sin(t * 3), 0)); a.stand(.14, .15)
    a.hand("R", lerp((.25, -.7, .3), (.42, -.18, .84), p), (1, -.6, -.2), (-.1, .05, 1), (0, 1, 0), 10, 8); a.hand("L", lerp((.25, -.7, .3), (.42, -.14, .84), q), (1, -.6, -.2), (.1, .05, 1), (0, 1, 0), 8, 9); a.done(); wr = a.sh["upperarm01.R"] + a.F @ (lerp((-.25, -.7, .3), (-.42, -.18, .84), p) * 5.2)
    N = Who("nong", a, dict(lid=.16, brow=.04, knit=.1, open=.05 + .30 * said(t, [(.1, .34), (.75, .95), (1.0, 1.25)])), t, extra=leafless(wr + V3(-.1, .55, 1.0), 1.55), sk="s20", sdir=(-.5, .6, .6)); cam = _Cam((lerp(-13, 1.5, e).item(), G + lerp(8, 13.6, e).item(), lerp(33, 17.5, e).item() - 1.2 * u), (0, G + lerp(11, 13.4, e).item(), 0), 46, roll=lerp(12, -1, e).item())
    return scene(cam, home("choose", "pale", bushes=60), [N], t, 19, 1., light=(-.4, .9, .5), shadow=SH, pre=lambda im, cam: cards(im, cam, people([(x, G, z, 0, i * 3 + 1) for i, (x, z) in enumerate(((-15, -20), (-24, -34), (15, -24), (24, -30), (-8, -40), (9, -44)))], face=0), "#eae8dc", far=300, focus=19))
# ---------------------------------------------------------------- 21 "Keep your grain,"
@shot(21)
def s21(t, c):
    D = dur(21); u = t / D; g = ease(t, .1, .55); a = Act(actor("w1"), 0, 0, -14 - 22 * g); br, dr = idle(t); a.torso(br, dr + .3 * g, -.2 * g, (0, 0, 0), (12 * g, 0, 0), (10 * g, 14 - 6 * g, 0)); a.stand(.14, .1); a.done(); b = a.p.at("spine01", a.b.head["spine01"]) + a.F @ V3(0, 1.0, 3.4 - .5 * g); R = 2.35
    hug(a, "L", b + a.F @ V3(1.7, .6, 1.7), (-.9, .1, .45), 24); hug(a, "R", b + a.F @ V3(-1.9, .3, 1.5), (.9, .1, .5), 24); W1 = Who("w1", a, dict(lid=.26, knit=-.5, brow=.05, smile=-.15, look=(.25, .1)), t, extra=leafless(b - V3(0, .9, 0), R), sk="s21")
    cam = _Cam(orbit((0, 0, 0), lerp(30, -8, u).item(), lerp(9.5, 6.6, u).item(), lerp(25, 17, u).item()), (.2, lerp(3.4, 4.6, u).item(), 1), 42, roll=5 - 7 * u); return scene(cam, home("choose", "pale", bushes=60), [W1, stander("boy", 7.6, -5.5, -24, t, 3, "down", dict(lid=.25, look=(-.3, .2)))], t, 19, 1., light=(-.4, .9, .5), shadow=SH)
# ---------------------------------------------------------------- 22 "or trust the girl."
@shot(22)
def s22(t, c):
    D = dur(22); u = t / D; g = pop(t, .05, .6); a = Act(actor("nong"), 0, 0, 0); br, dr = idle(t); a.torso(br, dr + .2 * g, .7 * g, (0, 0, 0), (9 * g, 8 * g, 0), (-6 * g, -6 * g, 0)); a.stand(.12, .25); down(a, "R"); a.hand("L", lerp((.25, -.8, .2), (-.12, -.10, .99), g), (1, -.7, -.1), (-.05, .12, 1), (-.1, 1, -.1), 6, 9); N = Who("nong", a, dict(lid=.22, brow=.04, knit=-.25, smile=.25, open=.05), t, sk="s22", grade=GG, sdir=(-.5, .5, .6))
    cam = _Cam((lerp(8.5, 1.6, u).item(), G + lerp(10.5, 13.0, u).item(), lerp(27, 17.5, u).item()), (lerp(.4, .7, u).item(), G + 13.0, 0), 44, roll=-6 + 6 * u); return scene(cam, nation(), [N], t, 17, 1.1, light=(-.6, .5, .5), shadow=SH, pre=lambda im, cam: halo(im, cam, [V3(0, G + 16, -60)], 30, .4, "#ffe9b0"))
