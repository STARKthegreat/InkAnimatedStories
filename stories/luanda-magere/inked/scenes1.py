"""Shots 1 to 12: the stone warrior, the raids, the whispers and the council."""
from film import *
from room import Room, Meadow, flames, logs, glow, stone_ball
BGS = {}
def once(k, f):
    if k not in BGS: BGS[k] = f()
    return BGS[k]
SUNK = lambda: once("dusk", lambda: Plain(DUSK, seed=4, sun_az=(.17, .115), shade=lambda x, z: 5 * np.sin(x * .05 + 1) + (z - 14) * .55))
RAIDP = lambda: once("raid", lambda: Plain(RAID, seed=8, sun_az=(-.20, .10), trees=11, bushes=560))
PLAINS = lambda: once("plains", lambda: Plain(GOLDEN, seed=12, sun_az=(.24, .10), trees=10, water=lambda x, z: (-z - 135 + 10 * np.sin(x * .02)) * .5 * (z > -620)))
NIGHTP = lambda: once("night", lambda: Plain(NIGHT, seed=5, moon=(.17, .40), stars=True, trees=9, bushes=460))
VILL = lambda: once("vill", lambda: Plain(VILLAGE, seed=3, sun_az=None, bushes=70, trees=7, keep=lambda x, z: z > -46, huts=sum([hut(x, z, seed=i, door=d) for i, (x, z, d) in enumerate([(-46, -78, .5), (40, -92, -.4), (-4, -150, 0), (96, -140, -.6), (-112, -150, .6)])], [])))
WS = ("warrior", "warrior_b", "warrior_y", "warrior_o")               # four different men
NG = (.62, .70, 1.02)                                           # moonlight on a figure
LOW = np.array([-.45, .55, -1.])                                # evening sun, behind and to the left

# ---------------------------------------------------------------- 1 "Spears bounce off his body."
@shot(1)
def s1(t, c):
    hits = [.10, .72, 1.42]; j = sum(spring(t - h, 3., 7.) for h in hits); br = math.sin(t * 2.2) * .05; sm = ease(t, 1.52, 1.78)
    a = Act(actor("luanda"), 0, 0, 6); a.torso(.25 * spring(t - .1, 2, 6) - .3 * spring(t - .72, 2, 6) + .25 * spring(t - 1.42, 2, 6), .1 - br, -.35 * j, (0, 0, 0), (3 - 5 * j, 4 * spring(t - .72, 2, 5), 0), (5 - 5 * sm + 4 * j, -10 + 12 * sm + 5 * spring(t - 1.42, 2, 5), 7 * sm)); a.fist("L", (.42, -.80, .22)).fist("R", (.42, -.80, .22)).stand(.1); a.done(); p = a.p
    H = [p.at("spine01", (-.9, .2, 1.9)), p.at("spine01", (1.05, 1.1, 1.55)), p.at("neck01", (-.75, .15, .75))]; D = [(.62, -.42, -1), (-.8, -.12, -1), (.95, .12, -.75)]; O = [(-1., .75, .7), (1.2, .85, .5), (-1.1, .9, .5)]; ex = []
    for k in range(3): ex += bouncer(t, hits[k], H[k], np.array(D[k]), O[k], spin=(7, -8, 9)[k])
    k = ease(t, 0, 2.04); cam = Cam(np.array([1.6 - .5 * k, 7.0 + .3 * k, 11.4 - 2.0 * k]) + jitter(t, hits, .20), (.05, 8.55 + .1 * k, 0), 48, roll=-2 + 2 * k)
    e = dict(lid=.34 + .12 * sm + .4 * j * (j > 0), knit=.85 * (1 - .8 * sm), brow=-.02 + .03 * sm, look=(.35 * (1 - sm) - .25 * ease(t, .5, .6) * (1 - ease(t, .95, 1.1)), -.1), smile=-.45 + .75 * sm, smirk=.45 * sm, arch=(0, .5 * sm), wide=1.05, sneer=.3 * (1 - sm), stretch=-.03 - .05 * max(0, j) + .02 * sm, squint=(.10 * sm, -.12 * sm))
    return dict(cam=cam, bg=lambda cam: SUNK().render(cam, focus=14, blur=1.05, t=t), items=[Fig("luanda", a, e, extra=ex, sway=(.25 * j, -.1 - .4 * j + .1 * br), sdir=(-.5, 1, .8), after=flash([(hits[i], H[i] + np.array([0, 0, .3]), i + 1) for i in range(3)], t, .8), shadow=False)])

# ---------------------------------------------------------------- 2 "This is Luanda Magere,"
@shot(2)
def s2(t, c):
    k = ease(t, 0, 1.75); s = ease(t, .1, 1.5); a = Act(actor("luanda"), 0, 0, 14); a.torso(.45, .25 - .15 * s, 0, (0, -6, 3), (-4 * s, 8, -3), (10 - 20 * s, -10 + 4 * s, 0)); a.stand(.55, .5, 18)
    c1, d1 = a.grip("L", (.62, -.18 + .05 * s, .42), (.05, 1, .04), (1, .1, .2), pole=(1, -.6, -.6), flip=1); a.grip("R", (.50, -.52, .45), (0, 1, .1), (-.2, .1, 1), pole=(1, -.5, -.7), flip=-1); a.done(); hs = a.p.P["wrist.R"]; sh = shield(hs + a.F @ np.array([-.55, .1, 1.35]), a.F @ np.array([-.35, .06, 1]), a.F @ np.array([.10, 1, .03]), "luo", 9.4, 2.35, 1.0)
    cam = Cam((-3.2 + 1.3 * k, -7.0 + .3 * k, 17.5 + 3.2 * k), (.05, -4.2 + 6.6 * k, 0), 61, roll=3 - 3 * k); base = GROUND; tail = c1 * [1, 0, 1] + [0, base, 0] - d1 * [1, 0, 1] * 8
    e = dict(lid=.34, knit=.7 - .5 * s, brow=-.01, smile=-.35 + .65 * s, smirk=.4 * s, arch=(0, .6 * s), look=(0, -.3))
    return dict(cam=cam, bg=lambda cam: SUNK().render(cam, focus=20, blur=.8, t=t), light=LOW, shadow=dict(blur=4), items=[Fig("luanda", a, e, extra=[spear_mesh(c1 - d1 * (c1[1] - base) / d1[1], c1 + d1 * 6.4, r=.11, blade=3.6, bw=.6), sh], sway=(.10 * math.sin(t * 3), -.15), sdir=(-.5, 1, .9))])

# ---------------------------------------------------------------- 3 "the Luo warrior whose flesh is stone."
@shot(3)
def s3(t, c):
    up = ease(t, 0, .50); cl = ease(t, .66, .80); cr = ease(t, .85, 2.1); q = spring(t - .78, 5, 7); a = Act(actor("luanda"), 0, 0, 0); a.torso(0, .1, 0, (0, 0, 0), (4, 10, 0), (12, 4, 0)); a.stand(.2); w = np.array([-1.75, 1.2 + 6.3 * up + .12 * q, 6.4]); cu = [16 + 64 * cl, 18 + 62 * cl, 20 + 60 * cl, 24 + 56 * cl]
    a.hand("R", (0, 0, 0), (1.2, -1, .2), lerp((-.12, 1, -.16), (.05, 1, .2), cl), lerp((.25, .1, -1.), (1, .05, .32), cl), cu, 7 * (1 - cl), (20 + 30 * cl, 10 + 30 * cl), w=w); a.fist("L", (.4, -.85, .1)); a.done()
    k = ease(t, 0, 2.37); cam = Cam(np.array([-1.3, 7.7, 15.3 - 1.5 * k]) + jitter(t, [.78], .12), (-1.35, 8.25 + .1 * k, 6), 46, roll=2 * math.sin(t * .8)); G = np.array(bgr("#9a94a0"), np.float32)
    e = dict(lid=.36, knit=.95, brow=-.03, smile=-.55, look=(-.35, -.15), sneer=-.35 * cl)
    return dict(cam=cam, bg=lambda cam: SUNK().render(cam, focus=9, blur=1.1, t=t), items=[Fig("luanda", a, e, lw=1.0, cracks=dict(amount=cr * 1.05, n=26, where=("arms", "hands", "head"), seed=11), sdir=(-.7, .8, .6), tone=lambda C_: C_ * (1 - .16 * cr) + (C_.mean(1, keepdims=True) * .45 + G * .55) * .16 * cr, after=flash([(.78, a.p.at("finger3-1.R", (0, 0, .5)), 7)], t, .32) if t < 1.2 else None, shadow=False)])

# ---------------------------------------------------------------- 4 "On the plains by Lake Victoria,"
@shot(4)
def s4(t, c):
    k = t / 1.75; it = []
    for i, (x, z, yaw, co, g, d) in enumerate([(-9.5, -4, 78, 0, .95, .0), (13.5, -26, -80, 1, .1, 2.2), (-13, -40, 84, 3, 1., 1.2), (6, -62, 100, 2, .0, 2.8), (33, -56, -95, 4, .9, 0), (-32, -74, 70, 5, .3, 1.), (-6, -96, 85, 1, 1., 0)]):
        gr = g * (.9 + .1 * math.sin(t * 2 + i)); it.append(Cow(cow.cow_walk(d * t + i * 1.7, x, z, yaw, gr, t, i + 2), co, i + 2, blur=max(0, (-z - 40) * .03)))
    h = Act(actor("man_b"), 8.2, 2, -16); h.torso(.5, .1, 0, (0, 0, -3), (4, -4, 3), (2, 26 - 14 * k, 4)); h.foot("L", .1, 0, 14); h.foot("R", .1, .2, 24); c1, d1 = h.grip("R", (.35, -.12, .55), (0.05, 1, .02), (-.3, .2, 1), flip=-1); h.hand("L", (.30, -.80, .25), curl=30); h.done(); it.append(Fig("man_b", h, dict(lid=.36, smile=.55, look=(.4, 0)), extra=[tube([c1 - d1 * (c1[1] - GROUND), c1 + d1 * 5], .11, "wood", "spear")], sway=(0, 0)))
    cam = Cam((-.5 + 3.5 * k, 9.5 + 1.5 * k, 44), (2.2 + 1 * k, -.6, -10), 44); return dict(cam=cam, bg=lambda cam: PLAINS().render(cam, focus=42, blur=.5, t=t), light=(-.55, .5, -1.), shadow=dict(blur=3, dark=.55), items=it)

def SHOUT(i, o):
    """A war cry, each man in his own way: full-throated, through the teeth, a long call, a snarl. o = 0..1."""
    return (dict(open=.90 * o, teeth=.55, wide=1.15, knit=1., lid=.30, smile=-.55, crease=.5), dict(open=.32 * o, teeth=.9, wide=1.2, knit=1., lid=.36, smile=-.8, crease=.6),
            dict(open=.75 * o, round=.55, teeth=.1, knit=.85, lid=.20, smile=-.2), dict(open=.58 * o, teeth=.75, wide=1.2, knit=1., lid=.32, sneer=-.6, smile=-.6, crease=.4))[i % 4]

# ---------------------------------------------------------------- 5 "the Luo and the Nandi raid each other's cattle."
@shot(5)
def s5(t, c):
    v = 46.; z0 = -118.; it = []; roar = lambda i: .45 + .55 * abs(math.sin(t * 7 + i * 1.7))
    for i, (x, z, co, y) in enumerate([(4.6, 9, 0, 0), (-6.0, 3, 2, 0), (8.5, -11, 1, 0), (-15.5, -6, 3, 0), (7, -30, 5, 0)]): it.append(Cow(cow.cow_run(v * t + i * 5.3, x, z0 + z - i * 5.3, y, t, i), co, i, eye=1.6, blur=max(0, (z - 6) * .45)))
    for i, (x, z, ph) in enumerate([(-8.5, -22, 0.), (-1.0, -34, .37), (-16.5, -31, .7)]):
        a = run(actor(WS[i]), v * t, x, z0 + z, 0, phase=ph + .1, lean=22, arms="L", head=(-6, 6 * math.sin(t * 3 + i), 0)); sp = .15 * math.sin(2 * math.pi * a.p.ph * 2); cc, d = a.grip("R", (.30, .62 + sp, -.05), (.10, -.10 + .06 * math.sin(t * 9 + i), 1), (-.3, .2, -1), pole=(1, .1, -.4), flip=1); a.done()
        it.append(Fig(WS[i], a, SHOUT(i, .35 + .5 * roar(i)), sk=f"r{i}", extra=[spear_mesh(cc - d * 5.5, cc + d * 7.5)], sway=(.1 * math.sin(t * 9 + i), -.45)))
    loc, ro = shake("INVESTIGATION", t); z = z0 + v * t; cam = Cam(np.array([17 - 3 * t, .4 + .4 * math.sin(t * 16), z + 40]) + loc * 1.2, (-3.0, .6 + .3 * math.sin(t * 16 + 1), z - 12), 47, roll=2.2 * math.sin(t * 2.1)); pf = [(x + 3 * math.sin(n * 2.1), z0 + v * (n * .11) + 5 - (n % 4) * 13, t - n * .11, n) for n in range(-4, 24) for x in (-6, 7)]
    return dict(cam=cam, bg=lambda cam: RAIDP().render(cam, focus=30, blur=.8, t=t), light=(-.5, .55, -1.), shadow=dict(blur=4, dark=.55), items=it, pre=lambda im, cam: dust(im, cam, pf, "#f6b988"))

# ---------------------------------------------------------------- 6 "And every raid ends the same way."
@shot(6)
def s6(t, c):
    v = 40.; z0 = -70.; it = []
    for i, (x, z, ph, hd) in enumerate([(-3.4, 0, 0., (-4, -16, 0)), (4.6, -8, .45, (-2, 14, 0)), (-9.5, -17, .8, (0, 0, 6)), (11.5, -24, .2, (0, -8, 0))]):
        lk = ease(math.sin(t * 2.6 + i * 1.4), .2, .9); a = run(actor(WS[i]), v * t, x, z0 + z, 0, phase=ph, lean=14, head=(hd[0] + 13, hd[1] + (62 if i % 2 else -62) * lk, hd[2])); a.done(); o = (.10, .0, .16, .05)[i] * (.6 + .4 * math.sin(t * 8 + i))
        it.append(Fig(WS[i], a, dict(open=o, teeth=(0, .55, 0, .3)[i], wide=(1., 1.12, .95, 1.05)[i], smile=(-.5, -.35, -.3, -.6)[i], pop=((.75, .75), (.55, .7), (.9, .9), (.6, .6))[i], lid=.05, knit=(-1., -.6, -.9, -1.)[i], brow=.10, sweat=.8, st=t * 3 + i, look=((-.7 if i % 2 else .7) * lk, 0)), sk=f"f{i}", sway=(.12 * math.sin(t * 9 + i), -.6), blur=0))
    l = Act(actor("luanda"), .8, z0 - 34, 0); l.torso(0, .1, 0, (0, 0, 0), (0, 0, 0), (6, 0, 0)); l.fist("L", (.42, -.8, .15)).fist("R", (.42, -.8, .15)).stand(.5); l.done(); it.append(Fig("luanda", l, dict(lid=.36, knit=.7), sway=(.08 * math.sin(t * 3), 0)))
    z = z0 + v * t; u = t - .15; s_ = np.array([8.2 - 3 * u, -3.5 + 9 * u - 26 * u * u, z0 + 6 + 30 * u]); s_[1] = max(s_[1], GROUND + .5); ang = 420 * min(u, .72); it.append(Obj([shield(s_, rot(X, ang) @ np.array([0, .25, 1.]), rot(X, ang) @ rot(Z, 30) @ Y, "nandi", 6.4, 1.6)], shadow=True))
    loc, ro = shake("INVESTIGATION", t + .7); cam = Cam(np.array([-.5, -3.2 + .5 * math.sin(t * 15), z + 21]) + loc, (.8, 2.6, z - 12), 52, roll=-2.5 + 2 * math.sin(t * 2)); pf = [(x, z0 + v * n * .13 - (n % 3) * 8, t - n * .13, n) for n in range(-3, 20) for x in (-4, 5, 11)]
    return dict(cam=cam, bg=lambda cam: RAIDP().render(cam, focus=24, blur=.75, t=t), light=(-.5, .55, -1.), shadow=dict(blur=4, dark=.55), items=it, pre=lambda im, cam: dust(im, cam, pf, "#f6b988"))

# ---------------------------------------------------------------- 7 "Luanda walks into the Nandi spears alone,"
def line_man(x, z, t, tgt, back, seed, side=1):
    """A Nandi spearman with his back to us: spear levelled at Luanda, giving ground as he comes."""
    b = actor("warrior").D["b"]; r = np.random.default_rng(seed); p = Pose(b); br = .10 * math.sin(2 * math.pi * (t * 1.1 + r.random())); rec = back; T = rot(Y, 180)
    hp = np.array([x, -1.35 - .35 * rec + br * .4, z + 1.5 * rec]); hips = T @ euler(10 - 6 * rec, -28 * side, 0); chest = T @ euler(15 - 16 * rec, -40 * side, 0); aim = nrm(tgt - (hp + [0, 6, 0])); yaw = math.degrees(math.atan2(-aim[0], -aim[2])); head = T @ euler(3 - 5 * rec, yaw, 4 * rec)
    p.torso(hp, hips, chest, head); c = hp + np.array([-.9 * side, 3.7 + br, -.6]); d = nrm(tgt - c + [0, .4 * math.sin(t * 7 + seed), 0]); mid = c + chest @ np.array([0, 0, .9]); bh = mid - d * 2.6 + [0, -.2, 0]; fh = mid + d * 2.2
    p.grip("R", bh, d, chest @ np.array([-1, .5, -.2]), chest @ np.array([-1, -.35, -.8]), flip=-1); p.grip("L", fh, d, chest @ np.array([.5, -.9, .3]), chest @ np.array([.7, -1, 0]), flip=1)
    ay = b.head["foot.L"][1]; p.leg("L", (x + T[0, 0] * 1.5 + .3 * side, ay, z - 2.7 + .5 * rec), T @ np.array([.3, 0, 1]), T @ euler(0, 8, 0)); p.leg("R", (x - T[0, 0] * 1.9 + .3 * side, ay, z + 2.6 + .4 * rec), T @ np.array([-.6, 0, 1]), T @ euler(0, -48, 0)); p.solve(); return p, spear_mesh(mid - d * 5.6, mid + d * 8.0)
@shot(7)
def s7(t, c):
    hits = [.50, 1.53, 2.16]; v = 9.6; dist = 3.4 + v * t; loc, ro = shake("WALK_TO_THE_STORE", t); a = walk(actor("luanda"), dist, 0, -20.); j = sum(spring(t - h, 2.4, 6.5) for h in hits); a.p.G["neck03"] = a.p.G["neck03"] @ euler(-5 * j, 0, 0); a.done(); p = a.p; hz = p.root[2]
    chest = p.at("spine01", (-.75, -1.1, 1.75)); H = [p.at("spine01", (-.75, -1.1, 1.8)), p.at("spine01", (.9, .1, 1.8)), p.at("spine01", (-1.0, .3, 1.75))]; D = [nrm(np.array([-.42, .05, -1.])), nrm(np.array([.50, -.02, -1.])), nrm(np.array([-.30, -.10, -1.]))]; ex = []
    up = ease(t, 1.0, 2.3); gap = 26.5 - 1.5 * ease(t, 0, 2.5); cam = Cam(np.array([.9 - .9 * ease(t, 0, 2.4), -5.9 + 7.4 * up, hz + gap]) + loc * np.array([.55, .55, .3]) * 1.6 + jitter(t, hits, .22), np.array([.15, .75 + .4 * up, hz]) + loc * .5, 44, roll=1.2 * (1 - up) + math.degrees(ro[2]) * .25)
    for i, h in enumerate(hits):
        u = t - h
        if -.3 < u < 0: tp = H[i] + D[i] * 165 * u; ex.append(spear_mesh(tp - D[i] * 13.5, tp))
        elif 0 <= u < .8: ex += [stick(q, w, blade=m == 0) for q, w, m in shards(H[i] + [0, 0, .5], D[i], u + .02, 6, 3 + i)]
    pf = [((1 if s == "L" else -1) * 1.05, (n - o) * 14.8 + 7.4 * .56 - 19.5, (dist - (n - o) * 14.8) / v, 10 + n * 2 + (s == "R")) for s, o in (("L", 0.), ("R", .5)) for n in range(-1, 5)]; bl = max(0, j); sm = ease(t, 2.2, 2.45)
    e = dict(lid=.34 + .4 * bl, knit=.95 - .4 * sm, brow=-.03, look=(0, -.1), smile=-.5 + .7 * sm, smirk=.4 * sm, sneer=.4 * bl)
    it = [Fig("luanda", a, e, extra=ex, sway=(.22 * math.sin(2 * math.pi * (p.ph - .1)), -.16 + .15 * math.cos(4 * math.pi * (p.ph - .2)) - .5 * j), after=flash([(hits[i], H[i], 4 + i) for i in range(3)], t, .85))]
    for x, z, side, sd in ((4.7, 16.2, -1, 2), (-4.5, 12.6, 1, 1)):
        dz = cam.pos[2] - z
        if dz < 5.5: continue
        q, sp = line_man(x, z, t, chest + [0, 0, .8], ease(hz + 14 - z, 0, 9), sd, side); it.append(Fig("warrior", q, {}, sk=f"n{sd}", extra=[sp], lw=.86, blur=max(0, (15 - dz) * 1.15), sway=(.04 * math.sin(t * 5 + sd), 0)))
    return dict(cam=cam, bg=lambda cam: SUNK().render(cam, focus=gap, blur=.85, t=t), light=(-.40, .62, -1.), shadow=dict(blur=5, dark=.58), items=it, pre=lambda im, cam: dust(im, cam, pf))

# ---------------------------------------------------------------- 8 "and walks out without a scratch."
@shot(8)
def s8(t, c):
    up = ease(t, .02, .28) * (1 - ease(t, 1.18, 1.45)); fl = math.sin(max(0, t - .28) * 17) * (t < 1.2) * up; sm = ease(t, 1.05, 1.35); a = Act(actor("luanda"), 0, 0, 24); a.torso(0, .1, 0, (0, 0, 0), (3, -4 * up, 2 * up), (12 * up - 4 * sm, 30 * up - 30 * sm + 4, 9 * up + 6 * sm))
    s = a.shoulder("L"); rest = a.shoulder("R") + a.L2W("R", (.40, -.80, .30)) * a.La; w = lerp(rest, s + a.F @ np.array([-1.75 + .55 * fl, .55 + .2 * abs(fl), 2.05]), up); a.hand("R", (0, 0, 0), (.9, -.55, .5), lerp((0, -1, .3), (-1, .25 + .3 * fl, -.15), up), lerp((1, 0, .2), (-.1, .8, .8), up), 34 - 22 * up, 4, (20, 8), w=w); a.fist("L", (.42, -.82, .12)).stand(.2); a.done()
    k = ease(t, 0, 1.75); cam = Cam((-1.4 + 1.2 * k, 7.1, 15.8 - 2.6 * k), (1.15 - .8 * k, 7.75 + .35 * k, 0), 48, roll=2 - 2 * k); ex = []
    for i in range(4): u = t + .25; y = 13 - i * 2.2 + (1.5 * i) - 7 * u - 11 * u * u; q = rot(Z, 60 + 50 * i + t * (300 - 130 * i)) @ np.array([1.5, 0, 0]); b = np.array([-3.8 + 2.7 * i, y, 4.5 - i]); ex.append(stick(b - q, b + q))
    e = dict(lid=.46 - .06 * sm, knit=.1, brow=.02, look=(.75 * up * (1 - sm), -.5 * up), smile=-.2 + .75 * sm, smirk=.45 * sm, arch=(.1, .5 * sm), wide=1.05, puff=.5 * up, round=.5 * up)
    pf = [(b_, i) for i, b_ in enumerate((.35, .72, 1.05))]
    def specks(cv, cam_, W0, ppu):
        for th, i in pf:
            u = t - th
            if 0 < u < .6:
                g = np.random.default_rng(i); o = s + a.F @ np.array([.4, .9, 1.2])
                for m in range(9): v = np.array([g.uniform(-1, 6), g.uniform(0, 5), g.uniform(-1, 3)]); q = cam_.proj((o + v * u + [0, -5 * u * u, 0])[None])[0]; r = ppu * g.uniform(.05, .15) * (1 - u / .6); th_ = np.linspace(0, 2 * np.pi, 9); cv.poly(q[:2] + np.c_[np.cos(th_), np.sin(th_)] * r, C["cream"]); cv.line(q[:2] + np.c_[np.cos(th_), np.sin(th_)] * r, W0 * .4, sm=0, t0=0, t1=0)
    return dict(cam=cam, bg=lambda cam: SUNK().render(cam, focus=15, blur=1.0, t=t), items=[Fig("luanda", a, e, sdir=(-.5, 1, .8), sway=(.12 * fl, -.1), after=specks, shadow=False)] + [Obj([m], lw=.9, shadow=False) for m in ex])

# ---------------------------------------------------------------- 9 "His people sing his name."
def crowd(spec, t, ex=None, blur=0.):
    o = []
    for i, (look, x, z, yaw, up) in enumerate(spec):
        a = dance(actor(look), x, z, yaw, t, i * 3 + 1, up).done(); q = .5 + .5 * math.sin(t * 9 + i * 1.3); o.append(Fig(look, a, dict(dict(open=((.25 + .45 * q) if i % 3 else (.12 + .25 * q)), teeth=.3, round=.35 * (i % 4 == 1), smile=.85, squint=(.08, .08), lid=.3, brow=.03), **(ex or {})), sk=f"d{i}{look}", sway=(0, 0), blur=blur))
    return o
@shot(9)
def s9(t, c):
    it = crowd([("man_o", -6.2, -4, 24, 1.), ("woman_b", 5.6, -3.4, -22, 1.), ("man_b", 9.6, -12, -24, .8), ("woman_w", -11, -13, 24, 1.), ("woman_o", 2.8, -15, -6, 1.), ("man_w", -3.6, -17, 8, 1.)], t); w = 2 * math.pi * t * 2.35
    a = Act(actor("elder"), -.6, 4.4, 6 + 6 * math.sin(t * 3)); s_ = math.sin(w / 2); a.torso(.35 * s_, .35 + .25 * abs(s_), 0, (0, 0, 3 * s_), (-6, 6 * s_, -4 * s_), (-12, 8 * s_, 7 * s_)); wv = math.sin(w / 2 + .6); h, d = a.grip("R", (.50 + .16 * wv, .62, .35), (-.35 * wv, 1, .15), (-.3, .1, -1), pole=(1, -.2, -.3)); a.hand("L", (.62, .30 + .08 * s_, .45), (1, -.4, 0), (.3, .9, .3), (.2, -.3, -1), 16, 8); a.stand(.35, .2, 16).done()
    top = h + d * 1.3; lk = [dict(pts=np.array([top, top + np.array([-.5 * wv + .22 * (j - 3), 1.0 - .08 * abs(j - 3), .1]), top + np.array([-1.7 * wv + .42 * (j - 3), 1.1 - .25 * abs(j - 3), .2]), top + np.array([-2.7 * wv + .55 * (j - 3), .2 - .3 * abs(j - 3), .3])]), w=.24, col=C["cream"], seed=j, inner=1) for j in range(7)]
    q = .5 + .5 * math.sin(t * 11); it.append(Fig("elder", a, dict(open=.35 + .40 * q, teeth=.2, smile=1., brow=.05, squint=(.1, .1), lid=.34), extra=[tube([h - d * 1.0, h + d * 1.5], .13, "wood", "spear")], locks=lk))
    k = t / 1.33; cam = Cam((-3.5 + 5 * k, -.6 + .8 * k, 25 - 2 * k), (-1.0, 2.0, 0), 48, roll=3 - 5 * k); return dict(cam=cam, bg=lambda cam: VILL().render(cam, focus=20, blur=.7, t=t), light=(-.55, .8, .55), shadow=dict(blur=4, dark=.5), items=it)

# ---------------------------------------------------------------- 10 "His enemies whisper it."
@shot(10)
def s10(t, c):
    dart = .8 * (1 if .35 < t < .75 else -1 if t >= .75 else -.2); ln = ease(t, 0, .35); m = say(T0[9] + t, .55); b = Act(actor("warrior"), 2.2, -1.6, -24); b.torso(-.2 * ln, .1, 0, (0, 0, 0), (6, 8, 4), (4, 8 + 5 * math.sin(t * 2), 9)); b.stand().fist("L", (.4, -.8, .1)).fist("R", (.4, -.8, .2)).done()
    a = Act(actor("warrior_o"), -4.5 + .5 * ln, .6, 80); a.torso(0, .25, 0, (6, 0, 0), (14 + 4 * ln, 0, 6), (10, 12, 10)); a.stand(); a.fist("R", (.4, -.75, .2)); a.hand("L", (0, 0, 0), (.9, -.6, .4), (0, 1, .15), (.25, .15, .9), (14, 16, 18, 22), 1, (10, 6), w=a.p.root * 0 + b.p.at("head", (-1.15, -.75, .2)) + np.array([-.25, -.75, -.4])); a.done()
    k = t / 1.39; cam = Cam((.3 + .6 * k, 9.2, 15.6 - 1.3 * k), (.1, 9.1, 0), 41, roll=-3 + 1.5 * k)
    return dict(cam=cam, bg=lambda cam: NIGHTP().render(cam, focus=11, blur=1.1, t=t), items=[Fig("warrior_o", a, dict(open=.10 + .7 * m, round=.5, wide=.9, lid=.36, look=(.6, .1), brow=.0, knit=.45), grade=NG, shadow=False, sdir=(.6, 1, .3)), Fig("warrior", b, dict(pop=(.75, .65), look=(dart, 0), open=.05, brow=.08, knit=-.9, lid=.05, sweat=.7, st=t * 2, smile=-.45), grade=NG, shadow=False, sdir=(.6, 1, .3))])

# ---------------------------------------------------------------- 11 "The Nandi lose battle after battle."
@shot(11)
def s11(t, c):
    G = GROUND; it = []; L = np.array([-1., .62, .16]); sh_ = lambda x, z, a, h=.45, tilt=0: shield(np.array([x, G + h, z]), rot(Z, tilt) @ np.array([0, 1, .001]), np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]), "nandi", 7.4, 1.75, .6)
    it.append(Obj([sh_(-3.4, 5.6, 28)])); it.append(Obj([sh_(4.0, -6.2, -38)]))
    u = t - .91; hgt = max(0, 14 * (1 - (t / .91) ** 2)) if u < 0 else 1.1 * abs(math.sin(u * 13)) * math.exp(-6 * u); wob = 0 if u < 0 else 16 * math.exp(-5 * u) * math.sin(u * 26); it.append(Obj([sh_(.4, .6, 150 + (60 * u if u < 0 else 0), .5 + hgt, wob)], z=20 - hgt))
    def broken(x, z, a, sd, y=.25): d = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); p = np.array([x, G + y, z]); return [stick(p - d * 3.2, p + d * .2), stick(p + d * .9 + [.5, 0, .1], p + d * 3.4 + [.9, 0, -.4], blade=True)]
    it += [Obj([m], lw=.9) for q in ((-4.6, -3.0, 60, 1), (3.4, 3.4, -30, 2), (-1.6, -8.4, 15, 4), (4.6, 9.2, 80, 5)) for m in broken(*q)]
    v = t - 1.62; y = max(0, 13 * (1 - (t / 1.62) ** 2)) if v < 0 else .5 * abs(math.sin(v * 16)) * math.exp(-7 * v); it += [Obj([m], lw=.9) for m in broken(-2.2, 2.2 - 6.2, -62 + (120 * v if v < 0 else 0), 9, .3 + y)]
    for i, (x, z, ph) in enumerate([(-12.5, 34, 0), (-15.5, 25, .4), (-13, 14, .75), (-16, 44, .2), (-12, 54, .6)]): a = run(actor("warrior"), 30 * t, x, z - 14, 180, phase=ph, lean=18).done(); f = Fig("warrior", a, {}, sk=f"sh{i}"); f.draw = lambda *a, **k: None; it.append(f)
    k = t / 2.14; jt = jitter(t, [.91, 1.62], .16) * [1, 0, 0]; cam = Cam(np.array([.3, 17.5 - 1.4 * k, .4 - .8 * k]) + jt, np.array([.3, G, .38 - .8 * k]) + jt, 48, roll=-7 + 9 * k); pf = [(.4, .6, t - .91, 3), (-2, .6, t - .93, 4), (2.6, 1.6, t - .92, 5), (-2.2, -4, t - 1.62, 6)]
    return dict(cam=cam, bg=lambda cam: once("mead", lambda: Meadow()).render(cam), light=L, shadow=dict(blur=3, dark=.55, col="#1c1838"), items=it, pre=lambda im, cam: dust(im, cam, pf, "#f3c48c"))

# ---------------------------------------------------------------- 12 "So their elders change tactics."
FG = (1.02, .86, .72)
@shot(12)
def s12(t, c):
    fire = np.array([0, GROUND, 5.]); up = ease(t, .80, 1.02); q = spring(t - 1.0, 4, 6); m = say(T0[11] + t, .5); L = fire + [0, 3.0, 0]
    a = Act(actor("nelder"), .2, -3.4, 0); a.torso(0, .8, 0, (6, 0, 0), (20 - 4 * up, -4 + 8 * up, 0), (6 - 6 * up, 6 - 10 * up, 6 * up)); w = lerp(a.shoulder("R") + a.L2W("R", (.35, -.7, .4)) * a.La, a.p.root + np.array([-2.35, 6.9 + .15 * q, 3.3]), up); a.hand("R", (0, 0, 0), (1, -.6, .1), lerp((0, -1, .3), (.05, 1, .1), up), lerp((1, 0, 0), (.8, 0, -.6), up), (4 + 20 * (1 - up), 62, 68, 72), 0, (40, 30), w=w); h, d = a.grip("L", (.45, -.35, .65), (0, 1, 0), (.4, 0, 1), pole=(1, -.5, -.3)); a.stand(.4).done()
    it = [Fig("nelder", a, dict(open=.08 + .8 * m, teeth=.15, smile=.65 * up, smirk=.4 * up, lid=.40 - .06 * up, squint=(.22 * up, -.05), arch=(0, .9 * up), look=(-.4 + .9 * ease(math.sin(t * 5), -.4, .4), .0), knit=.5 - .2 * up, brow=.0), extra=[tube([h - d * (h[1] - GROUND), h + d * 3], .13, "wood", "spear")], grade=FG, sdir=(-.35, -.7, 1.))]
    for i, (look, x, z, yaw, ex) in enumerate([("nelder_o", -8.4, 2.2, 74, dict(look=(.6, 0), brow=.06 * up, pop=(.35 * up, .35 * up), open=.14 * up)), ("nelder", 8.7, 1.4, -70, dict(look=(-.6, 0), lid=.40, smile=.6 * up, squint=(0, .15 * up)))]):
        b = Act(actor(look), x, z, yaw).sink(1., -2.); b.torso(0, 1.0, -.6, (0, 0, 0), (14 + 5 * up, 0, 0), (-4 - 6 * up, 0, 6)); b.foot("L").foot("R"); b.hand("L", (.25, -.62, .55), curl=20).hand("R", (.25, -.62, .55), curl=20); b.done(); it.append(Fig(look, b, ex, sk=f"c{i}", grade=FG, sdir=(-.35, -.7, 1.) if x < 0 else (.35, -.7, 1.)))
    it.append(Obj(logs(fire), at=fire, grade=(1.0, .8, .75), shadow=False, back=lambda cv, cam_, W0, ppu: flames(cv, cam_, fire + [0, .9, 0], t, 4.6, 2.2, 3, W0), extra=np.array([fire + [x, y, 0] for x in (-3.5, 3.5) for y in (0, 7)])))
    k = t / 1.73; cam = Cam((1.6 - 1.8 * k, .6 + .3 * k, 25.5 - 3.2 * k), (0, -.4 + .7 * k, 0), 45); return dict(cam=cam, bg=lambda cam: np.clip(NIGHTP().render(cam, focus=23, blur=.9, t=t) + glow(cam, fire + [0, .5, 0], t, 13., .5), 0, 1), light=L, shadow=dict(point=True, blur=7, dark=.5, col="#070a1c"), items=it)
