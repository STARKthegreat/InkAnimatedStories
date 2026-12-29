"""The shots. Times inside a shot are seconds since its cut."""
from inkedkit import *
from inkedkit import mh
from inkedkit.room import flames, logs
from sets import *
from things import *

def idle(t, s=0., amt=1.): return .06 * amt * math.sin(t * 2.3 + s), .05 * amt * math.sin(t * 2.3 + s)
def bump(t, a, w=.06): return math.exp(-((t - a) / w) ** 2)
YOUNG = ("nandi1", "nandi2", "nandi3"); FURRED = ("koitalel", "kimnyole"); TROOP = ("askari1", "askari2")
class Who(Fig):
    """A Fig that dresses itself: cloak, twists and pigtail, helmet, fez and boots."""
    def __init__(s, look, a, ex=None, t=0., cloak=None, swing=0., back=0., tip=(0, 0, 0), hat=True, extra=(), **k):
        a.done(); s.t, s.sb = t, (swing, back); e = list(extra); s.cl = None
        if look in FURRED and cloak is not False: s.cl = mantle(a, t, **(cloak or {})); e.append(s.cl)
        if look in YOUNG: e.append(pigtail(a.p, t, swing, back))
        if look == "captain": e += boots(a.p, "captain") + (helmet(a.p, tip) if hat else [])
        if look in TROOP and hat: e += fez(a.p, tip, t)
        super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=e, **k)
    def draw(s, cam, *a, **k):
        o = list(getattr(s, "more", []))
        if s.cl is not None: o += shag(cam, s.cl, s.t)
        if s.look in YOUNG:
            for q in tags(actor(s.look), s.p, s.t, swing=s.sb[0], back=s.sb[1]):
                f = q.pop("facing"); z = cam.proj(q["pts"][:1])[0, 2]
                if np.dot(f, nrm(cam.pos - q["pts"][0])) > -.15: o.append(dict(q, z=z - .25))
        s.locks = o; old = s.sdir
        if old is None and s.look in ("captain",) + TROOP: s.sdir = nrm(nrm(cam.pos - s.p.P["head"]) * [1, 0, 1]) + np.array([0, .12, 0]) - .5 * cam.R[0]
        r = super().draw(cam, *a, **k); s.sdir = old; return r
def scene(cam, bg, items, t, focus=26., blur=.8, **k): return dict(cam=cam, bg=lambda c: bg.render(c, focus=focus, blur=blur, t=t), items=items, **k)
SUN = (.45, .75, .55); SH = dict(blur=4, dark=.45, col="#152334")

NG = (.62, .66, .92); FG = (1.0, .74, .58)                       # moonlight; firelight
def chain(*f):
    def g(im, cam):
        for q in f: im = q(im, cam) if q else im
        return im
    return g
def eyefire(t, amt=1.):
    """after= hook: a small fire standing in each eye."""
    def f(fig):
        def g(cv, cam, W0, ppu):
            D = fig.actor.D; F = PEOPLE[fig.actor.kind]["face"]; an = D["an"]
            for sd in (-1, 1):
                a = an.cast(np.array([[sd * F["x"], F["y"] - .004], [sd * F["x"], F["y"] + .02]]) * D["hs"] + D["hc"][:2], "z", 1, D["headtri"]); q = cam.proj(an.at(fig.V, a))[0]; r = F["iris"] * D["hs"] * cam.f / q[2]
                for k, col in ((1., "#ff8a2a"), (.55, "#ffe08a")):
                    n = 5; g_ = np.random.default_rng(int(t * 15) * 7 + sd + 5); P = [(-.62 * k, -.45)]
                    for i in range(n): u = -1 + 2 * (i + .5) / n; h = (1.10 * k * (1 - .6 * abs(u) ** 1.4) * g_.uniform(.75, 1.2)); P += [(u * .55 * k, -.45 + h), ((u + 1 / n) * .55 * k, -.45 + h * .5)]
                    cv.poly(q[:2] + np.array(P + [(.55 * k, -.5)]) * [r, -r] * amt, bgr(col))
        return g
    return f

# ---------------------------------------------------------------- 1 "They say his father"
@shot(1)
def s1(t, c):
    k = t / dur(1); a = Act(actor("koitalel"), 0, 0, 0); a.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (2 - 2 * k, 0, 0)); a.stand(); a.hand("L", (.25, -.85, .1)).hand("R", (.25, -.85, .1)); fl = .5 + .5 * math.sin(t * 23) * math.sin(t * 9.1 + 1)
    K = Who("koitalel", a, dict(lid=.30 - .10 * ease(t, .15, .5), knit=.35, brow=-.005, look=(0, 0), smile=-.15), t, grade=(1.0 + .06 * fl, .72 + .04 * fl, .54), sdir=(.0, -.5, .9), shade=.9, sk="k1"); K.after = eyefire(t)(K); hd = a.p.at("head", (0, .47, .9))
    cam = Cam(hd + V3(.10 - .2 * k, .06, 7.4 - 1.3 * k), hd + V3(0, -.22, 0), 27, roll=1.2 * (1 - k)); fire = hd + V3(0, -9.5, 3.5)
    return scene(cam, hills("night"), [K], t, 8, 1.2, post=lambda im, cam: embers(im, cam, hd + V3(0, -5.5, 2.2), t + 3, 46, 7., 12., 4, .022))

# ---------------------------------------------------------------- 3 "would tear through their homeland."
def curve_smoke(tr, t, v, n=26, sp=7., seed=0):
    """Smoke that trails back along the line from the funnel."""
    o = []
    for i in range(n): u = i / n; a = (t * 2.4 + 0) % (1 / 2.4 * 2.4) if False else 0; b = i * sp + (v * t) % sp; r = np.random.default_rng(i - int((v * t) // sp) + 500); p = tr.w((r.normal(0, 1.2) + .05 * b * math.sin(i * .6 + seed), 37 + .24 * b + 3 * math.sin(b * .06 + seed), -4.4 - b)); o.append((p, 3.0 + .085 * b, i - int((v * t) // sp), .25 + .6 * u))
    return o
@shot(3)
def s3(t, c):
    D = dur(3); v = 118.; z = -178 + v * t; go = ease(t, 1.45, D); tr = Train((-4, z), 0, v * t, 3, rock=.5 * math.sin(t * 13)); loc, _ = shake("INVESTIGATION", t, 2.); q = ease(t, .2, 1.6); amp = .15 + .9 * ease(t, .7, 1.6)
    cam = Cam(V3(15.5, -4.6 + 1.4 * q, 36) + loc * amp + jitter(t, [.35 * i for i in range(6)], .18 * amp), V3(-2 - 3 * go, 6 + 4 * q, -20), 58, roll=-3 - 5 * q)
    pf = [(-4 + s * 11, z + 4 - 9 * i, (i + .5) * .10, i * 2 + s) for i in range(9) for s in (-1, 1)]; wind = lambda b, h: .55 * bump(b[2], z + 6, 22) * (1 if b[0] > -4 else -1)
    gr = [(x, zz, h, i) for i, (x, zz, h) in enumerate([(13.5, 14, 3.2), (17, 2, 3.0), (10.5, 23, 2.4), (15.5, -12, 3.2), (18, -30, 3.4), (-19, -6, 3.0), (-21, -26, 3.2), (-17.5, 10, 2.6), (20, 14, 3.4)])]
    return scene(cam, hills("dusk"), [Obj(track(-4, -420, 60), at=V3(0, G, 60), z=900), tr.obj(shadow=False, grade=(1., .88, .84)), Tufts(gr, t, grade=(.92, .74, .72), part=wind, n=9)], t, 60, .6, pre=lambda im, cam: smoke(im, cam, curve_smoke(tr, t, v), "#c98f86", "#3b2c42"), post=chain(lambda im, cam: lampglow(im, cam, [tr.w(p) for p in LAMPS]), lambda im, cam: dust(im, cam, pf, "#d99a78")))

# ---------------------------------------------------------------- 10 "While Koitalel arap Samoei lived,"
@shot(10)
def s10(t, c):
    k = ease(t, 0, dur(10)); br, dr = idle(t); a = Act(actor("koitalel"), 0, 0, -16); a.torso(br, dr, 0, (0, 0, 0), (-2, 6, 0), (3, 22 - 10 * k, 0)); a.stand(.25, .5, 16)
    h, d = a.grip("R", (.50, -.18, .46), (.02, 1, .02), (1, .25, .1), pole=(1, -.6, -.4)); a.hand("L", (.24, -.84, .06), curl=26)
    K = Who("koitalel", a, dict(lid=.27, knit=.3, look=(.2 - .25 * k, .0), smile=-.12), t, cloak=dict(lift=.10 + .05 * math.sin(t * 2.1), wind=.45 + .2 * math.sin(t * 1.7), wide=1.25, sway=1.3), extra=staff(h, d, 18., .64, True), sk="k10")
    cam = Cam((-4.4 + 1.6 * k, 1.2 + 1.0 * k, 37 - 6. * k), (-1.2 - .3 * k, .9 + .8 * k, 0), 41, roll=1.5 - 1.5 * k); rocks = Rocks([(-9.5, -6, 2.6, 3), (10.8, -9, 3.6, 7), (6.6, 1.5, 1.1, 9), (-6.6, 3.0, .8, 11)])
    G1 = Tufts([(-7.5, 5, 1.8, 1), (4.6, 6.5, 1.5, 2), (8.6, 3.6, 2.0, 3), (-3.0, 8.5, 1.5, 4), (-11, 1, 2.0, 5), (12, -1, 1.9, 6)], t)
    return scene(cam, hills("day"), [rocks, G1, K], t, 30, .8, light=SUN, shadow=SH, mid=lambda im, cam: drifting(im, cam, t, DAY["mist"], .55, 0, 6, (-90, -24)))

# ---------------------------------------------------------------- shared staging
def aim(look, x, z, yaw, t, kick=0., pitch=0., kneel=0., s=0., drop=.3, lead=0., **k):
    """A rifleman taking aim along his own heading. Returns the figure, the muzzle and the way it points."""
    a = Act(actor(look), x, z, yaw, k.pop("lift", 0.))
    if kneel: a.sink(kneel)
    br, _ = idle(t, s); a.torso(br, drop, -.35 * kick, (0, -26, 0), (7 - 7 * kick, -16, 0), (7 - 4 * kick, 34, -9)); d = a.F @ (rot(X, -pitch) @ rot(Y, lead) @ Z); h = a.shoulder("R") + a.F @ V3(.35, .30, 2.75) - d * .55 * kick + V3(0, .5 * kick, 0); up = rot(nrm(np.cross(Y, d)), 0) @ Y
    a.grip("R", h - V3(0, .10, 0) - d * .15, d * .9 - Y * .35, (.75, .1, -.6), pole=(1, -.75, -.2), world=True); a.grip("L", h + d * 3.3 + V3(0, .12, 0), d, (.45, -.85, 0), pole=(.35, -1, .1), flip=-1, world=True)
    if kneel: a.foot("L", .2, 0, 6).foot("R", .2, 0, 10)
    else: a.foot("L", .15, 1.5, 10).foot("R", .35, -1.5, 40)
    e = dict(dict(lid=.42, squint=(.25, 0), knit=.6, smile=-.3, brow=-.01), **k.pop("e", {})); f = Who(look, a, e, t, extra=rifle(h, d) + list(k.pop("extra", [])), sk=f"{look}{x:.0f}{z:.0f}", **k); return f, muzzle_of(h, d), d
def shots_at(t, th, dur_=.09): return [q for q in th if 0 <= t - q < dur_]
def kick(t, th): return max([0.] + [math.exp(-(t - q) * 9) for q in th if t >= q])
def gunsmoke(muz, t, size=1.):
    """Smoke left hanging by shots: (time, muzzle, way) -> puffs for smoke()."""
    o = []
    for i, (th, m, d) in enumerate(muz):
        u = t - th
        if 0 <= u < 1.6: [o.append((m + d * (1.2 + 4.5 * (1 - math.exp(-3 * u)) + j * 1.1) + V3(.3 * j, .5 * u + .25 * j, 0), size * (.35 + 1.1 * (1 - math.exp(-4 * u))) * (1 - .22 * j) * max(0, 1 - u / 1.6) ** .5, i * 7 + j, 1.)) for j in range(3)]
    return o
def streaks(im, cam, t, P, col=(1., .97, .86), w=.07):
    """Bullets going by: (start time, from, to), each a short bright line."""
    im = np.ascontiguousarray(im).astype(np.float32)
    for th, a, b in P:
        u = (t - th) / .13
        if not 0 <= u <= 1: continue
        q = cam.proj(np.array([lerp(a, b, max(0, u - .35)), lerp(a, b, min(1, u + .15))]))
        if q[:, 2].min() < 2: continue
        d = q[1, :2] - q[0, :2]; n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6) * w * cam.f / q[1, 2]; cv2.fillPoly(im, [np.round(np.array([q[0, :2], q[1, :2] + n, q[1, :2] + d * .02, q[1, :2] - n]) * 16).astype(np.int32)], col, cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- 2 "foretold an iron snake"
@shot(2)
def s2(t, c):
    D = dur(2); up = ease(t, .10, .75); br, dr = idle(t); fire = V3(4.4, G, 3.0); a = Act(actor("kimnyole"), -3.6, 0, 34); a.torso(br, .3 - .2 * up, 0, (0, 0, 0), (10 - 14 * up, -6, 0), (-2 - 14 * up, 8 + 6 * up, 3)); a.stand(.2, .5)
    a.hand("L", lerp((.25, -.70, .35), (.50, .52, .45), up), (1, -.4, -.4), lerp((-.2, -.7, .6), (.25, .95, .35), up), lerp((1, .2, .1), (.2, .3, -1), up), 16, 7, (12, 4)); h, d = a.grip("R", (.42, -.30, .44), (.04, 1, .05), (1, .25, .1), pole=(1, -.6, -.4)); m = say(start(2) + t)
    fl = .5 + .5 * math.sin(t * 21) * math.sin(t * 8.3); K = Who("kimnyole", a, dict(open=.5 * m, lid=.20, knit=-.2, brow=.05, look=(.35, .55 * up), smile=-.2), t, grade=(1.02 + .05 * fl, .76, .60), cloak=dict(wide=1.1), extra=staff(h, d, 17, .66, True), sk="k2")
    n = 46; g = ease(t, 0, 1.25); pts = []                       # the smoke climbs out of the fire, loops over him and turns into a snake
    path = catmull(np.array([fire + V3(0, 2.5, -1), V3(6.6, 0, -2), V3(4.0, 6.5, -4), V3(9.4, 11.4, -6), V3(6.0, 17.2, -7), V3(1.2, 17.4, -5), V3(-.4, 14.6, -1.5)]), 14); L = len(path)
    for i in range(n):
        u = i / (n - 1) * g; p = path[min(L - 1, int(u * (L - 1)))] + V3(.35 * math.sin(i * .9 + t * 4), .30 * math.cos(i * .7 + t * 3), 0); pts.append((p, .55 + 1.05 * math.sin(math.pi * min(1, .15 + u * .75)) , i, .12 + .30 * (1 - u)))
    hd = path[min(L - 1, int(g * (L - 1)))] + V3(-.3, -.2, .9); eye = ease(t, .80, 1.05); gape = ease(t, .95, 1.25); sz = 1.75 * ease(t, .45, .95)
    def snake(im, cam):
        im = smoke(im, cam, pts, "#5f566e", "#241d30")
        if sz < .05: return im
        q = cam.proj(hd[None])[0]; u = cam.f / q[2] * sz; an = math.radians(-26 + 4 * math.sin(t * 5)); ca, sa = math.cos(an), math.sin(an); im = np.ascontiguousarray(im).astype(np.float32); P = lambda pts_: np.round((q[:2] + np.array([(x * ca - y * sa, x * sa + y * ca) for x, y in pts_]) * [-u, -u]) * 16).astype(np.int32); C_ = lambda h: tuple(float(v) / 255 for v in bgr(h)); INK_ = (.07, .05, .08)
        def part(pp, col, w=5): pp = P(catmull(np.array(pp, float), 6, closed=True)); cv2.fillPoly(im, [pp], C_(col), cv2.LINE_AA, 4); cv2.polylines(im, [pp], True, INK_, w, cv2.LINE_AA, 4)
        g_ = 34 * gape; r_ = lambda x, y: ((x + .55) * math.cos(math.radians(g_)) + y * math.sin(math.radians(g_)) - .55, -(x + .55) * math.sin(math.radians(g_)) + y * math.cos(math.radians(g_)))
        tw = .16 * math.sin(t * 26); cv2.polylines(im, [P(catmull(np.array([(.2, -.32), (1.6, -.55 - .5 * gape), (2.5, -.50 - .5 * gape + tw)]), 8)), P([(2.5, -.50 - .5 * gape + tw), (3.0, -.20 - .5 * gape + tw)]), P([(2.5, -.50 - .5 * gape + tw), (3.05, -.78 - .5 * gape + tw)])], False, C_("#e8501f"), 9, cv2.LINE_AA, 4)
        part([r_(-1.0, -.30), r_(-.2, -.18), r_(.9, -.22), r_(1.62, -.30), r_(1.5, -.55), r_(.5, -.72), r_(-.6, -.75), r_(-1.2, -.55)], "#352c44"); part([(-1.5, -.45), (-1.45, .55), (-.6, .98), (.25, .74), (1.1, .46), (1.85, .16), (1.95, -.16), (1.3, -.24), (.2, -.20), (-.7, -.40)], "#463b58")
        for x in (1.45, 1.05): cv2.fillPoly(im, [P([(x - .10, -.20), (x + .10, -.20), (x + .02, -.62)])], C_("#f3ead6"), cv2.LINE_AA, 4) if gape > .3 else None
        cv2.polylines(im, [P(catmull(np.array([(.95, .56), (.35, .78), (-.35, .72)]), 6))], False, INK_, 9, cv2.LINE_AA, 4); cv2.ellipse(im, (tuple(float(v) for v in P([(.25, .38)])[0] / 16), (float(.50 * u), float(.42 * u)), 0.), C_("#ffd27a") if eye > .5 else C_("#6b5f74"), -1, cv2.LINE_AA)
        if eye > 0: im = lampglow(im, cam, [hd + V3(-.25 * sz, .38 * sz, .5)], .55, 1.0 * eye, "#ffd27a", 3.4); im = np.ascontiguousarray(im).astype(np.float32); cv2.ellipse(im, (tuple(float(v) for v in P([(.25, .38)])[0] / 16), (float(.10 * u), float(.40 * u)), 0.), INK_, -1, cv2.LINE_AA)
        return im
    F_ = Obj(logs(tuple(fire), 5, 3, 2.2), grade=(1.0, .72, .55))
    k = t / D; cam = Cam((2.6 - 1.2 * k, -1.2 + 2.2 * k, 30 - 1.0 * k), (1.1, 2.8 + 3.6 * k, -1), 49, roll=-2 + 2 * k)
    return scene(cam, hills("night", moon=(-.16, .47)), [K, F_], t, 28, .9, light=(fire + V3(0, 3, 0) - V3(-3.6, 0, 0)) * V3(-1, 1.2, -1), shadow=dict(blur=7, dark=.5, col="#0a1026"), pre=snake, post=chain(lambda im, cam: fireat(im, cam, fire + V3(0, .4, .4), t, 5.2, 2.0), lambda im, cam: embers(im, cam, fire + V3(0, 1, 0), t, 44, 3., 15., 6, .05)))
def fireat(im, cam, at, t, h=4.4, w=1.7, seed=0):
    """A drawn fire with its light."""
    im = lampglow(im, cam, [at + V3(0, 1.4, 0)], 6.5, .42, "#ff9a4a", 1.8); q = cam.proj(np.asarray(at, float)[None])[0]; ppu = cam.f / q[2]; f = int(t * 15); im = np.ascontiguousarray(im).astype(np.float32)
    for lay, (col, k) in enumerate((("#e8501f", 1.), ("#ff9a2c", .70), ("#ffe07a", .40))):
        r = np.random.default_rng(seed * 100 + f * 3 + lay); n = 5; P = [(-w * k, .1)]
        for i in range(n): u = -1 + 2 * (i + .5) / n; pk = h * k * (1 - .55 * abs(u) ** 1.5) * r.uniform(.72, 1.18); P += [(u * w * k + r.normal(0, .10), pk), ((u + 1 / n) * w * k, pk * r.uniform(.35, .55))]
        P[-1] = (w * k, .1); P += [(w * .6 * k, -.35), (0, -.5), (-w * .6 * k, -.35)]; A = q[:2] + catmull(np.array(P), 5, closed=True) * [ppu, -ppu]; A = np.round(A * 16).astype(np.int32); cv2.fillPoly(im, [A], tuple(float(v) / 255 for v in bgr(col)), cv2.LINE_AA, 4); lay == 0 and cv2.polylines(im, [A], True, (.06, .05, .08), 4, cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- 4 "And for ten years, the British"
@shot(4)
def s4(t, c):
    TH = [.16, .30, .44, .62, .92, 1.10, 1.24, 1.42]; D = dur(4); it, muz, now = [], [], []
    for i, (l, x, z, kn) in enumerate((("askari2", -5.4, 2.0, 1), ("askari1", -5.6, -5.0, 0), ("askari2", -4.4, -13, 1), ("askari1", -5.2, -20, 0))):
        th = [TH[i], TH[i + 4]]; f, m, d = aim(l, x, z, 78, t, kick(t, th), 1.5, .95 * kn, i, blur=[0, 0, .5, 1.][i]); it.append(f); muz += [(q, m, d) for q in th]; now += [(m + d * .8, 1.15, int(q * 100) + int((t - q) * 30)) for q in shots_at(t, th, .07)]
    k = t / D; cam = Cam(V3(7.6 - 1.8 * k, 1.4, 27 - 2.6 * k) + jitter(t, TH, .10), (.4, 1.2, -9), 47, roll=-2.5 + 3 * k); L = [m for q, m, d in muz if 0 <= t - q < .07]
    return scene(cam, hills("morn", mist=1., seed=33), it + [Tufts([(-1, 7, 2.2, 1), (3, 5, 2.4, 2), (7, 1, 2.6, 3), (9, -8, 2.6, 5), (-9, 8, 2.4, 4)], t)], t, 26, .8, light=SUN, shadow=SH, mid=lambda im, cam: drifting(im, cam, t, "#f6ead2", .85, 0, 14, (-70, -20), 5, 34), post=chain(lambda im, cam: smoke(im, cam, gunsmoke(muz, t, 1.5), "#fbf3e4", "#cdbfb0"), lambda im, cam: lampglow(im, cam, L, 6., .5, "#ffc863", 2.) if L else im, lambda im, cam: muzzle(im, cam, now), lambda im, cam: drifting(im, cam, t, "#f6ead2", .45, 0, 9, (-2, 14), 8, 8, 5)))

# ---------------------------------------------------------------- 5 "couldn't touch the son."
@shot(5)
def s5(t, c):
    D = dur(5); k = ease(t, 0, D); a = Act(actor("koitalel"), .4, 0, 24); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (-1, -6, 0), (4, -14 - 6 * k, 0)); a.stand(.3, .7, 14); h, d = a.grip("R", (.48, -.20, .46), (.02, 1, .02), (1, .25, .1), pole=(1, -.6, -.4)); a.hand("L", (.24, -.84, .06), curl=26)
    K = Who("koitalel", a, dict(lid=.30, knit=.35, look=(-.25, 0), smile=-.1), t, cloak=dict(lift=.26 + .08 * math.sin(t * 5), wind=1.5 + .5 * math.sin(t * 3.4), wide=1.3, sway=2.2), extra=staff(h, d, 18., .64, True), sk="k5")
    B = [(.10, V3(-26, 7, 6), V3(26, 6.2, 2)), (.34, V3(-26, 1, 4), V3(26, 2.4, -3)), (.52, V3(-26, 10.5, 2), V3(26, 9.5, 5)), (.86, V3(-26, 4.2, 7), V3(26, 3.0, 5)), (1.08, V3(-26, 12.5, 1), V3(26, 13.5, 0))]
    clear = 1 - .55 * ease(t, .2, 1.4); cam = Cam((-3.0 + 1.0 * k, -5.0 + .8 * k, 33 - 3.5 * k), (.2, 1.6 + .3 * k, 0), 44, roll=2 - 2 * k); R_ = Rocks([(-8, -5, 3.0, 3), (9.2, -7, 3.8, 7), (6.4, 3.0, 1.2, 9)])
    return scene(cam, hills("morn", mist=1., seed=33), [R_, Tufts([(-6.5, 5, 2.0, 1), (4.6, 6.5, 1.7, 2), (9, 4, 2.2, 3), (-11, 2, 2.0, 5)], t), K], t, 30, .9, light=SUN, shadow=SH, mid=lambda im, cam: drifting(im, cam, t * 2, "#f6ead2", .9 * clear, 0, 16, (-60, -8), 5, 34), pre=lambda im, cam: streaks(im, cam, t, B), post=lambda im, cam: drifting(im, cam, t * 2, "#f6ead2", .7 * clear, 0, 9, (3, 16), 8, 9, 6))

# ---------------------------------------------------------------- 6 "Nandi warriors"
def creep(look, dist, x, z0, yaw, t, ph=0., arm=True, turn=0.):
    a = walk(actor(look), dist, x, z0, yaw, step=6.2, lean=26, head=(6, turn, 0), drop=1.9, arms="L", clench=30, cadence=ph); w = math.sin(2 * math.pi * a.p.ph); h, d = a.grip("R", (.42, -.52 + .03 * w, .30), (.06, .22, 1), (1, .2, 0), pole=(1, .1, -.8)); a.done(); return a, spear(h - d * 7.5, h + d * 8.5)
@shot(6)
def s6(t, c):
    v = 9.; it = []; k = t / dur(6)
    for i, (l, x, z, ph) in enumerate((("nandi1", 4.2, 0, 0.), ("nandi2", 11.0, -5, .35), ("nandi3", -1.6, -9, .7))): a, sp = creep(l, v * t, x, z, -66, t, ph, turn=-8 + 14 * math.sin(t * 3 + i)); it.append(Who(l, a, dict(lid=.16, look=(-.3, 0), knit=.4, smile=-.3), t, back=.25, extra=sp, grade=(.74, .76, .98), sk=f"n6{i}", blur=[0, .3, .8][i]))
    G6 = Tufts([(x, z, 4.6, i) for i, (x, z) in enumerate([(-6, 11), (-2, 13), (3, 12), (7, 10), (-9, 6), (10, 5), (0, 8), (13, 8)])], t, grade=(.5, .62, .92), n=12, blur=.8, part=lambda b, h: .25 * math.sin(t * 4 + b[0]))
    cam = Cam((-1.0 - 3.4 * k, -4.4, 31), (.4 - 3.4 * k, .3, -4), 46, roll=2); return scene(cam, hills("night", moon=(-.12, .20)), it + [G6], t, 30, .9, light=(.4, .8, -.5), shadow=dict(blur=5, dark=.5, col="#060a1c"), mid=lambda im, cam: drifting(im, cam, t, "#5a70a6", .5, 0, 7, (-70, -12)))

# ---------------------------------------------------------------- 7 "struck the railway."
@shot(7)
def s7(t, c):
    th = .56; push = ease(t, .05, th); pop_ = ease(t, th, th + .10); q = spring(t - th, 4, 5); rise = 1.5 * pop_ + .25 * q; piv = V3(3.0, G + 1.7 + .2 * rise, 2.2); hnd = lerp(V3(-3.6, G + 9.6, 1.6), V3(-4.1, G + 6.6, 1.6), push) - V3(0, 1.3 * pop_ + .2 * q, 0); d = nrm(piv - hnd)
    a = Act(actor("nandi2"), -9.0, .6, 74); a.torso(0, 1.7 + 1.0 * push + .6 * pop_, .6 + .5 * push, (12, 0, 0), (22 + 12 * push + 7 * pop_, -10, 0), (9 - 4 * push, -14, -4)); a.foot("L", .4, 2.2, 10).foot("R", .4, -2.6, 24, pitch=22); bar = tube([hnd - d * 2.2, piv + d * 1.6], .24, "iron", "spear", 10)
    a.grip("L", hnd + d * 1.7, d, (.2, 1, -.2), pole=(1, -.1, -.6), world=True); a.grip("R", hnd - d * .7, d, (.2, 1, -.2), pole=(1, -.1, -.8), world=True)
    y0 = G + 1.75; r1 = rail(V3(2.6, y0 + rise * .55, 2.6), V3(34, y0 + rise * 3.2, 2.6)); r0 = rail(V3(-34, y0, 2.6), V3(2.3, y0, 2.6)); r2 = rail(V3(-60, y0, -11.2), V3(60, y0, -11.2)); sl = [box((x, G + 1.25, -4.3), (2.4, 1., 20), "stock_d") for x in np.arange(-29, 34, 7.2)]
    bt = V3(3.6, y0 + 1.4, 3.4) + (V3(1.5, 19, 4) * (t - th) + V3(0, -26, 0) * (t - th) ** 2 if t > th else 0); R = rot(nrm(V3(1, .3, .4)), 900 * max(0, t - th)); bolt = [moved(lathe([(0, 0), (.42, 0), (.42, .30), (.17, .32), (.17, 1.2), (0, 1.2)], "iron_l", n=14), R, bt)]; g = (.70, .72, .95)
    e = dict(knit=.9, teeth=.75, open=.06 + .10 * pop_, smile=-.5, lid=.30, look=(.1, -.5), sweat=.6); N = Who("nandi2", a, e, t, back=-.2, grade=(.76, .76, .98), sk="n7", extra=[], group="r"); cam = Cam(V3(.4 - .8 * t, G + 6.4, 28) + jitter(t, [th], .4), (-2.6, G + 7.0, 0), 45, roll=-3 + 3 * t)
    return scene(cam, hills("night", moon=(.16, .20)), [N, Obj([r0, r1], grade=g, group="r"), Obj([r2] + sl, grade=g, z=60), Obj([bar], grade=(.85, .87, 1.), group="r"), Obj(bolt, grade=(.95, .95, 1.), z=5)], t, 27, .9, light=(.4, .8, -.5), shadow=dict(blur=4, dark=.45, col="#060a1c"), post=chain(lambda im, cam: slashes(im, cam, V3(3.2, y0 + 1.2, 3.4), t - th, 11, 3, .8, 3.8, (.98, .95, .85)), lambda im, cam: chips(im, cam, V3(3.0, G + 1.8, 3.0), t - th, 12, 5, .7, .28)))

# ---------------------------------------------------------------- 8 "They cut its wires"
@shot(8)
def s8(t, c):
    th = .60; wd = ease(t, .10, .42); go = ease(t, .50, th + .04); q = spring(t - th, 3, 4); Y0 = 37.; a = Act(actor("nandi3"), -2.6, -1.0, 58, Y0 - 11.); a.torso(.1 * math.sin(t * 3), 1.2, 0, (0, 0, 0), (8 + 10 * go, -20 * wd + 34 * go, 0), (-20, 10 - 16 * go, 4)); limb(a, "L", (.0, -.45, .42), pitch=20); limb(a, "R", (.2, -.62, .30), pitch=30)
    pc = V3(.9, G + Y0 + 3.6, -.2); a.hand("L", (0, 0, 0), (1, -.4, -.2), (-.6, .3, .8), (.7, .2, .7), (50, 54, 58, 60), 2, (30, 18), w=pc + V3(-.75, 1.9, 1.0)); hp = lerp(lerp((.40, .20, .35), (.50, .70, -.20), wd), (.12, .66, .70), go); d = lerp(lerp((.1, .9, .4), (-.1, .8, -.6), wd), (.1, .35, 1.), go); h, dd = a.grip("R", hp, d, lerp((.8, .2, -.3), (.8, .3, -.5), wd), pole=(1, -.2, -.6)); bl = [tube([h - dd * .8, h + dd * .7], .20, "leather", "spear", 10), loft([h + dd * .7, h + dd * 2.2, h + dd * 4.0, h + dd * 5.2, h + dd * 5.9], [.18, .20, .30, .34, .03], [.05, .05, .05, .05, .02], "iron_l", 12, up=a.F @ X)]
    top = G + Y0 + 9.4; P = pole(.9, -.2, Y0 + 13); w1 = V3(4.2, top + .9, -.2); far = V3(120, top - 6, -46); near = V3(-60, top + 6, 40)
    if t < th: ws = [wire(w1, far, 7, 21, .11), wire(w1, near, 5, 21, .11)]
    else: u = t - th; cu = [w1 + V3(5 + i * 1.6, -(i * .9) * min(1, u * 5) + 1.6 * math.sin(i * .9 + u * 24) * math.exp(-u * 2) * (i / 8), 1.8 * math.cos(i * .8 + u * 20) * math.exp(-u * 2) * (i / 8)) * V3(1 - .25 * min(1, u * 4) * (i / 14), 1, 1) for i in range(15)]; ws = [tube(cu, .11, "gun_d", "spear", 6), wire(w1, near, 5, 21, .11)]
    e = dict(knit=.8, teeth=.6 * go, smile=-.4, lid=.24, look=(.3, .35)); N = Who("nandi3", a, e, t, back=.35, swing=.4 * q, extra=bl, grade=(.76, .76, .98), sk="n8", group="p"); k = t / dur(8); cam = Cam(V3(-4 + 1.6 * k, G + Y0 + 1.6, 21) + jitter(t, [th], .3), (.8, G + Y0 + 8.7, -1), 45, roll=5 - 3 * k)
    return scene(cam, hills("night", moon=(-.10, .13), hill=.8), [N, Obj(P, grade=(.62, .66, .92), group="p"), Obj(ws, at=w1, grade=(.62, .66, .92))], t, 24, .8, post=lambda im, cam: slashes(im, cam, w1 + V3(1.2, 0, .3), t - th, 11, 2, .7, 3.4, (.98, .95, .85)))
def limb(a, S, to, pole=(.15, .3, 1.), pitch=0., yaw=10., w=None):
    """A leg by where the ankle goes: (out, up, forward) from the hip, in leg lengths."""
    sx = 1 if S == "L" else -1; h = a.sh["upperleg01." + S]; F = a.F; t = np.asarray(w, float) if w is not None else h + F @ (np.asarray(to, float) * [sx, 1, 1]) * (a.Lt + a.Ls); a.p.leg(S, t, F @ (np.asarray(pole, float) * [sx, 1, 1]), F @ euler(pitch, sx * yaw, 0)); return a

# ---------------------------------------------------------------- 9 "and carried off its iron."
@shot(9)
def s9(t, c):
    v = 25.; k = t / dur(9); x = -8 + v * t; it = []; sh = []; S_ = 12.
    for i, (l, dx, ph) in enumerate((("nandi1", S_ / 2, 0.), ("nandi2", -S_ / 2, .42))):
        a = run(actor(l), 0., x + dx, 0, 84, step=11, lean=13, arms="R", head=(-4, 0, 0), phase=(v * t) / 22. + ph, bounce=.7); p = a.shoulder("L") + V3(0, 1.45, -.10); sh.append(p); a.hand("L", (0, 0, 0), (1, -.3, .5), a.F.T @ V3(.3, .5, .8), (.2, 1, .1), (44, 48, 52, 56), 2, (24, 14), w=p + V3(1.3, .15, -.9)); a.done(); it.append(Who(l, a, dict(knit=.5, lid=.26, smile=-.3, look=(.1, 0), sweat=.5), t, back=.9, swing=.2, grade=(.72, .74, .96), sk=f"n9{i}", sway=(0, -.5)))
    yb = (sh[0][1] + sh[1][1]) / 2; dy = (sh[0][1] - sh[1][1]) * .5; R_ = rail(V3(x - 15.5, yb - dy * 2.2, sh[0][2]), V3(x + 15.5, yb + dy * 2.2, sh[0][2])); cam = Cam((x + 5.0 - 3 * k, -3.2, 34), (x + 1.6, .4, 0), 54, roll=-6); pf = [(x - 4 - 5 * i, 1, i * .10 + .04, i) for i in range(8)]
    gr = Tufts([(q * 5.5 - 20, 9 + 3 * math.sin(q * 2.1), 3.0, q) for q in range(14)], t, blur=2.2, grade=(.5, .6, .9))
    return scene(cam, hills("night", moon=(-.10, .24)), it + [Obj([R_], grade=(.72, .74, .96)), gr], t, 30, .9, light=(.4, .8, -.5), shadow=dict(blur=5, dark=.5, col="#060a1c"), pre=lambda im, cam: dust(im, cam, pf, "#7f8fc0"))

# ---------------------------------------------------------------- 11 "the Nandi resistance could not be broken."
@shot(11)
def s11(t, c):
    D = dur(11); k = ease(t, 0, D); it = []
    for i, (l, x, z, y) in enumerate((("nandi2", 0, 0, 0), ("nandi1", -6.6, -4.6, 10), ("nandi3", 6.6, -4.6, -10), ("nandi3", -12.8, -9.6, 16), ("nandi2", 13., -9.6, -16), ("nandi1", 3.4, -12., -4), ("nandi1", -3.4, -12.5, 4))):
        u = ease(t, 1.72 + .025 * i, 2.10 + .025 * i); st = .5 - .5 * math.cos(2 * math.pi * (t * 1.7 - .04 * i)); a = Act(actor(l), x, z, y); a.torso(0, .35 + .35 * st, .3, (0, 0, 0), (5 + 3 * st, -8, 0), (-2, 6, 0)); a.foot("L", .3, .8, 12).foot("R", .3, -.8, 18); hs = a.shoulder("L") + a.L2W("L", (.05, -.46 - .05 * st, .66)) * a.La; a.grip("L", hs, (0, 1, .08), (.1, .1, 1), pole=(1, -.4, -.6), world=True); h, d = a.grip("R", V3(.44, -.10 - .06 * st, .34) * (1 - u) ** 2 + V3(.60, .30, .80) * 2 * u * (1 - u) + V3(.50, .62, .22) * u * u, lerp((.02, 1, .06), (-.02, .95, .30), u), lerp((1, .3, -.1), (.6, .2, -1), u), pole=(1, -.3, -.6)); fw = nrm(a.F @ V3(.08, .06, 1))
        it.append(Who(l, a, dict(knit=.7, lid=.24, smile=-.35, open=.55 * u * (.7 + .3 * math.sin(t * 20 + i)), teeth=.4 * u, brow=-.01), t, back=.1, extra=spear(h - d * 8, h + d * 10) + [shield(hs + fw * .85 + V3(0, .3, 0), fw, V3(0, 1, .04), "warrior", 9.2, 2.35)], sk=f"n11{i}", blur=.0 if i < 3 else .6))
    cam = Cam(V3(-3.5 + 3.2 * k, -4.6 + 1.0 * k, 36 - 9 * k) + jitter(t, [2.0], .2), (0, 1.8 + 1.0 * k, -3), 48, roll=2 - 2 * k); pf = [(x + 1.5 * math.sin(i * 3), 3 - 4 * (i % 3), (t * 1.7 + .1 * i) % 1 * .7, i) for i, x in enumerate((-9, -4, 1, 5, 10))]
    return scene(cam, hills("day"), it, t, 34, .8, light=SUN, shadow=SH, mid=lambda im, cam: drifting(im, cam, t, DAY["mist"], .5, 0, 7, (-90, -24)), post=lambda im, cam: dust(im, cam, pf, "#d8c79a"))

# ---------------------------------------------------------------- 12 "Bullets couldn't stop him."
@shot(12)
def s12(t, c):
    D = dur(12); k = ease(t, 0, D); lk = ease(t, .55, .95); a = Act(actor("koitalel"), 0, 0, -26); br, dr = idle(t); a.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), (2, -16 + 38 * lk, 0)); a.stand(.3, .6); h, d = a.grip("R", (.46, -.16, .48), (.02, 1, .02), (1, .25, .1), pole=(1, -.6, -.4)); a.hand("L", (.24, -.84, .06), curl=26)
    HT = [(.10, V3(7.0, 5.0, -1.0)), (.36, V3(-7.6, 2.8, 0)), (.72, V3(6.2, 7.2, -1)), (.98, V3(-6.6, 5.4, .5))]; B = [(.16, V3(-24, 11.5, -4), V3(24, 10.6, -5)), (.50, V3(24, 7.6, -5), V3(-24, 8.6, -3)), (.88, V3(-24, 13.4, -3), V3(24, 12.2, -2))]; R_ = Rocks([(8.2, -5.0, 9.5, 3), (-10.0, -6.5, 8.6, 7)])
    K = Who("koitalel", a, dict(lid=.33 - .06 * lk, knit=.35, look=(-.5 + .5 * lk, 0), smile=-.05, smirk=.12 * lk), t, cloak=dict(lift=.12, wind=.8 + .3 * math.sin(t * 3), wide=1.2, sway=1.6), extra=staff(h, d, 18., .64, True), sk="k12"); cam = Cam(V3(-1.6 + 1.4 * k, 5.6, 20.5 - 4.2 * k) + jitter(t, [q for q, _ in HT], .12), (-.1, 5.3 + .5 * k, 0), 40, roll=-2 + 2 * k)
    post = [lambda im, cam, q=q, p=p: slashes(im, cam, p, t - q, 9, int(q * 90), .4, 1.9) for q, p in HT] + [lambda im, cam, q=q, p=p: chips(im, cam, p, t - q, 10, int(q * 70), .55, .22) for q, p in HT]
    return scene(cam, hills("morn"), [R_, K], t, 20, 1., light=SUN, shadow=SH, pre=lambda im, cam: streaks(im, cam, t, B), post=chain(*post))

# ---------------------------------------------------------------- 13 "So a British captain tried something deadlier:"
LAMP = V3(5.4, G + 10.6, 3.4)
def tent(): return once("tent", lambda: Tent(tuple(LAMP), zb=20, w=26, wall=13, top=31))
def seated(t, lean=12., head=(16, 0, 0), sway=0.): a = Act(actor("captain"), 0, -2.6, 0); br, dr = idle(t); a.torso(br + sway, 4.3, 0, (0, 0, 0), (lean, 0, 0), head); limb(a, "L", (.15, -.30, .55)); limb(a, "R", (.15, -.30, .55)); return a
@shot(13)
def s13(t, c):
    D = dur(13); up = ease(t, 1.45, 1.85); k = t / D; w = (1 - up) * (t < 1.5); a = seated(t, 15 - 5 * up, (20 - 24 * up, -8 + 6 * up, 0)); pw = V3(-2.0 + .9 * min(t, 1.4) + .14 * math.sin(t * 27) * w, G + 9.55 + .10 * abs(math.sin(t * 31)) * w, 2.8 + .10 * math.sin(t * 19) * w)
    a.hand("R", (0, 0, 0), (1, -.4, -.5), (-.25, -.45, .9), (.55, .8, .2), (38, 44, 52, 58), 1, (30, 16), w=pw); a.hand("L", (0, 0, 0), (1, -.4, -.4), (-.7, -.15, .7), (.1, 1, .1), 10, 5, (8, 2), w=V3(3.0, G + 9.1, 2.0)); a.done(); tip = pw + V3(.75, -.85, 1.75); pen = tube([tip, lerp(tip, pw + V3(-.5, 2.2, .9), .25), pw + V3(-.55, 2.3, .8)], [.02, .09, .06], "gun_d", "spear", 7)
    e = dict(lid=.55 - .22 * up, look=(-.1 * (1 - up), -.7 * (1 - up)), knit=.35, brow=-.01, smirk=.45 * up, smile=.05, squint=(.10 * up, .10 * up)); g = (1.0, .84, .66); L = (LAMP - V3(0, G + 14, 0)); C = Who("captain", a, e, t, hat=False, grade=g, sk="n13", sdir=nrm(V3(.8, .25, .5)), group="d")
    hp = helmetat(V3(-6.2, G + 9.0, 2.2), 28); it = [C, Obj(campdesk(), grade=g, group="d", sdir=V3(.6, 1, .3)), Obj([letter(V3(-.3, G + 8.50, 3.6), (0, 1, .05), (0, 0, -1), 4.2, 4.4, .02, seal=False)], grade=(1., .9, .74), group="d", shade=.6), Obj([pen], group="d", grade=g), Obj(lantern(LAMP - V3(0, 2.0, 0), .95), group="d"), Obj(hp, grade=g, group="d", sdir=V3(.6, 1, .3))]
    cam = Cam((2.6 - 2.2 * k, G + 15.2 - .8 * k, 26 - 4.6 * k), (.2, G + 12.4, 0), 41, roll=1.5 - 2 * k); return scene(cam, tent(), it, t, 24, 1., post=lambda im, cam: lampglow(im, cam, [LAMP + V3(0, .1, 0)], 3.4, .75 + .05 * math.sin(t * 17), "#ffc56a", 3.))
def helmetat(at, yaw=0.):
    """The captain's helmet, put down on something."""
    p = actor("captain").D["b"]; q = mh.Pose(p); q.solve(); ms = helmet(q); lo = min(m.V[:, 1].min() for m in ms); c = np.mean([m.V.mean(0) for m in ms], 0)
    for m in ms: m.V = (m.V - [c[0], lo, c[2]]) @ rot(Y, yaw).T + at
    return ms

# ---------------------------------------------------------------- 14 "a fake truce."
@shot(14)
def s14(t, c):
    s = ease(t, .10, .78); k = t / dur(14); a = seated(t, 26, (20, 0, 0)); yb = G + 8.4; lc = lerp(V3(5.6, yb + 1.0, 3.6), V3(-.2, yb + 1.0, 3.0), s); a.hand("R", (0, 0, 0), (1, -.2, -.6), (.35, -.35, 1.), (.0, 1, .15), 16, 3, (14, 6), w=V3(-6.6, yb + .9, -.6)); a.hand("L", (0, 0, 0), (1, .1, -.5), (-.55, -.18, .9), (.05, 1, .15), (8, 9, 10, 12), 6, (4, 0), w=lc + V3(2.5, .85, -2.7)); g = (1.0, .84, .66)
    gun = revolver(V3(1.2, yb + .20, 2.9), (-1, 0, .30), up=V3(-.30, .05, -1), k=1.45); it = [Who("captain", a, {}, t, hat=False, grade=g, sk="n14", group="d", sdir=nrm(V3(.8, .8, .2))), Obj(campdesk(2.4, 8.4, 30, 14), grade=g, group="d", shade=.0), Obj(gun, group="d", grade=(1.02, .92, .82), sdir=V3(.8, 1, .1)), Obj([letter(lc, (0, 1, .0), nrm(V3(-.12 - .25 * (1 - s), 0, -1)), 5.6, 6.6, .10)], group="d", grade=(1., .92, .78), sdir=V3(.8, 1, .1), shade=.7)]
    cam = Cam((-.6 + .5 * k, yb + 15.6 - 1.4 * k, 12.2), (-.2, yb, 1.2), 42, roll=-7 + 5 * k); return scene(cam, tent(), it, t, 16, 1., post=lambda im, cam: lampglow(im, cam, [V3(9.5, yb + 1, -1)], 9., .40, "#ffc56a", 1.6))

# ---------------------------------------------------------------- the walk out
def striding(look, dist, x, z0, yaw, t, ph=0., head=(0, 0, 0), stick=False, step=None, club_=False):
    a = walk(actor(look), dist, x, z0, yaw, step=step, head=head, cadence=ph, arms="L" if stick or club_ else True, clench=34, lean=-2); ex = []
    if stick:
        w = math.sin(2 * math.pi * (a.p.ph + .5 + .48)); h, d = a.grip("R", (.44, -.20 + .02 * w, .42 + .10 * w), (.02, 1, .10 - .16 * w), (1, .25, .1), pole=(1, -.6, -.4)); ex = staff(h, d, 18., .62, False)
    a.done(); return a, ex
PARTY = (("koitalel", 0, 0, 0., True), ("elder_b", -5.2, -6.5, .4, False), ("elder_a", 5.6, -7.5, .7, False), ("nandi1", -1.4, -13.5, .2, False), ("nandi2", 8.6, -15, .55, False))
def party(t, v, x0, z0, yaw, ex=None, **k):
    F = rot(Y, yaw); it = []
    for i, (l, x, z, ph, st) in enumerate(PARTY):
        p = F @ V3(x, 0, z); a, e = striding(l, v * t, x0 + p[0], z0 + p[2], yaw, t, ph, stick=st); it.append(Who(l, a, dict(dict(lid=.28, knit=.1), **((ex or {}).get(l, {}))), t, extra=e, sk=f"pt{i}{yaw}", cloak=dict(lift=.10, wind=.3 * math.sin(t * 3)) if st else None, back=.15, **k))
    return it
def birds(im, cam, t, n=7, seed=2, at=(0, 60, -400), col=(.16, .20, .24)):
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n): u = r.random(4); p = np.asarray(at, float) + V3((u[0] - .5) * 130 + 26 * t, (u[1] - .5) * 46 + 3 * math.sin(t + i), 60 * u[2]); q = cam.proj(p[None])[0]; s = 7. * (.7 + .6 * u[3]) * cam.f / q[2]; f = .55 * math.sin(t * 11 + i * 2); P = catmull(np.array([(-1, -f), (-.45, -.32 - .3 * f), (0, 0), (.45, -.32 - .3 * f), (1, -f)]), 5) * s + q[:2]; cv2.polylines(im, [np.round(P * 16).astype(np.int32)], False, col, 5, cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- 15 "October 1905."
@shot(15)
def s15(t, c):
    k = ease(t, 0, dur(15)) * .6 + .4 * t / dur(15); it = party(t, 9., -10, -34, 52, grade=(1.0, .95, .88)); cam = Cam((9 - 3 * k, 17 - 12.5 * k, 34 - 3 * k), (3.0 - 2 * k, 11.5 - 9.5 * k, -46), 46, roll=-1.5 + 1.5 * k); R_ = Rocks([(16.5, -8, 6.0, 3), (-14, -2, 4.2, 7), (22, -46, 8, 5), (-38, -62, 9, 8)])
    G_s = Tufts([(-10, 9, 2.4, 1), (-6, 12, 2.2, 2), (12, 6, 2.6, 3), (16, 2, 2.4, 4), (3, 13, 2.0, 5), (-16, 4, 2.6, 6)], t)
    return scene(cam, hills("morn", sun_az=(.10, .165), woods=40), [R_, G_s] + it, t, 60, .6, light=(-.25, .42, -.8), shadow=dict(blur=4, dark=.42, col="#2a3038"), mid=lambda im, cam: drifting(im, cam, t, "#ffe9c8", .6, 0, 9, (-170, -58), 3, 34, 4), post=lambda im, cam: birds(im, cam, t))

# ---------------------------------------------------------------- 16 "Koitalel walks out to meet him,"
@shot(16)
def s16(t, c):
    v = 11.; it = party(t, v, 0, -10, 0, dict(koitalel=dict(lid=.27, knit=.12, smile=.05, look=(.08, .05)), elder_a=dict(knit=-.6, look=(-.4, 0), brow=.03), elder_b=dict(knit=.4))); z = -10 + v * t; k = t / dur(16)
    for f in it[1:]: f.blur = .5
    cam = Cam((-3.4 + 1.4 * k, -2.0 + .8 * k, z + 27.5 - 2.5 * k), (.2, 2.6, z), 44, roll=-1.5 + 1.5 * k); gr = Tufts([(x, zz, 2.2, i) for i, (x, zz) in enumerate([(-9, 8), (9, 6), (-11, 0), (12, 14), (-7, 16), (8, 18), (-13, -12), (14, -8)])], t)
    return scene(cam, hills("morn", sun_az=(-.62, .22)), [gr] + it, t, 27, .9, light=(-.6, .7, .35), shadow=SH, mid=lambda im, cam: drifting(im, cam, t, "#ffe9c8", .5, 0, 7, (-150, -50), 3, 30, 4))

# ---------------------------------------------------------------- 17 "trusting the truce."
@shot(17)
def s17(t, c):
    k = t / dur(17); tr = ease(t, .15, .5) * (1 - ease(t, .95, 1.3)); hd = ease(t, 0, .28); br, dr = idle(t); a = Act(actor("koitalel"), 1.8, 0, -8); a.torso(br, dr, 0, (0, 0, 0), (0, -6 * tr, 0), (2 + 7 * bump(t, .85, .12), -34 * tr, 0)); a.stand(.25, .4); h, d = a.grip("L", (.44, -.24, .46), (.02, 1, .02), (1, .25, .1), pole=(1, -.6, -.4)); a.hand("R", (.20, -.66, .36), (1, -.4, -.5), (-.1, -.55, .9), (1, .3, .1), 24, 3); a.done()
    el = Act(actor("elder_a"), -5.0, -.6, 44); el.torso(-br, .2, .5 * hd, (0, 0, 0), (10 * hd, -8, 0), (-6, 12, -5)); el.stand(.2, .6); fo = lerp(a.p.P["lowerarm01.R"], a.p.P["wrist.R"], .55); el.hand("L", (0, 0, 0), (1, -.4, -.2), el.F.T @ nrm(V3(.9, -.15, .25)), (.1, .8, .5), (34, 38, 42, 46), 4, (20, 10), w=lerp(fo + V3(-2.6, -2.2, 1.6), fo + V3(-1.35, .42, .55), hd)); el.fist("R", (.05, -.52, .46), (1, -.4, -.3), (-.4, .2, .9), (.6, .5, .4))
    K = Who("koitalel", a, dict(lid=.30, look=(-.5 * tr, -.10 * tr), smile=.22 * ease(t, .5, .8), knit=-.05, squint=(.06, .06)), t, extra=staff(h, d, 18., .64, True), cloak=dict(wind=.3 * math.sin(t * 2)), sk="n17k", group="t"); E_ = Who("elder_a", el, dict(knit=-1., brow=.07, lid=.16, look=(.45, .15), smile=-.6, open=.10 * abs(math.sin(t * 9)) * (t < .9), sweat=.5), t, sk="n17e", group="t")
    cam = Cam((-3.2 + 1.2 * k, 5.4, 24 - 2.6 * k), (-.8 + .5 * k, 4.7, 0), 41, roll=1.5 - k); return scene(cam, hills("morn", sun_az=(-.62, .22)), [K, E_], t, 24, 1., light=(-.6, .7, .35), shadow=SH)

# ---------------------------------------------------------------- 18 "He reaches out"
@shot(18)
def s18(t, c):
    k = t / dur(18); go = ease(t, .06, .62); br, dr = idle(t); a = Act(actor("koitalel"), 2.6, -6 + .9 * go, -16); a.torso(br, .1, .7 * go, (0, 0, 0), (5 * go, 12 * go, 0), (-1, -6, 0)); a.stand(.2, .5); h, d = a.grip("L", (.50, -.24, .30), (.03, 1, .02), (1, .25, .1), pole=(1, -.6, -.4))
    a.hand("R", lerp((.24, -.80, .12), (.30, -.26, .70), go), (1, -.5, -.3), lerp((0, -1, .3), (-.1, .16, 1), go), (1, .1, .1), lerp((28, 32, 34, 36), (9, 10, 12, 14), go), 5, (4, 0)); a.done()
    c_ = Act(actor("captain"), -7.2, 6.2, 158); c_.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (2, 8, 0)); c_.stand(.2, .5); c_.hand("R", (.24, -.80, .10)); c_.fist("L", (-.16, -.72, -.36), (1, .2, -.8), (-.8, -.4, .1), (.1, .2, -1)); it = [Who("koitalel", a, dict(lid=.29, smile=.28, look=(-.18, .02), knit=-.1, squint=(.08, .08)), t, extra=staff(h, d, 18., .63, True), sk="n18k", cloak=dict(wind=.3 * math.sin(t * 2))), Who("captain", c_, {}, t, sk="n18c", blur=.8)]
    for l, x, z, y in (("elder_b", -4.6, -17, 6), ("elder_a", 9.4, -17.5, -14), ("nandi1", 3.0, -22, 0)): q = Act(actor(l), x, z, y); q.torso(br).stand(.15, .3).hand("L", (.24, -.84, .08)).hand("R", (.24, -.84, .08)); it.append(Who(l, q, dict(lid=.3, knit=-.5), t, blur=.8, sk=f"n18{l}"))
    cam = Cam((-6.6 + 1.0 * k, 6.2, 21 - 1.6 * k), (.2, 3.7, -6), 42, roll=1 - k); return scene(cam, hills("morn", sun_az=(-.62, .22)), it, t, 27, .9, light=(-.6, .7, .35), shadow=SH)

# ---------------------------------------------------------------- 19 "to shake hands."
def shake_pose(t, cl, grip_=1., x=5.4, jolt=0., pump=0.):
    y = 2.6 + pump; m = V3(0, y, 0); a = Act(actor("captain"), -x, .4, 86); a.torso(0, .15, .5, (0, 0, 0), (4, 16, 0), (2, -8, 0)); a.stand(.15, .5); b = Act(actor("koitalel"), x, -.4, -86); b.torso(0, .1, .5 - 1.2 * jolt, (-6 * jolt, 0, 0), (3 - 20 * jolt, 14, 0), (0 - 16 * jolt, -8, 0)); b.stand(.2, .5)
    for q, s, f, cu in ((a, -1, (.0, .06, 1), np.array([40, 45, 51, 56]) * grip_ * cl), (b, 1, (.0, -.10 - .22 * cl, 1), np.array([12, 15, 19, 23]) * grip_ * cl)): c0 = q.shoulder("R") + q.L2W("R", (.06, -.52, .62)) * q.La; q.hand("R", (0, 0, 0), (.9, -.7, -.2), f, (1, .12, .0), tuple(np.array([8, 9, 11, 14]) * (1 if s < 0 else .4) + cu), 2, (4 + 16 * cl, 10 * cl), w=lerp(c0, m + V3(s * 1.02, .22 * (s > 0), -s * .60), cl))
    return a, b
@shot(19)
def s19(t, c):
    cl = ease(t, 0, .34); g_ = ease(t, .32, .46); pm = .55 * math.sin((t - .42) * 15) * math.exp(-(t - .42) * 5) if t > .42 else 0; a, b = shake_pose(t, cl, g_, pump=pm); a.hand("L", (.05, -.60, -.44), (1, .2, -.6), (-.7, -.5, -.1), (0, .2, -1), 40); b.hand("L", (.26, -.82, .08)); k = t / dur(19)
    cam = Cam((.5 - .5 * k, 4.4 - .6 * k, 14.6 - 3.4 * k), (0, 2.5 + pm * .3, 0), 36, roll=2 - 2 * k); return scene(cam, hills("morn", sun_az=(.42, .24)), [Who("captain", a, {}, t, sk="n19c", group="h"), Who("koitalel", b, {}, t, sk="n19k", group="h")], t, 13, 1.2, light=(.3, .8, .4), shadow=SH)

# ---------------------------------------------------------------- 20 "The captain"
@shot(20)
def s20(t, c):
    k = ease(t, 0, dur(20)); a = Act(actor("captain"), 0, 0, 0); a.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (-1 + 2 * k, 0, 0)); a.stand(); a.hand("L", (.25, -.85, .1)).hand("R", (.25, -.85, .1)); a.done(); hd = a.p.at("head", (0, .50, .9)); r = ease(t, .25, dur(20))
    C = Who("captain", a, dict(lid=.34 + .14 * k, squint=(.20 * k, .20 * k), knit=.30 + .5 * k, brow=-.015, look=(0, 0), smile=-.12), t, sk="n20", tip=(-3, 0, 0), grade=lerp((1, .95, .9), (1.02, .62, .55), r)); cam = Cam(hd + V3(.12, -.55, 7.6 - 1.5 * k), hd + V3(0, .02, 0), 29, roll=-1.5 - 1.5 * k)
    return scene(cam, hills("morn"), [C], t, 8, 1.3, post=lambda im, cam: im * (1 - .5 * r * V3(.55, .55, .0).astype(np.float32)))

# ---------------------------------------------------------------- 21 "shoots him at point-blank range."
def redsky(cam, t, f):
    """Nothing but colour: white for an instant, then red."""
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a, b = (np.array(bgr(q), np.float32) / 255 for q in ("#7a0f16", "#e8432c")); im = np.broadcast_to(a * (1 - yy) + b * yy, (H, W, 3)).copy(); ph = cam.proj(np.array([[0, GROUND, -14.]]))[0][1]; n = dabs(5); y0 = int(np.clip(ph, 0, H)); im[y0:] = np.array(bgr("#2a070c"), np.float32) / 255
    im[:y0] += ((cv2.resize(n, (W, H))[:y0, :, None]) - .5) * .05; return np.clip(im * (1 - f) + np.array([.93, .97, 1.], np.float32) * f, 0, 1)
@shot(21)
def s21(t, c):
    th = .035; u = max(0, t - th); f = 1. if t < .10 else max(0, 1 - (t - .10) / .16); j = 1 - math.exp(-3.2 * u); s = ease(u, .1, 1.9); x = 5.4; a = Act(actor("captain"), -x, .4, 86); a.torso(0, .2, .2, (0, 0, 0), (0, 4, 0), (4, 0, 0)); a.stand(.3, .8); b = Act(actor("koitalel"), x + .6 * j, -.4, -86); b.torso(0, .4 * j + 2.6 * s, -1.6 * j - 1.8 * s, (-7 * j - 8 * s, 0, 0), (-16 * j - 8 * s, 6 * s, 0), (-20 * j - 6 * s, 0, 0)); b.foot("L", .2, .8, 10).foot("R", .3, -.8 - 1.2 * s, 20)
    kb = math.exp(-u * 7) * (t > th); h, d = a.grip("L", (-.10, -.44 + .05 * kb, .72), (0, 1, .1), (.9, 0, -.1), pole=(1, -.4, -.4)); gd = nrm(V3(1, .02 + .22 * kb, -.12)); gun = revolver(h, gd, k=1.25); mz = h + gd * 3.3 + V3(0, .85, 0); a.hand("R", (.12, -.62, .44), (1, -.4, -.3), (0, -.4, 1), (1, .1, 0), 24)
    b.hand("R", lerp((.02, -.46, .66), (.44, -.02, .52), j) + V3(.10, .06, 0) * s, (1, -.4, -.3), lerp((0, 0, 1), (.4, .55, .5), j), (1, .1, -.3), 16, 8, (4, 0)); b.hand("L", lerp((.44, -.24, .40), (.62, .16, .10), j) + V3(.08, .10, 0) * s, (1, -.2, -.4), lerp((0, 0, 1), (.7, .6, .1), j), (.1, .2, -1), 14, 9, (4, 0)); b.done()
    sd = nrm(V3(.30 + .75 * s + .1 * j, 1, .1)); sb = V3(x + 3.2 + 1.8 * j + 1.2 * s, G + .4 - .2 * s, 1.8); st = staff(sb + sd * 11.3, sd, 18., .62); blk = lambda c_: np.zeros_like(c_) + [16, 6, 14]; k = t / dur(21)
    it = [Who("captain", a, {}, t, tone=blk, sk="n21c", extra=gun, group="h", shade=0), Who("koitalel", b, {}, t, tone=blk, sk="n21k", group="h", cloak=dict(lift=.30 * j + .1 * s, wide=1.3, sway=1.5), shade=0), Obj(st, tone=blk, shade=0), Tufts([(q * 2.6 - 20, 4 + math.sin(q * 2.), 1.9, q) for q in range(16)], t, cols=("ink", "ink"))]
    for q in it[:2]: q.shadow = False
    pts = [(mz + gd * .9, 1.7 * (1 - .5 * u / .13), 3 + int(t * 30))] if 0 <= t - th < .13 else []; cam = Cam(V3(.8 + .9 * k, .2, 36 - 4 * k) + jitter(t, [th], .9), (1.6 + 1.1 * k, 1.6, 0), 46, roll=4 - 7 * k)
    return dict(cam=cam, bg=lambda cam: redsky(cam, t, f), items=it, post=lambda im, cam: muzzle(im, cam, pts))

# ---------------------------------------------------------------- 22 "Then hidden rifles"
class Rising(Who):
    """Someone coming up out of the grass: nothing shows below the ground."""
    def prep(s, skirts):
        super().prep(skirts); o = []
        for m in s.ms: q = copy.copy(m); q.T0 = getattr(m, "T0", m.T); q.T = np.where((m.V[m.T][:, :, 1].min(1) > GROUND - .05)[:, None], m.T, 0); o.append(q)
        s.ms = o; s.sm = [q for q in o]; return s
LINE = (("askari1", -4.6, 0., 62, .02), ("askari2", -1.0, -7.5, 60, .10), ("askari1", 2.9, -15., 61, .18), ("askari2", 7.0, -22.5, 60, .26), ("askari2", -9.6, 5.5, 63, .14), ("askari1", 11.4, -30., 60, .34))
def cover(t, part):
    """The tall grass the riflemen hide in: a thick row in front of each man, parting where he comes through."""
    o = [Tufts([(x + q * .8 + .2 * math.sin(q * 5. + i), z + 4.2 + .5 * math.sin(q * 3. + i), 7.0, i * 40 + q + 60) for q in range(-5, 9)], t, n=7, blur=.7 if i in (4, 5) else 0, part=lambda b, h, x=x, i=i: .45 * part(i) * bump(b[0], x + 1.2, 3.2) * math.copysign(1, b[0] - x - 1.2)) for i, (_, x, z, _, _) in enumerate(LINE)]
    return o + [Tufts([(q * 1.5 + .4 * math.sin(q * 5.), 9.5 + .6 * math.sin(q * 3.), 4.4, q + 400) for q in range(-6, 7)], t, n=8, blur=.6)]
@shot(22)
def s22(t, c):
    it = []; muz = []
    for i, (l, x, z, y, d0) in enumerate(LINE):
        up = pop(t, .02 + d0, .40 + d0); f, m, d = aim(l, x, z, y, t, 0, -1.5, .95, i, lift=-13.5 * (1 - up), blur=.7 if i > 3 else 0); f.__class__ = Rising; it.append(f); f.blur = .7 if i in (4, 5) else 0
    G2 = cover(t, lambda i: ease(t, LINE[i][4], .3 + LINE[i][4]) - .6 * ease(t, .3 + LINE[i][4], .7 + LINE[i][4]))
    k = t / dur(22); cam = Cam((-1.6 + 1.4 * k, -3.4 + 1.4 * k, 27.5 - 2 * k), (-.5, -.8 + 1.0 * k, 0), 45, roll=3 - 2 * k); return scene(cam, hills("morn", mist=1., sun_az=(-.2, .20)), it + G2, t, 24, .9, light=(-.3, .7, -.6), shadow=SH)

# ---------------------------------------------------------------- 23 "open fire."
@shot(23)
def s23(t, c):
    TH = (.13, .21, .30, .27, .04, .38, .68, .74, .83, .79, .54, .92); it, muz, now = [], [], []
    for i, (l, x, z, y, _) in enumerate(LINE):
        th = [TH[i], TH[i + 6]]; f, m, d = aim(l, x, z, y, t, kick(t, th), -1.5, .95, i, blur=.7 if i > 3 else 0); it.append(f)
        muz += [(q, m, d) for q in th]; now += [(m + d * .9, 1.35, int(q * 100) + int((t - q) * 30)) for q in shots_at(t, th, .08)]
    G2 = cover(t, lambda i: .4 + .3 * kick(t, [TH[i], TH[i + 6]])); L = [m for q, m, d in muz if 0 <= t - q < .08]; k = t / dur(23); fog = ease(t, .55, dur(23))
    cam = Cam(V3(2.6 - .6 * k, -1.2, 29.5 - 1.5 * k) + jitter(t, TH, .28), (1.3, .6, 0), 45, roll=-2)
    def veil(im, cam): r = np.random.default_rng(3); C = sorted([(r.uniform(-7, 11), r.uniform(-7, 9), r.uniform(-2, 5), r.random()) for _ in range(28)], key=lambda c: -c[0]); P = [(V3(c[0], c[1], 8 + c[2]), (1.6 + 3.6 * c[3]) * ease(fog, .55 * i / 28, .55 * i / 28 + .45), i, 1.) for i, c in enumerate(C)]; return smoke(im, cam, P, "#efe6d8", "#b9aca2", alpha=1.)
    return scene(cam, hills("morn", mist=1., sun_az=(-.2, .20)), it + G2, t, 24, .9, light=(-.3, .7, -.6), shadow=SH, post=chain(lambda im, cam: smoke(im, cam, gunsmoke(muz, t, 1.7), "#fbf3e4", "#cdbfb0"), lambda im, cam: lampglow(im, cam, L, 6., .5, "#ffc863", 2.) if L else im, lambda im, cam: muzzle(im, cam, now), veil))

# ---------------------------------------------------------------- 24 "Cut down not in battle, but by treachery."
@shot(24)
def s24(t, c):
    D = dur(24); k = t / D; land = .82; ps = V3(-2.4, 0, 2.6)     # the staff topples to the right and comes to rest in the grass
    if t < land: an = 24 + 64 * (t / land) ** 2.2
    else: an = 88 - 5.5 * abs(math.sin((t - land) * 11)) * math.exp(-(t - land) * 6)
    d = V3(math.sin(math.radians(an)), math.cos(math.radians(an)), .16); d = nrm(d); base = V3(-14.4, G + .5, 1.6); st = staff(base + d * 11, d, 18., .62); lt = 1.05; fall = np.clip((t - lt) / 1.0, 0, 1); lp = lerp(V3(5.0, 9., .5), V3(-1.9, G + .75, 7.2), ease(fall, 0, 1) * .4 + .6 * fall) + V3(1.5 * math.sin(fall * 9) * (1 - fall), 0, 0); ln = nrm(V3(.75 * math.sin(fall * 9 + 1) * (1 - fall) + .05, 1, .45 * math.cos(fall * 7) * (1 - fall) + .22 * fall)); it = [Obj(st, lw=1.1)]
    if t > lt - .1: it.append(Obj([letter(lp, ln, V3(.35, 0, -1), 4.0, 5.0, .22)], sdir=V3(-.4, 1, .3), shade=.6))
    a = walk(actor("captain"), 4.4 * max(0, t - .5), -1.5, -17, 172, step=6.4, clench=50); it.append(Who("captain", a, {}, t, sk="n24", blur=2.0, tip=(0, 0, 0)))
    gb = Tufts([(q * 2.7 - 11, -3.5 + math.sin(q * 2.), 2.8, q) for q in range(9)], t, n=11, part=lambda b, h: .6 * bump(t, land + .06, .12) * math.sin(b[0])); gf = Tufts([(q * 3.2 - 9, 8.6 + .6 * math.sin(q * 3.), 2.3, q + 20) for q in range(7)], t, n=10, part=lambda b, h: .5 * bump(t, land + .06, .12) * math.sin(b[0]), blur=.5)
    clear = 1 - ease(t, 0, .75); cam = Cam(V3(.6 - .6 * k, G + 4.2 + .9 * k, 25.5 - 3.8 * k) + jitter(t, [land], .22), (.4, G + 3.9 - .6 * k, 1), 42, roll=-2 + 2 * k)
    def veil(im, cam): r = np.random.default_rng(3); P = [(V3(r.uniform(-9, 9), r.uniform(-9, 5), 6 + r.uniform(-2, 5)) + V3(1.5 * t, 1.5 * t, 0), (1.6 + 3.2 * r.random()) * ease(clear, .5 * i / 24, .5 * i / 24 + .5), i, 1.) for i in range(24)]; return smoke(im, cam, P, "#efe6d8", "#b9aca2")
    return scene(cam, hills("morn", mist=1., sun_az=(-.2, .20)), [gb] + it + [gf], t, 24, 1., light=(-.3, .8, -.4), shadow=SH, post=chain(lambda im, cam: dust(im, cam, [(-4 + 3.2 * i, 2.5, t - land - .02 * i, i) for i in range(5)], "#e6dcc0"), veil, lambda im, cam: im * np.array([1 - .05 * k, 1 - .12 * k, 1 - .16 * k], np.float32)))

# ---------------------------------------------------------------- 25 "They took his life to break his people."
RG = (.80, .86, .94)
@shot(25)
def s25(t, c):
    k = t / dur(25); it = []; bow = 1
    for i, (l, x, z, y, kn, shd) in enumerate((("elder_b", -6.6, -1., 42, 0, 0), ("elder_a", 6.4, -2.2, -40, 0, 0), ("nandi1", -8.6, 3.0, 56, .95, 1), ("nandi3", 8.8, 3.2, -54, .95, 1), ("nandi2", -11.6, -8, 30, 0, 1), ("nandi1", 11.4, -8.4, -28, 0, 1), ("nandi3", -4.6, -11.5, 12, 0, 1), ("nandi2", 4.8, -12, -10, 0, 1))):
        a = Act(actor(l), x, z, y)
        if kn: a.sink(kn)
        br, _ = idle(t, i); a.torso(br * .5, .15, 0, (0, 0, 0), (12, 0, 0), (26 + 2 * math.sin(t * 1.5 + i), 0, 3 * (-1) ** i)); ex = []
        if kn: a.foot("L", .2, 0, 6).foot("R", .2, 0, 10)
        else: a.stand(.15, .3)
        if shd: h, d = a.grip("R", (.36, -.46, .40), (.0, 1, .08), (1, .2, .1), pole=(1, -.6, -.4)); ex = spear(h - d * min(8., (h[1] - G) / d[1]), h + d * 10)
        else: a.hand("R", (-.12, -.60, .42), (1, -.4, -.3), (-.75, -.35, .5), (.4, .3, .8), 18, 2)
        a.hand("L", (-.10, -.56, .44) if not shd else (.22, -.82, .10), (1, -.4, -.3), (-.75, -.35, .5) if not shd else (0, -1, .2), (.4, .3, .8) if not shd else (1, 0, .2), 20, 2); it.append(Who(l, a, dict(lid=.85, knit=-.6, smile=-.5, low=.4), t, grade=RG, extra=ex, sk=f"n25{i}", blur=.7 if i > 3 else 0))
    st = staff(V3(0, G + 11.2, -.6), (.03, 1, .02), 18.2, .62, True); cairn = Rocks([(0, -.6, 1.3, 3), (-1.7, .3, .9, 5), (1.7, .2, .95, 6), (.2, 1.3, .8, 7), (-.9, -1.9, .9, 9), (1.2, -1.8, .8, 4)], grade=RG)
    cam = Cam((-1.8 + 1.4 * k, 3.6 + 1.6 * k, 35 - 3.5 * k), (0, 1.0 + .5 * k, -1), 45, roll=1 - k); return scene(cam, hills("rain"), it + [Obj(st, grade=(.92, .94, 1.)), cairn], t, 34, 1., post=chain(lambda im, cam: drifting(im, cam, t, "#b4c0c4", .35, 0, 8, (-30, 8), 5, 14, 4), lambda im, cam: rain(im, t, .9)))

# ---------------------------------------------------------------- 26 "Yet one old warning"
@shot(26)
def s26(t, c):
    k = ease(t, 0, dur(26)); up = ease(t, .15, .85); fl = .9 * bump(t, .98, .05) + .6 * bump(t, 1.14, .06); a = Act(actor("elder_b"), -.4, 0, 22); br, dr = idle(t); a.torso(br, .2, 0, (0, 0, 0), (10 - 10 * up, 4, 0), (24 - 30 * up, 4, 0)); a.stand(.2, .4); h, d = a.grip("R", (.34, -.10, .50), (.02, 1, .02), (1, .25, .1), pole=(1, -.6, -.4)); a.hand("L", (.24, -.80, .12), (1, -.3, -.4))
    g = np.array(RG) * (1 + .55 * fl); E_ = Who("elder_b", a, dict(lid=.85 - .60 * up, knit=-.3 + .7 * up, brow=.02, look=(.35 * up, .15), smile=-.35, tear=0), t, grade=tuple(g), extra=staff(h, d, 18., .60, True), sk="n26"); cam = Cam((2.4 - 1.6 * k, 3.4, 25.5 - 3.6 * k), (-.9, 4.7 + .4 * k, 0), 41, roll=-1.5 + 2 * k)
    return scene(cam, hills("rain"), [E_], t, 19, 1.1, post=chain(lambda im, cam: np.clip(im * (1 + .5 * fl), 0, 1), lambda im, cam: rain(im, t + 3, .9)))

# ---------------------------------------------------------------- 27 "still echoes across the hills..."
@shot(27)
def s27(t, c):
    D = dur(27); p = ease(t, .75, D); v = 17.; x = -16 + v * t; tr = Train((x, -190), 90, v * t, 5); fire = V3(0, G, 9.); cam = Cam(lerp((-3, 6.5, 40), (0, G + 3.0, 21.5), p), lerp((0, 10.5, -60), (0, G + 1.2, 6), p), lerp(44, 40, p), roll=-1 + 1 * p); n = 40; P = []
    for i in range(n): u = i / n; b = i * 4.6 + (v * t) % 4.6; j = i - int((v * t) // 4.6); P.append((V3(x - 4.4 - b, G + 37 + .30 * b + 9 * math.sin(b * .055 - 1.2), -190 + 4 * math.sin(j)), 3.6 + .050 * b, j + 300, .25 + .3 * u))
    g = (.46, .52, .80); lg = Obj(logs(tuple(fire), 6, 4, 2.6) + [tube([fire + V3(-3.4, .35, 1.5), fire + V3(3.3, .45, 1.9)], [.42, .36], "stock_d", "spear", 12)], grade=(.85, .55, .48)); LP = [V3(x + 1.5, G + 14.6, -184)] + [V3(x - 68, G + 24, -180)]
    def fires(im, cam): q = 1 - .55 * ease(t, .2, 1.6); im = fireat(im, cam, fire + V3(0, .4, .4), t, 3.3 * q, 1.7, 3); return embers(im, cam, fire + V3(0, .8, .3), t + 3, 56, 3.4, 11., 4, .05)
    dk = ease(t, 1.5, D); return scene(cam, hills("night", moon=None, stars=False, seed=37), [Obj(track(0, -140, 140, yaw=90, c=(0, -190)), grade=g, at=V3(0, G, -186), lw=.5), tr.obj(grade=g, shadow=False, lw=.6), lg], t, 40, .8, pre=lambda im, cam: smoke(im, cam, P, "#4c5278", "#1f2342", alpha=.95), post=chain(lambda im, cam: lampglow(im, cam, LP, 7., .8), fires, lambda im, cam: rain(im, t, .5 * (1 - p), near=False, col=(.75, .72, .66)), lambda im, cam: im * (1 - .30 * dk)))
