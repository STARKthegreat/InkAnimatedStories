"""The shots. Times inside a shot are seconds since its cut."""
from inkedkit import *
from inkedkit import mh
from inkedkit.room import flames, logs
from sets import *
from things import *
from things import _up
from cast import dressed, HANDO

def idle(t, s=0., amt=1.): return .06 * amt * math.sin(t * 2.3 + s), .05 * amt * math.sin(t * 2.3 + s)
def bump(t, a, w=.06): return math.exp(-((t - a) / w) ** 2)
TROOP = ("askari1", "askari2")
class Who(Fig):
    """A Fig that dresses itself: the full skirts of the women, helmet, fez and boots. floor: nothing below this height is drawn (water)."""
    def __init__(s, look, a, ex=None, t=0., tip=(0, 0, 0), hat=True, extra=(), floor=None, **k):
        a.done(); s.t, s.floor = t, floor; e = list(extra)
        if look == "officer": e += boots(a.p, "officer") + (helmet(a.p, tip) if hat else [])
        if look in TROOP and hat: e += fez(a.p, tip, t)
        super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=e, **k)
    def prep(s, skirts):
        if not s.bare and s.sk not in skirts: skirts[s.sk] = dressed(s.look, sum(map(ord, s.sk)) % 17)
        super().prep(skirts)
        if s.floor is not None:
            o = []
            for m in s.ms: q = copy.copy(m); q.T = np.where((m.V[m.T][:, :, 1].min(1) > s.floor)[:, None], m.T, 0); o.append(q)
            s.ms = o; s.sm = list(o)
        return s
    def draw(s, cam, *a, **k):
        old = s.sdir
        if old is None and s.look in ("officer",) + TROOP: s.sdir = nrm(nrm(cam.pos - s.p.P["head"]) * [1, 0, 1]) + np.array([0, .12, 0]) - .5 * cam.R[0]
        r = super().draw(cam, *a, **k); s.sdir = old; return r
def scene(cam, bg, items, t, focus=26., blur=.8, **k): return dict(cam=cam, bg=lambda c: bg.render(c, focus=focus, blur=blur, t=t), items=items, **k)
SUN = (.45, .75, .55); SH = dict(blur=4, dark=.45, col="#152334"); LOWSUN = dict(blur=5, dark=.5, col="#2a1830"); MOON = dict(blur=5, dark=.5, col="#040a18")
NG = (.66, .78, .98); FG = (1.0, .76, .58); DG = (1.0, .84, .76)   # moonlight, firelight, dusk
FIRE_C = "#ff9a4a"
def chain(*f):
    def g(im, cam):
        for q in f: im = q(im, cam) if q else im
        return im
    return g
def fireat(im, cam, at, t, h=4.4, w=1.7, seed=0):
    """A drawn fire with its light."""
    im = lampglow(im, cam, [at + V3(0, 1.4, 0)], 6.5, .42, "#ff9a4a", 1.8); q = cam.proj(np.asarray(at, float)[None])[0]; ppu = cam.f / q[2]; f = int(t * 15); im = np.ascontiguousarray(im).astype(np.float32)
    for lay, (col, k) in enumerate((("#e8501f", 1.), ("#ff9a2c", .70), ("#ffe07a", .40))):
        r = np.random.default_rng(seed * 100 + f * 3 + lay); n = 5; P = [(-w * k, .1)]
        for i in range(n): u = -1 + 2 * (i + .5) / n; pk = h * k * (1 - .55 * abs(u) ** 1.5) * r.uniform(.72, 1.18); P += [(u * w * k + r.normal(0, .10), pk), ((u + 1 / n) * w * k, pk * r.uniform(.35, .55))]
        P[-1] = (w * k, .1); P += [(w * .6 * k, -.35), (0, -.5), (-w * .6 * k, -.35)]; A = q[:2] + catmull(np.array(P), 5, closed=True) * [ppu, -ppu]; A = np.round(A * 16).astype(np.int32); cv2.fillPoly(im, [A], tuple(float(v) / 255 for v in bgr(col)), cv2.LINE_AA, 4); lay == 0 and cv2.polylines(im, [A], True, (.06, .05, .08), 4, cv2.LINE_AA, 4)
    return im

def limb(a, S, to, pole=(.15, .3, 1.), pitch=0., yaw=10., w=None):
    """A leg by where the ankle goes: (out, up, forward) from the hip, in leg lengths."""
    sx = 1 if S == "L" else -1; h = a.sh["upperleg01." + S]; F = a.F; t = np.asarray(w, float) if w is not None else h + F @ (np.asarray(to, float) * [sx, 1, 1]) * (a.Lt + a.Ls); a.p.leg(S, t, F @ (np.asarray(pole, float) * [sx, 1, 1]), F @ euler(pitch, sx * yaw, 0)); return a

def birds(im, cam, t, n=7, seed=2, at=(0, 60, -400), col=(.16, .20, .24)):
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n): u = r.random(4); p = np.asarray(at, float) + V3((u[0] - .5) * 130 + 26 * t, (u[1] - .5) * 46 + 3 * math.sin(t + i), 60 * u[2]); q = cam.proj(p[None])[0]; s = 7. * (.7 + .6 * u[3]) * cam.f / q[2]; f = .55 * math.sin(t * 11 + i * 2); P = catmull(np.array([(-1, -f), (-.45, -.32 - .3 * f), (0, 0), (.45, -.32 - .3 * f), (1, -f)]), 5) * s + q[:2]; cv2.polylines(im, [np.round(P * 16).astype(np.int32)], False, col, 5, cv2.LINE_AA, 4)
    return im


# ---------------------------------------------------------------- places used again and again
VIL = [(-52, -95, .95, 1, .4), (40, -118, 1.05, 2, -.3), (-8, -170, 1., 3, .1), (78, -150, 1., 4, -.6), (-96, -150, 1., 5, .6)]
def village(mood="day", name="v", V=None, palms=((-30, -52, 54), (36, -74, 60), (62, -58, 50), (-64, -66, 58)), **k): return coast(mood, mood + name, huts=houses(V or VIL), palms=list(palms), **k)
def mango(im, cam, at=(-14, -46), h=62., pal=DAY, blur=1.2):
    """The big tree the meeting is held under."""
    c0 = cam.proj(np.array([[at[0], GROUND, at[1]]]))[0]; im = np.ascontiguousarray(im * 255).astype(np.float32); sprite(im, c0, cam.f / c0[2] * h, _bigtree(), np.array(bgr(pal["tree"]), np.float32) * .85, np.array(bgr(pal["bushl"]), np.float32), blur); return np.clip(im, 0, 255) / 255
@functools.lru_cache(None)
def _bigtree():
    r = np.random.default_rng(77); w, h = 1000, 800; a, v = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); cv2.fillPoly(a, [np.array([(440, 795), (470, 640), (478, 420), (540, 420), (538, 640), (580, 795)], np.int32)], 1., cv2.LINE_AA)
    for x1, y1, w_ in ((250, 330, 26), (360, 250, 24), (640, 250, 26), (760, 340, 24)): cv2.line(a, (508, 520), (x1, y1), 1., w_, cv2.LINE_AA)
    for i in range(60): x = 470 + r.random() * 80; y = 430 + r.random() * 350; cv2.ellipse(v, ((float(x), float(y)), (float(6 + 8 * r.random()), float(30 + 50 * r.random())), float(r.normal(0, 6))), float(r.uniform(.05, .45)), -1, cv2.LINE_AA)
    L = [(500 + 400 * math.cos(u) * q, 250 + 165 * math.sin(u) * q, r.uniform(80, 135)) for u, q in zip(np.linspace(0, 6.28, 18), np.tile([1, .62], 9))] + [(500, 250, 190)]
    for x, y, q in L: cv2.ellipse(a, ((float(x), float(y)), (float(2 * q), float(1.45 * q)), 0.), 1., -1, cv2.LINE_AA)
    for _ in range(3000): x, y, q = L[int(r.integers(0, len(L)))]; an = r.uniform(0, 6.28); d = q * math.sqrt(r.random()); X_, Y_ = x + math.cos(an) * d, y + .70 * math.sin(an) * d; lit = np.clip(.45 - (Y_ - y) / (1.4 * q) - (Y_ - 250) / 700 + r.normal(0, .15), 0, 1); cv2.ellipse(v, ((float(X_), float(Y_)), (float(r.uniform(14, 34)), float(r.uniform(7, 14))), float(r.normal(0, 25))), float(lit), -1, cv2.LINE_AA)
    return v, a

# ---------------------------------------------------------------- shared staging
def down(a, S, k=1.): return a.hand(S, (.25, -.84, .08), curl=26)
def stander(look, x, z, yaw, t, s=0, arms="down", ex=None, lean=0., head=(0, 0, 0), stick=None, **k):
    """Someone standing, breathing. arms: down, hips, fold, clasp."""
    a = Act(actor(look), x, z, yaw); br, dr = idle(t, s * 1.7); a.torso(br, dr, 0, (0, 0, 0), (lean, 0, 0), head); a.stand(.12, .3 + .2 * (s % 2)); ex_ = []
    if arms == "hips": a.hand("L", (.46, -.52, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44); a.hand("R", (.46, -.52, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44)
    elif arms == "clasp": a.hand("L", (-.02, -.60, .40), (1, -.4, -.3), (-.85, -.25, .4), (.3, .3, .8), 24, 2); a.hand("R", (.02, -.62, .44), (1, -.4, -.3), (-.85, -.25, .4), (.3, .3, .8), 24, 2)
    elif arms == "chest": a.hand("L", (-.18, -.30, .42), (1, -.6, -.2), (-.8, .25, .3), (.2, -.2, 1), 14, 3); down(a, "R")
    elif arms == "stick": h, d = a.grip("R", (.40, -.28, .46), (.02, 1, .04), (1, .25, .1), pole=(1, -.6, -.4)); down(a, "L"); ex_ = [stick_(h, d)]
    else: down(a, "L"); down(a, "R")
    return Who(look, a, dict(dict(lid=.27, knit=.1), **(ex or {})), t, extra=ex_ + list(k.pop("extra", [])), sk=k.pop("sk", f"{look}{x:.0f}{z:.0f}"), **k)
def stick_(h, d, up=4.5): h = np.asarray(h, float); a = h - d * ((h[1] - G) / d[1]); b = h + d * up; return tube([a, lerp(a, b, .3), lerp(a, b, .6), b], [.16, .19, .17, .22], "stock", "spear", 11)
WOMEN = ("kadii", "sidi", "mbeyu"); MEN = ("katana", "ngala", "charo", "kazungu")
def stamp(look, x, z, yaw, t, s=0., bpm=2.35, up=1., amp=1., arms="up", rattle=False, sink=.0):
    """The women's dance: a deep stamp on every beat, shoulders and full skirts swinging."""
    a = Act(actor(look), x, z, yaw); w = math.pi * (t * bpm + s); q = math.sin(w); hit = abs(q); c = math.cos(w); a.torso(.55 * q * amp, 1.15 - .85 * hit * amp, .25 * c, (0, 18 * q, 9 * q), (10 - 9 * hit, -20 * q, -11 * q), (-3 + 9 * hit, 8 * q, 7 * q)); ex = []
    if rattle:
        cs = a.shoulder("L") * .5 + a.shoulder("R") * .5 + a.F @ V3(.9 * q, -2.0 + 1.1 * hit, 3.4); R = a.F @ euler(18 + 10 * q, 0, 10 * c); ex = [kayamba(cs, R, 4.3, 2.8)]
        for S, sg in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.5, -.3), a.F.T @ (R @ V3(-sg * .5, .55, .6)) * V3(1 if S == "L" else -1, 1, 1), (.9, .1, .4), 34, 2, (24, 14), w=cs + R @ V3(sg * 2.45, -.4, -.3))
    elif arms == "up":
        for S, o in (("L", 0.), ("R", .9)): h = math.sin(w * 1. + o); a.hand(S, (.46 + .12 * h, (.50 + .20 * h) * up - .45 * (1 - up), .30 + .12 * c), (1, -.2, -.3), (.15, 1, .15), (.3, .1, -1), 14 + 10 * h, 8)
    else:                                                         # elbows bent, fists by the ribs, pumping
        for S, o in (("L", 0.), ("R", math.pi)): h = math.sin(w + o); a.fist(S, (.34, -.52 + .12 * h, .38 + .16 * h), (1, -.2, -.8), (-.2, .4, 1), (.8, .3, .2))
    lf, rf = max(0, q), max(0, -q); a.foot("L", .30, .2, 16, lift=2.7 * lf * amp, pitch=24 * lf); a.foot("R", .30, -.2, 16, lift=2.7 * rf * amp, pitch=24 * rf); return a, ex
def beat_dust(t, P, bpm=2.35, col=None):
    """Puffs under stamping feet: P = (x, z, phase)."""
    o = []
    for i, (x, z, s) in enumerate(P): k = ((t * bpm + s) % 1) / bpm; n = math.floor(t * bpm + s); o.append((x + (.9 if n % 2 else -.9), z + .6, k * 1.1, i * 7 + n))
    return o

# ================================================================ A: the hook
# ---------------------------------------------------------------- 1 "They locked her up,"
def cell(): return once("cell", lambda: Cell())
@shot(1)
def s1(t, c):
    D = dur(1); th = .20; sw = 62 * (1 - min(1, t / th) ** 2.2) + 2.2 * abs(math.sin((t - th) * 30)) * math.exp(-(t - th) * 9) * (t > th); g = ease(t, .42, .72); k = t / D; a = Act(actor("mekatilili"), 0, -.6 + 1.2 * g, 0); br, dr = idle(t); a.torso(br, .2 * bump(t, th, .08), .5 * g, (0, 0, 0), (4 * g, 0, 0), (-2 + 6 * bump(t, th + .04, .10), 0, 0)); a.stand(.1, .4)
    for S, sg in (("L", 1), ("R", -1)): p = V3(sg * 3.75, 3.6, 5.2); q0 = a.shoulder(S) + a.L2W(S, (.24, -.80, .10)) * a.La; m = lerp(q0, p + V3(sg * .30, -.75, -1.0), g) + V3(0, 0, -1.0) * math.sin(math.pi * g); a.hand(S, (0, 0, 0), (1, -.7, -.2), lerp((0, -1, .3), (-.35, .55, .75), g), lerp((1, 0, .2), (.55, -.35, .75), g), lerp((26, 30, 34, 38), (62, 66, 70, 74), ease(t, .60, .80)), 1, (26 * g + 8, 18 * g), w=m)
    e = dict(lid=.30 - .14 * bump(t, th + .05, .09) - .06 * ease(t, .7, 1.1), knit=.45, brow=-.012, smile=-.35, look=(0, .05)); f = (.74, .86, 1.12); M = Who("mekatilili", a, e, t, grade=f, sdir=(.5, -.2, .8), sk="m1", group="g"); d = Obj(gate(0, 5.2, 18.7, 27, sw, n=8), grade=(.80, .92, 1.15), group="g", sdir=V3(.4, .3, 1))
    cam = Cam(V3(.9 - .8 * k, 5.4, 25 - 5.4 * ease(t, .1, D)) + jitter(t, [th], .55), (0, 5.2, 0), 38, roll=-2.5 + 2.5 * k); cl = cell(); return dict(cam=cam, bg=lambda c_: cl.render(c_, 24, .9, t), items=[M, d], post=lambda im, cam: cl.beam(im, cam, .16))

# ---------------------------------------------------------------- 2 "hundreds of kilometers from home."
def jail(at=(0, 0), k=1., lit=1.):
    """A small stone lock-up with an iron roof."""
    x, z = at; f = lambda s, o, c: box(V3(x, G, z) + V3(*o) * k, np.array(s) * k, c); b = f((34, 20, 26), (0, 10, 0), "granite"); b.paint = lambda a: np.where((np.abs(((a[:, 1] * 7) % 1) - .5) > .455) | (np.abs(((a[:, 0] * 7 + .5 * np.floor(a[:, 1] * 7)) % 1) - .5) > .47), ID["granite_d"], np.where((np.round(a[:, 2]) == 0) & (np.abs(a[:, 0] - .70) < .10) & (np.abs(a[:, 1] - .62) < .13), np.where(np.abs(((a[:, 0] * 25) % 1) - .5) < .13, ID["ink"], ID["glow"]), np.where((np.round(a[:, 2]) == 0) & (np.abs(a[:, 0] - .27) < .13) & (a[:, 1] < .72), np.where(np.abs(((a[:, 0] * 19) % 1) - .5) < .16, ID["iron"], ID["ink"]), ID["granite"]))); b.edges = [ID["granite_d"], ID["ink"], ID["glow"], ID["iron"]]
    r = f((40, 1.6, 32), (0, 21.2, 0), "rust"); r.paint = lambda a: np.where(np.abs(((a[:, 0] * 22) % 1) - .5) > .36, ID["iron_d"], ID["rust"]); r.edges = [ID["iron_d"]]; return [b, r]
@shot(2)
def s2(t, c):
    k = ease(t, 0, dur(2) + .3); z = 1 - (1 - k) ** 1.6; cam = Cam(lerp((8, G + 13, 34), (40, 52, 190), z), lerp((6.6, G + 12.4, 0), (-14, 44, -160), z), 50, roll=2 - 2 * k); w = V3(6.8, G + 12.4, 13.4)
    bg = coast("west", "jail", seed=33, mist=.8, keep=lambda x, zz: math.hypot(x, zz) > 40, nwood=90, near=30., far=420.); return scene(cam, bg, [Obj(jail(), grade=(.92, .80, .84), sdir=V3(-.6, .6, .5))], t, 80, .5, light=(.4, .5, -.8), shadow=dict(blur=5, dark=.5, col="#1c1a34"), mid=lambda im, cam: drifting(im, cam, t, HIGH["mist"], .45, 0, 14, (-260, -60), 4, 34, 6), post=chain(lambda im, cam: lampglow(im, cam, [w], 5., .55, "#ffc56a", 3.), lambda im, cam: birds(im, cam, t, 6, 3, (20, 95, -300), (.20, .14, .18))))

# ---------------------------------------------------------------- 3 "She walked all the way back."
@shot(3)
def s3(t, c):
    D = dur(3); v = 13.; k = ease(t, .25, D); z0 = -9.; a = walk(actor("mekatilili"), v * t, 0, z0, 0, step=7.6, heavy=1.2, lean=3, clench=40, head=(-2, 0, 0)); z = z0 + v * t; M = Who("on_the_road", a, dict(lid=.27, knit=.35, smile=-.12, look=(0, .05)), t, grade=(1.0, .92, .84), sk="m3")
    pf = [(((-1) ** i) * .9, z - 1.5 - 6.2 * i, .10 + i * .30, i) for i in range(5)]; cam = Cam((2.6 - 1.4 * k, G + 1.5 + 6.8 * k, z + 11.5 + 12.5 * k), (.1, G + 2.6 + 9.8 * k, z), 44, roll=-3 + 3 * k); gr = Tufts([(x, zz + 30 * round((z - zz) / 30), 2.6, i) for i, (x, zz) in enumerate([(-8, 2), (9, 7), (-10, 13), (12, 18), (-9, 24), (8, 28)])], t, cols=("sand", "grass_c"))
    return scene(cam, coast("dust", "road", seed=37), [gr, M], t, 24, 1., light=(-.1, .45, -.9), shadow=LOWSUN, pre=lambda im, cam: dust(im, cam, pf, "#f2b878"))

# ---------------------------------------------------------------- 4 "Her name is Mekatilili wa Menza."
@shot(4)
def s4(t, c):
    D = dur(4); k = ease(t, 0, D); br, dr = idle(t); a = Act(actor("mekatilili"), 0, 0, 14); a.torso(br, dr, 0, (0, -4, 0), (-2, -4, 0), (-3, -10 + 4 * k, 0)); a.stand(.3, .5, 16); a.hand("L", (.48, -.50, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44); a.hand("R", (.48, -.50, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44)
    M = Who("mekatilili", a, dict(lid=.25, knit=.12, look=(-.05, 0), smile=.10 * k, brow=.01), t, sk="m4", sdir=(.5, .35, .8)); cam = Cam((-3.4 + 2.6 * k, .2 + 2.0 * k, 36 - 9.5 * k), (0, 1.0 + 2.4 * k, 0), 40, roll=1.5 - 1.5 * k)
    it = [stander("kadii", -9.5, -13, 22, t, 1, "hips", blur=.8), stander("katana", 9.6, -14, -18, t, 2, "stick", blur=.8), stander("sidi", -15, -20, 30, t, 3, "down", blur=1.2), stander("charo", 15.5, -21, -26, t, 4, "down", blur=1.2)]
    return scene(cam, village("day"), it + [M], t, 32, 1., light=SUN, shadow=SH)

# ================================================================ B: what the British want
# ---------------------------------------------------------------- 5 "In 1913, the British want Giriama land,"
@shot(5)
def s5(t, c):
    D = dur(5); k = ease(t, 0, D); sw = ease(t, 1.0, 2.3); th = 2.92; br, dr = idle(t); a = Act(actor("officer"), -4.6, -1.5, 24); a.torso(br, dr, 0, (0, 6 * sw, 0), (-3, 14 * sw, 0), (0, -26 + 50 * sw, 0)); a.stand(.35, .5, 18); dcane = nrm(lerp((.1, -.25, 1), (.95, .06, .55), sw)); h, d = a.grip("L", lerp((.22, -.42, .60), (.72, -.04, .48), sw), dcane, (0, 1, .1), pole=(1, -.5, -.4)); a.hand("R", (.46, -.50, .02), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44); cane = tube([h - d * 1.2, h + d * 3.5, h + d * 7.4], [.17, .13, .10], "leather_d", "spear", 9)
    O = Who("officer", a, dict(lid=.36, look=(-.3 + .6 * sw, .02), smile=.10, smirk=.3, brow=-.005), t, extra=[cane], sk="o5")
    b = Act(actor("askari1"), 10.6, .4, -74); b.sink(.95); u = max(0, t - 2.35); up = ease(t, 2.45, 2.72) * (1 - ease(t, 2.80, th)); b.torso(0, 0, 0, (0, 0, 0), (16 - 12 * up + 6 * bump(t, th, .08), -10, 0), (12, 0, 0)); b.foot("L", .2, 0, 6).foot("R", .2, 0, 10); mh_, md = b.grip("R", lerp((.20, -.46, .62), (.30, .46, .34), up), lerp((-.35, .25, 1), (-.1, 1, -.35), up), (1, .3, 0), pole=(1, -.2, -.6)); hd = mh_ + md * 3.6; R = _up(md); ml = [tube([mh_ - md * 1., hd], .20, "stock", "spear", 9), moved(lathe([(0, -1.2), (1.0, -1.2), (1.0, 1.2), (0, 1.2)], "stock_d", n=22), np.stack([R[:, 1], R[:, 0], -R[:, 2]], 1), hd)]; sk_ = .9 * (t > th) + .12 * spring(t - th, 7, 10); b.grip("L", V3(3.0, G + 3.0 - sk_, 3.4), (0, 1, 0), (1, .2, .4), pole=(1, -.4, -.3), world=True)
    A = Who("askari1", b, dict(lid=.35, look=(-.2, -.4), knit=.3), t, extra=ml, sk="a5", group="k"); st = [Obj(stake(3.0, 3.4, 6.4, sk_), group="k"), Obj(stake(-9.6, 9.5, 6.2), blur=.6), Obj(stake(11.5, -16, 6.4)), Obj([rope_to((-9.6, G + 5.4, 9.5), (3.0, G + 5.6 - sk_, 3.4), .5), rope_to((3.0, G + 5.6 - sk_, 3.4), (11.5, G + 5.6, -16), .5)], at=V3(3, G + 5, -8))]
    cam = Cam(V3(6.0 - 4.4 * k, -1.6 + 2.0 * k, 37 - 3.0 * k) + jitter(t, [th], .3), (1.8 - .6 * k, .4 + .5 * k, -1), 46, roll=-2 + 2 * k)
    return scene(cam, village("gold", "land", palms=((-26, -60, 56), (30, -88, 60), (52, -60, 52), (-58, -80, 58), (8, -120, 54))), [stander("askari2", -11.5, -9, 30, t, 2, "down", blur=.6), O, A] + st, t, 34, .9, light=(-.6, .6, .4), shadow=LOWSUN, post=lambda im, cam: slashes(im, cam, V3(3.0, G + 6.2 - sk_, 3.4), t - th, 9, 5, .6, 2.6))

# ---------------------------------------------------------------- 6 "Giriama taxes,"
@shot(6)
def s6(t, c):
    D = dur(6); k = t / D; bx = V3(-.2, 1.0, 2.6); a = Act(actor("askari2"), -7.4, .6, 68); a.torso(0, .1, 0, (0, 0, 0), (6, 0, 0), (10, 0, 0)); a.stand(.2, .4); F = a.F.T
    for S, dz in (("L", -1.9), ("R", 1.9)): a.hand(S, (0, 0, 0), (1, -.7, -.3), (-.05, .05, 1), (.1, 1, .1), (12, 14, 18, 22), 4, (6, 2), w=bx + V3(-3.7, -1.75, dz * -.8))
    b = Act(actor("katana"), 7.2, .2, -72); b.torso(0, .1, 0, (0, 0, 0), (8, 0, 0), (16, 0, 0)); b.stand(.2, .4); down(b, "L"); op = ease(t, .16, .42); hp = V3(2.8, 5.0, 2.4); b.hand("R", (0, 0, 0), (1, -.2, -.5), (-.15, -.30, 1), lerp((.3, -.6, .5), (.2, 1, .1), 0) , lerp((62, 66, 70, 74), (14, 16, 20, 26), op), 4, tuple(lerp((36, 24), (8, 4), op)), w=hp); b.done(); src = b.p.P["wrist.R"] + V3(-1.7, -.75, .1); co = []
    for i in range(7):
        t0 = .24 + .055 * i; u = t - t0; r = np.random.default_rng(i); tgt = bx + V3(r.uniform(-1.4, 1.4), .74 + .05 * i, r.uniform(-.9, .9)); T_ = .36
        if u < 0: continue
        if u < T_: q = u / T_; p = lerp(src, tgt, q); p[1] = src[1] + (tgt[1] - src[1]) * q * q + .5 * math.sin(math.pi * q) * .4; n = rot(nrm(V3(r.normal(), r.normal(), r.normal())), 900 * u) @ Y
        else: p = tgt; n = nrm(V3(r.normal(0, .25), 1, r.normal(0, .25)))
        co.append(coin(p, n, .62))
    pile = [coin(bx + V3(2.0 * math.cos(i * 2.4) * math.sqrt((i + .5) / 26), .30 + .30 * (1 - i / 26) + .012 * i, 1.25 * math.sin(i * 2.4) * math.sqrt((i + .5) / 26)), nrm(V3(.1 * math.sin(i), 1, .1 * math.cos(i * 3))), .62) for i in range(26)]
    cam = Cam((.8 - .8 * k, 9.4 - .5 * k, 17.0 - 2.0 * k), (.1, 1.6, 2), 40, roll=3 - 3 * k); return scene(cam, village("gold", "land"), [Who("askari2", a, {}, t, sk="a6", group="b"), Who("katana", b, {}, t, sk="k6", group="b"), Obj(tin(bx), group="b")] + ([Obj(pile + co, at=bx, group="b")]), t, 17, 1.2, light=(-.5, .8, .4), shadow=LOWSUN)

# ---------------------------------------------------------------- 7 "and Giriama sons."
@shot(7)
def s7(t, c):
    D = dur(7); v = 8.; k = t / D; it = []
    for i, (l, z0, ph, ar) in enumerate((("charo", 3.5, 0., 1), ("kazungu", -6.0, .5, 1), ("askari1", -15.5, .2, 0))):
        x = z0 + v * t; a = walk(actor(l), v * t, z0, -2.0, 90, step=6.6, cadence=ph, arms="L" if ar else True, clench=40, head=(10 if ar else 0, (18 - 60 * ease(t, .35 + .2 * i, .75 + .2 * i)) if ar else 0, 0), lean=2)
        ex = []
        if ar: a.hand("L", (-.10, -.66, .42), (1, -.4, -.3), (-.7, -.4, .5), (.4, .3, .8), 40, 1); a.hand("R", (-.10, -.66, .44), (1, -.4, -.3), (-.7, -.4, .5), (.4, .3, .8), 40, 1); a.done(); w = (a.p.P["wrist.L"] + a.p.P["wrist.R"]) / 2; ex = [tube([a.p.P["wrist." + S] + a.F @ V3(q, .1, 0) for q in (-.45, .45)], .46, "sand", "ring", 12) for S in "LR"]
        else: h, d = a.grip("R", (.16, -.34, .40), (.30, 1, -.25), (1, .2, .2), pole=(1, -.5, -.5)); ex = rifle(h - d * .5, d, up=a.F @ Z * -1)
        it.append(Who(l, a, dict(lid=.22 if ar else .4, knit=-.8 if ar else .1, brow=.05 if ar else 0, smile=-.5 if ar else -.1, look=(.35 * ease(t, .4, .8), 0) if ar else (0, 0)), t, extra=ex, sk=f"n7{i}"))
    x0 = 3.5 + v * t; m = Act(actor("kadii"), -5.6 + 5.4 * ease(t, 0, 1.1), 6.0, 62); r_ = ease(t, .15, .7); m.torso(0, .4 * r_, 1.0 * r_, (0, 0, 0), (12 * r_, -10, 0), (-4, 14, 0)); m.stand(.2, .8 * r_ + .3); m.hand("L", lerp((.2, -.7, .3), (.10, -.02, .95), r_), (1, -.3, -.3), (0, .2, 1), (1, .1, .2), (10, 14, 18, 22), 8, (4, 2)); m.hand("R", (-.20, -.30, .44), (1, -.6, -.2), (-.8, .25, .3), (.2, -.2, 1), 16, 3); K = Who("kadii", m, dict(lid=.15, knit=-1., brow=.07, open=.35 * r_, smile=-.6, tear=.8, look=(.3, 0)), t, sk="k7")
    cam = Cam((-1.0 + 6.0 * k, 2.6, 37), (-.6 + 6.0 * k, 1.2, -1), 50, roll=1.5 - 1.5 * k); pf = [(3.5 + v * t - 9.5 * i - 2 - 5 * j, -2.0, .10 + .3 * j, i * 3 + j) for i in range(3) for j in range(2)]
    return scene(cam, village("gold", "land"), it + [K], t, 34, .9, light=(-.6, .6, .4), shadow=LOWSUN, pre=lambda im, cam: dust(im, cam, pf, "#f0c890"))

# ================================================================ C: the hen
MEET = dict(palms=((40, -80, 58), (62, -62, 52), (-70, -76, 56)))
def meeting(): return village("day", "meet", V=[(52, -128, 1., 2, -.3), (-70, -140, 1., 4, .4), (18, -190, 1., 3, 0.)], **MEET)
def brood(t, x, z, yaw, dist, n=5, k=.62, spread=1.): F = rot(Y, yaw); o = []; [o.append(Bird(*(lambda p: (p[0], p[2]))(V3(x, 0, z) + F @ V3(q[0] * spread, 0, q[1] * spread + dist + .25 * math.sin(t * 7 + i * 2))), yaw + 14 * math.sin(t * 5 + i * 2), t, dist * 1.4 + i * .8, chick=True, k=k * q[2], look=20 * math.sin(t * 3 + i), seed=i)) for i, q in enumerate([(-1.9, -4.4, 1.), (1.7, -5.0, .92), (-.2, -6.6, 1.05), (2.6, -7.6, .95), (-2.5, -8.4, 1.)][:n])]; return o
def crowd(P, t, blur=0., look=None, ex=None, **k): return [stander(l, x, z, y, t, i, ar, dict(dict(look=look or (0, 0)), **(ex or {})), blur=blur if not callable(blur) else blur(z), sk=f"cr{i}{l}{x:.0f}", **k) for i, (l, x, z, y, ar) in enumerate(P)]
# ---------------------------------------------------------------- 8 "They say she came to their meeting"
@shot(8)
def s8(t, c):
    D = dur(8); v = 9.5; k = ease(t, 0, D); z = -34 + v * t; a = walk(actor("mekatilili"), v * t, 0, -34, 4, step=6.8, arms=False, lean=1); H_ = a.shoulder("L") * .5 + a.shoulder("R") * .5 + a.F @ V3(1.0, -3.4, 2.6); a.hand("L", (0, 0, 0), (1, -.6, -.4), (-.9, .05, .5), (.1, .8, .5), 20, 3, w=H_ + a.F @ V3(2.3, -.6, .9)); a.hand("R", (0, 0, 0), (1, -.5, -.4), (-.85, .1, .5), (.1, -.7, .7), 22, 3, w=H_ + a.F @ V3(-2.0, .6, 1.2)); a.done()
    hen = Bird(H_[0], H_[2], 70, t, 0, lift=H_[1] - 2.6 - G, k=1.0, look=-40 + 30 * math.sin(t * 2.4), group="m"); hen.ms = [m for m in hen.ms if m.mat[0] != ID["beak"] or m.V[:, 1].mean() > H_[1] - 1.0]
    M = Who("mekatilili", a, dict(lid=.26, knit=.25, smile=-.05), t, sk="m8", group="m"); P = [("kadii", -7.5, -22, 52, "clasp"), ("katana", -12.5, -28, 58, "stick"), ("sidi", -9.6, -36, 66, "down"), ("charo", -16, -40, 60, "down"), ("mbeyu", 8.0, -23, -52, "hips"), ("ngala", 13.2, -29, -60, "stick"), ("kazungu", 10.4, -37, -66, "down"), ("sidi", 17., -42, -60, "clasp")]
    o = Act(actor("officer"), -5.4, 7.5, 166); o.torso(0, 0, 0, (0, 0, 0), (-2, 0, 0), (0, -6, 0)); o.stand(.3, .4); o.fist("R", (-.14, -.70, -.38), (1, .2, -.8), (-.8, -.4, .1), (.1, .2, -1)); o.fist("L", (-.14, -.66, -.38), (1, .2, -.8), (-.8, -.4, .1), (.1, .2, -1)); O = Who("officer", o, {}, t, sk="o8", blur=1.6)
    cam = Cam((2.4 - 1.0 * k, 2.6, 26 - 2.0 * k), (.2, .6 + .8 * k, -22), 45, roll=1 - k); return scene(cam, meeting(), crowd(P, t, look=(.2, 0)) + [M, hen, O] + brood(t, -.6, -34, 4, v * t), t, 48, .7, light=SUN, shadow=SH, pre=lambda im, cam: mango(im, cam, (-22, -64), 78))

# ---------------------------------------------------------------- 9 "with a hen and her chicks,"
@shot(9)
def s9(t, c):
    D = dur(9); v = 5.0; k = t / D; x = -3.0 + v * t; hen = Bird(x, .6, 90, t, v * t * 1.05, k=.88, look=-8 + 24 * bump(t, 1.1, .3), tilt=2); ch = brood(t, -3.0, .6, 90, v * t, k=.55, spread=.78); a = walk(actor("mekatilili"), v * t, -4.6, -5.0, 90, step=4.2, arms=True, clench=34); M = Who("mekatilili", a, {}, t, sk="m9", blur=1.0)
    P = [("kadii", -14, -26, 40, "clasp"), ("mbeyu", 14, -27, -30, "down"), ("katana", 4, -30, 0, "stick")]; cam = Cam((-2.9 + v * t * .92, G + 3.0, 22 - 1.5 * k), (-3.2 + v * t * .95, G + 3.9, 0), 36, roll=-1.5 + 1.5 * k); return scene(cam, meeting(), crowd(P, t, 2.) + [M, hen] + ch, t, 18, 1.3, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 10 "and dared the officer to take one."
@shot(10)
def s10(t, c):
    D = dur(10); k = t / D; br, dr = idle(t); g = ease(t, .25, .62); n = bump(t, 1.72, .14); a = Act(actor("mekatilili"), -5.6, 0, 58); a.torso(br, dr, .3 * g, (0, 0, 0), (3 * g, -6 * g, 0), (2 - 4 * n, -8, 0)); a.stand(.3, .5, 14); a.hand("L", lerp((.25, -.80, .10), (.30, -.42, .80), g), (1, -.3, -.4), lerp((0, -1, .2), (.10, -.42, 1), g), lerp((1, 0, .2), (.1, -1, -.3), g), 12, 6, (4, 2)); a.hand("R", (.48, -.50, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44)
    M = Who("mekatilili", a, dict(lid=.27, knit=.35, smile=.10 * g, look=(.12, .02), brow=.01, open=.14 * abs(math.sin(t * 11)) * (t < 1.0)), t, sk="m10")
    b = Act(actor("officer"), 6.2, -.4, -60); b.torso(-br, dr, 0, (0, 0, 0), (-4, 0, 0), (8 + 6 * ease(t, .9, 1.3), 10, 3)); b.stand(.4, .5, 16); [b.hand(S, (.46, -.52, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44) for S in "LR"]; O = Who("officer", b, dict(lid=.36, smirk=.55, smile=.22, knit=-.1, look=(-.1, -.35 * ease(t, .9, 1.3))), t, sk="o10")
    hen = Bird(.2, 3.4, 30 + 26 * math.sin(t * 1.4), t, 0, look=20 * math.sin(t * 3.1), k=.92); ch = [Bird(x, z, y + 20 * math.sin(t * 3 + i), t, .5 * t + i, chick=True, k=.56, peck=max(0, math.sin(t * 6 + i * 1.9)) ** 3, seed=i) for i, (x, z, y) in enumerate([(-2.6, 5.0, 50), (2.8, 5.4, -40), (1.0, 6.8, 160), (-.9, 7.2, -10), (4.2, 3.0, 80)])]
    P = [("katana", -13, -17, 42, "stick"), ("kadii", -9.0, -22, 28, "clasp"), ("sidi", 1.5, -26, 0, "chest"), ("askari1", 12.5, -13, -44, "down"), ("ngala", 7.4, -25, -18, "down")]
    cam = Cam((1.6 - 2.4 * k, .2, 36.5 - 2.0 * k), (.1, -2.9, 0), 48, roll=1.2 - 1.2 * k); return scene(cam, meeting(), crowd(P, t, lambda z: .9 if z < -20 else .6, (0, .05)) + [M, O, hen] + ch, t, 34, .9, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 11 "He reached out."
def helmetat(at, tilt=0., turn=0.):
    b = body("officer"); p = mh.Pose(b); p.solve(); ms = helmet(p); c = p.P["head"] + V3(0, 1.0, .1); R = euler(tilt, turn, 0); o = []
    for m in ms: q = copy.copy(m); q.V = (m.V - c) @ R.T + np.asarray(at, float); o.append(q)
    return o
CHK = V3(-.2, G + 1.0, 3.6)
def reaching(t, g, back=0.):
    """The officer bends to take a chick; g: 0..1 how far his hand has come, back: how far he has reeled away."""
    a = Act(actor("officer"), 7.2 + .8 * back, -.6, -66); q_ = g * (1 - back); a.torso(0, .3 + 3.5 * q_, -1.2 * q_ - 1.4 * back, (24 * q_ - 8 * back, 0, 0), (8 + 52 * q_ - 24 * back, 0, 0), (4 + 22 * q_ - 22 * back, 0, 0)); a.foot("L", .5, .9, 14).foot("R", .5, -1.0, 14); a.done(); h0 = a.shoulder("L") + a.F @ V3(.6, -4.6, 1.4); tgt = CHK + V3(1.9, 1.0, -.4); up = a.shoulder("L") + a.F @ V3(3.4, .2, 2.6); p = lerp(lerp(h0, tgt, g), up, back)
    a.hand("L", (0, 0, 0), (1, -.2, -.4), lerp(lerp((0, -1, .3), (.0, -.55, 1), g), (0, .9, .5), back), lerp((.3, .9, .3), (0, .4, -1), back), lerp(20, 8, back), 8 + 8 * back, (4, 2), w=p); a.hand("R", lerp((.3, -.70, .2), (.75, .15, .35), back), (1, -.3, -.4), lerp((0, -1, .2), (.6, .6, .3), back), (1, 0, -.3), 16, 6); return a
def hens(t, scare=0.): return [Bird(CHK[0] + x - 1.4 * scare * i * .5, CHK[2] + z + .6 * scare, y, t, 3 * scare, chick=True, k=.56, look=14 * math.sin(t * 4 + i), seed=i) for i, (x, z, y) in enumerate([(0, 0, 60), (-2.3, 1.0, 30), (-1.0, 2.2, 90)])]
@shot(11)
def s11(t, c):
    D = dur(11); k = t / D; g = ease(t, .10, .95); a = reaching(t, g); O = Who("officer", a, dict(lid=.42, smirk=.6 - .3 * k, smile=.2, look=(-.1, -.5), knit=.05), t, sk="o11"); hen = Bird(-4.6, -.2, 74, t, .3 * t, look=-10 + 24 * ease(t, .5, .8), puff=ease(t, .55, 1.0), k=1.0, tilt=-4 * g)
    cam = Cam((-1.0 + .8 * k, G + 3.4, 25.5 - 2.6 * k), (1.2, G + 6.0 - 1.8 * k, 0), 51, roll=-2 - 1.5 * k); P = [("askari1", 11.5, -20, -36, "down"), ("kadii", -9.5, -22, 30, "chest"), ("katana", -3.2, -27, 10, "stick")]; return scene(cam, meeting(), crowd(P, t, 1.7) + [O, hen] + hens(t), t, 21, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 12 "The hen struck."
@shot(12)
def s12(t, c):
    th = .62; u = t - th; g = 1.; bk = ease(t, th + .02, th + .20) if t > th else 0.; a = reaching(t, g, bk); fly = max(0., u); e = dict(lid=.42 - .26 * bk, wide=bk, open=.75 * bk, brow=.05 * bk, smirk=.3 * (1 - bk), look=(-.1, -.5 * (1 - bk)), smile=-.3 * bk); O = Who("officer", a, e, t, hat=t < th + .05, sk="o12")
    s_ = ease(t, th - .10, th + .02); hv = ease(t, th + .02, th + .30); p0, p1, p2 = V3(-4.0, .4, .6), V3(1.6, 3.4, 2.2), V3(1.5, 6.4, 1.2); p = lerp(lerp(p0, p1, s_), p2, hv); on = s_ > .02; hen = Bird(p[0], p[2], 78, t, 0, peck=.45 * s_ * (1 - hv) + .35 * hv * max(0, math.sin(t * 30)), flap=min(1, s_ * 1.2), beat=t * 34, lift=(p[1] + .5 * math.sin(t * 17) * hv) * on, tilt=-8 + 30 * hv, puff=1., gape=ease(t, th - .15, th), k=1.0, look=8)
    it = [O, hen] + hens(t, ease(t, th, th + .5))
    if t >= th + .05: q = u - .05; it.append(Obj(helmetat(a.p.P["head"] * [0, 0, 0] + V3(8.6 + 3.0 * q, 9.6 + 17 * q - 17 * q * q, -1.0), -260 * q, 120 * q), at=V3(9, 6, -1.6)))
    cam = Cam(V3(-.8 + 1.8 * hv, G + 3.0, 23.0 + 4.4 * hv) + jitter(t, [th], .55), (1.0 + 4.0 * hv, G + 4.0 + 3.0 * hv, 0), 51 - 2 * hv, roll=-3.5 + 6 * hv); P = [("askari1", 14, -20, -36, "down"), ("kadii", -9.5, -22, 30, "chest"), ("katana", -3.2, -27, 10, "stick")]
    return scene(cam, meeting(), crowd(P, t, 1.7, ex=dict(wide=bk, open=.25 * bk)) + it, t, 21, 1.1, light=SUN, shadow=SH, post=chain(lambda im, cam: slashes(im, cam, V3(2.4, -2.6, 2.6), u, 11, 8, .9, 4.2), lambda im, cam: feathers(im, cam, V3(2.0, -1.4, 2.4), u, 13, 3)))

# ---------------------------------------------------------------- 13 "This, she warned, is what you get"
POINT = (2, 66, 72, 76)
@shot(13)
def s13(t, c):
    D = dur(13); k = ease(t, 0, D); g = ease(t, .10, .42); pu = .05 * bump(t, 1.62, .1) + .05 * bump(t, 2.05, .1); br, dr = idle(t); a = Act(actor("mekatilili"), -2.4, 0, 46); a.torso(br, dr, .5 * g, (0, 6 * g, 0), (6 * g, 10 * g, 0), (2, -10, 0)); a.stand(.35, .7, 14); a.hand("L", lerp((.25, -.80, .10), (.12, .02 + pu, .92 + pu), g), (1, -.35, -.2), lerp((0, -1, .3), (.22, -.03, 1), g), lerp((1, 0, .1), (.35, 1, 0), g), tuple(lerp((22, 24, 26, 28), POINT, g)), 1, (34 * g + 6, 20 * g)); a.hand("R", (.48, -.50, .06), (1, .1, -.7), (-.8, -.5, .1), (.1, .3, -1), 44)
    talk = .30 * max(0, math.sin(t * 13 + .5)) * ((t < .5) or (t > 1.42)); M = Who("mekatilili", a, dict(lid=.27, knit=.75, brow=-.015, open=talk, look=(.12, 0), smile=-.15), t, sk="m13", sdir=(.7, .35, .7))
    P = [("kadii", -8.6, -11, 22, "hips"), ("katana", -13.5, -17, 28, "stick"), ("charo", 13.5, -23, -28, "down"), ("mbeyu", 5.6, -25, -8, "hips")]
    cam = Cam((2.4 - 1.0 * k, -1.8 + .6 * k, 27.5 - 6.0 * k), (.7, 2.6 + .7 * k, 0), 42, roll=-2.5 + 1.5 * k); return scene(cam, meeting(), crowd(P, t, lambda z: 1. + (z < -16) * .6, (0, 0), dict(knit=.4)) + [M], t, 24, 1.1, light=SUN, shadow=SH)

# ---------------------------------------------------------------- 14 "if you take our sons."
@shot(14)
def s14(t, c):
    D = dur(14); k = ease(t, 0, D); g = ease(t, .12, .55); br, dr = idle(t); a = Act(actor("mekatilili"), 0, 2.0, 0); a.torso(br, dr, 0, (0, 0, 0), (-3 * g, 0, 0), (0, 0, 0)); a.stand(.45, .3, 16)
    for S in "LR": a.hand(S, lerp((.25, -.82, .10), (.86, -.18, .16), g), (.4, -.8, -.5), lerp((0, -1, .2), (.75, -.15, .5), g), lerp((1, 0, .2), (.4, .5, -.9), g), 8, 7, (4, 2))
    M = Who("mekatilili", a, dict(lid=.27, knit=.6, brow=-.01, smile=-.18, look=(0, 0)), t, sk="m14"); st = ease(t, .35, 1.3); P = [("charo", -4.9, -5.5, 4, "down"), ("kazungu", 5.0, -6.0, -4, "down"), ("kadii", -12.5 + 3.6 * st, -.5, 26 - 20 * st, "hips"), ("sidi", 13.0 - 3.7 * st, -1.0, -26 + 20 * st, "hips"), ("mbeyu", -9.0, -13, 8, "hips"), ("katana", 9.8, -14, -8, "stick"), ("ngala", .3, -15, 0, "down")]
    cam = Cam((.6 - .6 * k, .4 + 1.0 * k, 30 + 4.5 * k), (0, .2, 0), 46, roll=1 - k); return scene(cam, meeting(), crowd(P, t, lambda z: .8 if z < -10 else 0, (0, 0), dict(knit=.35)) + [M], t, 31, .9, light=SUN, shadow=SH)

# ================================================================ D: the dance
FP = (0., 0.)
def firelit(x, z, at=(0, 0), top=(1.55, 1.10, .74), low=(.42, .48, .78), r=11.):
    d = math.hypot(x - at[0], z - at[1]); k = 1 / (1 + (d / r) ** 2); return tuple(np.array(low) + (np.array(top) - low) * k)
def fsd(x, z, at=(0, 0), h=2.): return tuple(nrm(np.array([at[0] - x, h, at[1] - z + 1e-3])))
def bonfire(t, at=(0, 0), h=8., w=3.2):
    b = V3(at[0], G + .6, at[1]); lg = [tube([b + V3(3.0 * math.cos(q), -.4, 3.0 * math.sin(q)), b + V3(-1.0 * math.cos(q), 1.6, -1.0 * math.sin(q))], [.42, .34], "stock_d", n=10) for q in np.linspace(0, 5.6, 6)]
    return Obj(lg, at=b, grade=(1.25, .85, .6)), lambda im, cam: fireat(im, cam, b, t, h, w)
# ---------------------------------------------------------------- 15 "Then she danced."
@shot(15)
def s15(t, c):
    D = dur(15); th = .72; go = ease(t, th - .12, th + .06); tt = max(0., t - th + .1); a, ex = stamp("mekatilili", 0, 0, -4, tt, 0., 2.9, 1., .15 + .85 * go, rattle=True); f = .92 + .10 * math.sin(t * 19) * math.sin(t * 7.3); g = np.array([1.12, .92, .72]) * f
    M = Who("mekatilili", a, dict(lid=.24 + .08 * (1 - go), knit=.25, smile=.32 * go, look=(0, -.15 * (1 - go))), t, sk="m15", grade=tuple(g), sdir=(-.75, -.15, .6)); 
    k = ease(t, 0, th); cam = Cam(V3(1.2 - 1.0 * k, .4, 25 + 5.5 * go) + jitter(t, [th], .35), (0, 1.0 - .9 * go, 0), 44, roll=-2 + 3.5 * go); P = [("kadii", -9.5, -12, 24, "clasp"), ("sidi", 9.6, -13, -24, "clasp"), ("mbeyu", -15, -20, 30, "clasp"), ("dama", 14.6, -17, -30, "clasp")]
    cr = [stander(l, x, z, y, t, i, ar, dict(smile=.2), grade=firelit(x, z, (-6, 8)), sdir=fsd(x, z, (-6, 8)), blur=.9, sk=f"cr15{i}") for i, (l, x, z, y, ar) in enumerate(P)]
    return scene(cam, village("night"), cr + [M] + [Obj(ex, at=M.at if hasattr(M, "at") else V3(0, 3, 4), grade=tuple(g), group="m15")], t, 27, 1., light=(-.5, .5, -.7), shadow=dict(blur=6, dark=.45, col="#040a18"), pre=lambda im, cam: dust(im, cam, beat_dust(tt, [(0, 0, 0)], 2.9), "#c98a5a") if t > th else im, post=lambda im, cam: embers(im, cam, V3(-6, G + 2, 6), t, 36, 9, 24, 3, .06))

# ---------------------------------------------------------------- 16 "The kifudu, a dance for funerals,"
ARC16 = [("kadii", 96), ("sidi", 126), ("mbeyu", 154), ("kadii", 206), ("sidi", 234), ("mbeyu", 264)]
@shot(16)
def s16(t, c):
    D = dur(16); k = t / D; R_ = 13.0; it = []; pts = []
    for i, (l, an) in enumerate(ARC16):
        q = math.radians(an + 7 * t - 6); x, z = R_ * math.sin(q), R_ * math.cos(q) * .95; a, _ = stamp(l, x, z, -x * 3.2, t, i % 2, 2.35, .9, 1., "up" if i % 3 != 1 else "low"); pts.append((x, z, i % 2)); it.append(Who(l, a, dict(lid=.2, smile=.05, knit=-.2, open=.18 * (i % 2)), t, sk=f"r16{i}", grade=firelit(x, z), sdir=fsd(x, z)))
    a, ex = stamp("mekatilili", .3, -5.4, 0, t, 0, 2.35, 1., 1., rattle=True); it.append(Who("mekatilili", a, dict(lid=.26, smile=.12, knit=.1), t, extra=ex, sk="m16", grade=firelit(0, -5.4, r=14, top=(1.25, .98, .74)), sdir=(0, -.35, 1.))); pts.append((0, -5.4, 0))
    for i, (l, x, z, y) in enumerate((("katana", -13.0, 2.5, 78), ("ngala", 13.0, 2.2, -78))):
        a = Act(actor(l), x, z, y); w = abs(math.sin(math.pi * t * 4.7 + i)); a.torso(0, .2, 0, (0, 0, 0), (12, 0, 0), (0, 0, 0)); a.stand(.4, .2); [a.hand(S, (-.02, -.52 + .16 * (w if S == "L" else 1 - w), .52), (1, -.3, -.4), (-.2, -.25, 1), (0, 1, .2), 8, 3) for S in "LR"]; F = rot(Y, y) @ V3(0, 0, 3.4); it += [Who(l, a, {}, t, sk=f"d16{l}", grade=firelit(x, z), sdir=fsd(x, z)), Obj(drum(x + F[0], z + F[2], 9.0, 1.9), grade=firelit(x, z))]
    lg, fl = bonfire(t, h=6.4, w=2.6); cam = Cam((6 - 6 * k, 7.0 - 1.0 * k, 45 - 4 * k), (0, -1.0, -3), 45, roll=1.5 - 1.5 * k); return scene(cam, village("night"), it + [lg], t, 46, .8, light=(0, 1, -.1), shadow=dict(blur=7, dark=.30, col="#040a18"), pre=lambda im, cam: lampglow(im, cam, [V3(0, G + 2, 0)], 10., .20, "#ff8a3a", 1.8), post=chain(fl, lambda im, cam: embers(im, cam, V3(0, G + 5, 0), t, 50, 5, 34, 6, .10)))

# ---------------------------------------------------------------- 17, 18 "from village to village,"
def spread(t, seed, n, lead=-1, z0=3., wide=1.):
    """She leads; each village has more people dancing behind her."""
    it, pts = [], []; a, ex = stamp("mekatilili", 0, z0, 0, t, 0, 2.9, 1., 1., rattle=True); it.append(Who("mekatilili", a, dict(lid=.26, smile=.3, knit=.1), t, extra=ex, sk=f"m17{seed}")); pts.append((0, z0, 0)); who = ["kadii", "sidi", "mbeyu", "charo", "dama", "kazungu", "kadii", "sidi", "mbeyu", "charo", "kazungu", "sidi"]
    pos = [(-7.6, -4), (7.7, -5), (-13.6, -11), (13.8, -12), (-4.6, -15), (5.2, -16), (-19, -20), (19.5, -21), (-11, -24), (11.5, -25), (0, -27), (24, -30)]
    for i in range(n): x, z = pos[i]; l = who[(i + seed) % 12]; a, _ = stamp(l, x * wide, z, -x * 1.1, t, i % 2, 2.9, .9, 1., "up" if (i + seed) % 3 else "low"); it.append(Who(l, a, dict(lid=.2, smile=.3, open=.2 * ((i + seed) % 2)), t, sk=f"s17{seed}{i}", blur=0. if z > -14 else .8)); pts.append((x * wide, z, i % 2))
    return it, pts
@shot(17)
def s17(t, c):
    it, pts = spread(t + .1, 0, 5); cam = Cam((-1.6 + 2 * t, 1.6, 37), (0, 0, -2), 46, roll=-1.5); return scene(cam, village("gold", "v17", V=[(-44, -84, 1., 6, .5), (34, -96, 1.05, 7, -.4), (-4, -150, 1., 8, .1)]), it, t, 38, .9, light=(-.6, .6, .4), shadow=LOWSUN, pre=lambda im, cam: dust(im, cam, beat_dust(t + .1, pts, 2.9), "#f0c890"))
@shot(18)
def s18(t, c):
    it, pts = spread(t + .4, 4, 11); cam = Cam((2.0 - 2 * t, 6.0, 43 + 2 * t), (0, -1.2, -6), 46, roll=1.5); return scene(cam, village("day", "v18", V=[(-60, -110, 1., 9, .5), (56, -104, 1.1, 10, -.5), (8, -170, 1., 11, .1), (-22, -190, 1., 3, 0)], palms=((-46, -70, 58), (50, -66, 60), (18, -120, 56), (-30, -130, 58))), it, t, 44, .9, light=SUN, shadow=SH, pre=lambda im, cam: dust(im, cam, beat_dust(t + .4, pts, 2.9), "#e8c79a"))

# ---------------------------------------------------------------- 19 "until her people swore an oath:"
@shot(19)
def s19(t, c):
    D = dur(19); k = ease(t, 0, D); g = ease(t, .75, 1.25); lp = V3(0, G, 1.0); it = []
    a = Act(actor("mekatilili"), 0, -7.5, 0); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), (-3 * g, 0, 0)); a.stand(.2, .3); a.hand("L", lerp((.25, -.82, .1), (.34, .52, .22), g), (1, -.2, -.4), lerp((0, -1, .2), (0, 1, .1), g), lerp((1, 0, .2), (.2, .1, -1), g), 6, 5, (4, 2)); down(a, "R"); it.append(Who("mekatilili", a, dict(lid=.27, knit=.3), t, sk="m19", grade=firelit(0, -7.5, (0, 1), r=13), sdir=(0, -.25, 1)))
    P = [("katana", -8.6, -5.5, 48), ("ngala", 8.8, -5.8, -48), ("kadii", -12.6, 1.5, 84), ("sidi", 12.8, 1.0, -84), ("charo", -5.4, -14, 22), ("kazungu", 5.6, -14.5, -22), ("mbeyu", 13.5, -13, -50), ("sidi", -13.4, -13, 50)]
    for i, (l, x, z, y) in enumerate(P):
        u = ease(t, .85 + .05 * i, 1.35 + .05 * i); a = Act(actor(l), x, z, y); a.torso(*idle(t, i), 0, (0, 0, 0), (0, 0, 0), (-3 * u, 0, 0)); a.stand(.2, .3); S = "L" if i % 2 else "R"; a.hand(S, lerp((.25, -.82, .1), (.34, .48, .22), u), (1, -.2, -.4), lerp((0, -1, .2), (0, 1, .1), u), lerp((1, 0, .2), (.2, .1, -1), u), 6, 5, (4, 2)); down(a, "R" if S == "L" else "L"); it.append(Who(l, a, dict(lid=.25, knit=.15), t, sk=f"o19{i}", grade=firelit(x, z, (0, 1), r=13), sdir=fsd(x, z, (0, 1), 1.), blur=.6 if z < -12 else 0))
    lg, fl = bonfire(t, (0, 1), 4.6, 2.0); cam = Cam((3 - 3 * k, 1.8 + 1.0 * k, 41 - 5 * k), (0, .4, -4), 45, roll=-1 + k); return scene(cam, kaya("night"), it + [lg], t, 40, .8, light=(0, 1, -.1), shadow=dict(blur=7, dark=.3, col="#020810"), pre=lambda im, cam: lampglow(im, cam, [V3(0, G + 3, 1)], 12., .24, "#ff9a4a", 2.6), post=chain(fl, lambda im, cam: embers(im, cam, V3(0, G + 3, 1), t, 30, 3, 30, 8, .09)))

# ---------------------------------------------------------------- 20 "we will not obey."
def said(t, W): return max([0.] + [math.sin(math.pi * (t - a) / (b - a)) for a, b in W if a <= t < b])
@shot(20)
def s20(t, c):
    D = dur(20); k = ease(t, 0, D); sp = said(t, ((.08, .28), (.32, .56), (.60, .84), (.88, 1.12), (1.14, 1.48))); it = []
    for i, (l, x, z, y) in enumerate((("mekatilili", 0, 0, 0), ("kadii", -4.0, -4.6, 10), ("charo", 4.1, -5.2, -10), ("katana", -6.6, -11, 12), ("sidi", 6.9, -11.5, -12), ("ngala", 1.8, -13.5, 0))):
        a = Act(actor(l), x, z, y); br, dr = idle(t, i); a.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), (-1 + 2.5 * bump(t, .7, .12), 0, 0)); a.stand(.1, .3); down(a, "L"); down(a, "R"); f = .95 + .07 * math.sin(t * 17 + i); it.append(Who(l, a, dict(lid=.27, knit=.5, brow=-.008, open=(.42 if i == 0 else .34) * sp, look=(0, 0)), t, sk=f"w20{i}", grade=tuple(np.array(firelit(x, z, (0, 12), (1.30, 1.0, .74), r=20)) * f), sdir=(.35, -.35, 1.), blur=0 if i < 3 else 1.1))
    cam = Cam((.8 - .8 * k, 4.8, 21.0 - 3.6 * k), (0, 5.5, 0), 36, roll=-1.5 + 1.5 * k); return scene(cam, kaya("night"), it, t, 21, 1.4, light=(0, .4, -1), shadow=MOON, post=lambda im, cam: embers(im, cam, V3(0, G + 4, 8), t, 26, 8, 26, 9, .05))

# ================================================================ E: sent away, and back
# ---------------------------------------------------------------- 21 "So the British sent her"
def roped(a, y=-.64, z=.44):
    """Wrists tied in front of her."""
    a.hand("L", (-.12, y, z), (1, -.4, -.3), (-.55, -.5, .7), (.4, .3, .8), 36, 1); a.hand("R", (-.12, y - .02, z + .02), (1, -.4, -.3), (-.55, -.5, .7), (.4, .3, .8), 36, 1); a.done(); L, R = a.p.P["wrist.L"], a.p.P["wrist.R"]; m = (L + R) / 2; return [tube([a.p.P["wrist." + S] + a.F @ V3(0, q, 0) for q in (-.2, .2)], .42, "sand_d", "ring", 12) for S in "LR"], m
def guard(look, dist, x, z0, yaw, t, ph, **k):
    a = walk(actor(look), dist, x, z0, yaw, step=6.6, cadence=ph, arms="L", clench=30); h, d = a.grip("R", (.16, -.34, .40), (.30, 1, -.25), (1, .2, .2), pole=(1, -.5, -.5)); return Who(look, a, dict(lid=.38, look=(0, 0)), t, extra=rifle(h - d * .5, d, up=a.F @ Z * -1), **k)
@shot(21)
def s21(t, c):
    D = dur(21); k = t / D; v = 9.; z = -6 + v * t; a = walk(actor("mekatilili"), v * t, 0, -6, 0, step=6.4, arms=False, lean=0, head=(-4, 0, 0)); ex, m = roped(a); M = Who("mekatilili", a, dict(lid=.28, knit=.45, brow=-.01, smile=-.15), t, extra=ex, sk="m21"); it = [M, guard("askari1", v * t, -6.7, -10.5, 0, t, .3, sk="a21"), guard("askari2", v * t, 6.8, -11.0, 0, t, .7, sk="b21")]
    P = [("kadii", -14.5, -20, 40, "chest"), ("sidi", 14.8, -22, -40, "chest"), ("katana", -11, -30, 25, "stick"), ("dama", 11.5, -29, -25, "chest")]; cam = Cam((-1.8 + 1.2 * k, -3.6 + 1.0 * k, z + 34), (0, .4, z), 46, roll=-2 + 2 * k); pf = [(x, z - 2 - 4 * j, .1 + .3 * j, i * 4 + j) for i, x in enumerate((-7.6, 0, 7.7)) for j in range(3)]
    return scene(cam, village("gold", "v21"), crowd(P, t, 1.1, ex=dict(knit=-.7, brow=.03, smile=-.4)) + it, t, 32, 1., light=(-.6, .6, .4), shadow=LOWSUN, pre=lambda im, cam: dust(im, cam, pf, "#f0c890"))

# ---------------------------------------------------------------- 22 "to a prison on the far side of the country."
@shot(22)
def s22(t, c):
    D = dur(22); u = ease(t, .15, 1.75); z = lerp(1.35, .76, ease(t, 0, 1.5)); z = z + .10 * ease(t, 1.9, D); c_ = lerp(HOME + [-120, -60], (HOME + WEST) / 2 + [0, -40], ease(t, 0, 1.5)); im = lambda c: mapshot(c_ + (WEST - c_) * .12 * ease(t, 1.9, D), z, -5 + 4 * t / D, [(ROAD_W, u, "#c8352b")]); return dict(cam=Cam((0, 0, 30), (0, 0, 0), 40), bg=im, items=[])

# ---------------------------------------------------------------- 23 "Within months, she was gone."
def beads(at, s=1.):
    """Her string of cowries and beads, lying on the floor."""
    q = np.linspace(0, 2 * math.pi, 41); P = [np.asarray(at, float) + s * V3((1.7 + .28 * math.sin(3 * u)) * math.cos(u), .16, (1.05 + .22 * math.cos(2 * u + 1)) * math.sin(u)) for u in q]; m = tube(P, .14 * s, "shell", "ring", 10); m.A = np.asarray(m.V) - at; cy = np.array([ID[c] for c in ("shell", "madder", "shell", "bead", "shell", "leather_d")]); m.paint = lambda a: cy[np.floor((np.arctan2(a[:, 2] * 1.5, a[:, 0]) / math.pi + 1) * 12).astype(int) % 6]; m.edges = [ID[c] for c in ("madder", "bead", "leather_d")]; return m
@shot(23)
def s23(t, c):
    D = dur(23); sw = 74 * ease(t, .10, .80) + 2 * math.sin(t * 9) * math.exp(-t * 2); k = ease(t, .55, D); cl = cell(); a = Act(actor("askari2"), -6.3, 7.4, 152); a.torso(0, .1, .3 * ease(t, .5, 1.1), (0, 0, 0), (5 * ease(t, .4, 1.), 0, 0), (6 * ease(t, .4, 1.), -8, 0)); a.stand(.2, .5); down(a, "L"); a.hand("R", (.10, -.36, .66), (1, -.5, -.3), (0, .1, 1), (.4, .8, 0), 40, 2)
    A = Who("askari2", a, {}, t, grade=(.62, .74, 1.0), sdir=(.5, .2, -.8), sk="a23", blur=.9); d = Obj(gate(0, 5.2, 18.7, 27, sw, n=8), grade=(.80, .92, 1.15), sdir=V3(.4, .3, 1)); B = Obj([beads((-1.1, G, -3.0), 1.15)], grade=(.95, 1.05, 1.15), sdir=V3(-.1, .8, -.4))
    cam = Cam((lerp(.6, -.6, k), lerp(5.4, 3.2, k), lerp(28, 13.5, k)), (lerp(0, -1.0, k), lerp(2.6, G + 1.8, k), lerp(-8, -3.4, k)), 40, roll=-1.5 + 1.5 * k); return dict(cam=cam, bg=lambda c_: cl.render(c_, 24, .8, t), items=[A, d, B], post=lambda im, cam: cl.beam(im, cam, .26))

# ---------------------------------------------------------------- 24 to 27: forest, river, dust, home
def journey(dist, x, z0, yaw, t, step=7.2, who="on_the_road", sk="j", grade=None, ex=None, lift=0., floor=None, **k):
    a = walk(actor("mekatilili"), dist, x, z0, yaw, step=step, heavy=1.1, lean=5, clench=44, head=(-3, 0, 0)); return a, Who(who, a, dict(dict(lid=.26, knit=.35, smile=-.1), **(ex or {})), t, sk=sk, floor=floor, **({} if grade is None else dict(grade=grade)), **k)
@shot(24)
def s24(t, c):
    D = dur(24); v = 13.; k = t / D; a, M = journey(v * t + 2, -9.5, -1, 82, t, sk="m24", grade=(.94, 1.0, .88)); x = -7.5 + v * t; fr = Tufts([(q * 3.1 + .6 * math.sin(q * 5), 10 + 1.2 * math.sin(q * 2.), 4.2, q + 50) for q in range(-5, 6)], t, n=8, cols=("grass_d", "grass_c"), blur=1.6)
    return scene(Cam((x * .85 + 1.4, .4, 32), (x * .85 + .8, .8, 0), 44, roll=1.2 - 2.4 * k), kaya("day"), [M, fr], t, 32, 1., light=(-.3, .9, .3), shadow=dict(blur=9, dark=.4, col="#10241c"))
def ripples(im, cam, t, x, z, col="#eaf6f0", n=4, v=5.):
    im = np.ascontiguousarray(im * 1.).astype(np.float32)
    for i in range(n):
        r = 2.6 + ((t * v + i * 1.9) % (n * 1.9)); al = 1 - r / (n * 1.9 + 2.6); q = np.linspace(0, 2 * math.pi, 60); P = cam.proj(np.c_[x - (r - 2.6) * .5 + r * 1.25 * np.cos(q), np.full(60, G + .02), z + r * .9 * np.sin(q)])[:, :2]; ov = im.copy(); cv2.polylines(ov, [np.round(P * 16).astype(np.int32)], True, tuple(float(v_) for v_ in np.array(bgr(col)) / (255. if im.max() <= 1.01 else 1.)), 7, cv2.LINE_AA, 4); im = im * (1 - .7 * al) + ov * .7 * al
    return im
@shot(25)
def s25(t, c):
    """She stands on the river bed; the water is a second ground, `deep` above it, so the background is seen by a camera that much lower."""
    D = dur(25); v = 7.; k = t / D; deep = 4.6; a = walk(actor("mekatilili"), v * t + 3, -8, 0, 90, step=5., heavy=1.2, lean=6, arms=False, head=(-3, 0, 0))
    for S, q in (("L", 0.), ("R", 1.4)): a.hand(S, (.72, -.10 + .10 * math.sin(t * 6 + q), .30), (.3, -.6, -.8), (.6, 0, .7), (.2, .9, -.4), 14, 6)
    x = -5 + v * t; M = Who("on_the_road", a, dict(lid=.26, knit=.4), t, sk="m25", floor=G + deep, grade=(1.02, .95, .95)); bg = coast("dawn", "river", seed=41, npalm=8, nwood=30, near=44., water=lambda X_, Z_: np.minimum(Z_ + 34 + 3 * np.sin(X_ * .06), 60 - Z_), keep=lambda x, z: z < -36)
    view = lambda up: Cam((x + 1.6, up - 1.2, 27), (x + .8, up - 3.6, 0), 44, roll=-1.5 + 3 * k); low = view(0.); return dict(cam=view(deep), bg=lambda _: bg.render(low, focus=28, blur=1., t=t), items=[M], light=(.4, .4, -.8), pre=lambda im, _: ripples(im, low, t, x, 0))
@shot(26)
def s26(t, c):
    D = dur(26); v = 11.; k = t / D; a, M = journey(v * t + 2, -9, -30, 90, t, sk="m26", grade=(.52, .36, .36)); pf = [(-9 + v * t - 1.5 - 3.4 * i, -30, .10 + i * .2, i) for i in range(6)]
    return scene(Cam((0, -4.2, 28), (-.5 + k, 3.4, -30), 40, roll=0), coast("dust", "dry", seed=43, sun_az=(0., .105)), [M], t, 58, .8, light=(.05, 1.3, -.8), shadow=dict(blur=3, dark=.5, col="#5a2a24"), pre=lambda im, cam: dust(im, cam, pf, "#ffc98a"), post=lambda im, cam: drifting(im, cam, t, "#ffc27c", .55, 0, 9, (-60, 0), 7, 30, 16))
@shot(27)
def s27(t, c):
    D = dur(27); k = t / D; g = ease(t, 0, .35); a = Act(actor("mekatilili"), 3.6, 0, -58); a.torso(0, .3 + .5 * g, 0, (0, 0, 0), (12 * g, 0, 0), (8, 0, 0)); a.stand(.3, .7, 14); [a.hand(S, lerp((.3, -.7, .2), (.42, -.30, .74), g), (1, -.3, -.4), (-.05, .05, 1), (.5, .3, -.6), 12, 7, (4, 2)) for S in "LR"]; M = Who("on_the_road", a, dict(lid=.28, smile=.75, knit=-.3, look=(0, -.25)), t, sk="m27")
    b = run(actor("dama"), 12 * t, -11.5, 3.6, 82, step=11, lean=10, arms=False, phase=.1); [b.hand(S, (.45, .02, .80), (.6, -.6, -.6), (.1, .15, 1), (.4, .5, -.7), 10, 7, (4, 2)) for S in "LR"]; B = Who("dama", b, dict(smile=.9, lid=.15, look=(0, .15)), t, sk="d27"); P = [("kadii", -5, -17, 14, "chest"), ("katana", 9.5, -18, -20, "stick"), ("mbeyu", 1.5, -20, 0, "clasp"), ("kazungu", -12, -21, 30, "down")]
    return scene(Cam((-1.0, .2, 34 - 2 * k), (-1.6, .2, 0), 46, roll=1.5 - 1.5 * k), village("gold", "home"), crowd(P, t, .9, ex=dict(smile=.7)) + [M, B], t, 34, .9, light=(-.6, .6, .4), shadow=LOWSUN)

# ---------------------------------------------------------------- 28 "They caught her again,"
@shot(28)
def s28(t, c):
    D = dur(28); th = .40; k = t / D; g = ease(t, th - .30, th + .02) ** 1.4; rc = bump(t, th + .05, .12); a = Act(actor("mekatilili"), 0, 0, 0); br, dr = idle(t); a.torso(br, dr, -.7 * ease(t, th, th + .15), (0, 0, 0), (-3 * rc, 0, 0), (-2 * rc, 0, 0)); a.stand(.2, .4); down(a, "L"); down(a, "R"); M = Who("mekatilili", a, dict(lid=.27, knit=.55 * ease(t, th, th + .1), brow=-.01, smile=.15 - .35 * ease(t, th, th + .1)), t, sk="m28"); it = [M]
    for l, sg in (("askari1", -1), ("askari2", 1)):
        x = sg * (6.7 + 9. * (1 - g)); b = Act(actor(l), x, 1.6, -sg * 62); b.torso(0, .2, 0, (0, 0, 0), (6, 0, 0), (0, 0, 0)); b.stand(.35, .8, 14); S = "L" if sg < 0 else "R"; o = "R" if sg < 0 else "L"; m = V3(0, 2.4, 4.6 + .5 * sg); d = nrm(V3(-sg * .86, .52, .02)); hw = m - d * 3.4 + V3(sg * 9. * (1 - g), -1.5 * (1 - g), 0); b.grip(S, hw, d, (-sg * .2, .1, 1), pole=(1, -.6, -.3), world=True); b.grip(o, hw - d * 2.7, d, (-sg * .2, .1, 1), pole=(1, -.6, -.5), world=True); it.append(Who(l, b, dict(lid=.36, knit=.2), t, extra=rifle(hw - d * 1.6, d, up=V3(0, 0, -1)), sk=f"c28{l}"))
    cam = Cam(V3(-.8 + .8 * k, 1.4, 28 - 3.5 * k) + jitter(t, [th], .45), (0, 2.0, 0), 44, roll=-2 + 1.0 * k); P = [("kadii", -7.5, -17, 18, "chest"), ("dama", 7.4, -15, -18, "chest"), ("katana", 11.5, -21, -26, "stick")]; return scene(cam, village("gold", "home"), crowd(P, t, 1.1, ex=dict(knit=-.6, wide=.4, brow=.03)) + it, t, 28, 1., light=(-.6, .6, .4), shadow=LOWSUN, post=lambda im, cam: slashes(im, cam, V3(0, 2.4, 5.2), t - th, 10, 6, .8, 3.6))

# ---------------------------------------------------------------- 29 "and sent her north, to Kismayu."
@shot(29)
def s29(t, c):
    D = dur(29); u = ease(t, .15, 1.65); z = lerp(1.35, 1.0, ease(t, 0, 1.4)) + .10 * ease(t, 1.7, D); c_ = lerp(HOME + [40, -80], (HOME + NORTH) / 2, ease(t, 0, 1.4)); return dict(cam=Cam((0, 0, 30), (0, 0, 0), 40), bg=lambda c: mapshot(c_ + (NORTH - c_) * .12 * ease(t, 1.7, D), z, 5 - 4 * t / D, [(ROAD_W, 1, "#8d6a5a"), (ROAD_N, u, "#c8352b")]), items=[])

# ---------------------------------------------------------------- 30 "The stories say she came back from there, too."
def beach(): return coast("dawn", "beach", seed=45, npalm=0, nwood=0, bushes=0, sun_az=(.13, .085), hill=.05, palms=((-30, -30, 56), (-40, -58, 60), (-34, -92, 58), (-52, -130, 58), (-60, -180, 58), (-78, -240, 58)), water=lambda X_, Z_: (X_ - 7.5 - 1.8 * np.sin(Z_ * .07) - .02 * np.maximum(0, -Z_)) * 1.0)
def surf(im, cam, t):
    """The edge of the sea sliding up the sand and back."""
    im = np.ascontiguousarray(im * 1.).astype(np.float32); z = 16 - 276 * np.linspace(0, 1, 150) ** 2.2
    for i in range(3):
        sl = 1.5 * math.sin(t * 1.5 - i * .9) + i * 3.4 - .6; x = 7.5 + 1.8 * np.sin(z * .07) + .02 * np.maximum(0, -z) + sl + .40 * np.sin(z * .42 + i * 2); A, B = cam.proj(np.c_[x, np.full(150, G + .02), z]), cam.proj(np.c_[x + .9 + .4 * np.sin(z * .5 + i), np.full(150, G + .02), z]); ok = A[:, 2] > 6; ov = im.copy(); cv2.fillPoly(ov, [np.round(np.vstack([A[ok, :2], B[ok, :2][::-1]]) * 16).astype(np.int32)], (.93, .97, 1.), cv2.LINE_AA, 4); q = .8 - .22 * i; im = im * (1 - q) + ov * q
    return im
@shot(30)
def s30(t, c):
    D = dur(30); v = 8.5; k = ease(t, 0, D); a, M = journey(v * t, -.6, -40, 4, t, who="mekatilili", sk="m30", ex=dict(smile=.25 * ease(t, 1.8, 2.8), knit=.1), sdir=(.5, .2, .85)); prints = []
    def feet(im, cam):
        im = np.ascontiguousarray(im * 1.).astype(np.float32); q = np.linspace(0, 6.28, 16)
        for i in range(26):
            z = -40 + v * t - 1.5 - i * 3.7; P = cam.proj(np.c_[-.6 + (-1) ** i * .8 + (z + 40) * .07 + .45 * np.cos(q), np.full(16, G + .01), z + 1.05 * np.sin(q)]); ov = im.copy(); cv2.fillPoly(ov, [np.round(P[:, :2] * 16).astype(np.int32)], (.36, .34, .44), cv2.LINE_AA, 4) if P[:, 2].min() > 6 else 0; im = im * .55 + ov * .45
        return im
    cam = Cam((-3.0 + 1.6 * k, 1.0 + .6 * k, 14), (1.6 - 1.0 * k, 1.2, -30), 40, roll=-1 + k); return scene(cam, beach(), [M], t, 40, .7, light=(.35, .35, -.85), shadow=dict(blur=6, dark=.4, col="#2c3050"), pre=chain(lambda im, cam: surf(im, cam, t), feet), post=lambda im, cam: birds(im, cam, t, 5, 8, (30, 75, -300), (.42, .34, .40)))

# ---------------------------------------------------------------- 31 "You can take a leader out of the room."
def gap(t, blur=0., step=0.):
    """Everyone who danced with her, standing round the place where she stood; only her rattle is there."""
    P = [("kadii", -8.0, -1.5, 52, "clasp"), ("dama", 7.0, .8, -56, "down"), ("sidi", 9.6, -5.5, -44, "clasp"), ("mbeyu", -9.8, -8.5, 38, "clasp"), ("charo", -4.4, -13, 14, "down"), ("kazungu", 4.6, -13.5, -14, "down"), ("katana", -13.5, -15.5, 34, "stick"), ("ngala", 13.0, -14.5, -36, "stick"), ("sidi", 0, -19, 0, "clasp"), ("charo", 9, -21, -16, "down"), ("kadii", -8.6, -22, 14, "clasp")]
    return P
def rattle_down(): return Obj([kayamba((0, G + .42, -2.6), euler(-90, 16, 0), 4.3, 2.8)], at=(0, G, -2.6))
@shot(31)
def s31(t, c):
    D = dur(31); k = ease(t, 0, D); o = Act(actor("officer"), 6.5, 15.5, 194); o.torso(*idle(t), 0, (0, 0, 0), (-3, 0, 0), (0, 12, 0)); o.stand(.3, .4); [o.fist(S, (-.14, -.68, -.38), (1, .2, -.8), (-.8, -.4, .1), (.1, .2, -1)) for S in "LR"]; O = Who("officer", o, {}, t, sk="o31", blur=1.2)
    cam = Cam((1.6 - 1.4 * k, 5.6 - .8 * k, 37 - 4.0 * k), (.4, -2.0, -4), 46, roll=1 - k); return scene(cam, village("dusk", "gap"), crowd(gap(t), t, lambda z: .8 if z < -16 else 0, (0, -.25), dict(knit=-.4, brow=.02, smile=-.3)) + [rattle_down(), O], t, 40, .8, light=(-.2, .7, -.5), shadow=LOWSUN)

# ---------------------------------------------------------------- 32 "Can you take out what she"
@shot(32)
def s32(t, c):
    D = dur(32); TH = (.24, .66, 1.08); it = []
    def st(l, x, z, yaw, off, up_=1., **k):
        a = Act(actor(l), x, z, yaw); a.torso(0, .25 + .25 * max(bump(t, q + off, .07) for q in TH), 0, (0, 0, 0), (0, 0, 0), (0, 0, 0)); lf = [0., 0.]
        for i, q in enumerate(TH):
            u = t - (q + off); lf[i % 2] += (ease(u, -.30, -.10) * (1 - ease(u, -.10, 0.) ** 2)) if off < 9 else 0
        a.foot("L", .25, .1, 14, lift=2.6 * lf[0] * up_, pitch=26 * lf[0]); a.foot("R", .25, -.1, 14, lift=2.6 * lf[1] * up_, pitch=26 * lf[1]); down(a, "L"); down(a, "R"); return Who(l, a, {}, t, sk=f"f32{l}{x:.0f}", **k)
    g2 = [("kadii", -7.0, -6.5, 10, .42), ("sidi", 7.0, -7.0, -8, .42), ("mbeyu", 0.6, -11, 0, .42), ("charo", -13, -13, 8, .84), ("kadii", 13, -13.5, -8, .84)]
    it = [st("dama", -.4, 1.5, 6, 0.)] + [st(l, x, z, y, o, blur=.5 + .07 * -z) for l, x, z, y, o in g2]; hits = [(q + o, x + (.9 if i % 2 == 0 else -.9), z + 1.2) for l, x, z, y, o in [("dama", -.4, 1.5, 6, 0.)] + g2 for i, q in enumerate(TH)]
    cam = Cam(V3(1.6 - 1.4 * t / D, G + 1.9 + .4 * t, 17.5 + 2.2 * t) + jitter(t, [q for q in TH], .35), (0, G + 1.7, -1), 40, roll=-2); return scene(cam, village("dusk", "gap"), it, t, 18, 1.2, light=(-.2, .7, -.5), shadow=LOWSUN, pre=lambda im, cam: dust(im, cam, [(x, z, t - h_, i) for i, (h_, x, z) in enumerate(hits) if t > h_], "#d08a62"), post=lambda im, cam: slashes(im, cam, V3(.4, G + .3, 2.7), min([t - q for q in TH if 0 <= t - q < .15] + [9.]), 9, 7, 1.2, 3.4))

# ---------------------------------------------------------------- 33 "already started?"
@shot(33)
def s33(t, c):
    D = dur(33); k = ease(t, 0, D); it = []; pts = []; who = ["dama", "kadii", "sidi", "mbeyu", "charo", "kazungu", "katana", "ngala", "kadii", "sidi", "charo", "mbeyu", "kazungu", "sidi"]; pos = [(0, 1.5), (-7.4, -3), (7.5, -3.5), (-13.4, -9.5), (13.5, -10), (-4.6, -11.5), (4.7, -12), (-19.5, -17), (19, -17.5), (-10, -19), (10.5, -19.5), (0, -21), (-17, -27), (17, -27.5)]
    for i, (l, (x, z)) in enumerate(zip(who, pos)): a, _ = stamp(l, x, z, -x * 1.0, t + .05, i % 2, 2.9, 1., 1., "up" if i % 3 != 2 else "low"); pts.append((x, z, i % 2)); it.append(Who(l, a, dict(lid=.18, smile=.45, open=.35 * (i % 3 != 1) * (.6 + .4 * math.sin(t * 9 + i)), look=(0, .05)), t, sk=f"z33{i}", blur=0 if z > -14 else .8))
    cam = Cam((2.4 - 2.4 * k, .6 + 5.0 * k, 26 + 17 * k), (0, 1.4 - 1.6 * k, -4), 46, roll=-2 + 2 * k); return scene(cam, village("dusk", "gap"), it, t, 40, .8, light=(-.2, .7, -.5), shadow=LOWSUN, pre=lambda im, cam: dust(im, cam, beat_dust(t + .05, pts, 2.9), "#d08a62"), post=lambda im, cam: embers(im, cam, V3(0, G + 4, 0), t, 40, 18, 30, 12, .07))
