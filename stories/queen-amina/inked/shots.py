"""The shots. Times inside a shot are seconds since its cut."""
from inkedkit import *
from inkedkit import mh
from inkedkit.mh import euler
from sets import *
from things import *
from riding import *
from cast import WEAR

def idle(t, s=0., amt=1.): return .06 * amt * math.sin(t * 2.3 + s), .05 * amt * math.sin(t * 2.3 + s)
def bump(t, a, w=.06): return math.exp(-((t - a) / w) ** 2)
def said(t, W): return max([0.] + [math.sin(math.pi * (t - a) / (b - a)) for a, b in W if a <= t < b])
class Who(Fig):
    def __init__(s, look, a, ex=None, t=0., extra=(), **k): a.done(); s.t = t; w = WEAR.get(look); super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=list(extra) + (w(a.p, t) if w else []), **k)
    def draw(s, cam, boil, k, sc=None, others=()):
        """In front of a horse, keep the whole outline: the kit hides pen lines wherever the other layer is nearer than the head."""
        if s.ride and sc is not None and sc.occ is not None: sc.occ = np.where(cv2.dilate((sc.ib >= 0).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0, 1e9, sc.occ)
        return super().draw(cam, boil, k, sc, others)
    ride = None
def scene(cam, bg, items, t, focus=26., blur=.8, **k):
    for i in items:
        if getattr(i, "ride", None): i.z = float(np.dot(i.ride.pos() - cam.pos, cam.R[2])) - .3          # the rider's lines go on top of the horse
    return dict(cam=cam, bg=lambda c: bg.render(c, focus=focus, blur=blur, t=t), items=items, **k)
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


# ---------------------------------------------------------------- people on horses
def rider(look, p, coat=0, cloth="red", t=0., flow=0., L="lance", lean=0., ex=None, seed=0, blur=0., flag=("qred", "qcream"), tag="", grade=None, sdir=None, extra=(), quiet=True, **k):
    """Horse and rider, drawn together. L: what the free right hand does (lance, up: the sword raised, down, a function of the pose)."""
    a = mount(actor(look), p, lean, **k); hx = saddle(p) + tack(p, rein=a.reinat, plume="qred" if coat != 0 else "qcream", t=t) + ([housing(p, cloth, flow=flow, t=t)] if cloth else saddle(p, "red")[:1]); e = list(extra)
    if callable(L): e += list(L(a) or [])
    elif L == "lance": e += lance(a, flag=flag, t=t)
    elif L == "up": h, d = a.grip("R", (.30, .62, .30), (.12, 1, .42), (1, .2, .1), pole=(1, -.4, -.4)); e += sword(h, d, a.F @ X)
    else: down(a, "R")
    a.p.flow = flow; a.p.wind = -(p.R0 @ Z); g = f"h{tag}{look}{seed}"; man = Who(look, a, dict(dict(lid=.27), **(ex or {})), t, extra=e + stirrups(p, a), group=g, sk=g, blur=blur, grade=grade, sdir=sdir); man.ride = Horse(p, coat, seed, blur=blur, grade=grade, sdir=sdir, flow=flow, t=t + seed, extra=hx, group=g); return [man.ride, man]
def heads(t, a, b): return (0, a + (b - a) * ease(t, .2, .8), 0)
def dustrun(p, t, n=6, seed=0, k=1.):
    """Puffs behind the hooves: (x, z, age, seed)."""
    o = []; b = p.P["body"]; f = p.R0 @ Z
    for i in range(n): u = ((t * 1.7 + i / n + seed * .37) % 1); q = b - f * (4 + 13 * u) + p.R0 @ X * (1.6 * math.sin(i * 2.4 + seed)); o.append((q[0], q[2], u * .8, i + seed))
    return o
def clouds(im, cam, P, t, col="#e9c48c", dark="#b98a5c", k=1.):
    """Big soft cartoon dust. P: (point, size, seed, birth)."""
    return smoke(im, cam, [(np.asarray(p) + V3(0, .9 * (t - b) * 1.5, 0), s_ * k * min(1, .35 + (t - b) * 2.2) * max(0, 1 - (t - b) / 1.6), sd, .75) for p, s_, sd, b in P if 0 <= t - b < 1.6], col, dark)
RUNWALL = lambda: made("day", 5, (wall, [(q, -190 + 14 * math.sin(q * .011)) for q in range(-520, 921, 90)], 24.))

# ================================================================ A: the hook
# ---------------------------------------------------------------- 1 "She conquered cities for thirty-four years."
@shot(1)
def s1(t, c):
    D = dur(1); v = 58.; d = v * t; k = ease(t, .1, 2.6); it = []; dp = []
    for i, (l, co, cl, dx, dz, sd) in enumerate((("aminawar", 3, "blue", 0, 0, 0), ("ride1", 0, "black", -25, -17, 1), ("ride3", 2, "gold", -34, 7.5, 2), ("ride2", 1, "cream", -49, -9, 3), ("ride4", 4, "red", -3, -33, 4))):
        p = horse_run(d + sd * 5.3, dx - sd * 5.3, dz, 90, t, sd); M = i == 0
        it += rider(l, p, co, cl, t, 1., "up" if M else "lance", 13 if M else 9, dict(lid=.24, knit=.6, look=(.25 * (1 - k) if M else 0, 0), open=0., smile=.10 if M else 0, brow=-.01) if M else dict(lid=.30, knit=.5), sd, blur=0 if M else .5, tag="1", head=(-6, -22 + 14 * k, 0) if M else (-6, 0, 0), sdir=(.9, .7, .8) if M else None); dp += dustrun(p, t, 5, sd)
    cam = Cam((d + 13 - 15 * k, 9.0 - 3.0 * k, 22 + 54 * k), (d + 1.4 - 6 * k, 10.6 - 5.4 * k, 0), 40 + 5 * k, roll=-3 + 3 * k); return scene(cam, place("run", "day", [RUNWALL], (("acacia", 60, -110, 40, 1), ("acacia", 210, -120, 44, 2), ("tree", 330, -100, 30, 3)), bushes=700, keep=lambda x, z: z < -52 or z > 18), it, t, 50, .9, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, dp, "#e6b878"))

# ---------------------------------------------------------------- 2 "So why is she missing from her own"
def pagecorners(c, R, w=9.0, h=None): h = h or w * PH / PW; return [c + R @ V3(sx * w / 2, sy * h / 2, 0) for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
def onpage(C4, u, v): return lerp(lerp(C4[0], C4[1], u), lerp(C4[3], C4[2], u), v)
FLATTEX = lambda mood="day": place("mat", mood, (), (), bushes=0, wild=())
def matted(im, cam, C4, k=1.35, col=("#b98a48", "#7d5628")):
    """A plaited mat under the page."""
    c = np.mean(C4, 0); E = [c + (np.asarray(q) - c) * k - V3(0, .03, 0) for q in C4]; g = np.zeros((900, 540, 3), np.float32); yy, xx = np.mgrid[0:900, 0:540]; ch = ((xx // 18 + yy // 18) % 2).astype(np.float32); a, b = (np.array(bgr(q), np.float32) / 255 for q in col); st = .82 + .18 * np.where(ch > 0, np.sin(xx * .9) > 0, np.sin(yy * .9) > 0); g[:] = (a * ch[..., None] + (a * .82 + b * .18) * (1 - ch[..., None])) * st[..., None]; g[:, :36] = g[:, -36:] = np.array(bgr("#8e2c24"), np.float32) / 255; g[:44] = g[-44:] = np.array(bgr("#8e2c24"), np.float32) / 255; return lay(im, cam, E, g, 1., 4)
@shot(2)
def s2(t, c):
    D = dur(2); k = ease(t, -.1, D - .35); R = rot(X, -90) @ rot(Z, -7); C4 = pagecorners(V3(0, G + .1, 0), R, 9.); v = lerp(.14, .485, k); p = onpage(C4, .60, v); a = Act(actor("clerksit"), 0, 0, 0)
    cam = Cam(p + V3(-.6 + .4 * k, 9.9 - .8 * k, 3.6), p + V3(0, 0, -.15), 50, roll=-4 + 5 * k); tx = pagetex(9.)
    def pre(im, cam): im = lay(matted(im, cam, C4), cam, C4, tx); return im
    fp = onpage(C4, .30 + .20 * k, v + .10) + V3(0, .5, .2); return scene(cam, FLATTEX(), [], t, 10, .6, pre=pre, post=lambda im, cam: im * (1 - .30 * shadowband(t)))
def shadowband(t):
    """The soft shadow of somebody leaning over."""
    m = np.zeros((H // 8, W // 8), np.float32); cv2.ellipse(m, ((float(W / 8 * (.98 + .02 * math.sin(t * 2))), float(H / 8 * .80)), (float(W / 8 * .9), float(H / 8 * .55)), 28.), 1., -1); return cv2.resize(cv2.GaussianBlur(m, (0, 0), 9), (W, H))[..., None]

# ---------------------------------------------------------------- 3 "city's list of kings?"
KROW = (("king2", -11.4), ("king1", -5.6), ("king3", 5.6), ("king4", 11.2))
@shot(3)
def s3(t, c):
    D = dur(3); k = ease(t, 0, D); g = ease(t, .75, 1.15); it = []
    for i, (l, x) in enumerate(KROW): inn = 1 if x < 0 else -1; it.append(stander(l, x, -1.2 * abs(x) * .10, -x * .8, t, i, ("clasp", "hips", "hips", "clasp")[i], dict(lid=.33, look=(.55 * g * inn, -.12 * g), arch=(.03 * g, 0) if i % 2 else (0, .03 * g), smile=-.05), head=(-3, 16 * g * inn, 0), sk=f"k3{i}"))
    it.append(Obj([rug(0, .4, 4.6, 5.4)], at=V3(0, G + .1, 0), shadow=False))
    cam = Cam((-2.4 + 2.4 * k, 1.8, 60 - 8 * k), (-.8 + .8 * k, .2, 0), 43, roll=-1.5 + 1.5 * k); return scene(cam, yard("day"), it, t, 40, 1.0, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, [(q, .6, (t * .8 + i * .33) % 1, i) for i, q in enumerate((-.8, .4, 1.0))], "#e6b878"))

# ================================================================ B: the girl with the dagger
# ---------------------------------------------------------------- 4 "Her name is Amina."
@shot(4)
def s4(t, c):
    D = dur(4); k = ease(t, 0, D); g = ease(t, .25, .80); a = Act(actor("amina"), 0, 0, 8 + 30 * (1 - g)); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (0, 8 * (1 - g), 0), (4 - 6 * g, 14 * (1 - g) - 4 * g, 3 * (1 - g))); a.stand(.1, .15); down(a, "L"); hips(a, "R"); a.done(); a.p.flow = .55 + .15 * math.sin(t * 2.1); a.p.wind = nrm(V3(-1, .06, -.25)); hd = a.sh["head"]
    M = Who("amina", a, dict(lid=.27 + .8 * bump(t, .42, .06), look=(.30 * (1 - g), .02), smirk=.45 * ease(t, .9, 1.4), brow=.01), t, sk="a4", sdir=(.6, .5, .6)); cam = Cam(hd + V3(1.0 - 1.2 * k, .2, 15.5 - 3.6 * k), hd + V3(-.35 + .15 * k, -.35 + .1 * k, 0), 37, roll=2.5 - 2.5 * k); return scene(cam, yard("day"), [M], t, 15, 1.6, light=SUN, shadow=SH, pre=lambda im, cam: birds(im, cam, t, 6, 4, (-30, 60, -300), (.20, .24, .28)))

# ---------------------------------------------------------------- 5 "About five hundred years ago, in"
CITY = lambda mood="morn": place("city", mood, [lambda: town(0, -190, 150, 40, mood, 3, keep=lambda x, z: abs(x) > 22 or z < -270), lambda: made(mood, 4, (palace, 0, -300)), lambda: made(mood, 5, (wall, [(-380, -190), (-240, -60), (-120, -10), (-26, 2)]), (wall, [(26, 2), (120, -10), (240, -60), (380, -190)]), (gate, 0, 3))], (("acacia", -110, 60, 44, 1), ("acacia", 130, 70, 50, 2), ("tree", 64, -130, 34, 3), ("tree", -58, -210, 38, 4), ("baobab", 260, -330, 80, 2)), hill=.6, bushes=500, keep=lambda x, z: z > 24 and abs(x) > 12)
@shot(5)
def s5(t, c):
    D = dur(5); k = ease(t, -.4, D + .3); cam = Cam((-84 + 40 * k, 128 - 22 * k, 218 - 40 * k), (0 + 2 * k, 14, -110), 48, roll=2 - 2 * k); it = []
    for i in range(3): p = horse_walk(9 * t, 3.2 - 6 * (i % 2), 40 + 24 * i, 180, t=t, seed=i); it += rider(("ride1", "ride2", "ride4")[i], p, i, ("black", "cream", "red")[i], t, .1, seed=i, tag="5")
    return scene(cam, CITY(), it, t, 250, .5, light=LOWSUN and (-.6, .5, .4), shadow=SH, post=lambda im, cam: birds(im, cam, t, 9, 5, (-30, 96, -240), (.97, .97, .95)))

# ---------------------------------------------------------------- 6 "what is now northern Nigeria,"
def carrying(a, look="basket"):
    """Something balanced on the head, one hand up to steady it."""
    a.hand("L", (.22, .80, .10), (1, -.2, -.3), (-.45, .85, .1), (0, .2, -1), 20, 6); down(a, "R"); hd = a.p.at("head", (0, 1.62, -.05)) if hasattr(a.p, "Rg") else a.sh["head"] + V3(0, 1.7, 0); return hd
@shot(6)
def s6(t, c):
    D = dur(6); k = t / D; it = []; v = 13.5
    for i, (l, x0, z, y, dr) in enumerate((("ct1", -10.5, 2.0, 90, 1), ("ct4", 12, -13.0, -90, -1), ("ct2", 19, 4.6, -90, -1))):
        a = walk(actor(l), v * t * (1 + .06 * i), x0, z, y, arms="R" if i != 1 else True, cadence=.2 * i); ex = []
        if i != 1: a.done(); carrying(a); a.done(); q = a.p.at("head", (0, 1.45 + .15 * (i == 2), -.05)); ex = basket(0, 0, 2.1, 1.7, at=q) if i == 2 else pot(0, 0, 1.15, at=q)
        ex = ex if isinstance(ex, list) else [ex]; it.append(Who(l, a, dict(lid=.28, smile=.25, look=(0, 0)), t, extra=ex, sk=f"w6{i}"))
    p = horse_walk(10 * t, -27, -21, 90, t=t); it += rider("ride2", p, 1, "cream", t, .1, seed=6, tag="6", blur=.5)
    for i, (l, x0, z) in enumerate((("kid2", 27, -8), ("kid1", 34, -6.5))): it.append(Who(l, run(actor(l), 24 * t, x0, z, -90, lean=10, step=9.5, phase=.4 * i, head=(-4, 0, 0)), dict(lid=.25, smile=.7), t, sk=f"r6{i}", blur=.3))
    cam = Cam((-5 + 7 * k, .4 + .8 * k, 45 - 3 * k), (-1 + 2 * k, 1.6, -8), 47, roll=1.5 - 2 * k); return scene(cam, street("morn"), it, t, 42, 1.0, light=(-.6, .6, .5), shadow=SH, grade=None) if False else scene(cam, street("morn"), it, t, 42, 1.0, light=(-.6, .6, .5), shadow=SH)

# ---------------------------------------------------------------- 7 "her grandmother caught her"
@shot(7)
def s7(t, c):
    D = dur(7); u = ease(t, .05, .30) - ease(t, .34, .5) * .25; st = ease(t, .62, .78); k = ease(t, 0, D); a = Act(actor("girl"), -2.0, 3.0, 62); a.torso(.2 * u, .6, 1.0 * u * (1 - .4 * st), (0, 0, 0), (12 * u, -22 + 46 * u, 0), (0, 10 - 24 * u - 42 * st, 0)); a.foot("L", .3, 1.7, 8).foot("R", .3, -1.4, 26, pitch=16 * u); h, d = a.grip("R", lerp((.52, -.34, .06), (.02, -.10, .92), u), lerp((.0, .3, 1), (0, .05, 1), u), (0, 1, .1), pole=(1, -.5, -.2)); a.hand("L", (.30, -.35, .45), (1, -.4, -.5), (-.2, .6, .8), (0, .2, -1), 40, 3)
    M = Who("girl", a, dict(lid=.26 - .12 * st, knit=.7 * (1 - st), look=(-.1 - .5 * st, 0), brow=.06 * st, open=.18 * st, round=.4), t, sk="g7", extra=dagger(h, d, a.F @ Y, .95), sdir=(.6, .5, .6)); q = ease(t, .30, .75); b = Act(actor("gran"), -15.5 + 8.2 * q, -7.4 + 1.4 * q, 48); b.torso(0, 0, 0, (0, 0, 0), (8, 0, 0), (6, 6, 0)); b.stand(.1, .3 * (1 - q)); hips(b, "L"); hips(b, "R"); Q = Who("gran", b, dict(lid=.36, knit=.5, look=(.25, -.25), smile=-.35, arch=(.06, 0)), t, sk="o7", blur=.3)
    pad = [sack((4.6 + .5 * bump(t, .32, .12), G + 4.0, 5.4), 1.5, 20, -6 * bump(t, .36, .15)), stool(4.6, 5.4, 4.0, 2.4)]; cam = Cam((2.6 - 2.0 * k, -.6, 32 - 3.5 * k), (-1.0, -.4, 0), 46, roll=-2 + 2 * k); return scene(cam, street("day", "yard"), [Q, M, Obj(pad, at=V3(4.6, G + 4, 5.4))], t, 30, 1.2, light=SUN, shadow=SH, post=lambda im, cam: slashes(im, cam, (3.4, -1.4, 5.9), t - .31, 9, 3, .8, 2.4))

# ---------------------------------------------------------------- 8 "with a dagger."
@shot(8)
def s8(t, c):
    D = dur(8); k = ease(t, 0, D); a = Act(actor("girl"), 0, 0, 10); a.torso(.03 * math.sin(t * 30), 0, 0, (0, 0, 0), (0, 0, 0), (2, -8, 0)); a.stand(.1); h, d = a.grip("R", (-.32, -.12, .74), (.30, 1, .15), (.2, -.2, 1), pole=(1, -.7, -.2)); a.hand("L", (.25, -.8, .1), curl=30); a.done(); hd = a.sh["head"]
    M = Who("girl", a, dict(lid=.12, brow=.07, knit=-.15, look=(-.75 * ease(t, .15, .4), .05), open=.10, smile=-.12, sweat=.8), t, sk="g8", extra=dagger(h, d, a.F @ V3(0, 0, 1), 1.12), sdir=(.6, .5, .6)); cam = Cam(hd + V3(.8 - .6 * k, -.7, 15.0 - 2.0 * k), hd + V3(.05, -1.15, 0), 40, roll=3 - 2 * k); return scene(cam, street("day", "yard"), [M], t, 13, 1.7, light=SUN, shadow=SH, post=lambda im, cam: glint(im, cam, h + d * 2.75 + V3(0, 0, .3), .9 * bump(t, .45, .13), .9, rot_=t * 40))

# ---------------------------------------------------------------- 9 "A little girl, with a warrior's grip."
@shot(9)
def s9(t, c):
    D = dur(9); k = ease(t, 0, D); pull = ease(t, .35, .6) - .35 * ease(t, .75, .9) + .45 * ease(t, .95, 1.15) - .5 * ease(t, 1.5, 1.8); wb = .10 * math.sin(t * 33) * ease(t, .4, .6) * (1 - ease(t, 1.5, 1.7)); g = ease(t, 1.7, 2.2)
    a = Act(actor("girl"), -2.9, .4, 74); a.torso(wb, .55, -.5 * pull, (-6 * pull, 0, 0), (-10 * pull + 2, 0, 0), (-12 + 4 * g, -14, 0)); a.foot("L", .2, 1.5, 10).foot("R", .2, -1.2, 24); b = Act(actor("gran"), 3.4, -.6, -76); b.torso(-wb, .25, -.55 * pull, (-4 * pull, 0, 0), (12 - 12 * pull, 0, 0), (12 - 4 * g, 12, 0)); b.foot("L", .1, 1.0, 10).foot("R", .1, -1.2, 24)
    at = V3(-.2 + .30 * pull + wb, -.35 + .25 * pull, 1.5); d = nrm(V3(-.10, 1, .22)); a.grip("R", at, d, (0, 0, -1), pole=(1, -.6, -.2), world=True); a.hand("L", (0, 0, 0), (1, -.5, -.3), (-.6, .2, .8), (0, .2, -1), 58, 0, w=at + a.F @ V3(.55, -.55, -1.0)); b.hand("R", (0, 0, 0), (1, -.4, -.2), (.10, -.10, 1), (0, .9, .2), 46, 3, w=at + b.F @ V3(-.25, .40, -1.35)); b.hand("L", (.30, -.42, .42), (1, -.4, -.4), (.2, .3, 1), (.2, 1, .1), 20, 8)
    M = Who("girl", a, dict(lid=.33, knit=.95 * (1 - .6 * g), teeth=.7 * pull * (1 - g), open=.06 * pull * (1 - g), smirk=.5 * g, look=(.1, .22), crease=.3), t, sk="g9", group="q", extra=dagger(at, d, V3(.2, 0, 1), 1.12), sdir=(.6, .5, .6)); Q = Who("gran", b, dict(lid=.24 + .06 * g, brow=.05 * (1 - g), knit=.3 - .5 * g, look=(-.05, -.28), open=.14 * bump(t, 1.0, .3), smile=-.1 + .65 * g, arch=(.05 * g, 0)), t, sk="o9", group="q", sdir=(.6, .5, .6)); cam = Cam((-.8 + .8 * k, 1.4, 27 - 6.0 * k), (.2, .9 + .2 * k, 0), 43, roll=2 - 2 * k)
    return scene(cam, street("day", "yard"), [Q, M], t, 24, 1.4, light=SUN, shadow=SH)

# ================================================================ C: the feeling; the horsemen; the suitors
# ---------------------------------------------------------------- 10 "You know that feeling, when you do the work,"
@shot(10)
def s10(t, c):
    D = dur(10); k = ease(t, 0, D); w = ease(t, .55, .85) - ease(t, 1.45, 1.8); r = math.sin(t * 9) * w; a = Act(actor("aminawar"), -1.0, 2.0, 24); br = .10 * math.sin(t * 5.2); a.torso(.1, .35 + br, .2, (0, 0, 4), (16 - 8 * w + 2 * br * 10, 4, 3), (10 - 10 * w, -10, 0)); a.foot("L", .3, .8, 14).foot("R", .3, -.8, 26); g = a.shoulder("L") * [1, 0, 1] + a.F @ V3(.7, 0, 2.6); gp = V3(g[0], G + 7.4, g[2]); a.grip("L", gp, V3(0, -1, 0), (.2, .2, 1), pole=(1, -.4, -.6), world=True); a.hand("R", lerp((.30, -.62, .20), (.02, .52 + .02 * r, .52), w), (1, .1, -.3), lerp((0, -1, .3), (-.9, .22 + .1 * r, -.1), w), lerp((1, 0, .2), (0, .1, 1), w), 22, 4)
    M = Who("aminawar", a, dict(lid=.44 + .5 * w * (r > .4), knit=-.25, look=(0, -.1), puff=.35 * bump(t, 1.9, .2), open=.12 * (1 - w), sweat=1.), t, sk="a10", extra=sword(gp, V3(0, -1, 0), a.F @ Z, 7.2), sdir=(.6, .5, .6)); p = HorsePose((10.5, 0, -6), -66, neck=24, head=14, turn=4 * math.sin(t)); it = [Horse(p, 3, 1, t=t, extra=saddle(p) + tack(p, rein=p.at("body", (0, 16, 2)), plume="qred", t=t) + [housing(p, "blue")], group="h10", blur=.4)]
    r_ = np.random.default_rng(4); junk = [spear(V3(x, G - .6, z), V3(x + lx, G + 13, z - 2), 2.2) for x, z, lx in ((-9, -8, 3), (-12, -15, -2), (5, -20, 4), (17, -22, -3))]; cam = Cam((1.6 - 1.4 * k, .6, 33 - 4.5 * k), (1.0, 1.4 + .3 * k, 0), 45, roll=-2 + 2 * k)
    return scene(cam, citywall("war", "won", .7, -90), it + [Obj(junk, at=V3(0, 0, -14), blur=.5), M], t, 30, 1.1, light=(.4, .7, .5), shadow=SH, pre=lambda im, cam: smoke(im, cam, [(V3(-40 + 6 * i, 40 + 9 * i + 2 * t, -150 - i), 9 + 2.5 * i, i, .5) for i in range(5)], "#a08c86", "#6d5a60", False, .7))

# ---------------------------------------------------------------- 11 "and your name gets left off it."
@shot(11)
def s11(t, c):
    D = dur(11); k = ease(t, 0, D); it = [Obj(dais(-3.4, -10, 9, 7, 4, 1.9), at=V3(-3.4, G + 1, -10))]; a = Act(actor("king1"), -3.4, -10, 8, lift=0.); a.o[1] = 7.7; b_ = abs(math.sin(t * 5)); a.torso(.1 * math.sin(t * 5), -.1 * b_, 0, (0, 0, 0), (-8, 4 * math.sin(t * 2.5), 0), (-8, 0, 3 * math.sin(t * 5))); a.foot("L", w=a.o + V3(1.0, a.ank, 0)); a.foot("R", w=a.o + V3(-1.0, a.ank, 0)); [a.hand(S, (.62, .62 + .06 * b_, .20), (1, -.2, -.2), (.3, 1, .1), (.2, .1, 1), 14, 9) for S in "LR"]; it.append(Who("king1", a, dict(lid=.36, smile=.85, open=.20 + .15 * b_, look=(0, .1)), t, sk="k11"))
    for i, (l, x, z, y) in enumerate((("ct4", -10.8, -3.0, 140), ("ct1", -7.4, 1.8, 160), ("ct5", -2.6, .2, 182), ("mason1", 2.0, -2.4, 212), ("ct2", 5.2, -7.5, 236), ("kid2", -4.9, 4.2, 176))): f = dance(actor(l), x, z, y, t, i, up=1.); it.append(Who(l, f, dict(lid=.3, smile=.8, open=.3), t, sk=f"c11{i}"))
    v = 2.8; d = v * t; f = walk(actor("aminawar"), d, 2.2, 7.0, 58, heavy=1.4, lean=6, head=(14 - 10 * bump(t, 1.35, .35), -8 - 66 * bump(t, 1.35, .35), 0), arms="L"); f.hand("R", (.32, -.30, -.42), (1, -.4, -.4), (0, .1, -1), (1, 0, 0), (62, 66, 70, 74), 0); it.append(Who("aminawar", f, dict(lid=.40, look=(-.5 * bump(t, 1.35, .35), 0), knit=-.45, smile=-.25), t, sk="a11", sdir=(.6, .5, .6)))
    cam = Cam((-.4 + 2.0 * k, 1.6, 45 - 3 * k), (-.6 + 2.4 * k, 2.6, -1), 48, roll=1.5 - 1.5 * k); return scene(cam, yard("day"), it, t, 34, .9, light=SUN, shadow=SH, post=lambda im, cam: falling(im, cam, t + 1, 22, (-3, 8, -4), (24, 20, 14), 5, "#e2a63a", "#96611c", 3.4))

# ---------------------------------------------------------------- 12 "She grew up to lead"
@shot(12)
def s12(t, c):
    D = dur(12); k = t / D; b_ = math.sin(t * 9); p = HorsePose((0, 0, 0), 28, neck=2 + 3 * b_, head=4, tail=math.sin(t * 2)); a = mount(actor("girl"), p, 4, rein=None, slide=.6); h = p.at("body", (.2, 17.0, 2.6)); a.grip("L", h, p.R0 @ nrm(V3(.3, .4, 1)), (.5, .1, -1), pole=(1, -.4, -.6), world=True); g, d = a.grip("R", (.25, .72, .25), (.1, 1, .3), (1, .2, .1), pole=(1, -.4, -.4)); a.p.flow = .3; M = Who("girl", a, dict(lid=.25, smile=.75, open=.22, look=(0, .15), brow=.02), t, extra=[tube([g - d * 1.0, g + d * 6.2], [.20, .12], "stock_l", n=9)], group="h", sk="g12", sdir=(.6, .5, .6)); it = [Horse(p, 3, 0, t=t, extra=saddle(p, "red") + tack(p, rein=h, t=t), group="h")]; M.ride = it[0]
    q = kneeler if False else None; gr = stander("gran", -10.5, -3.0, 40, t, 1, "clasp", dict(lid=.36, smile=.55, look=(.2, .35)), head=(-12, 12, 0), sk="o12"); cam = Cam((3.0 - 2.0 * k, -1.0 + 1.0 * k, 45 - 9 * k), (.4, 4.0 + 1.6 * k, 0), 46, roll=-3 + 2 * k); return scene(cam, yard("day"), [gr] + it + [M], t, 40, 1.0, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 13 "the horsemen of Zazzau."
@shot(13)
def s13(t, c):
    D = dur(13); k = ease(t, 0, D); it = []
    for i, (l, co, cl, x, z, y) in enumerate((("aminawar", 3, "blue", .5, 4, 20), ("ride1", 0, "black", -12.5, -8, 22), ("ride3", 2, "gold", 12.5, -9, 12), ("ride2", 1, "cream", -24, -22, 24), ("ride4", 4, "red", 25, -24, 8))):
        M = i == 0; p = HorsePose((x, .05 * math.sin(t * 5 + i), z), y, neck=(-2 if M else 2) + 3 * math.sin(t * 2.2 + i), head=4 + 3 * math.sin(t * 3 + i), turn=5 * math.sin(t * 1.3 + i * 2), tail=math.sin(t * 2 + i), feet={"fR": (.5, 1.4 * abs(math.sin(t * 4.2)), 30 * abs(math.sin(t * 4.2)))} if M else None); it += rider(l, p, co, cl, t, .25, "lance", 0, dict(lid=.29, knit=.35, look=(0, -.08), smirk=.3 if M else 0), i, blur=0 if M else .3, tag="13", head=(2, -12, 0))
    cam = Cam((4.5 - 4.0 * k, -4.6 + .6 * k, 58 + 13 * k), (0, 5.0 + .8 * k, -4), 48, roll=2 - 2 * k); return scene(cam, citywall("day", "", 1., -70), it, t, 50, .8, light=SUN, shadow=SH, pre=None)

# ---------------------------------------------------------------- 14 "Kings sent gifts"
@shot(14)
def s14(t, c):
    D = dur(14); k = t / D; it = []; v = 11.
    for i, (l, x0, z, kd) in enumerate((("mason1", -4, 1.0, 0), ("ct3", -14.5, -1.0, 1), ("mason2", -25, .6, 2), ("ct1", -35, -1.2, 0))):
        a = walk(actor(l), v * t, x0, z, 90, arms="R", cadence=.27 * i, head=(-2, 0, 0)); a.done(); carrying(a); a.done(); q = a.p.at("head", (0, 1.42, -.05)); ex = [bundle(q, 1.15, ("qred", "qblue", "plum", "teal_")[i], "qgold", 90, i), [basket(0, 0, 2.3, 1.5, at=q)] + [bundle(q + V3(0, 1.2, 0), .8, "gold", "qred", 60)], sack(q, .95, 70, 0, "qcream", "qblue", "qblue")][kd]; ex = [m for e in ex for m in (e if isinstance(e, list) else [e])]; it.append(Who(l, a, dict(lid=.30, smile=.15, sweat=i % 2 == 0), t, extra=ex, sk=f"b14{i}", sdir=(.6, .5, .6)))
    cam = Cam((-3.0 + 6 * k, -1.4, 38 - 2 * k), (-4.0 + 7 * k, 2.4, -2), 47, roll=-1.5 + 2 * k); return scene(cam, yard("day"), it, t, 36, 1.0, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 15 "to marry her."
@shot(15)
def s15(t, c):
    D = dur(15); k = ease(t, 0, D); g = ease(t, .10, .42); a = Act(actor("king4"), -4.9, .5, 66); a.torso(*idle(t), .3 * g, (4 * g, 0, 0), (30 * g, 0, 0), (-4 * g, -10, 0)); a.stand(.1, .3); [a.hand(S, lerp((.12, -.50, .45), (-.10, -.16, .62), g), (1, -.5, -.4), (-.12, .15, 1), (.1, 1, .1), 14, 3) for S in "LR"]; a.done(); m = (a.p.P["wrist.L"] + a.p.P["wrist.R"]) / 2 + a.F @ V3(0, .75, 1.5); beads = [ball(m + V3(math.cos(q) * .95 * .8, .10 + .28 * math.sin(q * 3 + 1) * 0, math.sin(q) * .95), .22, "gold" if i % 3 else "qred", n=10) for i, q in enumerate(np.linspace(0, 6.283, 17)[:-1])]
    M = Who("king4", a, dict(lid=.34, smile=.75 * g, look=(.1, .45 * g), brow=.05 * g, arch=(.03, .03)), t, extra=beads, sk="k15", sdir=(.6, .5, .6)); b = Act(actor("amina"), 6.2, -.8, -58); b.torso(*idle(t, 1), 0, (0, 0, 0), (-3, 0, 0), (-3 + 5 * g, 8, -3 * g)); b.stand(.1, .15); b.hand("L", (.02, -.42, .50), (1, -.5, -.3), (-.95, .15, .1), (0, .3, 1), 34, 2); b.hand("R", (.06, -.52, .46), (1, -.5, -.3), (-.95, .15, .1), (0, .3, 1), 34, 2); b.p.flow = .15
    Q = Who("amina", b, dict(lid=.44, look=(.10, -.30), arch=(.10 * g, -.01), smile=-.10, smirk=.0), t, sk="a15", sdir=(.6, .5, .6)); it = [stander("king1", -10.5, -7, 40, t, 2, "hips", dict(lid=.36, look=(.3, 0)), sk="k15b", blur=.5)]; cam = Cam((.6 - .4 * k, 2.4, 33 - 2.5 * k), (.6, 1.6, -.5), 45, roll=1.5 - 1.5 * k); return scene(cam, yard("day"), it + [Q, M], t, 27, 1.3, light=SUN, shadow=SH, post=lambda im, cam: glint(im, cam, m + V3(.4, .4, .6), .8 * bump(t, .55, .14), .9))

# ---------------------------------------------------------------- 16 "One offered fifty bags of cloth."
BAGS = [(x, y, z, i) for i, (x, y, z) in enumerate([(-8 + 4.0 * j, 0, 0) for j in range(5)] + [(-6 + 4.0 * j, 3.7, -.2) for j in range(4)] + [(-4 + 4.0 * j, 7.4, -.3) for j in range(3)] + [(-2 + 4.0 * j, 11.1, -.4) for j in range(2)] + [(0, 14.8, -.5)] + [(-13.4 + 4.0 * j, 0, -4.6) for j in range(8)] + [(-11.6 + 4 * j, 3.7, -4.8) for j in range(7)] + [(-9.8 + 4 * j, 7.4, -4.9) for j in range(5)])]
@shot(16)
def s16(t, c):
    D = dur(16); k = ease(t, 0, D); ms = []; hits = []
    for x, y, z, i in BAGS[::-1]:
        o = i if i < 15 else -1; b = .10 + .095 * o; u = ease(t, b, b + .16) if o >= 0 else 1.; s_ = 1 + .12 * bump(t, b + .19, .05) * (o >= 0)
        if u <= 0: continue
        m = sack((x + .3 * math.sin(i * 2.7), G + y + 9 * (1 - u) ** 2 * 1.6, -6.5 + z), 1.0, 10 * math.sin(i * 1.9), 3 * math.sin(i * 3.1), ("sack", "qcream", "sack")[i % 3], ("qred", "qblue", "teal_", "plum")[i % 4], ("qred", "qblue", "gold", "teal_", "plum")[i % 5]); ms.append(Obj([moved(q, k=1) for q in m], at=V3(x, G + y + 1.5, -6.5 + z), group="bags"))
    a = Act(actor("king1"), 7.6, 4.0, -24); g = ease(t, .9, 1.3); a.torso(*idle(t), 0, (0, 0, 0), (-7 * g, -6, 0), (-6 * g, 16 - 20 * g, 0)); a.stand(.2, .1); a.hand("R", lerp((.4, -.7, .2), (.72, .28, .30), g), (1, -.3, -.3), (.8, .45, .3), (0, -.2, 1), 10, 8); hips(a, "L"); M = Who("king1", a, dict(lid=.33, smile=.7 * g, open=.16 * g, look=(-.35 + .4 * g, .15), arch=(.05, .05)), t, sk="k16", sdir=(.6, .5, .6))
    cam = Cam(V3(-1.8 + 2.2 * k, -1.6 + 1.2 * k, 43 - 1.5 * k) + jitter(t, [.1 + .095 * i + .16 for i in range(0, 15, 3)], .10), (-.4, 1.8, -4), 47, roll=-2 + 2 * k); return scene(cam, yard("day"), ms + [M], t, 42, 1.0, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, [(-8 + 4 * i, -5, t - (.26 + .095 * i), i) for i in range(5)], "#e6b878"))

# ---------------------------------------------------------------- 17 "She married nobody."
@shot(17)
def s17(t, c):
    D = dur(17); k = t / D; v = 7.5; sm = ease(t, .55, 1.0); a = walk(actor("amina"), v * t, -.4, 1.0, 4, heavy=1.1, head=(-2, -3, 0)); a.p.flow = .35; a.p.wind = V3(-.4, 0, -1); M = Who("amina", a, dict(lid=.30, look=(0, .02), smirk=.9 * sm, smile=.12 * sm, brow=.01), t, sk="a17", sdir=(.6, .5, .6)); z = 1.0 + v * t; it = []; dj = ease(t, .5, 1.0)
    for i, (l, x, zz, y) in enumerate((("king1", -9.6, -11, 34), ("king4", -4.4, -14, 14), ("king5", 4.6, -14, -14), ("king3", 9.8, -11, -34))):
        b = Act(actor(l), x, zz, y); b.torso(*idle(t, i), 0, (0, 0, 0), (6 + 10 * dj, 0, 0), (2 + 14 * dj, 0, (4 if i % 2 else -4) * dj)); b.stand(.1, .1); [b.hand(S, lerp((-.02, -.24, .62), (.02, -.52, .44), dj), (1, -.5, -.4), (-.10, .05, 1), (.1, 1, .1), 16, 4) for S in "LR"]; b.done(); q = (b.p.P["wrist.L"] + b.p.P["wrist.R"]) / 2 + b.F @ V3(0, .55, 1.3); gf = bundle(q, .72, ("qred", "gold", "plum", "teal_")[i], "qgold", y + 90, i); it.append(Who(l, b, dict(lid=.20 + .12 * dj, smile=.5 * (1 - dj) - .55 * dj, open=.16 * dj * (i % 2), knit=-.7 * dj, look=(0, .05 - .3 * dj)), t, extra=gf, sk=f"k17{i}", blur=.7))
    cam = Cam((1.2 - 1.0 * k, 1.8, z + 23 - 3.5 * k), (0, 2.5, z), 45, roll=-1.5 + 1.5 * k); return scene(cam, yard("day"), it + [M], t, 21, 1.3, light=SUN, shadow=SH)

# ================================================================ D: the riding, the tribute, the walls
# ---------------------------------------------------------------- 18 "Then she rode out,"
@shot(18)
def s18(t, c):
    D = dur(18); v = 50.; op = ease(t, -.2, .30); it = []; dp = []
    for i, (l, co, cl, x, z0, sd) in enumerate((("aminawar", 3, "blue", 0, -78, 0), ("ride3", 2, "gold", -7.0, -104, 1), ("ride1", 0, "black", 7.0, -110, 2), ("ride4", 4, "red", -5.5, -138, 3), ("ride2", 1, "cream", 6.5, -144, 4))):
        M = i == 0; p = horse_run(v * t + sd * 4.7, x * (.5 + .5 * ease(t, .3, 1.2)) + 3.2 * ease(t, .4, 1.4), z0 - sd * 4.7, 0, t, sd); it += rider(l, p, co, cl, t, .8, "up" if M else "lance", 14, dict(lid=.25, knit=.7, open=.45 if M else .2, teeth=0 if not M else 0, look=(0, 0)), sd, tag="18", head=(-10, 0, 0), blur=0 if M else .4); dp += [(q[0] + p.P["body"][0], q[1] + p.P["body"][2], q[2], q[3] + sd) for q in [(1.6 * math.sin(j * 2.1), -5 - 6 * ((t * 1.8 + j / 5) % 1), (t * 1.8 + j / 5) % 1 * .8, j) for j in range(5)]]
    cam = Cam((-6.5, -4.6 + 1.2 * ease(t, 0, D), 26), (1.0 + 1.6 * ease(t, 0, D), 4.4, -40), 52, roll=-3); z_ = -78 + v * t; return scene(cam, citywall("day", "", 1., -70), it, t, max(12, 26 - z_), .8, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, dp, "#e6b878"))

# ---------------------------------------------------------------- 19 "and town after town"
TOWNS = ((-70, -40, 1), (62, -120, 2), (-60, -230, 3), (90, -300, 4))
def hamlet(x, z, sd, mood="day", r=30, n=9): return lambda: town(x, z, r, n, mood, sd, scale=.62, h=(9., 13.))
@shot(19)
def s19(t, c):
    D = dur(19); k = t / D; bg = place("towns", "day", [hamlet(*q) for q in TOWNS], tuple((("acacia", "tree")[i % 2], x, z, h, i) for i, (x, z, h) in enumerate(((0, -90, 24), (30, -40, 26), (-110, -120, 28), (20, -200, 26), (-20, -300, 30), (120, -200, 30), (110, -60, 26)))), bushes=420, hill=.7, keep=lambda x, z: True); it = []; dp = []; Pth = catmull(np.array([(24., 60.), (6., 10.), (-22., -34.), (8., -86.), (34., -110.), (0., -170.), (-34., -210.)]), 20); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pth, axis=0), axis=1))]
    for i in range(6):
        d = 78 + 42 * t - 13.5 * i; q = np.array([np.interp(d, s_, Pth[:, j]) for j in (0, 1)]); q2 = np.array([np.interp(d + 2, s_, Pth[:, j]) for j in (0, 1)]); y = math.degrees(math.atan2(q2[0] - q[0], q2[1] - q[1])); p = horse_run(d, 0, 0, y, t, i); F_ = p.R0 @ Z; o = p.R0 @ X * (3.4 * (1 if i % 2 else -1) * (i > 0)); off = V3(q[0], 0, q[1]) + o - F_ * d; p = horse_run(d, off[0], off[2], y, t, i); l, co, cl = (("aminawar", 3, "blue"), ("ride1", 0, "black"), ("ride3", 2, "gold"), ("ride2", 1, "cream"), ("ride4", 4, "red"), ("ride1", 0, "red"))[i]; it += rider(l, p, co, cl, t, .8, "up" if i == 0 else "lance", 10, dict(lid=.3), i, tag="19"); b = p.P["body"]; dp += [(b + V3(0, -9, 0) - F_ * (3 + 10 * u), 3.2 * (.5 + u), i * 7 + j, .8, u) for j in range(3) for u in [((t * 1.6 + j / 3 + i * .2) % 1)]]
    cam = Cam((-34 + 16 * k, 66 - 10 * k, 96 - 22 * k), (-4, -8, -70), 46, roll=3 - 3 * k); return scene(cam, bg, it, t, 150, .5, light=SUN, shadow=dict(blur=3, dark=.4, col="#5a2f2a"), mid=lambda im, cam: smoke(im, cam, [(p, s * (1 - u), sd, li) for p, s, sd, li, u in dp], "#ecc890", "#c79a62", False, .55))

# ---------------------------------------------------------------- 20 "paid her."
@shot(20)
def s20(t, c):
    D = dur(20); k = ease(t, 0, D); g = ease(t, .05, .40); it = []; p = HorsePose((5.0, 0, -9.5), -34, neck=8, head=8, turn=5 * math.sin(t)); it += rider("aminawar", p, 3, "blue", t, 0., "down", 0, dict(lid=.38, look=(.2, -.40)), 0, tag="20", head=(16, 6, 0), blur=.3)
    a = kneeler("ct4", -5.4, 3.0, 66, t, 3.4, 22 + 10 * g, (16, 0, 0), False); at = a.o * [1, 0, 1] + a.F @ V3(0, 0, 4.6) + V3(0, G + 2.4 * (1 - g) + .1, 0); [a.hand(S, (0, 0, 0), (1, -.3, -.4), (-.35, -.3, 1), (.9, 0, .1), 26, 4, w=at + a.F @ V3((1 if S == "L" else -1) * 2.0, 1.3, -1.0)) for S in "LR"]; it.append(Who("ct4", a, dict(lid=.42, look=(0, -.2)), t, extra=[basket(0, 0, 2.2, 1.7, at=at), *bundle(at + V3(0, 1.3, 0), .85, "gold", "qred", 30)], sk="c20", sdir=(.6, .5, .6)))
    it.append(Obj([m for q in (sack((-9.6, G, 5.4), .95, 20, 0, "sack", "qblue", "teal_"), sack((-1.6, G, 6.6), .85, -20, 4, "qcream", "qred", "qred"), bundle((3.2, G, 5.8), 1.05, "plum", "qgold", 15)) for m in q], at=V3(-3, G + 1, 6))); cam = Cam((-1.8 + 1.4 * k, -1.0, 38 - 2 * k), (-.4, 1.8, -1), 46, roll=1.5 - 1.5 * k); return scene(cam, citywall("day", "paid", 1., -120), it, t, 30, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 21 "The ruler of Nupe sent"
@shot(21)
def s21(t, c):
    D = dur(21); k = ease(t, 0, D); g = ease(t, .55, .95); a = sitter("nupeseat", 0, -1.6, 4, seat=8.0, apart=1.0, br=.05 * math.sin(t * 2), chest=(-4, -8 + 12 * g, 0), head=(-2, -6 + 20 * g, 0)); [a.foot(S, yaw=16, pole=(.3, .6, 1), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + 1.0), 0, a.Lt * 1.02) + V3(0, a.ank + 3.1, 0)) for S, sx in (("L", 1), ("R", -1))]; onknees(a, "R", 9.0, 2.2, 3.4); a.hand("L", lerp((.30, -.40, .42), (.62, .06, .62), g), (1, -.4, -.3), lerp((-.2, .7, .8), (.55, .1, .8), g), (0, 1, .1), 14, 6)
    M = Who("nupeseat", a, dict(lid=.42, look=(.35 * g, 0), smile=.40, smirk=.3, arch=(.03, .03), open=.14 * bump(t, .8, .2)), t, sk="n21", group="t", sdir=(.6, .5, .6)); it = [Obj(dais(0, -2.6, 15, 9), at=V3(0, G + 1, -3), group="t"), Obj(seat(0, -2.4, 3.16, 4.8, 7.4), at=V3(0, G + 5, -3), group="t"), Obj(umbrella(2.4, -6.6, 30, 11, t), at=V3(0, G + 12, -7), group="t")]
    for i, x in enumerate((-8.6, 9.4)): it.append(Obj([basket(x, 4.6, 2.9, 2.4), ball((x, G + 2.0, 4.6), 1., "kola_d", (2.5, 1.5, 2.5))] + heap((x, G + 2.4, 4.6), 2.5, 1.5, 64, i + 3), at=V3(x, G + 1, 4.6)))
    cam = Cam((-2.2 + 2.0 * k, 1.8 - .4 * k, 36 - 3.5 * k), (.2, 2.6, -2), 45, roll=1.5 - 1.5 * k); return scene(cam, yard("day", "nupe", plants=(("baobab", -70, -110, 70, 1), ("tree", 52, -104, 40, 4), ("acacia", 150, -240, 46, 5))), it + [M], t, 34, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 22 "ten thousand kola nuts."
@shot(22)
def s22(t, c):
    D = dur(22); k = ease(t, 0, D); g = np.random.default_rng(8); it = [Obj([basket(x, z, r, h), ball((x, G + h - .4, z), 1., "kola_d", (r * .88, .5 + .4 * r * ease(t, .2 + .12 * i, 1.5 + .1 * i), r * .88))] + heap((x, G + h, z), r * .9, .7 + .5 * r * ease(t, .2 + .12 * i, 1.5 + .1 * i), 70, i + 11), at=V3(x, G + 1, z), blur=.0 if z > -4 else .5) for i, (x, z, r, h) in enumerate(((-4.6, 2.6, 3.2, 2.6), (3.8, 1.2, 3.4, 2.8), (-10.6, -4.5, 3.1, 2.5), (10.4, -5.0, 3.1, 2.6), (-.4, -6.8, 3.0, 2.5)))]
    gr = heap((-.4, G + .2, 6.6), 6.4, .5, 26, 31); it.append(Obj(gr, at=V3(0, G + .3, 6))); P = []
    for i in range(64): b = g.uniform(-.7, 1.8); u = t - b; x, z = (-4.6 + g.normal(0, 1.1), 2.6 + g.normal(0, .8)) if i % 2 else (3.8 + g.normal(0, 1.1), 1.2 + g.normal(0, .8)); y = 17 - 34 * u * u - 6 * u; y > G + 3.6 and 0 < u and P.append(V3(x, y, z))
    if P: it.append(Obj(nuts(P, .44, 5), at=np.mean(P, 0), shadow=False))
    a = Act(actor("amina"), 1.2, -13.0, -4); w = ease(t, 1.05, 1.45); a.torso(*idle(t), 0, (0, 0, 0), (6 - 6 * w, 0, 0), (14 - 14 * w, 0, 0)); a.stand(.1); hips(a, "L"); a.hand("R", lerp((.15, -.5, .5), (-.02, -.06, .62), w), (1, -.5, -.3), (-.2, 1, .1), (0, -.2, -1), (40, 58, 66, 70), 2, (34, 22)); a.done(); fp = (a.p.P["finger1-3.R"] + a.p.P["finger2-3.R"]) / 2 + V3(0, .30, .1); it.append(Who("amina", a, dict(lid=.30, look=(-.1, -.4 + .35 * w), smirk=.6 * w, arch=(.05 * w, 0)), t, extra=nuts([fp], .42, 2), sk="a22", blur=.2))
    cam = Cam((-1.6 + 1.6 * k, 2.0 - .6 * k, 25 + 1.0 * k), (0, -.4 + .8 * k, -4), 50, roll=-2 + 2 * k); return scene(cam, yard("day", "kola"), it, t, 26, 1.0, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 23 "And every town she took,"
@shot(23)
def s23(t, c):
    D = dur(23); v = 21.; k = t / D; it = []; dp = []
    for i, (l, co, cl, x, z0, sd) in enumerate((("aminawar", 3, "blue", 0, 12, 0), ("ride1", 0, "black", -9.4, 20, 1), ("ride3", 2, "gold", 9.8, 23, 2))): p = horse_walk(v * .62 * t, x, z0 - 8 * t * 0, 180, t=t, seed=sd); it += rider(l, p, co, cl, t, .25, "lance", 0, dict(lid=.3), sd, tag="23", blur=0 if i == 0 else .4, head=(0, 26 * ease(t, .4, .9) if i == 0 else 0, 0)); dp += dustrun(p, t, 3, sd)
    for i, (l, x, z, y) in enumerate((("ct4", -13, -26, 40), ("ct1", -16.5, -20, 60), ("ct5", 13.5, -25, -40), ("ct2", 17, -18, -66))): it.append(stander(l, x, z, y, t, i, ("chest", "clasp")[i % 2], dict(lid=.25, brow=.03, look=(0, .15)), head=(8 if i % 2 else 2, 0, 0), sk=f"c23{i}", blur=.4))
    cam = Cam((-1.6 + 1.6 * k, 8.0 + 1.0 * k, 66 - 6 * k), (.2, 6.0, -20), 48, roll=-2 + 2 * k); return scene(cam, citywall("day", "", 1., -70), it, t, 50, .8, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, dp, "#e6b878"))

# ---------------------------------------------------------------- 24 "she gave a wall."
def bricks(n, x0=-2.2, z=0., rows=4, w=9, up=0.):
    """A stretch of wall being laid: cones bedded in clay. n: how many are in place."""
    o = []; i = 0
    for r in range(rows):
        b = box((x0 + w * .78, G + .55 + r * 1.62, z), (w * 1.62 + 1.2 - .5 * r, 1.1, 2.5 - .12 * r), "clayc_d"); b.paint = lambda a: np.full(len(a), ID["clayp_d"]); o.append(b)
        for j in range(w):
            if i < n: o.append(brick((x0 + j * 1.58 + .5 * (r % 2), G + .9 + r * 1.62, z + .25), .98))
            i += 1
    return o
@shot(24)
def s24(t, c):
    D = dur(24); k = ease(t, 0, D); g = ease(t, .12, .42); dn = ease(t, .50, .78); fin = V3(4.2, G + 7.4, .5); src = V3(-3.0, G + 9.6, 2.6); q = lerp(lerp(V3(-3.4, G + 8.2, 2.2), src, g), fin + V3(0, 1.6 * (1 - dn), 0), dn if t > .5 else 0.) if t > .5 else lerp(V3(-3.4, G + 8.2, 2.2), V3(1.2, G + 9.8, 1.6), g)
    if .5 < t: q = lerp(V3(1.2, G + 9.8, 1.6), fin, dn) + V3(0, .9 * math.sin(math.pi * dn), 0)
    a = Act(actor("amina"), -5.0, 1.0, 70); a.torso(*idle(t), .5 * g, (0, 0, 0), (12 * g, 0, 0), (0, -6, 0)); a.stand(.15, .4); u = 1 if t < .5 else 1 - ease(t, .5, .7); [a.hand(S, (0, 0, 0), (1, -.5, -.3), lerp((.1, -.8, .4), (-.3, .1, 1), u), (.9 * (1), .1, .1), 30, 5, w=lerp(a.sh["upperarm01." + S] + a.F @ V3((.6 if S == "L" else -.6), -3.2, 2.0), lerp(V3(-3.4, G + 8.2, 2.2), V3(1.2, G + 9.8, 1.6), g) + a.F @ V3((.95 if S == "L" else -.95), .3, -1.25), u)) for S in "LR"]
    b = Act(actor("mason2"), 6.4, 3.8, 236); w2 = ease(t, .30, .5); b.torso(0, .3 + .9 * dn, .2, (0, 0, 0), (10 + 12 * dn, 0, 0), (6 + 10 * dn, 16, 0)); b.stand(.35, .3); [b.hand(S, (0, 0, 0), (1, -.5, -.3), (-.3, -.1, 1), (.9, .1, .1), 30, 5, w=lerp(b.sh["upperarm01." + S] + b.F @ V3((.7 if S == "L" else -.7), -2.2, 2.6), q + b.F @ V3((.95 if S == "L" else -.95), .3, -1.2), w2)) for S in "LR"]
    it = [Obj(bricks(31, -4.4, .2, 4, 9), at=V3(1, G + 3, .2), group="w"), Obj([brick(q, 1.05)], at=q, group="w"), Who("mason2", b, dict(lid=.33, smile=.3, look=(.1, -.2), sweat=1.), t, sk="m24", group="w", sdir=(.6, .5, .6)), Who("amina", a, dict(lid=.31, smile=.30, look=(.05, -.05)), t, sk="a24", group="w", sdir=(.6, .5, .6)), stander("mason1", 11.5, -9, -50, t, 1, lambda a: (carrying(a), a.done(), basket(0, 0, 2.2, 1.5, at=a.p.at("head", (0, 1.4, 0))))[2:] and [*(lambda e: e if isinstance(e, list) else [e])(basket(0, 0, 2.2, 1.5, at=a.p.at("head", (0, 1.4, 0))))], dict(lid=.3), sk="m24b", blur=.5)]
    cam = Cam((-1.0 + 1.6 * k, 1.6, 34 - 3 * k), (.6, -.4, 0), 45, roll=-1.5 + 1.5 * k); return scene(cam, place("site", "day", [hamlet(-70, -190, 6, r=50, n=10), hamlet(80, -200, 7, r=50, n=10)], (("acacia", -40, -110, 34, 1), ("tree", 50, -120, 30, 2)), keep=lambda x, z: z < -30), it, t, 32, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 25 "Count them with me."
@shot(25)
def s25(t, c):
    D = dur(25); g = ease(t, .05, .32); k = ease(t, 0, D); a = Act(actor("amina"), 0, 0, -10); a.torso(*idle(t), 0, (0, 0, 0), (2, 0, 0), (2, 4, -4 * g)); a.stand(.1); hips(a, "R"); a.hand("L", lerp((.25, -.6, .4), (.20, .02, .52), g), (1, -.7, -.3), (.05, 1, .15), (.1, -.1, 1), (4, 68, 74, 78), 0, (40, 34)); a.done(); a.p.flow = .4; a.p.wind = nrm(V3(-1, 0, -.4)); hd = a.sh["head"]
    M = Who("amina", a, dict(lid=.29, smile=.55 * g, look=(0, .02), arch=(.05 * g, .05 * g)), t, sk="a25", sdir=(.6, .5, .6)); cam = Cam(hd + V3(.9, -.1, 17.5 - 1.5 * k), hd + V3(.45, -.8, 0), 40, roll=-2 + 2 * k); return scene(cam, place("site", "day", [hamlet(-70, -190, 6, r=50, n=10), hamlet(80, -200, 7, r=50, n=10)], (("acacia", -40, -110, 34, 1), ("tree", 50, -120, 30, 2)), keep=lambda x, z: z < -30), [M], t, 17, 1.6, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 26 (the pause) the walls go up, one after another
SIX = ((-31, 24, 1), (33, -14, 2), (-36, -76, 3), (35, -116, 4), (-37, -188, 5), (40, -232, 6)); UPS = [.14 + .335 * i for i in range(6)]
@functools.lru_cache(400)
def _ring(i, u): x, z, sd = SIX[i]; o = []; [o.append((lambda m: (wall(m, ring(x, z, 33, 9, 1., a, a + 180, .04, sd), 15., 4.4, 4.2, u), m.solid())[1])(Mud("day", sd))) for a in (90, 270)]; return o
@shot(26)
def s26(t, c):
    D = dur(26); k = t / D; bg = place("six", "day", [hamlet(x, z, sd + 20, r=25, n=7) for x, z, sd in SIX], tuple((("acacia", "tree")[i % 2], x, z, h, i) for i, (x, z, h) in enumerate(((2, -40, 24), (-4, -140, 26), (90, -60, 28), (-92, -30, 26), (-100, -140, 28), (100, -180, 30), (0, -260, 28), (4, 60, 22)))), bushes=520, hill=.6, keep=lambda x, z: all(math.hypot(x - q[0], z - q[1]) > 36 for q in SIX)); b = copy.copy(bg); b.huts = list(bg.huts); pf = []; g = np.random.default_rng(5)
    for i, T in enumerate(UPS):
        u = ease(t, T, T + .24)
        if u > 0: b.huts += _ring(i, round(u * 24) / 24)
        for j in range(12): an = j / 12 * 6.283; pf.append((V3(SIX[i][0] + 35 * math.sin(an), G + 2, SIX[i][1] + 35 * math.cos(an)), 5.0 + 1.6 * math.sin(j * 2.3), i * 13 + j, T + .06))
    cam = Cam(V3(-20 + 26 * k, 176 - 6 * k, 214 - 44 * k) + jitter(t, [T + .2 for T in UPS], .9), (0, -10, -72 - 6 * k), 45, roll=2.5 - 4 * k); return scene(cam, b, [], t, 260, .35, post=lambda im, cam: clouds(im, cam, pf, t, "#efcd97", "#c4955f", 1.15))

# ================================================================ E: her death, and the list
BAND = lambda b, t, L=5., seed=0, bk=V3(-1, .02, .12): (lambda P: (lambda m: (setattr(m, "paint", lambda a: np.where((a[:, 1] > L * .78) & ((a[:, 1] * 3.2) % 1 < .5), ID["red_"], ID["cot"])), setattr(m, "edges", [ID["red_"]]), m)[2])(loft(P, np.linspace(.34, .60, 12), .07, "cot", 14, up=nrm(np.cross(bk, Y) + Y * .25))))([np.asarray(b) + bk * q * .95 - Y * (.10 * q * q * .5) + Y * .55 * math.sin(t * 7 - q * 1.1 + seed) * q / L + np.cross(bk, Y) * .5 * math.cos(t * 6 - q * .9) * q / L for q in np.linspace(0, L, 12)])
# ---------------------------------------------------------------- 27 "She died far from home,"
@shot(27)
def s27(t, c):
    D = dur(27); k = ease(t, 0, D + .3); p = HorsePose((1.0, 0, 0), -52, neck=26 + 3 * math.sin(t * 1.4), head=14, turn=6 * math.sin(t * 1.1), tail=1.2 * math.sin(t * 1.6)); pm = p.at("body", (0, 17.0, 1.5)); ex = saddle(p) + tack(p, rein=p.at("body", (0, 15.6, 2.2)), plume=None, t=t) + [housing(p, "blue", flow=.15, t=t)]; sw = sword(p.at("body", (3.1, 14.0, -1.6)), p.Rg["body"] @ V3(.05, -1, -.25), p.Rg["body"] @ X, 7.4)
    it = [Horse(p, 3, 0, t=t, flow=.2, extra=ex + sw + [BAND(pm, t, 5.4, bk=nrm(V3(1, .03, -.2)))], group="h", sdir=(.5, .5, -.2), grade=(1.0, .80, .80))]; cam = Cam((-6 + 3 * k, -1.8 + 1.4 * k, 38 + 13 * k), (0, 1.6 + 1.6 * k, -2), 46, roll=-1.5 + 1.5 * k)
    return scene(cam, savanna("dusk", "far", plants=(("acacia", 26, -40, 44, 2), ("bare", -40, -70, 40, 3), ("acacia", -90, -160, 40, 4))), it, t, 44, .9, light=(.12, .22, -.9), shadow=LOWSUN, post=lambda im, cam: birds(im, cam, t, 5, 9, (30, 70, -260), (.16, .10, .20)))

# ---------------------------------------------------------------- 28 "still at war."
@shot(28)
def s28(t, c):
    D = dur(28); k = ease(t, 0, D); s_ = spear(V3(.4, G - 1.2, 2.0), V3(-.7, G + 20, 1.2), 2.8); tp = V3(-.40, G + 15.4, 1.4); it = [Obj([s_, BAND(tp, t, 6.0, bk=nrm(V3(1, .02, .25))), ball(tp, .36, "cot", n=12)], at=V3(0, 0, 2), sdir=(.5, .5, -.2), grade=(1., .84, .82))]
    for i, (l, x, z, y) in enumerate((("ride1", -6.0, -4.5, 24), ("ride3", 6.4, -5.0, -22), ("ride2", -11.4, -11, 30), ("ride4", 11.6, -11.5, -30))): b_ = ease(t, .25, .8); a = Act(actor(l), x, z, y); a.torso(*idle(t, i), 0, (0, 0, 0), (6 * b_, 0, 0), (4 + 24 * b_, 0, 0)); a.stand(.2, .1); tochest(a, "L"); down(a, "R"); ex = None; it.append(Who(l, a, dict(lid=.36 + .6 * b_, knit=-.3), t, extra=[ex] if ex is not None and not isinstance(ex, list) else (ex or []), sk=f"r28{i}", blur=.5, grade=DG, sdir=(.5, .5, -.2)))
    if False: pass
    cam = Cam((1.4 - 1.2 * k, -2.0 + 1.5 * k, 32 - 2 * k), (0, 2.4 + .8 * k, 0), 46, roll=1.5 - 1.5 * k); return scene(cam, savanna("dusk", "camp", plants=(("acacia", 40, -70, 40, 2), ("acacia", -60, -90, 40, 1))), it, t, 30, 1.0, light=(.12, .22, -.9), shadow=LOWSUN, mid=lambda im, cam: im)

# ---------------------------------------------------------------- the clerk and his page
def clerkat(x, z, yaw, t, row, u, w=5.0, head=(0, 0, 0), ex=None, lift=0., lean=18., tag=""):
    """The clerk on his mat, writing. row, u: where the pen is. Returns the item, the page's corners and the pen's tip."""
    F = rot(Y, yaw); c = V3(x, 0, z); R = F @ rot(X, 62) @ rot(Y, 180) if False else F @ rot(Y, 180) @ rot(X, -58); mid = c * [1, 0, 1] + F @ V3(0, 0, 5.6) + V3(0, G + 3.0, 0); C4 = pagecorners(mid, R, w, w * 1.5); n = nrm(np.cross(C4[1] - C4[0], C4[3] - C4[0])); n = n if n[1] > 0 else -n; uu, vv = penat(row, u); tip = onpage(C4, uu, vv) + n * (.06 + lift); a = onground("clerksit", x, z, yaw, .1 * math.sin(t * 1.6), lean, head, out=2.2, reach=.62); g = tip + n * 1.0 + nrm(C4[1] - C4[0]) * .62 + nrm(C4[3] - C4[0]) * .55
    a.hand("R", (0, 0, 0), (1, -.6, -.2), a.F.T @ nrm(tip - g) * [-1, 1, 1], a.F.T @ (-n) * [-1, 1, 1], (34, 48, 58, 64), 1, (34, 26), w=g + n * .55 + nrm(C4[1] - C4[0]) * .9 + nrm(C4[3] - C4[0]) * .7); lh = onpage(C4, -.02, .74) + n * .4; a.hand("L", (0, 0, 0), (1, -.5, -.3), (-.3, .2, 1), (.1, -.9, .2), 12, 8, w=lh - a.F @ V3(0, 0, 1.2)); a.done(); f = (a.p.P["finger1-3.R"] + a.p.P["finger2-3.R"]) / 2; return a, C4, n, tip, f
def stand_(C4, n):
    """The low wooden board that the page lies on."""
    c = np.mean(C4, 0); r, d = nrm(C4[1] - C4[0]), nrm(C4[3] - C4[0]); w, h = np.linalg.norm(C4[1] - C4[0]) + .8, np.linalg.norm(C4[3] - C4[0]) + .8; b = box(c - n * .30, (w, h, .34), "stock_l", np.stack([r, -d, n], 1)); legs = [tube([q - n * .4, V3(q[0], G, q[2])], .24, "stock_d", n=9) for q in (lerp(C4[0], C4[1], .1), lerp(C4[0], C4[1], .9), lerp(C4[3], C4[2], .1), lerp(C4[3], C4[2], .9))]; return [b] + legs
# ---------------------------------------------------------------- 29 "And when the kings of her city"
@shot(29)
def s29(t, c):
    D = dur(29); k = ease(t, 0, D); a, C4, n, tip, f = clerkat(-6.4, .5, 58, t, 1, .3 + .4 * (t / D), 4.6, (16, -10, 0)); it = [Who("clerksit", a, dict(lid=.44, knit=.2, look=(0, -.4)), t, extra=pen(tip, nrm(f - tip) + n * .6), sk="cl29", group="c", sdir=(.6, .5, .6)), Obj([m for m in stand_(C4, n)], at=np.mean(C4, 0), group="c"), Obj([rug(-4.4, 1.6, 9.5, 8.5)], at=V3(-4.4, G, -6), shadow=False)]; v = 3.0
    for i, (l, x0) in enumerate((("king1", 3.4), ("king3", 8.4), ("king4", 13.4), ("king5", 18.4))): x = x0 - 1.4 * ease(t, .2, 1.1); z = -5.0 + .5 * i; b = Act(actor(l), x, z, -64 + 24 * (i == 0)); b.torso(*idle(t, i), 0, (0, 0, 0), (-7, 0, 0), (-7 if i == 0 else -2, 0, 0)); b.stand(.12, .15 * math.sin(t * 5 + i) * (t < 1.1)); (hips(b, "L"), hips(b, "R")) if i % 2 == 0 else clasp(b); it.append(Who(l, b, dict(lid=.36, look=(0, -.1), smile=.18, arch=(.03, .03) if i == 0 else (0, 0)), t, sk=f"k29{i}", blur=.2 * (i > 0), sdir=(.6, .5, .6)))
    tx = pagetex(2.); cam = Cam((1.0 + 1.6 * k, 1.4, 41 - 2 * k), (.6 + 1.6 * k, -.6, -1), 46, roll=-1.5 + 1.5 * k); return scene(cam, yard("day", "clerk"), it, t, 40, .9, light=SUN, shadow=SH, post=lambda im, cam: im)
# ---------------------------------------------------------------- 30 "were written down,"
def writing(t, done, row, u, v0, v1, k, lift=0., z0=9.6, fov=44, blot=0., roll=0., hand=True, shade=0., uc=.52):
    """Looking down on the page, with the clerk's hand and pen."""
    R = rot(X, -90); w = 6.4; C4 = pagecorners(V3(0, G + 2.2, 0), R, w); uu, vv = penat(row, u); tip = onpage(C4, uu, vv) + V3(0, .04 + lift, 0); wr = tip + V3(1.75, 1.45, 1.55); a = Act(actor("clerksit"), 0, 0, 205); a.torso(0, 0, 0, (-6, 0, 0), (-30, 0, 0), (-30, 0, 0)); a.o = a.o + (tip + V3(4.5, 3.6, 4.0) - a.sh["upperarm01.R"]); a.torso(0, 0, 0, (-6, 0, 0), (-30, 0, 0), (-30, 0, 0)); a.stand(.1); lc = lambda v: (a.F.T @ nrm(np.asarray(v, float))) * [-1, 1, 1]; a.hand("R", (0, 0, 0), lc((.5, -.3, 1.)), lc(tip + V3(.45, .50, .35) - wr), lc((-.55, -.80, .10)), (26, 46, 62, 70), 1, (36, 30), w=wr); a.hand("L", (.4, -.6, .1), curl=20); a.done(); f = (a.p.P["finger1-3.R"] + a.p.P["finger2-3.R"]) / 2; tx = page(done) if done != int(done) else pagetex(float(done)); p = onpage(C4, uc, lerp(v0, v1, k)); cam = Cam(p + V3(-.8 + .8 * k, z0, 4.4), p + V3(0, 0, -.1), fov, roll=roll)
    def pre(im, cam):
        im = lay(matted(im, cam, C4, 1.5), cam, C4, tx)
        if blot > 0:
            q = onpage(C4, *penat(row, u)); r_ = np.random.default_rng(3); im = np.ascontiguousarray(im.astype(np.float32))
            for i in range(9): an = i * .7; d = 0 if i == 0 else r_.uniform(.35, .62) * blot; P = cam.proj((q + V3(math.cos(an) * d, 0, math.sin(an) * d))[None])[0]; cv2.circle(im, (int(P[0] * 8), int(P[1] * 8)), max(1, int((.36 if i == 0 else r_.uniform(.05, .13)) * blot * cam.f / P[2] * 8)), tuple(float(x) / 255 for x in bgr("#3a2418")), -1, cv2.LINE_AA, 3)
        return im
    M = Who("clerksit", a, dict(lid=.5), t, extra=pen(tip, nrm(f - tip), 6.0), sk="cl30", shadow=True); return cam, pre, ([M] if hand else []), C4, tip
@shot(30)
def s30(t, c):
    D = dur(30); u = min(1., .10 + .95 * t / D); u = u - .015 * math.sin(t * 34); cam, pre, it, C4, tip = writing(t, 2 + .12 + .88 * min(1, max(0, u)), 2, min(1, max(0, u)), .30, .32, ease(t, 0, D), .03 * abs(math.sin(t * 26)), 9.4, 46, roll=3); return scene(cam, FLATTEX(), it, t, 10, .5, pre=pre)

# ---------------------------------------------------------------- 31 "Amina wasn't there."
@shot(31)
def s31(t, c):
    D = dur(31); w = min(1, t / .85); k = ease(t, .55, 1.3); up = ease(t, .82, 1.1); cam, pre, it, C4, tip = writing(t, 4 + min(.999, .30 + .70 * w) if w < 1 else 5., 4, min(1, .20 + .80 * w), .52, .485, k, .02 * abs(math.sin(t * 26)) + 3.5 * up, 9.8 - 2.6 * k, 46, roll=3 - 4 * k, hand=True); it[0].p.solve() if False else None; return scene(cam, FLATTEX(), it if up < .98 else [], t, 10, .5, pre=pre)

# ================================================================ F: today, the question, the walls
def can(c, k=1., yaw=0.):
    """A yellow plastic water can."""
    R = rot(Y, yaw); c = np.asarray(c, float); b = box(c + R @ V3(0, 1.25, 0) * k, np.array([1.5, 2.3, .95]) * k, "gold", R, taper=.94); return [b, tube([c + R @ (V3(-.5, 2.4, 0) * k), c + R @ (V3(-.35, 2.95, 0) * k), c + R @ (V3(.30, 2.95, 0) * k), c + R @ (V3(.45, 2.4, 0) * k)], .16 * k, "gold", n=8), tube([c + R @ (V3(.55, 2.3, 0) * k), c + R @ (V3(.62, 2.9, 0) * k)], .24 * k, "red_", n=9)]
# ---------------------------------------------------------------- 32 "But people there still have a name"
@shot(32)
def s32(t, c):
    D = dur(32); k = t / D; it = []; v = 6.2
    for i, (l, x0, z, y, sp) in enumerate((("ct2", 3.0, 0.4, -82, 1.), ("kid1", 8.4, 1.6, -84, 1.02), ("kid3", 12.8, -1.6, -82, 1.04))):
        a = walk(actor(l), v * t * sp, x0, z, y, arms="R", cadence=.3 * i, head=(-6 if i else 0, (18 if i else -16), 0)); ex = []; pt = ease(t, .45, .85)
        if i == 0: a.hand("L", lerp((.30, -.80, .15), (.78, .20, .52), pt), (1, -.3, -.4), lerp((0, -1, .2), (.55, .35, .8), pt), (0, -.9, .4), (6, lerp(20, 66, pt), lerp(24, 70, pt), lerp(28, 74, pt)), 0, (30, 22))
        elif i == 2: g_ = a.shoulder("L") + a.F @ V3(.75, -4.6, .2); a.grip("L", g_, a.F @ Z, (0, 1, 0), pole=(1, -.2, -.6), world=True); ex = can(g_ - V3(0, 2.9, 0), 1.0, y + 90)
        else: down(a, "L")
        it.append(Who(l, a, dict(lid=.29, smile=.3 if i else .15, look=(.3 if i else 0, .2), open=.22 * said(t, ((.1, .3), (.5, .8), (.95, 1.2), (1.35, 1.6))) if i == 0 else 0), t, extra=ex, sk=f"p32{i}", sdir=(.6, .5, .6)))
    cam = Cam((4.6 - 6.0 * k, -.4, 46), (3.4 - 6.0 * k, 3.4, -10), 47, roll=1.5 - 1.5 * k); return scene(cam, ruins("day"), it, t, 44, .8, light=SUN, shadow=SH)
# ---------------------------------------------------------------- 33 "for the old walls."
@shot(33)
def s33(t, c):
    D = dur(33); k = ease(t, -.2, D + .2); P = [(-150 + 30 * i, -40 - 5.5 * i + 6 * math.sin(i * 1.1)) for i in range(16)]; bg = ruins("day", "long", P, 40., plants=(("acacia", 90, -30, 40, 3), ("tree", 150, -80, 30, 5), ("tree", 30, -108, 30, 6))); a = Act(actor("kid1"), 6.4, -16.0, 166); a.torso(*idle(t), 0, (0, 0, 0), (-4, 0, 0), (-20, 0, 0)); a.stand(.1); down(a, "L"); a.hand("R", (.22, .10, .84), (1, -.4, -.3), (0, .15, 1), (0, 0, 1), 8, 7)
    cam = Cam((-16 + 14 * k, -3.6 + 3.4 * k, 20), (8 + 8 * k, 9 + 2 * k, -60), 52, roll=-2 + 2 * k); return scene(cam, bg, [Who("kid1", a, {}, t, sk="p33")], t, 46, .8, light=SUN, shadow=SH, post=lambda im, cam: birds(im, cam, t, 6, 6, (30, 90, -260), (.20, .24, .28)))
# ---------------------------------------------------------------- 34 "Ganuwar Amina."
@shot(34)
def s34(t, c):
    D = dur(34); k = ease(t, 0, D); sp = said(t, ((.06, .22), (.24, .38), (.40, .60), (.68, .80), (.82, 1.0), (1.02, 1.2))); a = Act(actor("ct2"), -2.4, -1.0, 34); a.torso(*idle(t), 0, (0, 0, 0), (6, 0, 0), (8, 6, 3 * math.sin(t * 3))); a.stand(.1); a.hand("L", (.10, -.18, .56), (1, -.6, -.2), (-.4, .75, .4), (.2, -.3, 1), 14, 6); down(a, "R"); M = Who("ct2", a, dict(lid=.30, smile=.35, open=.34 * sp, round=.25, look=(.20, -.18), brow=.02), t, sk="p34", sdir=(.6, .5, .6)); it = [M]
    for i, (l, x, z, y) in enumerate((("kid1", 3.6, 1.6, -48), ("kid3", 7.2, -1.0, -58))): b = Act(actor(l), x, z, y); b.torso(*idle(t, i), 0, (0, 0, 0), (0, 0, 0), (-16, 4, 0)); b.stand(.1); tochest(b, "L") if i == 0 else down(b, "L"); down(b, "R"); it.append(Who(l, b, dict(lid=.24, smile=.45, open=.26 * said(t, ((.86, 1.02), (1.06, 1.2), (1.24, 1.42))), look=(.1, .35)), t, sk=f"k34{i}", sdir=(.6, .5, .6)))
    cam = Cam((1.0 - .6 * k, 1.6, 27 - 2.5 * k), (.9, 1.0, 0), 45, roll=1.5 - 1.5 * k); return scene(cam, ruins("day"), it, t, 25, 1.4, light=SUN, shadow=SH)
# ---------------------------------------------------------------- 35 "Amina's walls."
@shot(35)
def s35(t, c):
    D = dur(35); k = t / D; x = -30 + 27 * t; top = 26.; P = [(-300 + 50 * i, -62) for i in range(13)]; bg = place("crest", "dusk", [lambda: made("dusk", 5, (wall, P, 15.6, 6.))], (("acacia", 74, -30, 40, 3), ("bare", -78, -40, 36, 2)), keep=lambda x, z: z > -52 or z < -80); it = []
    for i, (l, co, cl) in enumerate((("aminawar", 3, "blue"), ("ride1", 0, "black"), ("ride3", 2, "gold"))): p = horse_run(24 * t, x - 24 * t - 27 * i, -61.4, 90, t, i); V_ = V3(0, top - .8, 0); [setattr(p, "V", p.V + V_)]; p.P = {q: w + V_ for q, w in p.P.items()}; it += rider(l, p, co, cl, t, .9, "up" if i == 0 else "lance", 8, dict(lid=.3), i, tag="35", grade=(.42, .22, .34), sdir=(0, .3, -1.))
    cam = Cam((-12 + 16 * k, -4.0, 26), (-6 + 14 * k, 14.5, -60), 50, roll=-2 + 2 * k); return scene(cam, bg, it, t, 86, .6, light=None, pre=lambda im, cam: rays(im, cam, V3(6, 96, -300), t, .30))
# ---------------------------------------------------------------- 36 "So who left her out?"
@shot(36)
def s36(t, c):
    D = dur(36); k = ease(t, 0, D); g = ease(t, .30, .62); a, C4, n, tip, f = clerkat(0, 0, 8, t, 3, .25, 5.0, (20 - 22 * g, -8 + 12 * g, 0), lift=.6 * g, lean=20 - 6 * g); a.done(); hd = a.sh["head"]; M = Who("clerksit", a, dict(lid=.40 - .16 * g + .8 * bump(t, .34, .05), look=(.55 * math.sin(max(0, t - .7) * 7) * (t > .7), -.45 * (1 - g) + .05), brow=.05 * g, knit=-.35 * g, smile=-.2), t, extra=pen(tip, nrm(f - tip) + n * .6), sk="cl36", group="c", sdir=(.6, .5, .6))
    it = [M, Obj(stand_(C4, n), at=np.mean(C4, 0), group="c"), Obj([rug(0, 2.4, 9.5, 9.)], at=V3(0, G, -6), shadow=False)]; cam = Cam((2.4 - 1.8 * k, 1.4 - .6 * k, 25 - 6 * k), (.2, -2.8 + 1.2 * k, 1), 42, roll=-2 + 2 * k); return scene(cam, yard("dusk", "clerk"), it, t, 20, 1.4, light=(.4, .5, .35), shadow=LOWSUN)
# ---------------------------------------------------------------- 37 "And why?"
@shot(37)
def s37(t, c):
    D = dur(37); k = ease(t, 0, D); th = .455; u = max(0, t - .22); cam, pre, it, C4, tip = writing(t, 9., 3, .30 + .01 * math.sin(t * 5), .485, .485, 0, 1.7, 7.6 - .9 * k, 42, blot=max(.55, pop(t, th, th + .16)) if t > th else 0., roll=-2 + 2 * k, uc=.56); q = onpage(C4, *penat(3, .30)); y = tip[1] - 34 * u * u
    if .16 < t < th and y > q[1]: it.append(Obj([ball((q[0], max(y, q[1] + .2), q[2]), .17, "inkb", (1, 1.35, 1), n=12)], at=V3(q[0], y, q[2]), shadow=False))
    return scene(cam, FLATTEX(), it, t, 9, .5, pre=pre)
# ---------------------------------------------------------------- 38 "The list forgot her."
@shot(38)
def s38(t, c):
    D = dur(38); k = t / D; it = []; u = ease(t, .05, .30); pt = lambda s: V3(-3.4 + 7.5 * s + 2.2 * math.sin(s * 5), -3.8 + 9.5 * s + 1.4 * math.sin(s * 6), 3.6 - 9 * s + 3 * math.sin(s * 3)); s_ = max(0, t - .10); R = euler(-60 + 150 * s_ + 24 * math.sin(s_ * 8), 40 * s_ + 30 * math.sin(s_ * 5), 34 * math.sin(s_ * 6)); it.append(Obj([sheet(pt(s_), R, 4.6, 7.0, .55 * u, t)], at=pt(s_)))
    a = onground("clerksit", -4.6, -3.0, 30, .1, 10 - 12 * u, (-22 * u, 16 * u, 0), out=2.2, reach=.62); [a.hand(S, lerp((.10, -.4, .6), (.35 + .2 * (S == "L"), .42, .62), u), (1, -.4, -.3), lerp((0, -.2, 1), (.1, 1, .4), u), (0, -.2, 1), 14, 9) for S in "LR"]; it.append(Who("clerksit", a, shock(.4 * u, look=(.35, .4)), t, sk="cl38", sdir=(.6, .5, .6), extra=[ball(a.o * [1, 0, 1] + a.F @ V3(.1, 0, .75) + V3(0, G + 1.72, 0), 1., "cot_m", (1.75, 1.2, 1.45), a.F)])); it.append(Obj([rug(-3.6, -1.6, 9.5, 8.5)], at=V3(-3.6, G, -8), shadow=False))
    leaf = [(V3(-9 + 26 * ((t * .8 + i * .17) % 1), -5 + 9 * ((i * .37) % 1) + math.sin(t * 5 + i), -3 + 8 * ((i * .61) % 1)), i) for i in range(9)]; cam = Cam((1.0 - .6 * k, .6 + 1.6 * k, 34), (.2, .4 + 2.4 * k, 0), 47, roll=2 - 4 * k); return scene(cam, yard("day", "clerk"), it, t, 32, 1.0, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, [(-8 + 20 * q, 1 - 5 * ((i * .3) % 1), q * .8, i) for i in range(8) for q in [((t * 1.3 + i / 8) % 1)]], "#e6b878"))
# ---------------------------------------------------------------- 39 "The walls didn't." and round again
@shot(39)
def s39(t, c):
    D = dur(39); v = 58.; T = t - D; d = v * T; it = []; dp = []; e = ease(t, .75, D + .02); k = 1 - ease(t, 1.15, D + .0)
    for i, (l, co, cl, dx, dz, sd) in enumerate((("aminawar", 3, "blue", 0, 0, 0), ("ride1", 0, "black", -25, -17, 1), ("ride3", 2, "gold", -34, 7.5, 2), ("ride2", 1, "cream", -49, -9, 3), ("ride4", 4, "red", -3, -33, 4))):
        M = i == 0; p = horse_run(d + sd * 5.3, dx - sd * 5.3, dz, 90, T, sd); it += rider(l, p, co, cl, T, 1., "up" if M else "lance", 13 if M else 9, dict(lid=.24, knit=.6, look=(.25 * (1 - k) if M else 0, 0), open=0., smile=.10 if M else 0, brow=-.01) if M else dict(lid=.30, knit=.5), sd, blur=0 if M else .5, tag="1", head=(-6, -22 + 14 * k, 0) if M else (-6, 0, 0), sdir=(.9, .7, .8) if M else None); dp += dustrun(p, t, 5, sd)
    A_, B_ = V3(d + 13 - 15 * k, 9.0 - 3.0 * k, 22 + 54 * k), V3(d + 1.4 - 6 * k, 10.6 - 5.4 * k, 0); w = 1 - ease(t, .35, 1.35); A_ = lerp(A_, V3(d + 26, -5.5, 64), w); B_ = lerp(B_, V3(d + 40, 13, -190), w); cam = Cam(A_, B_, (40 + 5 * k) * (1 - w) + 25 * w, roll=-3 + 3 * k); s_ = t; q = V3(d + 36 - 14 * s_ - 9 * s_ * s_, 3.5 - 6.5 * s_ + 1.2 * math.sin(s_ * 6), 8); it.append(Obj([sheet(q, euler(30 + 260 * t, 60 * t, 50 * math.sin(t * 5)), 4.6, 7.0, .6, t)], at=q)) if t < 1.0 else None
    return scene(cam, place("run", "day", [RUNWALL], (("acacia", 60, -110, 40, 1), ("acacia", 210, -120, 44, 2), ("tree", 330, -100, 30, 3)), bushes=700, keep=lambda x, z: z < -52 or z > 18), it, t, 50, .9, light=SUN, shadow=SH, mid=lambda im, cam: dust(im, cam, dp, "#e6b878"))
