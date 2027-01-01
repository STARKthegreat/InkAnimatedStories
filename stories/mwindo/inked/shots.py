"""The shots. Times inside a shot are seconds since its cut."""
from inkedkit import *
from inkedkit import mh
from inkedkit.mh import euler
from sets import *
from things import *

def idle(t, s=0., amt=1.): return .06 * amt * math.sin(t * 2.3 + s), .05 * amt * math.sin(t * 2.3 + s)
def bump(t, a, w=.06): return math.exp(-((t - a) / w) ** 2)
def said(t, W): return max([0.] + [math.sin(math.pi * (t - a) / (b - a)) for a, b in W if a <= t < b])
class Who(Fig):
    def __init__(s, look, a, ex=None, t=0., extra=(), **k): a.done(); s.t = t; super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=list(extra), **k)
def scene(cam, bg, items, t, focus=26., blur=.8, **k): return dict(cam=cam, bg=lambda c: bg.render(c, focus=focus, blur=blur, t=t), items=items, **k)
def chain_(*f):
    def g(im, cam):
        for q in f: im = q(im, cam) if q else im
        return im
    return g
SUN = (.45, .75, .55); SH = dict(blur=4, dark=.42, col="#1d3524"); LOWSUN = dict(blur=5, dark=.46, col="#2a1f30"); MOON = dict(blur=5, dark=.5, col="#040a18"); GREYSH = dict(blur=7, dark=.30, col="#1a1c34")
NG = (.62, .74, .98); DG = (1.0, .84, .76); MG = (1.04, .97, .90); SG = (.78, .80, .98); UG = (.74, .80, 1.0)          # night, dusk, dawn, storm, the land of the dead

# ---------------------------------------------------------------- shared staging
def down(a, S, k=1.): return a.hand(S, (.25, -.84, .08), curl=26)
def hips(a, S): return a.hand(S, (.46, -.52, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44)
def tochest(a, S, up=-.34): return a.hand(S, (-.18, up, .42), (1, -.6, -.2), (-.8, .25, .3), (.2, -.2, 1), 14, 3)
def tomouth(a, S, o=0.): return a.hand(S, (0, 0, 0), (1, -.6, -.2), (-.55, .8, .1), (0, -.2, -1), 16, 3, w=a.sh["head"] + a.F @ V3((1 if S == "L" else -1) * 1.5, -.95 - o, 1.75))
def clasp(a): a.hand("L", (-.02, -.60, .40), (1, -.4, -.3), (-.85, -.25, .4), (.3, .3, .8), 24, 2); return a.hand("R", (.02, -.62, .44), (1, -.4, -.3), (-.85, -.25, .4), (.3, .3, .8), 24, 2)
def stander(look, x, z, yaw, t, s=0, arms="down", ex=None, head=(0, 0, 0), lean=0., crouch=0., extra=(), wide=.12, **k):
    a = Act(actor(look), x, z, yaw); br, dr = idle(t, s * 1.7); a.torso(br, dr + crouch, 0, (0, 0, 0), (lean, 0, 0), head); a.stand(wide, .1 + .1 * (s % 2))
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
def baby(a, t, S="R", at=(.42, -.10, .42), d=(.25, 1, .10), sway=0., bag=True, look_=None):
    """The whisk in his hand and the bag at his hip. Call after the pose; returns the meshes."""
    h, u = a.grip(S, at, d, (1, .1, .1), pole=(1, -.6, -.4)); a.p.solve(); return whisk(h, u, t, .78, sway) + (pouch(a.p, .62) if bag else [])
B = "mwindo"
def cutoff(ms, y=G + .02):
    """Hide what is below the ground (or the water): everything lower is pressed flat onto it."""
    o = []
    for m in ms: m2 = copy.copy(m); V = m.V.copy(); V[:, 1] = np.maximum(V[:, 1], y); m2.V = V; o.append(m2)
    return o

# ================================================================ A: the hook
# ---------------------------------------------------------------- 1 "This baby was born today."
@shot(1)
def s1(t, c):
    D = dur(1); k = ease(t, 0, D); g = ease(t, .9, 1.25); br, dr = idle(t, 0, .6); a = Act(actor(B), 0, 4, 0); a.torso(br, dr, 0, (0, 0, 3), (0, 0, -3), (-4 + 4 * k, -10 + 12 * k, 4 - 6 * g)); a.stand(.25, .1, 16); hips(a, "L"); m = baby(a, t, at=(.50, .06, .46), d=(.42, 1, -.05))
    M = Who(B, a, dict(lid=.25 + .8 * bump(t, .62, .05), look=(0, .05), smirk=.55 * g, smile=.18 * g, arch=(.0, .05 * g)), t, extra=m, sk="b1", sdir=(.6, .4, .7)); it = []
    for i, (l, x, z, y, ar, hd, ln) in enumerate([("nyamwindo", -4.0, -5.5, 14, "mouths", (30, 6, 0), 16), ("wife3", 4.2, -6.0, -16, "chest", (30, -6, 0), 14), ("elder", -9.2, -9.5, 28, "down", (24, 8, 0), 10), ("spear2", 9.6, -10, -30, "down", (26, -8, 0), 10), ("wife7", .4, -12, 0, "mouth", (24, 0, 0), 8)]):
        it.append(stander(l, x, z, y, t, i, ar, shock(.28 + .1 * (i % 2), look=(-x * .03, -.5)), head=hd, lean=ln, sk=f"w1{i}", blur=.5 if z < -9 else .2))
    cam = Cam((1.6 - 1.6 * k, -5.8 + .4 * k, 30 - 5.5 * k), (0, 1.0 - .8 * k, -2), 50, roll=-2 + 2 * k); return scene(cam, village("day"), it + [M], t, 34, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 2 "He can already walk,"
@shot(2)
def s2(t, c):
    v = 6.2; k = t / dur(2); d = v * t; a = walk(actor(B), d, -4.0, 6, 66, heavy=2.0, lean=-6, arms="L", clench=30, head=(-6, -34, 0)); m = baby(a, t, at=(.44, .10, .30), d=(.2, 1, -.25), sway=.6 * math.sin(t * 9)); x = -4.0 + d * math.sin(math.radians(66)); M = Who(B, a, dict(lid=.27, smile=.35, look=(-.2, 0), brow=.02), t, extra=m, sk="b2", sdir=(.6, .4, .7)); it = []
    for i, (l, xx, z, y, ar) in enumerate([("spear1", -7.5, -5.5, 24, "down"), ("wife5", -1.4, -6.5, 6, "mouths"), ("spear3", 5.0, -5.5, -14, "down"), ("wife4", 10.8, -7, -28, "chest")]):
        hop = .7 * bump(t, .25 + .2 * i, .09); it.append(stander(l, xx, z, y, t, i, ar, shock(.35, look=((x - xx) * .05, -.6)), head=(32, max(-24, min(24, (x - xx) * 3)) - y * .5, 0), lean=10, crouch=-hop * 0, sk=f"w2{i}", blur=.4))
    cam = Cam((x * .75 + 1.5, -6.2, 29), (x * .85 + .3, -1.0, 0), 44, roll=1.5 - 3 * k); return scene(cam, village("day"), it + [M], t, 24, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 3 "and he can already talk."
@shot(3)
def s3(t, c):
    D = dur(3); k = ease(t, 0, D); T_ = ((.05, .2), (.28, .42), (.46, .75), (.98, 1.3)); sp = said(t, T_); wag = math.sin(t * 15) * (t < 1.35); dk = ease(t, .7, .95); a = Act(actor(B), -1.7, 2.0, 38, lift=4.4); a.torso(0, 0, 0, (0, 0, 0), (4 * sp, 0, 0), (-12 + 5 * sp, 0, 3 * wag)); a.stand(.15, .15); hips(a, "R"); a.hand("L", (.30, .10 + .10 * wag, .80), (1, -.4, -.5), (-.15, .75, .75), (.3, .4, -1), (4, 70, 76, 80), 0, (30, 20)); a.p.solve()
    M = Who(B, a, dict(lid=.25, look=(.15, .30), open=.62 * sp, smile=.25, brow=.02 + .02 * sp), t, extra=pouch(a.p, .62), sk="b3", sdir=(.6, .4, .7), group="s"); b = Act(actor("nyamwindo"), 4.6, -3.2, -44); b.torso(0, 5.0, 0, (0, 0, 0), (16 - 6 * dk, 0, 0), (0 - 8 * dk, 4, 3)); b.stand(.1, .3); [b.hand(S, (0, 0, 0), (1, -.8, -.1), (-.25, 1, 0), (.9, 0, -.4), 20, 5, w=b.sh["head"] + b.F @ V3(sx * 1.35, -1.6, 1.35)) for S, sx in (("L", 1), ("R", -1))]
    W_ = Who("nyamwindo", b, dict(lid=.10, brow=.05 + .03 * dk, knit=-.4, open=.10 + .55 * dk, round=.4, look=(.15, -.10)), t, sk="n3", group="s", sdir=(.6, .4, .7)); cam = Cam((-3.0 + 2.0 * k, 1.8, 25 - 2.5 * k), (1.0, .5, 0), 42, roll=2 - 2 * k)
    return scene(cam, village("day"), [Obj(stool(-1.7, 2.0, 4.4, 2.3), at=V3(-1.7, G + 3, 2), group="s"), W_, M], t, 24, 1.4, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 4 "And his father has just"
GR = (0., 6.)
@shot(4)
def s4(t, c):
    D = dur(4); k = ease(t, 0, D); a = Act(actor("chief"), 0, -3.5, 0); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (8, 0, 0), (24 - 8 * ease(t, .9, 1.4), 4 * k, 0)); a.stand(.35, .2, 14); h, d = a.grip("R", (.44, -.36, .50), (.10, 1, 0), (1, .2, .1), pole=(1, -.6, -.4)); down(a, "L"); hh = hoe(h - d * (h[1] - G - .1), d, (-1, 0, .5), 13.5, .9)
    M = Who("chief", a, dict(lid=.34, knit=.75, brow=-.01, look=(0, -.35 + .3 * ease(t, .9, 1.4)), smile=-.25), t, extra=hh, sk="c4", grade=DG, sdir=(-.5, .4, -.2)); it = [stander(l, x, -11, y, t, i, spearman, dict(knit=.3, look=(0, -.3)), head=(14, 0, 0), sk=f"g4{i}", grade=(.62, .48, .56), blur=.8) for i, (l, x, y) in enumerate((("spear1", -7.4, 18), ("spear3", 7.6, -18)))]
    cam = Cam((-1.8 + 1.2 * k, -6.9, 25 - 1.5 * k), (0, 1.2 + .5 * k, -3), 52, roll=-3 + 2 * k); return scene(cam, village("dusk"), it + [M, Obj(mound(1.5, 12.5, 6.6, 3.0, 1.5, 3), at=V3(1.5, G, 12.5), grade=(.42, .30, .38), blur=3., shadow=False)], t, 28, 1., light=(-.35, .5, -.8), shadow=LOWSUN)

# ---------------------------------------------------------------- 5 "buried him alive."
@shot(5)
def s5(t, c):
    D = dur(5); k = ease(t, 0, D); K = (.86, 1.24, 1.50); th = sum(bump(t, q + .07, .055) * a_ for q, a_ in zip(K, (.75, .8, 1.3))); a = walk(actor("chief"), 1.5 + 6.5 * t, 4.6, -7, 158, heavy=1.3, arms="R"); down(a, "L"); C_ = Who("chief", a, {}, t, sk="c5", grade=(.70, .54, .60), blur=.9)
    mo = Obj(mound(0, 0, 5.4, 3.3, 2.1, 1, lift=1.5 * th), at=V3(0, G, 0), grade=DG, sdir=V3(-.6, .5, .3)); hh = Obj(hoe(V3(-6.0, G + 11.2, -2.6), nrm(V3(.12, -1, .04)), (1, 0, .4), 12.2, .9), at=V3(-5, G + 4, -2.6), grade=DG)
    cam = Cam(V3(3.0 - 3.0 * k, 2.6 - 3.0 * k, 25 - 6.5 * k) + jitter(t, list(K), .16), (0, G + 3.4 - 1.0 * k, -1), 44, roll=3 - 4 * k)
    return scene(cam, village("dusk"), [C_, hh, mo], t, 22, 1.1, light=(-.35, .5, -.8), shadow=LOWSUN, post=chain_(*[(lambda im, cam, q=q, i=i: clods(im, cam, V3(0, G + 2.2, .4), t - q, 12 + 5 * i, i, 8 + 2.5 * i, .85)) for i, q in enumerate(K)]))

# ================================================================ B: the chief's order
# ---------------------------------------------------------------- 6 "In the forests of Congo,"
@shot(6)
def s6(t, c):
    D = dur(6); k = ease(t, -.3, D + .3); r = np.random.default_rng(12); P = [("crown", x + r.uniform(-5, 5), z + r.uniform(-4, 4), r.uniform(24, 34), int(r.integers(0, 9))) for z in range(-150, 96, 12) for x in range(-150, 151, 15) if abs(x) < 70 + .55 * (100 - z) and math.hypot(x / 66., (z + 80) / 62.) > 1] + [("tall", x, z, h, i) for i, (x, z, h) in enumerate(((-58, 16, 74), (46, -10, 80), (-84, -40, 84), (78, -56, 88), (-34, 52, 62), (30, 60, 60), (-100, 8, 80), (96, 10, 84)))]; bg = village("day", "wide", hill=1.9, mist=.60, plants=GROVE[:6] + P, wild=(("tall", 60, 90, 130), ("crown", 60, 34, 46)), near=160., bushes=200, keep=lambda x, z: math.hypot(x / 60., (z + 80) / 56.) > .8)
    cam = Cam((-18 + 13 * k, 84 - 9 * k, 118 - 12 * k), (-2 + 2 * k, 12, -96), 52, roll=1.5 - 1.5 * k); return scene(cam, bg, [], t, 190, .6, pre=chain_(lambda im, cam: drifting(im, cam, t + 3, "#eef5e2", .40, 22, 14, (-150, 60), 5, 22, 5.), lambda im, cam: birds(im, cam, t, 8, 3, (-40, 100, -260), (.93, .95, .92))))

# ---------------------------------------------------------------- 7 "the Nyanga people tell of a chief"
def sitter(look, x, z, yaw, seat=4.4, reach=0., apart=.7, br=0., dr=0., chest=(0, 0, 0), head=(0, 0, 0), fwd=0., side=0.):
    """Somebody sitting with both feet on the floor. seat: how high the seat is."""
    a = Act(actor(look), x, z, yaw); hy = G + seat + 1.15; a.torso(br + side, a.hipy - hy + dr, fwd, (0, 0, 0), chest, head)
    for S, sx in (("L", 1), ("R", -1)): a.foot(S, yaw=12, pole=(.12, .7, 1), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + apart), 0, a.Lt * (1.0 + reach)) + V3(0, a.ank, 0))
    return a
def onknees(a, S, y, dx=1.9, dz=3.5): sx = 1 if S == "L" else -1; return a.hand(S, (0, 0, 0), (1, -.4, -.5), (-.1 * sx, -.12, 1), (0, 1, .1), 22, 5, w=a.o * [1, 0, 1] + a.F @ V3(sx * dx, 0, dz) + V3(0, G + y + .45, 0))
def drummer(look, x, z, yaw, t, s=0., h=8.8, r=2.3, **k):
    a = Act(actor(look), x, z, yaw); w = abs(math.sin(math.pi * t * 3.3 + s)); a.torso(0, .2, 0, (0, 0, 0), (12, 0, 0), (-4 + 6 * w, 0, 0)); a.stand(.4, .2); [a.hand(S, (-.02, -.52 + .16 * (w if S == "L" else 1 - w), .52), (1, -.3, -.4), (-.2, -.25, 1), (0, 1, .2), 8, 3) for S in "LR"]; F = rot(Y, yaw) @ V3(0, 0, 3.5); return [Who(look, a, dict(lid=.3), t, sk=f"d{look}{x:.0f}", **k), Obj(talldrum(x + F[0], z + F[2], h, r), at=V3(x + F[0], G + 4, z + F[2]), **{q: v for q, v in k.items() if q == "grade"})]
@shot(7)
def s7(t, c):
    D = dur(7); k = ease(t, 0, D); g = ease(t, 1.0, 1.4); br, dr = idle(t); a = sitter("chiefrun", 0, -5, 0, 4.7, .05, 1.0, br, dr, (-2, 0, 0), (2, 14 - 14 * g, 0)); onknees(a, "L", 7.1); onknees(a, "R", 7.1)
    M = Who("chiefrun", a, dict(lid=.33, knit=.35, look=(.25 - .25 * g, 0), smile=-.12), t, sk="c7", group="p"); it = drummer("spear2", -9.0, -7.5, 40, t, 0.) + drummer("spear3", 9.0, -7.5, -40, t, 1.3); it += [stander("spear1", -6.4, -15, 14, t, 1, spearman, dict(knit=.2), sk="g7a", blur=.4), stander("elder", 6.4, -15.5, -12, t, 2, "down", {}, sk="g7b", blur=.4)]
    cam = Cam((4.0 - 3.4 * k, -4.4 + 1.6 * k, 40 - 11 * k), (0, 1.2 + .8 * k, -5), 46, roll=-1.5 + 1.5 * k); return scene(cam, village("day", "house", huts=((0, -52, 1.6, 4, 0.), (-62, -100, .95, 3, .5), (64, -104, .95, 5, -.5))), it + [Obj(platform(0, -5.6), at=V3(0, G + 3, -5.6), group="p"), M], t, 34, 1., light=SUN, shadow=SH)

# ---------------------------------------------------------------- 8 "who ordered his seven wives"
@shot(8)
def s8(t, c):
    D = dur(8); k = ease(t, -.1, D + .1); it = []
    for i, l in enumerate(WV := ["nyamwindo", "wife3", "wife5", "wife2", "wife7", "wife4", "wife6"]):
        x, z = -5.6 + 2.35 * i, 3.0 - 4.6 * i; it.append(stander(l, x, z, -14, t, i, "clasp" if i % 2 == 0 else "down", dict(lid=.30, knit=-.35, look=(-.35, -.05), smile=-.12), head=(6 + 3 * (i % 2), -14 + 4 * (i % 3), 0), sk=f"w8{i}", blur=.12 * i))
    cam = Cam((-10.5 + 7 * k, 5.6 - 1.6 * k, 26 - 3 * k), (-3.4 + 3.0 * k, 3.0, 0 - 5 * k), 46, roll=1.5 - 2 * k); return scene(cam, village("day"), it, t, 26 + 8 * k, 1., light=SUN, shadow=SH)

# ---------------------------------------------------------------- 9 "to give him only daughters."
@shot(9)
def s9(t, c):
    D = dur(9); k = ease(t, 0, D); a = Act(actor("chief"), 0, -5.2, 0); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (6, 0, 0), (20 - 6 * k, 8 * math.sin(t * 1.6), 0)); a.stand(.12, .1); it = []
    for i, (l, x, z, y) in enumerate((("girl1", -3.5, -1.6, 16), ("girl2", 3.5, -1.6, -16), ("girl3", 0, 1.6, 0))): sw = math.sin(t * 5 + i * 2); it.append(stander(l, x, z, y, t, i, "clasp" if i == 2 else "down", dict(lid=.24, smile=.65, open=.10 * (i == 1), look=(0, .2 if i < 2 else 0)), head=(-10 if i < 2 else 0, 0, 4 * sw), sk=f"g9{i}", group="f"))
    for S, sx in (("L", 1), ("R", -1)): h = it[1 if sx > 0 else 0]; hd = h.p.at("head", (0, 1.75, 0)); a.hand(S, (0, 0, 0), (1, -.5, -.4), (-.25, -.35, 1), (0, 1, .25), 18, 6, w=hd + V3(sx * .35, .55, -1.5))
    M = Who("chief", a, dict(lid=.36, smile=.35, look=(.2 * math.sin(t * 1.6), -.35)), t, sk="c9", group="f"); cam = Cam((-2.4 + 2.4 * k, -.6, 34 - 4.5 * k), (0, .8, -2), 46, roll=-1.5 + 1.5 * k); return scene(cam, village("day"), [M] + it, t, 34, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 10 "Any son would be killed."
@shot(10)
def s10(t, c):
    D = dur(10); th = .42; g = ease(t, .10, th); j = math.exp(-max(0, t - th) * 6) * math.sin(max(0, t - th) * 46) * (t > th); k = ease(t, th, D); a = Act(actor("chiefrun"), 0, -2.5, 0); a.torso(0, .2 + 1.0 * g, .5 * g, (0, 0, 0), (-6 + 24 * g, 8 - 14 * g, 0), (8 - 4 * g, 0, 0)); a.stand(.7, .6, 16); tip = V3(-2.0 + .2 * j, G - 1.7 + 6.5 * (1 - g), 4.2); d = nrm(V3(-.10 + .015 * j, 1, -.06)); h0 = tip + d * 11.2
    a.grip("R", h0, -d, (.2, .1, 1), pole=(1, .1, -.5), world=True); hips(a, "L"); sp = cutoff(spear(tip + d * 17.0, tip)); M = Who("chiefrun", a, dict(lid=.22, knit=1., brow=-.03, look=(0, -.05), teeth=.35 * g, open=.10 * g, smile=-.6, crease=.4), t, extra=sp, sk="c10", sdir=(.6, .4, .7)); it = []
    for i, (l, x, z, y) in enumerate((("nyamwindo", -6.6, -13, 16), ("wife5", 6.8, -13.5, -16), ("wife3", -11, -18, 20), ("wife2", 11.4, -18, -20))): it.append(stander(l, x, z, y, t, i, "mouth" if i % 2 else "clasp", shock(.2, look=(-x * .02, 0)), head=(4, 0, 0), crouch=.4 * ease(t, th, th + .1), sk=f"w10{i}", blur=.7))
    cam = Cam(V3(1.6 - 1.2 * k, -6.4 + .6 * k, 25 - 3.0 * k) + jitter(t, [th], .5), (0, 1.3 + .5 * k, -2), 52, roll=-3 + 1.5 * k); return scene(cam, village("day"), it + [M], t, 25, 1.2, light=SUN, shadow=SH, pre=lambda im, cam: dust(im, cam, [(-2.0 + q, 4.2, t - th, i) for i, q in enumerate((-1.4, 1.4, 0))], "#c99a72"))

# ================================================================ C: they can't kill him
# ---------------------------------------------------------------- 11 "Then came Mwindo."
@shot(11)
def s11(t, c):
    D = dur(11); v = 8.4; st = 1.36; u = min(t, st); g = ease(t, 1.30, 1.62); hz = -24.
    if t < st: a = walk(actor(B), v * u, 0, -13.5, 0, heavy=1.8, lean=-5, arms="L", clench=30, head=(-4, 0, 0))
    else: a = Act(actor(B), 0, -13.5 + v * st, 0); a.torso(*idle(t, 0, .5), 0, (0, 0, 3 * g), (0, 0, -3 * g), (-4, 0, 6 * g)); a.stand(.25, .12, 16); hips(a, "L")
    m = baby(a, t, at=(.50, .06, .46), d=(.42, 1, -.05)); lt = ease(t, .15, .9); M = Who(B, a, dict(lid=.34 - .08 * g, look=(0, .05), smirk=.7 * g, smile=.15 * g, arch=(0, .06 * g)), t, extra=m, sk="b11", sdir=(-.5, .4, .7), grade=tuple(lerp((.34, .30, .42), MG, lt))); a.p.solve(); hd = a.p.at("head", (.55, .55, 1.6))
    cam = Cam((-.8 + .8 * ease(t, 0, D), -5.8, 13.5 + 5.5 * (1 - ease(t, 0, D))), (0, -3.6 + .6 * ease(t, 0, D), -8 + 4 * ease(t, 0, D)), 46, roll=-1.5 + 1.5 * ease(t, 0, D)); return scene(cam, village("dawn", "door", huts=((0, -30, 1.0, 4, 0.), (-52, -90, 1., 3, .5), (54, -94, 1., 5, -.5))), [M], t, 15 + 8 * (1 - lt), 1.1, light=(-.45, .45, -.7), shadow=LOWSUN, pre=lambda im, cam: drifting(im, cam, t, "#ffe9cc", .45, 0, 3, (-30, 2), 7, 16, 3), post=lambda im, cam: glint(im, cam, hd, bump(t, 1.62, .09), .9))

# ---------------------------------------------------------------- 12 "Spears flew at him,"
STUCK = [((-2.9, 5.6), (-.25, 1, -.35), .30), ((2.7, 4.6), (.22, 1, -.40), .74), ((-3.6, .6), (-.30, 1, -.30), 1.12), ((3.8, .2), (.30, 1, -.28), 1.36), ((-1.0, -1.6), (-.08, 1, -.34), .96), ((1.6, 7.0), (.10, 1, -.42), 9.), ((-5.4, 3.0), (-.34, 1, -.3), 9.), ((5.6, 3.4), (.33, 1, -.3), 9.), ((2.2, -2.8), (.15, 1, -.3), 9.)]
def stuck(i, t):
    """A spear on its way down, then quivering in the ground."""
    (x, z), d, th = STUCK[i]; d = nrm(V3(*d)); u = t - th; tip = V3(x, G - 1.7, z)
    if u < 0: tip = tip + d * min(60, 75 * -u)
    else: d = nrm(d + V3(math.cos(i), 0, math.sin(i)) * .07 * math.exp(-u * 7) * math.sin(u * 60))
    return Obj(cutoff(spear(tip + d * 14.5, tip)), at=tip + d * 4, group="q")
@shot(12)
def s12(t, c):
    D = dur(12); k = ease(t, 0, D); X_ = lambda q: 1.7 * (ease(q, .16, .32) - 2 * ease(q, .56, .74) + 1.6 * ease(q, .92, 1.08)); x = X_(t); vx = (X_(t + .03) - X_(t - .03)) / .06; hop = 1.5 * (bump(t, .24, .07) + bump(t, .65, .08) + bump(t, 1.0, .07)); a = Act(actor(B), x, 3.0, 0, lift=hop); a.torso(0, .25 - .1 * hop, 0, (0, 0, -vx * 1.6), (-6, 0, -vx * 2.2), (-14, -vx * 1.5, vx * 1.2)); a.foot("L", .25 + .02 * vx, 0, 16, pitch=12 * (hop > .1)); a.foot("R", .25 - .02 * vx, 0, 16, pitch=12 * (hop > .1)); a.hand("L", (.72, .10 + .2 * math.sin(t * 9), .25), (1, -.4, -.3), (.8, .4, .3), (.2, .9, -.4), 14, 8)
    m = baby(a, t, at=(.62, .26, .30), d=(.55, 1, .0), sway=-vx * .12); M = Who(B, a, dict(lid=.20, smile=.6, open=.25, look=(0, .45)), t, extra=m, sk="b12", group="q", sdir=(.6, .4, .7)); cam = Cam(V3(1.2 - 1.2 * k, -6.9, 25 - 2 * k) + jitter(t, [.30, .74, .96, 1.12, 1.36], .20), (0, -1.6, 0), 50, roll=-3 + 3 * k)
    return scene(cam, village("day"), [M] + [stuck(i, t) for i in range(5) if t > STUCK[i][2] - .6], t, 24, 1.1, light=SUN, shadow=SH, mid=chain_(*[(lambda im, cam, i=i: clods(im, cam, V3(STUCK[i][0][0], G, STUCK[i][0][1]), t - STUCK[i][2], 7, i, 7, .6)) for i in range(5)]))

# ---------------------------------------------------------------- 13 "and missed."
@shot(13)
def s13(t, c):
    D = dur(13); k = ease(t, 0, D); g = ease(t, .30, .5); br, dr = idle(t); a = Act(actor(B), .3, 3.0, 6); a.torso(br - .25, dr, 0, (0, 0, 5), (0, 0, -7), (-3, -14 + 18 * g, 6 - 8 * g)); a.foot("L", -.25, .75, 30, pitch=10); a.foot("R", .1, -.1, 10); hips(a, "L"); m = baby(a, t, at=(.50, .06, .46), d=(.42, 1, -.05), sway=.8 * math.sin(t * 12) * (1 - g)); M = Who(B, a, dict(lid=.38 - .1 * g, look=(-.5 + .5 * g, 0), smirk=.75, smile=.2, arch=(0, .08 * g)), t, extra=m, sk="b13", group="q", sdir=(.6, .4, .7))
    it = [stander(l, x, z, y, t, i, "mouths" if i == 1 else "down", shock(.4, look=(-x * .03, -.4)), head=(16, 0, 0), sk=f"g13{i}", blur=.8) for i, (l, x, z, y) in enumerate((("spear1", -7.4, -12, 20), ("spear3", 7.4, -12.5, -20), ("spear2", .4, -16, 0)))]; cam = Cam((-1.0 + 1.0 * k, -5.6, 27 - 2 * k), (0, -.8, 0), 48, roll=1.5 - 1.5 * k); return scene(cam, village("day"), it + [M] + [stuck(i, 5.) for i in range(9)], t, 26, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 14 "The grave was filled,"
def digger(look, x, z, yaw, t, ph=0., **k):
    """Drawing earth forward with a hoe."""
    u = (t * 1.55 + ph) % 1; up = ease(u, 0, .45) * (1 - ease(u, .52, .70)); pull = ease(u, .70, 1.) ; a = Act(actor(look), x, z, yaw); a.torso(0, .7 - .4 * up, 0, (6, 0, 0), (34 - 26 * up, 0, 0), (14 - 8 * up, 0, 0)); a.foot("L", .25, 1.4, 12); a.foot("R", .25, -1.3, 20); s = a.F @ V3(0, 0, 1); b0 = a.o + a.F @ V3(0, 1.6 + 2.4 * up, 1.6); d = nrm(a.F @ V3(-.05, -.78 + 1.1 * up, 1.0)); [a.grip(S, b0 + d * q + a.F @ V3(sx * .1, 0, 0), d, (.1, 1, -.4), pole=(1, -.5, -.3), world=True) for S, q, sx in (("R", 1.0, -1), ("L", 4.2, 1))]
    return Who(look, a, dict(lid=.36, knit=.4), t, extra=hoe(b0 - d * .8, d, a.F @ V3(0, -1, -.35), 8.0, .85), sk=f"dg{look}", **k)
@shot(14)
def s14(t, c):
    D = dur(14); k = ease(t, 0, D); it = [digger("spear1", -7.6, -2.5, 72, t, .12, grade=(.80, .62, .64)), digger("spear3", 7.6, -3.5, -74, t, .62, grade=(.80, .62, .64)), stander("chief", .6, -13, -4, t, 0, "hips", dict(lid=.34, knit=.6, look=(0, -.3)), head=(12, 0, 0), sk="c14", grade=(.58, .44, .54), blur=.7), Obj(mound(0, 1.0, 5.2, 3.2, .9 + 1.6 * k, 1), at=V3(0, G, 1), grade=DG, sdir=V3(-.5, .5, -.2))]
    cam = Cam((2.4 - 2.4 * k, -5.4, 31 - 3 * k), (0, -.9, -2), 47, roll=2 - 2 * k); return scene(cam, village("dusk"), it, t, 30, 1., light=(-.2, .42, -.8), shadow=LOWSUN, post=chain_(*[(lambda im, cam, q=q, s=s: clods(im, cam, V3(s * 2.6, G + 1.6, 1.2), t - q, 9, int(q * 10), 5, .7, .7)) for q, s in ((.25, -1), (.57, 1), (.9, -1), (1.2, 1))]))

# ---------------------------------------------------------------- 15 "and by morning he was out."
@shot(15)
def s15(t, c):
    D = dur(15); k = ease(t, .35, 1.35); w = ease(t, 1.30, 1.45); wv = math.sin((t - 1.4) * 17) * w; a = sitter(B, 4.6, -9.0, -20, 4.4, .55, .25, 0, 0, (0, 0, 0), (-3, 12 - 6 * w, 4 * w)); a.hand("L", lerp((.30, -.80, .10), (.62, .52, .22), w), (1, -.5, -.3), lerp((0, -.4, 1), (.15 + .30 * wv, 1, 0), w), lerp((0, 1, .1), (0, .1, -1), w), 8, 10); m = baby(a, t, at=(.55, -.35, .40), d=(.40, 1, .05), bag=False)
    for S, sx in (("L", 1), ("R", -1)): sw = .5 * math.sin(t * 5 + sx); a.foot(S, yaw=12, pole=(.1, .8, 1), pitch=-10, w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + .1), G + 2.0 + .25 * sw, 2.7 + .35 * sw))
    M = Who(B, a, dict(lid=.25 + .8 * bump(t, 1.75, .05), smile=.6 * w + .1, open=.16 * w, look=(-.1, 0)), t, extra=m, sk="b15", grade=MG, group="s", sdir=(-.7, .4, .5)); mo = Obj(mound(-3.0, 4.2, 5.0, 3.2, 1.9, 1, hole=1.), at=V3(-3, G, 4.2), grade=MG, sdir=V3(-.7, .5, .2)); st = [(-1.0 + 1.35 * i + .30 * (i % 2 * 2 - 1), 1.4 - 1.55 * i, 140, 1 if i % 2 else -1) for i in range(5)]
    cam = Cam((-4.0 + 3.4 * k, 6.5 - 3.6 * k, 24 - 1.0 * k), (-2.4 + 3.2 * k, -7.6 + 4.2 * k, 3.6 - 6 * k), 43, roll=-2 + 2 * k); return scene(cam, village("dawn"), [mo, Obj(stool(4.6, -9.0, 4.4, 2.3), at=V3(4.6, G + 3, -9), group="s", grade=MG), M], t, 23 + 9 * k, 1., light=(-.5, .5, -.5), shadow=LOWSUN, pre=lambda im, cam: drifting(im, cam, t, "#ffe9cc", .4, 0, 4, (-70, -20), 7, 16, 3), mid=lambda im, cam: footprints(im, cam, st, 1.25, "#5a3626", .9))

# ================================================================ D: the drum
DR = dict(h=9.0, r=4.1)
# ---------------------------------------------------------------- 16 "So the chief shut him inside a drum,"
@shot(16)
def s16(t, c):
    D = dur(16); th = 1.15; s_ = ease(t, .55, th); j = bump(t, th + .04, .05); pk = max(bump(t, 1.62, .05), bump(t, 1.92, .05)); c0 = V3(0, G, 3.0); top = c0 + V3(0, DR["h"], 0); a = Act(actor("chiefrun"), 0, -4.6, 0); a.torso(0, .4 + .8 * s_, .3 + .4 * s_, (0, 0, 0), (12 + 20 * s_, 0, 0), (20 - 4 * s_, 0, 0)); a.stand(.8, .3, 16); ly = 5.2 * (1 - s_); tilt = -30 * (1 - s_)
    R = euler(tilt, 0, 0); piv = top + V3(0, ly, -DR["r"]); f = lambda p: piv + R @ (np.asarray(p, float) - V3(0, 0, -DR["r"])); [a.hand(S, (0, 0, 0), (1, .2, -.5), (-.35, -.25, 1), (0, 1, .35), 12, 7, w=f(V3(sx * 2.3, .85, -2.5))) for S, sx in (("L", 1), ("R", -1))]
    M = Who("chiefrun", a, dict(lid=.30, knit=.9, brow=-.02, look=(0, -.5), smile=-.5, teeth=.25 * s_), t, sk="c16", group="d", sdir=(.6, .4, .7)); ms = skindrum(c0, **DR, thump=.5 * pk); lid = ms.pop(); r = DR["r"]; lid2 = copy.copy(lid); V = lid.V - top; lid2.V = np.array([f(v) for v in V]) if s_ < 1 else lid.V; ms += [lid2, lathe([(0, 0), (r * .93, 0)], "ink", top - V3(0, .06, 0), n=40)]; it = [M]
    if s_ < .97: b = Act(actor(B), 0, 3.4, 0, lift=5.6 - 4.6 * ease(t, .45, 1.0)); b.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (-8, -12 + 20 * ease(t, .1, .5), 0)); b.stand(0, 0); [b.hand(S, (0, 0, 0), (1, .2, -.4), (-.2, .5, 1), (0, 1, -.1), 60, 4, w=V3(sx * 2.1, min(top[1] + .30, b.o[1] - 1.0), 6.55)) for S, sx in (("L", 1), ("R", -1))]; it.append(Who(B, b, dict(lid=.27, look=(.1, .30 - .3 * ease(t, .1, .5)), smirk=.5), t, sk="b16", group="d", sdir=(.6, .4, .7)))
    cam = Cam(V3(-2.0 + 2.0 * ease(t, 0, D), 5.4 - 1.0 * ease(t, 0, D), 27 - 3.0 * ease(t, 0, D)) + jitter(t, [th], .4), (0, 1.6, 0), 45, roll=2 - 2 * ease(t, 0, D)); side = [stander(l, x, -11, y, t, i, spearman, dict(knit=.2, look=(-x * .03, -.2)), sk=f"g16{i}", blur=.6) for i, (l, x, y) in enumerate((("spear1", -8, 20), ("spear2", 8.4, -20)))]
    return scene(cam, village("day"), side + it + [Obj(ms, at=c0 + V3(0, 5, 0), group="d", sdir=V3(.6, .4, .7))], t, 26, 1.1, light=SUN, shadow=SH, post=lambda im, cam: slashes(im, cam, top + V3(0, .8, 1), t - th, 11, 3, 2.6, 5.6))

# ---------------------------------------------------------------- 17 "and threw it in the river."
@shot(17)
def s17(t, c):
    D = dur(17); rl = .30; hit = .92; g = ease(t, 0, rl); u = np.clip((t - rl) / (hit - rl), 0, 1); p0, p1 = V3(0, G + 7.5, 1.0), V3(1.0, G - 1.0, -36); P = lerp(p0 + V3(0, 0, 3.0 * (1 - g)), p0, 1) if t < rl else lerp(p0, p1, u) + V3(0, 13 * 4 * u * (1 - u) * .55, 0); fl = t > hit; bob = 1.2 * math.exp(-max(0, t - hit) * 2.5) * math.cos((t - hit) * 9)
    ax = rot(Y, 30 * u) @ euler(-70 - 200 * u, 0, 12); C_ = P if not fl else V3(1.0, G - 1.6 - 1.6 * bump(t, hit + .12, .12) + bob * .6, -36); ax = ax if not fl else rot(Y, 30) @ euler(-90 + 10 * bob, 0, 70 + 8 * math.sin(t * 5)); dr = Obj(cutoff(skindrum(C_ - ax @ V3(0, 4.5, 0), ax, **DR)) if fl else skindrum(C_ - ax @ V3(0, 4.5, 0), ax, **DR), at=C_, shadow=not fl); it = []
    for i, (l, sx) in enumerate((("spear1", -1), ("spear3", 1))):
        a = Act(actor(l), sx * 6.9, 1.6, 180 + sx * 22); q = ease(t, rl, rl + .25); a.torso(0, .9 - .6 * g, 0, (0, 0, 0), (26 - 34 * g + 10 * q, 0, 0), (0, 0, 0)); a.foot("L", .35, 1.3, 12); a.foot("R", .35, -1.2, 18); [a.hand(S, (0, 0, 0), (1, -.4, -.3), (0, .5, 1), (0, 1, -.3), 18, 6, w=lerp(P + V3(sx * (3.4 if (S == "L") == (sx < 0) else 4.6), -1.0 + .8 * (S == "L"), .8 if S == "L" else 1.6), a.sh["upperarm01." + S] + a.F @ V3((1 if S == "L" else -1) * .6, 1.0, 4.2), ease(t, rl - .02, rl + .12))) for S in "LR"]; it.append(Who(l, a, {}, t, sk=f"t17{i}"))
    ch = stander("chief", 11.4, 6.0, 200, t, 0, "hips", {}, sk="c17"); cam = Cam((-3.4 + 1.6 * ease(t, 0, D), 3.4, 33 - 3 * ease(t, 0, D)), (.6, -1.2, -8), 48, roll=-2 + 3 * ease(t, 0, D))
    return scene(cam, river("day", "bank", near=-1.), it + [ch, dr], t, 34, .9, light=SUN, shadow=SH, mid=chain_(lambda im, cam: rings(im, cam, V3(1, G, -36), t - hit, 1.5), lambda im, cam: splash(im, cam, V3(1.0, G, -34), t - hit, 2.1, 34)))

def motes(im, cam, t, n=26, col="#ffd9a0"):
    """Dust in the light that comes through the hide."""
    o = np.ascontiguousarray(im).astype(np.float32); g = np.random.default_rng(4); c = np.array(bgr(col), np.float32) / 255; m = np.zeros((H, W), np.float32)
    for i in range(n): u = g.random(5); q = cam.proj(np.array([[(u[0] - .5) * 9 + .4 * math.sin(t + i), G + 3 + 9 * ((u[1] - t * .05 * (1 + u[4])) % 1), (u[2] - .5) * 7]]))[0]; q[2] > 3 and cv2.circle(m, (int(q[0]), int(q[1])), max(2, int(.05 * cam.f / q[2] * (1 + u[3]))), .55, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 2.2)[..., None]; return o * (1 - m) + c * m
# ---------------------------------------------------------------- 18 "You know that feeling, when someone counts you out"
@shot(18)
def s18(t, c):
    D = dur(18); k = ease(t, 0, D); a = Act(actor(B), 0, -.5, 0); g = ease(t, 1.15, 1.6); rk = math.sin(t * 2.6); a.torso(.18 * rk, .3, 0, (0, 0, 0), (-3, 0, 3 * rk), (-20 + 20 * g, 12 - 12 * g, 5 * rk)); a.stand(.2, .1); [a.hand(S, (0, 0, 0), (1, -.4, -.4), (.25, .75, -.6), (0, .6, 1), 12, 9, w=a.sh["upperarm01." + S] + V3(sx * 1.75, .55 + .2 * rk * sx, -.6)) for S, sx in (("L", 1), ("R", -1))]
    M = Who(B, a, dict(lid=.26 + .75 * bump(t, 1.18, .05), look=(-.10 * (1 - g), .55 * (1 - g)), smirk=.50 * g, smile=.10 * g, brow=.03 * (1 - g), knit=-.3 * (1 - g), arch=(0, .06 * g)), t, sk="b18", grade=(1.0, .80, .64), sdir=(-.1, 1, .4)); cam = Cam((-.8 + .8 * k, G + 4.6, 14.0 - 3.6 * k), (0, G + 7.0 - .8 * k, 0), 46, roll=5 * rk)
    return dict(cam=cam, bg=lambda c_: once("indrum", lambda: InsideDrum(6.2, 12.5)).render(c_, 15, .9, t), items=[M], light=(.05, 1, -.2), shadow=dict(blur=8, dark=.5, col="#0c0510"), post=lambda im, cam: motes(im, cam, t))

# ---------------------------------------------------------------- 19 "before you even get a chance."
def afloat(x, z, t, yaw=60., roll=0., k=1., sink=1.0, **q):
    """The drum lying on the water, rolling a little. Only what is above the surface is drawn."""
    c0 = V3(x, G - sink + .22 * math.sin(t * 2.1), z); R = rot(Y, yaw + 3 * math.sin(t * .9)) @ rot(Z, 90) @ rot(Y, roll + 7 * math.sin(t * 1.5))
    return Obj(cutoff(skindrum(c0 - R @ V3(0, DR["h"] / 2 * k, 0), R, DR["h"] * k, DR["r"] * k)), at=c0 + V3(0, 2, 0), **q)
@shot(19)
def s19(t, c):
    D = dur(19); k = ease(t, -.2, D + .2); x = 5 - 3.2 * t; z = -12 - 1.0 * t; cam = Cam((-3 + 2 * k, 9 + 4 * k, 36 + 9 * k), (0, .5, -24), 47, roll=2 - 2.5 * k); return scene(cam, river("day"), [afloat(x, z, t, 62, shadow=False)], t, 78, .7, light=SUN, pre=chain_(lambda im, cam: rings(im, cam, V3(x, G, z), (t * .7) % .6 + .3, 1.6, 3, 5), lambda im, cam: birds(im, cam, t, 6, 9, (-10, 95, -300), (.94, .96, .92))))

# ---------------------------------------------------------------- 20 "Double tap on the drum, if you want him out."
@shot(20)
def s20(t, c):
    D = dur(20); k = ease(t, 0, D); tp = (.10, .36); an = (2.26, 2.48); dn = max(bump(t, q, .05) for q in tp); up = max(bump(t, q + .03, .055) for q in an); bob = .22 * math.sin(t * 2.4); y0 = G - 4.0 + bob - .25 * dn; R = euler(4 * math.sin(t * 1.7), 20 + 6 * t, 4 * math.cos(t * 1.4)); c0 = V3(0, y0, 0); ms = skindrum(c0, R, thump=.95 * up - .35 * dn, **DR); top = c0 + R @ V3(0, DR["h"], 0)
    cam = Cam(V3(1.2 - 1.2 * k, G + 15.5 - 1.4 * k, 14.5 - 1.6 * k) + jitter(t, list(an), .16), (0, G + 4.6, -.3), 45, roll=-4 + 6 * k); f = chain_(*[(lambda im, cam, q=q: slashes(im, cam, top + V3(0, .15, .3), t - q, 12, int(q * 100), 1.0, 2.9)) for q in tp], *[(lambda im, cam, q=q: slashes(im, cam, top + V3(0, 1.0, .1), t - q, 10, int(q * 100), 1.5, 3.8, (.10, .30, .55))) for q in an])
    return scene(cam, river("day"), [Obj(cutoff(ms), at=c0 + V3(0, 6, 0), shadow=False)], t, 17, 1., light=SUN, pre=chain_(lambda im, cam: rings(im, cam, V3(0, G, 0), .5 + (t * .8) % .44, 1.5, 4, 4.4), *[(lambda im, cam, q=q: rings(im, cam, V3(0, G, 0), t - q, 1.9, 2, 9)) for q in tp + an]), post=f)

# ---------------------------------------------------------------- 21 "He was already singing."
def leap(x, z, t, t0, T_=.75, h=5., d=1, k=.95):
    """A fish out of the water and back in."""
    u = (t - t0) / T_
    if not .09 < u < .91: return None
    p = V3(x + d * 4.2 * (u - .5), G - .8 + 4 * h * u * (1 - u), z); v = nrm(V3(d * 4.2, 4 * h * (1 - 2 * u), 0)); return Obj(cutoff(fish(p, v, k, .3 * math.sin(t * 30))), at=p, shadow=False, group=None)
@shot(21)
def s21(t, c):
    D = dur(21); k = ease(t, 0, D); dr = afloat(0, 0, t, 24, 20, sdir=V3(.6, .4, .7), shadow=False); L = [(-6.4, -9, .12, .9, 4.2, 1), (7.0, -12, .34, .95, 4.8, -1), (-8.8, -17, .66, .9, 4.6, 1), (5.0, -7, .92, .85, 3.6, -1), (-4.6, -20, 1.0, .9, 4.4, 1)]; fs = [q for q in (leap(x, z, t, t0, T_, h, d) for x, z, t0, T_, h, d in L) if q]
    P = [V3(.8, G + 3.0, .5), V3(-3.0, G + 7.0, 1.2), V3(2.4, G + 11.0, 0), V3(-2.4, G + 15.0, -1.5), V3(3.4, G + 19.0, -3), V3(0, G + 24, -4)]; cam = Cam((-2.0 + 2.6 * k, 1.8, 31 - 3 * k), (0, G + 7.6 + .8 * k, 0), 46, roll=-2 + 3 * k)
    return scene(cam, river("day"), [dr] + fs, t, 30, 1., light=SUN, pre=chain_(lambda im, cam: rings(im, cam, V3(0, G, 0), .4 + (t * .8) % .44, 1.6, 4, 4.4), *[(lambda im, cam, x=x, z=z, q=q, d=d: rings(im, cam, V3(x + 2.1 * d * s_, G, z), t - q, .5, 2, 5)) for x, z, t0, T_, h, d in L for q, s_ in ((t0, -1), (t0 + T_, 1))]), post=chain_(lambda im, cam: ribbon(im, cam, P, t, ease(t, -.25, .9), "#ffe39a", .42)))

# ---------------------------------------------------------------- 22 "He rode the drum up the river"
@shot(22)
def s22(t, c):
    D = dur(22); v = 30.; x = v * t; k = t / D; by = .5 * abs(math.sin(t * 9)); R = rot(Y, 90) @ euler(0, 0, 0); R = rot(Z, 14 + 5 * math.sin(t * 9)) @ rot(Z, -90) @ rot(Y, 40 * t); C_ = V3(x, G + 1.6 + by, 0); ms = cutoff(skindrum(C_ - R @ V3(0, DR["h"] / 2, 0), R, **DR)); at = V3(x, G, 0); cam = Cam((x - 3.5 + 3 * k, 1.0, 33), (x + .8, G + 6.4, 0), 47, roll=3 - 2 * k)
    P = [V3(x + 1, G + 5.6 + by, 1.2), V3(x - 5, G + 8.4, 1), V3(x - 11, G + 6.6, 0), V3(x - 18, G + 9.4, -1), V3(x - 26, G + 8, -2)]
    return scene(cam, river("day", "run", wild=(("tall", 44, 80, 130), ("tree", 60, 30, 50)), plants=[(kd, xx, z, h, i) for kd, xx, z, h, i in FAR if kd != "banana"] + [("tree", xx, -100, 46, i % 9) for i, xx in enumerate(range(130, 330, 30))]), [Obj(ms, at=C_, sdir=V3(.6, .4, .7), shadow=False)], t, 32, 1.1, light=SUN, pre=lambda im, cam: wake(im, cam, at, 1, t, 1.15, 9), post=chain_(lambda im, cam: bowwave(im, cam, V3(x + 3.4, G, .6), 1, t, .80), lambda im, cam: ribbon(im, cam, P, t, 1., "#ffe39a", .36, 26)))

# ---------------------------------------------------------------- 23 "to his aunt,"
@shot(23)
def s23(t, c):
    D = dur(23); k = ease(t, 0, D); g = ease(t, .15, .42); x = 12 - 9 * ease(t, -.3, D + .1); a = Act(actor("aunt"), -4.4, 2.0, 8 + 26 * g); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), (2, 18 * g, 0)); a.stand(.12, .2); down(a, "L"); a.hand("R", lerp((.25, -.84, .10), (.02, -.05, .62), g), (1, -.4, -.3), lerp((0, -1, .2), (-.7, .55, .5), g), lerp((1, 0, .2), (0, .9, .6), g), 20, 5); a.done()
    M = Who("aunt", a, dict(lid=.20 - .06 * g, brow=.03 * g, look=(.45 * g, -.15), smile=.35 * ease(t, .5, .8), open=.12 * g), t, sk="a23"); cam = Cam((-2.0 + .8 * k, 3.4, 33 - 2 * k), (-.9, 0, -4), 46, roll=1.2 - 1.2 * k); at = V3(x, G, -20)
    return scene(cam, river("day", "bank", near=-7.), [Obj(pot(-9.2, 4.5, .95), at=V3(-9.2, G + 2, 4.5)), M, afloat(x, -20, t, 60, 20, sink=-.6, shadow=False, blur=.8)], t, 27, 1.1, light=SUN, shadow=SH, pre=chain_(lambda im, cam: wake(im, cam, at, -1, t, 1.1, 8), lambda im, cam: bowwave(im, cam, V3(x - 2.8, G, -19), -1, t, .9)))

# ---------------------------------------------------------------- 24 "and she cut it open."
@shot(24)
def s24(t, c):
    D = dur(24); th = .52; s_ = ease(t, .20, th); o = pop(t, .74, 1.10); k = ease(t, 0, D); c0 = V3(1.0, G, 3.4); top = c0 + V3(0, DR["h"], 0); a = Act(actor("aunt"), -2.0, -3.6, 10); a.torso(0, 1.2 - .8 * o, .5, (0, 0, 0), (26 - 26 * o, 4, 0), (20 - 24 * o, 14, 0)); a.stand(.12, .15); K0, K1 = top + V3(-3.0, 1.0, .6), top + V3(3.0, .9, 1.2); hk = lerp(K0, K1, s_) if t < th else lerp(K1, a.sh["upperarm01.R"] + a.F @ V3(-1.6, -3.4, 1.4), ease(t, th, th + .3))
    h, d = a.grip("R", hk, nrm(V3(.35, -1, .25)), (0, .3, 1), pole=(1, .1, -.5), world=True); kn = [tube([h - d * 1.0, h + d * .5], .17, "stock_l", "spear", 9), loft([h + d * .5, h + d * 1.4, h + d * 2.6], [.05, .05, .01], [.24, .34, .03], "iron_l", 12, up=V3(1, 0, 0))]; a.hand("L", (0, 0, 0), (1, .1, -.5), (.1, -.35, 1), (0, 1, .3), 14, 7, w=lerp(top + V3(3.0, .9, -2.6), a.sh["upperarm01.L"] + a.F @ V3(2.6, -.5, 3.4), o))
    M = Who("aunt", a, dict(lid=.26 - .10 * o, knit=.35 * (1 - o), look=(.1, -.6 + .5 * o), smile=.75 * o, open=.35 * o), t, extra=kn, sk="a24", group="d"); ms = skindrum(c0, **DR); r = DR["r"]; it = [M]
    if t >= .74: ms.pop(); ms += [lathe([(0, 0), (r * .93, 0)], "ink", top - V3(0, .06, 0), n=40)]; b = Act(actor(B), 1.0, 3.6, -4, lift=1.0 + 6.2 * o); b.torso(0, 0, 0, (0, 0, 0), (-4, 0, 0), (-8, 0, 4 * math.sin(t * 12))); b.stand(0, 0); b.hand("L", (.50, .82, .15), (1, 0, -.4), (.25, 1, 0), (0, .1, 1), 8, 10); m = baby(b, t, at=(.48, .62, .20), d=(.30, 1, .05), sway=math.sin(t * 13)); it.append(Who(B, b, dict(lid=.20, smile=.85, open=.45, brow=.03), t, extra=m, sk="b24", group="d"))
    gl = V3(0, .12, .9); e = lerp(K0, K1, s_); cam = Cam(V3(-1.6 + 1.6 * k, 4.6 + .6 * o, 26 - 2.0 * k) + jitter(t, [.76], .3), (.3, 2.4 + 1.2 * o, 0), 46, roll=-2 + 2 * k)
    def slit(im, cam):
        if t < .22 or t > .80: return im
        P = cam.proj(np.array([top + V3(-3.0, .22, 1.0), lerp(top + V3(-3.0, .22, 1.0), top + V3(3.0, .22, 1.6), s_ * .5) + V3(0, 0, .28 * s_), lerp(top + V3(-3.0, .22, 1.0), top + V3(3.0, .22, 1.6), s_), lerp(top + V3(-3.0, .22, 1.0), top + V3(3.0, .22, 1.6), s_ * .5) - V3(0, 0, .28 * s_)])); im = np.ascontiguousarray(im).astype(np.float32); Q = np.round(P[:, :2] * 16).astype(np.int32); cv2.polylines(im, [Q], True, (.08, .06, .07), 7, cv2.LINE_AA, 4); cv2.fillPoly(im, [Q], tuple(float(v) / 255 for v in bgr("#ffe9a8")), cv2.LINE_AA, 4); return im
    w = max(0, bump(t, .76, .07)) * .8; return scene(cam, river("day", "bank2", near=-9.), it + [Obj(ms, at=c0 + V3(0, 5, 0), group="d")], t, 26, 1.1, light=SUN, shadow=SH, post=chain_(slit, lambda im, cam: slashes(im, cam, top + V3(0, 1.5, 1), t - .76, 14, 5, 3.0, 7.0, (.95, .98, 1.)), lambda im, cam: im * (1 - w) + w * np.array([.75, .92, 1.])))

# ================================================================ E: he comes back
def flicker(t, T_): return max([0.] + [max(math.exp(-max(0, t - q) * 9) * (t >= q), .7 * math.exp(-max(0, t - q - .11) * 14) * (t >= q + .11)) for q in T_])
def lightup(im, f, k=.55): return np.clip(im * (1 + .55 * f) + f * k * np.array([.34, .28, .26]), 0, 1)
# ---------------------------------------------------------------- 25 "Mwindo came back"
@shot(25)
def s25(t, c):
    v = 6.4; k = t / dur(25); a = walk(actor(B), v * t, 0, -8.5, 0, heavy=1.9, lean=-4, arms="L", clench=66, head=(2, 0, 0)); m = baby(a, t, at=(.56, .10, .40), d=(.42, 1, -.05), sway=1.0 + .4 * math.sin(t * 7)); f = flicker(t, (.35, 1.05)); M = Who(B, a, dict(lid=.30, knit=.55, brow=-.01, look=(0, .05)), t, extra=m, sk="b25", grade=tuple(np.array(SG) + .35 * f), sdir=(-.5, .5, .5)); cam = Cam((1.4 - 1.4 * k, -7.2, 13.5), (0, -3.2, -6), 46, roll=-4 + 4 * k)
    return scene(cam, village("storm", "path", huts=(), hill=2.4), [M], t, 17, 1.1, light=(-.3, .6, -.6), shadow=MOON, pre=chain_(lambda im, cam: bolt(im, 250, -20, 900, 7, flicker(t, (.35,)), 8), lambda im, cam: bolt(im, 860, -20, 840, 11, flicker(t, (1.05,)), 8), lambda im, cam: drifting(im, cam, t + 2, "#8f90b8", .35, 0, 5, (-60, -10), 5, 18, 14)), post=lambda im, cam: lightup(im, f))

# ---------------------------------------------------------------- 26 "with lightning."
@shot(26)
def s26(t, c):
    D = dur(26); th = .30; k = ease(t, 0, D); up = ease(t, .02, .24); f = flicker(t, (th, .72)); a = Act(actor(B), -1.6, 7.0, 184); a.torso(0, .1, 0, (0, 0, 0), (-6 * up, 0, 0), (-12 * up, 0, 0)); a.stand(.35, .2, 16); a.fist("L", (.42, -.72, .10)); m = baby(a, t, at=lerp((.45, -.20, .40), (.30, .80, .18), up), d=lerp((.3, 1, .2), (.12, 1, .15), up), sway=1.2 * math.sin(t * 14)); M = Who(B, a, {}, t, extra=m, sk="b26", grade=tuple(np.array((.62, .62, .84)) + .3 * f), sdir=(.2, .6, -.7)); it = []; e = ease(t, th, th + .16)
    for i, (l, x, z, y) in enumerate((("chief", 3.2, -17, -8), ("spear1", -7.2, -20, 20), ("spear3", 9.6, -21, -24))): b = Act(actor(l), x, z, y); b.torso(0, 1.3 * e, -.6 * e, (0, 0, 0), (-16 * e, 0, 0), (-14 * e, 0, 0)); b.stand(.12 if l == "chief" else .6, .2); [b.hand(S, lerp((.25, -.84, .08), (.10, .42 + .1 * i, .62), e), (1, -.4, -.3), lerp((0, -1, .3), (-.4, 1, .2), e), lerp((1, 0, .2), (0, -.1, 1), e), 12, 9) for S in "LR"]; it.append(Who(l, b, shock(.5 * e, look=(0, .2)), t, sk=f"t26{i}", grade=tuple(np.array(SG) + .4 * f), sdir=(0, .8, -.4)))
    cam = Cam(V3(.8 - .8 * k, -4.6, 27) + jitter(t, [th], .7), (.4, 2.2, -8), 52, roll=3 - 3 * k); return scene(cam, village("storm", "hit", huts=((2, -62, 1.35, 4, 0.), (-48, -92, .95, 3, .5), (54, -100, .95, 5, -.5))), it + [M], t, 40, 1., light=(.05, .8, -.6), shadow=MOON, pre=chain_(lambda im, cam: bolt(im, 700, -20, int(cam.proj(np.array([[2., G + 41, -62]]))[0, 1]), 21, max(f, .9 * (th <= t < th + .10)), 17, int(cam.proj(np.array([[2., G + 41, -62]]))[0, 0])), lambda im, cam: bolt(im, 180, -20, 760, 5, flicker(t, (.72,)), 9)), post=chain_(lambda im, cam: lightup(im, f, .9)))

# ---------------------------------------------------------------- 27 "His father ran,"
@shot(27)
def s27(t, c):
    v = 21.; k = t / dur(27); d = v * t; lb = ease(t, .30, .50) * (1 - ease(t, .85, 1.05)); a = run(actor("chiefrun"), d, 0, 0, 62, lean=14, head=(-4, -34 * lb, 0)); x, z = d * math.sin(math.radians(62)), d * math.cos(math.radians(62)); f = flicker(t, (.15, .8)); M = Who("chiefrun", a, dict(lid=.10, brow=.06, knit=-.6, look=(-.5 * lb, 0), smile=-.4, sweat=1), t, sk="c27", grade=tuple(np.array(SG) + .35 * f), sdir=(-.5, .5, .5)); cam = Cam((x * .92 + 3.0, -4.6, z + 28), (x + .6, .4, z), 46, roll=-3 + 3 * k + .6 * math.sin(t * 21))
    return scene(cam, village("storm", "path", huts=(), hill=2.4), [M], t, 28, 1.4, light=(-.3, .6, -.6), shadow=MOON, pre=lambda im, cam: bolt(im, 230, -20, 880, 9, flicker(t, (.15,)), 9), mid=lambda im, cam: dust(im, cam, [(x - 3 * q * .88 - 1, z - 1.6 * q, .12 + .16 * q, q) for q in range(4)], "#8f86a0"), post=lambda im, cam: lightup(im, f))

# ---------------------------------------------------------------- 28 "all the way down"
def pit(x, z, r=5.4, seed=3):
    """A black opening in the ground between roots and stones."""
    o = [lathe([(0, .06), (r, .06)], "ink", V3(x, G, z), n=44)]; g = np.random.default_rng(seed)
    for i in range(15): a = 2 * math.pi * i / 15 + g.uniform(-.1, .1); s = g.uniform(.6, 1.25); o.append(ball(V3(x + math.sin(a) * (r + .3), G + s * .25, z + math.cos(a) * (r + .3)), s, "granite", (1.2, .75, 1.), rot(Y, g.uniform(0, 180)), n=12))
    return o
class Sunk(Who):
    """Somebody going down a hole: nothing below the ground is drawn."""
    def prep(s, skirts):
        super().prep(skirts); o = []
        for m in s.ms: m2 = copy.copy(m); m2.T0 = getattr(m, "T0", m.T); m2.T = np.where((m.V[m.T][:, :, 1].min(1) > G + .12)[:, None], m.T, 0); o.append(m2)
        s.ms = s.sm = o; return s
@shot(28)
def s28(t, c):
    D = dur(28); tj = .34; k = t / D; fy = 0.; z0 = -17 + 24 * min(t, tj)
    if t < tj: a = run(actor("chiefrun"), 24 * t, 0, -17, 0, lean=14, head=(4, 0, 0)); e = {}
    else:
        u = t - tj; y = 13 * u - 42 * u * u; z = z0 + 7.4 * u; a = Act(actor("chiefrun"), 0, z, 0, lift=y); a.torso(0, 0, 0, (10, 0, 0), (22, 0, 0), (-8, 0, 0)); a.foot("L", .5, 2.2, 14, lift=2.6, pitch=20); a.foot("R", .5, -2.6, 14, lift=1.4, pitch=56); w = ease(u, -.05, .17); [a.hand(S, lerp((.42, -.36, .30 - .25 * i), (.66, .74 - .1 * i, .10), w), (1, -.4 + .4 * w, -.5), lerp((.2, -.2, 1), (.3, 1, 0), w), (.3 * (1 - w), .3, 1), 40 - 30 * w, 2 + 7 * w) for i, S in enumerate("LR")]
    M = (Who if t < tj + .1 else Sunk)("chiefrun", a, dict(lid=.08, brow=.07, knit=-.6, look=(0, -.5), smile=-.5, sweat=1), t, sk="c28", grade=(.62, .66, .92), sdir=(-.4, .6, -.4), shadow=t < tj); cam = Cam((2.6 - 2 * k, 9.5 + 1.0 * k, 29 - 1.5 * k), (0, G + 7.6 - 2.6 * k, -6), 50, roll=-4 + 7 * k)
    return scene(cam, forest("night"), [Obj(pit(0, -4.0), at=V3(0, G - 2, -9.5), grade=(.55, .62, .85), shadow=False), M], t, 26, 1., light=(-.3, .8, -.3), shadow=MOON, pre=lambda im, cam: drifting(im, cam, t, "#565c88", .4, 0, 4, (-50, -6), 5, 16, 4))

# ---------------------------------------------------------------- 29 "to the land of the dead."
@shot(29)
def s29(t, c):
    D = dur(29); k = ease(t, -.1, D + .1); a = walk(actor("chiefrun"), 5.0 * t, 1.6, 1.0, 188, heavy=.8, lean=6, head=(4, 26 * math.sin(t * 4), 0)); M = Who("chiefrun", a, dict(lid=.1, brow=.06), t, sk="c29", grade=UG, sdir=(-.3, .8, .3)); it = []
    for i, (l, x, z, y) in enumerate((("shade1", -8.4, -10, 40), ("shade2", 9.0, -12, -36), ("shade3", -13, -26, 28), ("shade4", 13.5, -28, -26), ("shade1", 4.8, -40, -6), ("shade2", -6.0, -42, 8), ("shade4", -20, -48, 20), ("shade3", 20, -50, -18))): tn = ease(t, .1 + .06 * i, .7 + .06 * i); it.append(stander(l, x, z, y, t * .5, i, "down", dict(lid=.36, look=(-x * .03 * tn, -.05)), head=(8 - 6 * tn, (-24 if x > 0 else 24) * (1 - tn), 0), sk=f"s29{i}", grade=UG, blur=.2 + .015 * -z))
    cam = Cam((-3.5 + 3.5 * k, 8.4 - 1.6 * k, 34 - 3 * k), (0, 1.4, -14), 50, roll=1.5 - 1.5 * k); return scene(cam, under(), it + [M], t, 36, .9, light=(.1, .9, .2), shadow=GREYSH, pre=lambda im, cam: drifting(im, cam, t, "#b4bccc", .55, 0, 5, (-90, -14), 5, 26, 2.5), post=lambda im, cam: drifting(im, cam, t + 5, "#aab2c4", .30, 0, 3, (-6, 14), 9, 12, 3))

# ---------------------------------------------------------------- 30 "And the boy went in after him,"
def shaft(im, cam, top, bot, r0=2.2, r1=5.2, col="#ffd98a", amt=.5):
    """A cone of warm light falling from an opening far above."""
    m = np.zeros((H // 4, W // 4), np.float32); q = cam.proj(np.array([top + V3(-r0, 0, 0), top + V3(r0, 0, 0), bot + V3(r1, 0, 0), bot + V3(-r1, 0, 0)]))[:, :2] / 4; cv2.fillConvexPoly(m, np.round(q).astype(np.int32), 1.); e = cam.proj(bot[None])[0]; cv2.ellipse(m, ((float(e[0] / 4), float(e[1] / 4)), (float(2 * r1 * cam.f / e[2] / 4), float(.62 * r1 * cam.f / e[2] / 4)), 0.), 1.3, -1); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 7), (W, H))[..., None] * amt; return np.clip(im + (1 - im * .5) * m * np.array(bgr(col), np.float32) / 255, 0, 1)
@shot(30)
def s30(t, c):
    D = dur(30); k = ease(t, 0, D); y = 17.5 - 15.0 * ease(t, -.25, D - .25); x0 = .4 * math.sin(t * 2.2); a = Act(actor(B), x0, 0, 12 + 14 * math.sin(t * 1.4), lift=y); a.torso(0, 0, 0, (0, 0, 0), (-4, 0, 0), (12, 0, 0)); a.foot("L", 0, .5, 10, lift=1.0, pitch=20); a.foot("R", 0, .7, 10, lift=.5, pitch=20); a.p.solve(); rx = V3(x0, 0, .95); hy = a.sh["upperarm01.L"][1]
    sd = a.F @ V3(-1.75, 0, .75); hc = V3(x0, 0, 0) + sd; [a.fist(S, (0, 0, 0), (.6, -1, -.2), (-.4 if S == "R" else -1, .5, .5), (0, .3, 1), w=hc + V3(0, hy + q, 0)) for S, q in (("L", -.75), ("R", .55))]
    rp = Obj([rope([V3(.2, 46, -.2), hc * .6 + V3(0, y + 14, 0), hc + V3(0, hy + 2.2, 0), hc + V3(0, hy - 2, 0), hc * 1.02 + V3(0, hy - 6, 0), V3(x0 * .8 + .6 * math.sin(t * 3), G + max(.4, y - 3), 1.3)], .13)], at=V3(0, 5, 0), group="r", grade=(1.05, .9, .75)); M = Who(B, a, dict(lid=.28, knit=.35, look=(0, -.35)), t, extra=pouch(a.p, .62) if False else [], sk="b30", group="r", grade=(1.1, .94, .78), sdir=(0, 1, .4)); it = [stander(l, x, z, yy, t * .5, i, "down", dict(lid=.24, look=(-x * .03, .5)), head=(-26, (-10 if x > 0 else 10), 0), sk=f"s30{i}", grade=UG if abs(x) > 8 else (.86, .84, .98), blur=.4) for i, (l, x, z, yy) in enumerate((("shade3", -7.6, -8, 44), ("shade2", 7.8, -9, -42), ("shade1", -12.5, -18, 34), ("shade4", 12.8, -19, -32)))]
    cam = Cam((-2.2 + 2.2 * k, -3.4 + .8 * k, 33 - 2 * k), (0, 4.6 - 2.4 * k, -4), 50, roll=2 - 2 * k); T0, B0 = V3(.2, 60, -.5), V3(0, G, 0); return scene(cam, under(), it + [rp, M], t, 34, 1., light=(.05, 1, .15), shadow=GREYSH, pre=chain_(lambda im, cam: drifting(im, cam, t, "#b4bccc", .5, 0, 5, (-90, -14), 5, 26, 2.5), lambda im, cam: shaft(im, cam, T0, B0, amt=.55)))

# ---------------------------------------------------------------- 31 "and brought him home."
@shot(31)
def s31(t, c):
    v = 4.6; k = t / dur(31); a = walk(actor(B), v * t, -2.6, -7.0, 14, heavy=1.6, arms="R", head=(0, 0, 0)); m = [] ; b = walk(actor("chieflow"), v * t, 2.7, -10.2, 14, heavy=.8, lean=30, drop=2.2, arms="L", clench=22, head=(20, -8, 0), cadence=.3); hp = a.shoulder("L") + a.F @ V3(1.05, 1.5, -.2); a.fist("L", (0, 0, 0), (1, 0, -.3), (.5, .8, -.3), (0, .3, 1), w=hp); b.hand("R", (0, 0, 0), (1, -.4, -.4), (-.2, -.9, .5), (1, 0, .2), (18, 40, 54, 60), 2, w=hp + V3(.55, 1.25, -.35)); a.hand("R", (.30, -.80, .1), curl=40)
    m = baby(a, t, at=(.50, .02, .42), d=(.42, 1, -.05)); M = Who(B, a, dict(lid=.27, smile=.4, look=(0, .05)), t, extra=m, sk="b31", grade=MG, group="h", sdir=(-.6, .4, .6)); C_ = Who("chieflow", b, dict(lid=.44, knit=-.5, brow=.015, look=(-.1, -.35), smile=-.15), t, sk="c31", grade=MG, group="h", sdir=(-.6, .4, .6)); cam = Cam((-2.0 + 1.0 * k, -3.0, 24), (-.2, .6, -6), 48, roll=-1.5 + 1.5 * k); return scene(cam, village("dawn", "return", huts=((-36, -84, 1.0, 3, .5), (30, -96, 1.2, 4, -.2), (70, -110, .95, 5, -.5))), [M, C_], t, 31, 1.1, light=(-.5, .5, -.5), shadow=LOWSUN, pre=lambda im, cam: drifting(im, cam, t, "#ffe9cc", .35, 0, 4, (-70, -20), 7, 16, 3))

# ================================================================ F: what he did
def kneeler(look, x, z, yaw, t, low=3.4, lean=20., head=(26, 0, 0), arms=True):
    """Down on both knees, sitting back on the heels."""
    a = Act(actor(look), x, z, yaw); a.sink(1., -(a.Ls * .93 + 2.)); a.torso(.04 * math.sin(t * 2), low * .5, -low * .35, (0, 0, 0), (lean, 0, 0), head); a.foot("L", .3, 0, 6); a.foot("R", .3, 0, 8)
    if arms: [a.hand(S, (0, 0, 0), (1, -.2, -.6), (-.45, -.75, .5), (0, .5, 1), 26, 4, w=a.sh["upperarm01." + S] * [0, 1, 0] + a.o * [1, 0, 1] + a.F @ V3((1 if S == "L" else -1) * .95, -4.6, 2.9)) for S in "LR"]
    return a
# ---------------------------------------------------------------- 32 "Then he did what nobody expected."
@shot(32)
def s32(t, c):
    D = dur(32); k = ease(t, 0, D); st = 1.35; b = kneeler("chieflow", 3.6, 0, -62, t); C_ = Who("chieflow", b, dict(lid=.50, knit=-.4, look=(0, -.4), smile=-.2), t, sk="c32", group="m"); g = ease(t, 1.75, 2.15)
    if t < st: a = walk(actor(B), 4.0 * t, -8.6, 1.4, 82, heavy=1.6, arms="L", clench=40, head=(-4, -14, 0))
    else: a = Act(actor(B), -8.6 + 4.0 * st * math.sin(math.radians(82)), 1.4 + 4.0 * st * math.cos(math.radians(82)), 72); a.torso(0, 0, .2 * g, (0, 0, 0), (2 * g, 0, 0), (-6, -10, 0)); a.stand(.15, .15); a.hand("L", lerp((.28, -.82, .12), (.02, .30, .86), g), (1, -.4, -.3), lerp((0, -1, .2), (0, .35, 1), g), lerp((1, 0, .2), (.1, 1, -.35), g), 10, 8)
    m = baby(a, t, at=(.42, -.55, .30), d=(.25, 1, .15)); M = Who(B, a, dict(lid=.26, knit=.25 * (1 - g), look=(.1, .05)), t, extra=m, sk="b32", group="m"); it = []
    for i, (l, x, z, y, ar) in enumerate((("spear1", -8.8, -9, 34, spearman), ("nyamwindo", -4.8, -11, 18, "clasp"), ("elder", -.6, -13, 4, "down"), ("wife5", 3.8, -12, -10, "mouth"), ("spear3", 8.6, -9.5, -28, spearman), ("spear2", 13, -13, -34, "down"), ("wife2", -13, -14, 38, "clasp"))): it.append(stander(l, x, z, y, t, i, ar, dict(lid=.18, brow=.03 + .03 * g, knit=-.3, look=(-x * .03, -.45), open=.18 * g * (i % 2)), head=(16, 0, 0), sk=f"t32{i}", blur=.35))
    cam = Cam((5.0 - 6.5 * k, -1.6 + .6 * k, 34 - 6 * k), (-.8, .2, -2), 47, roll=1.5 - 2 * k); return scene(cam, village("day"), it + [C_, M], t, 33, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 33 "He forgave him,"
@shot(33)
def s33(t, c):
    D = dur(33); k = ease(t, 0, D); g = ease(t, .02, .36); up = ease(t, .5, .85); b = kneeler("chieflow", 3.0, -1.0, -56, t, head=(30 - 16 * up, 0, 0), lean=40, low=4.6, arms=False); down(b, "L"); down(b, "R"); b.p.solve(); fh = b.p.at("head", (.45, .55, .95)); ck = b.sh["upperarm01.L"] + V3(-1.15, -1.5, 1.1); sp = fh + V3(-3.4, 0, 2.0); a = Act(actor(B), sp[0], sp[2], 66); a.torso(0, 0, .3, (0, 0, 0), (6, 0, 0), (-10, 4, -4)); a.stand(.15, .3); a.hand("R", (0, 0, 0), (1, -.6, -.3), (-.1, .55, 1), (1, .1, .1), (8, 10, 13, 17), 8, w=lerp(a.shoulder("R") + V3(1.0, -.6, .8), ck, g)); down(a, "L")
    C_ = Who("chieflow", b, dict(lid=1.05 - .78 * up, knit=-.75, brow=.02 + .02 * up, look=(-.35, -.10), smile=-.10 + .15 * up, tear=1 * (t > .45), trail=1), t, sk="c33", group="m"); M = Who(B, a, dict(lid=.28, smile=.45, look=(.1, .30)), t, sk="b33", group="m"); cam = Cam(V3(fh[0] - 1.6 + 1.0 * k, fh[1] + .8, 21 - 2.6 * k), V3(fh[0] - .2, fh[1] - .6, 0), 42, roll=-1.2 + 1.2 * k); return scene(cam, village("day"), [C_, M], t, 20, 1.7, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 34 "and shared the throne."
def throned(t, k, ex1=None, ex2=None, hb=(0, 0, 0), hc_=(0, 0, 0), g1=None, sk="34"):
    """The two of them on the long seat: he sits exactly as his father does."""
    br, dr = idle(t); a = sitter("chiefrun", 3.0, -5, -6, 4.7, .05, .75, br, dr, (-2, 0, 0), hc_); onknees(a, "L", 7.0, 1.7); onknees(a, "R", 7.0, 1.7); b = sitter(B, -3.6, -3.3, 8, 4.85, 0, .2, 0, 0, (-4, 0, 0), hb); sw = math.sin(t * 5)
    for S, sx in (("L", 1), ("R", -1)): b.foot(S, yaw=10, pole=(.1, .8, 1), pitch=-8, w=b.o * [1, 0, 1] + b.F @ V3(sx * (b.fx + .12), G + 3.6 + .22 * sw * sx, 2.15 + .25 * sw * sx))
    onknees(b, "L", 7.0, 1.0, 1.75); m = baby(b, t, at=(.50, -.20, .42), d=(.34, 1, .05), bag=False); return [Obj(platform(0, -5.6, 16), at=V3(0, G + 3, -5.6), group="p", **(g1 or {})), Who("chiefrun", a, dict(dict(lid=.32, smile=.15), **(ex1 or {})), t, sk="c" + sk, group="p", **(g1 or {})), Who(B, b, dict(dict(lid=.27, smile=.3), **(ex2 or {})), t, extra=m, sk="b" + sk, group="p", **(g1 or {}))]
@shot(34)
def s34(t, c):
    D = dur(34); k = ease(t, 0, D); it = []
    for i, (l, x, z, y) in enumerate((("nyamwindo", -10.4, -12.5, 24), ("wife3", -5.4, -15.5, 12), ("wife5", .2, -16.5, 0), ("wife7", 5.8, -15.5, -12), ("wife4", 10.6, -12.5, -24))): a = Act(actor(l), x, z, y); a.torso(.25 * math.sin(t * 8 + i), .35 * abs(math.sin(t * 8 + i)), 0, (0, 0, 0), (0, 0, 0), (-4, 0, 5 * math.sin(t * 8 + i))); a.stand(.12, .1); [a.hand(S, (.42, .62 + .12 * math.sin(t * 8 + i + (S == "L")), .15), (1, 0, -.3), (.1, 1, 0), (0, .1, 1), 8, 9) for S in "LR"]; it.append(Who(l, a, dict(lid=.24, smile=.75, open=.2 * (i % 2)), t, sk=f"w34{i}", blur=.35))
    cam = Cam((-3.0 + 2.6 * k, -2.6 + .4 * k, 34 - 5 * k), (-.2, .9, -5), 46, roll=-1.5 + 1.5 * k); return scene(cam, village("day", "house", huts=((0, -52, 1.6, 4, 0.), (-62, -100, .95, 3, .5), (64, -104, .95, 5, -.5))), it + throned(t, k), t, 34, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 35 "Strength, or a mistake?"
@shot(35)
def s35(t, c):
    D = dur(35); k = ease(t, 0, D); g = ease(t, .85, 1.25); f = dict(grade=DG, sdir=V3(-.6, .35, .5)); it = throned(t, k, dict(lid=.34 + .06 * g + .7 * bump(t, .80, .05), look=(-.55 * g, -.30 * g), knit=.30 * g, smile=.0, smirk=0), dict(lid=.27 + .75 * bump(t, 1.55, .05), smile=.12, look=(.45 * ease(t, 1.62, 1.85), .25 * ease(t, 1.62, 1.85))), (0, 0, 0), (4, 0, 0), f, "35"); cam = Cam((-1.2 + .8 * k, 1.8, 24 - 3.4 * k), (-.7 + .4 * k, 1.5, -4), 47, roll=1.2 - 1.2 * k); return scene(cam, village("dusk", "house", huts=((0, -52, 1.6, 4, 0.), (-62, -100, .95, 3, .5), (64, -104, .95, 5, -.5))), it, t, 22, 1.4, light=(-.35, .5, -.8), shadow=LOWSUN)

# ---------------------------------------------------------------- 36 "The son he tried to bury"
@shot(36)
def s36(t, c):
    D = dur(36); k = ease(t, -.1, D + .1); br, dr = idle(t); a = Act(actor("chief"), 3.0, -7.0, -16); a.torso(br, dr, 0, (0, 0, 0), (10, 0, 0), (24, 0, 0)); a.stand(.12, .1); down(a, "L"); down(a, "R"); M = Who("chief", a, dict(lid=.46, knit=-.55, brow=.02, look=(-.05, -.5), smile=-.25), t, sk="c36", grade=DG, sdir=(-.6, .4, -.3)); st = [(-.6 - .95 * i + .28 * (i % 2 * 2 - 1), 4.4 + 1.25 * i, -36, 1 if i % 2 else -1) for i in range(6)]
    tf = Obj([m for i, (x, z) in enumerate(((-3.4, -1.2), (3.6, .6), (4.2, 2.4), (-4.6, 1.4), (1.2, 4.2))) for m in [loft([V3(x + q * .12, G, z), V3(x + q * .3, G + 1.2 + .2 * (j % 3), z), V3(x + q * .75 + .1 * math.sin(t * 2 + i), G + 1.9 + .2 * (j % 3), z + .1)], [.12, .10, .01], [.05, .04, .01], "grassc" if j % 2 else "grassc_d", 6) for j, q in enumerate((-2, -1, 0, 1, 2))]], at=V3(0, G + 1, 2), grade=DG)
    cam = Cam((-4.2 + 2.4 * k, 3.8 - .8 * k, 31 - 2.4 * k), (.1, -1.0, -2), 47, roll=-1.5 + 1.5 * k); return scene(cam, village("dusk"), [M, Obj(mound(1.2, .8, 4.6, 3.0, 1.5, 1, hole=1.), at=V3(1.2, G, .8), grade=DG, sdir=V3(-.6, .4, -.2)), tf], t, 28, 1., light=(-.35, .42, -.8), shadow=LOWSUN, mid=lambda im, cam: footprints(im, cam, st, 1.3, "#2c1626", .85))

# ---------------------------------------------------------------- 37 "is the one who came looking for him."
@shot(37)
def s37(t, c):
    D = dur(37); k = ease(t, 0, D); g = ease(t, 1.25, 1.75); w = ease(t, .0, 1.3); st = 1.35; a = Act(actor("chieflow"), 4.2, -3.0, -52); hy = G + 1.7; a.torso(.05 * math.sin(t * 2.2), a.hipy - hy, 0, (0, 0, 0), (34 - 14 * g, 0, 0), (34 - 40 * g, 0, 0)); [a.foot(S, yaw=8, pole=(.10, 1, .25), w=a.o * [1, 0, 1] + a.F @ V3(sx * 1.25, 0, 4.4) + V3(0, a.ank, 0)) for S, sx in (("L", 1), ("R", -1))]; a.p.solve(); [a.hand(S, (0, 0, 0), (1, -.3, -.4), (-1, -.1, .3), (.2, .2, 1), 30, 3, w=a.o * [1, 0, 1] + a.F @ V3(sx * .75, 0, 5.2) + V3(0, G + 4.3 - .4 * (S == "L"), 0)) for S, sx in (("L", 1), ("R", -1))]
    lit_ = lerp((.44, .48, .70), (1.02, .88, .74), w); C_ = Who("chieflow", a, dict(lid=1.05 - .85 * g, knit=-.6, brow=.05 * g, look=(-.10, .10), open=.10 * g, smile=.12 * ease(t, 2.1, 2.7)), t, sk="c37", group="e", grade=tuple(lit_), sdir=(-.9, .3, .3)); v = 5.6
    if t < st: b = walk(actor(B), v * t, -11.2, .6, 86, heavy=1.6, arms="L", clench=30, head=(-4, 0, 0))
    else: b = Act(actor(B), -11.2 + v * st, .6 + .4, 80); sl = 1 - ease(t, st, st + .32); br, dr = idle(t, 0, .5); b.torso(br, dr + .55 * sl, .3 * g, (0, 0, 0), (4 * g, 0, 0), (-6, -16 + 6 * g, 0)); b.stand(.15 * (1 - sl), .2 + .7 * sl); b.hand("L", lerp((.28, -.80, .12 + .30 * sl), (.10, -.02, .92), g), (1, -.4, -.4), lerp((0, -1, .2), (.05, .05, 1), g), lerp((1, 0, .2), (.25, -1, .1), g), 12, 8)
    m = baby(b, t, at=(.42, -.55, .30), d=(.30, 1, -.35)); b.p.solve(); hd = b.p.at("head", (0, .3, 0)); M = Who(B, b, dict(lid=.26, smile=.45 * g + .1, look=(.05, -.05)), t, extra=m, sk="b37", group="e", grade=(1.12, .98, .82), sdir=(.2, .9, .4)); it = [stander(l, x, z, y, t * .5, i, "down", dict(lid=.34, look=(-x * .02, -.2)), head=(8, 0, 0), sk=f"s37{i}", grade=(.66, .72, .94), blur=.9) for i, (l, x, z, y) in enumerate((("shade2", -9.5, -26, 20), ("shade3", 10.5, -28, -20), ("shade1", 1.0, -36, 0)))]
    cam = Cam((-1.8 + 1.6 * k, -3.6 + .6 * k, 29 - 4.2 * k), (-.3, -2.2 + .4 * k, -1), 46, roll=1.2 - 1.2 * k); return scene(cam, under(), it + [C_, M], t, 28, 1.1, light=(.75, .6, .1), shadow=GREYSH, pre=chain_(lambda im, cam: drifting(im, cam, t, "#9aa2b8", .45, 0, 5, (-90, -14), 5, 26, 2.5), lambda im, cam: lampglow(im, cam, [hd + V3(0, .5, 0)], 9., .55, "#ffcf7a", 2.6)))
