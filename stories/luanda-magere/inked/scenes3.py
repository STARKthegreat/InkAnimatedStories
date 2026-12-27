"""Shots 27 to 38: the betrayal, the last battle and the rock by the river."""
from film import *
from scenes1 import *
from scenes2 import petals
NHUT = dict(wall="#403a68", wall_d="#1c1e45", band="#8c90b8", straw="#6a6c9c", straw_d="#2a2b58", dark="#e08a3a")
NVILL = lambda: once("nvill", lambda: Plain(NIGHT, seed=15, moon=(-.15, .34), stars=True, trees=0, bushes=460, keep=lambda x, z: not (z < -50 and abs(x + 16) < 34), huts=sum([hut(x, z, seed=i + 5, door=d, pal=NHUT) for i, (x, z, d) in enumerate([(-26, -96, .5), (14, -120, -.3)])], [])))
STONEP = lambda: once("stonep", lambda: Plain(STONEDAY, seed=21, sun_az=(-.12, .075), trees=8))
RIVER = lambda: once("river", lambda: Plain(DAWN, seed=6, sun_az=(-.2, .10), water=lambda x, z: (-z - 26) * .5 * (z > -240) + 6 * np.sin(x * .03), keep=lambda x, z: z > -18 and not (abs(x) < 15 and -9 < z < 9), trees=10))

# ---------------------------------------------------------------- 27 "That night, she runs home to the Nandi,"
@shot(27)
def s27(t, c):
    b0 = actor("bride").D["b"]; c["skirts"].setdefault("run", Skirt(b0, waist("bride"), 5.3, "ochre", folds=8, seed=2, rows=20, hem=.04, style="dress"))      # hitched up to run
    v = 27.; lb = ease(t, .55, .78) * (1 - ease(t, 1.15, 1.35)); z0 = -30.; a = run(actor("bride"), v * t, 0, z0, 0, step=11.5, lean=15, bounce=1.5, arms="R", head=(12, -6 + 118 * lb * .62, 0)); q = math.sin(2 * math.pi * a.p.ph); a.hand("L", (.26, -.62 + .06 * q, .30), (1, -.3, -.5), (-.3, -1, .3), (.6, .2, .8), 58, 0, (36, 20)); a.done(); m = .05 + .05 * math.sin(t * 9)
    loc, ro = shake("INVESTIGATION", t); z = z0 + v * t; cam = Cam(np.array([-5.5 + 2.4 * t, -2.8 + .35 * math.sin(t * 15), z + 23.5 - 1.2 * t]) + loc, (.3, 1.2, z - 4), 47, roll=-2 + 1.6 * math.sin(t * 2.2)); pf = [(x, z0 + v * n * .17 - 2, t - n * .17, n) for n in range(-3, 14) for x in (-1.5, 1.5)]
    return dict(cam=cam, bg=lambda cam: NVILL().render(cam, focus=22, blur=.8, t=t), light=(.35, .75, -1.), shadow=dict(blur=5, dark=.5, col="#060818"), items=[Fig("bride", a, dict(open=m, smile=-.25, brow=.09, knit=-1., lid=.06, pop=(.6, .6), look=(.8 * lb, 0), sweat=.7, st=t * 3), grade=NG, sk="run", sway=(.12 * q, -.3), sdir=(.5, 1, .4))], pre=lambda im, cam: dust(im, cam, pf, "#6f7fc0"))

# ---------------------------------------------------------------- 28 "and tells."
@shot(28)
def s28(t, c):
    hit = ease(t, .30, .44); m = .08 + .24 * abs(math.sin(t * 15)); fire = np.array([-4., GROUND, 9.]); w = Act(actor("warrior"), -1.55, 0, 16); w.torso(0, .1, 0, (0, 0, 0), (4, 0, -4), (5 - 6 * hit, 16 - 26 * hit, -9)); w.stand().fist("L", (.4, -.8, .1)).fist("R", (.4, -.8, .1)).done()
    a = Act(actor("bride"), 4.1, -.5, -74, lift=1.35); a.torso(0, .15, 0, (4, 0, 0), (16, 0, -6), (6, -8, -8)); a.stand(); a.fist("L", (.4, -.75, .2)); a.hand("R", (0, 0, 0), (.9, -.6, .4), (0, 1, .1), (.3, .15, .9), (14, 16, 18, 22), 1, (10, 6), w=w.p.at("head", (1.55, -1.0, .3)) + np.array([.55, -.5, -.6])); a.done()
    k = t / .765; cam = Cam((-.6 + .5 * k, 9.2, 14.2 - 2.0 * k), (.1, 9.15, 0), 40, roll=3 - 2 * k); g = (.86, .72, .86)
    return dict(cam=cam, bg=lambda cam: NIGHTP().render(cam, focus=11, blur=1.1, t=t), items=[Fig("warrior", w, dict(pop=(.55 * hit, .55 * hit), lid=.34 - .22 * hit, look=(.7 - .6 * hit, 0), smile=-.25 + 1.1 * hit, open=.12 * hit, teeth=.5 * hit, brow=.08 * hit, knit=.4 * (1 - hit)), grade=g, shadow=False, sdir=(-.7, .4, .6)), Fig("bride", a, dict(open=m, round=.3, look=(-.6, 0), lid=.42, smile=.25, squint=(.05, .05), knit=.3), grade=g, shadow=False, sdir=(-.7, .4, .6), z=20)])

# ---------------------------------------------------------------- 29 "At the next battle,"
def charge(t, spec, v, z0, seed=0):
    it = []
    for i, (x, z, ph, shd) in enumerate(spec):
        a = run(actor(WS[i]), v * t, x, z0 + z, 0, phase=ph, lean=20, arms=False, head=(6, 5 * math.sin(t * 5 + i), 0)); w = math.sin(2 * math.pi * a.p.ph); h, d = a.grip("R", (.30, .50 + .10 * w, .02), (.12, -.12 + .05 * w, 1), (-.3, .2, -1), pole=(1, .1, -.4), flip=1); hs = a.shoulder("L") + a.L2W("L", (.18, -.42 + .06 * w, .62)) * a.La; a.grip("L", hs, (0, 1, .1), (.2, .1, 1), pole=(1, -.5, -.6), flip=1, world=True); a.done(); o = .55 + .45 * abs(math.sin(t * 9 + i * 1.3))
        it.append(Fig(WS[i], a, SHOUT(i, o), sk=f"ch{i}", extra=[spear_mesh(h - d * 6, h + d * 7.5)] + ([shield(hs + [.1, .1, .75], (-.12 + .1 * w, .05, 1), (.12 * w, 1, .05), "nandi", 6.6, 1.65)] if shd else []), sway=(.12 * w, -.55)))
    return it
@shot(29)
def s29(t, c):
    v = 42.; z0 = -52.; it = charge(t + .4, [(-2.6, 0, 0, 1), (4.4, -5, .45, 1), (-9.6, -11, .8, 1), (10.8, -14, .25, 1)], v, z0); z = z0 + v * (t + .4); loc, ro = shake("INVESTIGATION", t + 1.3); cam = Cam(np.array([1.0 - 1.5 * t, -5.2 + .5 * math.sin(t * 17), z + 19.5]) + loc * 1.3, (.6, 3.7, z - 9), 52, roll=4 - 7 * t); pf = [(x, z0 + v * n * .1 - 2, t + .4 - n * .1, n) for n in range(-3, 18) for x in (-6, 1, 7)]
    return dict(cam=cam, bg=lambda cam: RAIDP().render(cam, focus=24, blur=.8, t=t), light=(-.5, .55, -1.), shadow=dict(blur=4, dark=.55), items=it, pre=lambda im, cam: dust(im, cam, pf, "#f6b988"))

# ---------------------------------------------------------------- 30 "the Nandi do not aim at Luanda."
@shot(30)
def s30(t, c):
    sk = ease(t, 0, .42); lk = ease(t, .82, 1.02); q = spring(t - .40, 3, 6); x = 3.2 * (1 - (1 - min(t / .42, 1)) ** 2) - 3.2; a = Act(actor("warrior"), -4.7, 4.6 + 1.0 * x, 150); a.torso(0, 1.7 - .5 * ease(t, .4, .9), -1.0 * (1 - sk), (-6 + 8 * sk, -20, 0), (-10 + 22 * sk + 5 * q, -34, 4 * q), (4 + 26 * lk, -60 + 40 * lk, 6)); a.foot("L", .8, 2.6, 14).foot("R", .8, -2.4, 34); h, d = a.grip("R", lerp((.45, .30, .25), (.50, .42, -.05), lk), (.15, -.18 - .18 * lk, 1), (-.4, .4, -1), pole=(1, .0, -.5), flip=1); a.hand("L", (.45, -.05, .68), (1, -.6, -.1), (.1, .3, 1), (.3, 1, -.3), 14, 8); a.done()
    l = Act(actor("luanda"), 5.9, -10, -16); l.torso(0, .1, 0, (0, 0, 0), (-2, 0, 0), (2, -6, 3)); l.fist("L", (.42, -.8, .15)).fist("R", (.42, -.8, .15)).stand(.5); l.done()
    k = t / 1.83; cam = Cam((-3.4 + 1.2 * k, 3.6 + 4.6 * lk, 27.5 - 2.0 * k), (.3 + .5 * lk, 1.4 - 1.6 * lk, -2.5), 45, roll=-3 + 2 * k); L = (.62, .55, -.55)
    return dict(cam=cam, bg=lambda cam: SUNK().render(cam, focus=18, blur=.8, t=t), light=L, shadow=dict(blur=3, dark=.72), items=[Fig("warrior", a, dict(look=(.1, -.6 * lk), lid=.2, knit=.75, brow=.0, pop=(.15, .15), smile=-.35 + .65 * lk, smirk=.3 * lk, sweat=.6, st=t * 2), sk="n30", extra=[spear_mesh(h - d * 6.5, h + d * 6.8)], sway=(.05, -.2)), Fig("luanda", l, dict(lid=.38, knit=.5, smirk=.35, smile=.3, look=(-.4, 0)))], pre=lambda im, cam: dust(im, cam, [(-3.4 + i * .8, 6.2 + i * .7, t - .06 * i, i + 2) for i in range(6)], "#f0b98a"))

# ---------------------------------------------------------------- 31 "They aim at the ground beside him."
def _g31():
    b = actor("warrior").D["b"]; best = None                     # the overhand grip that bends the wrist least
    d, n = Pose(b).hand_rest("R")
    return (1, (-.6, .5, -.65))
@shot(31)
def s31(t, c):
    A = actor("warrior"); b = A.D["b"]; p = Pose(b); loc, ro = shake("INVESTIGATION", t); w = ease(t, .10, .75); hold = spring(t - .62, 1.6, 4.) * .5; look = ease(t, .30, .46); br = .06 * math.sin(2 * math.pi * t * 1.3); push = ease(t, 0, 1.6); go = ease(t, 1.33, 1.62) ** 1.5; G31 = _g31()
    hp = np.array([-.25 * w, -1.25 - .30 * w, -.6 * w]); p.torso(hp, euler(6, -20 - 8 * w, 0), euler(10 - 3 * w + br * 6 + 9 * go, -30 - 22 * w - 4 * hold + 44 * go, -5 * w + 3 * go), euler(3 + 9 * look, 6 - 2 * w, 5 * w))
    hand = lerp((-3.3, 7.2, 1.8), (-3.9, 9.0, -1.2), w) + [0, br, -.5 * hold]; tip = lerp((-1.6, 4.0, 11.4), (.7, 4.3, 10.2), w) + [0, br * .6 - .3 * hold, 0]; mv = np.array([1.9, -1.0, 6.6]) * go; hand = hand + mv; tip = tip + mv * [.6, 1.1, .9]; d = nrm(tip - hand); p.grip("R", hand, d, G31[1], (-1, -.75, -.35), flip=G31[0])
    lh = lerp((2.5, 3.3, 4.2), (2.0, 5.1, 5.9), w) + [0, br, 0] + np.array([1.2, -2.4, -2.6]) * go; ld = nrm(lerp((.25, -.35, 1), (.12, -.02, 1), w)); p.arm("L", lh, (1, -.6, -.1), p.hand_R("L", ld, (.25, 1, .1))); p.fingers("L", (4, 26, 40, 48), 6, (-6, 4))
    ay = b.head["foot.L"][1]; p.leg("L", (2.0, ay, 3.0), (.3, 0, 1), euler(0, 6, 0)).leg("R", (-2.3, ay, -3.4), (-.6, 0, 1), euler(0, -52, 0)); p.solve(); sp = spear_mesh(hand - d * 6.5, tip, blade=3.1, bw=.50)
    cam = Cam(np.array([2.6 - .4 * push, 7.9 - .2 * push, 18.4 - 1.5 * push]) + loc * .5, np.array([-.55, 6.2, 0]) + loc * .2, 47 - 1.5 * push, roll=-3.5 + math.degrees(ro[2]) * .25); grit = ease(t, .62, .74); yell = ease(t, 1.32, 1.42)
    e = dict(lid=float(lerp(.08, .30, look)) - .14 * yell, knit=.35 + .6 * w, brow=.02 - .035 * w, look=(.1 + .4 * look, .2 - .8 * look), wide=1. + .15 * grit, smile=-.35 - .4 * grit, teeth=.75 * grit - .2 * yell, open=.75 * yell, sneer=.35 * grit, pop=(.3 * yell, .3 * yell), sweat=.4, st=t)
    return dict(cam=cam, bg=lambda cam: once("p31", lambda: Plain(GOLDEN, seed=9, trees=12)).render(cam, focus=17., blur=1.25, t=t), items=[Fig("warrior", p, e, sk="n31b", extra=[sp], sway=(-.05 * w + .06 * hold + .015 * math.sin(t * 7), -.10 * w + .05 * math.sin(t * 5)), shadow=False)])

# ---------------------------------------------------------------- 32 "A spear finds his shadow on the grass."
@shot(32)
def s32(t, c):
    hit = 1.20; G = GROUND; L = np.array([.10, .92, -1.0]); l = Act(actor("luanda"), -.6, -13.2, 0); br = math.sin(t * 2) * .04; sh_ = ease(t, hit, hit + .12); l.torso(0, .1 + .5 * sh_, 0, (0, 0, 0), (0 + 16 * sh_, 14 * sh_, 0), (2 - 24 * sh_, 0, 8 * sh_)); l.fist("L", lerp((.5, -.75, .1), (.75, .35, .1), sh_)).fist("R", lerp((.5, -.75, .1), (.8, .15, .1), sh_)).stand(.5).done()
    P0 = np.array([-.45, G, -1.2]); u = t - hit; D = nrm(np.array([-.34, -1., .18])); ex = []
    if u < 0: tp = P0 + D * (u * 26 + .0) if u > -.75 else None
    else: tp = P0 + D * 1.0
    if tp is not None: wv = 5 * math.exp(-5 * u) * math.sin(u * 46) if u > 0 else 0; q = rot(X, wv) @ rot(Z, wv * .6) @ D; ex = [Obj(spear_mesh(tp - q * 13.5, tp - q * (0 if u < 0 else 1.0), r=.11, blade=3.2, bw=.55), lw=1.1)]
    k = t / 2.24; zf = .9 * k + 1.6 * ease(t, hit, hit + .1); jt = jitter(t, [hit], .35) * [1, 0, 0]; cam = Cam(np.array([-.2, 14.0 - 2.4 * zf, -1.4]) + jt, np.array([-.2, G, -1.45]) + jt, 50, roll=5 - 7 * k)
    def splash(im, cam):
        if u < 0: return im
        im = np.ascontiguousarray(im).astype(np.float32); g = np.random.default_rng(8); a = 1 - (1 - min(u / .16, 1)) ** 3; col = [float(v) / 255 for v in bgr("#c81a22")]; ink = [.05, .03, .09]; Q = []
        W3 = lambda pts: cam.proj(np.c_[pts[:, 0] + P0[0], np.full(len(pts), G), pts[:, 1] + P0[2]])[:, :2]; Q.append(W3(blob(np.zeros(2), (1.25 + .8 * ease(u, .1, 1.0)) * a, 5, 30, .30)))
        for i in range(26): an = g.uniform(0, 6.283); r_ = g.uniform(1.8, 5.4) * a; c_ = np.array([math.cos(an), math.sin(an)]) * r_; Q.append(W3(blob(c_, g.uniform(.10, .42) * a, i, 12, .22)))
        for i in range(5): an = i * 1.26 + .4; n = 12; s_ = np.linspace(0, 1, n); ln = (2.2 + 1.6 * g.random()) * a * (1 + .4 * ease(u, 0, 1)); wd = .30 * (1 - s_) + .05; dr = np.array([math.cos(an), math.sin(an)]); nn = np.array([-dr[1], dr[0]]); cc = dr * (s_ * ln)[:, None] + nn * (.25 * np.sin(s_ * 4 + i))[:, None]; Q.append(W3(np.r_[cc + nn * wd[:, None], (cc - nn * wd[:, None])[::-1]]))
        th = max(2, int(cam.f / 24 * .06)); S = [[np.round(q * 16).astype(np.int32)] for q in Q]; [cv2.polylines(im, s_, True, ink, th * 2, cv2.LINE_AA, 4) for s_ in S]; [cv2.fillPoly(im, s_, col, cv2.LINE_AA, 4) for s_ in S]; return im
    fl = math.exp(-14 * u) if u >= 0 else 0
    return dict(cam=cam, bg=lambda cam: once("mead", lambda: Meadow()).render(cam), light=L, shadow=dict(blur=3, dark=.70, col="#1a1536"), items=[Ghost_(l)] + ex, mid=splash, post=lambda im, cam: im * (1 - .45 * fl) + .45 * fl * np.array([.25, .25, .95], np.float32) if fl > .02 else im)
class Ghost_(Fig):
    def __init__(s, act): Fig.__init__(s, "luanda", act, sk="gh")
    def draw(s, *a, **k): return None

# ---------------------------------------------------------------- 33 "The stone warrior falls..."
@shot(33)
def s33(t, c):
    f = ease(t, .55, 1.25) ** 1.5; r_ = ease(t, 0, .22); q = spring(t - 1.27, 3.6, 6); sw = math.sin(t * 4); a = Act(actor("luanda"), -1.5, -6.0, 14).sink(f); a.torso(.4 * sw * (1 - f), .5 * r_ * (1 - f) + .25 * max(0, q), 0, (6 * r_ * (1 - f), 0, 0), (-16 * r_ * (1 - f) + 14 * f + 7 * q, 0, 6 * sw * (1 - f)), (-26 * r_ * (1 - f) + 12 * f + 12 * q, 8 * sw, 9 * r_)); a.foot("L", .5, .7, 14).foot("R", .5, -.7, 18)
    a.hand("R", lerp((-.10, -.28, .45), (-.12, -.42, .42), f), (1, -.5, .2), (-1, .1, .1), (.1, .2, 1), 26, 6); a.hand("L", lerp((.80, .15 + .1 * sw, .30), (.45, -.92, .35), f), (1, -.2, -.3), lerp((.8, .3, .4), (.2, -1, .3), f), (0, 1, -.2), 20, 12); a.done()
    k = t / 1.63; cam = Cam(np.array([-2.6 + 1.6 * k, -5.4 + .5 * k, 22.5 - 1.6 * k]) + jitter(t, [1.27], .42), (.3, 2.6 - 3.4 * ease(t, .6, 1.3), 0), 48, roll=-4 + 5 * k); pf = [(-3 + i * 1.3, 2.6 + (i % 2), t - 1.27 - .01 * i, i + 3) for i in range(6)]; gr = np.array(bgr("#9a94a0"), np.float32); g = .35 * ease(t, .9, 1.6)
    it = [Fig("luanda", a, dict(open=.45 + .42 * r_ - .34 * f, teeth=.35 * (1 - f) + .12, knit=.25 + .75 * f, sad=1. - .75 * f, brow=.05 * (1 - f), pop=(.45 * r_ * (1 - f),) * 2, lid=.16 + .24 * f, squint=(.62 * f, .10 * f), low=.6 * f, smile=-1.1, look=(0, .3 - .5 * f), crease=.9, sweat=.6, st=t * 2), sway=(.12 * sw, -.3 + .5 * q), sdir=(.5, 1, .8), tone=lambda C_: C_ * (1 - g) + (C_.mean(1, keepdims=True) * .45 + gr * .55) * g, cracks=dict(amount=ease(t, .3, 1.5), n=26, where=("torso", "arms", "head"), seed=11))]
    for i, (x, z, yaw) in enumerate([(-9.5, -19, 40), (10.5, -21, -36), (-3.8, -30, 8)]): n = Act(actor(WS[i]), x, z, yaw); j = ease(t, .9 + .1 * i, 1.2 + .1 * i); n.torso(0, .4, -.6 * j, (0, 0, 0), (8 - 14 * j, 0, 0), (0, 0, 0)); n.stand(.3, .8); h, d = n.grip("R", (.55, -.25, .35), (0, 1, .05), (-.2, .1, 1), pole=(1, -.6, -.5), flip=-1); n.hand("L", (.5, -.4 + .5 * j, .5), curl=16); n.done(); it.append(Fig(WS[i], n, dict(open=(.35, .15, .45)[i] * j, pop=(.6 * j, .6 * j), brow=.08 * j, knit=-.4 * j), sk=f"w{i}", extra=[spear_mesh(h - d * (h[1] - GROUND), h + d * 6)], blur=1.))
    return dict(cam=cam, bg=lambda cam: STONEP().render(cam, focus=22, blur=.8, t=t), light=(.45, .6, -1.), shadow=dict(blur=5, dark=.6), items=it, pre=lambda im, cam: dust(im, cam, pf, "#d79a86"))

# ---------------------------------------------------------------- 34 "and becomes stone."
@shot(34)
def s34(t, c):
    k = t / 1.12; g = ease(t, .10, .85); cl = ease(t, .05, .4); a = Act(actor("luanda"), 0, 0, 6).sink(1., -2.); a.torso(0, 0, 0, (0, 0, 0), (12 + 4 * cl, 0, 0), (14 + 8 * cl, -6, 5)); a.foot("L", .5).foot("R", .5).fist("L", (.45, -.85, .2)).fist("R", (.45, -.85, .2)).done(); hd = a.p.at("head", (0, .5, 0)); gr = np.array(bgr("#a39daa"), np.float32); rum = .05 * ease(t, .2, .5)
    cam = Cam(hd + np.array([-.6 + .5 * k + rum * math.sin(t * 70), -.4 + rum * math.cos(t * 61), 11.8 - 1.2 * k]), hd + np.array([0, .1, 0]), 39, roll=-3 + 2 * k)
    def tone(C_): m = C_.mean(1, keepdims=True); return C_ * (1 - g) + (np.clip((m - 40) * .55 + 70, 26, 255) * .5 + gr * .5 * np.clip(m / 110, .25, 1.15)) * g
    pf = lambda cv, cam_, W0, ppu: [cv.line(q[:2] + np.array([[0, 0], [r * .8, r * .3], [r * .2, r]]) * ppu, W0 * .5, sm=0, t0=0, t1=0) or cv.poly(q[:2] + np.array([[0, 0], [r * .8, r * .3], [r * .2, r]]) * ppu, C["stone"]) for i in range(16) for g_ in [np.random.default_rng(i)] for u in [t - .25 - .04 * i] if u > 0 for r in [g_.uniform(.06, .16)] for q in [cam_.proj((hd + np.array([g_.uniform(-1.6, 1.6), g_.uniform(-1.2, 1.4) - 9 * u * u, 1.3]))[None])[0]]]
    return dict(cam=cam, bg=lambda cam: STONEP().render(cam, focus=11, blur=1.1, t=t), items=[Fig("luanda", a, dict(lid=.42 + .58 * cl, knit=.5 - .5 * g, brow=.02, smile=-.3 + .3 * g, look=(0, -.4), open=.12 * (1 - cl), squint=(.05, .05)), tone=tone, sdir=(.5, 1, .8), shadow=False, cracks=dict(amount=.25 + 1.0 * ease(t, .15, .95), n=46, where=("torso", "arms", "head"), seed=11), after=pf)])

# ---------------------------------------------------------------- the rock by the river
@functools.lru_cache(None)
def rock():
    """Luanda lying on his back, worn down by water and years: his own body, softened until it is stone."""
    from skimage.measure import marching_cubes
    b = actor("luanda").D["b"]; R = np.stack([np.array([0, 0, -1.]), np.array([-1., 0, 0]), np.array([0, 1., 0])], 1); a = Act(actor("luanda"), 0, 0, R=R); a.p.torso((0, 0, 0), R, R @ euler(3, 0, 0), R @ euler(10, -8, 0)); a.sh = b.solve(a.p.G, a.p.root)[1]; a.hand("L", (.16, -.88, .16)).hand("R", (.16, -.88, .16)); rt = a.p.root + b.head["root"]
    for S, sg in (("L", 1), ("R", -1)): h = b.head; ln = np.linalg.norm(h["lowerleg01." + S] - h["upperleg01." + S]) + np.linalg.norm(h["foot." + S] - h["lowerleg01." + S]); a.foot(S, w=a.p.root + R @ (h["upperleg01." + S] * [.95, 1, 1] - [0, ln * (.985 if S == "L" else .90), 0]) + b.head["root"] * 0)
    a.done(); V = actor("luanda").b if False else a.p.verts() if hasattr(a.p, "verts") else None; A_ = actor("luanda"); A_.meshes(a.p, None, (), {}); V = A_.V; L_ = [[(-.52, .42), (-.30, .30), (-.10, .40)], [(.10, .40), (.30, .30), (.52, .42)], [(-.58, .62), (-.30, .70), (-.08, .60)], [(.08, .60), (.30, .70), (.58, .62)], [(-.05, .45), (-.10, .05), (-.24, -.14), (0, -.22), (.24, -.14)], [(-.30, -.48), (0, -.42), (.30, -.48)], [(-.75, -.1), (-.55, -.65), (0, -.95), (.55, -.65), (.75, -.1)]]; mv0 = V.mean(0) * [1, 0, 1]; F_ = [np.array([a.p.at('head', (x * HS['luanda'], y * HS['luanda'], 1.1 * HS['luanda'])) for x, y in catmull(np.array(l), 5)]) - mv0 for l in L_]; T = A_.D["T"]; V = V - [V[:, 0].mean(), 0, V[:, 2].mean()]; st = .20; lo = V.min(0) - 1.4; n = np.ceil((V.max(0) + 1.4 - lo) / st).astype(int); g = np.zeros(n, np.float32); r = np.random.default_rng(1); w = r.dirichlet((1, 1, 1), len(T) * 3); P = np.concatenate([V] + [np.einsum("i,ij->ij", w[i::3, 0], V[T[:, 0]]) + w[i::3, 1:2] * V[T[:, 1]] + w[i::3, 2:3] * V[T[:, 2]] for i in range(3)]); nk, hj = a.p.P["neck01"], a.p.P["head"]; mv = A_.V.mean(0) * [1, 0, 1]; q_ = r.normal(0, 1, (4000, 3)); q_ /= np.linalg.norm(q_, axis=1)[:, None]; P = np.concatenate([P, nk + (hj - nk) * r.random((4000, 1)) * 1.3 - mv + q_ * .95 * r.random((4000, 1)) ** .33]); i = ((P - lo) / st).astype(int); g[i[:, 0], i[:, 1], i[:, 2]] = 1
    from scipy.ndimage import binary_closing, binary_fill_holes, gaussian_filter
    s = binary_fill_holes(binary_closing(g > 0, iterations=3)); s = binary_fill_holes(s | (gaussian_filter(s.astype(np.float32), 2.) > .42)); f = gaussian_filter(s.astype(np.float32), 1.0); xx = np.indices(n) * st; nz = np.sin(xx[0] * 1.7 + 1) * np.sin(xx[1] * 2.1) * np.sin(xx[2] * 1.9 + 2) * .10 + np.sin(xx[0] * .8) * np.cos(xx[2] * 1.1) * .06; V, T, _, _ = marching_cubes(f + nz * (f > .05) * (f < .95), .36, spacing=(st,) * 3); V = V + lo; dy = GROUND - .55 - V[:, 1].min(); V[:, 1] += dy; 
    # settle: the back sinks until the whole length rests on the ground
    xs = np.linspace(V[:, 0].min(), V[:, 0].max(), 25); lowest = np.array([V[np.abs(V[:, 0] - x) < .7, 1].min() for x in xs]) - (GROUND - .45); lowest = np.convolve(np.pad(np.maximum(lowest, 0), 3, mode="edge"), np.ones(7) / 7, "valid"); down = lambda x: np.interp(x, xs, lowest); V[:, 1] -= down(V[:, 0])
    rock.face = [f + [0, dy, 0] - np.stack([0 * f[:, 0], down(f[:, 0]), 0 * f[:, 0]], 1) for f in F_]; T = np.ascontiguousarray(T[:, ::-1].astype(np.int64)); V = V.astype(float)
    N = vnormals(V, T)
    if np.einsum("ij,ij->i", N, V - V.mean(0)).mean() < 0: T = np.ascontiguousarray(T[:, ::-1]); N = -N
    keep = V[T][:, :, 1].max(1) > GROUND - .3; T = T[keep]; return V, T, N
def rock_mesh(scale=1., at=(0, 0, 0), yaw=0.):
    V, T, N = rock(); V = V * [scale, scale * 1.25, scale * 1.05]; V[:, 1] += GROUND - .55 * scale * 1.25 - (GROUND - .55) * scale * 1.25; V = V @ rot(Y, yaw).T; V = V + np.asarray(at, float); m = Mesh(V, T, np.full(len(T), ID["stone"]), "rock"); m.A = V.copy(); A0 = V - np.asarray(at, float)
    def pt(a):
        q = a - np.asarray(at, float); n = np.sin(q[:, 0] * 1.1 + 2) * np.sin(q[:, 2] * 1.7) + .6 * np.sin(q[:, 0] * 2.9 + q[:, 2] * 2.2) + .4 * np.sin(q[:, 0] * 6.1 - q[:, 1] * 5); id = np.full(len(q), ID["stone"]); id[(n > 1.05) & (q[:, 1] > GROUND + 1.2)] = ID["lichen"]; id[q[:, 1] < GROUND + .55 + .18 * np.sin(q[:, 0] * 2.3) + .1 * np.sin(q[:, 0] * 6)] = ID["stone_d"]; return id
    m.paint = pt; m.edges = [ID["lichen"], ID["stone_d"]]; return m
@functools.lru_cache(None)
def rock_marks():
    V, T, N = rock(); an = Anchors(V, T); r = np.random.default_rng(6); c = V[T].mean(1); ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) * (c[:, 1] > GROUND + .1); o = []
    for i in r.choice(len(T), 420, p=ar / ar.sum()): n = N[T[i]].mean(0); d = nrm(np.cross(n, [.25, .2, 1]) + r.normal(0, .12, 3)); l = r.uniform(.12, .5); o.append((an.pin([c[i] - d * l * .5, c[i] + r.normal(0, .02, 3), c[i] + d * l * .5]), r.uniform(.4, .75), 5))
    for i in r.choice(len(T), 11, p=ar / ar.sum()):
        P = [c[i]]; d = nrm(r.normal(0, 1, 3)); n = N[T[i]].mean(0); d = nrm(d - n * np.dot(d, n))
        for j in range(7): d = nrm(rot(n, r.normal(0, 38)) @ d); P.append(P[-1] + d * r.uniform(.25, .5))
        o.append((an.pin(P), 1.0, 14))
    for f in rock.face: o.append((an.pin(f), 1.15, 6))                   # what is left of his face
    return o
def rock_top(m, x, z): d = np.hypot(m.V[:, 0] - x, m.V[:, 2] - z); return m.V[d < .5, 1].max() if (d < .5).any() else GROUND
def rock_obj(at=(0, 0, 0), scale=1., yaw=0., **k):
    m = rock_mesh(scale, at, yaw)
    def mk(cv, cam_, W0, ppu):
        L = liner(cv, cam_, 0); N = vnormals(m.V, m.T); an = Anchors(m.V, m.T)
        for a, w, tp in rock_marks():
            P = an.at(m.V, a)
            if np.einsum("ij,ij->i", an.at(N, a), nrm(cam_.pos - P)).mean() > .05: L(P, W0 * w, t=tp, eps=.25)
    return Obj([m], at=np.asarray(at, float) + [0, GROUND + 2, 0], marks=mk, **k)
def reeds(x, z, seed, t, n=16, h=5.):
    r = np.random.default_rng(seed); o = []
    for i in range(n): p = np.array([x + r.normal(0, .9), GROUND - .1, z + r.normal(0, .7)]); l = h * r.uniform(.55, 1.1); b = r.normal(0, .16) + .05 * math.sin(t * 1.8 + i * .6 + x); s = np.linspace(0, 1, 7); o.append(tube(p + np.c_[l * b * s ** 2 * 1.6, l * s, l * r.normal(0, .08) * s ** 2], .075 * (1 - s) ** .6 + .012, "reed", "spear", 6))
    return Obj(o, at=(x, GROUND + 2, z), lw=.62, shade=0., shadow=False)
RL = (-.55, .62, -.95); RS = (-.6, .9, .5)

# ---------------------------------------------------------------- 35 "They say he still lies by the river:"
@shot(35)
def s35(t, c):
    k = t / 1.84; it = [rock_obj((.4, 0, 0), .92, 30, sdir=RS), reeds(-10.5, 7.5, 1, t, 18, 6.5), reeds(9.8, 9.5, 2, t, 16, 5.5), reeds(-14, -7, 3, t, 14, 5), reeds(15, -9, 4, t, 14, 5)]
    for i in range(3):
        w = math.sin(t * 9 + i * 2); p0 = np.array([-14 + 7 * t + 5 * i, 13 + 1.6 * i + .4 * math.sin(t * 3 + i), -34 - 4 * i]); it.append(egret(p0, w, 1.5))
    cam = Cam((-7.0 + 4.5 * k, 3.6 - .8 * k, 40 - 4 * k), (.2, .4, -8), 43); return dict(cam=cam, bg=lambda cam: RIVER().render(cam, focus=40, blur=.6, t=t), light=RL, shadow=dict(blur=5, dark=.5), items=it)
def egret(p, w, s=1.):
    """A white bird in slow flight."""
    b = lathe([(0, -1.0), (.22, -.5), (.30, 0), (.16, .6), (.06, .95)], "cream", (0, 0, 0), n=12, R=rot(Y, 90) @ rot(X, 90)); b.V = b.V * s + p; o = [b]
    for sg in (-1, 1):
        q = []
        for j, u in enumerate(np.linspace(0, 1, 6)): y = w * (.9 * u) * (1.2 if u < .55 else .9) - .25 * u * u; q.append([np.array([.38 * (1 - .75 * u) - .25 * u, y, sg * (.12 + 1.75 * u)]), np.array([-.45 * (1 - .35 * u) - .35 * u, y - .05, sg * (.12 + 1.75 * u)])])
        V = np.array([v for a in q for v in a]) * s + p; T = tris([[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(5)]); o.append(Mesh(V, T, np.full(len(T), ID["cream"]), "ear"))
    return Obj(o, at=p, lw=.7, shadow=False, shade=0.)

# ---------------------------------------------------------------- 36 "a rock in the shape of a man."
@shot(36)
def s36(t, c):
    k = t / 1.65; it = [rock_obj((0, 0, 0), .95, -56, sdir=RS, lw=1.05), reeds(6.6, 4.0, 7, t, 16, 5.), reeds(-6.8, -6, 8, t, 14, 6.)]
    cam = Cam((-6.5 + 4.5 * k, 7.0 + 7.0 * k, 26.0 - 3.0 * k), (-.2 + .6 * k, -6.6, .5), 44, roll=-2 + 2 * k); return dict(cam=cam, bg=lambda cam: RIVER().render(cam, focus=22, blur=.8, t=t), light=RL, shadow=dict(blur=5, dark=.5), items=it)

# ---------------------------------------------------------------- 37 "Beaten not by spears,"
@shot(37)
def s37(t, c):
    hits = [.28, .85, 1.42]; ph = 0.
    for i, h in enumerate(hits):                                 # one long stroke down to each scrape, then lift
        if t <= h: a0 = hits[i - 1] if i else h - .57; u = (t - a0) / (h - a0); ph = 1 - ease(u, 0, .55) if u < .55 else ease(u, .55, 1); break
    else: ph = 1 - ease(t, 1.42, 1.51)
    R0 = np.array([-3.4, 0, -.6]); a = Act(actor("man_b"), 8.9, 1.2, -58).sink(1., -2.); a.torso(0, 1.0, -.6, (0, 0, 0), (16 + 5 * ph, 0, 0), (18 + 4 * ph, 4, 4)); a.foot("L", .3).foot("R", .3); rk = rock_obj((-7.6, 0, .4), 1.05, 8, sdir=RS); tx = -1.9 - 2.0 * ph; tip = np.array([tx, rock_top(rk.ms[0], tx - .4, 1.0) + .22, 1.5 - .3 * ph]); dr = nrm(np.array([-1.0, -.16, -.74])); h1 = tip - dr * 5.2; h2 = tip - dr * 12; a.grip("L", h2, dr, (.1, 1, .5), pole=(.1, -.3, -1), flip=1, world=True); a.grip("R", h1, dr, (-.1, 1, .5), pole=(1, -.4, -.1), flip=-1, world=True); a.done()
    sp = Obj(spear_mesh(tip - dr * 16, tip, r=.10, blade=3.0, bw=.50), sdir=RS, z=1.); k = t / 1.506; it = [rk, Fig("man_b", a, dict(lid=.44, look=(-.3, -.6), knit=.5, smile=-.1, brow=.0), sdir=RS), sp, reeds(-11, 6, 9, t, 14, 5.)]
    def spark(im, cam):
        im = np.ascontiguousarray(im).astype(np.float32)
        for i, h in enumerate(hits):
            u = t - h + .06
            if 0 < u < .22:
                g = np.random.default_rng(i); q = tip * [0, 1, 1] + [-3.9, 0, .3]
                for m in range(11): d = np.array([g.uniform(-1.5, .4), g.uniform(-.1, 1.3), g.uniform(-.4, 1)]); A = cam.proj((q + d * (u * 9))[None])[0]; B = cam.proj((q + d * (u * 9 + .5 * (1 - u / .22)))[None])[0]; cv2.line(im, tuple(int(v) for v in A[:2] * 16), tuple(int(v) for v in B[:2] * 16), (.45, .85, 1.), 5, cv2.LINE_AA, 4)
        return im
    cam = Cam((-.6 - 2.2 * k, 3.2 + .4 * k, 22.5 - 1.4 * k), (1.9 - .3 * k, -2.3, 0), 47, roll=1.5 - 2 * k); return dict(cam=cam, bg=lambda cam: RIVER().render(cam, focus=21, blur=.8, t=t), light=RL, shadow=dict(blur=5, dark=.5), items=it, post=spark)

# ---------------------------------------------------------------- 38 "but by a secret."
@shot(38)
def s38(t, c):
    rk = rock_obj((-3.0, 0, -2.4), 1.05, 6, sdir=RS); hx = np.array([-2.6, 0, -1.6]); hx[1] = rock_top(rk.ms[0], hx[0], hx[2]) + .35
    r_ = ease(t, .1, .7); bow = ease(t, .95, 1.6); a = Act(actor("bride"), 3.6, 2.6, -62).sink(1., -2.); a.torso(0, .3 + .2 * bow, -.2, (0, 0, 0), (10 + 14 * bow, 0, 0), (6 + 26 * bow, -4, 5 + 3 * bow)); a.foot("L").foot("R"); a.hand("R", (0, 0, 0), (1, -.4, -.1), lerp((-.2, -.2, 1), (-.1, -.12, 1), r_), (.1, 1, .2), 12, 5, w=lerp((-.8, -1.4, 3.6), hx, r_)); a.hand("L", (.12, -.62, .42), (1, -.4, 0), (-.8, 0, .3), (0, .8, .6), 24, 2); a.done(); d = dur(38)
    k = t / d; cam = Cam((1.4 - 3.4 * k, 2.2 + 1.8 * k, 22.5 + 6.5 * ease(t, .6, 2.6)), (-1.0, -1.8 + .3 * k, 0), 44, roll=-1.5 + 1.5 * k); fo = ease(t, d - .85, d - .1); dk = np.array([8, 11, 23], np.float32) / 255
    return dict(cam=cam, bg=lambda cam: RIVER().render(cam, focus=21, blur=.8, t=t), light=RL, shadow=dict(blur=5, dark=.5), items=[rk, Fig("bride", a, dict(lid=.44 + .4 * bow, low=.1, look=(-.2, -.6), knit=-1.0, brow=.04, smile=-.45, tear=1., st=t * 1.2, squint=(.05, .05)), sdir=RS), reeds(-12, 6.5, 12, t, 14, 5.5), reeds(10.5, 4, 13, t, 14, 5.)], post=lambda im, cam: im * (1 - fo) + dk * fo)
