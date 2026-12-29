"""The shots. Times inside a shot are seconds since its cut; the sound effects they land on are named in the comments."""
from inkedkit import *
from inkedkit import faces, mh
from sets import *
from things import *

DAY, DUSK_, FIRE_, IN_ = (-.55, .80, .50), (.55, .42, -.55), (-.1, .5, -.8), (.1, .9, .5)      # where the light comes from
SHD = dict(blur=4, dark=.46); LEG_G = (1.0, .90, .86); FIRE_G = (1.0, .74, .60); HALL_G = (1.0, .92, .82)
def T_(n, t): return start(n) + t                                 # film time, for say()
def bump(t, a, w=.06): return math.exp(-((t - a) / w) ** 2)
def V3(*a): return np.array(a, float)

# ---------------------------------------------------------------- people, with whatever they always have on
class Who(Fig):
    """A Fig that dresses itself: the priest's ribbons and loose hair, crests, cloaks and the wreath."""
    def __init__(s, look, a, ex=None, t=0., wind=(.75, 0, -.65), extra=(), hair=(0., 0.), cloak_=None, crest=True, **k):
        s.t, s.hairsway = t, hair; e = list(extra); a.done()
        if look == "laocoon": e += ribbons(a.p, t, wind)
        if look == "lanky" and crest: e.append(crest_(a.p, t=t))
        if look == "walrus" and crest: e.append(crest_(a.p, "linen", "linen_d", h=.8, back=.4, t=t))
        if look == "caesar": e.append(laurel(a.p))
        if look == "aeneas": e.append(cloak(a, "saffron", t, trim="crimson", **(cloak_ or {})))
        super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=e, **k)
    def draw(s, cam, *a, **k):
        if s.look == "laocoon": s.locks = wild(cam, s.p, s.t, sway=s.hairsway)
        return super().draw(cam, *a, **k)
def limb(a, S, to, pole=(.15, .3, 1.), pitch=0., yaw=10., w=None):
    """A leg by where the ankle goes: (out, up, forward) from the hip, in leg lengths."""
    sx = 1 if S == "L" else -1; h = a.sh["upperleg01." + S]; F = a.F; t = np.asarray(w, float) if w is not None else h + F @ (np.asarray(to, float) * [sx, 1, 1]) * (a.Lt + a.Ls); a.p.leg(S, t, F @ (np.asarray(pole, float) * [sx, 1, 1]), F @ euler(pitch, sx * yaw, 0)); return a
def idle(a, t, s=0., amt=1.): return .06 * amt * math.sin(t * 2.3 + s), .05 * amt * math.sin(t * 2.3 + s)
def rest(a, S, sw=0.): a.hand(S, (.20, -.86, .14 + sw), curl=24); return a
def guard(look, x, z, yaw, t, how="stand", s=0., **k):
    """A Trojan guard. how: stand, slump, gawp, cheer, pull, push."""
    a = Act(actor(look), x, z, yaw, k.pop("lift", 0.)); br, dr = idle(a, t, s); sp = []; e = dict(); w = 2 * math.pi * 1.9 * t + s
    if how == "slump":
        nod = .5 + .5 * math.sin(t * 1.7 + s); a.torso(.35 + br, .55, .25, (4, 0, -4), (13 + 3 * nod, 0, 5), (20 + 9 * nod, 10, 9)); a.stand(.25, .5); h, d = a.grip("R", (.16, -.34, .56), (.05, 1, .10), (1, .2, .2)); a.hand("L", (-.42, -.30, .56), (1, -.8, 0), (-.9, .15, .4), (.1, .6, 1), 34, 2); sp = spear(h - d * (h[1] - G) / d[1], h + d * 11); e = dict(lid=.86 + .16 * nod, knit=-.4, smile=-.35)
    elif how == "gawp":
        a.torso(br, .1, -.3, (0, 0, 0), (-8, 0, 0), (-27, 0, 3 * math.sin(t * 2 + s))); a.stand(.15, .3); h, d = a.grip("R", (.36, -.40, .40), (.03, 1, .04), (1, .2, .2)); rest(a, "L"); sp = spear(h - d * (h[1] - G) / d[1], h + d * 12); e = dict(pop=(.55, .55), brow=.10, open=.12, round=.4, look=(0, .8), knit=-.2)
    elif how == "cheer":
        b = abs(math.sin(w / 2)); a.torso(.25 * math.sin(w / 2), .5 - .45 * b, 0, (0, 5 * math.sin(w / 2), 0), (-5, 0, 3 * math.sin(w / 2)), (-10, 0, 4 * math.sin(w / 2 + 1))); a.foot("L", .15, .2, 12, pitch=14 * b).foot("R", .15, -.2, 12, pitch=14 * b)
        for S, o in (("L", 0), ("R", 1.1)): a.fist(S, (.32 + .06 * math.sin(w + o), .66 + .12 * math.sin(w + o), .22), (1, -.2, -.3), (.05, 1, .1), (.4, .1, -1))
        e = dict(open=.42 + .16 * math.sin(w + s), teeth=.6, smile=.9, squint=(.12, .12), brow=.05)
    elif how == "pull":
        u = .5 - .5 * math.cos(2 * math.pi * (t / .62 + s)); a.torso(0, 1.7 + .3 * u, 1.2 + .5 * u, (14, 0, 0), (24 + 6 * u, 0, 0), (-10, 0, 0)); a.foot("L", .2, 2.0 + .5 * u, 8).foot("R", .2, -3.2 + .4 * u, 14, pitch=34); a.fist("L", (-.12, -.10, .62 - .16 * u), (1, -.6, -.1), (-.2, .2, 1), (.4, 1, 0)).fist("R", (-.12, -.08, .47 - .14 * u), (1, -.6, -.2), (-.2, .2, 1), (.4, 1, 0)); e = dict(knit=.9, teeth=.8, open=.10, smile=-.55, lid=.4, sweat=.8)
    else:
        a.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), k.pop("head", (0, 0, 0))); a.stand(.12, .15); h, d = a.grip("R", (.36, -.40, .40), (.03, 1, .04), (1, .2, .2)); rest(a, "L"); sp = spear(h - d * (h[1] - G) / d[1], h + d * 12)
    ex = dict(e, **k.pop("e", {})); nospear = k.pop("nospear", False); return Who(look, a, ex, t, extra=[] if nospear else sp, sk=f"{look}{x:.0f}{s}", **k)
def folk(look, x, z, yaw, t, how="cheer", s=0., **k): return guard(look, x, z, yaw, t, how, s, **k)
def rope(a, b, sag=.8, r=.22, n=11): return tube([lerp(a, b, u) - [0, sag * 4 * u * (1 - u), 0] for u in np.linspace(0, 1, n)], r, "cream_d", "spear", 7)
def beach_scene(cam, items, t, focus, blur=.8, mood="day", pre=None, post=None, **k): return dict(cam=cam, bg=lambda cam: beach(mood).render(cam, focus=focus, blur=blur, t=t), items=items, light=DAY if mood == "day" else DUSK_, shadow=SHD, pre=pre, post=post, **k)
def troy_scene(cam, items, t, focus, blur=.8, mood="day", gate=False, pre=None, post=None, **k): return dict(cam=cam, bg=lambda cam: troy(mood, gate).render(cam, focus=focus, blur=blur, t=t), items=items, light=dict(day=DAY, legend=(-.6, .55, .5), fire=FIRE_)[mood], shadow=SHD, pre=pre, post=post, **k)
def hall_scene(cam, items, t, focus=22, blur=.9, pre=None, post=None, **k): return dict(cam=cam, bg=lambda cam: hall().render(cam, focus=focus, blur=blur, t=t), items=items, light=IN_, shadow=dict(blur=7, dark=.42), pre=pre, post=post, **k)
def chain(*f):
    def g(im, cam):
        for q in f: im = q(im, cam) if q else im
        return im
    return g
Z0 = -18.                                                        # the horse stands side-on, its left flank towards us, its head to the left
def wood(y, zl=0.): """How far out the flank bulges at world height y."""; u = np.clip(abs(y + 8.33 - 27.5) / 11., 0, .999); return Z0 + 10.4 * (1 - u ** 2.1) ** .5

# ---------------------------------------------------------------- 1 "A priest knocks on a giant wooden horse."
KN = (.60, .91)                                                  # the knocks in the mix
@shot(1)
def s1(t, c):
    r = sum(bump(t, k, .055) for k in KN); lift = sum(ease(t, k - .20, k - .08) * (1 - ease(t, k - .06, k)) for k in KN); back = ease(t, 1.05, 1.9); br, dr = idle(None, t)
    a = Act(actor("laocoon"), 1.2, -6.4, -66, 5.2); a.torso(br, dr, 0, (0, 0, 0), (4, -4 - 5 * lift, -4), (4 - 12 * back, -16 + 8 * back, -11 + 8 * back)); a.stand(.1, .2); y = 12.0; w = V3(-2.9 + .7 * lift, y + .5 * lift, wood(y) + 1.7 + 2.9 * lift); fl = lambda *v: (a.F.T @ nrm(V3(*v))) * [-1, 1, 1]
    a.fist("R", (0, 0, 0), (.6, -1, -.2), fl(-.62, .16 + .55 * lift, -.72 + .3 * lift), fl(-.10, 1., .30 + .5 * lift), w=w); a.hand("L", (.10, -.62, .30), (1, -.4, -.4), (-.2, -.9, .5), (1, .2, .1), 26, 3)
    k = ease(t, 1.02, 2.33) ** 1.15; s = t / dur(1); cam = Cam(lerp((-10.8 + 1.4 * s, 13.6, 9.6 - 1.0 * s), (-25, -4.4, 82), k) + jitter(t, KN, .10), lerp((-1.7, 12.1, -7), (-16.5, 21, -18), k), lerp(41, 50, k), roll=float(lerp(-3, 1.5, k)))
    h = Horse((0, Z0), -90); g = guard("boy", 15.5, 1, -24, t, "gawp"); e = dict(lid=.30, look=(-.55, .12 + .5 * back), knit=.35 * (1 - back), brow=.03 + .04 * back, arch=(.4, 0), smile=-.15)
    return beach_scene(cam, [h.obj(), Who("laocoon", a, e, t), g], t, 24 + 40 * k, .85, post=lambda im, cam: chain(*[lambda im, cam, q=q: slashes(im, cam, V3(-3.7, y, wood(y) + .2), t - q, seed=int(q * 9), r0=1.0, r1=2.6) for q in KN])(im, cam))

# ---------------------------------------------------------------- 2 "And something inside knocks back."
KB = (.90, 1.10, 1.30)
@shot(2)
def s2(t, c):
    hit = ease(t, .88, 1.02); j = sum((1 if t > k else 0) * math.exp(-(t - k) * 14) * abs(math.cos((t - k) * 40)) for k in KB); ear = ease(t, .05, .5) * (1 - hit); wb = spring(t - .95, 2.8, 4)
    a = Act(actor("laocoon"), 1.6 + 1.0 * hit, -6.7 + 1.9 * hit, -42, 5.2); a.torso(0, .1, -.4 * wb, (0, 0, 0), (3 - 13 * hit - 5 * wb, -14 * ear, -10 * ear), (2 - 6 * hit, -14 * ear - 8 * hit, -20 * ear + 5 * hit)); a.stand(.15, .3); y = 11.2
    a.hand("R", (0, 0, 0), (.6, -1, -.1), lerp((.45, .75, .5), (.2, 1, .25), hit), lerp((-.7, .2, .7), (.2, .1, -1), hit), 8 + 12 * hit, 6 + 5 * hit, (8, 2), w=lerp(V3(-3.4, y - 1.2, wood(y - 1.2) + .9), V3(-2.6, 11.8 + .4 * wb, -3.4), hit)); a.hand("L", lerp((.12, -.55, .34), (.30, .16 + .1 * wb, .60), hit), (1, -.5, -.3), lerp((-.2, -.7, .6), (.25, 1, .3), hit), lerp((1, .2, .1), (.2, .15, -1), hit), 20, 8 * hit + 2, (12, 4))
    e = dict(lid=.30 + .55 * ear - .2 * hit, look=(-.75, .1), pop=(.85 * hit, .85 * hit), brow=.04 * ear + .11 * hit, knit=.25 * ear - .5 * hit, open=.20 * hit * (1 - .4 * ease(t, 1.3, 1.6)), round=.5 * hit, smile=-.2)
    k = t / dur(2); cam = Cam(V3(-9.5 + 1.6 * k, 12.8, 13.4 - .6 * ease(t, .8, 1.1)) + jitter(t, KB, .28), (-.6 + 1.0 * hit, 12.2 + .3 * hit, -7.2), 46, roll=3 - 4 * k); h = Horse((-.5, Z0), -90, jolt=.95 * j)
    return beach_scene(cam, [h.obj(), Who("laocoon", a, e, t, hair=(.25 * wb, .1))], t, 19, 1., post=chain(*[lambda im, cam, q=q: slashes(im, cam, V3(-3.2, 13.8, wood(13.8) + .4), t - q, 11, int(q * 9), 1.4, 3.8) for q in KB], *[lambda im, cam, q=q: chips(im, cam, V3(-3.2, 13.5, wood(13.5) + .4), t - q, 6, int(q * 7), .55, .26) for q in KB]))

# ---------------------------------------------------------------- 3 "This is Troy. Ten years under siege."
def arrows(P): return [tube([V3(x, G, z), V3(x, G, z) + d * 5.2], .10, "wood", "spear", 6) for x, z, d in P] + [loft([V3(x, G, z) + d * u for u in (4.2, 4.6, 5.3)], [.10, .42, .30], [.03, .06, .05], "crimson", 8) for x, z, d in P]
ARR = [(-7.5, 4.5, nrm(V3(-.35, 1, .3))), (8.8, 2.5, nrm(V3(.45, 1, .1))), (2.2, 7.5, nrm(V3(.2, 1, .55))), (12, -4, nrm(V3(.3, 1, -.2))), (-13, -5, nrm(V3(-.5, 1, 0)))]
@shot(3)
def s3(t, c):
    k = ease(t, 0, 1.25); s = t / dur(3); cam = Cam((-1.5 + 2.6 * s, 13 - 10.5 * k, 41 - 6 * s), (0, 40 - 34.2 * k, -30 + 14 * k), 46, roll=1.5 - 2 * s); a = Act(actor("walrus"), 7.4, 1.4, -18); br, dr = idle(a, t, 2); drop = a.hipy - (G + 3.4); a.torso(0, drop, -1.2, (0, 0, 0), (16 + 2 * math.sin(t * 2), 0, 3), (14 + 5 * math.sin(t * 1.5), 14, 4)); limb(a, "L", (.10, -.42, .55), w=V3(8.6, G + a.ank - G, 6.6)); limb(a, "R", (.1, -.4, .5), w=V3(4.3, a.ank, 6.2))
    for S, x in (("L", 1), ("R", -1)): a.hand(S, (-.02, -.62, .62), (1, -.3, 0), (-.5, -.6, .7), (.5, .6, .5), 28, 3)
    it = [guard("lanky", -5.6, .6, 16, t, "slump", 0.), Who("walrus", a, dict(lid=.70, knit=-.5, smile=-.6, look=(0, -.5), low=.6), t, group="seat"), Obj([box((7.6, G + 1.4, -.8), (6.4, 2.8, 3.6), "marble_d")], group="seat"), guard("boy", .6, -8.5, -4, t, "slump", 1.8, blur=.6), Obj(arrows(ARR)), Obj([oxhide(V3(-10.3, G + 3.3, 1.2), nrm(V3(-.2, .35, 1)), V3(0, 1, -.35))])]
    return troy_scene(cam, it, t, 38, .6, post=lambda im, cam: dust(im, cam, [(-14 + 9 * i + 5 * t, 8 - 5 * i, (t * .55 + i * .23) % .9, i) for i in range(4)], "#f0d6ac"))

# ---------------------------------------------------------------- 4 "And this morning, the Greeks are gone."
def camp(): return [tube([V3(-9, G, -13), V3(-5.5, G + 8, -14)], .22, "wood", n=8), tube([V3(-2.5, G, -13.5), V3(-5.9, G + 8.2, -14)], .22, "wood", n=8), tube([V3(-5.8, G + 7.6, -14), V3(-6.4, G, -20)], .22, "wood", n=8)] + logs((5.5, G, -8), 4, 3, 2.0)
@shot(4)
def s4(t, c):
    up = ease(t, 1.45, 1.70); look_ = -26 + 62 * ease(t, .15, 1.15); k = t / dur(4); b = spring(t - 1.62, 2.5, 4)
    a = Act(actor("boy"), 1.4, 0, 14); a.torso(.1 * math.sin(t * 2), .2 - .35 * up + .2 * b, 0, (0, look_ * .15 * (1 - up), 0), (6 - 12 * up, look_ * .35 * (1 - up), 0), (-2 - 8 * up, look_ * .55 * (1 - up), 2)); a.foot("L", .15, .3, 12, pitch=16 * up).foot("R", .15, -.3, 12, pitch=16 * up)
    p = a.p.solve().at("head", (-.62, .62, 1.55)); hR = a.p.G["head"] if "head" in a.p.G else a.F; a.hand("R", (.40, .72 + .1 * b, .22), (1, .2, .1), lerp((-.95, .28, .12), (.12, 1, .1), up), lerp((.1, 1, .25), (.3, .1, -1), up), 12, 3 + 7 * up, (12, 4), w=None if up > .999 else lerp(p + a.F @ V3(-.9, .1, -.1), a.shoulder("R") + a.L2W("R", (.40, .72, .22)) * a.La, up))
    a.hand("L", lerp((.24, -.80, .16), (.42, .70 + .1 * b, .22), up), (1, -.2, -.4), lerp((0, -1, .3), (.12, 1, .1), up), lerp((1, 0, .2), (.3, .1, -1), up), 18, 3 + 7 * up, (12, 4))
    e = dict(lid=.36 - .2 * up, squint=(.12 * (1 - up), .12 * (1 - up)), look=(.02 * look_, .05), knit=.35 * (1 - up) * (t < 1.1), pop=(.55 * bump(t, 1.35, .22),) * 2, brow=.03 + .07 * ease(t, 1.05, 1.3), open=.42 * up, teeth=.6 * up, smile=1. * up)
    cam = Cam((-3.4 + 4.2 * k, 4.2 + .5 * k, 25.5 - 1.6 * k), (.6 + .5 * k, 3.6 + 1.2 * up, 0), 45, roll=-2 + 3 * k); it = [Obj(camp(), blur=.8), Who("boy", a, e, t)]
    return beach_scene(cam, it, t, 25, .7, post=lambda im, cam: smoke_wisp(im, cam, V3(5.5, G + 1.5, -8), t))
def smoke_wisp(im, cam, at, t, col="#d9d2cc", amt=.55, n=26, h=13.):
    lay = np.zeros((H, W), np.float32)
    for i in range(n):
        a = (t * .28 + i / n) % 1; p = V3(at[0] + 1.6 * math.sin(a * 6 + t) * a + 3 * a, at[1] + h * a, at[2]); q = cam.proj(p[None])[0]; R = cam.f / q[2] * (.35 + 1.3 * a); cv2.ellipse(lay, ((float(q[0]), float(q[1])), (float(R * 1.5), float(R * 1.9)), float(20 * math.sin(i))), float(amt * (1 - a) * min(1, a * 7)), -1, cv2.LINE_AA)
    a = cv2.GaussianBlur(lay, (0, 0), 9)[..., None]; return im * (1 - a) + rgb(col) / 255 * a

# ---------------------------------------------------------------- 5 "They left one gift on the beach."
@shot(5)
def s5(t, c):
    k = t / dur(5); tap = sum(bump(t, q, .07) for q in (.75, 1.05)); h = Horse((9, -13), -90, 1.15); a = Act(actor("lanky"), -6.2, 1.6, 146); a.torso(.1 * math.sin(t * 2), .3, .5 * tap, (0, 0, 0), (4 + 6 * tap, 0, 0), (-24, 12, 0)); a.stand(.15, .6); hd, d = a.grip("R", (.10, -.36, .60 + .10 * tap), (.0, .42, -1.), (.6, .8, 0)); rest(a, "L"); a.done()
    it = [h.obj(), Who("lanky", a, dict(pop=(.5, .5), brow=.1, look=(.2, .8), open=.04), t, extra=spear(hd + d * 5.5, hd - d * 8)), guard("boy", 6.6, 2.2, -152, t, "gawp", 1.)]
    cam = Cam((3.4 - 2.6 * k, -5.8 + .4 * k, 33.5 - 2.4 * k), (.6 - .4 * k, 7.2 + 2.0 * k, -6), 56, roll=3 - 3 * k); return beach_scene(cam, it, t, 30, .8)

# ---------------------------------------------------------------- 6 "A horse, as tall as a temple."
@shot(6)
def s6(t, c):
    k = ease(t, .05, 1.75); s = t / dur(6); h = Horse((13, -46), -34, 1.2, nod=0); cam = Cam((-7 + 5 * s, -5.9 + .6 * s, 50 - 3 * s), (-1 - 5 * k, 10 + 23 * k, -20), 58, roll=-3 + 4 * s)
    it = [h.obj(lw=1.), guard("walrus", -15.5, 5, 150, t, "gawp", .5), guard("lanky", -8.6, 9.5, 164, t, "gawp", 0.), guard("boy", 10.5, 7, -160, t, "gawp", 1.3)]
    return beach_scene(cam, it, t, 48, .55)

# ---------------------------------------------------------------- 7 "King Priam loves it. A trophy!"
@shot(7)
def s7(t, c):
    up = pop(t, 1.36, 1.62); rb = math.sin(t * 15) * (1 - up) * (t > .15); k = t / dur(7); b = spring(t - 1.55, 2.4, 3.5); a = Act(actor("priam"), 0, 0, 6); a.torso(.18 * math.sin(t * 4) * (1 - up), .1 - .3 * up + .25 * b, 0, (0, 0, 0), (4 - 12 * up, 5 * math.sin(t * 3), 0), (6 - 18 * up, 8 * math.sin(t * 2.1), 4 * math.sin(t * 3)))
    for S, sg in (("L", 1), ("R", -1)): a.hand(S, lerp((-.24, -.20 + .035 * rb * sg, .66 + .02 * rb * sg), (.40, .66 + .08 * b, .26), up), (1, -.7 + .5 * up, -.1), lerp((-.62, .55, .55), (.16, 1, .1), up), lerp((.75, .45, .3), (.3, .1, -1), up), 14, 3 + 6 * up, (12, 4))
    a.stand(.15); e = dict(lid=.34 - .12 * up, look=(.15 * math.sin(t * 2), .15), smile=.75 + .25 * up, open=.04 + .46 * up, teeth=.30 + .4 * up, squint=(.14, .14), brow=.02 + .07 * up, arch=(0, .5 * (1 - up)))
    it = [Horse((16, -46), -72, 1.0).obj(blur=2.2), folk("lady", -8.0, -11, 22, t, "cheer", 1., blur=1.6, nospear=True), guard("walrus", 8.6, -12, -20, t, "cheer", 0., blur=1.7, nospear=True), Who("priam", a, e, t)]
    cam = Cam((-2.2 + 2.4 * k, 4.4 + .5 * up, 25.6 - 3.2 * k + 1.8 * up), (.2, 4.3 + 1.1 * up, 0), 43, roll=2 - 3 * k); return beach_scene(cam, it, t, 22, .95)

# ---------------------------------------------------------------- 8 "Drag it inside!"
@shot(8)
def s8(t, c):
    mv = 5.2 * t; h = Horse((24.5 - mv, -24), -90, .92, roll=mv, nod=1.2 * math.sin(t * 9)); pt = pop(t, .02, .22); b = spring(t - .2, 3.2, 5); k = t / dur(8); a = Act(actor("priam"), 5.2, 1.5, -34); a.torso(0, .4, .3 * pt, (0, 0, 0), (8, -10 * pt, 0), (-2, -14, 3 * b)); a.stand(.35, .5); a.hand("R", lerp((.1, -.3, .5), (.62, .22 + .04 * b, .52), pt), (.6, -.6, -.6), (.75, .16, .62), (-.3, 1, -.1), (3, 62, 68, 72), 2, (34, 22)); a.fist("L", (.24, -.52, -.10), (1, -.1, -.8), (-.6, -.5, .3), (.6, .2, 1))
    e = dict(open=.55 * say(T_(8, t), 1.) + .10, teeth=.35, knit=.55, brow=-.01, smile=.10, wide=1.1, look=(-.6, 0)); nk = h.w((6, 40, 27)); g = []
    for i, (l, x, z) in enumerate((("lanky", -11.5, -10), ("boy", -4.8, -11.5), ("walrus", -18.5, -12.5))): q = guard(l, x - mv * .5, z, -84, t, "pull", i * .3, nospear=True, blur=.4); g.append(q)
    hands = [(q.p.P["wrist.L"] + q.p.P["wrist.R"]) / 2 for q in g]; o = sorted(hands, key=lambda p: -p[0]); ln = [rope(nk, o[0], .7)] + [rope(p, q, .15) for p, q in zip(o, o[1:])] + [rope(o[-1], o[-1] + V3(-5, -6, 1), -.3)]
    cam = Cam((-4 - 2.5 * k, 2.2, 40 - 1.5 * k), (-4.4 - 2.5 * k, 9.4, -10), 53, roll=-2.5 + 2 * k); pf = [(24.5 - mv + 14 * math.cos(i * 2.1), -14 + 2 * math.sin(i * 3.), (t * 1.4 + i * .19) % .9, i) for i in range(8)]
    return troy_scene(cam, [h.obj(blur=.6), *g, Obj(ln, at=V3(0, 5, -14), blur=.3), Who("priam", a, e, t)], t, 34, .7, gate=True, post=lambda im, cam: dust(im, cam, pf, "#f0d6ac"))

# ---------------------------------------------------------------- 9 "One man hates it. Laocoön, the priest."
@shot(9)
def s9(t, c):
    k = ease(t, 0, dur(9)) * .7 + .3 * t / dur(9); turn = ease(t, 1.05, 1.45); br = .5 + .5 * math.sin(t * 5.2); a = Act(actor("laocoon"), 0, 0, -10); a.torso(0, .05 - .12 * br, 0, (0, 0, 0), (5 - 3 * br, 6 * (1 - turn), 0), (10 - 6 * turn, 40 - 40 * turn, -3 + 3 * turn)); a.stand(.25, .2)
    a.fist("L", (.16, -.66, .28 + .02 * br), (1, -.1, -.5), (-.35, -.7, .65), (.9, .3, .3)).fist("R", (.16, -.66, .28 + .02 * br), (1, -.1, -.5), (-.35, -.7, .65), (.9, .3, .3)); e = dict(knit=.95, brow=-.02, lid=.32, look=(.65 * (1 - turn), 0), smile=-.65, sneer=.3 * turn, crease=.3)
    it = [Horse((13, -44), -78, 1.).obj(blur=2.), Who("laocoon", a, e, t, hair=(.12 * math.sin(t * 2), .1))]
    for l, x, z, y, s in (("priam", 7.8, -11.5, -22, 0.), ("boy", -7.6, -14, 20, 1.), ("lady", 12.6, -16, -26, 2.)): it.append(folk(l, x, z, y, t, "cheer", s, blur=1.9, nospear=True))
    cam = Cam((2.6 - 2.8 * k, 5.0 + .7 * k, 25.8 - 6.2 * k), (-.1, 4.6 + .7 * k, 0), 43, roll=-2.5 + 3 * k); return beach_scene(cam, it, t, 21, 1.)

# ---------------------------------------------------------------- 10 "He shouts, I fear the Greeks, even bearing gifts!"
@shot(10)
def s10(t, c):
    m = say(T_(10, t), 1.) if t > .78 else 0.; fe = ease(t, .78, .98); gi = ease(t, 2.30, 2.50); q = spring(t - .92, 3., 4) + spring(t - 2.48, 3., 4); k = t / dur(10); a = Act(actor("laocoon"), 0, 0, 8); a.torso(.1 * math.sin(t * 6), .1, .5 * fe, (0, 0, 0), (2 + 7 * fe + 3 * q, -10 * gi, 0), (-2 + 7 * fe - 5 * m, -8 + 6 * gi, 3 * math.sin(t * 4))); a.stand(.2, .4)
    a.fist("R", lerp((.20, -.50, .34), (.30, .22 + .10 * q, .50), fe * (1 - gi)) + V3(.12, -.05, 0) * gi, (1, -.5, -.2), lerp((-.2, -.5, .8), (.02, 1, .30), fe), (.7, .1, -.5)); a.hand("L", lerp((.18, -.62, .26), (.52, .10 + .05 * q, .52), gi), (1, -.5, -.4), lerp((-.2, -.8, .5), (.95, .15, .15), gi), lerp((1, .2, .1), (-.1, 1, -.1), gi), (4, 62, 68, 72) if gi > .4 else 24, 2, (34, 22) if gi > .4 else (12, 6))
    e = dict(open=1.05 * m, teeth=.42 * min(1, m * 3), knit=.95, brow=-.01 + .04 * m, smile=-.35, wide=1.05, lid=.20, look=(-.1 + .75 * gi, .05), crease=.4, sweat=.4)
    it = [Horse((-10, -40), -100, 1.).obj(blur=2.4), Who("laocoon", a, e, t, hair=(.15 * math.sin(t * 5), .12))]; loc, _ = shake("INVESTIGATION", t); cam = Cam(V3(-1.8 + 2.0 * k, 6.4, 22.6 - 1.6 * k - 2.4 * fe + 2.6 * gi) + loc * .5 + jitter(t, [.86, 2.46], .16), (-.4 + 2.2 * gi, 5.6, 0), 42, roll=2.5 - 4 * k); return beach_scene(cam, it, t, 17, 1.1)

# ---------------------------------------------------------------- 11 "In the legend, he hurls a spear."
SPOT = V3(9.5, 13.0, -9.3)                                       # where the spear lands on the flank
SD = nrm(V3(.80, .20, -.56))
@shot(11)
def s11(t, c):
    w = ease(t, .22, .78); go = ease(t, .84, .98); fo = ease(t, .98, 1.4); th = .93; a = Act(actor("laocoon"), -13.5, 2.0, 116); a.torso(0, .5 + .5 * w + .3 * go, -1.3 * w + 2.9 * go, (0, -26 * w + 40 * go, 0), (4 - 14 * w + 32 * go, -36 * w + 60 * go, 0), (-6 + 4 * w - 14 * go, 26 * w - 34 * go, 0)); a.foot("L", .3, 1.9 * w + .4, 8).foot("R", .3, -2.0, 26, pitch=40 * go)
    hp = keys(t, (.05, (.16, -.30, .40)), (.75, (.42, .40, -.46)), (.95, (.10, .46, .82)), (1.30, (-.10, -.34, .70))); d = lerp(lerp((.2, 1., .3), a.F.T @ SD, w), a.F.T @ SD, go); h, dd = a.grip("R", hp, d, lerp((.8, .2, -.3), (.6, .3, -.7), w), pole=(1, -.2, -.6)); a.hand("L", lerp((.22, -.6, .3), (.30, .22, .86), w) * (1 - go) + V3(.42, -.55, -.30) * go, (1, -.4, -.3), (.1, .1, 1), (.2, 1, 0), 12, 6); a.done(); it = []
    if t < th: sp = spear(h - dd * 6.5, h + dd * 8.5)
    else:
        u = np.clip((t - th) / (1.25 - th), 0, 1); tip0 = s11.tip; tip = lerp(tip0, SPOT + SD * 1.0, u) + V3(0, 3.2 * u * (1 - u), 0); q = spring(t - 1.25, 9., 5.) * 5 if t > 1.25 else 0; D = rot(X, q) @ nrm(lerp(SD + V3(0, .12, 0), SD - V3(0, .04, 0), u)); sp = spear(tip - D * 15., tip)
    e = dict(knit=1., teeth=.7 * go, open=.10 * w + .22 * go, smile=-.5, look=(.4, .15), lid=.24, brow=-.02); pan = ease(t, .92, 1.22); s = t / dur(11); h_ = Horse((14, Z0), -90, jolt=0); cam = Cam(lerp((-12.5, 1.6, 31), (5.5, 7.6, 21), pan) + V3(2. * s, 0, -1.5 * s) + jitter(t, [1.25], .3), lerp((-10., 4.8, -2), (8.0, 11.6, -10), pan), 45, roll=-3 + 4 * s)
    return beach_scene(cam, [h_.obj(), folk("priam", 2.4, -5.2, -58, t, "stand", 0., nospear=True, blur=.9, e=dict(pop=.8, brow=.1, open=.12, round=.5)), Who("laocoon", a, e, t, hair=(-.2 * go, .1), grade=LEG_G), Obj(sp, lw=.9, z=14. if t < th else None, grade=LEG_G)], t, 30, .8, "legend", post=chain(lambda im, cam: slashes(im, cam, SPOT, t - 1.25, 12, 3, 1.2, 4.2), lambda im, cam: chips(im, cam, SPOT, t - 1.25, 9, 2, .6, .32)))
s11.tip = V3(-3.2, 10.3, -2.6)

# ---------------------------------------------------------------- 12 "The horse groans."
@shot(12)
def s12(t, c):
    q = math.exp(-2.6 * t) * math.sin(t * 46) * 4.5; gr = ease(t, .22, .36) * (1 - ease(t, 1.0, 1.3)); r = gr * math.sin(t * 57); D = rot(Z, q * .6) @ rot(X, q) @ nrm(V3(-.62, -.06, -.78)); p = V3(3.2, 13.6, wood(13.6)); h = Horse((0, Z0), -90, jolt=.42 * gr * (1 + .6 * r), nod=-5 * gr + 1.2 * r, tilt=.35 * r)
    k = t / dur(12); cam = Cam(V3(17.5 - 2.2 * k, 11.8, 5.6 - 1.0 * k) + V3(.10 * r, .08 * r, 0), (-3.4, 17.0 + 1.0 * k, -11), 54, roll=4 - 2 * k); it = [h.obj(grade=LEG_G), Obj(spear(p - D * 14.5, p + D * 1.3), lw=1.1, grade=LEG_G)]
    return beach_scene(cam, it, t, 22, .8, "legend", post=lambda im, cam: chips(im, cam, p, t - .02, 5, 5, .4, .26, ("#dca566", "#c98a4b", "#a96c38")))

# ---------------------------------------------------------------- 13 "Then two sea serpents rise from the waves and crush him."
def loom(sg, t, up, k=1.):
    """The resting shape of a serpent: out of the sea, up, and over. up 0..1 raises it."""
    s = math.sin(t * 2.4 + sg); s2 = math.cos(t * 1.9 + sg); y = lambda v: G - 9 + (v + 9) * up; P = [V3(sg * 12.5, y(-9), -33), V3(sg * 10.8, y(-2), -30), V3(sg * 9.0, y(5 + .3 * s), -26), V3(sg * (12.4 + .7 * s2), y(12), -22), V3(sg * (12.8 + .5 * s), y(18.5 + .4 * s2), -17.5), V3(sg * (9.6 + .7 * s2), y(23.6 + .5 * s), -13.6), V3(sg * (8.0 + .8 * s2), y(24.6 + .5 * s), -11.4)]; k = up ** 2; return [V3(lerp(sg * 11.4, p[0], k), p[1], lerp(-32, p[2], k)) for p in P]
def swimmers(t, up):
    q = ((13.8, 20.6, 35, 6.2), (21.6, 28, 38, 4.8)); return Obj([loop(V3(sg * x0, G, -z), V3(sg * x1, G, -z - 2), h * up, 1.7, i + sg, t) for sg in (-1, 1) for i, (x0, x1, z, h) in enumerate(q)] + [foam(sg * x, z, 1.75 * min(1, .3 + up), t, x + sg) for sg in (-1, 1) for x, z in ((10.9, -30.3), (14.2, -35), (20.4, -37))], shadow=False)
def coil(sg, x, z, y0, r=2.6):
    """The end: twice round him, then the neck stands off to its own side with the head turned on him."""
    a0 = math.pi * .5 - sg * .9; o = [V3(sg * 21, G - 6, -34), V3(sg * 12, G + 1., -16), V3(sg * 5, y0 - .8, -4.5)]
    for i in range(4): a = a0 - sg * i * 1.70 + math.pi; o.append(V3(x + r * math.cos(a), y0 + i * 1.15, z + r * math.sin(a)))
    return o + [V3(sg * 5.6, y0 + 5.6, 1.8), V3(sg * 8.2, 10.6, .8), V3(sg * 6.9, 12.8, 1.6)]
@shot(13)
def s13(t, c):
    up = [ease(t, .55 + .14 * i, 1.55 + .14 * i) for i in (0, 1)]; st = ease(t, 1.98, 2.24) ** 1.4; see = ease(t, .95, 1.25); q = spring(t - 1.2, 3, 4); sq = spring(t - 2.24, 5, 5)
    a = Act(actor("laocoon"), 0, 0, 176 - 150 * see + 6 * math.sin(t * 2) * see); a.torso(.1 * math.sin(t * 9) * see, .2 + .9 * see - .3 * st, .3 * see, (0, 0, 0), (-3 - 8 * see + 10 * st, 0, 6 * sq), (-10 * see - 6 * st, 30 * see * (1 - st), 4 * see)); a.stand(.12, .25)
    for S, sg in (("L", 1), ("R", -1)): a.hand(S, lerp(lerp((.22, -.82, .15), (.46, .26 + .07 * math.sin(t * 13 + sg), .42), see), (.52, .62 + .05 * sq * sg, .20), st), (1, -.4, -.3), lerp((0, -1, .3), (.4, 1, .3), see), lerp((1, 0, .2), (.2, .2, -1), see), 14, 3 + 7 * see, (12, 4))
    e = dict(pop=(.9 * see, .9 * see), brow=.11 * see, knit=-.8 * see, open=.22 * see + .22 * st, round=.3 * see, smile=-.35, lid=.1, look=(0, .3 * see), sweat=1.); it = [Who("laocoon", a, e, t, hair=(.2 * q, .1), grade=LEG_G, group="crush")] + ([swimmers(t, min(up))] if min(up) > .02 else [])
    for i, sg in enumerate((-1, 1)):
        if up[i] < .04: continue
        P0 = np.array(loom(sg, t, up[i])); P1 = np.array(coil(sg, 0, 0, -2.6 + 2.0 * i, 3.0 - .35 * max(0, sq))); u_ = np.linspace(0, len(P0) - 1, len(P1)); P0 = np.stack([np.interp(u_, np.arange(len(P0)), P0[:, j]) for j in range(3)], 1); P = [lerp(p, r, st) for p, r in zip(P0, P1)]; f = lerp(nrm(V3(-sg * .62, -.42, .66)), nrm(V3(-sg * .80, -.46, .50)), st); s_ = Serpent(P, f, r=1.75 - .45 * st, gape=.35 + .6 * ease(t, 1.5, 2.0) - .25 * ease(t, 2.2, 2.4), k=1.12 - .40 * st, t=t + i, crest=1. - .3 * st); s_.ms and it.append(s_.obj(grade=LEG_G, group="crush" if st > .02 else None))
    k = t / dur(13); cam = Cam(V3(2.4 - 3.2 * k, 1.8 + 1.8 * ease(t, .8, 1.8), 27 + 11 * ease(t, .5, 1.6) - 6 * st) + jitter(t, [.75, 1.23, 2.2], .35), (0, 4.6 + 4.6 * ease(t, .5, 1.5) - 4.6 * st, -3), 47, roll=-2 + 4 * k)
    return beach_scene(cam, it, t, 34, .75, "legend", pre=lambda im, cam: chain(*[lambda im, cam, i=i, sg=sg: splash(im, cam, sg * 11, -31, (t - .55 - .14 * i) / 1.1, 8., 3 + i) for i, sg in enumerate((-1, 1))], lambda im, cam: ring_foam(im, cam, [(-11, -31), (11, -31), (-22, -38), (22, -38)], t, up[0]))(im, cam))
def ring_foam(im, cam, P, t, amt, r=4.5):
    lay = np.zeros((H, W), np.float32)
    for x, z in P:
        for j in range(3): th = np.linspace(0, 2 * np.pi, 40); rr = r * (.75 + .28 * j + .10 * math.sin(t * 5 + j)); q = cam.proj(np.c_[x + rr * np.cos(th) * (1 + .06 * np.sin(th * 7 + t * 4)), np.full(40, G + .1), z + rr * .8 * np.sin(th)]); q[:, 2].min() > 3 and cv2.polylines(lay, [np.round(q[:, :2] * 16).astype(np.int32)], True, float(.8 - .2 * j) * amt, max(1, int(.35 * cam.f / q[:, 2].mean())), cv2.LINE_AA, 4)
    a = cv2.GaussianBlur(lay, (0, 0), 3.)[..., None]; return im * (1 - a) + np.array([.95, .93, .92], np.float32) * a

# ---------------------------------------------------------------- 14 "Troy calls it a sign."
@shot(14)
def s14(t, c):
    wise = ease(t, .55, .82); k = t / dur(14); nod = math.sin((t - .85) * 11) * ease(t, .85, .95) * (1 - ease(t, 1.2, 1.33)); a = Act(actor("priam"), 0, 0, -6); a.torso(0, .1, 0, (0, 0, 0), (-6 + 8 * wise, 0, 0), (-9 + 6 * wise + 5 * nod, -6 + 14 * wise, 4 * wise)); a.stand(.2)
    a.hand("R", lerp((.10, -.10, .56), (.32, .40, .44), wise), (1, -.7, -.1), lerp((-.4, .9, .3), (-.06, 1, .15), wise), lerp((.3, -.2, -1), (.2, .1, -1), wise), lerp((14,) * 4, (2, 64, 68, 72), wise), 6 - 5 * wise, lerp((12, 4), (38, 26), wise)).hand("L", (-.28, -.44, .56), (1, -.8, 0), (-.95, .1, .3), (.1, .4, 1), 26, 3)
    e = dict(pop=(.75 * (1 - wise),) * 2, brow=.10 - .03 * wise, open=.22 * (1 - wise), round=.5 * (1 - wise), lid=.14 + .34 * wise, arch=(0, .8 * wise), look=(.1, .55 * wise), smirk=.45 * wise, smile=.15 * wise)
    it = [folk("lady", -6.6, -7, 26, t, "stand", 1., nospear=True, blur=1.5, grade=LEG_G, head=(0, 26, 6 * math.sin(t * 5)), e=dict(pop=.4, brow=.08, look=(.7, 0))), guard("lanky", 6.4, -8, -26, t, "stand", 0., blur=1.5, grade=LEG_G, head=(6 * abs(math.sin(t * 6)), -20, 0), e=dict(look=(-.6, 0), brow=.06)), folk("townsman", 11.2, -13, -20, t, "stand", 2., nospear=True, blur=2., grade=LEG_G), Who("priam", a, e, t, grade=LEG_G)]
    cam = Cam((1.0 - 2.0 * k, 5.0, 25.0 - 2.4 * k), (-.7, 4.5, 0), 42, roll=-2 + 2.5 * k); return troy_scene(cam, it, t, 20, .85, "legend")

# ---------------------------------------------------------------- 15 "The horse rolls in."
@shot(15)
def s15(t, c):
    mv = 8.0 * t; h = Horse((18 - mv, -27), -64, .74, roll=mv, nod=1.4 * math.sin(t * 8)); k = t / dur(15); it = [h.obj(blur=.4, grade=LEG_G)]
    for l, x, z, y, s in (("lady", -8.6, 2.5, 150, 0.), ("townsboy", -3.0, 5.0, 172, 1.4), ("aunty", 3.6, 3.6, -166, 2.6), ("walrus", 9.2, 1.0, -146, .8), ("townsman", -13.6, -3, 120, 2.), ("boy", 14.2, -5, -120, 3.)): it.append(folk(l, x, z, y + 26 * math.sin(t * 2 + s), t, "cheer", s, nospear=True, grade=LEG_G))
    pf = [(15 - mv + 16 * math.cos(i * 2.1), -15 + 3 * math.sin(i * 3.), (t * 1.5 + i * .17) % .9, i) for i in range(9)]; cam = Cam((3.5 - 4.5 * k, -1.0 + .6 * k, 34 - 2 * k), (-1.0 - 2 * k, 12.5, -14), 55, roll=2.5 - 3 * k); return troy_scene(cam, it, t, 34, .65, "legend", post=lambda im, cam: petals(dust(im, cam, pf, "#f3c79a"), cam, t))
def petals(im, cam, t, n=60):
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(6)
    for i in range(n): u = r.random(6); p = V3(-20 + 40 * u[0] + 2 * math.sin(t * 3 + i), G + ((26 * u[1] - 7 * t * (.6 + u[2])) % 26), -12 + 26 * u[3]); q = cam.proj(p[None])[0]; k = .28 * cam.f / q[2]; a = t * 6 * (u[4] - .5) + i; P = np.array([(-1, 0), (0, .45 * math.cos(t * 9 + i)), (1, 0), (0, -.45 * math.cos(t * 9 + i))]) @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) * k + q[:2]; cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], tuple(float(v) / 255 for v in bgr(("#e9ab35", "#f3ebdc", "#c4242c")[i % 3])), cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- 16 "That night, Troy burns."
@shot(16)
def s16(t, c):
    k = t / dur(16); fl = .5 + .5 * math.sin(t * 17) * math.sin(t * 7.3); h = Horse((15.5, -28), -60, .78); g = tuple(np.array(FIRE_G) * (.72 + .12 * fl)); it = [h.obj(grade=g, sdir=(.9, .4, -.3))]
    for i, (l, x, z, y) in enumerate((("bald", -6 - 9 * t, -6, -74), ("reed", 1.5 - 8.4 * t, -9, -80))): a = run(actor(l), 10 * t + i * 5, x + 5 + (10 * t + i * 5) * .96, z, y, arms="L", lean=14); hd, d = a.grip("R", (.34, .18 + .05 * math.sin(t * 9 + i), .42), (.05, 1, .15), (.8, .1, .2)); it.append(Who(l, a, dict(knit=.9, smile=-.4, lid=.3), t, extra=[tube([hd - d * 2, hd + d * 3.6], .26, "wood", n=8)], grade=tuple(np.array(FIRE_G) * .8))); it.append(Obj([ball_(hd + d * 3.0, .1)], extra=np.array([hd + d * 3.4 + V3(x_, y_, 0) for x_ in (-2.4, 2.4) for y_ in (-.6, 5.)]), marks=lambda cv, cam, W0, ppu, p=hd + d * 3.2, i=i: flames(cv, cam, p, t + i, 3.6, 1.2, i, W0), z=20., shadow=False))
    cam = Cam((-10 + 5 * k, -3.2 + 1.2 * k, 30 - 4 * k), (-.5, 14.0 + 3.0 * k, -20), 57, roll=-3 + 3 * k); return troy_scene(cam, it, t, 36, .7, "fire", post=lambda im, cam: embers(im, cam, t, 110, 3, (-26, 26, -30, 16), 34, .13))
def ball_(c, r): return lathe([(r * math.sin(a), r * math.cos(a)) for a in np.linspace(.01, 3.13, 6)], "tar", c, n=8)

# ---------------------------------------------------------------- 17 "But what if the serpents miss?"
BONK = 1.05
@shot(17)
def s17(t, c):
    st = ease(t, .72, BONK) ** 1.6; du = ease(t, .70, .92); af = ease(t, BONK, BONK + .10); q = spring(t - BONK, 4.2, 4.5); pk = ease(t, 1.28, 1.5); a = Act(actor("laocoon"), 0, 1.5, 6); a.sink(.62 * du, -1.0 * du); a.torso(0, .3 + 1.6 * du - .5 * pk, .5 * du, (6 * du, 0, 0), (4 + 26 * du - 12 * pk, 0, 0), (-12 + 26 * du - 30 * pk, 6 * math.sin(t * 5) * (1 - du) + 14 * pk, 0)); a.foot("L", .5, .4).foot("R", .5, -.2)
    for S, sg in (("L", 1), ("R", -1)): a.hand(S, lerp((.46, .26 + .06 * math.sin(t * 13 + sg), .42), (-.06 + .36 * pk, .62 - .10 * pk, .26 + .10 * pk), du), (1, -.1, .1), lerp((.4, 1, .3), (-.55, .75, .2), du), lerp((.2, .2, -1), (.5, .7, .3), du), 16, 6, (12, 4))
    e = dict(pop=(.85 * (1 - du) + .25 * pk,) * 2, brow=.10 - .02 * pk, knit=-.7 * (1 - pk), lid=.1 + 1.0 * du * (1 - pk), open=.14 * (1 - du), look=(.3 * pk, .85 * pk), smile=-.5 * (1 - pk) + .55 * pk, smirk=.3 * pk); it = [Who("laocoon", a, e, t, hair=(0, .1)), swimmers(t, 1.)]
    for sg in (-1, 1):
        P0 = loom(sg, t, 1.); L = [V3(sg * 12.5, G - 9, -33), V3(sg * 10.8, -2, -30), V3(sg * 9.6, 5, -25), V3(sg * 13.0, 11, -19), V3(sg * 13.2, 15.5, -11), V3(sg * (9.4 + .8 * q + .6 * af), 16.2, -4.6), V3(sg * (4.95 + 1.3 * q + .9 * af), 13.6 + .5 * q - .5 * pk, -1.4)]; P = [lerp(p, r, st) for p, r in zip(P0, L)]; f = lerp(nrm(V3(-sg * .62, -.42, .66)), nrm(V3(-sg, -.06 - .5 * pk, .16)), st); f = rot(Z, sg * 9 * q) @ f; it.append(Serpent(P, f, r=1.75, gape=(.5 + .4 * ease(t, .3, .7)) * (1 - .75 * af) + .12 * af, k=1.12, t=t + sg, dazed=t > BONK + .04).obj())
    k = t / dur(17); cam = Cam(V3(-2.2 + 3.0 * k, 3.4 + .6 * k, 37 - 6.5 * ease(t, .5, 1.2)) + jitter(t, [BONK], .55), (0, 6.4, -2), 47, roll=2 - 3 * k)
    def stars(im, cam):
        u = t - BONK
        if u < 0: return im
        im = slashes(im, cam, V3(0, 13.4, .6), u, 14, 4, 1.6, 6.2); im = np.ascontiguousarray(im).astype(np.float32)
        for i in range(8): an = t * 5.5 + i * math.pi / 4; p = V3((7.2 if i % 2 else -7.2) + 3.0 * math.cos(an), 18.6 + .7 * math.sin(an * 1.3), -3 + 2.2 * math.sin(an)); q_ = cam.proj(p[None])[0]; R = .75 * min(1, u * 6) * cam.f / q_[2]; A = np.array([(R * (1 if j % 2 == 0 else .42) * math.sin(j * math.pi / 5 + an), -R * (1 if j % 2 == 0 else .42) * math.cos(j * math.pi / 5 + an)) for j in range(10)]) + q_[:2]; A = np.round(A * 16).astype(np.int32); cv2.fillPoly(im, [A], (.20, .80, 1.), cv2.LINE_AA, 4); cv2.polylines(im, [A], True, (.08, .06, .07), 3, cv2.LINE_AA, 4)
        return im
    return beach_scene(cam, it, t, 33, .75, pre=lambda im, cam: ring_foam(im, cam, [(-11, -31), (11, -31), (-22, -38), (22, -38)], t, 1.), post=stars)

# ---------------------------------------------------------------- 18 "Laocoön grabs an axe."
@shot(18)
def s18(t, c):
    rc = ease(t, .30, .66); up = ease(t, .84, 1.20); hv = spring(t - 1.2, 2.4, 4); k = t / dur(18); a = Act(actor("laocoon"), -1.8, -3.2, 20); a.torso(0, .4 * rc * (1 - up), .9 * rc * (1 - up), (0, 0, 0), (10 + 14 * rc * (1 - up) - 14 * up, 14 * rc * (1 - up), 0), (6 - 8 * up, 10 - 8 * up, -4 * up)); a.stand(.25, .5)
    D0 = nrm(V3(-.60, .80, .0)); A0 = V3(5.6, G + 6.1, 2.6) + D0 * 4.6; tgt = V3(-5.7, 3.9 + .3 * hv, 2.4); h = lerp(A0, tgt, up) + V3(0, 1.6 * math.sin(math.pi * up), .8 * math.sin(math.pi * up)); an_ = math.radians(lerp(-53.1, 84., up)); d = nrm(V3(math.cos(an_), math.sin(an_), .05 * up)); hd0 = lerp(V3(-1.0, 3.4, 1.6), A0 + V3(-.4, .6, .2), rc); at = hd0 if t < .70 else h
    if t < .68: a.hand("R", (0, 0, 0), (1, -.5, -.3), lerp((-.2, .1, 1), (.0, -.25, 1), rc), (.5, .8, .1), 12 + 22 * ease(t, .6, .68), 9 - 6 * ease(t, .6, .68), (6, 2), w=at + V3(-1.1, .9, -1.1) * 1.0)
    else: a.grip("R", h, d, a.F.T @ V3(-.3, .6, -.6), pole=(1, -.5, -.3), world=True)
    a.fist("L", (.22, -.60, .22), (1, -.1, -.6), (-.3, -.6, .6), (.9, .3, .2)); a.done(); ax = axe(h, d, V3(d[0], -d[1], .1) if up < .01 else V3(1, 0, .25), L=9.0, at=.42, k=.86)
    e = dict(knit=.7, brow=.0, lid=.28, look=(.55 * (1 - up) + .05, -.5 * (1 - up) + .1 * up), smile=-.1 + .75 * up, teeth=.75 * up, open=.05 * up, wide=1.05, arch=(0, .4 * up)); stump = [lathe([(0, 0), (4.8, 0), (4.1, 1.6), (3.9, 6.4), (0, 6.4)], "wood", (6.2, G - .1, 2.6), n=30)]
    cam = Cam((4.4 - 5.8 * k, 1.2 + 2.2 * up, 24.5 - .5 * k), (1.1 - 4.0 * up, 1.4 + 4.2 * up, 0), 45, roll=4 - 6 * up)
    def glint(im, cam):
        u = t - 1.22
        if not 0 < u < .28: return im
        im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj((h + d * 4.4 + V3(2.2, .9, .5))[None])[0]; R = 170 * math.sin(math.pi * u / .28)
        for an, l in ((0, 1.), (math.pi / 2, 1.), (math.pi / 4, .45), (-math.pi / 4, .45)): v = np.array([math.cos(an), math.sin(an)]); n_ = np.array([-v[1], v[0]]) * 9; cv2.fillPoly(im, [np.round(np.array([q[:2] + v * R * l, q[:2] + n_, q[:2] - v * R * l, q[:2] - n_]) * 16).astype(np.int32)], (.92, .98, 1.), cv2.LINE_AA, 4)
        return im
    return beach_scene(cam, [Horse((20, -40), -90).obj(blur=2.2), Who("laocoon", a, e, t, hair=(0, .1), group="axe"), Obj(ax, group="axe", lw=1.05), Obj(stump, lw=1.)], t, 22, .95, post=glint)

# ---------------------------------------------------------------- 19 "He chops a door in the belly."
CH = (.14, .64)
DX, DY = -.6, 13.4                                               # where the blade bites
@shot(19)
def s19(t, c):
    wd = max(1 - ease(t, .02, .14), ease(t, .26, .50) * (1 - ease(t, .54, .64))); hit = 1 - wd; op = pop(t, .80, 1.22); st = ease(t, .74, 1.0); q = sum(spring(t - x, 7, 9) for x in CH); a = Act(actor("laocoon"), 5.4, -4.6, -112, 5.2)
    a.torso(0, .4 * hit, -.9 * wd + .8 * hit * (1 - st) - 1.2 * st, (0, 24 * wd - 16 * hit * (1 - st), 0), (-12 * wd + 15 * hit * (1 - st) - 6 * st, 34 * wd - 26 * hit * (1 - st), 0), (-4, -14 * wd + 18 * hit, 0)); a.stand(.15, .4)
    p1 = V3(DX + 6.4, DY - 1.4, wood(DY) + 3.6); p0 = V3(10.0, 17.6, -1.6); p2 = V3(8.6, 8.2, -3.0); h = lerp(lerp(p1, p0, wd), p2, st); d = nrm(lerp(lerp(V3(-1, .16, -.42), V3(.45, .85, .30), wd), V3(.55, .82, .10), st)); a.grip("R", h + d * .9, d, a.F.T @ V3(.3, .8, .5), pole=(1, -.6, -.3), world=True); a.grip("L", h - d * 1.7, d, a.F.T @ V3(.3, .8, .5), pole=(1, -.7, .1), world=True); a.done()
    e = dict(knit=1., teeth=.8, open=.10 + .16 * hit * (1 - st), smile=-.6 + .9 * st, lid=.24, look=(-.1, .2), sweat=.8, brow=.06 * st - .02); hs = Horse((0, Z0), -90, door=op if t > .74 else 0., jolt=.6 * max(0, q)); k = t / dur(19)
    cam = Cam(V3(-10.5 + 4.6 * k, 10.4 + .8 * k, 26.0 - 1.6 * k) + jitter(t, [*CH, 1.12], .34), (2.6, 11.4, -8), 50, roll=-3 + 3.5 * k); at = V3(DX, DY, wood(DY) + .4)
    return beach_scene(cam, [hs.obj(), Who("laocoon", a, e, t, extra=axe(h, d, V3(-.1, -.95, .1) if hit > .5 else V3(-.8, .4, 0), L=8.6, at=.35, k=.84), hair=(.3 * q, .1))], t, 26, .85, post=chain(*[lambda im, cam, x=x, i=i: chips(im, cam, at, t - x, 18, 5 + i, .9, .42) for i, x in enumerate(CH)], *[lambda im, cam, x=x: slashes(im, cam, at, t - x, 10, 2, 1.2, 4.) for x in CH], lambda im, cam: dust(im, cam, [(-3 + 2.5 * i, -5, t - 1.14, i) for i in range(4)], "#f0d6ac")))

# ---------------------------------------------------------------- 20 "Out tumbles Odysseus."
def fall(look, t, t0, x0, x1, z1, yaw, spin, land=None, y0=13.5, s=0.):
    """Someone who drops out of the belly, turning over, from the hatch to a heap on the sand. Returns the pose and how far through the fall it is."""
    u = np.clip((t - t0) / .42, 0, 1); y = y0 - 2 - (y0 - 2 - (G + 2.4)) * u ** 1.8; x, z = lerp((x0, wood(y0) - 1), (x1, z1), u ** .85); a = Act(actor(look), 0, 0, yaw, R=rot(Y, yaw) @ rot(X, spin * (1 - u))); a.o = V3(x, y, z); a.torso(0, 0, 0, (0, 0, 0), (26, 0, 0), (20, 0, 0)); w = t * 16 + s
    for S, sg in (("L", 1), ("R", -1)): a.hand(S, (.55 + .1 * math.sin(w + sg), .35 * math.sin(w * .8 + sg), .55), (1, -.2, -.3), (.6, .5, .6), (.2, .6, -.6), 14, 9, (10, 4)); limb(a, S, (.18, -.45 + .2 * math.sin(w + sg * 2), .55), pitch=20)
    return a, u
def sat(look, x, z, yaw, t, lean=-10, head=(0, 0, 0), k=.96):
    """Down on the knees on the sand, where a tunic hangs as it should."""
    a = Act(actor(look), x, z, yaw); a.sink(k); a.o = a.o * [0, 1, 0] + V3(x, 0, z); a.torso(0, .4, 0, (0, 0, 0), (lean, 0, 0), head); return a.foot("L", .10).foot("R", .10)
def perched(look, x, z, yaw, t, y=3.2, lean=20, head=(0, 0, 0)):
    """Sitting on something y high, feet on the ground."""
    a = Act(actor(look), x, z, yaw); a.torso(0, a.hipy - (G + y + 1.1), -1.0, (0, 0, 0), (lean, 0, 0), head)
    for S, sg in (("L", 1), ("R", -1)): p = V3(x, 0, z) + a.F @ V3(sg * 1.5, 0, 2.6 + .5 * sg); limb(a, S, (0, 0, 0), (.2, .5, 1), yaw=14, w=V3(p[0], a.ank, p[2]))
    return a
LAND = .43
@shot(20)
def s20(t, c):
    hs = Horse((0, Z0), -90, door=1.); k = t / dur(20); it = [hs.obj(group="hatch" if t < .26 else None)]; b = spring(t - LAND, 3.4, 5.)
    if t < LAND: a, u = fall("odysseus", t, .02, -.4, .6, 1.5, 12, -210); e = dict(pop=.9, brow=.11, knit=-.6, open=.45, round=.3, lid=.05); it.append(Who("odysseus", a, e, t, group="hatch" if t < .26 else None))
    else:
        g = ease(t, .66, .90); wv = math.sin((t - .85) * 17) * g; a = sat("odysseus", .6, 5.0, 6, t, 8 - 6 * g + 10 * b, (-4 + 10 * g + 14 * b, 8 * g, 7 * g)); a.hand("L", (.34, -.62 - .1 * b, -.30), (.7, .2, -1), (.4, -.7, -.6), (.2, .7, -.9), 6, 9, (8, 2)); a.hand("R", lerp((.36, -.58, -.26), (.34, .16, .46), g), (1, -.7, -.2), lerp((.4, -.7, -.6), (.10 + .32 * wv, 1, .15), g), lerp((.2, .7, -.9), (.2, .1, -1), g), 10, 8, (10, 4)); e = dict(pop=(.7 * (1 - g),) * 2, lid=.2 + .08 * g, brow=.09, knit=-.45, smile=-.2 + 1.0 * g, teeth=.75 * g, open=.16 * (1 - g) + .05 * g, look=(-.5 * g, .1), sweat=1. * g); it.append(Who("odysseus", a, e, t))
    cam = Cam(V3(-7.5 + 4.6 * k, 6.6 - 5.4 * ease(t, .05, .5), 30.5 - 6.5 * ease(t, .4, 1.1)) + jitter(t, [LAND], .5), (.9, 9.2 - 10.6 * ease(t, .05, .48), -3), 46, roll=-2.5 + 3 * k); pf = [(.6 + 3.2 * math.cos(i * 1.3), 1 + 2.4 * math.sin(i * 1.3), t - LAND - .02 * (i % 3), i) for i in range(8)]
    return beach_scene(cam, it, t, 28, .75, post=lambda im, cam: slashes(dust(im, cam, pf, "#f3dcae"), cam, V3(.6, G + 2, 2.5), t - LAND, 12, 5, 2.4, 6.5))

# ---------------------------------------------------------------- 21 "Then a bellyful of soldiers,"
def heap(t, s=0.):
    """The Greeks in a tangle under the hatch."""
    o = []
    for l, x, z, yaw, R, y in (("bald", -6.6, .6, 40, rot(Y, 70) @ rot(X, 84), 1.9), ("reed_bare", 6.2, -.4, -40, rot(Y, -76) @ rot(X, -84), 1.7)):
        a = Act(actor(l), 0, 0, 0, R=R); a.o = V3(x, G + y, z); w = t * 5 + x; a.torso(0, 0, 0, (0, 0, 0), (12, 6 * math.sin(w), 0), (-14 if y > 1.8 else 24, 12 * math.sin(w * .8), 0))
        for S, sg in (("L", 1), ("R", -1)): a.hand(S, (.50, .30 + .12 * math.sin(w + sg), .45), (1, 0, -.3), (.5, .7, .5), (.2, .4, -.8), 18, 8); limb(a, S, (.16, -.62 + .10 * math.sin(w * 1.3 + sg), .42), pitch=24)
        o.append(Who(l, a, dict(lid=.7 if l == "bald" else .3, knit=-.6, smile=-.5, brow=.05), t, sk="heap" + l))
    return o
@shot(21)
def s21(t, c):
    hs = Horse((0, Z0), -90, door=1.); k = t / dur(21); it = [hs.obj(group="hatch")]; b = spring(t - .38, 3.4, 4.5); a = sat("odysseus", .4, 7.6, 4, t, 4 + 14 * b, (4 + 16 * b, -10 + 26 * ease(t, .8, 1.1), 5)); [a.hand(S, (.36, -.60, -.24), (.7, .2, -1), (.4, -.7, -.6), (.2, .7, -.9), 6, 9, (8, 2)) for S in "LR"]; it.append(Who("odysseus", a, dict(lid=.36, brow=.06, knit=-.6, smile=-.35, look=(.5 * ease(t, .8, 1.1), .3), pop=(.6 * bump(t, .42, .16),) * 2), t))
    falls = (("bald", -.02, -2.2, -6.0, 5.0, 24, -170), ("reed", .12, 1.4, 6.6, 4.6, -26, 200), ("bald", .62, -1., -2.9, 1.0, 10, 190), ("reed_bare", .80, 1., 3.5, .8, -12, -200))
    for i, (l, t0, x0, x1, z1, yw, sp) in enumerate(falls):
        if t < t0: continue
        u = (t - t0) / .42; key = f"f{i}"
        if u < 1: q, _ = fall(l, t, t0, x0, x1, z1, yw, sp, s=i * 2.); it.append(Who(l, q, dict(pop=.8, brow=.1, open=.35, lid=.05), t, sk=key, group="hatch" if u < .55 else None))
        else: q = sat(l, x1, z1, yw, t, 14 + 5 * math.sin(t * 4 + i) + 14 * spring(t - t0 - .42, 3, 5), (16, 14 * math.sin(t * 3 + i), 8 * (-1) ** i), (.96, .90, .60, .52)[i]); [q.hand(S, (.10, .14, .62) if i % 2 else (.30, -.55, .10), (1, -.6, 0), (-.5, .9, .1) if i % 2 else (.2, -.9, .3), (.5, .2, .7), 24, 4) for S in "LR"]; it.append(Who(l, q, dict(lid=.75, knit=-.7, smile=-.5, low=.4), t, sk=key))
    p = Act(actor("laocoon"), -12.4, -1.5, 52); br, dr = idle(p, t); p.torso(br, dr, 0, (0, 0, 0), (-2, 0, 0), (6, -8, -4)); p.stand(.2, .2); hd, d = p.grip("R", (.12, -.10, .34), (.55, .80, -.30), (.8, .2, .4)); p.fist("L", (.30, -.52, .0), (1, -.1, -.8), (-.7, -.4, .3), (.5, .2, 1)); p.done(); it.append(Who("laocoon", p, dict(arch=(.8, 0), brow=.04, lid=.34, smirk=-.5, smile=.25, look=(.5, -.4)), t, extra=axe(hd, d, V3(.8, -.2, .4), L=8.6, at=.25, k=.82)))
    lands = [q[1] + .42 for q in falls]; cam = Cam(V3(3.0 - 3.6 * k, 4.6, 33 + 3.5 * ease(t, .1, 1.0)) + jitter(t, lands, .3), (-1.4, 3.4, -5), 50, roll=2.5 - 3 * k); pf = [(q[3] + 2.4 * math.cos(j * 2.1), q[4] + 1.4 * math.sin(j * 2.1), t - q[1] - .42, j + 4 * i) for i, q in enumerate(falls) for j in range(3)]
    return beach_scene(cam, it, t, 34, .7, post=lambda im, cam: dust(im, cam, pf, "#f3dcae"))

# ---------------------------------------------------------------- 22 "cramped, starving, and very embarrassed."
@shot(22)
def s22(t, c):
    emb = ease(t, 1.38, 1.72); k = t / dur(22); sc = math.sin(t * 15) * (1 - emb); o = Act(actor("odysseus_bare"), 0, 1.2, 4); o.torso(.1 * math.sin(t * 2), .3 + .5 * emb, 0, (0, 0, 0), (6 + 8 * emb, 0, 0), (6 + 10 * emb, 10 - 22 * emb, 5)); o.stand(.2, .2); p = o.p.solve().at("head", (-.55, 1.42, -.05)); q = o.p.at("head", (-.36, .34, 1.62)); w = lerp(p + V3(-.8 + .28 * sc, .1, .3), q + o.F @ V3(-.75, -.95, .30), emb)
    o.hand("R", (0, 0, 0), (1, .2, .1), lerp((-.80, -.15, -.35), (-.42, .95, -.05), emb), lerp((.2, 1, .3), (.3, .1, 1), emb), 24 - 12 * emb, 4 + 6 * emb, (12, 4), w=w); o.p.solve(); hx, hd = o.grip("L", (-.06, -.62, .34), (.3, -1, .15), (1, .2, .1)); o.done(); e = dict(lid=.32 + .2 * emb, look=(-.6 + 1.2 * emb, -.15 - .4 * emb), brow=.06, knit=-.7, smile=.55 - .25 * emb, teeth=.5 * (1 - emb), smirk=.2, sweat=1.)
    b = Act(actor("bald"), -6.5, -3.4, 24); st = ease(t, .02, .32) * (1 - ease(t, .8, 1.2)); b.torso(0, .3, 0, (0, 0, 0), (-4 - 17 * st, 8 * math.sin(t * 5), -8 * st), (4 - 16 * st, 14, -8)); b.stand(.25, .2)
    for S in "LR": b.hand(S, (.12, -.60, -.28), (1, .1, -.8), (-.55, -.5, -.3), (.4, .1, -1), 20, 4, (14, 6))
    r = Act(actor("reed_bare"), 6.4, -3.0, -22); hu = ease(t, .55, .8) * (1 - .5 * ease(t, 1.4, 1.7)); r.torso(0, .3 + .5 * hu, 0, (0, 0, 0), (4 + 17 * hu + 2 * math.sin(t * 9) * hu, 0, 0), (4 - 6 * hu, 0, 9 * hu)); r.stand(.1, .2); [r.hand(S, (-.26, -.52 + (.10 if S == "L" else 0), .36), (1, -.5, 0), (-.95, .1, .2), (.1, .2, 1), 22, 4, (14, 5)) for S in "LR"]
    lp = Act(actor("laocoon"), -5.0, -11.5, 10, 3.6); lp.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (2 + 3 * math.sin(t * 8), 0, 0)); lp.stand(.2); [lp.fist(S, (.30, -.52, .0), (1, -.1, -.8), (-.7, -.4, .3), (.5, .2, 1)) for S in "LR"]; lp.done()
    it = [Horse((13, -38), -90, door=1.).obj(blur=2.), Who("laocoon", lp, dict(arch=(.7, 0), smirk=.4, smile=.4, lid=.36), t, blur=1.2), Who("bald", b, dict(lid=.62 + .4 * st, knit=-.7, teeth=.6 * st, smile=-.6), t, blur=.8), Who("reed_bare", r, dict(lid=.42, knit=-1., brow=.05, smile=-.7, look=(.3, .3 * (1 - hu)), low=.5), t, blur=.8), Who("odysseus_bare", o, e, t, extra=helm_held(hx, hd))]
    cam = Cam((-3.4 + 4.6 * k, 4.4, 27.0 - 2.0 * k - 3.0 * emb), (-.2 + .2 * emb, 3.5 + .5 * emb, 0), 45, roll=-2 + 3 * k); return beach_scene(cam, it, t, 25, .85)
def helm_held(h, d):
    """His helmet, carried by the rim."""
    u = nrm(V3(.16, -.92, -.36)); c = h + V3(.9, -.6, .9); e1 = nrm(np.cross(u, Z)); R = np.stack([e1, u, np.cross(e1, u)], 1); m = lathe([(1.55, -.6), (1.6, 0), (1.45, .7), (1.0, 1.35), (.45, 1.7), (0, 1.8)], "tusk", c, n=40, R=R)
    def pt(a): y = a[:, 2] * 5; k = np.floor(y); an = np.arctan2(a[:, 0], a[:, 1]) * 2.6 + .5 * (k % 2) + .22 * np.sin((y % 1) * np.pi) * np.where(k % 2, 1, -1); return np.where((np.abs((an % 1) - .5) > .42) | ((y % 1) < .14), ID["leather_d"], ID["tusk"])
    m.paint = pt; m.edges = [ID["leather_d"]]; return [m, lathe([(0, -.42), (1.46, -.42), (1.46, -.44), (0, -.44)], "tar", c, n=40, R=R)]

# ---------------------------------------------------------------- 23 "The trick is dead."
@shot(23)
def s23(t, c):
    k = t / dur(23); dn = ease(t, .10, .34); q = spring(t - .34, 3.2, 5); a = Act(actor("laocoon"), 0, 0, 14); a.torso(0, 0, 0, (0, 0, 0), (-4, -6, 0), (-9 + 3 * q, -10, 8)); a.stand(.2); h, d = a.grip("R", lerp((.30, .10, .44), (.12, -.10, .44), dn), lerp((-.2, 1, .1), (-.30, .72, -.62), dn), lerp((.6, .2, -.6), (.6, .1, .7), dn)); rest(a, "L"); a.done(); e = dict(lid=.40 + .75 * bump(t, .62, .07), arch=(0, .9), brow=.02, smirk=.55, smile=1., teeth=.5, open=.05, squint=(.12, .12), look=(.05, .02))
    cam = Cam((-1.8 + 1.2 * k, 6.5, 18.2 - 2.4 * k), (.1, 6.0, 0), 42, roll=-2.5 + 2 * k); return beach_scene(cam, [Horse((14, -38), -96, door=1.).obj(blur=2.4), Who("laocoon", a, e, t, extra=axe(h, d, V3(.9, .1, .3), L=9.2, at=.30, k=.86), hair=(.10 * math.sin(t * 3), .1))], t, 16, 1.1)

# ---------------------------------------------------------------- 24 "The Greeks sail home with nothing."
@shot(24)
def s24(t, c):
    k = t / dur(24); bob = math.sin(t * 2.6); s = Ship((3.0 + 4.5 * k, -20 - 3 * k), 118, 1.25, t, sail=.8, oars=t * .62, pitch=1.6 * bob, roll=1.4 * math.cos(t * 2.2), water=G + .4 * bob); it = []
    def crew(l, x, z, yaw, y=.4): p = s.w((x, y, z)); q = Act(actor(l), p[0], p[2], 118 + yaw, lift=p[1] - G); return q
    o = crew("odysseus_bare", -1.9, -12.4, -100, .6); o.torso(.05 * bob, .3, .4, (0, 0, 0), (20, 0, 0), (12, -8 + 4 * bob, 12)); o.stand(.1); [o.hand(S, (-.16 if S == "L" else .06, -.34, .52), (1, -.5, 0), (-.9, .2, .4), (.1, 1, .3), 24, 3) for S in "LR"]; p_ = o.p.solve().at("head", (-.6, -.55, .95)); o.fist("R", (0, 0, 0), (1, -.8, .2), (-.1, 1, -.1), (.8, .2, .4), w=p_ - o.F @ V3(0, 1.1, 0)); it.append(Who("odysseus_bare", o, dict(lid=.62, knit=-.9, brow=.03, smile=-.8, look=(.2, -.5), low=.5), t, group="ship"))
    for i, (l, z) in enumerate((("bald", -5.5), ("reed", 3.4), ("bald", 9.5), ("reed_bare", 14.))): u = math.sin(2 * math.pi * t * .62); q = crew(l, .4, z, 180, -.2); q.torso(0, 5.4, .5 * u, (0, 0, 0), (12 + 14 * u, 0, 0), (10, 0, 0)); q.stand(.2); [q.fist(S, (-.05, -.35 + .1 * u, .55 + .22 * u), (1, -.4, -.3), (-.1, .1, 1), (.2, 1, 0)) for S in "LR"]; it.append(Who(l, q, dict(lid=.6, knit=-.6, smile=-.6), t, sk=f"row{i}", group="ship"))
    cam = Cam((-14 + 3 * k, 5.4, 13.5 + 1.5 * k), (-7.0 + 3.4 * k, 6.6, -14), 48, roll=2.5 * math.sin(t * 1.4)); im = lambda cam: sea().render(cam, focus=34, blur=.55, t=t)
    return dict(cam=cam, bg=im, items=[s.obj(group="ship"), *it, Obj(gull(V3(-7 + 7 * t, 21 + 1.2 * math.sin(t * 2), -26), 100, t, 1.6), shadow=False)], light=DAY, shadow=dict(blur=9, dark=.30, col="#12304a"), pre=lambda im, cam: wake(im, cam, s, t))
def gull(p, yaw, t, k=1., land=0., fold=0.):
    """A sea gull. land 0..1 lowers the feet and folds the wings by `fold`."""
    R = rot(Y, yaw) @ rot(X, -14 * land); w = lambda q: np.asarray(p, float) + (np.asarray(q, float) * k) @ R.T; o = [loft([w(q) for q in ((0, .1, -1.9), (0, .1, -1.0), (0, 0, 0), (0, .2, .9), (0, .55, 1.35), (0, .6, 1.7))], np.array([.12, .38, .52, .42, .30, .08]) * k, np.array([.06, .34, .48, .42, .30, .10]) * k, "white", 16), loft([w((0, .56, 1.62)), w((0, .46, 2.15))], [.13 * k, .02], [.12 * k, .02], "gold", 8)]; fl = math.sin(t * 13) * (1 - fold)
    for sg in (-1, 1): a = np.array([(sg * .35, .25, .5), (sg * (1.7 - 1.0 * fold), .3 + 1.0 * fl * (1 - fold), .7 - .3 * fold), (sg * (3.6 - 2.9 * fold), .2 + 1.3 * fl + .1, -.2 - 1.4 * fold)]); b = a + [(0, 0, -1.2), (0, 0, -1.2), (sg * .2, 0, -.6)]; V = np.array([w(q) for q in np.r_[a, b]]); T = np.array([[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4]]); m = Mesh(V, T, np.array([ID["marble_d"], ID["marble_d"], ID["hair_l"], ID["marble_d"]]), "prop", two_sided=True); o.append(m)
    if land > .3: o += [tube([w((s_ * .2, -.4, 0)), w((s_ * .22, -1.15, .05))], .06 * k, "gold", n=6) for s_ in (-1, 1)]
    return o

# ---------------------------------------------------------------- 25 "Priam throws a feast."
def table(x0=-17, x1=17, z=5.0, d=5.5, y=8.0):
    top = box(((x0 + x1) / 2, G + y, z), (x1 - x0, .9, d), "pine_d"); cl = box(((x0 + x1) / 2, G + y - .9, z), (x1 - x0 + .5, 2.9, d + .5), "linen"); cl.paint = lambda a: np.where((np.round(a[:, 2]) < 4) & (a[:, 1] < .24) & (a[:, 1] > .10), ID["crimson"], ID["linen"]); cl.edges = [ID["crimson"]]; return [cl]
def food(z=5.0, y=8.6, sp=((-11, "pig"), (-4.6, "grapes"), (1.2, "bread"), (6.5, "figs"), (12, "jar"))):
    o = []; Y0 = G + y
    for x, w in sp:
        if w == "pig": o += [lathe([(0, 0), (3.1, 0), (3.6, .45), (3.3, .5), (0, .3)], "bronze", (x, Y0, z), n=30), loft([V3(x + q, Y0 + 1.55, z) for q in (-2.6, -1.8, 0, 1.4, 2.3, 3.0, 3.5)], [.2, 1.1, 1.45, 1.25, .95, .62, .45], [.2, 1.0, 1.3, 1.15, .9, .58, .42], "rust", 22), ball2((x + 3.75, Y0 + 1.45, z + .1), .42, "crimson"), *[loft([V3(x + q, Y0 + 2.2, z + .55), V3(x + q + .2, Y0 + 2.95, z + .8)], [.35, .05], [.25, .05], "rust", 8) for q in (2.2,)]]
        if w == "grapes": r = np.random.default_rng(3); o += [lathe([(0, 0), (.9, 0), (.35, .4), (.35, 1.1), (2.3, 1.9), (2.1, 1.95), (0, 1.3)], "gold", (x, Y0, z), n=30)] + [ball2((x + r.normal(0, .85), Y0 + 2.2 + .55 * (i // 9) + r.uniform(0, .2), z + r.normal(0, .6)), .46, "grape") for i in range(24)]
        if w == "bread": o += [ball2((x + q, Y0 + .75 + e, z + f), 1.0, "bread", (1.35, .72, 1.)) for q, e, f in ((-1.2, 0, 0), (1.3, 0, .4), (.1, 1.0, .1))]
        if w == "figs": o += [lathe([(0, 0), (1.9, 0), (2.3, .7), (2.1, .75), (0, .4)], "clay2", (x, Y0, z), n=28)] + [ball2((x + 1.1 * math.cos(i * 1.05), Y0 + 1.0, z + .9 * math.sin(i * 1.05)), .55, "fig_") for i in range(6)] + [ball2((x, Y0 + 1.6, z), .55, "crimson")]
        if w == "jar": o += [lathe([(0, 0), (.9, 0), (1.7, 1.6), (1.75, 2.9), (.8, 4.1), (.75, 4.9), (1.05, 5.3), (0, 5.2)], "clay2", (x, Y0, z), n=30), lathe([(1.74, 2.2), (1.8, 2.5), (1.76, 2.8)], "azure_d", (x, Y0, z), n=30)]
    return o
def ball2(c, r, col, sq=(1, 1, 1)): m = lathe([(r * math.sin(a), r * math.cos(a)) for a in np.linspace(.02, 3.12, 9)], col, n=16); m.V = m.V * sq + np.asarray(c, float); return m
def feaster(l, x, z, yaw, t, s=0., cup=True, **k):
    a = Act(actor(l), x, z, yaw); w = t * 6.5 + s; b = abs(math.sin(w / 2)); up = k.pop("up", 1.); a.torso(.15 * math.sin(w / 2), .2 - .15 * b, 0, (0, 0, 0), (-4, 0, 3 * math.sin(w / 2)), (-7, 5 * math.sin(w / 2 + 1), 3 * math.sin(w / 2))); a.stand(.1); h, d = a.grip("R", (.30, lerp(-.2, .50 + .08 * math.sin(w), up), .42), (.12 * math.sin(w), 1, .06), (.7, .2, -.4)); a.hand("L", (.34, .20 + .1 * math.sin(w + 1), .48) if k.pop("both", False) else (.12, -.50, .46), (1, -.5, -.2), (.1, 1, .2) if up > 2 else (-.4, .3, .9), (.3, .1, -1) if up > 2 else (.3, 1, 0), 24, 5); a.done(); return Who(l, a, dict(dict(open=.34 + .16 * math.sin(w), teeth=.6, smile=1., squint=(.14, .14), brow=.05), **k.pop("e", {})), t, extra=goblet(h + d * .8, d, 1.05), grade=HALL_G, sk=f"feast{l}{x:.0f}", **k)
@shot(25)
def s25(t, c):
    k = t / dur(25); up = pop(t, .05, .34); a = Act(actor("priam"), 0, -.5, 2); q = spring(t - .34, 3, 5); a.torso(0, .1 - .2 * up, 0, (0, 0, 0), (-7 * up, 0, 0), (-12 * up, 0, 4)); a.stand(.1); h, d = a.grip("R", lerp((.10, -.25, .50), (.32, .68 + .05 * q, .34), up), (.10 * q, 1, .05), (.7, .2, -.4)); a.hand("L", lerp((.1, -.4, .5), (.55, .22 + .05 * q, .44), up), (1, -.6, -.2), (.7, .6, .4), (-.2, .3, -1), 14, 7); a.done()
    it = [Who("priam", a, dict(open=.50, teeth=.55, smile=1., squint=(.12, .12), brow=.06), t, extra=goblet(h + d * .8, d, 1.35), grade=HALL_G), feaster("lady", -8.4, -2.0, 18, t, 1.), feaster("walrus", 8.8, -2.2, -18, t, 2.), feaster("townsboy", -14.6, -5, 28, t, 3.), feaster("aunty", 14.8, -5, -28, t, 4.), Obj(table() + food(), at=V3(0, G + 8, 5.), grade=HALL_G)]
    cam = Cam((-3.6 + 4.2 * k, 6.6 - .4 * k, 31.5 - 2.4 * k), (-.3 + .5 * k, 5.0, 0), 45, roll=-2 + 2.5 * k); return hall_scene(cam, it, t, 32, .7)

# ---------------------------------------------------------------- 26 "Now the twist."
@shot(26)
def s26(t, c):
    k = t / dur(26); ln = ease(t, .02, .34); q = spring(t - .34, 3, 5); a = Act(actor("laocoon"), 0, 0, 6); a.torso(0, .4 * ln, 1.7 * ln, (4 * ln, 0, 0), (4 + 13 * ln, -6, 0), (-6 - 3 * ln + 3 * q, 4, 8 * ln)); a.stand(.2, .5); a.hand("R", lerp((.16, -.5, .4), (.30, .30 + .05 * q, .50), ln), (1, -.7, -.2), lerp((-.2, -.2, 1), (.02, 1, .16), ln), (.25, .1, -1), (2, 64, 68, 72), 1, (40, 28)); rest(a, "L"); e = dict(lid=.24, arch=(0, 1.), brow=.05, look=(0, .02), smirk=.55, smile=.8, squint=(.12, .06))
    it = [folk("lady", -8, -14, 20, t, "cheer", 1., nospear=True, blur=2.4, grade=HALL_G), folk("walrus", 8, -15, -20, t, "cheer", 2., nospear=True, blur=2.4, grade=HALL_G), Who("laocoon", a, e, t, grade=HALL_G)]; cam = Cam((.6 - 1.2 * k, 6.7, 23.5 - 2.0 * k), (-1.2, 5.7, 0), 42, roll=2 - 3 * k); return hall_scene(cam, it, t, 17, 1.)

# ---------------------------------------------------------------- 27 "In the legend, one prince escapes the burning city. Aeneas."
@shot(27)
def s27(t, c):
    v = 15.5; stop = 2.30; tt = min(t, stop) + max(0, t - stop) * .35; d = v * tt; yaw = 16; z0 = -36.; fl = .5 + .5 * math.sin(t * 17) * math.sin(t * 7.3); lb = ease(t, .9, 1.15) * (1 - ease(t, 1.6, 1.85)); ln = ease(t, stop, 2.75); f = rot(Y, yaw) @ Z; a = run(actor("aeneas"), d, -9.5, z0, yaw, step=11.5, lean=17, head=(-4, -46 * lb, 0)); P = V3(-9.5, 0, z0) + f * d
    e = dict(knit=.35 - 1.0 * lb, brow=.03 + .05 * lb, lid=.18, look=(-.5 * lb, .05), smile=-.25, sweat=1.); it = [Who("aeneas", a, e, t, grade=tuple(np.array(FIRE_G) * [1., 1.08, 1.10] * (.92 + .10 * fl)), cloak_=dict(lift=.72, length=9.5), sdir=(-.4, .7, .8))]
    for i, (l, x, z, s) in enumerate((("townsman", 4.5, -33, .3), ("lady", 10, -36, .9))): q = run(actor(l), d * .72 + i * 7, x, z, 4 + 8 * i, step=9., lean=14, phase=s); it.append(Who(l, q, dict(knit=-.9, brow=.07, lid=.12, pop=.3, smile=-.4), t, grade=tuple(np.array(FIRE_G) * .82), blur=1.1))
    cam = Cam(P * [.75, 0, 1] + V3(4.6 - 2.4 * ln, 3.0 + 2.2 * ln, 25.5 - 6.0 * ln) + shake("INVESTIGATION", t * 1.6)[0] * .7, P * [.85, 0, 1] + V3(-.2, 3.8 + 1.0 * ln, 0), 46, roll=-3 + 2 * math.sin(t * 2.)); return troy_scene(cam, it, t, 27, .7, "fire", post=lambda im, cam: embers(im, cam, t, 120, 4, (P[0] - 24, P[0] + 24, P[2] - 34, P[2] + 18), 30, .13))

# ---------------------------------------------------------------- 28 "He sails to Italy, and his children's children found Rome."
RISE = [1.05, 1.32, 1.58, 1.80, 1.98, 2.12, 2.26]
@shot(28)
def s28(t, c):
    k = t / dur(28); bob = math.sin(t * 2.4); m = ease(t, 0, 2.4); s = Ship((-15 + 3.4 * t, 1 - 3 * m), 108, .95, t, sail=1., oars=t * .55, cols=("saffron", "crimson"), pitch=1.4 * bob, water=G + .35 * bob); pt = ease(t, .42, .70); p = s.w((0, 1.6, 13.0)); a = Act(actor("aeneas"), p[0], p[2], 112, lift=p[1] - G); a.torso(0, 0, 0, (0, -14, 0), (-3, -14, 0), (-6, -8 + 14 * pt, 0)); a.stand(.2, .3); a.hand("L", lerp((.22, -.8, .2), (.42, .30, .82), pt), (1, -.4, -.2), lerp((0, -1, .3), (.3, .25, 1), pt), (.2, 1, -.1), (3, 62, 68, 72) if pt > .5 else 24, 2, (34, 22)); rest(a, "R"); it = [s.obj(grade=LEG_G, group="ship"), Who("aeneas", a, dict(lid=.25, smile=.3, look=(.2, .1)), t, grade=LEG_G, group="ship", cloak_=dict(lift=.35, length=8))]
    up = lambda i: max(0., pop(t, RISE[i], RISE[i] + .30, .3)); L = crossing(); cam = Cam((1.0 + 3.5 * k, 6.0 + 6.0 * m, 33 + 2 * m), (-.5 + 3.5 * k, 8.2 + 3.4 * m, -20), 49, roll=-2 + 2.5 * k)
    def glow_(im, cam):
        u = ease(t, 2.36, 2.60)
        if u <= 0: return im
        lay = np.zeros((H // 8, W // 8), np.float32); q = cam.proj(V3(-14, G + 32, -118)[None])[0]; yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; g = np.exp(-(((xx - q[0]) / 620) ** 2 + ((yy - q[1]) / 420) ** 2)) * .34 * u; return np.clip(im + cv2.resize(g, (W, H))[..., None] * np.array([.35, .75, 1.], np.float32), 0, 1)
    pf = lambda im, cam: puff(im, cam, [(L.spot(i)[0] + V3(6 * sg, 2, 8), (t - RISE[i]) / .5, 5.5, i * 3 + sg) for i in range(7) for sg in (-1, 1)], "#ffe3b8")
    return dict(cam=cam, bg=lambda cam: glow_(L.render(cam, focus=60, blur=.45, t=t, up=up), cam), items=it, light=(-.5, .5, .5), shadow=dict(blur=9, dark=.30, col="#241f45"), pre=lambda im, cam: wake(pf(im, cam), cam, s, t))

# ---------------------------------------------------------------- 29 "No fire. No escape. No Aeneas in Italy."
@shot(29)
def s29(t, c):
    k = t / dur(29); br_ = .37, 1.95; bite = max(bump(t, .55, .16), bump(t, 1.95, .16)); ch = math.sin(t * 17) * (1 - bite); sh = math.sin((t - 1.40) * 13) * ease(t, 1.40, 1.5) * (1 - ease(t, 1.75, 1.9)); slap = bump(t, .98, .07) + bump(t, 2.30, .07); sp = spring(t - .98, 4, 5) + spring(t - 2.3, 4, 5); a = Act(actor("aeneas"), -2.6, 0, 10); a.torso(0, .2, .3 * sp, (0, 0, 0), (8 + 6 * sp, 0, 0), (6 + 5 * bite + 5 * sp, 6 + 14 * sh, 3)); a.stand(.1); mth = a.p.solve().at("head", (0, -.42, 1.25)); g = lerp(mth + a.F @ V3(-3.3, -4.4, 2.4), mth + a.F @ V3(-2.9, -2.0, 1.5), bite); d = nrm(lerp(V3(-.12, .98, .10), V3(.74, .66, -.10), bite)); a.grip("R", g, a.F @ d, V3(-.2, -.2, 1), pole=(1, -.8, .1), world=True); hx, hd = a.grip("L", (.24, -.34, .60), (0, 1, .05), (.7, .2, -.4)); a.done()
    e = dict(open=.42 * bite, teeth=.5 * bite, puff=.9 * (1 - bite) * (t > .7), jawx=.09 * ch * (t > .7), smile=.55 * (1 - bite), lid=.30, brow=.05, look=(-.3 * bite + .3, -.2 * bite)); pr = Act(actor("priam"), 5.6, -2.0, -26); w = t * 11; pr.torso(.1 * math.sin(w), .1, .1, (0, 0, 0), (-5 + 8 * slap, -12 * slap, 0), (-13 + 4 * math.sin(w), 0, 5)); pr.stand(.1); pr.hand("R", lerp((.30, .22, .44), (.46, .16, .62), min(1, slap)), (1, .1, -.3), lerp((.5, .5, .7), (.9, -.1, .5), min(1, slap)), (-.1, 1, .2), 12, 6); h2, d2 = pr.grip("L", (.26, -.10, .52), (0, 1, .05), (.7, .2, -.4)); pr.done()
    it = [Who("aeneas", a, e, t, extra=leg_of_meat(g + a.F @ d * 1.5, a.F @ d, .72) + goblet(hx + hd * .8, hd, 1.05), grade=HALL_G, cloak_=dict(length=9)), Who("priam", pr, dict(open=.40 + .15 * math.sin(w), teeth=.6, smile=1., squint=(.2, .2), lid=.4, brow=.04), t, extra=goblet(h2 + d2 * .8, d2, 1.1), grade=HALL_G), feaster("lady", -9.6, -7, 22, t, 1., blur=1.2), feaster("lanky", 12.6, -8.5, -24, t, 2., blur=1.2), Obj(table(z=5.4) + food(5.4, sp=((-10.5, "grapes"), (4.6, "pig"), (-4.6, "bread"), (11, "jar"))), at=V3(0, G + 8, 5.4), grade=HALL_G)]
    cam = Cam((-3.2 + 3.4 * k, 6.4, 30.5 - 2.4 * k), (1.0 - .6 * k, 5.2, 0), 45, roll=2 - 3 * k); return hall_scene(cam, it, t, 24, .85)

# ---------------------------------------------------------------- 30 "So no Rome."
GO = .47
@shot(30)
def s30(t, c):
    k = t / dur(30); L = italy("day"); off = [GO + d for d in (0., .05, .02, .08, .04, .10, .0)]; up = lambda i: 1. if t < off[i] else 0.; cam = Cam((-4 + 5 * k, 15.5 - 1.5 * k, 26 - 7 * k), (1, 9.5, -80), 47, roll=-1.5 + 2 * k); pf = [(L.spot(i)[0] + V3(5.5 * sx, L.spot(i)[1] * .40 * sy, 8), (t - off[i] + .06) / .62, 8.5, i * 5 + j) for i in range(7) for j, (sx, sy) in enumerate(((-1, .5), (1, .6), (0, 1.35)))]
    return dict(cam=cam, bg=lambda cam: puff(L.render(cam, focus=90, blur=.4, t=t, up=up), cam, pf, "#fffaf0"), items=[Obj(gull(V3(-16 + 30 * t, 19 + 2 * t, -26), 80, t, 1.5), shadow=False)], light=DAY)

# ---------------------------------------------------------------- 31 "No Caesar."
@shot(31)
def s31(t, c):
    PF = .44; sc = ease(t, .20, .32); a = Act(actor("caesar"), 0, 0, -12 + 10 * sc); a.torso(0, 0, 0, (0, 0, 0), (-4, 0, 0), (-10 + 12 * sc, 14 - 12 * sc, 0)); a.stand(.1); a.hand("R", lerp((-.10, -.30, .46), (.30, .20, .50), sc), (1, -.6, -.2), lerp((-.9, .2, .3), (.2, 1, .2), sc), lerp((.1, .3, 1), (.2, .1, -1), sc), 18, 3 + 5 * sc, (12, 4)); rest(a, "L"); e = dict(lid=.48 - .4 * sc, arch=(0, .8 * (1 - sc)), smirk=.4 * (1 - sc), pop=(.95 * sc,) * 2, brow=.12 * sc, open=.42 * sc, round=.4 * sc, look=(-.1, -.3 * sc)); it = [Who("caesar", a, e, t)] if t < PF else []
    pf = [(V3(x, y, 1.5), (t - PF + .05) / .36, s * .55, i) for i, (x, y, s) in enumerate(((0, 6.5, 5.2), (-3.2, 2.0, 4.6), (3.2, 2.2, 4.6), (0, -2.5, 5.2), (-2.6, 8.8, 3.4), (2.8, 8.4, 3.2)))]; k = t / dur(31); cam = Cam((-1.2 + 1.4 * k, 6.2, 19.5 - 2 * k), (0, 5.4, 0), 43, roll=2 - 3 * k); L = italy("day")
    def fall_leaf(im, cam):
        u = t - PF - .02
        return stage(im, cam, [Obj([moved(laurel_flat(), rot(Z, 40 * math.sin(u * 9)) @ rot(X, 60), V3(.6 * math.sin(u * 7), 7.6 - 26 * u * u, 2.0))], shadow=False)], {}) if u > 0 else im
    return dict(cam=cam, bg=lambda cam: L.render(cam, focus=18, blur=.9, t=t, up=lambda i: 0.), items=it, light=DAY, shadow=SHD, post=lambda im, cam: fall_leaf(puff(im, cam, pf, "#fffaf0"), cam))
def laurel_flat():
    o = []
    for i in range(20): a = i * 2 * math.pi / 20; c = V3(1.25 * math.sin(a), 0, 1.35 * math.cos(a)); d = nrm(V3(math.cos(a), .5 * (-1) ** i, -math.sin(a))); n = nrm(c); s = np.cross(d, n); o.append(Mesh(np.array([c, c + d * .3 + s * .15, c + d * .3 - s * .15, c + d * .7]), np.array([[0, 1, 2], [1, 3, 2]]), np.full(2, ID["laurel" if i % 2 else "laurel_d"]), "prop"))
    return join(o)

# ---------------------------------------------------------------- 32 "No Latin. No July. No August."
@functools.lru_cache(None)
def letters(text, w=1400, h=520):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); lines = text.split("|"); s = 330 if len(lines) == 1 else 190
    while True:                                                  # Roman capitals cut from plain strokes, so no font is needed
        k = s; L = [sum(GLYPH[c][0] for c in l) * k + .24 * k * (len(l) - 1) for l in lines]
        if max(L) < w * .82 and len(lines) * k * 1.24 < h * .95: break
        s *= .94
    for j, l in enumerate(lines):
        x = (w - L[j]) / 2; y0 = h / 2 - len(lines) * k * .62 + j * k * 1.24 + k * .12
        for ch in l:
            gw, st = GLYPH[ch]
            for q in st: d.line([(x + a * gw * k, y0 + b * k) for a, b in q], fill=255, width=int(.13 * k), joint="curve"); [d.rectangle([x + a * gw * k - .11 * k, y0 + b * k - .035 * k, x + a * gw * k + .11 * k, y0 + b * k + .035 * k], fill=255) for a, b in (q[0], q[-1]) if b in (0, 1)]
            x += (gw + .24) * k
    return np.asarray(im) > 127
arc = lambda cx, cy, rx, ry, a0, a1, n=12: [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
GLYPH = {" ": (.30, []), "I": (.10, [[(.5, 0), (.5, 1)]]), "V": (.72, [[(0, 0), (.5, 1)], [(.5, 1), (1, 0)]]), "L": (.50, [[(0, 0), (0, 1)], [(0, 1), (1, 1)]]), "S": (.50, [arc(.5, .26, .46, .24, -30, -270) + arc(.5, .74, .46, .24, -90, 150)]), "E": (.50, [[(0, 0), (0, 1)], [(0, 0), (1, 0)], [(0, .5), (.8, .5)], [(0, 1), (1, 1)]]), "N": (.70, [[(0, 1), (0, 0)], [(0, 0), (1, 1)], [(1, 1), (1, 0)]]), "D": (.66, [[(0, 0), (0, 1)], [(0, 0), (.3, 0)] + arc(.3, .5, .68, .5, -90, 90) + [(0, 1)]]), "C": (.66, [arc(.55, .5, .52, .5, -40, -320, 18)]), "A": (.72, [[(0, 1), (.5, 0)], [(.5, 0), (1, 1)], [(.2, .66), (.8, .66)]]), "G": (.68, [arc(.55, .5, .52, .5, -40, -340, 18) + [(1.04, .55), (.7, .55)]]), "T": (.62, [[(0, 0), (1, 0)], [(.5, 0), (.5, 1)]])}
SLABS = (("VENI VIDI VICI", 7.6, .14), ("IVLIVS", 0., .75), ("AVGVSTVS", -7.6, 1.42))
@functools.lru_cache(None)
def shards_of(j):
    """A slab cut into pieces: polygons in slab units."""
    from scipy.spatial import Voronoi
    r = np.random.default_rng(20 + j); W_, H_ = 8.6, 3.1; p = np.c_[r.uniform(-W_, W_, 15), r.uniform(-H_, H_, 15)]; m = [p] + [p * [sx, sy] + [ox, oy] for sx, sy, ox, oy in ((-1, 1, 2 * W_, 0), (-1, 1, -2 * W_, 0), (1, -1, 0, 2 * H_), (1, -1, 0, -2 * H_))]; v = Voronoi(np.concatenate(m)); return [v.vertices[v.regions[v.point_region[i]]] for i in range(15)], p
def slab(j, t, y):
    """Tablet j. It cracks on its word and drops in pieces."""
    text, _, t0 = SLABS[j]; G_ = letters(text); P, cen = shards_of(j); o = []; r = np.random.default_rng(j); u = t - t0 - (.24 if j == 0 else .10)
    def pt(a):
        q = np.where(a[:, 2] > .5, 1, 0); xi = np.clip(((a[:, 0] / 8.6 * .5 + .5) * G_.shape[1]).astype(int), 0, G_.shape[1] - 1); yi = np.clip(((.5 - a[:, 1] / 3.1 * .5) * G_.shape[0]).astype(int), 0, G_.shape[0] - 1); id = np.where(G_[yi, xi], ID["crimson_d"], ID["marble"]); b = (np.maximum(np.abs(a[:, 0]) / 8.6, 0) > .955) | (np.abs(a[:, 1]) / 3.1 > .90); id[b] = ID["marble_d"]; id[q == 0] = ID["marble_d"]; return id
    for i, (poly, c) in enumerate(zip(P, cen)):
        n = len(poly); a = np.arctan2(poly[:, 1] - c[1], poly[:, 0] - c[0]); poly = poly[np.argsort(a)]; V = np.r_[np.c_[poly, np.full(n, .8)], np.c_[poly, np.full(n, -.8)], [[c[0], c[1], .8]]]; A = np.r_[np.c_[poly, np.ones(n)], np.c_[poly, np.zeros(n)], [[c[0], c[1], 1]]]; V = np.r_[V, V[:n]]; A = np.r_[A, np.c_[poly, np.zeros(n)]]; T = [[2 * n, k, (k + 1) % n] for k in range(n)]; m0 = 2 * n + 1
        for k in range(n): q = (k + 1) % n; T += [[m0 + k, n + k, n + q], [m0 + k, n + q, m0 + q]]
        crack = np.clip((t - t0) / .10, 0, 1); off = np.r_[(c * .035) * crack, 0]
        if u > 0: dl = .05 * (1 - (c[1] + 3.1) / 6.2) * 0 + .02 * i % .05; w = max(0, u - dl); v = V3(c[0] * r.uniform(.4, 1.0), r.uniform(0, 5), r.uniform(1, 8)); off = off + v * w + V3(0, -42, 0) * w * w; R = rot(nrm(r.normal(0, 1, 3)), r.uniform(-260, 260) * w)
        else: R = np.eye(3); [r.uniform() for _ in range(3)]; r.normal(0, 1, 3); r.uniform()
        cc = np.r_[c, 0]; V = (V - cc) @ R.T + cc + off + V3(0, y, 0); m = Mesh(V, np.array(T), np.full(len(T), ID["marble"]), "prop"); m.A = A; m.paint = pt; m.edges = [ID["crimson_d"], ID["marble_d"]]; o.append(m)
    if t - t0 < 0:                                              # whole, before its word
        b = box((0, y, 0), (17.2, 6.2, 1.6), "marble"); f = b.A.copy(); b.A = np.c_[b.V[:, 0], b.V[:, 1] - y, np.where(f[:, 2] < .5, 1., 0.)]; b.paint = pt; b.edges = [ID["crimson_d"], ID["marble_d"]]; return [b]
    return [m for m in o if m.V[:, 1].max() > G - 2]
@shot(32)
def s32(t, c):
    k = t / dur(32); hits = [s[2] for s in SLABS]; it = [Obj(m, at=V3(0, y + 3, 0), lw=1.1) for j, (_, y, t0) in enumerate(SLABS) for m in [slab(j, t, y + 3.0)] if m]; y_ = keys(t, (.0, 8.6), (.42, 8.2), (.66, 2.6), (1.10, 2.2), (1.36, -3.2), (2.2, -3.4)); cam = Cam(V3(-3.2 + 5.5 * k, 4.4 + .20 * float(y_), 45.5 - 2.5 * k) + jitter(t, hits, .30), (0, 3.2 + .28 * float(y_), 0), 45, roll=-2 + 3 * k)
    posts = [box((sx * 9.6, G + 13., -.4), (1.9, 27, 2.2), "marble_d") for sx in (-1, 1)] + [box((0, G + 27.3, -.4), (24, 1.9, 3.), "marble")] + [box((0, G + h_, -.6), (18.4, .7, 1.4), "marble_d") for h_ in (22.3 - 3.2 + .1, 14.7 - 3.2 + .1, 7.1 - 3.3 + .1)]; it.append(Obj(posts, at=V3(0, 0, -3), lw=.9))
    pf = [(V3(sx * 5, SLABS[j][1] + 3 + sy, 1.8), (t - SLABS[j][2] - .06) / .6, 2.6, j * 7 + i) for j in range(3) for i, (sx, sy) in enumerate(((-1.2, -1), (0, .8), (1.2, -.8), (.5, -2)))]
    return dict(cam=cam, bg=lambda cam: italy("day").render(cam, focus=26, blur=.95, t=t, up=lambda i: 0.), items=it, light=DAY, shadow=SHD, post=lambda im, cam: puff(im, cam, pf, "#efe6d8", False))

# ---------------------------------------------------------------- 33 "One priest checked one gift horse."
@shot(33)
def s33(t, c):
    k = t / dur(33); ld = ease(t, .35, 1.42); hs = Horse((14.5, -38), -58, .90, door=1., nod=-2.0 * spring(t - 1.49, 3, 5)); top = hs.w((0, 61.4, 34.4)); g0 = top + V3(-24, 11, 10); gp = lerp(g0, top + V3(0, 1.8, 0), ld) + V3(0, 3 * math.sin(math.pi * ld), 0); a = Act(actor("laocoon"), -6.4, 13.2, 18); br, dr = idle(a, t); a.torso(.35 + br, .1 + dr, 0, (0, 0, -3), (0, 0, 4), (2 - 8 * ease(t, 1.3, 1.6), -6 + 24 * ease(t, 1.25, 1.55), 4)); a.foot("L", .2, .3, 14).foot("R", -.75, .9, 40, pitch=30); h = V3(-10.0, .3, 14.6); d = nrm(V3(-.10, -1, .06)); a.grip("R", h, -d, a.F.T @ V3(-.6, .3, .5), pole=(1, -.3, -.4), world=True); a.fist("L", (.30, -.52, .0), (1, -.1, -.8), (-.7, -.4, .3), (.5, .2, 1)); a.done()
    ax = axe(h, d, V3(1, 0, .2), L=8.8, at=.02, k=.86); s = perched("reed_bare", 5.4, 12.0, -30, t, 3.4, 22, (18, 10 * math.sin(t * 1.5), 6)); [s.hand(S, (-.10, -.20, .56), (1, -.6, 0), (-.8, .3, .4), (.2, .7, .7), 26, 3) for S in "LR"]; s.done()
    it = [hs.obj(), Obj(gull(gp, 100 - 60 * ld, t, 1.9, ld, ease(t, 1.38, 1.62)), z=float(np.dot(top - V3(-13, 0, 44), nrm(V3(6, 8, -74)))) - 9 + 0, shadow=False), Who("laocoon", a, dict(lid=.36, smirk=.5, smile=.35, arch=(0, .5), look=(.1 + .5 * ease(t, 1.25, 1.5), .5 * ease(t, 1.25, 1.5))), t, extra=ax), Who("reed_bare", s, dict(lid=.6, knit=-.8, smile=-.8, low=.4, look=(0, -.5)), t, group="sit"), Obj([lathe([(0, 0), (2.7, 0), (2.4, 1.2), (2.35, 3.4), (0, 3.4)], "wood", (5.9, G - .1, 11.0), n=26)], lw=.9, group="sit"), Obj([oxhide(V3(9.5, G + .35, 7.5), Y, V3(.4, 0, 1)), *spear(V3(2, G + .2, 17.4), V3(11, G + .4, 9.0))])]
    cam = Cam((-7 + 4 * k, -1.0 + 1.6 * k, 47 + 4 * k), (-1.0, 12.5 + 1.0 * k, -12), 54, roll=-2 + 2.5 * k); return beach_scene(cam, it, t, 46, .6)

# ---------------------------------------------------------------- 34 "And an empire was never born."
@shot(34)
def s34(t, c):
    k = ease(t, 0, dur(34)); bl = ease(t, .30, .52) * (1 - ease(t, .74, .98)); sm = ease(t, .92, 1.35); wk = bump(t, 1.52, .10); a = Act(actor("laocoon"), 0, 0, 8); a.torso(.05 * math.sin(t * 2), -.05 * math.sin(t * 2.4), 0, (0, 0, 0), (-2, -4, 0), (3 - 7 * sm, -4, 3 + 4 * sm)); a.stand(.2); h, d = a.grip("R", (.12, -.10, .44), (-.30, .72, -.62), (.6, .1, .7)); rest(a, "L"); a.done(); e = dict(lid=.30 + .82 * bl, squint=(.0, .85 * wk), brow=.02 + .03 * sm, arch=(0, .5 * sm), smile=.35 + .65 * sm, teeth=.55 * sm, open=.07 * sm, smirk=.2 * sm, look=(.05, .02))
    cam = Cam((-1.4 + 1.3 * k, 6.8, 18.6 - 4.6 * k), (.05, 6.25 + .1 * k, 0), 41, roll=-2 + 2 * k); return beach_scene(cam, [Horse((15, -40), -92, door=1.).obj(blur=2.6), Who("laocoon", a, e, t, extra=axe(h, d, V3(.9, .1, .3), L=9.2, at=.30, k=.86), hair=(.10 * math.sin(t * 2.6), .1))], t, 15, 1.15)
