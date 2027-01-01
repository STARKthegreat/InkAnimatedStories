"""The shots. Times inside a shot are seconds since its cut."""
from inkedkit import *
from inkedkit import mh
from sets import *
from things import *
from headgear import HEADGEAR

def idle(t, s=0., amt=1.): return .06 * amt * math.sin(t * 2.3 + s), .05 * amt * math.sin(t * 2.3 + s)
def bump(t, a, w=.06): return math.exp(-((t - a) / w) ** 2)
def said(t, W): return max([0.] + [math.sin(math.pi * (t - a) / (b - a)) for a, b in W if a <= t < b])
class Who(Fig):
    """A Fig that puts on its turban or its hair ornaments."""
    def __init__(s, look, a, ex=None, t=0., extra=(), **k):
        a.done(); s.t = t; e = list(extra)
        if look in HEADGEAR: e += HEADGEAR[look](a.p, t)
        super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=e, **k)
def scene(cam, bg, items, t, focus=26., blur=.8, **k): return dict(cam=cam, bg=lambda c: bg.render(c, focus=focus, blur=blur, t=t), items=items, **k)
def chain_(*f):
    def g(im, cam):
        for q in f: im = q(im, cam) if q else im
        return im
    return g
SUN = (.45, .75, .55); SH = dict(blur=4, dark=.42, col="#2a2f4a"); LOWSUN = dict(blur=5, dark=.48, col="#2a1f38"); MOON = dict(blur=5, dark=.5, col="#050b1c"); LAMPSH = dict(blur=7, dark=.42, col="#1c1430")
NG = (.62, .74, .98); DG = (1.0, .84, .76); GG = (1.05, .98, .88); IN = (1.0, .92, .82); INN = (1.04, .84, .66)       # moonlight, dusk, late sun, a lit room, a room at night

# ---------------------------------------------------------------- shared staging
def down(a, S, k=1.): return a.hand(S, (.25, -.84, .08), curl=26)
def hips(a, S): return a.hand(S, (.46, -.52, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44)
def tochest(a, S, up=-.34): return a.hand(S, (-.18, up, .42), (1, -.6, -.2), (-.8, .25, .3), (.2, -.2, 1), 14, 3)
def clasp(a): a.hand("L", (-.02, -.60, .40), (1, -.4, -.3), (-.85, -.25, .4), (.3, .3, .8), 24, 2); return a.hand("R", (.02, -.62, .44), (1, -.4, -.3), (-.85, -.25, .4), (.3, .3, .8), 24, 2)
def stander(look, x, z, yaw, t, s=0, arms="down", ex=None, head=(0, 0, 0), lean=0., crouch=0., extra=(), **k):
    a = Act(actor(look), x, z, yaw); br, dr = idle(t, s * 1.7); a.torso(br, dr + crouch, 0, (0, 0, 0), (lean, 0, 0), head); a.stand(.12, .3 + .2 * (s % 2))
    if callable(arms): extra = list(extra) + list(arms(a) or [])
    elif arms == "hips": hips(a, "L"); hips(a, "R")
    elif arms == "clasp": clasp(a)
    elif arms == "chest": tochest(a, "L"); down(a, "R")
    else: down(a, "L"); down(a, "R")
    return Who(look, a, dict(dict(lid=.27), **(ex or {})), t, extra=extra, sk=k.pop("sk", f"{look}{x:.0f}{z:.0f}"), **k)
def birds(im, cam, t, n=7, seed=2, at=(0, 60, -400), col=(.16, .20, .24)):
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n): u = r.random(4); p = np.asarray(at, float) + V3((u[0] - .5) * 130 + 26 * t, (u[1] - .5) * 46 + 3 * math.sin(t + i), 60 * u[2]); q = cam.proj(p[None])[0]; s = 7. * (.7 + .6 * u[3]) * cam.f / q[2]; f = .55 * math.sin(t * 11 + i * 2); P = catmull(np.array([(-1, -f), (-.45, -.32 - .3 * f), (0, 0), (.45, -.32 - .3 * f), (1, -f)]), 5) * s + q[:2]; cv2.polylines(im, [np.round(P * 16).astype(np.int32)], False, col, 5, cv2.LINE_AA, 4)
    return im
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

def sitter(look, x, z, yaw, seat=4.4, reach=0., apart=.7, br=0., dr=0., chest=(0, 0, 0), head=(0, 0, 0), fwd=0.):
    """Somebody sitting with both feet on the floor. seat: how high the seat is."""
    a = Act(actor(look), x, z, yaw); hy = G + seat + 1.15; a.torso(br, a.hipy - hy + dr, fwd, (0, 0, 0), chest, head)
    for S, sx in (("L", 1), ("R", -1)): a.foot(S, yaw=12, pole=(.12, .7, 1), w=a.o * [1, 0, 1] + a.F @ V3(sx * (a.fx + apart), 0, a.Lt * (1.0 + reach)) + V3(0, a.ank, 0))
    return a
def lit(p, at, top=(1.12, .94, .74), low=(.52, .48, .72), r=16.): d = np.linalg.norm(np.asarray(p, float) - np.asarray(at, float)); k = 1 / (1 + (d / r) ** 2); return tuple(np.array(low) + (np.array(top) - low) * k)
def ribbon(im, cam, P, t, u=1., col="#ffe9b0", w=.34, seed=0):
    """A song you can see: two strands of light that wind round each other along a path."""
    P = catmull(np.asarray(P, float), 16); n = len(P); q = cam.proj(P); m = np.zeros((H // 2, W // 2), np.float32); s = np.linspace(0, 1, n); e = max(2, int(n * np.clip(u, 0, 1))); im = np.ascontiguousarray(im).astype(np.float32); d = np.gradient(q[:, :2], axis=0); nn = np.c_[-d[:, 1], d[:, 0]] / (np.linalg.norm(d, axis=1)[:, None] + 1e-6); c = np.array(bgr(col), np.float32) / 255
    for sg in (-1, 1):
        k = cam.f / np.maximum(q[:, 2], 1); L = q[:, :2] + nn * (sg * np.sin(s * 17 - t * 5) * .62 * np.sin(np.pi * np.clip(s * 1.04, 0, 1)) ** .6)[:, None] * k[:, None]; wd = w * k * (.25 + .75 * np.abs(np.cos(s * 17 - t * 5 + .5))) * np.clip(s * 9, .15, 1) * np.clip((e / n - s) * 9 + .15, .1, 1) * .5; A = np.r_[L[:e] + nn[:e] * wd[:e, None], (L[:e] - nn[:e] * wd[:e, None])[::-1]]
        cv2.fillPoly(m, [np.round(A / 2 * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); cv2.fillPoly(im, [np.round(A * 16).astype(np.int32)], tuple(map(float, c)), cv2.LINE_AA, 4); cv2.polylines(im, [np.round(A * 16).astype(np.int32)], True, tuple(map(float, c * [.35, .5, .75])), 3, cv2.LINE_AA, 4)
    g = cv2.resize(cv2.GaussianBlur(m, (0, 0), 16), (W, H))[..., None]; return np.clip(im + g * .55 * c * [.5, .8, 1.], 0, 1)
def spark(im, cam, at, t, n=12, seed=1, k=1., col="#ffd98a"):
    """Short bright strokes thrown from a point. t: seconds since they started."""
    if not 0 <= t < .3: return im
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(at, float)[None])[0]; p = cam.f / q[2] * k; r = np.random.default_rng(seed); c = tuple(float(v) / 255 for v in bgr(col))
    for i in range(n): a = r.uniform(0, 6.283); v = r.uniform(5, 13); d = np.array([math.cos(a), math.sin(a) - .3]); g = np.array([0, 16.]); f = lambda s: q[:2] + (d * v * s + g * s * s) * p; s0, s1 = max(0, t - .05), t; cv2.line(im, tuple(int(z * 8) for z in f(s0)), tuple(int(z * 8) for z in f(s1)), c, max(2, int(p * .07 * (1.2 - t * 3))), cv2.LINE_AA, 3)
    return im
def glint(im, cam, at, amt, r=1.2, col="#fff4d0", rot_=0.):
    """A four-pointed flash of light."""
    if amt <= .02: return im
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(at, float)[None])[0]; p = cam.f / q[2] * r * amt; th = np.arange(8) * math.pi / 4 + rot_; R_ = np.where(np.arange(8) % 2 == 0, 1., .13); P = q[:2] + np.c_[np.cos(th), np.sin(th)] * (R_ * p)[:, None]; m = np.zeros((H // 4, W // 4), np.float32); cv2.circle(m, (int(q[0] / 4), int(q[1] / 4)), max(1, int(p * .30 / 4)), 1., -1); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), max(1, p * .16 / 4)), (W, H))[..., None]; im = np.clip(im + m * .8, 0, 1); cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], tuple(float(v) / 255 for v in bgr(col)), cv2.LINE_AA, 4); return im
def coralwall(c, s, courses=None):
    """A piece of wall: blocks of coral stone."""
    w, h, d = s; m = box(c, s, "coral"); n = courses or max(1, round(h / 1.9)); nu = lambda k: max(1, round((w if k in (0, 1, 4, 5) else d) / 3.4)); NU = np.array([nu(k) for k in range(6)])
    def pt(a): v = a[:, 1] * n; row = np.floor(v); k = np.clip(np.round(a[:, 2]).astype(int), 0, 5); u = a[:, 0] * NU[k] + .5 * (row % 2) + .11 * np.sin(row * 5 + c[0]); return np.where((np.abs((u % 1) - .5) > .462) | (np.abs((v % 1) - .5) > .435), ID["coral_d"], ID["coral"])
    m.paint = pt; m.edges = [ID["coral_d"]]; return m

# ================================================================ A: the hook
def dead(t, x=0., z=0., yaw=0., look="archer", pull=1., **k):
    a, m = archer(look, x, z, yaw, pull, head=(12, 0, 4), **k); drawing(a); return a, m
WELL = (-8.5, -9.)
def wellobj(x=WELL[0], z=WELL[1], **k): return Obj(well(x, z), at=V3(x, G + 2, z), **k)
# ---------------------------------------------------------------- 1 "This man has been dead"
@shot(1)
def s1(t, c):
    D = dur(1); k = ease(t, 0, D + .5); a, m = dead(t, -1.2, 0, 44); M = Who("archer", a, dict(lid=.60, look=(0, -.35)), t, extra=m, sk="l1", grade=GG, sdir=(-.7, .4, .5)); cam = Cam((6.5 - 3.5 * k, -5.4 + 1.2 * k, 36 - 7.5 * k), (1.4 - 1.6 * k, .4 + 2.0 * k, 0), 46, roll=-3 + 3 * k)
    return scene(cam, swahili("gold"), [wellobj(-9.5, -10, grade=GG), M], t, 36, 1., light=(-.6, .45, .4), shadow=LOWSUN, pre=lambda im, cam: birds(im, cam, t, 5, 5, (-20, 90, -300)))

# ---------------------------------------------------------------- 2 "for three days."
@shot(2)
def s2(t, c):
    D = dur(2); k = ease(t, 0, D); a, m = dead(t, 0, 0, 62); land = ease(t, 0, .34); a.p.solve(); P = a.p.at("head", (0, 1.52, -.1)); at = P + (1 - land) * V3(-5, 7, 3); cr = Crow(at, 40, look=-30 + 64 * ease(t, .62, .74) - 38 * ease(t, 1.2, 1.3), nod=.8 * bump(t, .52, .06) + .9 * bump(t, .98, .05) + .9 * bump(t, 1.12, .05), flap=1 - ease(t, .26, .5), beat=t * 34, k=.86)
    M = Who("archer", a, dict(lid=.62, look=(0, -.35)), t, extra=m, sk="l2", grade=GG, sdir=(-.7, .4, .5), group="g"); cr.group = "g"; h = a.nk; cam = Cam(h + V3(3.2 + 1.2 * k, .2 + .5 * k, 23 - 2.5 * k), h + V3(1.6 - .4 * k, .9, 0), 42, roll=2 - 2 * k)
    return scene(cam, swahili("gold"), [M, cr], t, 23, 1.2, light=(-.6, .45, .4), shadow=LOWSUN)

# ---------------------------------------------------------------- 3 "And the whole town"
def scared(o=0., **k): return dict(dict(lid=.10, brow=.07, knit=-.5, open=o, round=.5, look=(0, 0)), **k)
@shot(3)
def s3(t, c):
    D = dur(3); k = ease(t, 0, D); dk = bump(t, .78, .10); it = []; up = lambda i: 1 - ease(t, -.1 + i * .07, .16 + i * .07); yy = G + 7.3
    for i, (l, x, z, y, cr_, o) in enumerate([("mzee", -3.9, -7, 8, -.6, .1), ("bibi", 4.6, -6.5, -10, -1.6, .35), ("binti", -.4, -3.4, 4, 1.8, .15), ("fundi", -5.3, -1.6, 14, 3.4, .3), ("mtoto", 5.2, -1.4, -8, .6, .2)]):
        q = cr_ + 5.5 * up(i) + 1.0 * dk; a = Act(actor(l), x, z, y); a.torso(.10 * math.sin(t * 24 + i), q, 0, (0, 0, 0), (6, 0, 0), (-4, 3 * math.sin(t * 3 + i), 0)); a.stand(.2, .2)
        for S, sx in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.6, -.3), (-.1, .55, 1), (0, .9, -.5), 30, 4, w=V3(x + sx * 1.7, yy + .1 - 5 * up(i), 2.4)) if i > 1 else down(a, S)
        it.append(Who(l, a, scared(o + .15 * dk, look=(.10 * math.sin(t * 5), 0)), t, sk=f"t3{l}", grade=GG, group="c"))
    wl = Obj([coralwall((0, G + 3.2, 4.0), (40, 6.4, 2.4)), box((0, yy - .4, 4.0), (40.4, .8, 3.0), "coral")], at=V3(0, G + 4, 4), group="c", grade=GG); cam = Cam((1.0 - 1.4 * k, 3.2, 31 - 2.5 * k), (0, 1.5, 0), 42, roll=-1.5 + 2 * k)
    return scene(cam, swahili("gold", "back", palms=((-16, -40, 54), (24, -60, 60))), it + [wl], t, 28, 1.1, light=(-.5, .6, .5), shadow=LOWSUN)

# ---------------------------------------------------------------- 4 "is still too scared to go near him."
@shot(4)
def s4(t, c):
    D = dur(4); k = ease(t, 0, D); a, m = dead(t, 4.6, 6.5, 188); M = Who("archer", a, {}, t, extra=m, sk="l4", grade=GG, blur=.6); th = 1.28; bk = V3(-3.4, G, -17.0)
    if t < th: d = 6.0 * ease(t, -.3, 1.2); b = walk(actor("fundi"), d, -5.2, -26.0, 8, step=3.2, arms="R", lean=-7, clench=20); b.hand("L", (.30, -.60, .40), (1, -.3, -.5), (0, -.6, 1), (1, 0, .2), 58, 0, (36, 26)); e = scared(.10, look=(.15, 0)); F_ = Who("fundi", b, e, t, sk="f4", grade=GG, extra=()); hp = b.shoulder("L") + b.L2W("L", (.30, -.70, .52)) * b.La; bu = bucket(hp[0], hp[2], hp[1] - 2.8 - G, .95)
    else: u = t - th; b = run(actor("fundi"), 15 * u, -4.4, -20.2, 186, step=8.5, lean=10); F_ = Who("fundi", b, scared(.5), t, sk="f4", grade=GG); y = max(0., 3.4 - 26 * u * u) + max(0, .8 * math.sin(max(0, u - .36) * 9)) * math.exp(-u * 3) * (u > .36); bu = bucket(-3.7 + 1.2 * min(u, .5), -19.0, y, .95, rot(X, 92 * ease(u, 0, .36)) @ rot(Z, 40 * u))
    pe = [stander(l, x, z, y_, t, i, "chest" if i % 2 else "clasp", scared(.2), grade=GG, blur=.9, sk=f"p4{i}", crouch=.6) for i, (l, x, z, y_) in enumerate([("bibi", -13.5, -47, 12), ("binti", -8.5, -50, 6), ("mzee", 10.8, -48, -10), ("mtoto", 15, -46, -14)])]
    cam = Cam((-1.6 + .8 * k, 5.4 - .4 * k, 33 - 1.5 * k), (-.2, -.6, -8), 44, roll=1.5 - 1.5 * k); return scene(cam, swahili("gold"), pe + [wellobj(-9.4, -13, grade=GG), F_, Obj(bu, at=V3(-3.6, G + 2, -19), grade=GG), M], t, 46, .8, light=(-.6, .45, .4), shadow=LOWSUN, post=lambda im, cam: slashes(im, cam, b.p.at("head", (0, 2.6, 0)), t - th, 9, 3, 1.6, 3.6))

# ================================================================ B: who he was
# ---------------------------------------------------------------- 5 "On the Swahili coast,"
FRONT = [(-44, -66, dict(w=38, d=26, h=27, yaw=6, seed=1, door=4)), (-4, -72, dict(w=36, d=28, h=34, yaw=0, seed=3, door=0, arch=True, floors=3)), (34, -64, dict(w=34, d=26, h=26, yaw=-6, seed=2, door=-5, arch=True)), (74, -74, dict(w=38, d=28, h=30, yaw=-8, seed=5, door=3)), (-86, -80, dict(w=38, d=28, h=30, yaw=8, seed=4, door=0)), (-26, -118, dict(w=44, d=28, h=42, yaw=0, seed=6, door=None, floors=3)), (22, -120, dict(w=40, d=28, h=44, yaw=0, seed=7, door=None, floors=3)), (62, -128, dict(w=40, d=28, h=40, yaw=0, seed=8, door=None, floors=3)), (-74, -130, dict(w=42, d=28, h=40, yaw=0, seed=9, door=None, floors=3))]
@shot(5)
def s5(t, c):
    D = dur(5); k = ease(t, -.3, D + .3); cam = Cam((-16 + 12 * k, 17 - 3 * k, 118 - 9 * k), (-3 + 3 * k, 14, -60), 50, roll=1.2 - 1.2 * k); bg = swahili("day", "front", FRONT, palms=((-22, -50, 52), (15, -48, 56), (53, -52, 54), (-66, -54, 58), (4, -96, 62), (-50, -100, 64), (44, -100, 62)), water=lambda X_, Z_: Z_ + 32 + 3 * np.sin(X_ * .05), hill=.10, bushes=0)
    return scene(cam, bg, [], t, 150, .6, mid=lambda im, cam: boats(im, cam, [(-13, 8, 1.0, 1, 1), (9.5, 27, 1.0, -1, 2), (22, -14, .62, 1, 5)], t, .12), pre=lambda im, cam: birds(im, cam, t, 8, 3, (-30, 90, -260), (.92, .95, .96)))

# ---------------------------------------------------------------- 6 "they call him Fumo Liyongo,"
def staffbow(a, S="R", up=(0, 1, 0), at=(.34, -.30, .42)):
    """The bow held upright, unstrung for the moment, its foot near the ground."""
    h, d = a.grip(S, at, up, (1, .2, .1), pole=(1, -.6, -.4)); u = nrm(np.asarray(d, float)); z = nrm(a.F @ V3(0, 0, 1) - u * float((a.F @ V3(0, 0, 1)) @ u)); m, _ = bow(h, np.stack([np.cross(u, z), u, z], 1), 0., 19., arrow=False); return m
@shot(6)
def s6(t, c):
    D = dur(6); k = ease(t, 0, D); br, dr = idle(t); a = Act(actor("liyongo"), 0, 0, -10 + 6 * k); a.torso(br, dr, 0, (0, 4, 0), (-3, 4, 0), (-2, 14 - 8 * k, 0)); a.stand(.35, .4, 16); a.fist("L", (.24, -.80, .12), n=(1, 0, .2)); m = staffbow(a)
    M = Who("liyongo", a, dict(lid=.27, knit=.10, look=(.05, 0), smile=.10 + .12 * k), t, extra=m, sk="l6", sdir=(.6, .4, .7)); cam = Cam((3.4 - 2.4 * k, -4.8 + 2.4 * k, 41 - 10 * k), (-.2, 1.6 + 3.4 * k, 0), 46, roll=-2 + 2 * k)
    return scene(cam, swahili("day"), [M], t, 33, 1., light=SUN, shadow=SH, pre=lambda im, cam: birds(im, cam, t, 6, 9, (-10, 95, -300), (.94, .96, .97)))

# ---------------------------------------------------------------- 7 "a giant"
@shot(7)
def s7(t, c):
    v = 9.; k = t / dur(7); a = walk(actor("archer"), v * t, 0, -13, 0, step=9.0, heavy=1.3, head=(2, 0, 0)); M = Who("archer", a, dict(lid=.27, smile=.15, look=(0, -.1)), t, sk="l7", sdir=(.6, .4, .7)); it = [stander(l, x, z, y, t, i, ar, dict(lid=.16, brow=.05, look=(sg * .25, .45), open=o, round=.5), head=(-hd, 0, 0), sk=f"g7{i}") for i, (l, x, z, y, ar, sg, hd, o) in enumerate([("mtoto", -5.6, 1.0, 60, "down", 1, 30, .35), ("fundi", 7.2, -4.6, -58, "chest", -1, 20, .3), ("binti", -8.4, -8.8, 58, "clasp", 1, 18, .15), ("bibi", 9.6, -12, -56, "clasp", -1, 20, .2)])]
    cam = Cam((1.2 - 1.0 * k, -5.6, 25), (0, 1.8, -8), 54, roll=2 - 3 * k); return scene(cam, swahili("day"), it + [M], t, 32, 1., light=SUN, shadow=SH)

# ---------------------------------------------------------------- 8 "and a poet."
@shot(8)
def s8(t, c):
    D = dur(8); k = ease(t, 0, D); g = .5 + .5 * math.sin(t * 3.4 - .8); br, dr = idle(t, 0, 1.5); a = Act(actor("liyongo"), 0, -4, -4); a.torso(br, dr, 0, (0, 0, 0), (-3, 6 * g, 0), (-6 + 4 * g, -8 + 14 * g, 3)); a.stand(.3, .5, 16); a.hand("L", (.62, .06 + .20 * g, .52), (1, -.5, -.3), (.55, .25, .8), (.2, .9, -.35), 10, 8); tochest(a, "R", -.30)
    M = Who("liyongo", a, dict(lid=.34 + .2 * bump(t, .7, .2), brow=.03, open=.42 * abs(math.sin(t * 7.5)) * (t < 1.35), smile=.25, look=(.1, .1)), t, sk="l8", grade=GG, sdir=(-.6, .4, .6)); it = []
    for i, (l, x, z, y) in enumerate([("binti", -7.0, 5.2, 142), ("mtoto", 6.6, 6.2, 214), ("mzee", -9.6, -6.0, 70), ("bibi", 9.4, -5.4, -66)]):
        it.append(stander(l, x, z, y, t, i, "clasp", dict(smile=.45, lid=.26), head=(-14, 0, 5 * math.sin(t * 3 + i)), grade=GG, sk=f"p8{i}", blur=.4 if z > 0 else .3))
    cam = Cam((-1.6 + 1.6 * k, .8, 37 - 2.5 * k), (0, 1.9, -3), 46, roll=1.5 - 1.5 * k); a.done(); P = [a.p.at("head", (0, -.2, 1.4)), V3(3.4, 10.4, 1), V3(6.8, 13.0, 0), V3(1.0, 15.6, -2), V3(-6.5, 13.2, -3), V3(-10.5, 15.5, -4)]
    return scene(cam, swahili("gold"), it[2:] + [M] + it[:2], t, 40, 1., light=(-.6, .45, .4), shadow=LOWSUN, post=lambda im, cam: ribbon(im, cam, P, t, ease(t, .05, 1.2)))

# ================================================================ C: the prison and the loaf
def hall(name="hall", **k): return once(("chamber", name), lambda: Chamber(**k))
def dayroom(): return hall("day", lamp=(-14., 14., 22.), reach=44., amb=.40, power=.95, cold="#6d6484", light="#ffe9c8", mat=(11., 16.))
def nightroom(at=(9., -2., 4.)): return hall(f"night{at}", lamp=at, reach=17., amb=.13, power=1.25, cold="#2b2a55", light="#ffbf7a")
def parasol(x, z, h=25., r=7.6):
    """The silk canopy that was carried over a ruler, with a golden bird on top."""
    c = V3(x, G, z); n = 48; m = lathe([(r, h - 3.4), (r * 1.02, h - 2.2), (r * .70, h - .9), (r * .34, h - .1), (.1, h + .3)], "velvet", c, n=n); m.paint = lambda a: np.where(a[:, 2] < .24, np.where(np.abs(((np.arctan2(a[:, 0], a[:, 1]) / math.pi * 12) % 1) - .5) < .24, ID["gild"], ID["gild_d"]), np.where(np.abs(((np.arctan2(a[:, 0], a[:, 1]) / math.pi * 4) % 1) - .5) < .13, ID["gild"], ID["velvet"])); m.edges = [ID["gild"], ID["gild_d"]]
    return [tube([c + V3(0, 0, 0), c + V3(0, h, 0)], .24, "gild_d", "spear", 10), m, loft([c + V3(0, h + .7, -1.4), c + V3(0, h + 1.0, -.6), c + V3(0, h + 1.5, .3), c + V3(0, h + 2.4, .7), c + V3(0, h + 2.5, 1.1), c + V3(0, h + 2.3, 1.7)], [.06, .5, .62, .34, .30, .02], [.05, .34, .60, .34, .30, .02], "gild", 16)]
# ---------------------------------------------------------------- 9 "His cousin, the Sultan of Pate,"
def sentry(look, x, z, yaw, t, s=0, **k): return stander(look, x, z, yaw, t, s, lambda a: (down(a, "L"), (lambda h, d: spear(h - d * (h[1] - G - .1) / d[1], h + d * 8.5))(*a.grip("R", (.46, -.26, .40), (.02, 1, 0), (1, .2, .1), pole=(1, -.6, -.4))))[1], dict(knit=.3, lid=.30), **k)
@shot(9)
def s9(t, c):
    D = dur(9); k = ease(t, 0, D); tp = lambda i: max(0, math.sin(t * 9 - i * .8)); a = sitter("sultan", 0, -8, 0, 4.6, head=(6 - 8 * ease(t, 1.0, 1.5), 8 - 8 * k, 0)); a.hand("L", (0, 0, 0), (1, -.4, -.5), (0, -.25, 1), (0, 1, .1), (12 + 14 * tp(0), 14 + 14 * tp(1), 18 + 14 * tp(2), 22 + 14 * tp(3)), 6, w=V3(3.1, G + 8.0, -6.6)); a.hand("R", (0, 0, 0), (1, -.6, -.4), (.25, .9, .1), (0, -.2, 1), 40, 2, w=a.sh["head"] + V3(-1.5, -1.9, 1.5))
    M = Who("sultan", a, dict(lid=.36, knit=.25, look=(0, -.10), smirk=.35), t, sk="u9", group="u", grade=IN); cam = Cam((3.0 - 2.6 * k, -2.6 + 2.0 * k, 32 - 6.5 * k), (0, 2.6 + 1.0 * k, -8), 46, roll=1.5 - 1.5 * k)
    return scene(cam, dayroom(), [Obj(parasol(0, -11.6), at=V3(0, 8, -11.6), grade=IN), Obj(throne(0, -8.6), at=V3(0, G + 6, -8.6), group="u", grade=IN), M, sentry("guard1", -9.0, -10, 14, t, 1, grade=IN), sentry("guard2", 9.2, -10, -14, t, 2, grade=IN)], t, 36, .7, light=(.5, .8, .35), shadow=LAMPSH)

# ---------------------------------------------------------------- 10 "put him in chains."
def cell(): return once("cell", lambda: Cell(base="#a59c90", cold="#262f50", light="#a9cdea"))
CELL = (.76, .86, 1.10)
@shot(10)
def s10(t, c):
    D = dur(10); k = ease(t, 0, D); th = .52; j = math.exp(-max(0, t - th) * 7) * math.sin(max(0, t - th) * 40) * (t > th); pl = ease(t, .25, th); a = Act(actor("prisoner"), 0, -4 + 1.6 * pl, 0); a.torso(.1 * j, .2, .8 * pl, (0, 0, 0), (6 + 6 * pl, 0, 2 * j), (16 - 14 * pl, 0, 0)); a.stand(.5, .6, 14); ch = []
    for S, sx in (("L", 1), ("R", -1)): a.fist(S, (.56 + .06 * pl, .10 + .34 * pl, .34 - .44 * pl), (.6, -1, -.2), (.62, .75, -.2), (0, .3, 1))
    a.p.solve(); im_ = []
    for S, sx in (("L", 1), ("R", -1)): m, cc, d = cuff(a.p, S); e = V3(sx * 16.6, 21, -10); q = cc + d * .2 + V3(sx * .5, 0, 0); im_ += [m] + chain([q, lerp(q, e, .5) - V3(0, 3.2 * (1 - pl) + .25 + .5 * abs(j), 0), e], .46, .13)
    M = Who("prisoner", a, dict(lid=.28 - .06 * pl, knit=.7 * pl, brow=-.012 * pl, look=(0, -.1 + .1 * pl), smile=-.3 * pl), t, extra=im_, sk="l10", grade=CELL, sdir=(.35, .5, .8)); cam = Cam(V3(-1.6 + 1.6 * k, -1.8, 35 - 4 * k) + jitter(t, [th], .3), (0, 4.8 + .8 * k, 0), 50, roll=-2 + 2 * k); cl = cell()
    return dict(cam=cam, bg=lambda c_: cl.render(c_, 30, .8, t), items=[M], light=(-.2, .8, -.5), shadow=MOON, post=lambda im, cam: cl.beam(im, cam, .15))

# ---------------------------------------------------------------- 11 "So he sent his mother a song,"
def jailwall(z=0., y0=6.2, y1=13.2, w=3.7):
    """The outside of the prison, with one barred window."""
    o = [coralwall((-(20 + w), 6., z), (40, 40, 2.4), 15), coralwall((20 + w, 6., z), (40, 40, 2.4), 15), coralwall((0, (y0 - 14) / 2, z), (2 * w, y0 + 14, 2.4), 9), coralwall((0, (y1 + 26) / 2, z), (2 * w, 26 - y1, 2.4), 5), box((0, y0 - .3, z + .5), (2 * w + 1.6, .9, 2.6), "coral"), box((0, y1 + .5, z + .4), (2 * w + 2.6, 1.2, 2.2), "door")]
    return o + [tube([V3(x, y0, z + .5), V3(x, y1, z + .5)], .26, "iron", "spear", 12) for x in (-3.0, -1.62, 1.62, 3.0)] + [tube([V3(-w, y, z + .5), V3(w, y, z + .5)], .20, "iron_d", "spear", 10) for y in (y0 + 2.3,)] + [box((0, 9, z - 9), (24, 24, .4), "indigo_d")]
def singer(t, amt=1.):
    a = Act(actor("prisoner"), 0, -3.6, 4); a.torso(.12 * math.sin(t * 1.6), .3, 0, (0, 0, 0), (4, 0, 0), (-4, 4 * math.sin(t * 1.4), 3)); a.stand(.3, .2); [a.hand(S, (0, 0, 0), (1, -.6, -.3), (0, 1, .25), (0, -.2, -1), (60, 64, 68, 72), 0, (34, 26), w=V3(sx * 1.62, 7.4, -1.0)) for S, sx in (("L", 1), ("R", -1))]
    return Who("prisoner", a, dict(lid=.44, brow=.03, knit=-.35, open=amt * (.18 + .30 * abs(math.sin(t * 4.2))), round=.5, look=(.1, -.2)), t, sk="l11", grade=(1.06, 1.04, 1.16), sdir=(-.3, .3, 1), group="w")
@shot(11)
def s11(t, c):
    D = dur(11); k = ease(t, 0, D); b = Act(actor("mother"), 4.3, 6.4, 214); br, dr = idle(t); b.torso(br, dr, 0, (0, 0, 0), (-3, 0, 0), (-30, 0, 4)); b.stand(.1, .3); b.hand("L", (0, 0, 0), (1, -.4, -.3), (0, 1, .2), (0, 0, 1), 8, 6, w=V3(2.6, 2.2, 1.7)); tochest(b, "R", -.34)
    cam = Cam((-5.5 + 2.0 * k, 1.4 + .5 * k, 37 - 3 * k), (.2, 3.4 + .4 * k, 0), 46, roll=-1.5 + 1.5 * k); P = [V3(.15, 9.5, .6), V3(-3.6, 11.5, 3), V3(-6.4, 7.8, 5), V3(-3.0, 4.2, 6.4), V3(1.2, 5.4, 7.2), V3(4.2, 6.6, 7.0)]
    return scene(cam, swahili("night", "jail"), [Obj(jailwall(), at=V3(0, 6, 0), grade=(.52, .62, .90), group="w", sdir=V3(-.5, .5, .7)), singer(t), Who("mother", b, {}, t, sk="m11", grade=(.72, .80, 1.02), sdir=(-.6, .4, .6))], t, 34, .5, light=(-.5, .6, -.5), shadow=MOON, post=lambda im, cam: ribbon(im, cam, P, t, ease(t, .10, 1.5), "#ffe2a0"))

# ---------------------------------------------------------------- 12 "with a message hidden inside."
@shot(12)
def s12(t, c):
    D = dur(12); k = ease(t, 0, D); g = ease(t, 1.12, 1.30); b = Act(actor("mother"), 1.5, 0, -16); br, dr = idle(t); b.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), (-6 + 7 * g, -12 + 16 * g, 9 - 9 * g)); b.stand(.1, .3); h = b.sh["head"]; b.hand("R", (0, 0, 0), (1, -.5, -.3), (.10, 1, -.05), (.6, 0, .5), (8, 12, 18, 26), 3, w=h + b.F @ V3(-2.0, -1.4, .5)); tochest(b, "L", -.40)
    M = Who("mother", b, dict(lid=.42 - .30 * g + .14 * ease(t, 1.5, 1.8), brow=.02 + .05 * g - .05 * ease(t, 1.5, 1.8), knit=-.45 + .4 * g, look=(-.35 + .30 * g + .3 * ease(t, 1.5, 1.8), .1), open=.16 * bump(t, 1.32, .12), smirk=.55 * ease(t, 1.5, 1.8), smile=.15 * ease(t, 1.5, 1.8)), t, sk="m12", grade=(.80, .86, 1.04), sdir=(-.7, .3, .6)); cam = Cam((-1.2 + 1.2 * k, 5.6, 19 - 3.0 * k), (.2, 5.4, 0), 40, roll=-1.5 + 1.5 * k)
    P = [V3(4, 14.5, -4), V3(-2.5, 12.6, -2), V3(-5.6, 10.4, 0), V3(-4.4, 7.4, 1.4), V3(-2.2, 6.4, 1.4), V3(-.7, 6.5, .9)]; w_ = Obj([coralwall((0, 6., -6), (44, 40, 2.4), 15)], at=V3(0, 6, -6), grade=(.50, .60, .90), blur=1.6)
    return scene(cam, swahili("night", "jail"), [w_, M], t, 18, .6, light=(-.4, .5, -.7), post=lambda im, cam: ribbon(im, cam, P, t, ease(t, -.3, .5), "#ffe2a0", .24))

# ---------------------------------------------------------------- 13 "Bake me bread,"
def lampat(p, k=1.): return Obj(lamp(p, k), at=np.asarray(p, float), grade=(1.1, .9, .7)), np.asarray(p, float) + V3(1.55, .75, 0) * k
def table(x, z, w=15., d=6.4, h=3.0): m = box((x, G + h - .35, z), (w, .7, d), "door"); return [m, box((x, G + h - 1.75, z + d / 2 - .35), (w - .8, 2.2, .3), "door_d")] + [box((x + sx * (w / 2 - .6), G + h / 2 - .3, z + sz * (d / 2 - .6)), (.8, h - .6, .8), "door_d") for sx in (-1, 1) for sz in (-1, 1)]
@shot(13)
def s13(t, c):
    D = dur(13); k = ease(t, 0, D); q = math.sin(t * 11.5); p = .5 + .5 * q; b = Act(actor("mother"), -.4, -3.0, 6); b.sink(1., -(b.Ls * .93 + 2.)); b.torso(0, 0, .5 + .5 * p, (0, 0, 0), (18 + 12 * p, 0, 0), (12 + 4 * p, 0, 0)); b.foot("L", .2, 0, 6); b.foot("R", .2, 0, 10); T0 = G + 3.0; dc = V3(-.4, T0, 2.2)
    for S, sx in (("L", 1), ("R", -1)): b.hand(S, (0, 0, 0), (1, .1, -.5), (-.25, -.45, 1), (0, 1, .4), (24, 28, 32, 36), 5, w=dc + V3(sx * .75, 1.55 - .45 * p, -.7 + .5 * p))
    dg = ball(dc + V3(0, .75 - .15 * p, .1), 1.75, "dough", (1.25 + .12 * p, .62 - .14 * p, .95 + .1 * p), dark="dough_d", f=1.7); lo, wk = lampat(V3(6.2, T0, 1.0), .9); M = Who("mother", b, dict(lid=.36, look=(.1, -.5), smirk=.3, smile=.12), t, sk="m13", grade=(1.06, .88, .72), sdir=(.8, .2, .5), group="t")
    ob = Obj(table(0, 1.6) + [dg, loaf((-5.4, T0, 1.0), .82, 1), loaf((-4.6, T0, 3.3), .80, 5), loaf((-5.0, T0 + 1.35, 2.0), .78, 8), loaf((4.4, T0, 3.4), .82, 3)], at=V3(0, T0, 2), group="t", grade=(1.06, .88, .72), sdir=V3(.8, .5, .4)); cam = Cam((2.6 - 1.4 * k, 1.8 + .4 * k, 26 - 2.0 * k), (.1, -2.0, 0), 44, roll=1.5 - 1.5 * k)
    return scene(cam, nightroom(), [M, ob, lo], t, 27, .9, light=(-.7, .7, -.3), shadow=LAMPSH, post=chain_(lambda im, cam: lampglow(im, cam, [wk], 5, .5, "#ffb45a", 2.2), lambda im, cam: wick(im, cam, wk, t, .9)))

# ---------------------------------------------------------------- 14 "and put a file in it."
@shot(14)
def s14(t, c):
    D = dur(14); k = ease(t, 0, D); T0 = G + 3.0; dc = V3(0, T0, 2.6); g = ease(t, .05, .40); s_ = ease(t, .46, .95); y = 4.3 - .7 * g - 3.1 * s_; tip = dc + V3(-1.7 * (1 - s_), y - 2.2, .3); b = Act(actor("mother"), -.4, -3.0, 6); b.sink(1., -(b.Ls * .93 + 2.)); b.torso(0, 0, .8, (0, 0, 0), (26, 0, 0), (18, 0, 0)); b.foot("L", .2, 0, 6); b.foot("R", .2, 0, 10); top = tip + V3(0, 4.4, 0)
    b.grip("R", tip + V3(0, 3.45, 0), (0, 1, 0), (-.3, .1, 1), pole=(1, .1, -.5), world=True); b.hand("L", (0, 0, 0), (1, .1, -.5), (-.75, -.45, .5), (.35, .8, .5), (22, 26, 30, 34), 5, w=dc + V3(2.75, 1.15, -.6)); sq = .12 * s_ * (1 - s_) * 4
    f = fil(tip, (0, 1, 0), 4.6, .95, V3(.25, 0, 1))[0]; dg = ball(dc + V3(0, .85, 0), 2.05, "dough", (1.22 + sq, .60 - sq * .5, 1.02), dark="dough_d", f=1.5); M = Who("mother", b, dict(lid=.36, look=(0, -.6)), t, sk="m14", grade=(1.06, .88, .72), sdir=(.8, .3, .5), group="t"); ob = Obj(table(0, 1.6) + [dg, f, loaf((-5.6, T0, 1.2), .82, 1), loaf((5.4, T0, 1.6), .82, 3)], at=V3(0, T0, 2), group="t", grade=(1.06, .88, .72), sdir=V3(.8, .5, .4))
    cam = Cam((1.0 - .8 * k, T0 + 6.4, 20.5 - 2.0 * k), (0, T0 + 3.4, 1.0), 42, roll=-2 + 2 * k); return scene(cam, nightroom(), [M, ob], t, 16, 1.2, light=(-.7, .7, -.3), shadow=LAMPSH, post=lambda im, cam: glint(im, cam, top - V3(0, .8, -.4), bump(t, .40, .09), 1.6))

# ---------------------------------------------------------------- 15 "While the town danced,"
def fireat(im, cam, at, t, h=4.4, w=1.7, seed=0):
    """A drawn fire with its light."""
    im = lampglow(im, cam, [at + V3(0, 1.4, 0)], 6.5, .42, "#ff9a4a", 1.8); q = cam.proj(np.asarray(at, float)[None])[0]; ppu = cam.f / q[2]; f = int(t * 15); im = np.ascontiguousarray(im).astype(np.float32)
    for lay, (col, k) in enumerate((("#e8501f", 1.), ("#ff9a2c", .70), ("#ffe07a", .40))):
        r = np.random.default_rng(seed * 100 + f * 3 + lay); n = 5; P = [(-w * k, .1)]
        for i in range(n): u = -1 + 2 * (i + .5) / n; pk = h * k * (1 - .55 * abs(u) ** 1.5) * r.uniform(.72, 1.18); P += [(u * w * k + r.normal(0, .10), pk), ((u + 1 / n) * w * k, pk * r.uniform(.35, .55))]
        P[-1] = (w * k, .1); P += [(w * .6 * k, -.35), (0, -.5), (-w * .6 * k, -.35)]; A = q[:2] + catmull(np.array(P), 5, closed=True) * [ppu, -ppu]; A = np.round(A * 16).astype(np.int32); cv2.fillPoly(im, [A], tuple(float(v) / 255 for v in bgr(col)), cv2.LINE_AA, 4); lay == 0 and cv2.polylines(im, [A], True, (.06, .05, .08), 4, cv2.LINE_AA, 4)
    return im
def drummer(look, x, z, yaw, t, s=0., g=None, **k):
    a = Act(actor(look), x, z, yaw); w = abs(math.sin(math.pi * t * 4.7 + s)); a.torso(0, .2, 0, (0, 0, 0), (12, 0, 0), (-4 + 6 * w, 0, 0)); a.stand(.4, .2); [a.hand(S, (-.02, -.52 + .16 * (w if S == "L" else 1 - w), .52), (1, -.3, -.4), (-.2, -.25, 1), (0, 1, .2), 8, 3) for S in "LR"]; F = rot(Y, yaw) @ V3(0, 0, 3.4); return [Who(look, a, dict(smile=.4), t, sk=f"d{look}{x:.0f}", grade=g, **k), Obj(drum(x + F[0], z + F[2], 9.0, 1.9), grade=g)]
@shot(15)
def s15(t, c):
    D = dur(15); k = t / D; it = []; f0 = V3(0, G, -6); L_ = f0 + V3(0, 3, 0)
    for i, (l, x, z, y) in enumerate([("binti", -5.2, 1.5, 150), ("bibi", 5.6, .6, 215), ("son", -9.0, -7.5, 82), ("mzee", 9.6, -8.4, -82), ("fundi", -6.6, -14.5, 26), ("princess", 6.6, -15, -24)]):
        if l in ("son", "princess"): l = {"son": "guard2", "princess": "binti"}[l]
        a = dance(actor(l), x, z, y, t + i * .05, i, .85 if i % 2 else 1.); it.append(Who(l, a, dict(lid=.24, smile=.5, open=.22 * (i % 2)), t, sk=f"dn{i}", grade=lit((x, 0, z), L_, (1.25, .98, .70), (.44, .50, .80), 13), sdir=tuple(nrm(L_ - V3(x, 2, z)))))
    g = lit((-10.5, 0, 3), L_, (1.25, .98, .70), (.44, .50, .80), 13); it += drummer("guard1", -11.0, 6.0, 120, t, 0., g); a = Act(actor("mtoto"), 9.6, 6.0, -130); a.torso(.3 * math.sin(t * 14), .3 * abs(math.sin(t * 14)), 0, (0, 0, 0), (0, 0, 0), (-6, 0, 0)); a.stand(.3, .2); [a.hand(S, (.3, .5 + .2 * math.sin(t * 14 + i), .2), (1, 0, -.3), (0, 1, .1), (1, 0, -.4), 10, 8) for i, S in enumerate("LR")]; it.append(Who("mtoto", a, dict(smile=.5), t, sk="dc", grade=lit((9.6, 0, 6), L_, (1.25, .98, .70), (.44, .50, .80), 13)))
    lg = Obj([tube([f0 + V3(3.0 * math.cos(q), .2, 3.0 * math.sin(q)), f0 + V3(-1.0 * math.cos(q), 2.2, -1.0 * math.sin(q))], [.42, .34], "stock_d", n=10) for q in np.linspace(0, 5.6, 6)], at=f0, grade=(1.25, .85, .6)); cam = Cam((5 - 6 * k, 6.4 - .8 * k, 41 - 3 * k), (0, -1.0, -5), 45, roll=2 - 3 * k)
    return scene(cam, swahili("night"), it + [lg], t, 44, .8, light=(0, 1, -.1), shadow=dict(blur=7, dark=.32, col="#050b1c"), pre=lambda im, cam: lampglow(im, cam, [L_], 10., .20, "#ff8a3a", 1.8), mid=lambda im, cam: fireat(im, cam, f0 + V3(0, .6, 0), t, 8.4, 3.2), post=chain_(lambda im, cam: embers(im, cam, f0 + V3(0, 5, 0), t, 46, 5, 32, 6, .10)))

# ---------------------------------------------------------------- 16 "he cut himself free."
@shot(16)
def s16(t, c):
    D = dur(16); th = .98; k = ease(t, 0, D); fr = pop(t, th, th + .32); sw = math.sin(t * 24) * (t < th); a = Act(actor("prisoner"), -.4, -1.0, 10); a.sink(1., -(a.Ls * .93 + 2.)); a.torso(0, -1.2 * fr, 0, (0, 0, 0), (20 - 24 * fr, 6 - 6 * fr, 0), (20 - 26 * fr, 8 - 6 * fr, 0)); a.foot("L", .5, 0, 6); a.foot("R", .5, 0, 10); wl = V3(2.4, -1.6, 4.6)
    a.fist("L", (0, 0, 0), (1, -.5, -.3), lerp((-.8, .1, .7), (-.15, 1, .1), fr), lerp((.2, 1, .1), (.2, .1, -1), fr), w=lerp(wl, a.shoulder("L") + a.L2W("L", (.44, .74, .26)) * a.La, fr)); a.p.solve(); m, cc, d = cuff(a.p, "L"); ex = [m] if t < th + .02 else []; cp = cc + V3(.1, -.75, .2)
    R0 = lerp(cp + V3(-3.2 + .75 * sw, .5, .9), a.shoulder("R") + a.L2W("R", (.44, .74, .26)) * a.La, fr); h, _ = a.grip("R", R0, lerp((1, -.06, -.1), (-.3, 1, .1), fr), lerp((0, .8, .6), (0, .1, -1), fr), pole=(1, -.4, -.4), world=True) if t < 9 else (R0, None); ex += fil(R0 + lerp((1.0, 0, 0), (-.25, 1.0, 0), fr), lerp((1, -.10, -.15), (-.25, 1, .05), fr), 4.0, .95, V3(0, 1, 0) if fr < .5 else V3(0, 0, 1))
    fl = V3(5.6, G + .2, 3.0); fall = ease(t, th, th + .22); ex += chain([lerp(cp + V3(.3, -.2, 0), V3(3.6, G + .4, 5.4), fall), lerp(lerp(cp, fl, .5) + V3(.4, -.3, 0), V3(5.0, G + .4, 5.8), fall), fl], .46, .13)
    M = Who("prisoner", a, dict(lid=.30 - .06 * fr, knit=.6, brow=-.01, look=(.25 * (1 - fr), -.45 * (1 - fr)), smile=.5 * fr, open=.35 * fr), t, extra=ex, sk="l16", grade=CELL, sdir=(.4, .5, .8)); cam = Cam(V3(2.4 - 2.4 * k, -.4 + .8 * fr, 24 + 7 * fr) + jitter(t, [th], .35), (.4, -.2 + 1.6 * fr, 1), 44, roll=2 - 3 * k); cl = cell()
    return dict(cam=cam, bg=lambda c_: cl.render(c_, 26, .9, t), items=[M], light=(-.2, .8, -.5), shadow=MOON, post=chain_(lambda im, cam: cl.beam(im, cam, .14), *[(lambda im, cam, i=i: spark(im, cam, cp, t - i * .131, 9, i, .8)) for i in range(7)], lambda im, cam: spark(im, cam, cp, t - th, 26, 40, 1.6, "#ffe9b8")))

# ================================================================ D: the son
# ---------------------------------------------------------------- 17 "Nobody could beat him."
@shot(17)
def s17(t, c):
    D = dur(17); up = pop(t, .02, .42); k = ease(t, 0, D); sh = .10 * math.sin(t * 31) * math.exp(-t * 2); a = Act(actor("archer"), 0, -2, 0); a.torso(sh, .9 - .9 * up, 0, (0, 0, 0), (4 - 8 * up, 0, 0), (2 - 6 * up, 0, 0)); a.stand(.7, .3, 18); it = []
    for S, sx in (("L", 1), ("R", -1)): a.fist(S, lerp((.55, -.60, .3), (.60, .70, .12), up), (.7, -1, -.2), lerp((.4, -.6, .5), (.45, .95, 0), up), (0, .1, 1))
    a.p.solve()
    for i, (S, sx, l) in enumerate((("L", 1, "guard1"), ("R", -1, "guard2"))):
        w = a.p.P["wrist." + S]; e = a.p.P["lowerarm01." + S]; q = lerp(e, w, .80); b0 = Act(actor(l), 0, 0, 0); b0.torso(); sy = b0.shoulder("L")[1]; sw = 9 * math.sin(t * 7 + i * 2) * up; hang = q[1] - .6 - b0.La * .93; b = Act(actor(l), q[0] + .3 * sx, q[2] + .4, -sx * 24, hang - sy); b.torso(0, 0, 0, (0, 0, sw), (-4, 0, sw * .6), (-16, sx * 14, 0)); [b.fist(T, (0, 0, 0), (1, -.2, -.3), (0, 1, .1), (0, .2, 1), w=q + V3(tx * .75, -.20, .55)) for T, tx in (("L", 1), ("R", -1))]
        for T, ph in (("L", 0), ("R", 2.4)): b.foot(T, .25, 1.4 * math.sin(t * 13 + ph + i) * up + .5, 10, lift=1.0 + .9 * math.sin(t * 13 + ph) * up, pitch=22)
        it.append(Who(l, b, dict(lid=.08, brow=.07, open=.45, round=.5, look=(-sx * .2, .3)), t, sk=f"g17{i}", group="b"))
    M = Who("archer", a, dict(lid=.28, knit=.35, smile=.45 * up, smirk=.2, look=(0, 0)), t, sk="l17", group="b"); sp = Obj(spear(V3(-8.5, G + .2, 4.5), V3(1.5, G + .2, 7.5)) + spear(V3(9.5, G + .2, 1.0), V3(5.0, G + .2, 8.5)), at=V3(0, G, 5)); cam = Cam(V3(2.0 - 2.0 * k, -4.6 + .8 * k, 39 - 2.5 * k) + jitter(t, [.30], .3), (0, 2.6, 0), 50, roll=-2 + 2 * k)
    return scene(cam, swahili("day"), [sp, M] + it, t, 38, .9, light=SUN, shadow=SH, pre=lambda im, cam: dust(im, cam, [(x, 1.5, t - .05, i) for i, x in enumerate((-3, 3, -6.5, 6.5))], "#e8c79a"))

# ---------------------------------------------------------------- 18 "So the Sultan sent the one person"
@shot(18)
def s18(t, c):
    D = dur(18); k = ease(t, 0, D); g = ease(t, .55, 1.0); lp = V3(8.8, G + 10.6, -9.5); a = sitter("sultan", 2.4, -8, -16, 4.6, chest=(6 + 8 * g, 0, 0), head=(6 + 3 * g, -6, 0)); a.hand("R", lerp((.20, -.60, .55), (-.02, -.14, .90), g), (1, -.5, -.3), lerp((0, -.4, 1), (-.10, .05, 1), g), (.35, 1, 0), (6, 66, 72, 76), 0, (24, 16)); a.hand("L", (0, 0, 0), (1, -.4, -.5), (0, -.25, 1), (0, 1, .1), 20, 6, w=V3(5.4, G + 8.0, -6.8))
    M = Who("sultan", a, dict(lid=.38, knit=.3, look=(-.15, .05), smirk=.5, open=.22 * said(t, ((.9, 1.15), (1.2, 1.5), (1.55, 1.8)))), t, sk="u18", group="u", grade=(1.06, .86, .70), sdir=(.8, .2, .5)); b = Act(actor("son"), -4.8, 5.0, 158); b.torso(.05 * math.sin(t * 2), 0, 0, (0, 0, 0), (2, 0, 0), (4 + 4 * g, 6, 0)); b.stand(.1, .3); down(b, "L"); down(b, "R")
    st, wk = lampat(lp, 1.); stand = Obj([tube([V3(lp[0], G, lp[2]), V3(lp[0], lp[1] - .05, lp[2])], .22, "door", n=9)], grade=(1.0, .8, .66)); cam = Cam((-1.6 + 1.2 * k, 3.0, 31 - 3.0 * k), (.4, 2.0, -5), 45, roll=1.5 - 1.5 * k)
    return scene(cam, nightroom((8.8, 3., -8.)), [Obj(throne(2.4, -8.6, -16), at=V3(2.4, G + 6, -8.6), group="u", grade=(1.0, .8, .68)), M, stand, st, Who("son", b, {}, t, sk="n18", grade=(.42, .38, .58), blur=.6)], t, 34, .8, light=(-.6, .7, .3), shadow=LAMPSH, post=chain_(lambda im, cam: lampglow(im, cam, [wk], 6, .5, "#ffb45a", 2.2), lambda im, cam: wick(im, cam, wk, t, 1.)))

# ---------------------------------------------------------------- 19 "Liyongo trusted:"
@shot(19)
def s19(t, c):
    D = dur(19); k = ease(t, 0, D); g = ease(t, .10, .62); a = Act(actor("liyongo"), 1.4, -7 + 1.5 * g, -14); a.torso(0, .1, .3 * g, (0, 0, 0), (3 * g, 0, 0), (4 + 3 * g, -4, 3 * g)); a.stand(.3, .5, 16)
    for S in "LR": a.hand(S, lerp((.25, -.82, .12), (.72, -.22, .50), g), (.9, -.7, -.4), lerp((0, -1, .3), (.45, .15, .9), g), lerp((1, 0, .2), (-.25, 1, .1), g), 14, 7)
    M = Who("liyongo", a, dict(lid=.25, smile=.65 * g, brow=.03 * g, open=.22 * g, look=(-.2, -.15)), t, sk="l19", grade=IN); br, dr = idle(t); b = Act(actor("son"), -4.6, 5.6, 166); b.torso(br, dr, .5 * g, (0, 0, 0), (4 * g, 0, 0), (-8 - 3 * g, 0, 0)); b.stand(.1, .3); down(b, "L"); down(b, "R"); cam = Cam((-1.6 + 1.0 * k, 1.6, 36 - 2.5 * k), (-.4, 1.8, -4), 45, roll=-1 + k)
    return scene(cam, dayroom(), [M, Who("son", b, {}, t, sk="n19", grade=IN, blur=.4)], t, 40, .8, light=(.5, .8, .35), shadow=LAMPSH)

# ---------------------------------------------------------------- 20 "His own son."
@shot(20)
def s20(t, c):
    D = dur(20); k = ease(t, 0, D); g = ease(t, .16, .42); sw = bump(t, .95, .10); b = Act(actor("son"), .2, 0, 6); br, dr = idle(t); b.torso(br, dr + .10 * g, 0, (0, 0, 0), (0, 0, 0), (4, -8 + 4 * k, 0)); b.stand(.1, .3); down(b, "L"); down(b, "R"); sR = b.sh["upperarm01.R"]
    u = Act(actor("sultan"), 5.0, -4.2, -30); u.torso(0, 0, 0, (0, 0, 0), (6, 0, 0), (8, -4, 6)); u.stand(.1, .3); u.hand("R", (0, 0, 0), (1, -.7, -.2), (.25, -.55, 1), (.1, 1, .5), (24, 30, 36, 42), 7, (8, 6), w=lerp(V3(3.5, 2, -1), b.sh["upperarm01.L"] + V3(.05, 1.35, -1.05), g)); down(u, "L")
    M = Who("son", b, dict(lid=.20, knit=-.55, brow=.025, look=(.35 * ease(t, .4, .6) - .5 * ease(t, .8, .95), -.05), smile=-.12, st=t), t, sk="n20", grade=(1.02, .86, .74), sdir=(-.7, .25, .6), group="p"); U = Who("sultan", u, dict(lid=.40, look=(-.3, -.15), smirk=.45, knit=.2), t, sk="u20", grade=(.62, .52, .66), group="p", sdir=(-.7, .3, .5)); cam = Cam((-1.4 + 1.2 * k, 5.4 - .3 * sw, 21 - 3.0 * k), (.5, 5.4, 0), 42, roll=1.5 - 1.5 * k)
    return scene(cam, nightroom((-9., 6., 6.)), [U, M], t, 20, 1.3, light=(.6, .6, -.4), shadow=LAMPSH)

# ---------------------------------------------------------------- 21 "'Father, what are you afraid of?'"
HOME_L = V3(9.4, G + 9.0, -9.0)
HG, HS = (1.05, .85, .68), (.75, .25, .55)
def bench(x0, x1, z, h=4.5, d=5.4): return Obj([box(((x0 + x1) / 2, G + h - .35, z), (x1 - x0, .7, d), "door"), box(((x0 + x1) / 2, G + h + .10, z), ((x1 - x0) * .96, .30, d * .94), "mat")] + [box((x, G + h / 2 - .3, z + q), (.8, h - .6, .8), "door_d") for x in (x0 + .6, x1 - .6) for q in (-d / 2 + .5, d / 2 - .5)], at=V3((x0 + x1) / 2, G + h - 1, z), grade=HG, group="h")
def homelamp(t):
    st, wk = lampat(HOME_L, 1.1); return [st, Obj([tube([V3(HOME_L[0], G, HOME_L[2]), HOME_L - V3(0, .05, 0)], .24, "door", n=9)], grade=HG)], chain_(lambda im, cam: lampglow(im, cam, [wk], 7, .5, "#ffb45a", 2.2), lambda im, cam: wick(im, cam, wk, t, 1.1))
@shot(21)
def s21(t, c):
    D = dur(21); k = ease(t, 0, D); sp = said(t, ((.04, .5), (.87, 1.02), (1.06, 1.18), (1.3, 1.66), (1.75, 2.0))); g = ease(t, .7, 1.05); br, dr = idle(t); a = sitter("archer", 5.5, -4.4, -28, 4.6, br=br, dr=dr, chest=(4, 0, 0), head=(12, -26, 4)); a.hand("L", (0, 0, 0), (1, -.4, -.5), (-.1, -.3, 1), (0, 1, .1), 24, 5, w=a.o + a.F @ V3(1.8, -2.0 - a.o[1] + G + 9.6, 3.9)); a.hand("R", (0, 0, 0), (1, -.4, -.5), (.1, -.3, 1), (0, 1, .1), 24, 5, w=a.o + a.F @ V3(-1.6, -2.0 - a.o[1] + G + 9.6, 3.9))
    b = sitter("sonseat", -5.0, -3.8, 36, 4.6, br=-br, dr=dr, chest=(8, 6 * g, 0), head=(-8, 30, 0)); b.hand("L", lerp((.10, -.72, .55), (.10, -.24, .74), g), (1, -.5, -.4), lerp((0, -.3, 1), (.15, .45, .9), g), lerp((0, 1, .1), (-.2, .8, -.5), g), 14, 7); b.hand("R", (0, 0, 0), (1, -.4, -.5), (.1, -.3, 1), (0, 1, .1), 24, 5, w=b.o + b.F @ V3(-1.6, G + 6.7 - b.o[1], 3.6))
    ls, gl = homelamp(t); wk = lampat(HOME_L, 1.1)[1]; cam = Cam((-2.6 + 1.6 * k, .6, 36 - 3.5 * k), (-.3, 1.0, -3), 45, roll=-1.2 + 1.2 * k)
    return scene(cam, nightroom(tuple(HOME_L)), ls + [bench(-8.6, 8.8, -4.4), Who("archer", a, dict(lid=.27, look=(-.4, -.25), smile=.22), t, sk="l21", group="h", grade=HG, sdir=HS), Who("sonseat", b, dict(lid=.22, look=(.45, .2), open=.32 * sp, knit=-.3, brow=.02), t, sk="n21", group="h", grade=HG, sdir=HS)], t, 38, .8, light=(-.6, .7, .3), shadow=LAMPSH, pre=lambda im, cam: lampglow(im, cam, [wk], 7, .5, "#ffb45a", 2.2), post=chain_(lambda im, cam: lampglow(im, cam, [wk], 3, .3, "#ffb45a", 1.4), lambda im, cam: wick(im, cam, wk, t, 1.1)))

# ---------------------------------------------------------------- 22 "You know that feeling, when someone you love"
@shot(22)
def s22(t, c):
    D = dur(22); k = ease(t, 0, D); br, dr = idle(t); a = Act(actor("liyongo"), .3, 0, -14); a.torso(br, dr, 0, (0, 0, 0), (2, 0, 0), (6 - 2 * k, -14 + 10 * ease(t, 1.1, 1.8), 5 - 3 * k)); a.stand(.1, .3); tochest(a, "R", -.36); down(a, "L")
    M = Who("liyongo", a, dict(lid=.28 + .74 * max(bump(t, .62, .05), bump(t, 1.72, .05)), smile=.38 - .25 * ease(t, 1.3, 2.0), look=(-.45 + .35 * ease(t, 1.1, 1.8), -.15 + .10 * ease(t, 1.1, 1.8)), knit=-.35 * ease(t, 1.2, 1.9), brow=.015), t, sk="l22", grade=HG, sdir=HS); cam = Cam((-1.0 + 1.0 * k, 8.8, 18 - 3.4 * k), (.1, 8.9 + .5 * k, 0), 40, roll=1.2 - 1.2 * k)
    return scene(cam, nightroom(tuple(HOME_L)), [M], t, 18, 1.5, light=(-.6, .7, .3))

# ---------------------------------------------------------------- 23 "asks for your one secret."
def wallshade(im, cam, look, z, off, amt, t, yaw=60., lean=0.):
    """Somebody's shadow, thrown big on the back wall."""
    if amt <= .01: return im
    a = Act(actor(look), 0, 0, yaw); a.torso(.1 * math.sin(t), 0, 0, (0, 0, 0), (lean, 0, 0), (4, 0, 0)); down(a, "L"); down(a, "R"); a.stand(.1, .2); a.p.solve(); f = Who(look, a, {}, t); f.prep({}); m = np.zeros((H // 2, W // 2), np.float32); zb = np.full(m.shape, 1e9); ib = np.full(m.shape, -1, np.int64)
    from inkedkit.ink3d import raster
    for q in f.ms: P = q.V * [1.75, 1.75, 0] + V3(*off, z); r = cam.proj(P); r[:, :2] *= .5; raster(r, q.T, .8, zb, ib, 0)
    m = cv2.resize(cv2.GaussianBlur((ib >= 0).astype(np.float32), (0, 0), 7), (W, H))[..., None] * amt; return im * (1 - m) + np.array(bgr("#1c1636"), np.float32) / 255 * m
@shot(23)
def s23(t, c):
    D = dur(23); k = ease(t, 0, D); aw = ease(t, 1.35, 1.6); br, dr = idle(t); b = Act(actor("son"), -1.2, 0, 12); b.torso(br, dr, 0, (0, 0, 0), (3, 0, 0), (-5 + 12 * aw, 12 - 30 * aw, -3)); b.stand(.1, .3); down(b, "R"); b.hand("L", (-.08, -.40, .48), (1, -.6, -.3), (-.8, .3, .5), (.2, -.3, 1), 20, 4)
    M = Who("son", b, dict(lid=.19 + .10 * aw + .75 * bump(t, 1.42, .05), look=(.35 - .75 * aw, .25 - .55 * aw), knit=-.5, brow=.03 - .02 * aw, open=.24 * said(t, ((.05, .4), (.5, .66), (1.2, 1.5))) , smile=-.15 * aw), t, sk="n23", grade=HG, sdir=HS); cam = Cam((1.2 - 1.2 * k, 6.0, 19 - 3.2 * k), (.2, 6.2, 0), 42, roll=-1.2 + 1.2 * k)
    return scene(cam, nightroom(tuple(HOME_L)), [M], t, 19, 1.2, light=(-.6, .7, .3), pre=lambda im, cam: wallshade(im, cam, "sultan", -21.8, (5.6, -4.4), .66 * ease(t, .7, 1.9), t, -70, 8))

# ---------------------------------------------------------------- 24 "Double tap if you would have kept quiet."
@shot(24)
def s24(t, c):
    D = dur(24); k = ease(t, 0, D); tap = max(bump(t, .10, .045), bump(t, .34, .045)); q = ease(t, .55, .9); br, dr = idle(t); a = Act(actor("liyongo"), 0, 0, 0); a.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), (3 + 1.2 * tap, -5 * q + 9 * ease(t, 1.5, 1.9), 5 * q - 7 * ease(t, 1.5, 1.9))); a.stand(.1, .3); down(a, "L"); lip = a.p.at("head", (0, 0, 0)) if False else a.sh["head"] + V3(.02, -.70, 1.72)
    a.hand("R", (0, 0, 0), (1, -.9, -.1), (.16, 1, .02), (.75, 0, -.65), (2, 70, 76, 80), 0, (40, 30), w=lip + V3(-.62, -1.95, .55 + .55 * (1 - tap)))
    M = Who("liyongo", a, dict(lid=.25 + .75 * bump(t, 1.62, .05), look=(0, 0) if t < .6 else (.45 * math.sin((t - .6) * 2.6) * q, .25 * q), brow=.03 * q, knit=.15 * q, smirk=.25), t, sk="l24", grade=HG, sdir=HS); cam = Cam((.6 - .6 * k, 9.0, 18.5 - 2.6 * k), (0, 8.7 + .3 * k, 0), 42, roll=.8 - .8 * k)
    return scene(cam, nightroom(tuple(HOME_L)), [M], t, 19, 1.5, light=(-.6, .7, .3), post=lambda im, cam: slashes(im, cam, lip + V3(0, .1, .6), t - (.10 if t < .33 else .34), 9, 4, .8, 2.2, (.95, .97, 1.)))

# ---------------------------------------------------------------- 25 "He didn't."
@shot(25)
def s25(t, c):
    D = dur(25); k = ease(t, 0, D); g = ease(t, .02, .42); a = Act(actor("liyongo"), 5.2 - .8 * g, -.6, -62); a.torso(0, .3 + 1.6 * g, .8 * g, (0, 0, 0), (12 + 10 * g, 0, 0), (12 + 4 * g, 6, 0)); a.stand(.3, .8, 14); b = Act(actor("son"), -2.6, .4, 22); b.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (2, 22, 10 * g)); b.stand(.1, .3); down(b, "L"); down(b, "R"); e = b.sh["head"] + V3(1.6, .1, 1.2)
    a.hand("R", (0, 0, 0), (1, -.5, -.3), (-.2, 1, .45), (.55, -.1, -1), (14, 16, 20, 24), 2, (10, 8), w=lerp(a.shoulder("R") + V3(-1, -3, 1.6), e + V3(1.25, -2.35, 1.35), g)); down(a, "L")
    cam = Cam((-.2 + .6 * k, 6.2, 22 - 2.4 * k), (.7, 6.4, 0), 42, roll=1 - k); return scene(cam, nightroom(tuple(HOME_L)), [Who("son", b, dict(lid=.18 - .08 * ease(t, .55, .75), brow=.05 * ease(t, .55, .75), look=(.5, .05), open=.14 * ease(t, .6, .8)), t, sk="n25", grade=HG, sdir=HS, group="w"), Who("liyongo", a, dict(lid=.42, look=(0, -.1), open=.16 + .14 * abs(math.sin(t * 13)) * g), t, sk="l25", grade=(.92, .76, .66), sdir=HS, group="w")], t, 21, 1.3, light=(-.6, .7, .3))

# ================================================================ E: the needle
# ---------------------------------------------------------------- 26 "The only thing that could kill him"
@shot(26)
def s26(t, c):
    D = dur(26); k = ease(t, 0, D); hits = (.30, .72, 1.14); br, dr = idle(t); a = Act(actor("liyongo"), 0, 0, 0); a.torso(br, dr, 0, (0, 0, 0), (-3, 0, 0), (-3, -6 + 12 * k, 0)); a.stand(.4, .3, 16); a.hand("L", (-.42, -.44, .40), (1, -.7, 0), (-1, .10, .15), (.05, .2, 1), 26, 2); a.hand("R", (-.36, -.58, .52), (1, -.7, 0), (-1, .12, -.05), (.05, .2, 1), 26, 2); it = []
    for i, (h, p, o) in enumerate(zip(hits, (V3(-1.6, 5.2, 1.6), V3(1.7, 6.6, 1.5), V3(.3, 3.4, 1.9)), (V3(-15, 9, 10), V3(15, 12, 9), V3(4, 1, 24)))):
        d = nrm(p - o); u = t - h
        if u < 0: tip = p + d * 62 * u; it.append(Obj(spear(tip - d * 13, tip), at=tip, group="q"))
        elif u < .7:
            for j, (sg, L0) in enumerate(((1, 7.), (-1, 5.5))): q = p - d * (3 + 5 * j) + (V3(-d[0] * 9, 9 + 3 * j, 7) + V3(sg * 4, 0, 0)) * u + V3(0, -34 * u * u, 0); e = rot(Z, sg * 620 * u) @ rot(X, 300 * u) @ d; it.append(Obj([tube([q - e * L0 / 2, q, q + e * L0 / 2], .13, "stock", "spear", 9)] if j else spear(q - e * L0 / 2, q + e * L0 / 2), at=q, group="q"))
    M = Who("liyongo", a, dict(lid=.29, smirk=.4, smile=.12, look=(0, -.05), knit=-.1), t, sk="l26", sdir=(.6, .4, .7), group="q"); cam = Cam(V3(-1.4 + 1.4 * k, -2.6, 34 - 3 * k) + jitter(t, list(hits), .14), (0, 3.4, 0), 47, roll=2 - 2 * k)
    return scene(cam, swahili("day"), [M] + it, t, 32, 1., light=SUN, shadow=SH, post=chain_(*[(lambda im, cam, p=p, h=h, i=i: slashes(im, cam, p, t - h, 11, i, .5, 2.6)) for i, (p, h) in enumerate(zip((V3(-1.6, 5.2, 2.2), V3(1.7, 6.6, 2.2), V3(.3, 3.4, 2.4)), hits))]))

# ---------------------------------------------------------------- 27 "fit between two fingers."
def pinched(look, t, x, z, yaw, to=(-.05, .30, .74), ex=None, grade=None, head=(6, 0, 0), **k):
    """Somebody holding the needle up between finger and thumb. to: where the wrist is, from the right shoulder."""
    a = Act(actor(look), x, z, yaw); a.torso(*idle(t), 0, (0, 0, 0), (4, 0, 0), head); a.stand(.1, .3); down(a, "L"); a.hand("R", to, (1, -.8, -.2), (-.12, .96, .30), (1, .1, .12), (38, 70, 78, 84), 0, (26, 12)); a.p.solve(); m = (a.p.P["finger2-3.R"] * .5 + a.p.P["finger1-3.R"] * .5) + V3(0, .30, .10); d = nrm(V3(.10, 1, .04)); return Who(look, a, ex or {}, t, extra=[needle(m + d * 2.2, d, 3.1, .085)], grade=grade, **k), m + d * 2.2, m
@shot(27)
def s27(t, c):
    D = dur(27); k = ease(t, 0, D); M, tip, m = pinched("sultan", t, 2.2, 0, -10, ex=dict(lid=.36, knit=.2, look=(-.22, -.02), smirk=.6), grade=(1.04, .84, .68), sk="u27", sdir=(-.7, .3, .6), head=(4, -6, 0)); cam = Cam((-.8 + .5 * k, 6.6, 21 - 2.6 * k), (.2, 6.7, 0), 40, roll=-1.5 + 1.5 * k)
    return scene(cam, nightroom((-9., 6., 6.)), [M], t, 17, 1.6, light=(.6, .6, -.4), post=lambda im, cam: glint(im, cam, tip, bump(t, 1.24, .13) + .35 * bump(t, .35, .10), 1.7, rot_=.3 * t))

# ---------------------------------------------------------------- 28 "A copper needle,"
def cushion(c, k=1.):
    """An indigo cushion with gold tassels."""
    c = np.asarray(c, float); th = np.linspace(-math.pi / 2, math.pi / 2, 13); n = 56; V = []; q = np.linspace(0, 2 * math.pi, n, endpoint=False); sq = (np.abs(np.cos(q)) ** 5 + np.abs(np.sin(q)) ** 5) ** (-1 / 5.)
    m = lathe([(max(1e-3, math.cos(a) ** .6), math.sin(a) * .34) for a in th], "indigo", (0, 0, 0), n=n); an = np.arctan2(m.V[:, 0], m.V[:, 2]); s = (np.abs(np.cos(an)) ** 5 + np.abs(np.sin(an)) ** 5) ** (-1 / 5.); r = np.hypot(m.V[:, 0], m.V[:, 2]); m.V = m.V * np.c_[s * 3.4, 3.1 * (1 - .30 * np.exp(-(r / .42) ** 2) * (m.V[:, 1] > 0)), s * 3.4] * k + c; o = [m]
    for a in (45, 135, 225, 315): d = V3(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); p = c + d * 3.95 * k; o.append(ball(p, .34 * k, "gild", n=14)); o.append(loft([p, p + d * .5 * k - V3(0, .5, 0) * k, p + d * .7 * k - V3(0, 1.4, 0) * k], np.array([.15, .30, .42]) * k, np.array([.15, .30, .42]) * k, "gild_d", 14))
    return o
@shot(28)
def s28(t, c):
    """The needle in the Sultan's open hand."""
    D = dur(28); k = ease(t, 0, D); br, dr = idle(t); a = Act(actor("sultan"), 1.2, 0, -8); a.torso(br, dr, 0, (0, 0, 0), (4, 0, 0), (10, 0, 0)); a.stand(.1, .3); W = V3(-3.2, 4.6, 4.6 + .2 * k)
    a.hand("R", (0, 0, 0), (1, -.6, -.4), (-1, .06, .30), (.05, -1, -.18), (12, 14, 18, 24), 9, (8, 6), w=W); down(a, "L"); a.p.solve(); pc = (a.p.at("wrist.R", (0, 0, 0)) + a.p.at("finger3-1.R", (0, 0, 0)) * 1.4) / 2.4 + V3(.46, .66, .12); d = nrm(V3(.80 + .10 * k, .10, -.45)); g = ease(t, .15, 1.1)
    N = Obj([needle(pc + d * 1.4, d, 2.8, .085)], at=pc + V3(0, 1, 1), group="c", grade=(1.1, 1.0, .92))
    cam = Cam((-2.2 - .4 * k, 9.6 - .3 * k, 14.4 - 1.8 * k), (-2.2, 4.5, 4.0), 36, roll=-3 + 4 * k); return scene(cam, nightroom((-7., 8., 6.)), [Who("sultan", a, dict(lid=.4), t, sk="s28", group="c", grade=(.96, .80, .74), sdir=(-.7, .5, .5)), N], t, 13, 2.2, light=(-.6, .8, .2), post=lambda im, cam: glint(im, cam, lerp(pc - d * 1.4, pc + d * 1.6, g) + V3(0, .2, 0), math.sin(math.pi * min(1, max(0, (t - .15) / .95))) * .9, .62, rot_=t * .5))

# ---------------------------------------------------------------- 29 "right in the navel."
@shot(29)
def s29(t, c):
    D = dur(29); k = ease(t, 0, D); g = ease(t, .30, .66); pk = bump(t, .72, .06); tl = ease(t, .95, 1.40); br, dr = idle(t); a = Act(actor("prisoner"), 0, 0, 0); a.torso(br, dr, 0, (0, 0, 0), (2 + 3 * pk, 0, 0), (16 - 14 * tl, 0, 5 * tl)); a.stand(.1, .3); a.p.solve(); nv = V3(br * .6, 5.62, 1.95); down(a, "L")
    a.hand("R", (0, 0, 0), (1, -.4, -.4), (-.86, -.02, -.42), (-.40, .25, .88), (4, 72, 78, 82), 0, (40, 30), w=lerp(V3(-5.2, 1.0, 2.0), nv + V3(-2.12, -.02, 1.05 - .25 * pk), g)); cam = Cam((1.2 - 1.2 * k, 6.0 + 3.0 * tl, 11.0 + 9.4 * tl), (0, 5.6 + 3.4 * tl, 0), 40, roll=1.5 - 1.5 * k)
    return scene(cam, nightroom(tuple(HOME_L)), [Who("prisoner", a, dict(lid=.27, look=(-.1, -.45 + .45 * tl), smirk=.35, brow=.03, arch=(.0, .05)), t, sk="l29", grade=HG, sdir=HS)], t, 18, 1.4, light=(-.6, .7, .3), post=lambda im, cam: slashes(im, cam, nv + V3(0, 0, .3), t - .72, 9, 6, .6, 1.9))

# ---------------------------------------------------------------- 30 "His son struck"
BEDY = G + 3.75
def sleeper(t, x=0., z=0., yaw=0., turn=0., head=(0, 0, 0), dr=0., look="seated"):
    """Lying on his back, head toward -z when yaw is 0."""
    F = rot(Y, yaw) @ rot(X, -90); a = Act(actor(look), 0, 0, 0, R=F); a.o = V3(x, 0, z); lift = BEDY + 1.45 + .06 * math.sin(t * 2.2); a.k = 0; a.p.torso(V3(x, 0, z) + V3(0, lift, 0) - V3(0, a.b.head["root"][1], 0), F, F @ euler(*(turn * .3, 0, 0)), F @ euler(14, turn, 0)); a.sh = a.b.solve(a.p.G, a.p.root)[1]; return a
@shot(30)
def s30(t, c):
    D = dur(30); th = .73; k = ease(t, 0, th); st = ease(t, th, th + .10); b = Act(actor("son"), .4, 0, 10); sk_ = .05 * math.sin(t * 43) * (1 - st); b.torso(sk_, .2 + 1.2 * st, .5 * st, (0, 0, 0), (-5 + 30 * st, 0, 0), (10 + 10 * st, -4, 0)); b.stand(.2, .5); w0, w1 = V3(-4.0, 9.7, 2.6), V3(-1.4, .2, 6.4)
    b.fist("R", (0, 0, 0), (1, -.5, -.5), lerp((-.35, .30, .90), (-.1, -.35, .95), st), (1, .1, .3), w=lerp(w0, w1, st) + V3(sk_ * 2, sk_, 0)); b.hand("L", (.30, -.40, .45), (1, -.4, -.4), (-.3, .4, 1), (.3, .8, .2), 30, 6); b.p.solve(); h = b.p.P["finger3-1.R"]; d = nrm(lerp(V3(-.05, -1, .42), V3(0, -.8, .6), st)); m = Who("son", b, dict(lid=.13, knit=-.8, brow=.05, look=(-.05, -.6), open=.18, smile=-.35), t, extra=[needle(h + d * 2.9, d, 3.5, .09)], sk="n30", grade=(1.0, .78, .70), sdir=(-.8, .1, .5))
    cam = Cam(V3(1.0 - 1.0 * k, 4.6 - .4 * k, 25 - 3 * k) + jitter(t, [th + .08], .35), (-.3, 6.6 - 3.0 * st * 0, 0), 43, roll=2 - 3 * k); wht = ease(t, th + .02, th + .10) * (1 - .75 * ease(t, th + .12, D + .1)); return scene(cam, nightroom((-9., -2., 8.)), [m], t, 24, 1.2, light=(.6, .5, -.5), post=chain_(lambda im, cam: glint(im, cam, h + d * 2.0, bump(t, .40, .10), 1.5), lambda im, cam: im * (1 - wht) + wht * np.array([.86, .93, 1.])))

# ---------------------------------------------------------------- 31 "while he slept."
@shot(31)
def s31(t, c):
    D = dur(31); o = ease(t, .82, .90); k = ease(t, 0, D); a = sleeper(t, 0, 0, 90, 0); a.hand("L", (.30, -.80, .2), (1, -.3, -.3), curl=26); a.p.arm("L", a.sh["upperarm01.L"] + a.F @ V3(1.2, -4.6, .6), a.F @ V3(1, -.3, .2), a.p.hand_R("L", a.F @ V3(-.2, -1, .1), a.F @ V3(0, 0, -1))); a.p.arm("R", a.sh["upperarm01.R"] + a.F @ V3(-1.0, -4.8, .4), a.F @ V3(-1, -.3, .2), a.p.hand_R("R", a.F @ V3(.2, -1, .1), a.F @ V3(0, 0, -1)))
    a.done(); hd = a.p.at("head", (0, 0, .4)); M = Who("seated", a, dict(lid=1.14 - 1.04 * o, look=(0, 0), knit=.5 * o, brow=-.01 * o, smile=.1 * (1 - o)), t, sk="l31", grade=(.96, .78, .70), sdir=(.2, 1., .4), bare=True, group="b"); cam = Cam(hd + V3(3.4 - 1.6 * k, 6.0 - .6 * k, 15.5 - 3.5 * k), hd + V3(2.2 - 1.2 * k, .4, 0), 42, roll=-2 + 2 * k)
    return scene(cam, nightroom((-9., -2., 8.)), [Obj(bed(4.0, 0, 90, 24, 9.6), at=V3(4, G + 3, 0), group="b", grade=(.88, .72, .66)), M], t, 12, .8, post=lambda im, cam: im * (1 - .55 * (1 - ease(t, 0, .22))) + .55 * (1 - ease(t, 0, .22)) * np.array([.86, .93, 1.]))

# ================================================================ F: he got up
# ---------------------------------------------------------------- 32 "But Liyongo got up,"
@shot(32)
def s32(t, c):
    D = dur(32); u = ease(t, .10, .95); k = ease(t, 0, D); a = sitter("archer", 1.6, -8, -10, 4.6, chest=(30 - 30 * u, 0, 0), head=(22 - 18 * u, 0, 0)) if False else Act(actor("archer"), 1.6, -8 + 3.0 * u, -10); a.torso(.12 * math.sin(t * 21) * (1 - u), (a.hipy - (G + 6.0)) * (1 - u), -.4 * (1 - u), (0, 0, 0), (34 - 32 * u, 0, 0), (26 - 18 * u, -8, 0)); [a.foot(S, yaw=14, pole=(.12, .7, 1), w=V3(1.6 + sx * (a.fx + .8), a.ank, -3.6 + .4 * sx)) for S, sx in (("L", 1), ("R", -1))]
    a.hand("L", lerp((.35, -.80, .35), (.42, -.62, .20), u), (1, -.2, -.7), (.1, -1, .4), (1, .1, .2), 50); a.hand("R", (-.10, -.86, .46), (1, -.3, -.5), (-.9, .05, .1), (0, .1, -1), 14, 3)
    M = Who("archer", a, dict(lid=.22, knit=.8, brow=-.014, look=(-.25, -.1), smile=-.35), t, sk="l32", grade=(1.0, .80, .70), sdir=(-.7, .1, .6)); v = 5.0; b = Act(actor("son"), -6.2, 2.0 + 1.6 * ease(t, .2, 1.2), 156); b.torso(0, .8 * ease(t, .2, .8), -.8 * ease(t, .2, .8), (0, 0, 0), (-12 * ease(t, .2, .8), 0, 0), (-14, 0, 0)); b.stand(.3, .7); [b.hand(S, (.22, -.22, .52), (1, -.7, -.4), (.10, 1, .4), (0, .4, -1), 14, 9) for S in "LR"]; nd = Obj([needle(V3(.6, G + .15, 4.6), V3(1, 0, .3), 3.0, .11)], at=V3(-1, G, 4.5))
    cam = Cam((-1.4 + 1.0 * k, -5.4, 31 - 1.5 * k), (.2, 2.0 + 1.6 * u, -6), 50, roll=-3 + 3 * k); return scene(cam, nightroom((-9., -4., 8.)), [Obj(bed(4.6, -10.5, 78, 22, 9), at=V3(4, G + 3, -10), grade=(.74, .60, .62)), M, nd, Who("son", b, {}, t, sk="n32", grade=(.56, .46, .58), blur=.5)], t, 36, .8, light=(.5, .5, -.6), shadow=dict(LAMPSH, dark=.55))

# ---------------------------------------------------------------- 33 "took his bow,"
@shot(33)
def s33(t, c):
    D = dur(33); g = ease(t, .05, .40); pl = ease(t, .50, .95); k = ease(t, 0, D); base = V3(-.15 - .65 * pl, 4.2 + .9 * pl, 2.0 + 1.6 * pl); an = 10 - 14 * pl; u = rot(Z, -an) @ Y; z = V3(0, 0, 1); m, _ = bow(base, np.stack([np.cross(u, z), u, z], 1), 0., 19., arrow=False); a = Act(actor("archer"), -5.0 - .6 * pl, 0, 62); a.torso(0, 0, .5 * g, (0, 0, 0), (4, 0, 0), (4, 0, 0)); a.stand(.2, .4); down(a, "L")
    if g < .98: a.hand("R", (0, 0, 0), (.3, -1, -.3), (0, .10, 1), (1, .15, .1), (20 + 10 * g, 24 + 10 * g, 28 + 10 * g, 32 + 10 * g), 6, (6, 4), w=lerp(V3(-3.4, 1.0, 3.6), base + V3(-1.7, -.1, 1.0), g))
    else: a.grip("R", base + V3(.55, 0, .35), u, (-.2, 0, 1), pole=(.3, -1, -.3), flip=-1, world=True)
    M = Who("archer", a, dict(lid=.26, knit=.6, look=(.2, 0)), t, sk="l33", grade=(1.0, .80, .70), sdir=(-.6, .2, .7), group="g"); cam = Cam((-1.0 + .8 * k, 4.6, 20 - 1.6 * k), (-.4, 4.7, 0), 42, roll=2 - 2 * k); return scene(cam, nightroom((-9., 6., 8.)), [Obj(m, at=base, group="g", grade=(1.0, .82, .72)), M], t, 18, 1.3, light=(.6, .5, -.5))

# ---------------------------------------------------------------- 34 "and knelt by the well, ready to shoot."
def bend(t, a, b): return ease(t, a, b)
@shot(34)
def s34(t, c):
    D = dur(34); kn = ease(t, .35, 1.0); pl = ease(t, 1.15, 1.75); k = ease(t, 0, D); a, m = archer("archer", -1.2, 0, 44, pl, kneel=kn if kn > .02 else 0., head=(4 + 2 * kn, 0, 2)); r = a.nk + a.F @ V3(-1.75, -.05, -.75); a.hand("R", (0, 0, 0), (1, .25, -.9), (-.95, .05, .5), (0, .2, 1), (58, 62, 66, 72), 0, (30, 24), w=r)
    M = Who("archer", a, dict(lid=.25, knit=.7, brow=-.01, look=(.1, 0), smile=-.2), t, extra=m, sk="l34", grade=GG, sdir=(-.7, .4, .5)); cam = Cam((5.4 - 2.4 * k, -4.4 + .2 * k, 38 - 9.0 * k), (.2, 1.6 + .8 * k, 0), 46, roll=2 - 2 * k)
    return scene(cam, swahili("gold"), [wellobj(-9.5, -10, grade=GG), M], t, 36, 1., light=(-.6, .45, .4), shadow=LOWSUN, pre=lambda im, cam: dust(im, cam, [(1.5, 3, t - .95, 3), (-3, -2, t - 1.0, 5)], "#f0c890") if t > .95 else im)

# ---------------------------------------------------------------- 35 "And he never moved again."
@shot(35)
def s35(t, c):
    D = dur(35); k = ease(t, 0, D); a, m = dead(t, -1.2, 0, 44); cam = Cam((3.0 + .6 * k, -4.2, 29 + 7 * k), (.0, 2.4 - .6 * k, 0), 46); w = keys(t, (0, (1., 0, 0, 0)), (.35, (1., 0, 0, 0)), (.75, (0, 1., 0, 0)), (.95, (0, 1., 0, 0)), (1.25, (0, 0, 1., 0)), (1.45, (0, 0, 1., 0)), (1.8, (0, 0, 0, 1.))); G_4 = np.array([GG, DG, NG, (1.0, .92, .90)]); g = tuple(np.asarray(w) @ G_4); lid = .30 + .32 * ease(t, .1, 1.2)
    def bg(c_):
        o = 0
        for q, n in zip(w, ("gold", "dusk", "night", "dawn")): o = o + float(q) * swahili(n).render(c_, focus=34, blur=1., t=t * 9) if q > .004 else o
        return o
    M = Who("archer", a, dict(lid=lid, look=(0, -.35 * ease(t, .1, 1.2))), t, extra=m, sk="l35", grade=g, sdir=(-.7, .4, .5)); la = -.6 + 1.6 * k; return dict(cam=cam, bg=bg, items=[wellobj(-9.5, -10, grade=g), M], light=(la, .55, .35), shadow=dict(blur=6, dark=.40, col="#1c1a38"))

# ================================================================ G: what it cost
# ---------------------------------------------------------------- 36 "The son had been promised a princess."
@shot(36)
def s36(t, c):
    D = dur(36); k = ease(t, 0, D); tn = ease(t, 1.45, 1.95); br, dr = idle(t); p = Act(actor("princess"), 5.0, -10.5, -20 + 96 * tn); p.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), (8 * tn, -14 + 20 * tn, 0)); p.stand(.1, .3); clasp(p); a = sitter("sultan", -1.6, -11.5, 6, 4.6, head=(4, -6, 0)); up = ease(t, .95, 1.25); a.hand("L", (0, 0, 0), (1, -.4, -.5), (0, -.25, 1), (0, 1, .1), 20, 6, w=V3(1.4, G + 8.0, -10.2)); a.hand("R", lerp((.20, -.70, .55), (.62, .02, .52), up), (1, -.6, -.3), lerp((0, -.4, 1), (.1, 1, .15), up), lerp((.3, 1, 0), (0, .1, -1), up), 8, 6)
    b = Act(actor("son"), -6.6, 3.6, 154); b.torso(-br, dr, 0, (0, 0, 0), (3 * up, 0, 0), (4, 10, 0)); b.stand(.1, .3); b.hand("R", lerp((.25, -.82, .1), (.10, -.62, .60), ease(t, .1, .6)), (1, -.5, -.3), (0, .2, 1), (0, 1, -.1), 14, 6); down(b, "L")
    cam = Cam((-1.8 + 1.6 * k, 3.2, 35 - 3.0 * k), (.4, 1.6, -8), 45, roll=-1.2 + 1.2 * k); return scene(cam, dayroom(), [Obj(parasol(-1.6, -15.0), at=V3(-1.6, 8, -15), grade=IN), Obj(throne(-1.6, -12.1, 6), at=V3(-1.6, G + 6, -12.1), group="u", grade=IN), Who("sultan", a, dict(lid=.42, look=(-.1, -.1), smirk=.3 * (1 - up), knit=.2), t, sk="u36", group="u", grade=IN), Who("princess", p, dict(lid=.27 + .06 * tn, look=(-.3 + .3 * tn, 0), smile=-.06), t, sk="p36", grade=IN), Who("son", b, {}, t, sk="n36", grade=(.92, .84, .80), blur=.4)], t, 44, .7, light=(.5, .8, .35), shadow=LAMPSH)

# ---------------------------------------------------------------- 37 "What would it take for you?"
@shot(37)
def s37(t, c):
    D = dur(37); k = ease(t, 0, D); g = ease(t, .15, .65); br, dr = idle(t); b = Act(actor("son"), 0, 0, 0); b.torso(br, dr, .2 * g, (0, 0, 0), (2, 0, 0), (4, 0, 3)); b.stand(.1, .3); down(b, "L"); b.hand("R", lerp((.06, -.46, .66), (-.02, -.26, .92), g), (1, -.7, -.3), (.12, .02, 1), (0, -1, .1), (12, 16, 20, 26), 5, (4, 2)); b.p.solve(); pm = b.p.P["finger3-1.R"] * .55 + b.p.P["wrist.R"] * .45 + V3(0, .42, 0); d = nrm(V3(.96, .02, -.22)); nd = Obj([needle(pm + d * 1.5, d, 3.0, .11)], at=pm, group="p", grade=DG)
    M = Who("son", b, dict(lid=.22 + .8 * bump(t, .95, .05), knit=-.7, brow=.03, look=(0, -.35 + .38 * ease(t, .55, .75)), smile=-.16), t, sk="n37", grade=DG, sdir=(-.6, .3, .7), group="p"); cam = Cam((.4 - 1.0 * k, 6.4, 22 - 2.8 * k), (-.7, 5.4, 0), 43, roll=1.2 - 1.2 * k)
    return scene(cam, swahili("dusk"), [M, nd], t, 19, 1.5, light=(.3, .4, -.9), shadow=LOWSUN, post=lambda im, cam: glint(im, cam, pm + d * 1.5, bump(t, 1.25, .14), 1.4, rot_=t))

# ---------------------------------------------------------------- 38 "Enemies have to guess where it hurts."
@shot(38)
def s38(t, c):
    D = dur(38); k = ease(t, 0, D); br, dr = idle(t); a = Act(actor("liyongo"), 0, -3.5, -6 + 12 * math.sin(t * 1.4)); a.torso(br, dr, 0, (0, 0, 0), (-3, 0, 0), (-3, 14 * math.sin(t * 2.2), 0)); a.stand(.4, .3, 16); a.fist("L", (.30, -.78, .12), n=(1, 0, .2)); a.fist("R", (.30, -.78, .12), n=(1, 0, .2)); it = []
    aim = [(.0, .55, 1.05, 1.5), (.25, .8, 1.35, 1.9)]; tg = [[V3(0, 9.2, -2.2), V3(-1.6, 5.4, -1.6), V3(.4, -1.0, -2), V3(1.4, 6.6, -2)], [V3(.6, 7.0, -2), V3(1.4, 1.8, -2), V3(-.4, 8.8, -2.2), V3(-.6, 3.2, -1.8)]]
    for i, (l, x, z, y) in enumerate((("guard1", -6.6, 6.0, 142), ("guard2", 6.8, 5.2, 216))):
        q = tg[i][0]
        for u, p in zip(aim[i][1:], tg[i][1:]): q = lerp(q, p, ease(t, u, u + .16))
        b = Act(actor(l), x, z, y); jb = max([bump(t, u - .05, .05) for u in aim[i][1:]]); b.torso(0, .25, .5 * jb, (0, 0, 0), (10, 0, 0), (0, 0, 0)); b.stand(.12, .1, 16); s0 = (b.shoulder("L") + b.shoulder("R")) / 2 + V3(0, -1.6, 0) + b.F @ V3(-.4, 0, 3.1 + .7 * jb); d = nrm(q - s0); b.grip("L", s0 + d * 2.0, d, (.4, .8, .2), pole=(1, -.6, -.2), world=True); b.grip("R", s0 - d * 1.6, d, (.6, .6, -.4), pole=(1, -.3, -.8), world=True); it.append(Who(l, b, dict(knit=.3, lid=.2), t, extra=spear(s0 - d * 2.3, s0 + d * 6.4), sk=f"g38{i}", group=f"g{i}"))
    M = Who("liyongo", a, dict(lid=.29, smirk=.55, look=(.3 * math.sin(t * 2.2), -.15), arch=(.03, 0)), t, sk="l38", sdir=(.6, .4, .7)); cam = Cam((1.8 - 1.8 * k, 1.8 - .6 * k, 38 - 3 * k), (0, 2.2, -2), 47, roll=-1.5 + 1.5 * k); return scene(cam, swahili("day"), [M] + it, t, 38, .9, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 39 "Family already knows."
@shot(39)
def s39(t, c):
    D = dur(39); k = ease(t, 0, D); a, m = dead(t, 0, 0, 44); g = ease(t, .15, 1.0); sL = a.sh["upperarm01.R"]; b = Act(actor("mother"), -5.6 + .7 * g, -2.4, 62); br, dr = idle(t); b.torso(br, dr, .3 * g, (0, 0, 0), (4 * g, 0, 0), (10 * g, 10 * g, 8 * g)); b.stand(.1, .3); b.hand("L", lerp((.25, -.80, .1), (0, 0, 0), 0), curl=20); b.hand("L", (0, 0, 0), (1, -.6, -.3), (.15, -.25, 1), (0, 1, .2), (18, 22, 26, 30), 6, (8, 6), w=lerp(b.shoulder("L") + b.F @ V3(1, -4, 1), sL + V3(-1.25, 1.25, .2), g)); tochest(b, "R", -.40)
    n = stander("son", 9.8, -40, -14, t, 2, "down", dict(knit=-.5), head=(16, 0, 0), grade=DG, sk="n39", blur=1.0); cam = Cam((4.0 - 1.8 * k, -4.4 + .8 * k, 33 + 5 * k), (-.8 + .1 * k, 2.4 - 1.0 * k, 0), 46, roll=-1.5 * (1 - k)); return scene(cam, swahili("dusk"), [n, wellobj(-11.5, -14, grade=DG), Who("mother", b, dict(lid=.36 + .66 * ease(t, 1.5, 1.9), look=(.2, -.2), knit=-.6, smile=-.1), t, sk="m39", grade=DG, sdir=(.5, .3, -.4), group="e"), Who("archer", a, dict(lid=.62, look=(0, -.35)), t, extra=m, sk="l39", grade=DG, sdir=(.5, .3, -.4), group="e")], t, 32, 1., light=(.3, .4, -.8), shadow=LOWSUN)
