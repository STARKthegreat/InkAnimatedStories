"""Shots 1 to 20: the finish, the start, the dust, the dogs."""
from stagecraft import *

def haul(t, z, sp=6.5, names=("lucas", "train2"), gap=4.7, sag=2.7, up=0., feet="drag", loll=12, d0=0., pedal=0.):
    """Two trainers carrying Hicks towards us. Returns the three acts, Hicks first."""
    d = d0 + sp * t; h = held_up("hicks_grey" if up else "hicks", 0, z + d, 0, t, d, sag=sag - up, loll=loll); T = []
    for s, n, S in ((-1, names[0], "L"), (1, names[1], "R")):
        a = walk(actor(n), d + z, s * gap, 0, 0, 6.2, arms="R" if S == "L" else "L", lean=4, head=(4, s * -16, 0), cadence=.0 if s < 0 else .5); T.append(a); a.hand(S, (0, 0, 0), (.5, -.9, -.3), (s * -.6, .55, .5), (s * .5, -.1, -.85), (36, 40, 44, 48), 2, (18, 8), w=(h.shoulder("L") + h.shoulder("R")) / 2 + V3(s * 2.25, -2.5, 1.45))
    for S, a, s in (("R", T[0], -1), ("L", T[1], 1)):              # his arms over their shoulders
        q = (a.shoulder("L") + a.shoulder("R")) / 2 + lerp(V3(s * 1.35, .95 if s < 0 else .85, 1.75), V3(-s * 1.75, .55, 1.9), min(1., max(0., up) / 1.6) * (s > 0)); h.hand(S, (0, 0, 0), (.6, .7, -.6), (.25, -1, .3), (.1, .3, 1), (22, 28, 32, 36), 4, (18, 6), w=q)
    if feet == "drag": h.foot("L", .1, -4.3 + .3 * math.sin(t * 8), 6, pitch=72, pole=(.02, -.55, 1)).foot("R", .1, -5.0 + .3 * math.cos(t * 8), 8, pitch=76, pole=(.02, -.55, 1))
    return h, T[0], T[1]

# 1 "Two trainers drag a half-dead runner"
@shot(1)
def s1(t, c):
    k = t / dur(1); h, a, b = haul(t, -10, 6.2); z = -10 + 6.2 * t; cam = cam_((5.5 - 5 * k, .2 + 2.2 * k, z + 31 - 3 * k), (.0, .6 + .5 * k, z), 42, t, -3 + 3 * k)
    e = dict(SPENT, lid=.80 - .25 * ease(t, 1.3, 1.6), open=.30); r = dict(RAGE, teeth=.9)
    return scene(cam, lanes_z(4), [Who("hicks", h, e, t, group="g", wind=.4), Who("lucas", a, dict(r, look=(.3, -.2)), t, group="g"), Who("train2", b, dict(r, look=(-.3, -.2)), t, group="g"), Obj([furrow(x, -40, z - 4.6) for x in (-1.4, 1.4)], shadow=False, shade=0, lw=.5)] + clouds_of_dust(t, lambda q: V3(0, G + .3, -10 + 6.2 * q - 4.5), 7, (0, 1.6, -1), .7, .7, 3), t, 30, .8, "cheer")

# 2 "across the Olympic finish line."
@shot(2)
def s2(t, c):
    z = -5.5 + 5.2 * t; h, a, b = haul(t, -5.5, 5.2, gap=5.6); cam = cam_((3.4 - 1.8 * t, -4.8, z + 21), (0, -4.2, z - 2), 40, t, 4 - 3 * t)
    return scene(cam, lanes_z(-.8), [Who("hicks", h, SPENT, t, group="g"), Who("lucas", a, RAGE, t, group="g"), Who("train2", b, RAGE, t, group="g"), Obj([furrow(x, -44, z - 4.4, .62) for x in (-1.5, 1.55)], shadow=False, shade=0, lw=.7)] + clouds_of_dust(t, lambda q: V3(0, G + .2, -5.5 + 5.2 * q - 4.4), 11, (0, 2.6, -1), .55, .6, 5), t, 12, 1.1, "cheer")

# 3 "This is Thomas Hicks,"
@shot(3)
def s3(t, c):
    u = pop(t, .35, .85); br, dr = breathe(t, 0, 2); a = Act(actor("hicks"), 0, 0, 14); a.torso(br, .4 + .1 * dr, 0, (6 * (1 - u), 0, 0), (24 - 20 * u + dr, 0, 0), (22 - 26 * u, -10 * u, 5 * (1 - u))); a.stand(.5, .4)
    for S, s in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.2, -.6), lerp((-.2 * s, -1, .2), (-.9 * s, -.45, .1), u), lerp((.2 * s, -.1, 1), (.3 * s, .3, -.8), u) if False else lerp((.9 * s, 0, .4), (.55 * s, .2, .8), u), (26, 32, 38, 44), 5, (20, 10), w=lerp(a.p.root + a.F @ V3(s * 1.7, -2.6, 2.1), a.p.root + a.F @ V3(s * 2.15, .85, .9), u))
    a.done(); cam = cam_((1.5 - 1.5 * t, 5.2, 27.5 - 3.2 * t), (0, 4.4, 0), 42, t); return scene(cam, stadium(), [Who("hicks", a, dict(SPENT, lid=.55 - .33 * u, open=.12, smile=-.25, look=(-.1, .1 * u)), t, wind=.2)], t, 24, 1., "calm")

def bust(name, t, yaw=0., lean=4., head=(0, 0, 0), deep=1.5, x=0., z=0.):
    br, dr = breathe(t, 0, deep); a = Act(actor(name), x, z, yaw); a.torso(br, .2, 0, (0, 0, 0), (lean + dr, 0, 0), (head[0] - dr * .5, head[1], head[2])); a.stand(.3); return a
# 4 "and this is the"
@shot(4)
def s4(t, c):
    a = rest_arms(bust("hicks", t, 22, 6, (-2 + 3 * t, -16, 3), 2.5), t).done() and None or None; a = rest_arms(bust("hicks", t, 22, 6, (-2 + 3 * t, -16, 3), 2.5), t); a.done(); cam = face_on(a, None, "hicks", t, None, 15, 30, 2.6, (.0, .3), -.6, T=.84); s = ease(t, .25, .5)
    return scene(cam, stadium(), [Who("hicks", a, dict(SPENT, lid=.30, squint=(.55 * s, .75 * s), knit=.8 * s, open=.04, smile=-.4, look=(.2, .0)), t)], t, 15, 1.2)

# 5 "nineteen-oh-four marathon in St. Louis."
@shot(5)
def s5(t, c):
    lk = keys(t, (0, -.55), (.75, -.55), (.92, .5), (1.4, .5), (1.6, 0)); a = rest_arms(bust("hicks", t, -8, 5, (-3, 5, -3 + 2 * t), 2), t); a.done(); h = a.p.P["head"]; u = ease(t, 0, 2.2); cam = cam_(h + V3(.3, .5, 10.4 - 2.6 * u), h + V3(0, .62, 0), 27, t, 2 - 3 * u)
    return scene(cam, stadium(), [Who("hicks", a, dict(pop=(.55, .45), lid=.10 + .85 * (abs(t - 1.5) < .05), brow=.05, knit=-.5, smile=-.45, open=.05, look=(float(lk), .05), low=.7, crease=.6, sweat=1.), t, after=veins(a.p))], t, 9, 1.2)

# 6 "All Hicks wants is Olympic gold."
@shot(6)
def s6(t, c):
    g = said(29, 6); u = pop(t, g - .55, g - .05); a = bust("hicks", t, 0, 10, (-6, 0, 0), 1.5); f = ease(t, .1, .5); tr = .05 * math.sin(t * 60) * f
    for S, s in (("L", 1), ("R", -1)): a.fist(S, (.24, lerp(-.75, -.30, f) + tr, .55), (.9, -.6, -.4), lerp((0, -.4, 1), (-.25 * s, 1, .35), f), lerp((s, 0, .2), (.25 * s, -.25, 1), f) * V3(s, 1, 1))
    a.done(); h = a.p.P["head"]; w = .35 * math.sin((t - g) * 5) * math.exp(-1.2 * max(0, t - g)); at = V3(-1.7 + 1.2 * w, 2.7 + 9 * (1 - u), 7.5); top = at + V3(-1.2 * w, 9, 0); m = medal(at, 1.25, V3(.35 + .5 * w, 0, 1)); rb = ribbon([top + V3(-.5, 0, 0), at + V3(-.2, 3, 0), at + V3(0, .95, 0)], .20, V3(1, 0, 0), "scarlet")
    cam = cam_((.8 - 1.0 * t * .4, 5.2, 24.5 - 2 * t), (-.3, 4.7, 0), 40, t); glint = Obj(star(at + V3(.4, .4, .5), cam, 1.25 * pop(t, g + .1, g + .3) * (1 - ease(t, g + .3, g + .6)) + .001, 3, ("sun_", "sun_", "sun_")), lw=.5, shadow=False, shade=0)
    return scene(cam, stadium(), [Who("hicks", a, dict(knit=.7 - .5 * u, pop=(.5 * u, .5 * u), lid=.2, teeth=.8 * u, open=.1 * u, smile=-.5 + 1.1 * u, look=(-.5 * u, -.15 * u), sweat=1.), t, after=veins(a.p, .8)), Obj([rb] + m, shadow=False), glint], t, 22, 1.)

# 7 "Thirty-two runners line up"
@shot(7)
def s7(t, c):
    k = t / dur(7); row = [("run3b", -9.6, 0), ("hicks", -4.8, 1), ("run1a", .1, 2), ("lorz", 5.0, 3), ("run2a", 9.8, 4)]; back = [("run2b", -12, 5), ("run3a", -7.2, 6), ("lentau", -2.3, 7), ("run1b", 2.6, 8), ("run2a", 7.4, 9), ("run3b", 12, 3)]; it = [Who(n, ready(n, x, -1, 0, t, i, 20 + i % 3 * 3, 1.0 + .3 * (i % 2), "LR"[i % 2]), dict(PUFF, knit=.8, look=(.2 * math.sin(i), -.1)), t) for n, x, i in row] + [Who(n, ready(n, x, -10, 0, t, i, 16, .7, "LR"[i % 2]), PUFF, t, blur=.8) for n, x, i in back]
    cam = cam_((-5 + 7 * k, 5.5 - 2.4 * k, 37 - 4 * k), (-1.4 + 2 * k, .6, 0), 43, t); return scene(cam, lanes_z(3), it, t, 36, .8, "cheer", .6)

# 8 "in brutal summer heat."
@shot(8)
def s8(t, c):
    w = math.sin(t * 7); u = ease(t, .1, .45); wipe = math.sin((t - .45) * 9) * u; a = Act(actor("run3a"), -3.4, 0, 22); a.torso(.25 * w, .3, 0, (0, 0, 2 * w), (8, 0, 0), (-4, 10, -6)); a.stand(.4); h = a.sh["head"]; a.hand("L", (0, 0, 0), (1, .3, -.2), (-1, .25 + .1 * wipe, .15), (-.1, .35, 1), 14, 2, (14, 6), w=lerp(a.shoulder("L") + V3(1, -3, 1.5), h + a.F @ V3(2.2 + .9 * wipe, 1.35, 1.75), u)).hand("R", (.42, -.55, .12), (1, -.1, -.6), (-1, -.3, .3), (.2, .4, .9), 30, 3); a.done()
    b = Act(actor("run2a"), 3.4, -2.5, -16); b.torso(-.25 * w, .8, 0, (4, 0, 0), (26 + 3 * w, 0, 0), (-10 + 3 * w, -8, 5)); b.stand(.5)
    for S, s in (("L", 1), ("R", -1)): b.hand(S, (0, 0, 0), (1, 0, -.5), (.05 * s, -1, .35), (.9 * s, .2, .5), (24, 30, 34, 38), 6, (20, 10), w=b.p.root + b.F @ V3(1.7 * s, -2.3, 2.3))
    b.done(); cam = cam_((.6 - .8 * t, 2.7, 24 - 1.6 * t), (0, 2.6, 0), 44, t, -2 + 2 * t); heat = lambda im, cam_v: np.clip(im * (1 + .07 * V3(.0, .5, 1.)), 0, 1).astype(np.float32)
    return scene(cam, once("hotstad", lambda: Ground(HOTS, at=(-26, 24), col=(TRACKC, TRACKD), lanes=LANES, stand=(-78, 7), seed=21)), [Who("run3a", a, dict(PAIN, teeth=.7, squint=(.6, .3), tear=0), t), Who("run2a", b, dict(SPENT, open=.45, trail=0), t)], t, 24, 1., "calm", post=heat)

def shooter(t, u, x=0., z=0., yaw=26., kick=0., head=(0, 0, 0)):
    a = Act(actor("starter"), x, z, yaw); a.torso(0, .1, 0, (0, 0, 0), (2 - 6 * u + 3 * kick, 0, 4 * u), (-4 + head[0] - 5 * u, head[1], 0)); a.stand(.5); q = lerp(a.shoulder("R") + V3(-1.2, -4.0, 2.0), a.shoulder("R") + V3(-1.0, 4.35 - .7 * kick, .8), u); d = nrm(lerp((-.1, -.7, .9), (-.05, 1, .12 + .35 * kick), u)); up = lerp((0, .8, .7), (.35, .25, -1.), u); R = aim(d, up); gr = R @ nrm(V3(0, 1., .28)); a.grip("R", q, gr, a.F.T @ (R @ V3(-1, 0, 0)) * V3(-1, 1, 1), (.9, -.6, -.3), flip=-1, world=True); return a, q, d, up
# 9 "The starter fires his"
@shot(9)
def s9(t, c):
    u = pop(t, .12, .62); a, q, d, up = shooter(t, u, 0, 0, 20, 0, (0, -8, 0)); a.hand("L", (.45, -.60, .30), (1, -.1, -.6), (-1, -.2, .2), (.2, .4, .9), 26, 3); a.done(); k = 1.05; g = pistol(q + aim(d, up) @ V3(0, .55, .85) * k, d, up, k)
    cam = cam_((1 - 1.5 * t, -.4 + 1.2 * t, 27 - 1.5 * t), (-.6, 2.4 + 2.4 * u, 0), 44, t, 2 - 3 * u); return scene(cam, stadium(), [Who("starter", a, dict(knit=.5, open=.35 * ease(t, .5, .8), smile=.1, look=(-.2, .3 * u), arch=(0, .5)), t, group="s"), Obj(g, group="s")], t, 27, 1., "calm")

# 10 "pistol, and chaos begins."
@shot(10)
def s10(t, c):
    b = .13; kick = spring(t - b, 2.4, 7) * (t > b) * 1.2; a, q, d, up = shooter(t, 1., -3.2, 0, 14, kick, (0, 14, 0)); H_ = a.sh["head"]; a.hand("L", (0, 0, 0), (1, .5, -.3), (-.85, .5, .1), (.45, .5, .8), (30, 60, 66, 70), 3, (20, 10), w=H_ + a.F @ V3(2.5, -.3, .1)); a.done(); k = 1.05; at = q + aim(d, up) @ V3(0, .55, .85) * k; g = pistol(at, d, up, k); mz = muzzle(at, d, up, k); go = max(0, t - .32)
    cam = cam_(V3(-2.6 + 2.2 * ease(t, .5, 1.2), 9.2, 25) + jitter(t, [b], .5), (-4.4 + 3.0 * ease(t, .5, 1.2), 11.0 - 5.4 * ease(t, .5, 1.1), 0), 46, t, -3); names = ["run2b", "lorz", "run1a", "hicks", "run3b"]
    it = [Who("starter", a, dict(squint=(.9, .5), knit=.6, teeth=.8, open=.2, smile=-.1), t, group="s"), Obj(g, group="s")] + [Who(n, run(actor(n), 17 * go - 3, -26 + 6 * i - 2 * (i % 2), -13 - 4 * (i % 2), 90, 12.5, 18, phase=.21 * i), dict(PUFF, knit=.9), t, blur=.6) for i, n in enumerate(names)]
    if b <= t < b + .11: it.append(Obj(star(mz + V3(0, 1.3, 0), cam, 3.4, int(t * 30)), shade=0, shadow=False, lw=1.2))
    if t > b: it += smoke(mz + V3(0, .5, 0), min(t - b, 9), rate=9 if t < b + .5 else 9, v=(2.2, 4.4, 1), r=1.0, col="smokew", seed=4, life=1.5, grow=1.9)[: 14]
    return scene(cam, stadium(), it, t, 22, 1., "cheer")
colour("smokew", "#ece6df")

def drive_in(who, x, z, yaw, t, rock=0., y=0., pitch=0., seat=SEAT_L, hands=True, ex=None, turn=(0, 0, 0), group="car", lean=4):
    """Somebody sitting in the car with both hands on the wheel."""
    p = car_at(seat, x, z, yaw, rock, pitch, y); a = Act(actor(who), p[0], p[2], yaw, 0.); a.o[1] = p[1] - (a.hipy - 1.2) + 0. ; a.torso(0, 0, 0, (0, 0, rock), (lean, 0, rock), turn); hip = a.hipy
    for S, s in (("L", 1), ("R", -1)): a.foot(S, w=car_at(seat + V3(1.0 * s, -4.4, 7.2), x, z, yaw, rock, pitch, y), pole=(.1, 1, .6))
    if hands:
        W_ = lambda q: car_at(WHEELP + rot(X, 42) @ np.asarray(q, float), x, z, yaw, rock, pitch, y); Rw = euler(0, yaw, 0) @ euler(pitch, 0, rock) @ rot(X, 42); b = .22 * math.sin(t * 3)
        for S, s in (("L", 1), ("R", -1)): th = math.radians(20) + b * s; a.grip(S, W_((s * 1.75 * math.cos(th), 1.75 * math.sin(th), 0)), Rw @ V3(-s * math.sin(th), math.cos(th), 0), (.35, .55, -.75), (.8, -.7, -.3), flip=1 if S == "L" else -1, world=True)
    return a
# 11 "Officials drive cars right ahead of the pack,"
@shot(11)
def s11(t, c):
    v = 15.; z = v * t; rk = 1.6 * math.sin(t * 11); y = .22 * abs(math.sin(t * 13)); xs = 1.5 + .8 * math.sin(t * 2.2); yw = 5 * math.cos(t * 2.2); d = drive_in("driver", xs, z, yw, t, rk, y); d.done(); j = drive_in("judge", xs, z, yw, t, rk, y, seat=SEAT_R, hands=False, turn=(-4, -26 * math.sin(t * 2), 0)); p = pop(t, .5, .9); j.hand("R", lerp((.35, -.5, .5), (.62, .62 + .1 * math.sin(t * 12), .25), p), (.9, -.4, -.3), lerp((0, -.5, 1), (.1, 1, .1), p), (.2, .2, -1), 14, 6).hand("L", (.15, -.72, .6), (.8, -.3, -.4), (-.3, -.4, 1), (.2, 1, .2), 26, 3); j.done()
    r2 = [Who(n, run(actor(n), z - 28 - 4 * (i % 2), x, 0, 0, 12.5, 16, phase=.3 * i), dict(COUGH(t + i), tear=0), t, blur=.5) for i, (n, x) in enumerate((("run1a", -8), ("hicks", -2.8), ("run3b", 3.4), ("lorz", 9)))]
    cam = cam_((-15 + 5 * t, 5.2 + 1.4 * t, z + 55 - 4 * t), (.4, 2.4, z - 1), 42, t, -3 + 2 * t, .5); return scene(cam, road_z(), r2 + [Obj(car(xs, z, yw, z, rk, 0, 0, 5 * math.cos(t * 2.2), y), group="car"), Who("driver", d, dict(KNOW, look=(.0, .1)), t, group="car"), Who("judge", j, dict(open=.5, smile=.3, knit=.3, look=(-.4, 0)), t, group="car")] + clouds_of_dust(t, lambda q: V3(1.5 + 6 * (1 if int(q * 14) % 2 else -1), G + .8, v * q - 11), 14, (0, 4., -3), 2.3, 1.0, 11), t, 40, .8)

# 12 "kicking up blinding"
@shot(12)
def s12(t, c):
    d = 12 * t; z = d; it = [Who(n, run(actor(n), d, x, z0, 0, 12.5, 16, phase=.33 * i), dict(COUGH(t + i * .3), lid=.6), t) for i, (n, x, z0) in enumerate((("run2b", -4.6, -2), ("run1b", 1.0, 1), ("run3a", 6.4, -4)))]; dust_ = clouds_of_dust(t, lambda q: V3(0, G + 2 + 5 * rnd(np.array([q * 7.7]))[0], 12 * q + 13), 20, (0, 2.5, -9), 2.6, 1.0, 31, spread=6.5)
    cam = cam_((1.5 - 2 * t, 1.2, z + 29), (.5, 1.0, z), 44, t, 3 - 4 * t, .6); return scene(cam, road_z(), it + dust_, t, 28, .9)
# 13 "clouds of dust."
@shot(13)
def s13(t, c):
    h_ = math.sin(t * 18); a = Act(actor("run1a"), 0, 0, 16); a.torso(.1 * h_, .4, 0, (0, 0, 0), (16 + 6 * abs(h_), 0, 0), (12 + 6 * abs(h_), -14, 4)); a.stand(.4); H_ = a.sh["head"]; a.fist("L", (0, 0, 0), (1, -.6, .1), (-.75, .75, -.2), (.5, .25, 1), w=H_ + a.F @ V3(1.1, -2.3, 2.9)).hand("R", (.5, .15 + .12 * math.sin(t * 13), .55), (1, -.3, -.3), (.1, 1, .1), (.1, -.15, 1), 10, 9, (6, 2)); a.done(); h = a.p.P["head"]
    cam = cam_(h + V3(-.8, 0, 17.5 - 1.5 * t), h + V3(-.2, -.6, 0), 36, t, -4 + 3 * t); it = clouds_of_dust(t, lambda q: V3(-7 + 2 * rnd(np.array([q * 3.3]))[0], h[1] - 5 + 6 * rnd(np.array([q * 7.7]))[0], -3 + 8 * rnd(np.array([q * 5.1]))[0]), 12, (13, 1.5, 0), 1.5, 1.1, 51, spread=1.)
    return scene(cam, road_z(), [Who("run1a", a, dict(COUGH(t), tear=.8, tear_=0) if False else dict(COUGH(t), tear=.8), t)] + it, t, 17, 1.1)

# 14 "Organizers barely offer water,"
@shot(14)
def s14(t, c):
    u = pop(t, .55, 1.0); it = [Obj(barrel(0, 3, .82, 0, 0), group=None)]
    for n, x, yw, s, sd in (("host", -4.5, 14, 1, 0.), ("clerk", 4.5, -14, -1, .5)):
        v = pop(t, .55 + .15 * sd, 1.0 + .15 * sd); br, dr = breathe(t, sd); a = Act(actor(n), x, -4, yw); a.torso(br, -.12 * v, 0, (0, 0, 0), (2, 0, 3 * s * v), (-2 + 4 * v, 10 * s * math.sin(t * 2.5), 9 * s * v)); a.stand(.4)
        for S, q in (("L", 1), ("R", -1)): f, m = swing((0, -1, .2), (1, 0, .2), (1, .12, .35), (0, -1, .15), v); a.hand(S, lerp((.28, -.86, .08), (.62, -.34 + .05 * math.sin(t * 5 + q), .34), v), (.6, -1, -.4), f, m, 12, 7, (8, 2))
        a.done(); it.append(Who(n, a, dict(brow=.07 * v, arch=(.6 * v, .5 * v), smile=-.25 + .3 * (n == "host"), lid=.35, look=(-.3 * s + .6 * s * ease(t, 1.1, 1.3), 0), puff=.2 * v), t))
    cam = cam_((1.6 - 1.4 * t, 3.2, 31.5 - 1.6 * t), (0, 1.9, 0), 45, t); return scene(cam, road(), it + weeds([(-9, -9), (9, -10), (3, -14)], t), t, 32, .9)
# 15 "turning the dirt road into a furnace."
@shot(15)
def s15(t, c):
    k = t / dur(15); T_0 = V3(0, G + 5.35 + 1.15, -2 + 3.2); lip = T_0 + V3(0, -.85, 1.95); it = [Obj(barrel(0, -2))]; g = ease(t, .1, .8); fall = .82
    if t < fall: r = .10 + .30 * g; it.append(Obj([drop(lip + V3(.02 * math.sin(t * 40), -.15 - r * 1.25, 0), r)], lw=.7, shadow=False))
    else:
        u = t - fall; y = lip[1] - .5 - 32 * u * u; q = max(0, u - math.sqrt((lip[1] - .5 - G) / 32))
        if q <= 0: it.append(Obj([drop((lip[0], y, lip[2]), .38)], lw=.7, shadow=False))
        else: it += clouds_of_dust(q, lambda s: V3(lip[0], G + .2, lip[2]) if s > 0 else V3(0, -300, 0), 16, (0, 5.0, .3), .42, .9, 2, spread=.25, a=.85, col="#fffaf0", dark="#d9c3a8")
    cam = cam_((3.4 - 2.4 * k, -1.6 - 2.6 * ease(t, .8, 1.3), 15.5 - 1.2 * k), (.1, -2.0 - 3.6 * ease(t, .8, 1.25), 1.5), 42, t, 3 - 3 * k)
    def post(im, cam_v):                                          # shimmer
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); a = np.clip(yy / H * 1.3 - .1, .15, 1) * (2.5 + 9 * k); return np.clip(cv2.remap(im.astype(np.float32), xx + a * np.sin(yy / 34 + t * 11) * np.sin(yy / 121 + t * 5), yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (1 + k * V3(-.10, .0, .10)), 0, 1).astype(np.float32)
    return scene(cam, road(), it + weeds([(-6, -6), (7, -5)], t), t, 15, 1., post=post)

# 16 "Runners cough mud and"
@shot(16)
def s16(t, c):
    it = []
    for n, x, z, yw, sd in (("run3a", -3.8, 0, 28, 0.), ("run2a", 4.2, -4, -24, .4)):
        h_ = abs(math.sin((t + sd) * 9)); a = Act(actor(n), x, z, yw); a.torso(0, 1.0 + .3 * h_, 0, (16, 0, 0), (44 + 9 * h_, 0, 0), (8 + 8 * h_, -6, 0)); a.stand(.8, .3); H_ = a.sh["head"]; a.hand("L", (0, 0, 0), (1, .1, -.6), (-.1, -1, .35), (.9, .2, .5), (24, 30, 34, 38), 6, (20, 10), w=a.p.root + a.F @ V3(1.9, -2.7, 2.6)).fist("R", (0, 0, 0), (1, -.6, .1), (.75, .75, -.2), (.5, .25, 1), w=H_ + a.F @ V3(-1.0, -2.1, 2.8)); a.done(); it.append(Who(n, a, dict(COUGH(t + sd), tear=.6), t)); m = H_ + a.F @ V3(0, -1.0, 3.2)
        B = []
        for i in range(16):
            t0 = i * .08 - .1; u = t - t0
            if 0 < u < .55: r = np.random.default_rng(i + int(sd * 10)); B.append(blob(m + a.F @ V3(r.normal(0, 1.6), 1.0 + r.normal(0, 1.2), 9 + r.normal(0, 2)) * u + V3(0, -26 * u * u, 0), .10 + .11 * r.random(), "mud", i, 10, .2))
        if B: it.append(Obj(B, lw=.5, shadow=False))
    cam = cam_((1.0 - 1.2 * t, 2.2, 29 - 2.4 * t), (0, .6, 0), 43, t, -3 + 3 * t); return scene(cam, road(), it + weeds([(-9, 5), (8.5, 4), (12, -3), (-12, -4)], t, 3.8) + clouds_of_dust(t, lambda q: V3(-14, G + 1, -9), 6, (7, 1.2, 0), 1.7, 1.4, 71), t, 25, 1.)
colour("mud", "#6b4326")

def prone(name, x, z, yaw, t, up=0., reach_=.5, head=(0, 0, 0)):
    """Flat on his front, propped up by `up` on his hands."""
    a = Act(actor(name), x, z, yaw); hip = a.hipy - GROUND - 1.5; a.torso(0, hip, 0, (84 - 8 * up, 0, 0), (84 - 40 * up, 0, 0), (20 - 22 * up + head[0], head[1], head[2]))
    for S, s in (("L", 1), ("R", -1)): a.foot(S, w=a.p.root + a.F @ V3(1.3 * s, .1, -a.Lt - a.Ls + .5), pole=(.1, -1, .1)); h = a.shoulder(S); a.hand(S, (0, 0, 0), (1, .5, -.5), (-.15 * s, 0, 1), (0, 1, .1), 8, 9, (10, 4), w=V3(h[0], G + .45, h[2]) + a.F @ V3(1.0 * s, 0, 1.4 + reach_))
    return a
# 17 "drop into the weeds."
@shot(17)
def s17(t, c):
    fall = ease(t, 0, .34); up = ease(t, .50, .95) * .8 + .8 * (1 - fall); a = prone("run3a", 0, -3, 6, t, up, .4, (4 - 14 * ease(t, .55, .9), 0, 6 * math.sin(t * 9))); a.done(); h = a.p.P["head"]
    cam = cam_((2.4 - 2 * t, -3.4, h[2] + 15.5 - 2 * t), (0, -4.6, h[2]), 44, t, 4 - 4 * t); w = [(-6.5, 4), (6.4, 3), (-4.2, 8), (4.8, 8.6), (-9, 1), (9, 0), (-1.5, -9), (3, -10), (-7, -8), (8, -8), (0, -14)]
    return scene(cam, road(), [Who("run3a", a, dict(SPENT, lid=.9 - .5 * ease(t, .55, .8), knit=-.8, open=.3, tear=.5), t)] + weeds(w, t, 5.2, 0, .6 + 1.2 * (1 - fall), 11) + clouds_of_dust(min(t, 1.2), lambda q: V3(0, G + .3, 2.) if q > .22 else V3(0, -90, 0), 14, (0, 2, 2), 1.2, .8, 81, spread=4.), t, 15, 1.1)

# 18 "Far behind, wild dogs"
@shot(18)
def s18(t, c):
    v = 17.; d = v * t; dogs = [(-5.2, 0, 0, 0), (2.2, 3, 1, 1), (8.4, -6, 0, 2), (-1.4, -10, 1, 3)]; it = [Dog(dog_run(d, x, z, 4 * math.sin(i), i, 15, .45 + .4 * abs(math.sin(t * 9 + i)), 0, 1.2, 0), co, i, lw=1.) for x, z, co, i in dogs]
    cam = cam_((4.5 - 4 * t, .8 + .4 * t, d + 38 - 3 * t), (.2, -1.6, d + 3), 40, t, 4 - 5 * t, .7); return scene(cam, road_z(), it + clouds_of_dust(t, lambda q: V3(0, G + .4, v * q - 9), 13, (0, 3, -2), 1.8, .8, 91, spread=4.5), t, 25, 1.)
# 19 "spot South African runner Len Tau and"
@shot(19)
def s19(t, c):
    v = 14.; d = v * t; lb = keys(t, (0, 0), (.15, 1), (1.05, 1), (1.3, 0), (2.2, 0)); a = run(actor("lentau"), d, 0, 0, 6, 12.8, 14, head=(-2, float(-46 * lb), 0)); a.done(); h = a.p.P["head"]
    it = [Dog(dog_run(d - 18 + 1.2 * t + 2 * i, x, 0, 0, i, 15, .5 + .4 * abs(math.sin(t * 9 + i)), 0, 1.15), co, i, blur=.4) for i, (x, co) in enumerate(((-6.4, 0), (5.4, 1), (-.8, 0)))]
    cam = cam_((h[0] + 2.4 - 1.4 * t, h[1] - 1.0, d + 25 - 1.0 * t), (h[0] - .3, h[1] - 3.2, d), 42, t, -3 + 2 * t, .6); return scene(cam, road_z(), it + [Who("lentau", a, dict(FEAR, open=.15 + .25 * float(lb), look=(-.6 * float(lb), 0)), t)] + clouds_of_dust(t, lambda q: V3(0, G + .4, v * q - 6), 9, (0, 2.4, -2), 1.3, .8, 95, spread=3.), t, 23, 1.)
# 20 "chase him off the road."
@shot(20)
def s20(t, c):
    v = 14.; d = v * t; a = run(actor("lentau"), d + 7.6, 0, 0, 90, 12.8, 16, phase=.1); a.done(); sn = abs(math.sin(t * 8.5)); g = DogPose; it = [Dog(dog_run(d - 6.6 + .9 * sn, 0, 1.5, 90, 0, 15, .15 + .85 * sn, 0, 1.25, 4), 0, 1), Dog(dog_run(d - 13.5, 0, -5, 90, 2, 15, .6, 0, 1.15), 1, 2, blur=.4)]
    cam = cam_((d + 5.6, -1.2, 34), (d + 5.4, -1.2, 0), 43, t, -5 + 5 * t, .7); w = [(x, z) for x in range(-6, 60, 7) for z in (9 + (x * 3) % 4,)]
    return scene(cam, road(), it + [Who("lentau", a, FEAR, t)] + weeds([(x, z) for x, z in w if abs(x - d) < 12], t, 3.0, 0, .8) + clouds_of_dust(t, lambda q: V3(v * q + 1, G + .3, 0), 11, (-3, 2.6, 0), 1.0, .7, 99, spread=2.5), t, 24, 1.)
