"""The shots. Times inside a shot are seconds since its cut."""
from inkedkit import *
from inkedkit import mh
from inkedkit.cow import CowPose, cow_walk
from things import *
from sets import *

def idle(t, s=0., amt=1.): return .06 * amt * math.sin(t * 2.3 + s), .05 * amt * math.sin(t * 2.3 + s)
def bump(t, a, w=.06): return math.exp(-((t - a) / w) ** 2)
class Who(Fig):
    def __init__(s, look, a, ex=None, t=0., extra=(), **k): a.done(); s.t = t; super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=list(extra), **k)
def scene(cam, bg, items, t, focus=26., blur=.8, **k): return dict(cam=cam, bg=lambda c: bg.render(c, focus=focus, blur=blur, t=t), items=items, **k)
def chain(*f):
    def g(im, cam):
        for q in f: im = q(im, cam) if q else im
        return im
    return g
SUN = (.45, .75, .55); SH = dict(blur=4, dark=.42, col="#1d3524"); LOWSUN = dict(blur=5, dark=.46, col="#2a1f30"); MOON = dict(blur=5, dark=.5, col="#040a18"); CLOUDSH = dict(blur=7, dark=.26, col="#6d6a90")
NG = (.60, .72, .98); EG = (.72, .78, 1.0); DG = (1.0, .84, .76); COLD = (.80, .86, 1.05)       # moonlight, evening in the sky, dusk, Death
CW = dict(col="#fff9ec", dark="#d6c6cc"); CE = dict(col="#b9c0dc", dark="#5a6490"); CS = dict(col="#ecd0c0", dark="#8f7d9c"); CD = dict(col="#3c4270", dark="#14162e")

# ---------------------------------------------------------------- shared staging
def down(a, S, k=1.): return a.hand(S, (.25, -.84, .08), curl=26)
def hips(a, S): return a.hand(S, (.46, -.52, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44)
def tochest(a, S, up=-.34): return a.hand(S, (-.18, up, .42), (1, -.6, -.2), (-.8, .25, .3), (.2, -.2, 1), 14, 3)
def clasp(a): a.hand("L", (-.02, -.60, .40), (1, -.4, -.3), (-.85, -.25, .4), (.3, .3, .8), 24, 2); return a.hand("R", (.02, -.62, .44), (1, -.4, -.3), (-.85, -.25, .4), (.3, .3, .8), 24, 2)
def stander(look, x, z, yaw, t, s=0, arms="down", ex=None, head=(0, 0, 0), lift=0., **k):
    a = Act(actor(look), x, z, yaw, lift); br, dr = idle(t, s * 1.7); a.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), head); a.stand(.12, .3 + .2 * (s % 2))
    if arms == "hips": hips(a, "L"); hips(a, "R")
    elif arms == "clasp": clasp(a)
    elif arms == "chest": tochest(a, "L"); down(a, "R")
    else: down(a, "L"); down(a, "R")
    return Who(look, a, dict(dict(lid=.27), **(ex or {})), t, sk=k.pop("sk", f"{look}{x:.0f}{z:.0f}"), **k)
def heap(P, t, drift=.5, **c):
    """Cartoon clouds that breathe. P: (x, y above the ground, z, size, seed)."""
    pf = [(V3(x + drift * math.sin(t * .8 + s), G + y + .15 * math.sin(t * 1.3 + s * 2), z), r * (1 + .03 * math.sin(t * 1.7 + s)), s, .75 + .25 * ((s * 7) % 5) / 4) for x, y, z, r, s in P]; return lambda im, cam: smoke(im, cam, pf, **c)
def shaft(im, cam, top, foot, r0, r1, amt=.35, col="#fff2c4"):
    """A soft beam of light from top to foot."""
    a, b = cam.proj(np.array([top, foot])); k0, k1 = r0 * cam.f / a[2], r1 * cam.f / b[2]; m = np.zeros((H // 4, W // 4), np.float32); n = nrm(np.array([-(b[1] - a[1]), b[0] - a[0]])); P = np.array([a[:2] + n * k0, b[:2] + n * k1, b[:2] - n * k1, a[:2] - n * k0]); cv2.fillPoly(m, [np.round(P / 4 * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 14), (W, H))[..., None] * amt; return np.clip(im + (np.array(bgr(col), np.float32) / 255 - im * .35) * m, 0, 1)
def birds(im, cam, t, n=7, seed=2, at=(0, 60, -400), col=(.16, .20, .24)):
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n): u = r.random(4); p = np.asarray(at, float) + V3((u[0] - .5) * 130 + 26 * t, (u[1] - .5) * 46 + 3 * math.sin(t + i), 60 * u[2]); q = cam.proj(p[None])[0]; s = 7. * (.7 + .6 * u[3]) * cam.f / q[2]; f = .55 * math.sin(t * 11 + i * 2); P = catmull(np.array([(-1, -f), (-.45, -.32 - .3 * f), (0, 0), (.45, -.32 - .3 * f), (1, -f)]), 5) * s + q[:2]; cv2.polylines(im, [np.round(P * 16).astype(np.int32)], False, col, 5, cv2.LINE_AA, 4)
    return im
def beast(x, z, yaw, t, neck=0., head=0., turn=0., tail=None, horn=1., **k): p = CowPose((x, 0, z), yaw, neck=neck + 1.5 * math.sin(t * 1.7), head=head, turn=turn, tail=math.sin(t * 2.6) if tail is None else tail); return Longhorn(p, 0, horn, **k)
def floor(t, seed=1, n=16, y=-1.6, z=(-34, 10), wide=34, hole=9., **c):
    """Low heaps of cloud all round the feet, leaving the middle clear."""
    r = np.random.default_rng(seed); P = []
    while len(P) < n:
        x, zz = r.uniform(-wide, wide), r.uniform(*z)
        if math.hypot(x, zz) > hole and not (zz > -4 and abs(x) < 13): P.append((x, y + r.uniform(-.5, .5), zz, r.uniform(2.6, 4.6), len(P) + seed * 10))
    return heap(P, t, **(c or CW))

# ================================================================ A: the hook
# ---------------------------------------------------------------- 1 "They beat every test"
@shot(1)
def s1(t, c):
    D = dur(1); up = .35 + .65 * ease(t, -.05, .26); k = ease(t, 0, D); j = V3(-.1, 1.2 + 9.4 * up + .25 * math.sin(t * 9) * up, 1.0); br, dr = idle(t)
    a = Act(actor("kintu"), -3.8, 0, 6); a.torso(br + .2 * up, .2 * (1 - up), 0, (0, 0, 0), (-4 * up, 0, 0), (-7 * up, 6, 0)); a.stand(.3, .4, 16); a.hand("L", (0, 0, 0), (.6, -.5, -.6), lerp((0, -1, .3), (-.1, 1, .1), up), (1, 0, .3), 48, 2, w=j + V3(-.40, -.5, .2)); a.fist("R", lerp((.3, -.8, .2), (.52, .50, .30), up), (1, -.4, -.3), (0, 1, .2), (.6, .2, .6))
    b = Act(actor("nambi"), 3.7, -.3, -6); b.torso(-br - .1 * up, .1, 0, (0, 0, 0), (-3 * up, 0, 0), (-6 * up, -6, 0)); b.stand(.1, .3); b.hand("R", (0, 0, 0), (.6, -.5, -.6), lerp((0, -1, .3), (-.1, 1, .1), up), (1, 0, .3), 48, 2, w=j + V3(.40, -.5, .2)); hips(b, "L")
    e = dict(smile=.55 * up + .1, open=.40 * up, lid=.22, brow=.03 * up); cam = Cam((2.6 - 2.2 * k, -3.6 + .6 * k, 35 - 4.5 * k), (0, 3.2 + .6 * k, 0), 44, roll=-3 + 3 * k)
    return scene(cam, court("day"), [Who("kintu", a, e, t, sk="k1", group="p"), Who("nambi", b, dict(e, open=.22 * up), t, sk="n1", group="p"), beast(-15.5, -17, 38, t, neck=-6, turn=10, blur=.8)], t, 32, .9, light=(-.4, .8, .5), shadow=CLOUDSH, mid=floor(t, 1), post=heap([(-9.5, -1.2, 9, 3.4, 3), (10, -1.5, 10, 3.8, 4)], t, **CW))

# ---------------------------------------------------------------- 2 "the king of the sky could set."
@shot(2)
def s2(t, c):
    D = dur(2); k = ease(t, 0, D); g = ease(t, .30, .75); fl = max(0, 1 - abs(t - .82) / .10) + .7 * max(0, 1 - abs(t - 1.02) / .12); br, dr = idle(t, 0, 1.6); a = Act(actor("ggulu"), 0, 0, 0); a.torso(br, dr, .8 * g, (0, 0, 0), (8 * g, 0, 0), (13 + 5 * g, 0, 0)); a.stand(.8, .3, 18)
    a.hand("L", lerp((.35, -.78, .15), (.52, -.16, .62), g), (.9, -.6, -.3), lerp((0, -1, .3), (.25, .35, .9), g), lerp((1, 0, .2), (.1, .9, -.35), g), 14, 8); a.hand("R", lerp((.35, -.78, .15), (.52, -.16, .62), g), (.9, -.6, -.3), lerp((0, -1, .3), (.25, .35, .9), g), lerp((1, 0, .2), (.1, .9, -.35), g), 14, 8)
    M = Who("ggulu", a, dict(lid=.30, knit=.55, brow=-.01, look=(0, -.35), smile=-.2), t, sk="g2", sdir=(-.4, .5, .9), grade=(.96 + .12 * fl, .92 + .14 * fl, .98 + .16 * fl)); cam = Cam(V3(-2.6 + 2.6 * k, G + 1.4, 25.5 - 2.5 * k) + jitter(t, [.82], .3), (0, 1.4 + .8 * k, 0), 52, roll=4 - 4 * k)
    return scene(cam, court("storm"), [M], t, 22, 1., light=(.3, .5, -.8), shadow=CLOUDSH, pre=heap([(-15, 15, -22, 7, 1), (14, 20, -26, 8, 2), (-20, 27, -30, 9, 3), (4, 31, -34, 8, 4), (22, 9, -24, 6, 5)], t, **CS), post=chain(heap([(-7.6, -.6, 6, 3.0, 6), (7.4, -.9, 6.5, 3.2, 7), (0, -2.6, 8, 3, 8)], t, **CS), lambda im, cam: np.clip(im + .22 * fl, 0, 1)))

# ---------------------------------------------------------------- 3 "Then Death followed them home,"
def hold(a, b, p):
    """a's left hand and b's right hand joined at p."""
    a.hand("L", (0, 0, 0), (1, -.3, -.8), (.05, -1, .15), (1, 0, .1), 40, 1, w=p + V3(-.28, .75, 0)); b.hand("R", (0, 0, 0), (1, -.3, -.8), (.05, -1, .15), (1, 0, .1), 40, 1, w=p + V3(.28, .75, .1))
def death(x, z, yaw, t, k=1., arms="down", ex=None, lift=0., grade=COLD, **q):
    """Walumbe: he does not walk, he glides, on smoke."""
    a = Act(actor("walumbe"), x, z, yaw, lift); a.torso(.12 * math.sin(t * 1.1), .12 * math.sin(t * 1.7), 0, (0, 0, 0), (4, 0, 0), q.pop("head", (6, 0, 0))); a.stand(-.1, 0, 4)
    if arms == "down": a.hand("L", (.22, -.86, .10), curl=16, spread=5); a.hand("R", (.22, -.86, .10), curl=16, spread=5)
    elif callable(arms): arms(a)
    return Who("walumbe", a, dict(dict(lid=.34, look=(0, -.1), smile=.0), **(ex or {})), t, grade=grade, sk=q.pop("sk", "w"), **q)
def trail(x, z, t, n=9, r=2.0, back=1.5, seed=0): return [(x + 2.6 * math.sin(i * 2.4 + t * .9), -.7 + .4 * math.sin(i + t * 1.7), z + 1.2 * math.cos(i * 1.7) - back * (i % 3), r * (.75 + .1 * (i % 4)), i + seed) for i in range(n)]
@shot(3)
def s3(t, c):
    D = dur(3); v = 7.; k = ease(t, .1, D); z = -4 + v * t; a = walk(actor("kintu"), v * t, -3.0, -4, 0, step=6.6, arms="R", clench=34); b = walk(actor("nambi"), v * t, 3.0, -4.2, 0, step=6.6, cadence=.5, arms="L", clench=30); hold(a, b, V3(0, -1.6, z + .4))
    P = [Who("kintu", a, dict(lid=.25, smile=.3, look=(.25, .05)), t, sk="k3", group="p", grade=NG), Who("nambi", b, dict(lid=.25, smile=.3, look=(-.25, .05)), t, sk="n3", group="p", grade=NG)]; zw = z - 11 + 1.0 * k; Wm = death(0, zw, 0, t, lift=-1.6 + 5.4 * k, grade=(.80, .84, .98), head=(12, 0, 0), ex=dict(look=(0, -.35)), sdir=(.5, .2, .4), blur=.4)
    cam = Cam((1.4 - 1.4 * k, -2.0 + 2.2 * k, z + 31 - 1.5 * k), (0, .2 + 4.4 * k, z - 4), 44, roll=2 - 2 * k); return scene(cam, buganda("night"), [Wm] + P, t, 30, .9, light=(0, .45, -1), shadow=MOON, mid=heap(trail(0, zw, t, 10, 2.6), t, **CD), pre=lambda im, cam: drifting(im, cam, t, NIGHT["mist"], .30, 0, 9, (z - 90, z - 20), 4, 26, 5))

# ---------------------------------------------------------------- 4 "because of a chicken."
@shot(4)
def s4(t, c):
    D = dur(4); k = ease(t, 0, D); lk = 62 - 62 * ease(t, .46, .60) + 26 * ease(t, 1.30, 1.40); hen = Bird(0, 0, 18, t, 0, look=lk, tilt=3 * bump(t, .62, .1), puff=.35 * ease(t, .66, .8), k=1.0, grade=(.72, .78, 1.0)); gr = Tufts([(-3.2, -1.6, 2.2, 1), (3.4, -2.2, 2.6, 2), (-4.6, -4, 2.4, 3), (4.9, .6, 1.6, 4), (-2.6, 2.4, 1.1, 5)], t, cols=("grassc", "grassc_d"), grade=(.55, .68, .95))
    cam = Cam((.8 - .8 * k, G + 3.0, 15.5 - 3.4 * k), (.2, G + 3.3 + .5 * k, 0), 38, roll=-2 + 2 * k); return scene(cam, buganda("night", "hen", seed=36), [gr, hen], t, 14, 1.3, light=(-.5, .55, -.8), shadow=MOON)

# ================================================================ B: the first man
# ---------------------------------------------------------------- 5 "In Buganda, they say Kintu was the first man,"
@shot(5)
def s5(t, c):
    D = dur(5); k = ease(t, 0, D); a = Act(actor("kintu"), 0, -4, 0); br, dr = idle(t); h = keys(t, (0, 0.), (.6, 0.), (1.4, 34.), (2.1, 34.), (3.0, -28.)); a.torso(br, dr, 0, (0, .15 * h, 0), (0, .35 * h, 0), (-3, .8 * h, 0)); a.stand(.2, .4, 14); hips(a, "R"); s_ = ease(t, 1.0, 1.5) * (1 - ease(t, 2.2, 2.6)); a.hand("L", lerp((.25, -.82, .10), (.10, .62, .50), s_), (1, .1, -.3), lerp((0, -1, .3), (-1, .12, .1), s_), lerp((1, 0, .2), (0, -1, .2), s_), 10, 2)
    cam = Cam(lerp((-10, 5.5, 74), (-1.0, -1.5, 33), k), lerp((0, 9.5, -40), (0, 2.6, -4), k), 46, roll=0); gr = Tufts([(x, z, 2.4, i) for i, (x, z) in enumerate([(-9, 8), (8, 11), (-14, 0), (13, 3), (-6, 16), (5, 19), (17, 12), (-17, 14)])], t, cols=("grassc", "grassc_d"), grade=(1.0, .92, .8))
    return scene(cam, buganda("dawn"), [Who("kintu", a, dict(lid=.24, look=(h / 60, .1), smile=.05), t, sk="k5"), gr], t, 34, .6, light=(-.2, .35, -1), shadow=LOWSUN, mid=lambda im, cam: drifting(im, cam, t, DAWN["mist"], .55, 0, 12, (-240, -50), 5, 34, 6), post=lambda im, cam: birds(im, cam, t, 8, 3, (-30, 70, -300)))

# ---------------------------------------------------------------- 6 "alone with one cow."
@shot(6)
def s6(t, c):
    D = dur(6); k = t / D; n = ease(t, .35, .70); cw = beast(8.6, -1.4, -82, t, neck=8 - 5 * n, head=6, turn=-10 - 12 * n, group="q"); a = Act(actor("kintu"), -4.4, -1.2, 38); br, dr = idle(t); a.torso(br - .35 * n, dr, 0, (0, 0, 0), (0, 4, 3 * n), (4, 20 + 6 * n, 5 * n)); a.stand(.25, .4, 14); mz = cw.p.at("head", (0, 12.9, 8.3)); a.hand("L", (0, 0, 0), (1, .2, -.3), (.2, -.35, 1), (.1, -1, .1), 16, 4, w=mz + V3(-.6, .9 + .2 * math.sin(t * 7), 1.0)); hips(a, "R")
    cam = Cam((-1.0 + 1.2 * k, .6, 31 - 1.6 * k), (.6, 1.0, 0), 45, roll=1.5 - 2.5 * k); return scene(cam, buganda("dawn"), [cw, Who("kintu", a, dict(lid=.25, smile=.32 * n + .05, look=(.4, -.05)), t, sk="k6", group="q")], t, 31, .9, light=(-.4, .5, .7), shadow=LOWSUN)

# ---------------------------------------------------------------- 7 "Then Nambi came down from the sky,"
@shot(7)
def s7(t, c):
    D = dur(7); k = ease(t, -.3, D); y = 30 - 24.5 * k; sw = math.sin(t * 2.2); b = Act(actor("nambi"), 3.2, -9, -8, y); b.torso(.2 * sw, 0, 0, (4, 0, 2 * sw), (-3, 0, -2 * sw), (12, -4, 0)); b.foot("L", -.1, .5, 8, pitch=34).foot("R", -.1, -.4, 8, pitch=40)
    for S in "LR": b.hand(S, (.66, -.46 + .05 * sw, .16), (.8, -.6, -.5), (.8, -.45, .3), (.2, .8, -.4), 12, 7)
    N = Who("nambi", b, dict(lid=.34, smile=.25, look=(-.15, -.35)), t, sk="n7", grade=(1.06, 1.03, .96)); a = Act(actor("kintu"), -6.4, 5, 158); u = ease(t, .2, .8); a.torso(0, 0, -.3 * u, (0, 0, 0), (-6 * u, 0, 0), (-24 * u, 0, 0)); a.stand(.3, .4, 14); a.hand("R", lerp((.25, -.84, .1), (.12, .60, .42), u), (1, .1, -.3), lerp((0, -1, .3), (-1, .1, .1), u), lerp((1, 0, .2), (0, -1, .2), u), 10, 2); down(a, "L")
    P = [(3.2 + 2.6 * math.cos(i * 1.3 + t * .3), y - .5 - .9 * (i % 2), -9 + 1.5 * math.sin(i * 1.9), 2.0 + .3 * (i % 3), i) for i in range(8)]; cam = Cam((-1.0 + .6 * k, G + 3.2, 27), (.2, 7.4 - 2.6 * k, -4), 56, roll=-2 + 2 * k)
    return scene(cam, buganda("dawn", "up", seed=34), [N, Who("kintu", a, {}, t, sk="k7"), beast(-15.5, 1.5, 62, t, neck=-22, head=-8)], t, 30, .8, light=(-.2, .9, .3), shadow=LOWSUN, pre=chain(lambda im, cam: shaft(im, cam, V3(9, 70, -60), V3(3.2, G, -9), 9, 8, .55), heap([(8, 34, -40, 8, 21), (-8, 41, -46, 10, 22), (20, 44, -50, 11, 23), (4, 47, -44, 8, 24)], t, **CW)), mid=heap(P[:4], t, .2, **CW), post=heap([(x, yy, z + 3, r * .8, s) for x, yy, z, r, s in P[4:]], t, .2, **CW))

# ---------------------------------------------------------------- 8 "and chose him."
@shot(8)
def s8(t, c):
    D = dur(8); k = t / D; p = ease(t, .02, .24); m = ease(t, .30, .52); a = Act(actor("kintu"), -4.6, -1.0, 34); a.torso(0, .05 * math.sin(t * 3), -.3 * m, (0, 0, 0), (-4 * m, 0, 0), (0, 16 - 6 * m, 4 * m)); a.stand(.2, .3); a.hand("R", lerp((.25, -.82, .1), (-.16, -.30, .40), m), (1, -.5, -.2), lerp((0, -1, .3), (-.9, .15, .1), m), lerp((1, 0, .2), (.1, -.2, 1), m), lerp((26, 29, 33, 37), (4, 58, 64, 70), m), 2); down(a, "L")
    b = Act(actor("nambi"), 6.0, 2.2, -62); b.torso(0, 0, 0, (0, 0, 0), (2, 0, 0), (0, -12, 0)); b.stand(.1, .3); b.hand("R", lerp((.2, -.7, .4), (-.06, -.02, .93), p), (1, -.5, -.3), lerp((0, -.6, 1), (-.1, .02, 1), p), (.9, .4, 0), (2, 64, 70, 74), 0, (30, 20)); hips(b, "L")
    cam = Cam((1.4 - .8 * k, 2.6, 31 - 2.0 * k), (.6, 2.8, 0), 41, roll=1 - 2 * k); return scene(cam, buganda("dawn"), [beast(-1.0, -19, 4, t, neck=2, turn=-16 + 30 * m), Who("kintu", a, dict(lid=.18, brow=.07 * m, arch=(.02, .06), look=(.45, 0), smile=.10 * m, open=.12 * m), t, sk="k8"), Who("nambi", b, dict(lid=.28, smile=.4, look=(-.1, 0)), t, sk="n8")], t, 25, 1.1, light=(-.4, .6, .6), shadow=LOWSUN)

# ================================================================ C: the tests
# ---------------------------------------------------------------- 9 "Her father, Ggulu, set the tests."
POINT = (2, 66, 72, 76)
def dais(x=0., z=0., r=8.5, h=2.6): return Obj([lathe([(0, 0), (r * 1.18, 0), (r * 1.18, h * .5), (r, h * .5), (r, h), (0, h)], "cloud", V3(x, G, z), n=60)], at=V3(x, G + 1, z), sdir=(-.4, .8, .4))
@shot(9)
def s9(t, c):
    D = dur(9); k = ease(t, 0, D); g = ease(t, 1.35, 1.75); br, dr = idle(t); a = Act(actor("ggulu"), 1.2, -11, -10, 2.6); a.torso(br, dr, .4 * g, (0, 0, 0), (3, 8 * g, 0), (9, -14 + 10 * g, 0)); a.stand(.5, .3, 16); hips(a, "L"); a.hand("R", lerp((.25, -.82, .1), (.56, .36, .46), g), (.8, -.6, -.4), lerp((0, -1, .3), (.35, .85, .4), g), lerp((1, 0, .2), (.1, .4, -.9), g), 12, 8)
    M = Who("ggulu", a, dict(lid=.28, knit=.3, look=(-.2, -.25), open=.30 * said(t, ((1.5, 1.8), (1.86, 2.4)))), t, sk="g9"); b = Act(actor("kintu"), -6.0, 4.0, 162); b.torso(-br, dr, 0, (0, 0, 0), (0, 0, 0), (-12, 8, 0)); b.stand(.25, .3); down(b, "L"); down(b, "R")
    N = stander("nambi", 9.6, -9.5, -26, t, 1, "clasp", dict(look=(-.4, -.1), smile=.05), lift=0); cam = Cam((-1.0 + 1.6 * k, -1.4, 28 - 2 * k), (.2, 1.4, -6), 50, roll=1.5 - 1.5 * k)
    return scene(cam, court("day"), [dais(1.2, -11.5), M, N, stander("usher", -11.5, -15, 24, t, 2, "clasp", blur=.5), Who("kintu", b, {}, t, sk="k9", blur=.5)], t, 38, .8, light=(-.4, .8, .5), shadow=CLOUDSH, mid=floor(t, 3, 12), post=heap([(9, -1.6, 10, 3.6, 3)], t, **CW))
def said(t, W): return max([0.] + [math.sin(math.pi * (t - a) / (b - a)) for a, b in W if a <= t < b])

# ---------------------------------------------------------------- 10 "Eat enough food"
FOOD = ("mash", "plantain", "roots", "meat", "fish")
@shot(10)
def s10(t, c):
    D = dur(10); k = t / D; u = ease(t, .12, .40); it = [Obj(bowlfood(x, z, FOOD[(i * 2) % 5], i), at=V3(x, G + 1.5, z), group="f") for i, (x, z) in enumerate([(-7.0, 8), (-1.8, 9.2), (3.4, 8.6), (8.6, 7.4), (-4.4, 4.6), (1.0, 5.0), (6.2, 4.2), (-9.6, 3.2)])]
    a = Act(actor("kintu"), -.6, -3.4, 0); a.torso(0, .1, -.8 * u, (0, 0, 0), (12 - 16 * u, 0, 0), (14 - 14 * u, 14 * math.sin(t * 5), 0)); a.stand(.3, .2); a.hand("L", lerp((.25, -.8, .2), (.60, .02, .40), u), (.8, -.6, -.4), lerp((0, -1, .3), (.35, .9, .3), u), lerp((1, 0, .2), (0, -.1, -1), u), 8, 12); a.hand("R", lerp((.25, -.8, .2), (.60, .02, .40), u), (.8, -.6, -.4), lerp((0, -1, .3), (.35, .9, .3), u), lerp((1, 0, .2), (0, -.1, -1), u), 8, 12)
    cam = Cam((1.5 - 1.5 * k, 3.4 + .8 * k, 27.5 + 2.0 * k), (0, -.2, 0), 46, roll=-2 + 2 * k); return scene(cam, court("day", "hall"), [Who("kintu", a, dict(lid=.30 - .22 * u, brow=.07 * u, open=.30 * u, look=(0, -.5), round=.4 * u), t, sk="k10")] + it, t, 28, .9, light=(-.4, .9, .3), shadow=CLOUDSH, mid=floor(t, 4, 9))

# ---------------------------------------------------------------- 11 "for a whole village."
def pit(im, cam, at, r, col="#2a2f55", rim="#8f86a6"):
    """A round hole in the ground."""
    th = np.linspace(0, 2 * math.pi, 60, endpoint=False); im = np.ascontiguousarray(im).astype(np.float32); at = np.asarray(at, float)
    for k, cc in ((1.10, rim), (1.0, col)): q = cam.proj(at + np.c_[np.cos(th) * r * k * (1 + .04 * np.sin(th * 5)), np.zeros(60), np.sin(th) * r * k * (1 + .04 * np.sin(th * 5))]); cv2.fillPoly(im, [np.round(q[:, :2] * 16).astype(np.int32)], tuple(float(v) / 255 for v in bgr(cc)), cv2.LINE_AA, 4)
    cv2.polylines(im, [np.round(q[:, :2] * 16).astype(np.int32)], True, (.09, .06, .08), 6, cv2.LINE_AA, 4); return im
@shot(11)
def s11(t, c):
    D = dur(11); k = t / D; H0 = V3(4.6, G + .03, 3.6); it = []; r = np.random.default_rng(4)
    for i, (x, y, z) in enumerate([(-10, 0, -9), (-5, 0, -10), (0, 0, -10.5), (5, 0, -10), (10, 0, -9), (-7.5, 4, -10), (-2.5, 4, -10.5), (2.5, 4, -10.5), (7.5, 4, -10), (-5, 8, -10.5), (0, 8, -10.8), (5, 8, -10.5), (-2.5, 12, -10.8), (2.5, 12, -10.8), (0, 16, -11)]): it.append(Obj(bowlfood(x, z, FOOD[(i * 3 + 1) % 5], i, y), at=V3(x, G + y + 1.5, z), group="m", blur=.5))
    a = Act(actor("kintu"), -3.4, 1.0, 62); a.torso(0, .5, .6, (4, 0, 0), (16, 0, 0), (2, -46 + 34 * ease(t, .8, 1.05), 0)); a.stand(.4, .8, 14); bc = V3(1.6, -1.2 + .12 * math.sin(t * 14), 3.0); R = rot(Z, -74)
    for S, dz in (("L", -1.9), ("R", 1.9)): a.hand(S, (0, 0, 0), (1, -.6, -.3), (.1, .1, 1), (.9, .1, .2), 20, 6, w=bc + V3(-1.6, -.2, dz * -1.0))
    bk = basket(0, 0, 2.3, 2.1, at=(0, 0, 0)); bk = moved(bk, R, bc - R @ V3(0, 1.0, 0)); fall = []
    for i in range(14):
        u = (t * 1.5 + i / 14) % 1; q = V3(bc[0] + 1.5 + 1.8 * u + .5 * math.sin(i * 2.3), bc[1] - .4 - 7.0 * u * u - .3 * math.cos(i), bc[2] + .4 * u + .8 * math.sin(i * 1.7))
        if q[1] > G + .1: fall.append(ball(q, .62, ("meat", "mash", "madder", "plant", "fishc")[i % 5], (1.3, .85, .9), rot(Z, 200 * u + i * 40), 11))
    cam = Cam((2.2 - 1.4 * k, 1.8, 34 - 2.5 * k), (.4, .6, 0), 46, roll=2 - 3 * k); return scene(cam, court("day", "hall"), it + [Who("kintu", a, dict(lid=.34, look=(.55 - .3 * k, 0), smirk=.5, smile=.25, arch=(.0, .05)), t, sk="k11", group="k"), Obj([bk], at=bc, group="k"), Obj(fall, at=V3(3, -4, 3.4))], t, 33, .9, light=(-.4, .9, .3), shadow=CLOUDSH, mid=chain(floor(t, 5, 8), lambda im, cam: pit(im, cam, H0, 4.0)))

# ---------------------------------------------------------------- 12 "Fill a pot with nothing but dew."
@shot(12)
def s12(t, c):
    D = dur(12); k = ease(t, 0, D); fill = .05 + .95 * ease(t, .2, 1.9); P0 = V3(1.2, G, 3.4); kk = 1.25; rim = P0 + V3(0, 5.1 * kk, 0)
    a = Act(actor("kintu"), -5.2, -2.4, 36); a.sink(1.); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (14, 6, 0), (18 - 6 * ease(t, 1.7, 2.1), 4, 0)); a.foot("L", .3, 0, 6).foot("R", .3, 0, 10); a.hand("L", (0, 0, 0), (1, -.4, -.3), (.3, -.45, 1), (.2, .9, .2), 12, 6, w=P0 + V3(-2.5, 3.6, -1.0)); a.hand("R", (0, 0, 0), (1, -.5, -.3), (.55, -.3, 1), (.1, .9, .3), 12, 6, w=P0 + V3(-2.9, 2.2, 1.6))
    L = [((10.5, 3.4, 1.5), (6.4, 4.2, 2.6), (2.3, 1.0, 3.3)), ((9.8, 8.6, 3.8), (6.4, 7.4, 3.9), (1.9, 2.6, 3.7)), ((6.6, 13.0, .5), (4.2, 9.4, 2.0), (1.5, 4.6, 3.2))]; dl = []; lv = []
    for i, Q in enumerate(L):
        Q = [np.asarray(q, float) + V3(0, .12 * math.sin(t * 3 + i) * j, 0) for j, q in enumerate(Q)]; lv.append(leafblade(Q, 1.35 + .15 * i, up=V3(0, .35, 1))); T_ = .56; ph = (t / T_ + i * .37) % 1; pth = catmull(np.array(Q), 12); e = pth[-1]
        dl.append((pth[int((len(pth) - 1) * (.45 + .55 * ph))] + V3(0, .22, .15), .20)); dl.append((pth[int(len(pth) * .30)] + V3(0, .25, .2), .17)); dl.append((pth[int(len(pth) * .62)] + V3(0, .25, .25), .13)); y = e[1] - 26 * (ph * T_) ** 2 * 1.0; y > rim[1] - .6 and dl.append((V3(e[0], y, e[2]), .22))
    gr = Tufts([(x, z, 2.6, i) for i, (x, z) in enumerate([(-9, -4), (7.5, -2.5), (9.5, 1), (-7.6, 4.5), (5.6, 6.6), (-3.2, 7.6)])], t, cols=("grassc", "grassc_d")); gd = [(V3(x + .7 * math.sin(i * 2.1), G + 1.5 + .7 * math.cos(i), z + .5), .10) for i, (x, z) in enumerate([(-9, -4), (7.5, -2.5), (9.5, 1), (-7.6, 4.5), (5.6, 6.6), (-3.2, 7.6), (6.0, 6.8), (-7.2, 4.8)])]
    cam = Cam((2.6 - 1.6 * k, 5.2 + 1.2 * k, 24.5 - 3.5 * k), (-.6, -1.9, 1), 42, roll=-1.5 + 1.5 * k); return scene(cam, buganda("dawn", "dew", seed=38), [gr, Who("kintu", a, dict(lid=.36, look=(.25, -.55), smile=.15 + .35 * ease(t, 1.7, 2.1)), t, sk="k12", group="p"), Obj(pot(P0[0], P0[2], kk, fill=fill), group="p"), Obj(lv, at=V3(3, 4, 3))], t, 24, 1., light=(-.5, .6, .5), shadow=LOWSUN, post=lambda im, cam: drops(im, cam, dl + gd))

# ---------------------------------------------------------------- 13, 14 "Find his own cow in a herd that all looked the same."
@shot(13)
def s13(t, c):
    D = dur(13); k = t / D; it = []; r = np.random.default_rng(5)
    for i, (x, z) in enumerate([(-13, -14), (0, -15), (13, -14), (-20, -28), (-7, -29), (7, -29), (20, -28), (-14, -43), (0, -44), (14, -43)]): it.append(beast(x, z, 0, t, neck=3, head=4, turn=10 * math.sin(t * 2.0), tail=math.sin(t * 2.4), blur=.5 + (z < -20) * .4))
    v = 6.; a = walk(actor("kintu"), v * t, -6.5, 1, 90, step=6.0, arms="L", head=(0, 58, 0)); a.hand("R", (.16, .40 + .03 * math.sin(t * 22), .16), (1, .1, -.4), (-.7, .6, -.1), (0, .1, -1), 34, 4); cam = Cam((-2.0 + 3.0 * k, 5.0, 38), (-1.0 + 2.6 * k, .4, -6), 47, roll=-1 + 2 * k)
    return scene(cam, court("day", "herd", huts=None), it + [Who("kintu", a, dict(lid=.22, knit=-.4, brow=.03, look=(.3, 0), smile=-.2), t, sk="k13")], t, 38, .7, light=(-.4, .9, .3), shadow=CLOUDSH, mid=floor(t, 7, 10, z=(-60, 6), wide=44, hole=15))
@shot(14)
def s14(t, c):
    D = dur(14); k = t / D; tw = 17 * ease(t, .50, .68) - 34 * ease(t, .98, 1.16); it = [beast(x, z, 0, t, neck=nn, head=6, turn=tw, tail=0, group=None) for x, z, nn in ((-8.2, -10, 6), (8.2, -10, 6), (0, -25, -2), (-15.5, -26, -2), (15.5, -26, -2))]
    a = Act(actor("kintu"), 0, -1.4, 0); a.torso(0, .4 - .4 * ease(t, .05, .22), 0, (0, 0, 0), (2, 0, 0), (0, -40 + 80 * ease(t, .28, .56) - 40 * ease(t, .92, 1.1), 0)); a.stand(.1, .2); [a.hand(S, (.46, .06, .34), (.9, -.7, -.3), (.55, .80, .2), (0, .1, -1), 10, 10) for S in "LR"]
    cam = Cam((.6 - .6 * k, 3.6, 33.5 - 2.5 * k), (0, 1.9, -4), 45, roll=1 - 2 * k); return scene(cam, court("day", "herd", huts=None), it + [Who("kintu", a, dict(lid=.20, brow=.05, knit=-.5, look=(-.5 + ease(t, .28, .56) - .5 * ease(t, .92, 1.1), 0), smile=-.25), t, sk="k14")], t, 29, .9, light=(-.4, .9, .3), shadow=CLOUDSH)

# ---------------------------------------------------------------- 15, 16 "A bee landed on the right one."
def beepath(u): """From off the picture, a loop, and down to the horn: 0..1."""; q = 1 - u; return V3(-7.5 * q ** 1.2 + 1.6 * math.sin(u * 9.0) * q, 2.6 * math.sin(u * 7.5) * q + 1.4 * q, 2.6 * q * math.cos(u * 6))
@shot(15)
def s15(t, c):
    D = dur(15); u = .15 + .70 * ease(t, 0, D + .15); cw = beast(5.0, -9, -24, t, neck=0, turn=6); tip = V3(1.4, 4.6, 0); p = tip + beepath(u); q = tip + beepath(u + .02); d = q - p; B = Bee(p, math.degrees(math.atan2(d[0], d[2])) * .6 + 40, t, .78, -8); tr = [tip + beepath(max(.0, u - .30 + .30 * i / 24)) for i in range(25)]
    cam = Cam((-1.2 + 1.6 * u, 4.4, 15.5), (p[0] * .8 + .5, 4.0, 0), 42, roll=-3 + 4 * u); return scene(cam, court("day", "herd", huts=None), [beast(-9.5, -21, 10, t, blur=1.8), cw, B], t, 15.5, 1.3, light=(-.4, .9, .3), shadow=CLOUDSH, post=lambda im, cam: buzz(im, cam, tr[:-3]))
@shot(16)
def s16(t, c):
    D = dur(16); k = t / D; ld = .16; cw = beast(5.4, -1.6, -40, t, neck=-2, head=4, turn=-6 + 5 * bump(t, .5, .1)); tip = cw.horntip(1, .40); u = min(1., .80 + .20 * ease(t, 0, ld)); B = Bee(tip + V3(0, .62, .1) + beepath(u) * (u < 1), 60, t, .62, 0, still=1. if t > ld else 0.)
    g = ease(t, .30, .52); a = Act(actor("kintu"), -5.8, 1.2, 52); a.torso(0, 0, .5 * g, (0, 0, 0), (4 * g, 0, 0), (-6 * g, 4, 0)); a.stand(.3, .5, 14); a.hand("L", lerp((.25, -.82, .1), (.16, .22, .92), g), (1, -.4, -.3), lerp((0, -1, .3), (-.1, .35, 1), g), lerp((1, 0, .2), (.95, .2, 0), g), lerp((26, 29, 33, 37), POINT, g), 0, (20, 12)); down(a, "R")
    cam = Cam((-.8 + .8 * k, 3.4, 32 - 2.5 * k), (-.2, 3.0 + .5 * k, 0), 45, roll=-2 + 2 * k); return scene(cam, court("day", "herd", huts=None), [beast(-10, -18, 20, t, blur=1.), beast(15.5, -19, -10, t, blur=1.), cw, Who("kintu", a, dict(lid=.18, smile=.55 * g, open=.35 * g, brow=.05 * g, look=(.2, .15)), t, sk="k16"), B], t, 28, .9, light=(-.4, .9, .3), shadow=CLOUDSH, post=lambda im, cam: slashes(im, cam, tip + V3(0, .7, 0), t - ld, 9, 5, 1.0, 3.0))

# ================================================================ D: the warning
# ---------------------------------------------------------------- 17 "So Ggulu let them go,"
@shot(17)
def s17(t, c):
    D = dur(17); k = ease(t, 0, D); g = ease(t, .05, .45); v = 4.6; br, dr = idle(t); a = Act(actor("ggulu"), -5.6, -10.5, 22, 2.6); a.torso(br, dr, .3, (0, 0, 0), (4, 4, 0), (8, 4, 0)); a.stand(.4, .3, 16); a.hand("L", lerp((.25, -.80, .2), (.44, .14, .74), g), (.8, -.6, -.4), lerp((0, -1, .3), (.25, .55, .85), g), lerp((1, 0, .2), (.1, .75, -.7), g), 10, 6); down(a, "R")
    kz = -1.5 + v * t; w = walk(actor("kintu"), v * t, 1.6, -1.5, 14, step=6.2, arms="R", clench=34); w2 = walk(actor("nambi"), v * t, 7.0, -3.0, 14, step=6.2, cadence=.5, arms="L", clench=30); m = (w.shoulder("L") + w2.shoulder("R")) / 2 + V3(.2, -4.6, .8); hold(w, w2, m)
    cw = Longhorn(cow_walk(v * t * .9, 17.5, -20, 4, t=t), 0); hen = Bird(-3.6 + 1.2 * t, 4.0 + v * t * .9, 14, t, v * t, k=.8, look=10 * math.sin(t * 6)); e = dict(lid=.24, smile=.45)
    cam = Cam((-1.0 + 3.0 * k, .6, 37 - 1.0 * k), (1.6 + 1.6 * k, 1.0, -3), 51, roll=1.5 - 2 * k); return scene(cam, court("day"), [dais(-5.6, -11), Who("ggulu", a, dict(lid=.30, smile=.15, look=(.25, -.25)), t, sk="g17"), cw, Who("kintu", w, dict(e, look=(.2, 0)), t, sk="k17", group="p"), Who("nambi", w2, dict(e, look=(-.2, 0)), t, sk="n17", group="p"), hen], t, 38, .8, light=(-.4, .9, .3), shadow=CLOUDSH, mid=floor(t, 9, 10))

# ---------------------------------------------------------------- 18 "with one warning:"
@shot(18)
def s18(t, c):
    D = dur(18); k = ease(t, 0, D); g = ease(t, .10, .36); br, dr = idle(t); a = Act(actor("ggulu"), 0, 0, -8); a.torso(br, dr, .8 * g, (0, 0, 0), (7 * g, -6 * g, 0), (9 + 4 * g, 6, 0)); a.stand(.4, .3); a.hand("R", lerp((.25, -.80, .2), (-.14, .06, .66), g), (.9, -.6, -.3), lerp((0, -1, .3), (-.05, 1, .15), g), lerp((1, 0, .2), (.15, .1, -1), g), lerp((26, 29, 33, 37), POINT, g), 0, (24, 16)); down(a, "L")
    M = Who("ggulu", a, dict(lid=.28, knit=.55, brow=-.005, look=(.05, -.2), smile=-.15), t, sk="g18", sdir=(-.5, .4, .8), grade=(.98, .95, .98)); cam = Cam((2.0 - 1.4 * k, 1.6 + .8 * k, 24 - 3.0 * k), (-.6, 4.4 + .3 * k, 0), 42, roll=2 - 2 * k); return scene(cam, court("storm"), [M], t, 21, 1.2, light=(.3, .5, -.8), shadow=CLOUDSH, pre=heap([(-14, 13, -24, 7, 1), (15, 17, -28, 8, 2)], t, **CS))

# ---------------------------------------------------------------- 19 "leave now,"
@shot(19)
def s19(t, c):
    D = dur(19); k = t / D; n = bump(t, .34, .12) + .8 * bump(t, .66, .10); a = Act(actor("kintu"), -3.2, 0, 14); a.torso(0, .1, 0, (0, 0, 0), (3 * n, 0, 0), (-8 + 13 * n, -4, 0)); a.stand(.2, .3); b = Act(actor("nambi"), 3.0, -.8, -12); b.torso(0, .1, 0, (0, 0, 0), (0, 0, 0), (-8 + 6 * n, 4, 0)); b.stand(.1, .3); hold(a, b, V3(-.1, -1.9, 1.0)); down(a, "R"); tochest(b, "L")
    cam = Cam((-1.4 + 1.2 * k, 6.4 + .2 * k, 24.5 - 1.6 * k), (0, 4.2, 0), 42, roll=-1.5 + 1.5 * k); return scene(cam, court("storm"), [Who("kintu", a, dict(lid=.19, brow=.05, knit=-.3, look=(.05, .35), smile=-.05), t, sk="k19", group="p", grade=(1., .94, .97)), Who("nambi", b, dict(lid=.19, brow=.05, knit=-.3, look=(-.05, .35)), t, sk="n19", group="p", grade=(1., .94, .97))], t, 24, 1.1, light=(.3, .5, -.8), shadow=CLOUDSH, pre=heap([(-14, 9, -24, 7, 1), (15, 12, -28, 8, 2)], t, **CS))

# ---------------------------------------------------------------- 20 "and don't come back for anything."
@shot(20)
def s20(t, c):
    D = dur(20); k = ease(t, 0, D); fl = max(0, 1 - abs(t - 1.42) / .10) + .6 * max(0, 1 - abs(t - 1.62) / .12); sp = said(t, ((.02, .16), (.20, .42), (.48, .74), (.78, 1.0), (1.04, 1.28), (1.36, 1.62), (1.64, 1.92))); sh = 3 * math.sin(t * 7) * (t < 1.9); a = Act(actor("ggulu"), 0, 0, 0); a.torso(0, 0, .6 * k, (0, 0, 0), (8, 0, 0), (10 + 3 * k, sh, 0)); a.stand(.4, .3)
    a.hand("R", (-.12, .10, .70), (.9, -.7, -.3), (-.05, 1, .15 + .12 * math.sin(t * 7)), (.15, .1, -1), POINT, 0, (24, 16)); down(a, "L"); M = Who("ggulu", a, dict(lid=.27, knit=.75, brow=-.015, look=(0, -.12), open=.42 * sp, smile=-.2), t, sk="g20", sdir=(-.5, .3, .8), grade=(.94 + .10 * fl, .90 + .12 * fl, .98 + .14 * fl)); 
    cam = Cam(V3(.4 - .4 * k, 4.6 + .4 * k, 19.5 - 4.4 * k) + jitter(t, [1.42], .22), (0, 6.1 + .5 * k, 0), 40 - 1 * k, roll=-1.5 + 1.5 * k); return scene(cam, court("storm"), [M], t, 18, 1.6, light=(.3, .5, -.8), shadow=CLOUDSH, pre=heap([(-12, 11, -24, 7, 1), (13, 15, -28, 8, 2), (1, 20, -30, 7, 3)], t, **CS), post=lambda im, cam: np.clip(im + .16 * fl, 0, 1))

# ---------------------------------------------------------------- 21 "Because Nambi had a brother, Walumbe."
def veil(im, amt, col="#12142c"): return im * (1 - amt) + np.array(bgr(col), np.float32) / 255 * amt
@shot(21)
def s21(t, c):
    D = dur(21); k = ease(t, 0, D); tn = ease(t, .35, .85); o = ease(t, .95, 2.0); br, dr = idle(t); b = Act(actor("nambi"), 3.7, 1.6, -14); b.torso(br, dr, 0, (0, 0, 0), (0, 6 * tn, 0), (0, 20 * tn - 6, 0)); b.stand(.1, .3); tochest(b, "R", -.36); down(b, "L")
    N = Who("nambi", b, dict(lid=.24, knit=-.45 * tn, brow=.02 * tn, look=(.55 * tn, .0), smile=-.12 * tn), t, sk="n21", grade=EG, blur=.9 * o); wx = -13.5 + 7.2 * o; Wm = death(wx, -13 + 2.2 * o, 18, t, ex=dict(look=(.25, -.1), lid=.36), grade=(.80, .84, .98), head=(6, 8, 0), sk="w21")
    post_ = Obj(fence(-26, -9.6, -9.6, 24), at=V3(-14, 0, -9.6), grade=(.52, .58, .84)); cam = Cam((1.2 - 1.2 * k, 2.8, 35 - 1.5 * k), (-.9 * k, 2.6, 0), 45, roll=1 - k); return scene(cam, court("eve"), [Wm, post_, N], t, 33 + 9 * o, 1., light=(-.3, .4, -.9), shadow=dict(CLOUDSH, col="#1a1e40", dark=.4), mid=chain(floor(t, 11, 9, **CE), heap(trail(wx, -11 + 2.2 * o, t, 8, 2.2), t, **CD)))

# ---------------------------------------------------------------- 22 "And Walumbe is Death."
@shot(22)
def s22(t, c):
    D = dur(22); k = ease(t, 0, D); q = ease(t, 1.32, 1.52); dk = ease(t, .2, 1.6); Wm = death(0, 0, 0, t, ex=dict(lid=1.02 - .74 * q, look=(0, .0), smile=-.12), grade=(.90, .93, 1.04), head=(16 - 14 * q, 0, 0), sk="w22", sdir=(-.7, .5, .5)); cam = Cam(V3(.8 - .8 * k, 7.0 + .6 * k, 23 - 9.5 * k) + jitter(t, [1.49], .18), (0, 7.4 + 1.5 * k, 0), 40, roll=-2 + 2 * k)
    return scene(cam, court("eve"), [Wm], t, 20, 1.8, light=(-.3, .4, -.9), pre=lambda im, cam: veil(im, .62 * dk), post=heap([(x, 6.8 + y + 1.0 * math.sin(t + i), z, r, i) for i, (x, y, z, r) in enumerate([(-6.4, -5.5, 3, 2.4), (6.6, -6.0, 3, 2.6), (-3.4, -8.4, 4.5, 2.2), (3.4, -8.6, 4.5, 2.3), (0, -9.6, 5, 2.2), (-8.5, -1.5, -3, 2.0), (8.8, -2.5, -3, 2.2)])], t, .8, **CD))

# ================================================================ E: turning back
# ---------------------------------------------------------------- 23 "On the way down,"
@shot(23)
def s23(t, c):
    D = dur(23); k = t / D; v = 5.5; far = Above(buganda("day"), 62); a = walk(actor("kintu"), v * t, 1.0, 0, 90, step=5.6, arms="R", clench=34, lean=2); b = walk(actor("nambi"), v * t, -5.6, -.6, 90, step=5.6, cadence=.5, arms="L", clench=30, lean=2); hen = Bird(6.6 + v * t, 1.6, 90, t, v * t, k=.8); cw = Longhorn(cow_walk(v * t, -23, -4, 90, t=t), 0); hold2(a, b, t)
    r = np.random.default_rng(3); P = [(x, -3.0 + r.uniform(-.4, .4), z, r.uniform(3.2, 4.6), i) for i, (x, z) in enumerate([(q, zz) for q in range(-44, 50, 5) for zz in (-6, 5)])]
    cam = Cam((-3.0 + 5.0 * k, 9.0, 58), (-2.0 + 4.0 * k, -3.0, 0), 44, roll=-13); return scene(cam, far, [cw, Who("nambi", b, dict(lid=.25, smile=.35), t, sk="n23", group="p"), Who("kintu", a, dict(lid=.25, smile=.35), t, sk="k23", group="p"), hen], t, 58, .3, light=(-.4, .9, .3), mid=heap([p for p in P if p[2] < 0], t, .2, **CW), post=heap([p for p in P if p[2] > 0], t, .2, **CW))
def hold2(a, b, t):
    """One leading the other by the hand, seen from the side."""
    p = a.shoulder("L") * .5 + b.shoulder("L") * .5 + V3(0, -4.3, .6); a.hand("L", (0, 0, 0), (1, -.2, -.6), (.1, -.7, -.7), (1, 0, .1), 40, 1, w=p + V3(.45, .35, 0)); b.hand("L", (0, 0, 0), (1, -.2, -.6), (.1, -.5, 1), (1, 0, .1), 40, 1, w=p + V3(-.45, .25, .1))

# ---------------------------------------------------------------- 24 "Nambi remembered the millet for her hen."
def cradled(t, a, flap=0., look=0.):
    """The hen held against her chest."""
    H_ = a.shoulder("L") * .5 + a.shoulder("R") * .5 + a.F @ V3(.8, -3.3, 2.5); a.hand("L", (0, 0, 0), (1, -.6, -.4), (-.9, .05, .5), (.1, .8, .5), 20, 3, w=H_ + a.F @ V3(2.3, -.6, .9)); h = Bird(H_[0], H_[2], 70, t, 0, lift=H_[1] - 2.6 - G, k=.95, look=look, group="n"); h.ms = [m for m in h.ms if m.mat[0] != ID["beak"] or m.V[:, 1].mean() > H_[1] - 1.0]; return h, H_
@shot(24)
def s24(t, c):
    D = dur(24); k = ease(t, 0, D); st = ease(t, .42, .60); u = min(t, .5); b = Act(actor("nambi"), 2.4, -1 + 2.2 * ease(t, 0, .5), -8); b.torso(.2 * math.sin(t * 9) * (1 - st), .15, -.3 * st, (0, 0, 0), (-3 * st, 0, 0), (-5 * st + 2, 8 - 10 * st, 0)); b.stand(.1, .4 - .3 * st); hen, H_ = cradled(t, b, look=-50 + 90 * ease(t, .8, 1.0)); b.hand("R", lerp((.10, -.55, .5), (.16, .16, .44), st), (1, -.5, -.3), lerp((-.8, .2, .4), (-.35, 1, -.1), st), lerp((.1, -.6, .8), (-.2, .1, -1), st), lerp((22, 25, 28, 32), (10, 14, 18, 24), st), 5, w=lerp(H_ + b.F @ V3(-2.0, .6, 1.2), b.shoulder("R") + b.L2W("R", (.16, .16, .44)) * b.La, st))
    N = Who("nambi", b, dict(lid=.25 - .17 * st, brow=.075 * st, open=.34 * st * (1 - .5 * ease(t, 1.3, 1.7)), round=.7 * st, look=(-.35 * ease(t, 1.0, 1.3), .25 * ease(t, 1.0, 1.3))), t, sk="n24", group="n"); bu = pop(t, .86, 1.12); C0 = V3(-3.9, 9.6, 1.0)
    it = [N, hen]; far = Above(buganda("day"), 62)
    if bu > .02: it.append(Obj(sack(C0 + V3(.1, -1.55, 4.0), .85 * bu), at=C0 + V3(0, 0, 4.), shadow=False))
    cam = Cam((.6 - .6 * k, 4.4, 29.5 - 3.0 * k), (-.3, 4.7, 0), 44, roll=-1 + k); return scene(cam, far, it, t, 28, .6, light=(-.4, .9, .3), mid=chain(floor(t, 13, 12, -2.2, (-30, -2), 30, 6), lambda im, cam: smoke(im, cam, [(C0, 3.3 * bu, 5, 1.), (V3(-1.3, 7.4, 1.6), .55 * bu, 6, 1.), (V3(-.1, 7.6, 2.0), .32 * bu, 7, 1.)], "#fffdf6", "#e2dce2") if bu > .02 else im), post=heap([(-8, -2.4, 7, 3.4, 1), (0, -3.0, 8, 3.4, 2), (8, -2.5, 7, 3.6, 3)], t, **CW))

# ---------------------------------------------------------------- 25 "Kintu begged her to leave it."
@shot(25)
def s25(t, c):
    D = dur(25); k = ease(t, 0, D); far = Above(buganda("day"), 62); q = math.sin(t * 8.5); pl = ease(t, .05, .4); a = Act(actor("kintu"), -8.2, -.8, 66); a.sink(1.); a.torso(0, 0, .3 * pl, (0, 0, 0), (6 + 2 * q, 0, 0), (-16 + 3 * q, 0, 2 * q)); a.foot("L", .3, 0, 6).foot("R", .3, 0, 10); h_ = a.shoulder("L") * .5 + a.shoulder("R") * .5 + a.F @ V3(0, .2 + .22 * q, 4.4)
    a.hand("L", (0, 0, 0), (1, -.6, -.2), (-.12, 1, .35), (1, .1, .1), 12, 2, w=h_ + a.F @ V3(.42, -.9, 0)); a.hand("R", (0, 0, 0), (1, -.6, -.2), (-.12, 1, .35), (1, .1, .1), 12, 2, w=h_ + a.F @ V3(-.42, -.9, 0))
    b = Act(actor("nambi"), 4.4, -.4, 28 + 24 * ease(t, .9, 1.7)); b.torso(*idle(t), 0, (0, 0, 0), (0, -8, 0), (4, -34 + 60 * ease(t, .85, 1.5), 0)); b.stand(.1, .4); hen, H_ = cradled(t, b, look=20 * math.sin(t * 5)); down(b, "R")
    cam = Cam((-.6 + 1.2 * k, 1.8, 35 - 2.0 * k), (.6, .9, 0), 47, roll=1 - 1.5 * k); return scene(cam, far, [Who("kintu", a, dict(lid=.17, brow=.06, knit=-.9, look=(.2, .3), open=.30 * said(t, ((.1, .4), (.5, .8), (1.0, 1.25), (1.35, 1.7))), smile=-.3), t, sk="k25"), Who("nambi", b, dict(lid=.29, look=(-.3 + .7 * ease(t, .85, 1.5), -.1), smile=-.05, smirk=.1), t, sk="n25", group="n"), hen], t, 32, .5, light=(-.4, .9, .3), mid=floor(t, 14, 14, -2.2, (-30, -2), 32, 7), post=heap([(-9, -2.2, 8, 3.2, 1), (1, -3.0, 9, 3.4, 2), (9.5, -2.4, 8, 3.4, 3)], t, **CW))

# ---------------------------------------------------------------- 26 "She turned back,"
@shot(26)
def s26(t, c):
    D = dur(26); k = t / D; v = 15.; a = walk(actor("nambi"), v * t, 1.4, 1.5, 180, step=7.4, lean=6, clench=40); g = ease(t, .10, .40); b = Act(actor("kintu"), -7.2, 9.5, 158); b.torso(0, .2, .8 * g, (0, 0, 0), (9 * g, -6 * g, 0), (-2, -6, 0)); b.stand(.3, .8 * g + .2); b.hand("R", lerp((.25, -.8, .1), (-.02, .06, .96), g), (1, -.5, -.3), lerp((0, -1, .3), (-.1, .25, 1), g), lerp((1, 0, .2), (.25, 1, -.1), g), 8, 10); down(b, "L")
    hen = Bird(4.6, 9.0, 190, t, 0, k=.95, look=30 * math.sin(t * 9)); cam = Cam((-1.6 + .8 * k, 2.2, 33 - 2.5 * k), (.8, 1.2, -8), 47, roll=-2 + 3 * k); return scene(cam, court("storm", "gate", huts=((2, -96, 1.7, 4, 0.),)), [Who("nambi", a, {}, t, sk="n26", grade=(1., .95, .98)), Who("kintu", b, {}, t, sk="k26", blur=.5, grade=(1., .95, .98)), hen], t, 40, .8, light=(.3, .5, -.8), shadow=CLOUDSH, mid=floor(t, 15, 16, z=(-60, 4), wide=40), post=heap([(9, -1.8, 12, 3.2, 3)], t, **CS))

# ---------------------------------------------------------------- 27 "just for a moment."
@shot(27)
def s27(t, c):
    D = dur(27); k = ease(t, 0, D); g = ease(t, .10, .42); lf = ease(t, .50, .85); S0 = V3(.6, G, 0); sh = ease(t, .55, 1.35); at = S0 + V3(0, 3.0 * lf, .2 * lf); b = Act(actor("nambi"), 12.6, -1.4, -80); b.sink(1.); b.torso(0, 0, .6 * g - 1.0 * lf, (4, 0, 0), (24 * g - 14 * lf, 0, 0), (10 - 6 * lf, -10 * ease(t, .9, 1.3), 0)); b.foot("L", .2, 0, 6).foot("R", .2, 0, 10); hp = at + V3(.55, 3.0, .1); b.hand("L", (0, 0, 0), (1, -.2, -.4), lerp((-.2, -.5, 1), (0, -.5, 1), g), (.5, .3, .9), lerp(18, 58, ease(t, .38, .52)), 2, w=lerp(V3(4.4, .6, .4), hp + V3(1.0, .45, 0), g)); b.hand("R", (.25, -.7, .1), curl=30)
    def shade_(im, cam):
        """A tall shadow, a head and two shoulders, sliding over the cloud floor to the bag."""
        z = lerp(30, 7.0, sh); x = -2.6 + 2.0 * sh; L = [(3.2, 12), (3.0, 3), (3.6, -.6), (3.0, -2.6), (.9, -3.4), (.9, -4.2), (1.7, -5.0), (2.0, -6.4), (1.4, -7.8), (0, -8.4)]; P = np.array([(x + p, 0, z + q) for p, q in L] + [(x - p, 0, z + q) for p, q in L[-2::-1]], float); P[:, 1] = G + .02; P[:, 2] = np.minimum(P[:, 2], 17); q = cam.proj(P)[:, :2]; m = np.zeros((H // 2, W // 2), np.float32); cv2.fillPoly(m, [np.round(catmull(q, 6, closed=True) / 2 * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 7), (W, H))[..., None] * .72; return im * (1 - m) + np.array(bgr("#1a1c3c"), np.float32) / 255 * m
    dim = 1 - .28 * sh; cam = Cam((-.8 + 1.0 * k, G + 10.5 - .8 * k, 23 - 1.5 * k), (1.4, G + 2.6, -1.0), 44, roll=2 - 2.5 * k); return scene(cam, court("storm", "gate", huts=((2, -96, 1.7, 4, 0.),)), [Obj(sack(at, 1.05), at=at, group="s", grade=(dim, dim, dim + .08)), Who("nambi", b, {}, t, sk="n27", group="s", grade=(dim, dim * .96, 1))], t, 22, 1.2, light=(.3, .9, -.2), shadow=CLOUDSH, mid=chain(floor(t, 17, 8, -1.8, (-26, -9), 24, 10), shade_))

# ================================================================ F: he follows
# ---------------------------------------------------------------- 28 "And Walumbe followed her down."
@shot(28)
def s28(t, c):
    D = dur(28); k = ease(t, 0, D); v = 5.6; x0 = -4.0; b = walk(actor("nambi"), v * t, x0 + 4.4, 0, 90, step=5.8, arms="R", clench=34, head=(0, 14, 0)); at = b.shoulder("L") * .5 + b.shoulder("R") * .5 + b.F @ V3(.9, -5.4, 2.6); b.hand("L", (0, 0, 0), (1, -.6, -.4), (-.8, .1, .6), (.1, 1, .3), 16, 3, w=at + b.F @ V3(1.5, .1, .5)); app = ease(t, .25, 1.2)
    xw = x0 + v * t - 7.6 + 1.6 * app; Wm = death(xw, -2.4, 84, t, lift=1.4, ex=dict(look=(0, -.2), lid=.32), grade=(.86, .90, 1.02), head=(14, 0, 0), sk="w28"); far = Above(buganda("dusk"), 62); r = np.random.default_rng(6); P = [(x, -3.0 + r.uniform(-.4, .4), z, r.uniform(3.0, 4.4), i) for i, (x, z) in enumerate([(q, zz) for q in range(-40, 56, 5) for zz in (-7, 6)])]
    cam = Cam((x0 + v * t + 1.0 * k, 3.4, 44 - 2 * k), (x0 + v * t - .4 + .6 * k, .8, 0), 45, roll=-9); return scene(cam, far, [Wm, Who("nambi", b, dict(lid=.25, smile=.3), t, sk="n28", group="n", grade=(.98, .84, .84)), Obj(sack(at, .72, rot(Y, 90)), at=at, group="n", grade=(.98, .84, .84))], t, 44, .4, light=(.5, .5, -.7), mid=chain(heap([p for p in P if p[2] < 0], t, .2, **CS), heap([(xw + 2.4 * math.sin(i * 2.4), -.4 + .4 * math.sin(i), -1.6 - (i % 3), 1.9, i) for i in range(8)], t, **CD)), post=heap([p for p in P if p[2] > 0], t, .2, **CS))

# ---------------------------------------------------------------- 29 "They say he has hidden"
class Sunk(Who):
    """Somebody going down into a hole: nothing under the ground is drawn."""
    def prep(s, skirts):
        super().prep(skirts); o = []
        for m in s.ms: q = copy.copy(m); q.T = np.where((m.V[m.T][:, :, 1].min(1) > G + .05)[:, None], m.T, 0); o.append(q)
        s.ms = o; s.sm = list(o); return s
@shot(29)
def s29(t, c):
    D = dur(29); k = ease(t, 0, D); dn = 6.8 + 6.6 * ease(t, .05, D + .15); a = Act(actor("walumbe"), 0, 0, 0, -dn); a.torso(0, 0, 0, (0, 0, 0), (3, 0, 0), (2, 0, 0)); a.stand(-.1, 0, 4); [a.hand(S, (.20, -.86, .06), curl=16, spread=5) for S in "LR"]
    M = Sunk("walumbe", a, dict(lid=.30, look=(0, .05)), t, sk="w29", grade=(.88, .92, 1.04), shadow=False, sdir=(.5, .3, .6)); rim = heap([(5.2 * math.sin(i * .9 + .2), -.2, 4.6 * math.cos(i * .9 + .2) - .2, 1.3, i) for i in range(7) if math.cos(i * .9 + .2) < .2], t, **CD)
    gr = Tufts([(-6.6, -1.8, 2.8, 1), (6.8, -2.4, 3.0, 2), (-7.6, 2.0, 2.2, 3), (7.4, 2.4, 2.4, 4), (-3.4, -5.2, 2.6, 5), (3.6, -5.6, 2.4, 6)], t, cols=("grassc", "grassc_d"), grade=(.72, .62, .80)); cam = Cam((-1.2 + 1.2 * k, -1.2 - 2.4 * k, 25 - 2.5 * k), (0, -2.0 - 3.0 * k, 0), 44, roll=1.5 - 1.5 * k)
    return scene(cam, buganda("dusk", "pit", seed=41), [gr, M], t, 25, .9, light=(.3, .4, -.9), mid=chain(lambda im, cam: pit(im, cam, V3(0, G + .03, 0), 4.6, "#0c0d20", "#3a3a34"), rim), post=heap([(3.6 * math.sin(i * 1.5 - 1.6), -.5, 3.9 + .5 * math.cos(i * 2.), 1.0 + .2 * (i % 2), i + 20) for i in range(4)], t, **CD))

# ---------------------------------------------------------------- 30 "under the hills of Buganda ever since."
def eyes(im, cam, at, t, k=1., op=1., look=0.):
    """Two pale eyes in the dark."""
    im = np.ascontiguousarray(im).astype(np.float32)
    for sg in (-1, 1):
        q = cam.proj((np.asarray(at, float) + V3(sg * .62 * k, 0, 0))[None])[0]; R = .40 * k * cam.f / q[2]; th = np.linspace(0, 2 * math.pi, 30, endpoint=False); P = q[:2] + np.c_[np.cos(th) * R, np.sin(th) * R * .50 * op + sg * 0 - np.cos(th) * sg * R * .10]; cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], tuple(float(v) / 255 for v in bgr("#dfe7ff")), cv2.LINE_AA, 4)
        if op > .3: cv2.circle(im, (int((q[0] + look * R * .4) * 8), int(q[1] * 8)), int(R * .36 * 8), (.12, .06, .07), -1, cv2.LINE_AA, 3)
    return im
@shot(30)
def s30(t, c):
    D = dur(30); k = ease(t, 0, D); bl = 1 - bump(t, 1.15, .06); pts = [(0, 4, 4.4), (-17, -26, 5.0), (19, -40, 5.6)]; mid = chain(*[(lambda im, cam, x=x, z=z, r=r: pit(im, cam, V3(x, G + .03, z), r, "#0c0d20", "#3a3a34")) for x, z, r in reversed(pts)], lambda im, cam: eyes(im, cam, V3(0, G - .1, 4.6), t, 1.7, bl, .3 * math.sin(t * 1.4)) if t < 9 else im)
    gr = Tufts([(x, z, 2.6, i) for i, (x, z) in enumerate([(-6, 2), (6.4, 1.4), (-7, 7), (7, 7.6), (-3.4, -1.6), (3.0, -2.2), (-13, -20), (-22, -24), (13, -33), (25, -36)])], t, cols=("grassc", "grassc_d"), grade=(.72, .62, .80)); cam = Cam(lerp((0, G + 5.6, 21), (0, G + 13, 46), k), lerp((0, G + 1.4, 3), (0, G - 3.4, -60), k), 46, roll=0)
    return scene(cam, buganda("dusk", "pit", seed=41), [gr], t, 40, .5, mid=mid, post=chain(heap([(x + 1.6 * math.sin(i * 2 + t), .4 + 2.6 * ((t * .35 + i * .33) % 1), z - 1.0, 1.3 * (1 - .5 * ((t * .35 + i * .33) % 1)), i) for x, z, r in pts[1:] for i in range(3)], t, **CD), lambda im, cam: drifting(im, cam, t, DUSK["mist"], .35, 0, 10, (-200, -40), 5, 26, 5), lambda im, cam: birds(im, cam, t, 6, 4, (-10, 75, -300))))

# ================================================================ G: the question
# ---------------------------------------------------------------- 31 "We all know that urge"
@shot(31)
def s31(t, c):
    D = dur(31); k = ease(t, 0, D); g = ease(t, .15, .85); b = Act(actor("nambi"), 0, 0, 150); br, dr = idle(t); b.torso(br, dr, 0, (0, -8 * g, 0), (0, -26 * g, 0), (0, -58 * g, 0)); b.stand(.1, .4); down(b, "L"); down(b, "R"); cam = Cam((-.8 + .6 * k, 5.4, 21.5 - 2.5 * k), (-.2, 5.2, 0), 40, roll=-1 + k)
    return scene(cam, buganda("dusk"), [Who("nambi", b, dict(lid=.25, knit=-.35, look=(-.45 * g, .0)), t, sk="n31", grade=DG, sdir=(.6, .4, .6))], t, 21, 1.3, light=(.3, .4, -.9), shadow=LOWSUN)

# ---------------------------------------------------------------- 32 "to turn back for something small."
@shot(32)
def s32(t, c):
    D = dur(32); k = t / D; pk = abs(math.sin(max(0, t - .55) * 5.2)) ** 3 * (t > .55); b = Act(actor("nambi"), -10.4, -5.4, 56); b.sink(1.); b.torso(0, 0, 0, (0, 0, 0), (24, 0, 0), (14, 0, 0)); b.foot("L", .2, 0, 6).foot("R", .2, 0, 10); down(b, "R"); b.hand("L", (0, 0, 0), (1, -.3, -.4), (.10, -.05, 1), (0, -1, .05), (12, 14, 18, 24), 3, (8, 4), w=V3(-2.0, G + 3.1, 1.6)); b.done(); W0 = b.p.P["wrist.L"]; pm = (W0 + b.p.P["finger3-2.L"]) / 2 + V3(0, .42, 0)
    hen = Bird(2.5, 2.6, -80, t, 0, peck=.10 + .42 * pk, k=.95, puff=.1, grade=DG); r = np.random.default_rng(8); gs = grains(34, lambda i, q: pm + V3((q[0] - .5) * 1.25, .02 + .16 * q[1], (q[2] - .5) * .75), r=.09) + grains(16, lambda i, q: (lambda u: pm + V3(.75 + .3 * q[0] + .5 * u, -3.0 * u * u * 1.0 - .1, .2 + q[2] * .5) if pm[1] - 3.0 * u * u > G + .15 else None)((t * 1.4 + i / 16) % 1), r=.10, seed=3)
    cam = Cam((-.2 - .5 * k, G + 6.4 - .4 * k, 15.5 - 1.6 * k), (-.5 - .2 * k, G + 3.9, 1.6), 42, roll=1.5 - 1.5 * k); return scene(cam, buganda("dusk", "yard", seed=43), [Who("nambi", b, dict(lid=.40, look=(.2, -.6), smile=.2), t, sk="n32", grade=DG, group="h"), Obj(gs, at=pm, group="h", grade=DG), hen], t, 14, 1.4, light=(.3, .5, -.8), shadow=LOWSUN)

# ---------------------------------------------------------------- 33 "Was Nambi reckless,"
@shot(33)
def s33(t, c):
    D = dur(33); k = ease(t, 0, D); br, dr = idle(t); b = Act(actor("nambi"), .6, 0, -10); b.torso(br, dr, 0, (0, 0, 0), (-2, 0, 0), (-3, 8, 0)); b.stand(.2, .4); hips(b, "L"); at = b.shoulder("R") + b.F @ V3(-1.5, -6.9, 1.6); b.hand("R", (0, 0, 0), (1, .1, -.6), (0, -1, .2), (1, 0, .2), 62, 1, (40, 28), w=at + V3(-.1, 3.1, -.1)); Wm = death(-3.4, -12, 8, t, lift=1.0, ex=dict(look=(.2, -.2)), grade=(.62, .66, .86), blur=1.0, sk="w33")
    cam = Cam((-2.0 + 1.6 * k, -2.6 + .4 * k, 27 - 2.5 * k), (0, 2.2 + .5 * k, 0), 43, roll=-3 + 2 * k); return scene(cam, buganda("dusk"), [Wm, Who("nambi", b, dict(lid=.30, knit=.35, look=(.05, -.1), smirk=.25, brow=-.004), t, sk="n33", grade=DG, group="n", sdir=(.7, .3, .6)), Obj(sack(at - V3(0, 0, 0), .85), at=at, group="n", grade=DG)], t, 26, 1., light=(.3, .4, -.9), shadow=LOWSUN, mid=heap(trail(-3.4, -11, t, 8, 2.0), t, **CD))

# ---------------------------------------------------------------- 34 "or just painfully human?"
@shot(34)
def s34(t, c):
    D = dur(34); k = ease(t, 0, D); br, dr = idle(t); ln = ease(t, .35, 1.25); a = Act(actor("kintu"), -2.3, 0, 10); a.torso(br, dr, 0, (0, 0, 0), (2, 0, -2 * ln), (6 * ln, 14 * ln, -7 * ln)); a.stand(.2, .3); b = Act(actor("nambi"), 2.2, .3, -10); b.torso(-br - .5 * ln, .1, 0, (0, 0, 2 * ln), (3, 0, 4 * ln), (8 * ln, -10 * ln, 17 * ln)); b.stand(.1, .3); a.hand("L", lerp((.25, -.82, .1), (.62, -.06, -.16), 0), curl=26); sh = b.shoulder("L"); a.hand("L", (0, 0, 0), (.6, -.6, -.9), (.9, -.25, .5), (.1, .3, -1), 22, 4, w=b.shoulder("R") + V3(1.4, .45, -1.5)); down(a, "R"); b.hand("L", (-.18, -.52, .42), (1, -.5, -.3), (-.85, -.1, .4), (.2, -.2, 1), 18, 3); b.hand("R", (-.10, -.60, .46), (1, -.5, -.3), (-.85, -.2, .4), (.2, -.2, 1), 18, 3)
    hen = Bird(-8.6 + 1.2 * t, 5.0, 84, t, 1.2 * t, peck=.42 * max(0, math.sin(t * 5)) ** 3, k=.85, grade=DG); far_ = death(16, -66, -10, t, lift=0, grade=(.40, .36, .58), blur=1.2, sk="w34", shadow=False)
    cam = Cam((1.4 - 1.4 * k, 3.4 - .8 * k, 27.5 + 7.5 * k), (0, 3.0 - 1.4 * k, 0), 43, roll=1 - k); return scene(cam, buganda("dusk", "home", huts=houses([(-34, -74, 1.0, 6, .6), (-4, -120, .9, 7, .1)])), [far_, Who("kintu", a, dict(lid=.33, look=(.35, -.1), smile=.12, knit=-.2), t, sk="k34", group="p", grade=DG), Who("nambi", b, dict(lid=.34, look=(-.1, -.25), knit=-.45, smile=.05), t, sk="n34", group="p", grade=DG), hen], t, 32, .9, light=(.3, .4, -.9), shadow=LOWSUN)
