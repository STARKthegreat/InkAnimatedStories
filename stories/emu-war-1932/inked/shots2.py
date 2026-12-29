"""Shots 13 to 25: the war."""
from stagecraft import *

# 13 "One major, a handful of men,"
@shot(13)
def s13(t, c):
    k = ease(t, .0, dur(13)); it = []; sn = pop(t, .75, .95)
    for i, (n, x, z, yw) in enumerate((("major", -4.2, 2.5, 14), ("gunner", 1.0, -1.0, -4), ("sergeant", 5.6, -1.5, -12))):
        a = Act(actor(n), x, z, yw); u = sn if i else 0; a.torso(0, .25 * spring(t - .95, 3, 8) * (i > 0), 0, (0, 0, 0), (2 - 6 * u, 0, 0), (-3 * u + (4 * (1 - u)), 0, (6 if i == 1 else -5) * (1 - u) * (i > 0))); a.stand(.35 * (1 - u))
        if i == 0: a.hand("R", (.30, -.45 + .03 * math.sin(t * 6), .62), (1, -.5, -.3), (-.1, .35, 1), (.3, 1, -.2), (5, 60, 66, 70), 0, (36, 24)).fist("L", (.40, -.62, -.10), (1, 0, -.7), (-.7, -.3, .5), (.2, .9, .2))
        else: a.hand("L", (.20, -.92, .02), (.7, -.1, -1), (0, -1, .1), (1, 0, 0), 30, 0).hand("R", (.20, -.92, .02), (.7, -.1, -1), (0, -1, .1), (1, 0, 0), 30, 0)
        a.done(); it.append(who(n, a, [dict(knit=.4, lid=.3, smile=-.1, look=(.4, 0)), dict(FEAR, look=(-.3, .1)), dict(lid=.55 - .3 * sn, brow=-.01, smile=-.4, look=(0, 0))][i]))
    cam = cam_((-4.0 + 5.6 * k, 5.4, 25), (-3.2 + 5.6 * k, 4.6, 0), 42, t, -1.5 + 3 * k)
    return scene(cam, day(), it + [Obj(crate((3.4, GROUND, 5.5), 16))] + field(t, -8, cam=cam, focus=25), t, 25, 1.1, light=(-.3, .6, -.9))

# 14 "two Lewis guns, and ten thousand rounds of ammunition."
@shot(14)
def s14(t, c):
    it = []; hit = [said(83, 14) + .05 + .34 * i for i in range(6)]; J = jitter(t, hit, .16)
    for i, (x, z, yw, t0) in enumerate(((-3.0, 0, -28, said(80, 14)), (3.0, -1.5, 24, said(81, 14)))):
        u = t - t0; y = -4.6 + max(0, 13 * (1 - ease(u, -.22, 0.) ) if u < 0 else .35 * abs(spring(u, 3, 8))); it.append(Obj(lewis((x, y, z - 2.), nrm(np.array([math.sin(math.radians(yw)), .0, math.cos(math.radians(yw))]))), sdir=np.array([-.5, 1, .6])))
    for i, (x, y, z, yw) in enumerate(((-3.6, 0, -9.5, 6), (2.6, 0, -9.8, -7), (-.6, 2.74, -9.6, 3), (5.2, 2.74, -10, 9), (-6.2, 2.74, -9.4, -4), (1.6, 5.48, -9.7, -5))):
        u = t - hit[i]
        if u > -.3: it.append(Obj(crate((x, GROUND + y + (16 * (u / .3) ** 2 if u < 0 else .18 * abs(spring(u, 4, 10))), z), yw)))
    n = int(np.clip((t - said(84, 14)) * 26, 0, 46)); M = []; r = np.random.default_rng(3)
    for i in range(90):
        a = np.array([r.uniform(-6.5, 6.5), 0, r.uniform(3.5, 8.5)]); d = nrm(np.array([r.normal(), .05, r.normal()])); u = (t - said(84, 14)) - i / 48
        if u > 0: M += round303([a[0], GROUND + .25 + max(0, 9 - 26 * u * u) if u < .6 else GROUND + .25, a[2]], nrm(d + [0, 2 * max(0, .5 - u), 0]), .62)
    k = t / dur(14); cam = cam_(np.array([1.2 - 2.4 * k, 6.5 + 1.0 * k, 27 - 1.0 * k]) + J, np.array([0, -3.4 + .8 * k, -4]) + J, 42, t, 2 - 3 * k)
    return scene(cam, dirt(False), it + ([Obj(M, lw=.7, z=18.)] if M else []) + field(t, -16, cam=cam, focus=28), t, 28, .9, light=(-.45, .6, -.7), post=lambda im, cam: dust(im, cam, [(x, -7, t - h, i) for i, h in enumerate(hit) for x in ((-3.6, 2.6, -.6, 5.2, -6.2, 1.6)[i] - 2, (-3.6, 2.6, -.6, 5.2, -6.2, 1.6)[i] + 2) if i < 2], "#e2b088"))

# 15 "The guns open fire."
@shot(15)
def s15(t, c):
    go = said(91, 15) - .12; f = t - go; rate = 9.; b = burst_at(f, rate) if f > 0 else 0; at, aim = (.6, 3.0, 0), nrm(np.array([-.30, .02, 1.])); rec = .35 * b; k = t / dur(15); g = at_gun("gunner", at, aim, rec, bend=17, head=(-9 + 4 * b, 3, 3 * b), stag=1.8)
    s = Act(actor("sergeant"), 4.6, -5, -18); s.torso(0, .3, 0, (0, 0, 0), (10, 0, 0), (-4, 6, 0)); s.stand(.5)
    for S, q in (("L", 1), ("R", -1)): s.hand(S, (0, 0, 0), (1, .1, -.2), (-.15, 1, .1), (1, .1, -.2), 10, 3, w=s.sh["head"] + s.F @ np.array([q * 1.62, .05, .1]))   # fingers in his ears
    s.done(); mz = gun_at(np.asarray(at) - aim * rec, aim, (0, 0, 8.6)); on = f > 0 and (f * rate) % 1 < .55; J = np.array([math.sin(f * 61), math.cos(f * 47), 0]) * .13 * (f > 0); cam = cam_(np.array([-1.2 + .6 * k, 3.6, 20.5 - 1.5 * k]) + J, np.array([.3, 4.6, 0]) + J, 46, t, -3 + 2 * k)
    it = [who("gunner", g, dict(knit=.9, teeth=.95 * (f > 0), open=.18 + .2 * b, smile=-.6, wide=1.2, squint=(.6 * b, .75 * b), lid=.24, stretch=-.05 * b, sweat=.6, st=t), group="n"), Obj(lewis(at, aim, rec, spin=max(0, f) * rate * math.pi / 8), group="n", sdir=np.array([-.5, 1, .6])), who("sergeant", s, dict(lid=1.05, knit=.6, teeth=.9, wide=1.1, smile=-.5), blur=.5)]
    C_ = casings(gun_at(at, aim, (-.6, .3, -.3)), (-9, 9, 2), f, rate, 0, 99) if f > 0 else []
    return scene(cam, hot(), it + ([Obj(C_, lw=.6, shade=0., shadow=False, z=17)] if C_ else []) + field(t, 4, cam=cam, focus=20, tall=clearing((0, 3, 9, 5, .5)), wind=1.6), t, 20, 1.2, post=muzzle([(mz, 2.3 + .5 * math.sin(int(f * rate) * 2.4), int(f * rate))]) if on else None)

# 16 "The emus scatter."
@shot(16)
def s16(t, c):
    it = []; k = t / dur(16)
    for i, (x, z, yw, v, tn) in enumerate(((-.6, -9, -34, 17, 30), (2.6, -13, 52, 19, -30), (-1.0, -17, -100, 17, 40), (1.0, -26, 8, 20, -50), (2.0, -22, 104, 18, -40), (-3, -33, -46, 20, 40), (3, -40, 40, 21, 0), (12, -46, -80, 22, 0), (-14, -50, 80, 22, 0), (0, -56, 10, 22, 0))): it.append(Emu(emu_run(v * t + 3 * i, x, z, yw, t, i, turn=tn * math.sin(t * 7 + i), beak=.9), i, lid=.04, look=(.2, .1), n=150 if z > -15 else 60, wind=1.2, blur=0 if z > -22 else .7, lw=1. if z > -20 else .8))
    J = jitter(t, [0, .25, .5], .15); cam = cam_(np.array([0, .4 + 1.5 * k, 33]) + J, (0, .8, -8), 46, t, -3 + 5 * k, .8); r = np.random.default_rng(1)
    return scene(cam, hot(), it + field(t, -26, cam=cam, focus=30, hcol="#f0b860", wind=1.8), t, 28, 1., light=(.2, .5, 1.), shadow=dict(dark=.5, col="#4a2030"), post=lambda im, cam: dust(im, cam, [(-8 + 2.1 * j, 4 - 3.1 * j % 17, ((t * 1.9 + j * .37) % 1) * .8, j + 11 * int(t * 1.9 + j * .37)) for j in range(9)], "#f4cc92"))

# 17 "They are fast and hard to pin down."
@shot(17)
def s17(t, c):
    v = 36.; X0 = -14; look = ease(t, 1.0, 1.25); p = emu_run(v * t, X0, 0, 90, t, 0, turn=-34 * look, beak=.25 * (1 - look), head=-4 * look); cx = X0 + v * t + 2.6 - 2.0 * (1 - ease(t, 0, .7)); q = emu_run(v * 1.03 * t, X0 - 9.5, -7.5, 90, t, 3, beak=.6)
    cam = cam_((cx, 1.8, 39), (cx + .4, .4, 0), 42, t, 2 * math.sin(t * 2), .7); P = []; S_ = []
    for i in range(26):                                           # rounds kick up the dirt a step behind him
        th = i / 11.; u = t - th
        if 0 < u < .85: x = X0 + v * th - 7.5 - 2.5 * math.sin(i * 2.4); z = 2.2 * math.sin(i * 1.7); P.append((x, z, u, i)); S_.append((x, z, u, i))
    M = []
    for x, z, u, i in S_:
        r = np.random.default_rng(i)
        for j in range(4):
            vy = r.uniform(9, 19); y = GROUND + vy * u - 24 * u * u
            if y > GROUND: M.append(moved([lathe([(0, -.22), (.26, 0), (0, .24)], "clay" if j % 2 else "wood", n=6)], (x + r.uniform(-5, 2) * u, y, z + r.uniform(-3, 3) * u), rot(nrm(r.normal(0, 1, 3)), 700 * u))[0])
    return scene(cam, hot(), [Emu(q, 3, lid=.10, n=90, blur=.8, wind=1.3), Emu(p, 0, lid=.12 + .36 * look, look=(-.2 * look, 0), wind=1.4)] + ([Obj(M, lw=.7)] if M else []) + field(t, -13, cam=cam, focus=30, hcol="#f0b860", wind=1.5), t, 30, 1.3, light=(-.4, .5, .4), shadow=dict(dark=.55, col="#4a2030"), post=lambda im, cam: dust(im, cam, P + [(X0 + v * (t - a) - 2, 0, a, int((t - a) * 9)) for a in (.1, .22, .34)], "#f4cc92"))

# 18 "Then they wander away from the kill zone,"
@shot(18)
def s18(t, c):
    k = t / dur(18); lk = ease(t, .75, 1.0) * (1 - ease(t, 1.55, 1.8)); it = [Emu(emu_walk(7.2 * t, 2.8, 4, 171, t, 1, turn=-150 * lk, head=6 * lk), 1, lid=.45 + .5 * (abs(t - 1.28) < .05), wind=.2), Emu(emu_walk(7.6 * t, -3.8, -3, 186, t, 2, size=1.05), 2, wind=.2), Emu(emu_walk(7 * t, 6.0, -13, 176, t, 3), 3, n=90), Emu(emu_walk(7.4 * t, -7.5, -17, 183, t, 4), 4, n=80), Emu(emu_walk(7.4 * t, .5, -25, 180, t, 5), 5, n=60, blur=.6)]
    sg = sign((-1.9, GROUND, 9), "KILL\nZONE", 10, 4, w=4.8, h=3.2, size=170, post=5.6)
    cam = cam_((-1.0 + 1.5 * k, 3.4, 31), (0, .8, -6), 42, t, -1)
    return scene(cam, day(), it + [Obj(sg)] + field(t, -42, cam=cam, focus=30), t, 30, 1., light=(-.4, .6, .6), post=lambda im, cam: dust(im, cam, [(2.8, 4 - 7.2 * t + 4 * ((t * 1.5) % 1), ((t * 1.5) % 1) * .6, int(t * 1.5))], "#ecc48e"))

# 19 "and the soldiers chase them across the wheat."
@shot(19)
def s19(t, c):
    v = 25.; k = t / dur(19); it = [Emu(emu_run(26 * t, 4.0, 4, 4, t, 1, beak=.2, stride=10.5), 1, lid=.30, wind=1.2)]
    for i, (n, x, z, ph, e) in enumerate((("major", -2.2, -5.5, 0, dict(RAGE, open=.55)), ("gunner", 2.0, -11, .4, dict(FEAR, open=.3, sweat=1., st=t)), ("sergeant", -6.0, -14, .7, dict(knit=.4, puff=.7 * (.5 + .5 * math.sin(t * 12)), sweat=1., st=t, lid=.3, smile=-.4)))):
        r = run(actor(n), v * t * (1 - .03 * i), x, z, 4, phase=ph, lean=16, head=(-10, 0, 0), arms="L" if i == 0 else True)
        if i == 0: r.hand("R", (.10, .35 + .05 * math.sin(t * 14), .85), (1, -.5, 0), (.05, .45, 1), (.1, 1, -.3), (4, 64, 70, 74), 0, (38, 26))
        r.done(); it.append(who(n, r, e, tip=(-10, 0, 4 * math.sin(t * 13 + i)), blur=0 if i == 0 else .5))
    z0 = v * t; J = np.array([.18 * math.sin(t * 19), .22 * abs(math.sin(t * 12)), 0]); cam = cam_(np.array([.4, 4.6, 27 + z0]) + J, np.array([.3, 2.6, -4 + z0]) + J * .5, 45, t, 3 * math.sin(t * 2.6), .8)
    lane = lambda x, z, t: np.clip(.40 + .6 * ease(abs(0), 0, 1) + .55 * np.clip((np.abs(x - .4) - 6.5) / 2.5, 0, 1), 0, 1)
    ln = lambda x, z, t: np.clip(.30 + .7 * np.clip((np.abs(x - .4) - 5.5) / 3., 0, 1), 0, 1)
    F = [Row(z, t, int(i), (lambda x, t_, z=z: ln(x, z, t_)), 1.8, haze=float(np.clip((27 + z0 - z - 35) / 190, 0, .75)), hcol="#f3cd80", soft=1.2 if (27 + z0 - z) > 60 or (27 + z0 - z) < 11 else 0.) for i, z in enumerate(np.arange(-150, 82, 3.2)) if 3 < 27 + z0 - z < 60 or 60 <= 27 + z0 - z < 190 and i % 3 == 0]
    return scene(cam, day(), it + F, t, 30, 1.2)

# 20 "Week after week, the shooting goes on."
@shot(20)
def s20(t, c):
    f = t - .15; rate = 7.; b = burst_at(f, rate) if f > 0 else 0; at, aim = (-1.5, 2.6, 0), nrm(np.array([-.92, .03, .30])); rec = .3 * b; k = t / dur(20); g = at_gun("gunner", at, aim, rec, bend=22, head=(-4 + 3 * b, 0, 9 * math.sin(t * .8)), stag=1.4)
    m = Act(actor("major"), 5.2, -7, -52); m.torso(0, 0, 0, (0, 0, 0), (4, 0, 0), (-4, 5 * math.sin(t), 0)); m.stand(.4); e_ = m.sh["head"] + m.F @ np.array([0, .62, 2.35])
    for S, q in (("L", 1), ("R", -1)): m.fist(S, (0, 0, 0), (1, -.6, -.1), (-.3, .5, .8), (.8, .5, -.2), w=e_ + m.F @ np.array([q * 1.15, -.75, .15]))
    m.done(); fx = m.p.P["head"] + m.p.Rg["head"] @ np.array([0, .60, 2.1]); R = m.p.Rg["head"]; bino = [tube([fx + R @ np.array([q * .42, 0, -.65]), fx + R @ np.array([q * .42, 0, .5]), fx + R @ np.array([q * .50, 0, 1.3])], [.30, .34, .46], "gunmetal_d", n=16) for q in (-1, 1)]
    mz = gun_at(np.asarray(at) - aim * rec, aim, (0, 0, 8.6)); on = f > 0 and (f * rate) % 1 < .5; cam = cam_((1.6 - 1.2 * k, 4.0, 31 - 2 * k), (-.2, 3.4, 0), 44, t, 1); C_ = casings(gun_at(at, aim, (.6, .3, -.3)), (4, 9, 8), f, rate) if f > 0 else []; G_ = (.80, .70, .82)
    b0 = np.asarray(at) + nrm(aim * [1, 0, 1]) * 5.4; cr = [Obj(crate((b0[0], at[1] - 5.65 - 2.7 * i, b0[2]), -75 + 9 * i), grade=G_) for i in range(3)]
    return scene(cam, eve(), [who("gunner", g, dict(lid=.62, brow=.0, smile=-.6, knit=-.3, open=.1 * b), group="n", grade=G_), Obj(lewis(at, aim, rec, spin=max(0, f) * rate * math.pi / 8), group="n", grade=G_, sdir=np.array([.2, 1, -.6])), who("major", m, dict(knit=.5, smile=-.4), group="m", grade=G_), Obj(bino, group="m", grade=G_)] + cr + ([Obj(C_, lw=.6, shade=0., shadow=False, z=26)] if C_ else []) + field(t, 5, cam=cam, focus=28, hcol="#e08a50", grade=(.86, .70, .74), tall=clearing((-3, 2, 9, 6, .5))), t, 28, 1., post=muzzle([(mz, 2.1 + .5 * math.sin(int(f * rate) * 2.4), int(f * rate))]) if on else None)

# 21 "Thousands of rounds disappear into the dust."
@shot(21)
def s21(t, c):
    r = np.random.default_rng(6); M = []; F_ = []; k = t / dur(21)
    for i in range(150):                                          # a heap that keeps growing
        a, q = r.uniform(0, 6.28), r.random() ** .6; R_ = 6.4 * q; hgt = 3.0 * (1 - q) ** 1.1 * r.uniform(.55, 1); d = nrm(np.array([r.normal(), r.normal() * .35, r.normal()])); P = np.array([R_ * math.cos(a), GROUND + .25 + hgt, R_ * math.sin(a) * .8]); land = -1.2 + 3.5 * (i / 150)
        if t > land: M += round303(P, d, 1.25)[:1]
        elif t > land - .42: u = (land - t) / .42; F_ += round303(P + [(-2.5 - r.uniform(0, 2)) * u, 13 * u + 0 * u * u, 2 * u], rot(X, 900 * u) @ d, 1.25)[:1]
        else: r.uniform(0, 2) if False else None
    J = np.array([math.sin(t * 57), math.cos(t * 43), 0]) * .05; cam = cam_(np.array([1.5 - 3 * k, -.6 + 1.0 * k, 17.5 - .5 * k]) + J, np.array([0, -6.2, 0]) + J, 40, t, -2 + 3 * k)
    D_ = [(r2 * 1.0, -6 - 2 * (j % 3), ((t * 1.1 + j * .23) % 1) * .88, j + 17 * int(t * 1.1 + j * .23)) for j, r2 in enumerate(np.linspace(-11, 11, 12))]
    return scene(cam, dirt(False), [Obj(M, lw=.8, sdir=np.array([-.5, 1, .5]))] + ([Obj(F_, lw=.8, shade=0., z=12.)] if F_ else []) + field(t, -15, cam=cam, focus=18, soft=2.2), t, 17, 1.3, light=(-.5, .55, -.6), post=lambda im, cam: dust(im, cam, D_, "#eec294"))

# 22 "And the emus keep moving from field to field, feeding as they go."
@shot(22)
def s22(t, c):
    k = t / dur(22); it = []
    for i, (x, z, v, ph) in enumerate(((-13, 1.5, 6.6, 0), (-3.2, -3.5, 6.2, 1.3), (-23, -5.5, 7., 2.4), (6, -10, 6.4, 3.3), (-31, 0, 6.8, .7))):
        s = math.sin(t * 1.9 - ph * 1.7 + .4); d = float(np.clip(.5 + 1.1 * s, 0, 1)); g = max(0, math.sin(t * 16 + i)) * (d < .35); it.append(Emu(emu_walk(v * t, x, z, 88 + 3 * i, t, i, down=d * .95, beak=.3 + .5 * g, turn=-14 if i % 2 else 8), i, wind=.25, n=170 if z > -8 else 90))
    cx = -8 + 6.2 * t; cam = cam_((cx, .8 + 1.4 * k, 41), (cx + .6, -.4, -4), 43, t, 1 - 2 * k)
    keep = lambda x, z, t: np.clip(.22 + .78 * np.clip((x - (-1 + 6.4 * t) - .35 * z) / 5., 0, 1), 0, 1)     # what they leave behind them
    return scene(cam, day(), it + [Obj(fence(-32, 46, -13.5, broken=(3, 4, 7, 8), gap=(5,)))] + [Row(z, t, i, (lambda x, t_, z=z: keep(x, z, t_)), 1., soft=0 if z < 8 else 1.6) for i, z in enumerate((10, 4.5, -1.5, -6.5, -10))] + field(t, -18, cam=cam, focus=30, seed=5), t, 30, 1., light=(-.4, .6, .5))

# 23 "With prices collapsed, a lost harvest can mean a lost farm."
@shot(23)
def s23(t, c):
    hits = [.55, 1.15, 1.75]; k = t / dur(23); a = Act(actor("farmer"), -3.6, 0, 52); u = 0.
    for h in hits: u = max(u, ease(t, h - .42, h - .14) * (1 - ease(t, h - .10, h)))
    rest = ease(t, 2.0, 2.5); a.torso(0, .1, .3 * (1 - u), (0, 0, 0), (8 + 6 * (1 - u) * (1 - rest) + 8 * rest, 8 - 18 * u, 0), (4 + 14 * rest, 6, 0)); a.stand(.4, .8); top = np.array([2.2, .9 - .28 * sum(t > h for h in hits), 2.2]); hp = lerp(top + [-3.2, .35, -.6], top + [-5.6, 5.2, -1.4], u); hp = lerp(hp, a.shoulder("R") + a.L2W("R", (.25, -.85, .15)) * a.La, rest); hd = nrm(lerp((1., .05, .2), (.1, 1., .1), u)); hd = nrm(lerp(hd, (.15, -1, .2), rest))
    a.fist("R", (0, 0, 0), (1, -.5, -.6), a.F.T @ hd * [-1, 1, 1] * 0 + np.array([0, .1, 1]), (1, .1, 0), w=hp).fist("L", (0, 0, 0), (.8, -.7, -.2), (0, .0, 1), (1, .2, 0), w=lerp(top + [-1.0, -3.2, -.9], a.shoulder("L") + a.L2W("L", (.25, -.88, .1)) * a.La, rest)); a.done(); hn = a.p.P["wrist.R"] + a.p.Rg["wrist.R"] @ np.array([0, 0, 0]); hh = hn + (hp - hn) + nrm(hd) * .2
    ham = [tube([hh - hd * 1.0 + [0, 0, .5], hh + hd * 3.2 + [0, 0, .5]], .15, "wood", "spear", 9)]; e = hh + hd * 3.2 + [0, 0, .5]; q = nrm(np.cross(hd, Z)); ham.append(tube([e - q * .9, e + q * .9], .42, "gunmetal", n=14)); J = jitter(t, hits, .14)
    sg = sign((2.4, GROUND - .28 * sum(t > h for h in hits), 1.4), "FOR\nSALE", -14, 4 * spring(t - max([h for h in hits if t > h], default=-9), 4, 7) - 2, w=7.4, h=5.0, size=176, post=10.6)
    cam = cam_(np.array([1.6 - 1.6 * k, 4.4, 31.5 - 4 * k]) + J, np.array([.4, 2.6 + .8 * k, 0]) + J, 42, t, -1)
    return scene(cam, dirt(), [who("farmer", a, dict(WOE, knit=-.9 + 1.2 * u, teeth=.8 * u, look=(.4 * (1 - rest), -.2 - .4 * rest), tear=1. * (t > 2.4), st=t), group="s"), Obj(ham, group="s"), Obj(sg, sdir=np.array([-.4, 1, .8])), Obj(fence(-32, 30, -14, broken=(5,)), blur=.7)], t, 25, 1.1, light=(-.4, .65, -.7))

# 24 "Every week the wheat falls, and every week the farmers lose more,"
@shot(24)
def s24(t, c):
    k = t / dur(24); fr = lambda z: 8.0 - 2.7 * t + 1.5 * math.sin(z * .9); fall = lambda x, z, t_: np.clip(.10 + .90 * np.clip((-(x - fr(z) * 1.) ) / 1.8, 0, 1), 0, 1)     # a front of falling wheat, right to left
    it = []
    for i, (z, o) in enumerate(((3.5, 0.5), (-6, 3.5), (-14, 1.0))): d = .5 + .5 * math.sin(t * 5 + i * 2); it.append(Emu(emu_walk(2.7 * t, 8.0 + 1.5 * math.sin(z * .9) + 5.6 + o, z, -90 + 4 * i, t, i, down=.55 + .4 * d, beak=.8 * (1 - d)), i, n=150))
    a = Act(actor("farmer"), -4.6, -2.5, 24); s = ease(t, 1.8, 2.3); a.torso(0, .3 * s, 0, (0, 0, 0), (2 + 10 * s, 6, 0), (10 * s, 14 - 10 * s + 3 * math.sin(t * 9) * s, 0)); a.stand(.4)
    for S, q in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, .2, .1), lerp((0, -1, .2), (-.55, .55, -.45), s), lerp((1, 0, .1), (.6, .5, .6), s), 22, 7, w=lerp(a.shoulder(S) + a.L2W(S, (.28, -.84, .15)) * a.La, a.sh["head"] + a.F @ np.array([q * 1.75, .75, .75]), s))
    a.done(); cam = cam_((1.0 - 2.2 * k, 5.2, 29 - 3 * k), (-.6, 1.6 + .8 * k, 0), 44, t, 1.5 - 3 * k)
    return scene(cam, dayfarm(DIRT, 14, -90, "f24"), it + [who("farmer", a, dict(WOE, open=.25 + .4 * s, pop=(.4 * s, .3 * s), look=(.5 * (1 - s), 0), teeth=.3))] + field(t, 6.5, -75, cam=cam, focus=27, tall=fall), t, 27, 1., light=(-.4, .6, .5))

# 25 "while the soldiers are still not getting the birds to stop."
@shot(25)
def s25(t, c):
    k = t / dur(25); gr = .95; it = []; take = ease(t, gr, gr + .45); wake = pop(t, gr + .35, gr + .6)
    a = Act(actor("sergeant"), -2.2, 0, 14); a.torso(0, 5.6, -1.0, (0, 0, 0), (12 - 10 * wake, 0, 0), (24 - 26 * wake + 2 * math.sin(t * 3) * (1 - wake), 10 - 34 * wake, 7 * (1 - wake))); a.foot("L", 1.1, 4.2, 14, pitch=-8).foot("R", 1.0, 3.6, 14, pitch=-8); a.hand("L", (.12, -.62, .55), (1, -.2, 0), (-.4, -.2, 1), (.2, 1, 0), 26, 3).hand("R", lerp((.12, -.64, .52), (.30, .15, .55), wake), (1, -.2, 0), lerp((-.4, -.2, 1), (-.4, 1, .1), wake), (.2, .6, .3), 24, 6); a.done()
    g = Act(actor("gunner"), 3.4, -1.2, -16); g.torso(0, 5.6, -.8, (0, 0, 0), (4, 0, 0), (8 + 2 * math.sin(t * 2.6), 26 * 0 + 12, -12)); g.foot("L", .9, 4.6, 12, pitch=-8).foot("R", 1.1, 5.0, 12, pitch=-8); g.hand("L", (.15, -.66, .5), (1, -.2, 0), (-.3, -.3, 1), (.2, 1, 0), 30, 3).hand("R", (.15, -.66, .5), (1, -.2, 0), (-.3, -.3, 1), (.2, 1, 0), 30, 3); g.done()
    hp = a.p.P["head"] + a.p.Rg["head"] @ np.array([0, 2.4, 0]); dn = ease(t, .30, gr - .05) * (1 - ease(t, gr + .05, gr + .55)); e = emu_stand(-9.6, -2.0, 80, 0, t, 1, neck=TALL * (1 - dn) + np.array([40, 24, 6, 0]) * dn + np.array([-8, 0, 0, 0]) * take, turn=-8 * take, head=8 * dn, beak=.65 * (t < gr) * dn + .3 * (t >= gr))
    bk = e.at("head", (0, 15.5, 6.0)); hat_ = hat(None, "slouch", at=bk + np.array([.9, -1.1, .2]), R=euler(0, 20, -28 + 8 * math.sin(t * 9)) , k=1.55) if t >= gr else None
    it += [who("sergeant", a, dict(lid=1.1 - 1.0 * wake, open=.22 * (1 - wake) * (.5 + .5 * math.sin(t * 3)) + .35 * wake, pop=(.7 * wake, .6 * wake), brow=.08 * wake, smile=-.3, look=(-.6, .4)), hatted=t < gr), who("gunner", g, dict(lid=1.1, open=.15 + .1 * math.sin(t * 2.6), smile=-.2), tip=(16, 0, 0)), Emu(e, 1, lid=.42, look=(.2, 0), group="h")]
    if hat_: it.append(Obj(hat_, group="h", shadow=False))
    it += [Obj(crate((-2.6, GROUND, -3.8), 6)), Obj(crate((3.2, GROUND, -4.4), -8)), Obj(crate((0, GROUND + 2.72, -4.4), 3))]
    cam = cam_((-.2, 2.4, 33 - 3 * k), (-.5, .9 + 1.0 * k, 0), 42, t, -1)
    return scene(cam, day(), it + field(t, -9, cam=cam, focus=27), t, 27, 1.1, light=(-.35, .6, .7))
