"""The shots. Times inside a shot are seconds since its cut."""
from inkedkit import *
from inkedkit import mh
from inkedkit.mh import euler
from sets import *
from things import *
from cast import WEAR

def idle(t, s=0., amt=1.): return .06 * amt * math.sin(t * 2.3 + s), .05 * amt * math.sin(t * 2.3 + s)
def bump(t, a, w=.06): return math.exp(-((t - a) / w) ** 2)
def said(t, W): return max([0.] + [math.sin(math.pi * (t - a) / (b - a)) for a, b in W if a <= t < b])
class Who(Fig):
    def __init__(s, look, a, ex=None, t=0., extra=(), **k): a.done(); s.t = t; w = WEAR.get(look); super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=list(extra) + (w(a.p, t) if w else []), **k)
def scene(cam, bg, items, t, focus=26., blur=.8, **k): return dict(cam=cam, bg=lambda c: bg.render(c, focus=focus, blur=blur, t=t), items=items, **k)
def chain_(*f):
    def g(im, cam):
        for q in f: im = q(im, cam) if q else im
        return im
    return g
SUN = (.45, .75, .55); SH = dict(blur=4, dark=.42, col="#5a2f2a"); LOWSUN = dict(blur=5, dark=.46, col="#2a1f30"); MOON = dict(blur=5, dark=.5, col="#040a18"); GREYSH = dict(blur=7, dark=.30, col="#1a1c34")
NG = (.56, .66, .94); DG = (1.02, .82, .74); MG = (1.05, .95, .86); RG = (1.08, .78, .76); WG = (1.0, .92, .82)          # night, dusk, morning, the sorcerer, the battle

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
SKY = "#fff2cf"

# ================================================================ A: the boy who can't stand
def court1(): return court("day", "throne", house=(6, -112, {}), side=((-52, -118, 1.0, 3, .5), (70, -108, 1.0, 5, -.5)))
THR = lambda z, t, x=0., **k: [Obj(dais(x, z), at=V3(x, G + 1, z), group="t", **k), Obj(seat(x, z - .6, 3.16), at=V3(x, G + 5, z), group="t", **k), Obj(umbrella(x + 1.6, z - 4.0, 27, 9.5, t), at=V3(x, G + 12, z - 4), group="t", **k)]
# ---------------------------------------------------------------- 1 "This boy will rule an empire."
@shot(1)
def s1(t, c):
    D = dur(1); k = ease(t, 0, D); g = ease(t, 1.95, 2.35); br, dr = idle(t); a = onground("boy", -.6, 5.0, 26, br * .5, 12, (-2 - 5 * g, -20 + 8 * math.sin(t * 1.1) * (1 - g) - 6 * g, 5 * g)); flat(a, "L", 2.3, .6); flat(a, "R", 2.4, .4)
    M = Who("boy", a, dict(lid=.25 + .8 * bump(t, 1.05, .05), look=(.25 * math.sin(t * 1.1) * (1 - g), .05), smirk=.55 * g, smile=.10 * g, arch=(0, .05 * g)), t, sk="b1", sdir=(.6, .5, .6)); it = THR(-15, t, 1.4) + [stander(l, x, z, y, t, i, spearman if i < 2 else "clasp", dict(look=(-x * .03, -.1)), sk=f"c1{i}", blur=.5) for i, (l, x, z, y) in enumerate((("ct4", -10.4, -10, 24), ("ct5", 10.6, -10.5, -24)))]
    cam = Cam((3.4 - 3.4 * k, 6.5 - 5.5 * k, 35 - 10.5 * k), (.3 - .3 * k, -.4 - 3.0 * k, -3), 48, roll=-2.5 + 2.5 * k); return scene(cam, court1(), it + [M], t, 30 - 7 * k, 1.0, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 2 "But he is seven years old, and he"
@shot(2)
def s2(t, c):
    D = dur(2); k = t / D; u = ease(t, .55, 1.5) * (1 - .5 * ease(t, 1.9, D + .2)); tr = math.sin(t * 34) * .10 * u; a = onground("boy", 1.6, 4.0, -38, .1 * tr, 12 + 22 * u, (-10, -14, 0), out=1.5, reach=.60 - .10 * u); a.torso(tr * .4, a.hipy - (G + 1.45 + 1.5 * u), -.7 * u, (14 * u, 0, 0), (12 + 26 * u, 0, 0), (-8 + 4 * u, -8, 0)); [a.foot(S, yaw=30, pole=(1.1, .8, .4), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + 1.3), 0, 3.9 - .5 * u) + V3(0, G + .62, 0)) for S, sx in (("L", 1), ("R", -1))]; flat(a, "L", 2.2, .5 + .4 * u); flat(a, "R", 2.2, .3 + .4 * u)
    M = Who("boy", a, dict(lid=.28, knit=.75 * u, teeth=.35 * u, open=.06 * u, look=(-.1, -.1 * u), sweat=u > .7), t, sk="b2", sdir=(.6, .5, .6)); v = 19.; it = []
    for i, (l, x0, z, ph) in enumerate((("kid1", -13, -6.5, .0), ("kid2", -23, -9.0, .4), ("kid3", -34, -7.4, .7))): d = v * t * (1 - .05 * i); it.append(Who(l, run(actor(l), d, x0, z, 90, lean=12, step=9.5, phase=ph, head=(-4, 0, 0)), dict(lid=.24, smile=.75), t, sk=f"k2{i}", blur=.25))
    cam = Cam((-2.2 + 2.4 * k, -3.8, 31 - 2.5 * k), (-.2, -1.8, -2), 44, roll=1.5 - 2.5 * k); return scene(cam, court("day"), it + [M], t, 27, 1.1, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, [(x0 + v * t - 2.5 - 2.2 * q, z, .1 + .14 * q, q + i) for i, (x0, z) in enumerate(((-13, -6.5), (-23, -9), (-34, -7.4))) for q in range(2)], "#e0b070"))

# ---------------------------------------------------------------- 3 "still can't stand up."
@shot(3)
def s3(t, c):
    D = dur(3); th = .50; u = ease(t, .0, .16) * (1 - ease(t, .24, th)); f = ease(t, .24, th); aft = max(0, t - th); j = math.exp(-aft * 6) * math.sin(aft * 30) * (t > th) * .14; hd = ease(t, .85, 1.2)
    a = Act(actor("boy"), .6, 4.5, -34); h = 1.45 + 3.4 * u * (1 - f) + 1.2 * (1 - f) * (t < .3) - j; a.torso(.6 * f, a.hipy - (G + max(1.45, h)), -1.0 * f, (-6 + 16 * (1 - f), 0, -4 * f), (8 + 30 * (1 - f) - 14 * f + 18 * hd, 0, -8 * f), (-6 + 24 * hd, 6 * hd, -6 * f)); [a.foot(S, yaw=32, pole=(.8, 1, .3), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + .5 + .5 * f), 0, 3.0 + 3.0 * f) + V3(0, G + .72 + .7 * bump(t, th + .07, .06), 0)) for S, sx in (("L", 1), ("R", -1))]
    w0 = ease(t, .16, .34); [a.hand(S, (0, 0, 0), (1, -.1 + .4 * w0 * (1 - f), -.5), (.25 * sx, -.18 + 1.0 * w0 * (1 - f), 1), (0, 1, .12), 10, 9, w=lerp(lerp(a.o * [1, 0, 1] + a.F @ V3(sx * 2.0, G + .42, .9), a.sh["upperarm01." + S] + a.F @ V3(sx * 3.2, .8, 1.2), w0), a.o * [1, 0, 1] + a.F @ V3(sx * 2.7, G + .42, -1.0), f)) for S, sx in (("L", 1), ("R", -1))]
    M = Who("boy", a, dict(lid=.28 + .8 * bump(t, th + .06, .09), brow=.05 * (1 - hd), knit=-.55 * f, look=(0, -.45 * hd), open=.28 * f * (1 - hd), teeth=.4 * (1 - f), smile=-.35 * hd), t, sk="b3", sdir=(.6, .5, .6)); it = [stander(l, x, z, y, t, i, ar, dict(lid=.26, smile=sm, look=(-x * .03, -.45)), head=(18, 0, 0), sk=f"c3{i}", blur=.5) for i, (l, x, z, y, ar, sm) in enumerate((("kid1", -7.2, -7, 22, "mouth", .5), ("kid2", -3.6, -9, 10, "hips", .5), ("ct2", 5.6, -9.5, -14, "clasp", -.1), ("kid3", 9.4, -7.5, -28, "down", .4)))]
    cam = Cam(V3(1.6 - 1.4 * ease(t, 0, D), -5.6, 24 - 1.0 * ease(t, 0, D)) + jitter(t, [th], .35), (.2, -2.9, 0), 47, roll=-2.5 + 2.5 * ease(t, 0, D)); return scene(cam, court("day"), it + [M], t, 21, 1.2, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, [(.4 + q, 4.0, t - th, i) for i, q in enumerate((-2.8, 2.8, -1.4, 1.4))], "#e6b878"))

# ================================================================ B: old Mali
# ---------------------------------------------------------------- 4 "In old Mali,"
@shot(4)
def s4(t, c):
    D = dur(4); k = ease(t, -.2, D + .2); r = np.random.default_rng(5); P = []
    for _ in range(900):
        x, z = r.uniform(-96, 96), r.uniform(-215, -26)
        if (abs(x) > 15 + .03 * (z + 215)) and not (abs(x) < 52 and z < -146) and all(math.hypot(x - q[0], z - q[1]) > 21 for q in P): P.append((x, z, r.uniform(.40, .56), int(r.integers(0, 20)), r.uniform(-.7, .7)))
    bg = court("day", "wide", house=(0, -186, dict(w=72, d=40, h=42, bays=7, tall=.36)), side=P, plants=[("baobab", -34, -64, 40, 1), ("baobab", 36, -104, 46, 2), ("baobab", -96, -120, 56, 3), ("acacia", 34, -40, 24, 4), ("acacia", -78, -52, 26, 5), ("baobab", 110, -190, 60, 6)], water=lambda X_, Z_: 17 - np.abs(Z_ + 330 + 30 * np.sin(X_ * .012)), hill=.7, bushes=260, keep=lambda x, z: math.hypot(x / 60, (z + 130) / 60) > 1)
    cam = Cam((-20 + 14 * k, 78 - 8 * k, 74 - 12 * k), (-3 + 3 * k, -6, -112), 50, roll=1.5 - 1.5 * k); return scene(cam, bg, [], t, 210, .5, pre=lambda im, cam: birds(im, cam, t, 8, 3, (-20, 74, -300), (.97, .97, .95)))

# ---------------------------------------------------------------- 5 "his mother once asked"
@shot(5)
def s5(t, c):
    D = dur(5); k = ease(t, 0, D); g = ease(t, .35, .8); a = Act(actor("mother"), -3.5, 1.0, 58); br, dr = idle(t); a.torso(br, dr + .2, .4 * g, (0, 0, 0), (14 + 5 * g, 0, 0), (-4, -16, 0)); a.stand(.12, .25); [a.hand(S, lerp((.10, -.55, .45), (-.12, -.30, .78), g), (1, -.6, -.3), lerp((-.2, 0, 1), (-.12 * 1, .22, 1), g), (.25, 1 - 2 * 1, .1) if False else (.2, -1, .15), 16, 4) for S in "LR"]
    M = Who("mother", a, dict(lid=.28, brow=.03, knit=-.45, look=(.1, .25), open=say(start(5) + t, .5) * 0 + .22 * said(t, ((.55, .8), (.9, 1.2), (1.3, 1.6))), smile=.12), t, sk="m5", group="p"); b = Act(actor("queen"), 5.0, -1.5, -46); b.torso(br, dr, 0, (0, 0, 0), (-4, 8, 0), (-6, 16 - 12 * g, 0)); b.stand(.1, .15); hips(b, "R"); b.hand("L", (.25, -.84, .08), curl=26); Q = Who("queen", b, dict(lid=.42, look=(.35 * g, -.35), smile=-.1, arch=(.04 * g, 0)), t, sk="q5", group="p")
    it = [Obj(leafbasket(1.2, -4.8, r=2.8, seed=2), at=V3(1.2, G + 1, -4.8))]; cam = Cam((-1.8 + 1.6 * k, .6, 35 - 3 * k), (.5, .6, -2), 43, roll=1 - 1 * k); return scene(cam, court("day", "side", house=(-40, -92, dict(yaw=18)), side=((44, -90, 1.1, 5, -.5), (84, -128, 1.0, 6, -.6)), plants=[("baobab", 14, -84, 60, 2), ("baobab", 96, -170, 60, 5)]), it + [Q, M], t, 33, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 6 "for a few baobab leaves."
@shot(6)
def s6(t, c):
    D = dur(6); k = ease(t, -.1, D); tr = V3(-3.6, G, -11.0); a = Act(actor("mother"), 4.4, 3.0, 204); a.torso(*idle(t), 0, (0, 0, 0), (-4, 0, 0), (-26, 10, 0)); a.stand(.12, .1); a.hand("R", (.30, .52, .38), (1, -.2, -.3), (.0, .9, .5), (-.3, -.3, 1), 12, 7); down(a, "L")
    M = Who("mother", a, {}, t, sk="m6"); tree = Obj(cutoff(baobab(tr, rot(Y, 20), 1.5, 4, t=t)), at=tr + V3(0, 8, 0)); cam = Cam((2.0 - 2.4 * k, -6.4 + .6 * k, 33 + 1.5 * k), (-.2, 5.6 + 1.0 * k, -4), 54, roll=-3 + 3 * k); return scene(cam, savanna("day", "tree", plants=(("acacia", -60, -110, 30, 3), ("baobab", 60, -140, 58, 2), ("acacia", 90, -150, 30, 4))), [tree, M], t, 30, .9, light=SUN, shadow=SH, post=lambda im, cam: falling(im, cam, t + 2, 16, (0, 5, 3), (18, 26, 10), 3))

# ---------------------------------------------------------------- 7 "The king's first wife mocked her."
@shot(7)
def s7(t, c):
    D = dur(7); k = ease(t, 0, D); L_ = ease(t, .75, 1.05); la = L_ * (.55 + .45 * math.sin(t * 19)); a = Act(actor("queen"), .6, 0, 8); br, dr = idle(t); a.torso(br, dr - .10 * la, 0, (0, 0, 0), (-6 - 7 * L_ + 2 * la, 4, 0), (-2 - 12 * L_ + 3 * la, -14 + 6 * L_, 4 * L_)); a.stand(.1, .15); hips(a, "R"); a.hand("L", lerp((.30, -.40, .50), (.12, -.02, .60), L_), (1, -.6, -.3), lerp((.2, .5, .8), (-.75, .65, .2), L_), (.1, .2, 1), 10, 8)
    M = Who("queen", a, dict(lid=.34 + .20 * L_, look=(-.30, -.30), smile=.35 + .45 * L_, open=.12 + .50 * la, arch=(.04, .09), brow=.02), t, sk="q7", sdir=(.6, .5, .7)); it = [stander(l, x, z, y, t, i, "mouth" if i else "chest", dict(lid=.36, smile=.7, open=.15 + .12 * math.sin(t * 17 + i), look=(-x * .04, -.35)), head=(6, 0, 0), sk=f"c7{i}", blur=.6) for i, (l, x, z, y) in enumerate((("ct1", -5.6, -7.0, 18), ("ct3", 6.6, -7.5, -14)))]
    cam = Cam((-2.0 + 1.6 * k, 2.4 + .6 * k, 22 - 2.0 * k), (.5, 3.0 + .4 * k, 0), 44, roll=2.5 - 3 * k); return scene(cam, court("day"), it + [M], t, 21, 1.3, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 8 "Her own son could pick leaves."
@shot(8)
def s8(t, c):
    D = dur(8); k = ease(t, 0, D); p = ease(t, .15, .55); pl = ease(t, 1.10, 1.24); sh = ease(t, 1.45, 1.85); a = Act(actor("dankb"), -.4, 2.4, 18); a.torso(.1 * math.sin(t * 2), -.12 * p * (1 - sh), 0, (0, 0, 0), (-5 * p, 0, 3 * p), (-20 * p + 22 * sh, 10 * p - 16 * sh, 0)); a.stand(.15, .12); hd = V3(1.5, 6.9, 3.6); lo_ = a.sh["upperarm01.L"] + a.F @ V3(1.0, -.2, 3.0); wst = lerp(lerp(a.sh["upperarm01.L"] + a.F @ V3(.6, -3.6, .5), hd, p) + V3(0, -.7 * pl, 0), lo_, sh); a.hand("L", (0, 0, 0), (1, -.3, -.4), lerp((0, 1, .25), (-.2, .9, .4), sh), (0, .1, -1) if sh < .5 else (.2, .2, -1), 40, 4, w=wst); hips(a, "R"); a.p.solve()
    gr = (a.p.P["finger3-1.L"] + a.p.P["finger3-2.L"]) / 2 - a.F @ V3(0, .6, 0); it = []; br_ = V3(1.4, 9.0 + .35 * bump(t, 1.22, .10) - .30 * (1 - pl) * ease(t, .9, 1.1), 2.6); B_ = [tube([V3(13, 11.8, -1.5), V3(7, 10.6, .6), br_, br_ + V3(-3.6, -.5, .7)], [.62, .46, .30, .12], "bark", n=12)]
    for i in range(11): u = i / 10; q = V3(8.4 - 10.4 * u, 10.7 - 1.9 * u + .3 * bump(t, 1.22, .1), .8 + 2.0 * u); B_ += sprig(q, V3(.35 * math.sin(i * 2.2), -1 if i % 2 else .8, .5), Y if False else Z, 1.05, 5)
    h_ = [m for i, an in enumerate((-22, 6, 30)) for m in sprig(gr, a.F @ rot(Z, an) @ V3(0, 1, .15), Z, .95, 5)] if t > 1.12 else []
    M = Who("dankb", a, dict(lid=.28, look=(.3 * (1 - sh), .5 * p * (1 - sh)), smile=.25 + .5 * sh, smirk=.3 * sh, open=.12 * sh), t, extra=h_, sk="d8"); q_ = stander("queen", -6.6, -5.5, 24, t, 1, "chest", dict(lid=.36, smile=.55, look=(.2, -.2)), head=(6, 10, 0), sk="q8", blur=.4); cam = Cam((-2.4 + 2.2 * k, -2.4, 29 - 2.5 * k), (.2, 1.6, 0), 46, roll=-2 + 2 * k); return scene(cam, court("day"), [q_, Obj(B_, at=V3(3, 10, 2), shadow=False), M], t, 27, 1.1, light=SUN, shadow=SH, post=lambda im, cam: falling(im, cam, max(0, t - 1.1), 6, (1.5, 5.5, 3), (7, 9, 3), 8) if t > 1.15 else im)

# ---------------------------------------------------------------- 9 "Sundiata could only crawl."
@shot(9)
def s9(t, c):
    D = dur(9); k = ease(t, 0, D); a = crawl("boy", 3.1 * t, -.6, -3.2, 8, t, head=(12, -4, 0)); hd = a.p; M = Who("boy", a, dict(lid=.30, knit=-.30, look=(0, .15), smile=-.18), t, sk="b9", sdir=(.6, .5, .6)); it = []
    for i, (l, x, z, y) in enumerate((("ct5", -7.4, -9.5, 30), ("ct3", 7.0, -10, -24), ("dankb", 2.6, -13.5, -6))): it.append(stander(l, x, z, y, t, i, ("hips", "mouth", "hips")[i], dict(lid=.32, smile=.4, look=(-x * .03, -.5)), head=(20, 0, 0), sk=f"c9{i}", blur=.5))
    z = -3.2 + 3.1 * t; cam = Cam((1.8 - 1.6 * k, -6.6 + .4 * k, 20.5), (0, -3.6, 0), 48, roll=-2 + 2 * k); return scene(cam, court("day"), it + [M], t, 20, 1.2, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, [(-.6 + q, z - 5.5, (t * 1.1 + .3 * i) % .8, i) for i, q in enumerate((-1.3, 1.3))], "#e0b070"))

# ================================================================ C: the feeling, and the iron rod
# ---------------------------------------------------------------- 10 "You know that feeling, when people decide"
RING = [("queen", 0, -4.6, 0), ("ct5", -5.4, -3.0, 40), ("ct1", 5.4, -3.2, -40), ("dankb", -3.0, -6.8, 14), ("ct4", 9.4, 1.4, -78), ("ct2", -9.4, 1.2, 80), ("ct3", 3.6, -7.6, -14)]
@shot(10)
def s10(t, c):
    D = dur(10); k = ease(t, 0, D); it = []
    for i, (l, x, z, y) in enumerate(RING):
        a = Act(actor(l), x, z, y); lf = .5 + .5 * math.sin(t * 15 + i * 2); a.torso(.1 * math.sin(t * 2 + i), .1 * lf, 0, (0, 0, 0), (22, 0, 0), (26, 0, 5 * math.sin(t * 1.7 + i))); a.stand(.12, .15); ex = []
        if l in ("queen", "ct5", "dankb"): a.hand("R" if x < 1 else "L", (-.02, -.12, .82), (1, -.4, -.4), (-.05, -.45, 1), (.2, .8, .4), (6, 72, 76, 80), 0, (34, 24)); down(a, "L" if x < 1 else "R")
        elif l in ("ct1", "ct3"): tomouth(a, "L"); down(a, "R")
        else: hips(a, "L"); hips(a, "R")
        it.append(Who(l, a, dict(lid=.38, smile=.65, open=(.12 + .22 * lf) * (i % 3 != 2), look=(0, -.45), arch=(.03, .03)), t, sk=f"r{i}", grade=(.80, .66, .70), sdir=(.2, 1, -.5)))
    cam = Cam((.7 * math.sin(t * .9), G + 1.9 + .3 * k, 9.5 - 1.2 * k), (0, 6.6, -4.2), 74, roll=-5 + 10 * k); return scene(cam, court("day", "up", plants=[], side=()), it, t, 14, .9, light=(.1, .9, -.6), shadow=SH)

# ---------------------------------------------------------------- 11 "what you're worth, before you've even had your turn."
@shot(11)
def s11(t, c):
    D = dur(11); k = ease(t, 0, D); g = ease(t, 1.25, 1.75); a = onground("boy", 0, 0, 6, .15 * math.sin(t * 2), 16 - 8 * g, (26 - 28 * g, -6 + 6 * g, 3 - 3 * g)); flat(a, "L", 2.3, .3); flat(a, "R", 2.3, .3); a.done(); hd = a.sh["head"]
    M = Who("boy", a, dict(lid=.42 - .12 * g + .7 * bump(t, 1.22, .06), knit=-.5 + 1.3 * g, brow=.02 - .04 * g, look=(0, -.40 + .48 * g), smile=-.30 + .1 * g, tear=.8 * (1 - g)), t, sk="b11", grade=(.93, .82, .84), sdir=(.5, .7, .3)); cam = Cam(hd + V3(.6 - .6 * k, .6 - .7 * k, 13.5 - 2.4 * k), hd + V3(0, -.7 + .3 * k, 0), 36, roll=-2 + 2 * k)
    def shades(im, cam):
        m = np.zeros((H // 8, W // 8), np.float32); [cv2.ellipse(m, ((float((q + .05 * math.sin(t * 2 + i)) * W / 8), float(H / 8 * .52)), (float(W / 8 * w), float(H / 8 * 1.3)), float(an)), 1., -1) for i, (q, w, an) in enumerate(((-.02, .34, 8), (1.02, .36, -9), (.30, .12, 4)))]; m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 5), (W, H))[..., None] * .42 * (1 - .75 * g); return im * (1 - m) + m * np.array([.22, .13, .20])
    return scene(cam, court("day", "low", plants=[], side=()), [M], t, 13, 1.7, light=SUN, shadow=SH, post=shades)

# ---------------------------------------------------------------- 12 "So he sent for an iron rod."
@shot(12)
def s12(t, c):
    D = dur(12); v = 5.6; k = t / D; d = v * t; it = []; hy = []; yw = 52; F = rot(Y, yw); o0 = F @ V3(0, 0, -3.0)
    for i, (l, bk, cd) in enumerate((("smith1", 6.2, .0), ("smith2", -8.6, .28))):
        q = o0 + F @ V3(0, 0, bk); a = walk(actor(l), d, q[0], q[2], yw, heavy=1.6, lean=4, cadence=cd, arms="L", clench=40, head=(-2, -14, 0)); s_ = a.shoulder("R") + V3(0, .95, 0); a.hand("R", (0, 0, 0), (1, -.6, .3), (.35, .8, .3), (0, .2, 1), 46, 2, w=s_ + a.F @ V3(-.55, -.45, 1.3)); hy.append(s_); it.append(Who(l, a, dict(lid=.30, knit=.35, look=(-.1, 0), sweat=.6, smile=-.1), t, sk=f"s12{i}", group="c"))
    p0, p1 = hy; dr = nrm(p1 - p0); R_ = rodpath(p0 - dr * 5.4, dr, 25., 0.); it.append(Obj(rod(R_, .46), at=(p0 + p1) / 2 + V3(0, 0, .5), group="c")); cx = float((p0[0] + p1[0]) / 2); side = [stander(l, x, z, y, t, i, ar, shock(.25 * (i % 2), look=((cx - x) * .04, .1)), head=(0, max(-26, min(26, (cx - x) * 3)) - y * .5, 0), sk=f"c12{i}", blur=.4) for i, (l, x, z, y, ar) in enumerate((("ct1", -9.0, -13, 20, "mouth"), ("ct4", -2.0, -15, 0, "down"), ("kid2", 4.6, -12.0, -10, "chest"), ("elder", 10.0, -13.5, -20, "down")))]
    cam = Cam((cx - 2.0 + 2.0 * k, -4.0, 39), (cx + .3, .8, -2), 47, roll=2 - 2 * k); return scene(cam, court("day", "smiths", house=(8, -112, dict(yaw=-6))), side + it, t, 35, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 13 "Hold your breath, until he's standing."
def atrod(t, y, bend=0., pull=0., yaw=52, x=-1.2, z=2.6, lean=16., fold=0., hd=(0, 0, 0), L=12.6, tremble=0., reach_=3.9, hands=(7.3, 9.6)):
    """The boy and the rod. y: how high his hips are, 1.45 sitting to his full height. Returns the pose and the rod's points."""
    a = Act(actor("boy"), x, z, yaw); q = tremble * math.sin(t * 41); full = a.hipy - G; u = np.clip((y - 1.45) / (full - 1.45), 0, 1); a.torso(.5 * q * .2 + .6 * u * 0, a.hipy - (G + y), -1.9 * (1 - u) * u * 2, (10 * (1 - u) * u * 4, 0, 0), (lean, 0, q * 1.5), hd); base = a.o * [1, 0, 1] + V3(0, G - .3, 0) + a.F @ V3(0, 0, reach_); away = nrm(a.F @ V3(0, 0, -1.) * [1, 0, 1]); P = rodpath(base, V3(0, 1, 0) - away * math.tan(math.radians(bend) * .46), L, bend, away, 25); hm = L * .5 * sum(hands) / L; q_ = np.linspace(0, L, 25); P = P + away * (float((np.array([np.interp(hm, q_, P[:, i]) for i in range(3)]) - base) @ -away) + -max(0., min(1., bend / 60.)) * .12)
    for S, sx in (("L", 1), ("R", -1)): a.foot(S, yaw=16, pole=(.35 + .3 * (1 - u), .4 * (1 - u), 1), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + .35), 0, 2.7 * (1 - u) + .2 + (.45 if S == "L" else -.45) * u) + V3(0, lerp(G + .9, a.ank, min(1, u * 3)), 0))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at_ = lambda h: np.array([np.interp(h, s, P[:, i]) for i in range(3)]); a.done()
    for S, h in (("R", hands[0]), ("L", hands[1])): sh_ = nrm(at_(h + .4) - at_(h - .4)); a.grip(S, at_(h), sh_, nrm(a.F.T @ (a.sh["upperarm01." + S] - at_(h))) * [1 if S == "L" else -1, 1, 1] * -1, pole=(1, -.4, -.4), world=True)
    a.done(); return a, P
@shot(13)
def s13(t, c):
    D = dur(13); k = ease(t, 0, D); g = ease(t, .9, 1.3); br = .12 * ease(t, 1.5, 2.1); a, P = atrod(t, 1.45 + br, lean=8 - 6 * br, hd=(-14 * (1 - g), 12 - 6 * g, 0), hands=(4.6, 6.8), x=-1.9, yaw=46, tremble=0)
    M = Who("boy", a, dict(lid=.27 + .8 * bump(t, .95, .05), look=(.05, .4 * (1 - g)), knit=.55 * g, puff=.55 * ease(t, 1.55, 2.0), smile=-.05), t, sk="b13", group="r", sdir=(.6, .5, .6)); it = [stander(l, x, z, y, t, i, ar, dict(lid=.17, brow=.03, knit=-.2, look=(-x * .04, -.35)), head=(16, 0, 0), sk=f"c13{i}", blur=.5) for i, (l, x, z, y, ar) in enumerate((("smith1", 6.6, -7.5, -28, "hips"), ("mother", -6.8, -7.0, 28, "clasp"), ("ct3", -11.5, -12, 34, "mouth"), ("smith2", 11.2, -11, -34, "down"), ("ct5", 1.6, -14, -4, "hips")))]
    cam = Cam((-3.0 + 2.4 * k, -2.6 + .4 * k, 28 - 5.5 * k), (.4, .2 - 1.2 * k, 0), 46, roll=1.5 - 1.5 * k); return scene(cam, court("day"), it + [M, Obj(rod(P), at=P[6], group="r")], t, 26, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 14 "He pulled so hard that"
@shot(14)
def s14(t, c):
    D = dur(14); k = ease(t, 0, D); p = ease(t, .15, .5); a, P = atrod(t, 1.9 + 1.1 * p + .7 * k, bend=16 * p + 10 * k, lean=14 + 10 * p, hd=(-10 * p, -16, 0), hands=(4.8, 7.0), tremble=p, yaw=54, x=-1.6)
    M = Who("boy", a, dict(lid=.40, knit=1., brow=-.02, teeth=.75 * p, open=.10 * p, wide=.3 * p, look=(.1, .1), sweat=1., crease=.5), t, sk="b14", group="r", sdir=(.6, .5, .6)); a.p.solve(); hd = a.sh["head"]; cam = Cam(V3(hd[0] + 3.4 - 1.0 * k, hd[1] + .4, 22 - 1.5 * k) + V3(.05, .04, 0) * math.sin(t * 47) * p, V3(hd[0] + 1.4, hd[1] - 1.0, 0), 42, roll=-3 + 2 * k)
    return scene(cam, court("day", "low2", house=(-14, -100, {})), [M, Obj(rod(P), at=P[8], group="r")], t, 20, 1.5, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 15 "the iron bent like a bow."
@shot(15)
def s15(t, c):
    D = dur(15); k = ease(t, 0, D); b = 26 + 30 * ease(t, .25, 1.25); up = ease(t, .1, 1.7); tr = 1 - ease(t, 1.5, 1.9); a, P = atrod(t, 3.7 + 1.9 * up, bend=b, lean=22 - 21 * up, hd=(-10 + 6 * up, -42, 0), hands=(5.4 + .8 * up, 7.6 + .8 * up), tremble=tr, yaw=84, x=-2.6, reach_=3.9 + .1 * up)
    M = Who("boy", a, dict(lid=.36, knit=1., brow=-.02, teeth=.8, open=.12, wide=.3, look=(.1, .15), sweat=1., crease=.5), t, sk="b15", group="r", sdir=(.6, .5, .6)); it = [stander(l, x, z, y, t, i, ar, shock(.30, look=(-x * .04, -.15)), head=(4, 0, 0), sk=f"c15{i}", blur=.5) for i, (l, x, z, y, ar) in enumerate((("smith2", 8.4, -9.5, -32, "mouth"), ("ct1", -8.6, -10, 32, "mouths"), ("ct4", 4.2, -14, -14, "down")))]
    cam = Cam(V3(-1.6 + 1.6 * k, -5.6 + .6 * k, 29 - 2.0 * k) + V3(.06, .05, 0) * math.sin(t * 47) * tr, (.6, -.4 + .4 * k, 0), 46, roll=3 - 4 * k); return scene(cam, court("day"), it + [M, Obj(rod(P), at=P[8], group="r")], t, 28, 1.1, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, [(P[0][0] + q, P[0][2], (t * .9 + i * .3) % .9, i) for i, q in enumerate((-.6, .7))], "#e6b878"))

# ---------------------------------------------------------------- 16 "And he stood."
@shot(16)
def s16(t, c):
    D = dur(16); g = ease(t, .15, .60); k = ease(t, 0, D); a, P = atrod(t, 5.6 + 40 * g * 0 + (lambda f: (f - 5.6) * g)(Act(actor("boy")).hipy - G - .06), bend=56, lean=1 - 2 * g, hd=(-6 - 2 * g, -42 - 8 * g, 0), hands=(6.2 + .3 * g, 8.4 + .2 * g), yaw=84, x=-1.9, reach_=4.0 - .1 * g)
    M = Who("boy", a, dict(lid=.30, knit=.55 - .3 * g, look=(.1, .10), smile=.55 * g, open=.16 * bump(t, .75, .25), brow=.02 * g, sweat=.7), t, sk="b16", group="r", sdir=(.3, .8, .2)); f = ease(t, .25, .7); hd = V3(-1.0, 1.5, 2.6); cam = Cam((1.0 - 1.0 * k, -7.0, 25 - 2.0 * k), (.4, 1.0 + .8 * k, 0), 52, roll=-4 + 4 * k)
    return scene(cam, court("day", "stand", house=(0, -130, {}), side=((-52, -118, .9, 3, .5), (60, -112, .9, 5, -.5))), [M, Obj(rod(P), at=P[8], group="r")], t, 25, 1.0, light=(.25, .85, .2), shadow=SH, pre=lambda im, cam: rays(im, cam, hd, t, .62 * f))

# ---------------------------------------------------------------- 17 "Then he tore up a whole baobab tree,"
@shot(17)
def s17(t, c):
    D = dur(17); k = t / D; th = 1.55; s_ = ease(t, .1, .8); u = ease(t, th, 2.3); w = math.sin(t * 9) * (1 - u) * .8 * s_; lift = .25 * s_ + 6.2 * u; tl = 2.2 * w * (t < th) - 14 * u; C0 = V3(1.6, G + lift, -.4); R = rot(Z, tl); a = Act(actor("boy"), -1.6 - .4 * u, 4.8, 152); tr = math.sin(t * 43) * (1 - u) * s_; a.torso(.08 * tr, 1.6 - 1.3 * u, -.5, (4, 0, 0), (26 - 30 * u, 0, 1.5 * tr), (-6 - 12 * u, 0, 0)); a.foot("L", .9, .5, 24); a.foot("R", .9, -.5, 24)
    tw = lambda h, an: C0 + R @ (V3(math.cos(an) * 3.2, h, math.sin(an) * 3.1)); hh = 4.4 if True else 0; a.done(); [a.hand(S, (0, 0, 0), (1, -.1, -.3), (-.1, .45, 1), (.9, .1, -.2), 26, 6, w=tw(h, an)) for S, h, an in (("L", 3.9 - .35 * lift, 1.02), ("R", 4.3 - .35 * lift, 2.02))]
    M = Who("boy", a, {}, t, sk="b17", z=None); tree = Obj(cutoff(baobab(C0, R, 1.18, 4, roots=True, shake=(1 - u) * s_, t=t)), at=C0 + V3(0, 6, 0)); hole = Obj(cutoff([ball(V3(1.6, G - .4, -.4), 5.0 * max(.2, s_), "soil", (1.05, .26, .9), dark="soil_d", f=4.)]), at=V3(1.6, G, -2)); cam = Cam(V3(-2.0 + 2.5 * k, -6.2 + .8 * k, 34 + 5 * ease(t, th - .1, D)) + V3(.09, .07, 0) * math.sin(t * 39) * (1 - u) * s_ + jitter(t, [th], .5), (.4, 5.2 + 1.8 * u, 0), 52, roll=2 - 3 * k)
    return scene(cam, savanna("day", "tear", plants=(("acacia", -60, -110, 28, 3), ("baobab", 70, -150, 58, 2), ("acacia", 100, -150, 30, 4))), [hole, tree, M], t, 35, .9, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, [(1.6 + q, 2.0, (t - th) * .8, i) for i, q in enumerate((-5, 5, -2.6, 2.6, 0))], "#c9925a") if t > th else im, post=chain_(lambda im, cam: falling(im, cam, t, 22, (1, 6, 3), (22, 26, 12), 9), *[(lambda im, cam, q=q, i=i: clods(im, cam, V3(1.6 + 2.2 * (i % 3 - 1), G + 1.0, 2.8), t - q, 10 + 16 * (q >= th), i, 8 + 7 * (q >= th), 1. + .4 * (q >= th))) for i, q in enumerate((.35, .75, 1.15, th, th + .06))]))

# ---------------------------------------------------------------- 18 "and carried it home to his mother."
@shot(18)
def s18(t, c):
    D = dur(18); k = t / D; v = 4.6; a = walk(actor("boy"), v * t, 7.2, .6, -42, heavy=1.5, lean=0, arms=False, head=(-4, 24, 0)); F = a.F; sh = a.shoulder("L") * .5 + a.shoulder("R") * .5 + F @ V3(0, 2.1, -2.3); ax = nrm(V3(.50, .86, -.06 + .02 * math.sin(t * 5))); r0 = nrm(np.cross(ax, Z)); R = np.stack([r0, ax, np.cross(r0, ax)], 1); C_ = sh + V3(0, 2.7, 0) - ax * 5.6 + V3(.6, 0, -7.6); a.done(); [a.hand(S, (0, 0, 0), (1, .2, .1), (-.1, .9, -.2), (0, .1, -1), 16, 7, w=a.shoulder(S) + F @ V3(.75 * sx, 1.9, -1.0)) for S, sx in (("L", 1), ("R", -1))]
    M = Who("boy", a, dict(lid=.26, smile=.75, open=.15, look=(.1, .05)), t, sk="b18", group="t"); tree = Obj(baobab(C_, R, 1.0, 4, roots=.55, shake=.4, t=t), at=C_ + ax * 9 - V3(0, 0, 2), group="t"); b = Act(actor("mother"), -6.8, 1.6, 52); g = ease(t, .25, .6); b.torso(0, .1 * abs(math.sin(t * 6)), 0, (0, 0, 0), (-3 * g, 0, 0), (-10 * g, -14, 0)); b.stand(.12, .15); [b.hand(S, (0, 0, 0), (1, -.6, -.3), (-.55, .8, .1), (0, -.2, -1), 14, 6, w=b.sh["head"] + b.F @ V3(sx * 1.35, -1.75, 1.75)) for S, sx in (("L", 1), ("R", -1))]
    Q = Who("mother", b, dict(lid=.10, brow=.07, knit=-.4, open=.45 * g, smile=.35 * g, look=(.2, .15), tear=.7 * (t > .9)), t, sk="m18"); it = [stander("queen", -9.4, -12, 34, t, 1, "mouth", shock(.4, look=(.3, .1)), sk="q18", blur=.6), stander("dankb", -1.8, -13.5, 10, t, 2, "mouths", shock(.4, look=(.2, .1)), sk="d18", blur=.6)]
    cam = Cam((-1.6 + 1.6 * k, -5.4, 42 - 2 * k), (.4, 4.4, -2), 52, roll=-2 + 2 * k); return scene(cam, court("day"), it + [Q, tree, M], t, 36, 1., light=SUN, shadow=SH, post=lambda im, cam: falling(im, cam, t, 14, (4, 6, 2), (24, 24, 8), 5))
# ================================================================ D: the road and the sorcerer
# ---------------------------------------------------------------- 19 "But his half-brother had the throne,"
def seated(look, x, z, yaw, h, apart=.8, reach=0., **k): a = sitter(look, x, z, yaw, h, reach, apart, **k); return a
@shot(19)
def s19(t, c):
    D = dur(19); k = ease(t, 0, D); g = ease(t, .9, 1.4); br, dr = idle(t); y0 = 3.16; a = Act(actor("dankseat"), 0, -4.4, 0); H0 = y0 + 4.45; a.torso(br, a.hipy - (G + H0 + 1.0), 0, (0, 0, 0), (-6, 0, 0), (0, 12 - 12 * g, 3 * g)); [a.foot(S, yaw=14, pole=(.14, .7, 1), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + .8), 0, a.Lt * 1.0) + V3(0, a.ank + y0, 0)) for S, sx in (("L", 1), ("R", -1))]; [a.hand(S, (0, 0, 0), (1, -.4, -.5), (-.1 * sx, -.12, 1), (0, 1, .1), 22, 5, w=a.o * [1, 0, 1] + a.F @ V3(sx * 1.7, 0, 3.4) + V3(0, G + H0 + 1.95, 0)) for S, sx in (("L", 1), ("R", -1))]
    M = Who("dankseat", a, dict(lid=.42, look=(.2 - .2 * g, -.15), smirk=.6 * g, smile=.15), t, sk="d19", group="t"); b = Act(actor("queen"), 5.6, -5.6, -24, lift=y0); b.torso(br, dr, 0, (0, 0, 0), (4, 0, 0), (4, 10, -4)); b.stand(.1, .1); b.hand("R", (0, 0, 0), (1, -.5, -.3), (-.6, -.5, .6), (.1, .9, .3), 18, 5, w=a.shoulder("L") + V3(.35, 1.0, .5)); hips(b, "L"); Q = Who("queen", b, dict(lid=.40, smile=.45, look=(-.15, -.20), arch=(.03, .03)), t, sk="q19", group="t"); it = [Obj(dais(1.0, -5.2, 17), at=V3(0, G + 1, -6), group="t"), Obj(seat(0, -5.0, 3.16, 4.4, 7.0), at=V3(0, G + 5, -5), group="t"), Obj(umbrella(-5.6, -9.6, 25, 9.0, t), at=V3(-5, G + 12, -10), group="t")]
    it += [stander(l, x, z, y, t, i, spearman, dict(look=(-x * .02, 0)), sk=f"g19{i}", blur=.4) for i, (l, x, z, y) in enumerate((("ct4", -10.6, -3.6, 22), ("ct5", 12.6, -4.0, -22)))]; cam = Cam((-3.4 + 2.8 * k, -5.0 + .6 * k, 33 - 3.5 * k), (.8, 2.8, -4), 48, roll=-2 + 2 * k); return scene(cam, court("day", "throne2", house=(4, -96, {})), it + [Q, M], t, 36, 1., light=SUN, shadow=SH)

# ---------------------------------------------------------------- 20 "and the family had to run."
@shot(20)
def s20(t, c):
    v = 15.; k = t / dur(20); d = v * t; yw = 72; F = rot(Y, yw) @ Z; it = []; cx = d * F[0]; lb = ease(t, .7, .95) * (1 - ease(t, 1.5, 1.75))
    for i, (l, bk, sd, ph, st, ln) in enumerate((("youth", 4.6, 1.6, .0, 11, 13), ("motherrun", -1.6, -.4, .35, 10, 12), ("kid1", -8.2, 1.2, .6, 9.5, 12))):
        q = F * bk + np.cross(Y, F) * sd; a = run(actor(l), d, q[0], q[2], yw, lean=ln, step=st, phase=ph, head=(-3, -46 * lb if i == 1 else 0, 0)); ex = []
        if i == 1: ex = [Obj]; ex = []
        it.append(Who(l, a, dict(lid=.16, knit=-.5, brow=.04, look=(-.5 * lb if i == 1 else 0, 0), smile=-.3, sweat=.8), t, extra=ex, sk=f"r20{i}", grade=DG, sdir=(-.4, .4, -.5)))
    cam = Cam((cx + 1.0 - 1.4 * k, -5.0, 40 + d * F[2] * .8), (cx + .6, .4, d * F[2]), 46, roll=-2 + 2 * k + .5 * math.sin(t * 20)); return scene(cam, savanna("dusk", "road", wild=(("baobab", 14, 36, 62), ("acacia", 40, 16, 32)), solids=(lambda: clay(-58, -150, w=54, d=30, h=30, mood="dusk", bays=6, tall=.3),)), it, t, 40, 1., light=(-.3, .5, -.7), shadow=LOWSUN, mid=lambda im, cam: dust(im, cam, [(cx - 3 * q - 2, d * F[2] - .8 * q, .1 + .15 * q, q) for q in range(6)], "#c07850"))

# ---------------------------------------------------------------- 21 "Years later came Soumaoro,"
def dark(name="tower", **k): return savanna("dark", name, **dict(dict(plants=(("bare", -30, -70, 40, 1), ("bare", 44, -90, 48, 2), ("baobab", -80, -130, 58, 3)), wild=(("bare", 14, 26, 50),), solids=(lambda: tower(10, -118),)), **k))
def crows(im, cam, t): return birds(im, cam, t, 12, 5, (-10, 70, -230), (.10, .06, .10))
@shot(21)
def s21(t, c):
    D = dur(21); k = t / D; v = 3.6; a = walk(actor("sorc"), v * t, 0, -9.5, 0, heavy=1.3, lean=2, arms="L", clench=36, head=(8 - 6 * ease(t, .9, 1.6), 0, 0)); h, d = a.grip("R", (.50, -.10, .42), (.04, 1, .02), (1, .2, .1), pole=(1, -.6, -.4)); sp = spear(h - d * (h[1] - G - .3 - .5 * abs(math.sin(v * t * .42))) / d[1], h + d * 11., 3.4); M = Who("sorc", a, dict(lid=.33, knit=.8, brow=-.01, look=(0, .05), smile=-.2), t, extra=sp, sk="s21", grade=RG, sdir=(-.6, .4, -.3)); it = []
    for i, (l, x, z) in enumerate((("war1", -6.2, -17), ("war2", 6.4, -17.5), ("war2", -10.6, -23), ("war1", 10.8, -23.5))):
        b = walk(actor(l), v * t, x, z, 0, heavy=1.1, cadence=.13 * i, arms="L", clench=40); q, e = b.grip("R", (.46, -.26, .40), (.02, 1, 0), (1, .2, .1), pole=(1, -.6, -.4)); it.append(Who(l, b, dict(lid=.3, knit=.5), t, extra=spear(q - e * (q[1] - G - .3) / e[1], q + e * 9.), sk=f"w21{i}", grade=(.58, .36, .42), sdir=(-.6, .4, -.3), blur=.4 + .02 * -z))
    cam = Cam((2.0 - 2.0 * k, -5.8, 18.5 - 1.0 * k), (.2, 3.4 + .8 * k, -6), 52, roll=3 - 3 * k); return scene(cam, dark(), it + [M], t, 27, 1., light=(-.55, .4, -.5), shadow=LOWSUN, pre=lambda im, cam: crows(im, cam, t), post=lambda im, cam: embers(im, cam, (0, G, 0), t, 30, 22, 22, 3, .05, .8, .3))

# ---------------------------------------------------------------- 22 "a sorcerer king"
@shot(22)
def s22(t, c):
    D = dur(22); k = ease(t, 0, D); g = ease(t, .35, .7); a = Act(actor("sorc"), 0, 0, 10); a.torso(0, 0, 0, (0, 0, 0), (4, 0, 0), (18 - 18 * g, 0, 0)); a.stand(.2, .1); a.hand("L", (-.36, -.24, .66), (1, -.6, -.4), (-.35, .12, 1), (0, -1, .15), (14, 18, 22, 28), 9); down(a, "R"); a.done(); pm = (a.p.P["finger3-1.L"] + a.p.P["finger2-1.L"]) / 2 + V3(0, .45, .5); hd = a.sh["head"]
    M = Who("sorc", a, dict(lid=.40 - .08 * g, knit=.9, brow=-.02, look=(0, .22 - .12 * g), smile=.35 * g, teeth=.30 * g, open=.04 * g, crease=.5), t, sk="s22", grade=(.96, .66, .62), sdir=(.3, -.5, .8)); cam = Cam(hd + V3(-.4 + .6 * k, -.8, 14.5 - 1.5 * k), hd + V3(1.0, -.9, 0), 44, roll=2 - 2 * k)
    return scene(cam, dark("close", solids=()), [M], t, 15, 1.5, light=(.2, -.3, .9), shadow=LOWSUN, post=chain_(lambda im, cam: lampglow(im, cam, [pm + V3(0, .6, 0)], 2.6, .55 + .08 * math.sin(t * 13), "#ff9a4a"), lambda im, cam: flame(im, cam, pm, t, .30, 5, .75)))

# ---------------------------------------------------------------- 23 "no iron could cut."
@shot(23)
def s23(t, c):
    D = dur(23); k = ease(t, 0, D); a = Act(actor("sorc"), 0, -1.0, 0); hits = ((.36, (-2.9, 2.6), -1), (.66, (2.2, 1.0), 1), (.98, (-.6, 4.0), -1)); j = sum(bump(t, q, .04) for q, _, _ in hits); a.torso(0, .05 * j, 0, (0, 0, 0), (-4, 0, 0), (-4, 6 * math.sin(t * 2), 0)); a.stand(.5, .15, 18); [a.hand(S, (.42, -.70, .34), (1, -.4, -.3), (.45, -.25, .8), (.2, -.9, .3), 14, 9) for S in "LR"]
    M = Who("sorc", a, dict(lid=.34, knit=.6, look=(0, 0), smile=.55, teeth=.45, open=.08), t, sk="s23", grade=RG, sdir=(-.6, .4, .1)); it = []; fx = []
    for i, (th, (x, y), sg) in enumerate(hits):
        hp = V3(x, y, 1.6); d = nrm(V3(-sg * .30, -.10 if i < 2 else -.35, -1.)); u = t - th
        if -.5 < u < 0: tip = hp - d * 70 * u * -1 * -1 if False else hp + d * (70 * u); it.append(Obj(spear(tip - d * 13, tip), at=tip, shadow=False))
        elif u >= 0:                                              # the blade shatters and the shaft tumbles away
            p = hp + V3(sg * 9 * u, 6 * u - 26 * u * u, 7 * u); q = rot(Z, -sg * 420 * u) @ rot(X, 160 * u) @ d; it.append(Obj(cutoff([tube([p - q * 5.5, p + q * 5.5], .13, "stock", "spear", 10)]), at=p, shadow=False)); fx += [lambda im, cam, hp=hp, u=u, i=i: sparks(im, cam, hp, u, 16, i, r=4.4), lambda im, cam, hp=hp, u=u, i=i: clods(im, cam, hp, u, 9, 20 + i, 13, .7, .8, ("#9aa3b4", "#5e6472", "#c8cfdb"))]
    cam = Cam(V3(-1.6 + 1.6 * k, -2.4, 24 - 2 * k) + jitter(t, [q for q, _, _ in hits], .3), (0, 3.6, 0), 47, roll=-3 + 3 * k); return scene(cam, dark(), [M] + it, t, 28, 1., light=(-.55, .5, .2), shadow=LOWSUN, pre=lambda im, cam: crows(im, cam, t + 1), post=chain_(*fx))

# ---------------------------------------------------------------- 24 "He took Mali."
@shot(24)
def s24(t, c):
    D = dur(24); k = ease(t, 0, D); y0 = 3.16; br, dr = idle(t); a = Act(actor("sorcseat"), 0, -6.0, 0); H0 = y0 + 5.6; a.torso(br, a.hipy - (G + H0 + 1.1), 0, (0, 0, 0), (-8, 0, -4), (2, -6, 6)); [a.foot(S, yaw=16, pole=(.20, .7, 1), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + 1.3), 0, a.Lt * 1.0 + .6 * (S == "L")) + V3(0, a.ank + y0, 0)) for S, sx in (("L", 1), ("R", -1))]; onk = lambda S, sx: a.hand(S, (0, 0, 0), (1, -.4, -.5), (-.1 * sx, -.12, 1), (0, 1, .1), 30, 5, w=a.o * [1, 0, 1] + a.F @ V3(sx * 2.4, 0, 4.3) + V3(0, G + H0 + 2.2, 0)); onk("L", 1); h, d = a.grip("R", (.62, -.20, .55), (.06, 1, 0), (1, .2, .1), pole=(1, -.6, -.4))
    M = Who("sorcseat", a, dict(lid=.38, knit=.6, look=(0, -.15), smile=.25, smirk=.4), t, extra=spear(h - d * (h[1] - G - y0) / d[1], h + d * 9, 3.4), sk="s24", group="t", grade=(1.10, .80, .76), sdir=(-.6, .3, .3)); f = dict(grade=(.92, .62, .60), sdir=V3(-.6, .4, .2)); it = [Obj(dais(0, -6.6, 17), at=V3(0, G + 1, -7), group="t", **f), Obj(seat(0, -6.8, 3.16, 5.4, 7.4, 5.0), at=V3(0, G + 5, -6.8), group="t", **f)]
    for i, (l, x, z, y) in enumerate((("ct5", -4.4, 4.8, 160), ("ct4", 4.8, 4.4, 200))): b = kneeler(l, x, z, y, t, lean=46, head=(34, 0, 0), arms=True); it.append(Who(l, b, dict(lid=.7), t, sk=f"k24{i}", grade=(.62, .40, .46), sdir=(-.6, .4, .1), blur=.3))
    it += [stander(l, x, -8.0, y, t, i, spearman, dict(knit=.5, look=(-x * .02, 0)), sk=f"w24{i}", grade=(.66, .42, .46), blur=.3) for i, (l, x, y) in enumerate((("war1", -11.0, 20), ("war2", 11.2, -20)))]
    cam = Cam((3.0 - 2.6 * k, -2.6, 33 - 3 * k), (0, 3.0, -4), 46, roll=2.5 - 2.5 * k); return scene(cam, court("dark", "taken", house=(4, -96, {})), it[:2] + [M] + it[2:], t, 40, 1., light=(-.55, .45, .3), shadow=LOWSUN, pre=lambda im, cam: crows(im, cam, t + 2), post=lambda im, cam: embers(im, cam, (0, G, -10), t, 36, 26, 24, 7, .06, .9, .3))

# ================================================================ E: the secret
FIRE = V3(2.4, G, 4.6)
def camp(name="camp", **k): return savanna("night", name, **k)
def firelit(t): return .55 + .10 * math.sin(t * 11) + .06 * math.sin(t * 17.3)
FG = (1.02, .76, .62)
# ---------------------------------------------------------------- 25 "Then Sundiata's half-sister brought him"
@shot(25)
def s25(t, c):
    D = dur(25); k = ease(t, 0, D); st = 1.45; g = ease(t, st, st + .4); sit = Act(actor("man"), -5.4, -.6, 48); sit = sitter("man", -5.4, -.6, 48, 3.2, .1, .8, .05 * math.sin(t * 2), 0, 0, 0, 0, 0) if False else sit; up = ease(t, 1.0, 1.7); b = sitter("manrun", -4.4, -1.6, 40, 3.4, .12, .9, .05 * math.sin(t * 2), 0., (10 - 6 * up, 0, 0), (12 - 22 * up, 8 * up, 0)); [b.hand(S, (0, 0, 0), (1, -.4, -.5), (-.6 * sx, -.4, 1), (0, .8, .3), 34, 4, w=b.o * [1, 0, 1] + b.F @ V3(sx * .9, 0, 4.0) + V3(0, G + 6.4, 0)) for S, sx in (("L", 1), ("R", -1))]; H_ = Who("manrun", b, dict(lid=.28, knit=.3, look=(.1, .30 * up)), t, sk="h25", grade=FG, sdir=(.8, -.2, .6), group=None)
    a = walk(actor("nana"), 3.3 * t + .9 * t * (1 - t / D), 12.0, -9.0, -56, heavy=.7, step=5.4, arms="L", clench=30, lean=3, head=(4, 0, 0))
    a.hand("L", (-.05, -.40, .42), (1, -.6, -.2), (-.8, .2, .5), (.2, .3, 1), 40, 2); N = Who("nana", a, dict(lid=.24, knit=-.3, look=(-.1, -.1)), t, sk="n25", grade=(.90, .72, .72), sdir=(-.8, -.1, .6)); cam = Cam((2.0 - 2.4 * k, -3.6, 35 - 2.5 * k), (.6, .2, -3), 46, roll=-1.5 + 1.5 * k)
    return scene(cam, camp(), [Obj(stool(-4.4, -1.6, 3.4, 2.5), at=V3(-4.4, G + 2, -1.8), grade=FG), H_, N, Obj(campfire(*FIRE[[0, 2]]), at=V3(FIRE[0], G + .5, FIRE[2]), grade=FG)], t, 33, 1.1, light=(.1, -.1, .9), shadow=MOON, post=chain_(lambda im, cam: lampglow(im, cam, [FIRE + V3(0, 2.2, 0)], 6.5, firelit(t), "#ffa450", 2.6), lambda im, cam: flame(im, cam, FIRE + V3(0, .7, .3), t, 1.0), lambda im, cam: embers(im, cam, FIRE, t, 26, 2, 20, 4, .05, 1.)))

# ---------------------------------------------------------------- 26 "the sorcerer's secret:"
@shot(26)
def s26(t, c):
    D = dur(26); k = ease(t, 0, D); b = Act(actor("man"), -1.9, -.6, 26); b.torso(0, 1.4, 0, (0, 0, 0), (6, 0, 0), (6, 8, 5)); b.stand(.2, .1); down(b, "L"); down(b, "R"); b.done(); ear = b.p.at("head", (1.0, .2, 0)); a = Act(actor("nana"), 0, 0, -58); a.torso(0, 0, 0, (0, 0, 0), (14, 0, 0), (2, 4, -4)); off = ear + V3(1.7, -.15, .6) - (a.sh["head"] + a.F @ V3(0, .1, .9)); a = Act(actor("nana"), off[0], off[2], -58, lift=off[1]); a.torso(0, 0, 0, (0, 0, 0), (14, 0, 0), (2, 4, -4)); a.stand(.1, .1); down(a, "R"); sp = said(t, ((.05, .3), (.36, .62), (.68, .9), (1.0, 1.3))); a.hand("L", (0, 0, 0), (1, -.5, -.2), (-.35, 1, .1), (.2, 0, -1), 10, 2, w=a.sh["head"] + a.F @ V3(1.15, -1.5, 1.7))
    H_ = Who("man", b, dict(lid=.30 - .10 * ease(t, .75, 1.0), knit=.4, look=(.45, 0), brow=.03 * ease(t, .75, 1.0)), t, sk="h26", grade=FG, sdir=(.7, -.2, .7), group="w"); N = Who("nana", a, dict(lid=.34, open=.30 * sp, look=(-.2, 0)), t, sk="n26", grade=FG, sdir=(-.3, -.3, .9), group="w"); hd = b.sh["head"]; cam = Cam(hd + V3(1.7, .5, 18.5 - 1.8 * k), hd + V3(1.35, -.1, 0), 40, roll=1.5 - 1.5 * k)
    return scene(cam, camp(), [H_, N], t, 18, 1.6, light=(.1, -.2, .9), shadow=MOON, post=lambda im, cam: lampglow(im, cam, [hd + V3(1.5, -9, 3)], 7, firelit(t) * .7, "#ffa450", 2.4))

# ---------------------------------------------------------------- 27 "the spur of a white rooster."
@shot(27)
def s27(t, c):
    D = dur(27); k = ease(t, 0, D); cr = ease(t, .95, 1.15) * (1 - ease(t, 1.95, 2.2)); z = ease(t, .10, .75); r = Rooster(0, 0, 62, t, 0., peck=0, tilt=4 + 12 * cr, look=-10, gape=.9 * cr, puff=.25 + .3 * cr, reach=(0, .35 * cr, 0), flap=.16 * cr, beat=t * 12, k=1.55, spur=1.35, grade=(1.05, .98, .92), sdir=V3(.6, .7, .5)); sp = r.spur; tg = lerp(sp + V3(.6, .5, 0), V3(-.6, G + 5.6, 0), ease(t, .55, 1.0)); cam = Cam(tg + V3(-1.0 + 1.0 * k, .5, lerp(17., 29.0, ease(t, .5, 1.0))), tg, 38, roll=-3 + 3 * k); it = [r, Obj(cutoff([ball(V3(0, G - .6, 0), 5.2, "granite", (1.2, .32, .9), dark="granite_d", f=4.)]), at=V3(0, G, -2.2), shadow=True)]
    return scene(cam, savanna("morn", "cock", plants=(("baobab", 26, -90, 58, 1), ("acacia", -30, -100, 28, 2))), it, t, 17 + 12 * ease(t, .5, 1.0), 1.4, light=(-.35, .7, .5), shadow=LOWSUN, pre=lambda im, cam: rays(im, cam, V3(-2, G + 7, -30), t, .34 * ease(t, .7, 1.2)), post=chain_(lambda im, cam: glint(im, cam, sp, bump(t, .30, .11), .8), lambda im, cam: feathers(im, cam, V3(0, G + 9, 1.5), max(0, t - 1.0), 5, 2, 2.6, .8) if t > 1.0 else im))

# ---------------------------------------------------------------- 28 "Her mother"
@shot(28)
def s28(t, c):
    D = dur(28); k = ease(t, 0, D); g = ease(t, .30, .65); a = Act(actor("nana"), 0, 0, -16); a.torso(*idle(t), 0, (0, 0, 0), (6, 0, 0), (4 + 14 * g, -10 * g, -4 * g)); a.stand(.1, .1); a.hand("L", (-.22, -.30, .42), (1, -.6, -.2), (-.8, .3, .3), (.2, .1, 1), 16, 3); down(a, "R"); a.done(); hd = a.sh["head"]
    M = Who("nana", a, dict(lid=.28 + .42 * g, brow=.02, knit=-.75 * g, look=(-.1, -.35 * g), smile=-.25 * g), t, sk="n28", grade=FG, sdir=(-.3, -.3, .9)); cam = Cam(hd + V3(-.9 + .6 * k, .3, 14.5 - 1.3 * k), hd + V3(0, -.6, 0), 42, roll=-1.5 + 1.5 * k); return scene(cam, camp(), [M], t, 14, 1.7, light=(-.1, -.3, .9), shadow=MOON, post=lambda im, cam: lampglow(im, cam, [hd + V3(-2.5, -9, 3)], 7, firelit(t) * .7, "#ffa450", 2.4))

# ---------------------------------------------------------------- 29 "was the queen who mocked him."
@shot(29)
def s29(t, c):
    D = dur(29); k = ease(t, 0, D); la = .55 + .45 * math.sin(t * 19); a = Act(actor("queen"), 1.6, -4.4, -10); a.torso(.05 * math.sin(t * 3), -.10 * la, 0, (0, 0, 0), (-10 + 2 * la, 4, 0), (6 + 4 * la, 4, 4)); a.stand(.1, .15); hips(a, "L"); a.hand("R", (.04, -.10, .72), (1, -.4, -.4), (-.10, -.42, 1), (.2, .8, .4), (6, 72, 76, 80), 0, (34, 24))
    M = Who("queen", a, dict(lid=.44, look=(-.12, -.55), smile=.80, open=.16 + .42 * la, arch=(.04, .09), brow=.02), t, sk="q29", sdir=(.6, .5, .7)); b = onground("boy", -3.0, 6.4, 158, 0, 10, (-20 + 26 * ease(t, .8, 1.3), 0, 0)); flat(b, "L", 2.4, .2); flat(b, "R", 2.4, .2); B_ = Who("boy", b, {}, t, sk="b29", grade=(.72, .66, .66), blur=.6)
    cam = Cam((-2.4 + 1.4 * k, -3.8, 23.5 - 1.5 * k), (-.1, 1.2, 0), 50, roll=-3 + 3 * k)
    def memory(im, cam):
        g_ = im @ np.array([.11, .59, .30]); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = np.clip(1.25 - .85 * np.hypot((xx - W / 2) / W, (yy - H * .45) / H) ** 1.6 * 1.6, .25, 1)[..., None]; return np.clip((.36 * im + .64 * g_[..., None] * np.array([.62, .88, 1.10])) * v + .03, 0, 1)
    return scene(cam, court("day"), [M, B_], t, 28, 1.1, light=SUN, shadow=SH, post=memory)

# ================================================================ F: the arrow
def archer(look, x, z, yaw, pull=1., kneel=1., tilt=0., head=(0, 0, 0), side=0., drop=0., br=0.):
    """Down on one knee, the left arm out along the bow, the right hand drawing the string to the cheek. Returns the Act and the bow's meshes."""
    a = Act(actor(look), x, z, yaw)
    if kneel: a.sink(kneel, -kneel * (a.Ls * .93 + 2.))
    a.torso(side, drop, .5 * kneel, (0, -34, 0), (3, -52, 2), head); f0 = a.o * [1, 0, 1]
    if kneel > .98: ank = f0 + a.F @ V3(a.fx * 1.35, 0, a.Lt * 1.02) + V3(0, a.ank, 0); a.foot("L", w=ank, yaw=14, pole=(.22, .5, 1)); a.foot("R", .55, 0, 4)
    else: a.foot("L", .3, 2.6 * (1 - kneel), 20); a.foot("R", .3, -2.6 * (1 - kneel), 60)
    Q = a.F @ euler(-tilt, 0, 0); d = Q @ V3(0, 0, 1); up = Q @ euler(0, 0, -7) @ V3(0, 1, 0); sh = a.shoulder("L"); hd = a.sh["head"]; c0 = hd + Q @ V3(-.70, -1.12, 1.0); r = a.La + .62; w = c0 - sh; b = float(w @ d); g = c0 + d * (-b + math.sqrt(max(.1, b * b - float(w @ w) + r * r))); full = float((g - c0) @ d) - 1.75; pl = max(.05, full * pull); L = 19.
    R = np.stack([np.cross(up, d), up, d], 1); a.grip("L", g, up, (.5, 0, -1), pole=(1, -.5, -.2), world=True); m, nk = bow(g, R, pl, L); a.nk, a.bowc, a.bowR = nk, g, R; return a, m
def drawing(a, amt=1.):
    """The right hand on the string."""
    h = a.nk; a.hand("R", (0, 0, 0), (1, .25, -.9), (-.95, .05, .5), (0, .2, 1), (58, 62, 66, 72), 0, (30, 24), w=h + a.F @ V3(-1.75, -.05, -.75)); return a
def plainof(name="plain", **k): return savanna("war", name, **k)
# ---------------------------------------------------------------- 30 "One arrow."
@shot(30)
def s30(t, c):
    D = dur(30); rl = .92; k = ease(t, 0, D); pl = ease(t, -.25, .55); a, bm = archer("manrun", -1.4, 0, 74, pull=pl if t < rl else .02, kneel=0, tilt=3, head=(0, -16, 0), drop=.5); nk = a.nk; dr_ = a.bowR[:, 2]; bm = bm[:2]
    if t < rl: bm += spurarrow(nk, dr_, 9.6); a = drawing(a)
    else: u = t - rl; bm += spurarrow(nk + dr_ * 95 * u, dr_, 9.6); h = archer("manrun", -1.4, 0, 74, pull=1., kneel=0, tilt=3, head=(0, -16, 0), drop=.5)[0].nk - dr_ * (.5 + 1.0 * ease(u, 0, .12)) - V3(0, .25 * ease(u, 0, .2), 0); a.hand("R", (0, 0, 0), (1, .25, -.9), (-.8, .5, .3), (0, .2, 1), 14, 9, w=h)
    a.p.solve(); M = Who("manrun", a, dict(lid=.36 if t < rl else .28, knit=.75, look=(.15, .02), smile=-.15), t, extra=bm + quiver(a.p, 1.), sk="h30", grade=WG, sdir=(.5, .6, .6)); tip = nk + dr_ * 10.6; sh = V3(.04 * math.sin(t * 31), .03 * math.sin(t * 27), 0) * pl * (t < rl); it = [Who(l, spm(l, x, z, y), dict(lid=.28, knit=.4), t, extra=e, sk=f"a30{i}", grade=(.86, .74, .68), blur=.8) for i, (l, x, z, y) in enumerate((("smith2", -8.6, -11, 60), ("ct4", -4.0, -15, 58))) for e in (None,)] if False else []
    cam = Cam(V3(1.6 + 1.4 * k, -1.2, 33 - 3.5 * k) + sh, V3(2.8 + 1.4 * k, 2.4, 0) + sh, 47, roll=-2 + 2 * k); return scene(cam, plainof(), it + [M], t, 25, 1.1, light=SUN, shadow=SH, pre=lambda im, cam: drifting(im, cam, t * 2, "#eccb95", .5, 0, 8, (-90, -20), 5, 22, 6), post=lambda im, cam: glint(im, cam, tip, bump(t, .66, .08) * (t < rl), .9))

# ---------------------------------------------------------------- 31 "One scratch."
@shot(31)
def s31(t, c):
    D = dur(31); th = .34; k = ease(t, 0, D); u = t - th; g = ease(t, th, th + .22); a = Act(actor("sorc"), .4, 0, 10); j = math.exp(-max(0, u) * 7) * math.sin(max(0, u) * 34) * (u > 0); a.torso(.5 * g + .12 * j, .1 * g, -.2 * g, (0, 0, 0), (-3 * g, -10 * g, -7 * g), (2, -26 * ease(t, th + .18, th + .5), -4 * g)); a.stand(.35, .15); down(a, "L"); a.done(); hp = a.shoulder("R") + V3(-1.0, -.55, .95); w = ease(t, .62, .95); a.hand("R", (.30, -.78, .12), curl=30); a.hand("L", (0, 0, 0), lerp((1, -.5, -.3), (.6, -.45, 1.2), w), lerp((0, -1, .2), (-.9, .4, .3), w), lerp((1, 0, .2), (.1, .2, 1), w), 24, 5, w=lerp(a.shoulder("L") + V3(.8, -4.6, .5), hp + V3(1.5, -.55, .95), w) + V3(0, 0, 4.2) * max(math.sin(math.pi * w) ** .7, .30 * w))
    M = Who("sorc", a, dict(lid=.34 - .28 * g, knit=.5 * (1 - g) - .5 * g, brow=.07 * g, look=(-.55 * ease(t, .5, .7), -.25 * ease(t, .5, .7)), open=.45 * g, round=.3 * g, pop=.5 * g), t, sk="s31", grade=WG, sdir=(-.5, .6, .5)); d = nrm(V3(-1, -.06, -.12)); e = hp + V3(.1, .55, .3) + d * (95 * u if u < 0 else 22 * u if u < .12 else 2.64 + 95 * (u - .12)); ar_ = Obj(spurarrow(e - d * 10, d, 9.6), at=e + V3(0, 0, 2), shadow=False)
    def cutmark(im, cam):
        if u < 0 or w > .7: return im
        q = cam.proj(np.array([hp + V3(.75, .10, .25), hp + V3(.05, .16, .35), hp + V3(-.55, -.05, .15)])); im = np.ascontiguousarray(im).astype(np.float32); P = catmull(q[:, :2], 6); n = len(P); wd = 9 * np.sin(np.pi * np.linspace(0, 1, n)) * ease(u, 0, .08) + .5; Q = np.r_[P + np.c_[0 * wd, wd], (P - np.c_[0 * wd, wd])[::-1]]; cv2.polylines(im, [np.round(Q * 16).astype(np.int32)], True, (.05, .04, .08), 6, cv2.LINE_AA, 4); cv2.fillPoly(im, [np.round(Q * 16).astype(np.int32)], (.16, .13, .62), cv2.LINE_AA, 4); return im
    hd = a.sh["head"]; cam = Cam(V3(-1.2 + 1.0 * k, 6.4, 20.5 - 2.2 * k) + jitter(t, [th], .35), V3(-.4, 6.6, 0), 46, roll=3 - 4 * k); return scene(cam, plainof("close"), [M, ar_], t, 20, 1.3, light=(-.5, .7, .5), shadow=SH, pre=lambda im, cam: drifting(im, cam, t * 2 + 3, "#eccb95", .5, 0, 8, (-90, -20), 5, 22, 6), post=chain_(cutmark, lambda im, cam: slashes(im, cam, hp + V3(0, .3, .6), u, 11, 4, .9, 3.0, (.96, .97, 1.)), lambda im, cam: feathers(im, cam, hp + V3(0, 2, 1.5), max(0, u), 4, 6, 2.2, .6) if u > .1 else im))

# ---------------------------------------------------------------- 32 "And the sorcerer ran."
@shot(32)
def s32(t, c):
    D = dur(32); v = 23.; k = t / D; d = v * t; yw = 152; F = rot(Y, yw) @ Z; lb = ease(t, .45, .70) * (1 - ease(t, 1.15, 1.40)); a = run(actor("sorcrun"), d, -5.2, 7.0, yw, lean=13, step=15, head=(-2, -62 * lb, 0)); p = V3(-5.2, 0, 7.0) + F * d; M = Who("sorcrun", a, dict(lid=.08, brow=.07, knit=-.6, look=(-.5, 0), smile=-.5, sweat=1.), t, sk="s32", grade=WG, sdir=(-.4, .7, -.2)); it = []
    for i, (l, x, z, y0) in enumerate((("war1", -10, -10, 146), ("war2", -14.5, -5, 144))): it.append(Who(l, run(actor(l), 18 * t, x, z, y0, lean=14, phase=.3 * i), dict(lid=.1), t, sk=f"w32{i}", grade=(.80, .68, .64), blur=.4))
    cam = Cam((-1.0 + 1.6 * k, -2.6 + 1.4 * k, 33 - 6 * k), (1.0 + 2.0 * k, .6, -14), 48, roll=-2.5 + 2.5 * k + .4 * math.sin(t * 20)); return scene(cam, plainof("cave", solids=(lambda: cliff(24, -118, 54, 58, "war", -4),), plants=(("baobab", -50, -120, 50, 1), ("acacia", -30, -160, 28, 2))), it + [M], t, 36, 1., light=(-.5, .8, .1), shadow=SH, pre=lambda im, cam: drifting(im, cam, t * 2, "#eccb95", .5, 0, 7, (-90, -30), 5, 20, 6), mid=lambda im, cam: dust(im, cam, [(p[0] - F[0] * 3.2 * q, p[2] - F[2] * 3.2 * q, .10 + .15 * q, q) for q in range(5) if d > 3.2 * q], "#e2b478"))

# ================================================================ G: the question
def oldrod(x=0., z=0., k=1., bend=72., L=12.6): a_ = V3(-1, 0, .25); a_ = nrm(a_); return Obj(rod(rodpath(V3(x, G - .3, z), V3(0, 1, 0) - a_ * math.tan(math.radians(bend * .46)), L, bend, a_, 25)), at=V3(x, G + 5, z))
# ---------------------------------------------------------------- 33 "If nobody had mocked him,"
@shot(33)
def s33(t, c):
    D = dur(33); k = ease(t, 0, D); g = ease(t, .35, .95); a = Act(actor("man"), -3.6, -1.2, 40); a.torso(*idle(t), 0, (0, 0, 0), (4, 0, 0), (12, -4, 0)); a.stand(.15, .15); down(a, "R"); R_ = rodpath(V3(2.6, G - .3, 1.6), V3(0, 1, 0) + nrm(V3(1, 0, -.25)) * math.tan(math.radians(72 * .46)), 12.6, 72., nrm(V3(-1, 0, .25)), 25); tp = R_[-3]; a.done(); a.hand("L", (0, 0, 0), (1, -.5, -.3), lerp((0, -.9, .4), (.1, -.25, 1), g), lerp((1, 0, .2), (0, 1, .25), g), 20, 6, w=lerp(a.shoulder("L") + a.F @ V3(.8, -4.4, .6), tp + V3(-.35, .62, .1) - a.F @ V3(0, 0, 1.35), g))
    M = Who("man", a, dict(lid=.44, knit=.1, look=(.15, -.45), smile=.18), t, sk="h33", grade=DG, sdir=(.4, .5, -.4)); cam = Cam((-1.0 + 1.0 * k, -3.6, 31 - 2.5 * k), (-.4, 1.2, 0), 46, roll=1.5 - 1.5 * k); return scene(cam, court("dusk"), [M, Obj(rod(R_), at=V3(3, G + 5, 1.8), grade=DG, sdir=V3(.4, .5, -.4))], t, 30, 1.1, light=(.4, .45, -.6), shadow=LOWSUN)

# ---------------------------------------------------------------- 34 "would he ever have stood up?"
@shot(34)
def s34(t, c):
    D = dur(34); k = ease(t, 0, D); g = ease(t, 1.0, 1.35); a = onground("boy", -2.4, 2.8, 22, .12 * math.sin(t * 2), 12, (-14 + 14 * g, 26 - 44 * g, 0)); flat(a, "L", 2.3, .4); flat(a, "R", 2.4, .2); M = Who("boy", a, dict(lid=.27 + .8 * bump(t, 1.12, .05), look=(.35 - .35 * g, .4 * (1 - g)), brow=.02, knit=-.25), t, sk="b34", grade=DG, sdir=(.4, .5, -.4)); R_ = rodpath(V3(3.0, G - .3, .6), Y, 12.6, 0.); cam = Cam((1.4 - 1.4 * k, -4.4 + .4 * k, 30 - 2.5 * k), (.2, -1.2 + .2 * k, 0), 46, roll=-1.5 + 1.5 * k)
    return scene(cam, court("dusk"), [M, Obj(rod(R_), at=V3(3, G + 5, .6), grade=DG, sdir=V3(.4, .5, -.4))], t, 29, 1.1, light=(.4, .45, -.6), shadow=LOWSUN)

# ---------------------------------------------------------------- 35 "The people who mocked him are the people"
@shot(35)
def s35(t, c):
    D = dur(35); k = ease(t, -.1, D + .1); it = []; dst = []
    for i, (l, x, z, y) in enumerate((("ct5", -6.6, 1.5, 26), ("ct1", -2.2, -1.5, 14), ("ct4", 2.4, 1.8, 0), ("ct3", 6.8, -1.2, -14), ("ct2", 11.0, 1.6, -24), ("elder", 4.4, -7.5, -8), ("kid2", -5.0, -7.5, 18), ("smith1", 9.4, -8.0, -18), ("smith2", -10.5, -6.5, 30))):
        dn = ease(t, .15 + .12 * (i % 5), .75 + .12 * (i % 5)); b = kneeler(l, x, z, y, t, lean=18 + 26 * dn, head=(6 + 30 * dn, 0, 0), arms=False); hd = b.sh["head"]
        if i % 2 == 0: b.hand("R", (0, 0, 0), (1, .1, -.3), (-.4, -.6, -.4), (0, 1, .3), 30, 4, w=hd + b.F @ V3(-1.0, 2.5, .6)); b.hand("L", (0, 0, 0), (1, -.2, -.6), (-.3, -.8, .5), (0, .5, 1), 26, 4, w=b.o * [1, 0, 1] + b.F @ V3(1.2, 0, 3.4) + V3(0, G + .9, 0)); b.p.solve(); dst.append((b.p.P["wrist.R"] + V3(0, -.3, .3), i))
        else: [b.hand(S, (0, 0, 0), (1, -.2, -.6), (-.35, -.6, .7), (0, .7, 1), 20, 5, w=b.o * [1, 0, 1] + b.F @ V3((1 if S == "L" else -1) * 1.2, 0, 3.7) + V3(0, G + .8, 0)) for S in "LR"]
        it.append(Who(l, b, dict(lid=.34 + .4 * dn, knit=-.4, look=(0, -.3), smile=-.2), t, sk=f"k35{i}", blur=.35 * (z < -5)))
    def sift(im, cam):
        im = np.ascontiguousarray(im).astype(np.float32)
        for p, i in dst:
            r = np.random.default_rng(i)
            for n in range(16):
                u = (t * 1.3 + r.random()) % 1; q = cam.proj((p + V3(r.normal(0, .35), -2.4 * u * u, r.normal(0, .2)))[None])[0]; cv2.circle(im, (int(q[0] * 8), int(q[1] * 8)), max(2, int(.07 * cam.f / q[2] * 8)), (.42, .62, .80), -1, cv2.LINE_AA, 3)
        return im
    cam = Cam((-5.0 + 8.5 * k, 1.4 + .8 * k, 29), (-3.6 + 7.4 * k, -2.6, -2), 46, roll=-1.5 + 3 * k); return scene(cam, court("morn"), it, t, 29, 1.1, light=(-.5, .6, .5), shadow=SH, post=sift)

# ---------------------------------------------------------------- 36 "who sent for him."
@shot(36)
def s36(t, c):
    D = dur(36); k = ease(t, 0, D); g = ease(t, .75, 1.15); br, dr = idle(t); a = Act(actor("king"), 0, 0, 0); a.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), (10 - 6 * g, 10 - 10 * g, 3 * g)); a.stand(.35, .15, 16); hips(a, "L"); h, d = a.grip("R", (.52, -.30, .40), (.03, 1, .02), (1, .2, .1), pole=(1, -.6, -.4)); L = 17.; Rb = np.stack([nrm(np.cross(d, V3(1, 0, .2))), d, V3(1, 0, .2)], 1); Rb[:, 0] = np.cross(Rb[:, 1], Rb[:, 2]); bw, _ = bow(h, Rb, 0., L, arrow=False); a.p.solve()
    M = Who("king", a, dict(lid=.34, look=(.1 * (1 - g), -.30 + .28 * g), smirk=.60 * g, smile=.12, arch=(0, .05 * g)), t, extra=bw, sk="k36", sdir=(-.5, .6, .6), grade=MG); it = [Obj(dais(1.0, -12, 17), at=V3(1, G + 1, -12), group="t"), Obj(seat(1.0, -12.6, 3.16), at=V3(1, G + 5, -12), group="t"), Obj(umbrella(4.8, -16, 29, 10.5, t), at=V3(5, G + 12, -16), group="t")] + [stander(l, x, -9, y, t, i, spearman, dict(look=(-x * .02, 0)), sk=f"g36{i}", blur=.5) for i, (l, x, y) in enumerate((("smith2", -10.0, 20), ("smith1", 11.6, -20)))]
    cam = Cam((-1.8 + 1.8 * k, -5.4, 25 - 5 * k), (.2, 2.6 + 1.7 * k, -2), 48, roll=2 - 2 * k); return scene(cam, court("morn", "throne", house=(6, -112, {}), side=((-52, -118, 1.0, 3, .5), (70, -108, 1.0, 5, -.5))), it + [M], t, 26, 1.1, light=(-.45, .7, .5), shadow=SH, pre=lambda im, cam: rays(im, cam, V3(-4, 12, -60), t, .22))
