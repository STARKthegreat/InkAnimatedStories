"""Shots 21 to 42: Carvajal, Lorz, and Hicks begging."""
from stagecraft import *
from shots1 import drive_in, bust

# 21 "Cuban postman Felix Carvajal"
@shot(21)
def s21(t, c):
    d = 5.2 * t; a = walk(actor("carvajal"), d - 7, -.4, 0, 6, 5.6, arms="L", lean=-3, head=(-4, 10 * math.sin(t * 2), 5)); a.hand("R", (.28, -.62, .12), (1, -.1, -.8), (-.35, -1, .15), (1, .2, .1), 40, 0); a.done(); z = d - 7; it = [Who("carvajal", a, dict(KNOW, smile=.5, teeth=.5, look=(.4 * math.sin(t * 2), .1)), t)]
    for i, (n, x, z0, yw) in enumerate((("run2a", -5.2, -13, 28), ("run3b", 5.4, -14, -30), ("run1b", 10, -18, -36))): b = rest_arms(bust(n, t + i, yw, 4, (0, -6 + 8 * t, 0), 1.5, x, z0), t, i); b.done(); it.append(Who(n, b, dict(brow=.08, arch=(.8, 0), lid=.12, open=.2, look=(.5 if x < 0 else -.5, 0)), t, blur=.6))
    cam = cam_((4 - 2.2 * t, 1.4 + .6 * t, z + 27 - 1. * t), (0, 1.7, z), 43, t, 2 - 2 * t); return scene(cam, stadium(), it, t, 26, 1.)
# 22 "shows up in heavy street clothes."
@shot(22)
def s22(t, c):
    u = pop(t, .15, .5) * (1 - ease(t, .95, 1.25)); w = ease(t, 1.1, 1.4); a = bust("carvajal", t, 10, 2 + 6 * u, (2 + 9 * u, -8, 4), 1.); H_ = a.sh["head"]; R_ = a.F; a.done(); b = beret(a.p, up=.95 * u, tilt=14 * u, slip=-10 * u); e = a.p.at("head", V3(-1.75, 2.35 + .95 * u, .9)); s0 = a.shoulder("R") + a.L2W("R", (.25, -.85, .1)) * a.La; g = ease(t, 0, .15) * (1 - ease(t, 1.25, 1.5))
    a.hand("R", (0, 0, 0), (1, -.1, -.1), lerp((0, -1, .2), (-.72, .60, .1), g), lerp((1, .1, .2), (.35, .35, .85), g), (34, 40, 46, 52), 2, (30, 16), w=lerp(s0, e + a.F @ V3(-1.25, -1.15, .25), g)); a.hand("L", (.30, -.50 + .06 * math.sin(t * 9) * w, .42), (1, -.4, -.5), (-.75, .35, .5), (.1, -.4, 1), (20, 28, 34, 40), 3, (4, 0)); a.done()
    cam = cam_((.9 - .9 * t, 5.4, 19.5 - 1.6 * t), (0, 4.3, 0), 41, t); return scene(cam, stadium(), [Who("carvajal", a, dict(smile=.75, teeth=.9 * ease(t, .2, .4), open=.10, lid=.30 + .5 * u, arch=(.3, .7), look=(.1, .1)), t, hatted=False, group="c"), Obj(b, group="c")], t, 19, 1.1)
# 23 "Another runner grabs scissors and"
@shot(23)
def s23(t, c):
    u = pop(t, .45, .8); sn = 30 + 26 * math.sin(max(0, t - .85) * 17) * (t > .85); a = bust("thrower", t, -8, 6, (0, 6, -3), 1.); P = lerp((-4.0, -5, 3), (-2.7, 4.0, 4.0), u); f = nrm(lerp((.4, -.8, .5), (.35, 1, .12), u)); sd = nrm(np.cross(f, (.25, -.1, 1))); g = P - f * 2.2; held(a, "R", P - f * 2.0, f, V3(-.3, 0, 1))
    D = a.shoulder("L") + a.F @ V3(1.6, -4.6, 1.6); a.hand("L", (0, 0, 0), (1, 0, -.6), (-.35, -1, .15), (1, -.25, .2), (44, 48, 52, 56), 5, (24, 10), w=D + V3(.35, 1.9, -.1)); a.done(); cam = cam_((-1.0 + .8 * t, 5.0, 25 - 1.8 * t), (-.5, 4.3, 0), 42, t, -2 + 2 * t)
    return scene(cam, stadium(), [Who("thrower", a, dict(knit=.4, smile=.6, teeth=.9, open=.08, wide=1.1, look=(-.4, -.1), arch=(.8, .1), lid=.25), t, group="s"), Obj(scissors(P, f, sd, sn, .80), group="s"), Obj(discus(D, V3(1, .15, .25), 1.15), group="s")], t, 20, 1.1)
# 24 "chops Carvajal's trousers off at the knee."
@shot(24)
def s24(t, c):
    cut = (said(110, 24) + .10, 1.42); hop = .12 * abs(math.sin(t * 9)); a = Act(actor("carvajal_cut"), -1.0, 0, 8); a.torso(.1 * math.sin(t * 9), .3, 0, (0, 0, 0), (4, 0, 0), (24, 8, 0)); a.stand(.75, .2); rest_arms(a, t); a.done(); p = a.p; it = [Who("carvajal_cut", a, dict(FEAR, look=(0, -.6)), t, group="l")]
    for S, tc in (("L", cut[0]), ("R", cut[1])):
        kn = p.P["lowerleg01." + S]; an = p.P["foot." + S]; ax = nrm(an - kn); u = max(0, t - tc); fall = min(2.4 * u + 9 * u * u, 2.7); top = kn - ax * 1.0 + V3(0, -.0, 0); L_ = np.linalg.norm(an - kn) + .6; sq = 1 - .60 * min(1, fall / 2.7); n = 30; th = np.linspace(0, 2 * np.pi, n, endpoint=False); V, Q = [], []; m = 12; r = np.random.default_rng(3)
        for j in range(m + 1): f = j / m; q = top * (1 - f) + (an + V3(0, .1, 0)) * f; q = V3(q[0], (an[1] - .2) + (q[1] - an[1] + .2) * sq - .0, q[2]); rr = (1.42 - .28 * f) * (1 + (.05 + .16 * (1 - sq)) * math.sin(f * 21)) + .3 * (1 - sq); jag = .22 * np.sin(th * 7) * (j == 0); V.append(np.c_[q[0] + np.sin(th) * rr, q[1] + jag, q[2] + np.cos(th) * rr + .12])
        Q = [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(m) for i in range(n)]; T = tris(Q); it.append(Obj([Mesh(np.vstack(V), np.vstack([T, T[:, ::-1]]), np.full(2 * len(T), ID["slacks"]), "cloth")], group="l"))
    i = 0 if t < .95 else 1; kn = p.P["lowerleg01." + "LR"[i]]; mv = ease(t, .95, 1.2); K = lerp(p.P["lowerleg01.L"], p.P["lowerleg01.R"], mv) + V3(0, .95, .3); op = 34 * (.5 + .5 * math.cos(t * 16)) if min(abs(t - cut[0]), abs(t - cut[1])) > .06 else 4; f = nrm(V3(-1, .05, -.10)); P = K + V3(4.4, .1, 2.2); side = V3(0, 1, 0)
    b = kneel("thrower", 12.6 - 2.0 * mv, -.6, -80, t, 1., (6, 0, 0), (30, 0, 0), (4, 0, 0)); held(b, "L", P - f * 2.1, f, V3(0, .3, 1)); b.hand("R", (.25, -.5, .55), (.8, -.6, -.4), (0, -.4, 1), (0, 1, .3), 40, 3); b.done()
    it += [Who("thrower", b, dict(knit=.6, smile=.3, look=(0, -.2)), t, group="l"), Obj(scissors(P, f, side, op, .9), group="l")]
    if min(abs(t - q) for q in cut) < .5:
        q0 = cut[0] if abs(t - cut[0]) < abs(t - cut[1]) else cut[1]; u = t - q0
        if u > 0: r = np.random.default_rng(int(q0 * 10)); it.append(Obj([box(p.P["lowerleg01." + ("L" if q0 == cut[0] else "R")] + V3(*(r.normal(0, 7, 3) * u)) + V3(0, .8 + 3 * u - 18 * u * u, 1.8), (.35, .22, .05), "slacks", rot(nrm(r.normal(0, 1, 3)), 700 * u)) for _ in range(9)], lw=.4, shadow=False))
    cam = cam_((3.8 - .6 * t, .4, 35 - 2.0 * t), (3.6 - .3 * t, .1, 0), 43, t); return scene(cam, stadium(), it, t, 23, 1.1)
# 25 "Carvajal sprints anyway,"
@shot(25)
def s25(t, c):
    v = 17.; d = v * t; a = run(actor("carvajal_cut"), d, -14, 0, 64, 13.5, 18, head=(-2, -30, 0)); a.done(); h = a.p.P["root"]; oth = [Who(n, run(actor(n), d * .72 + o, -8, z, 64, 12, 15, phase=.3 * i), dict(PUFF, lid=.5), t, blur=.5) for i, (n, o, z) in enumerate((("run2a", 1, -11), ("run3a", 11, -15)))]
    cam = cam_((h[0] + 6 - 4 * t, -.6, h[2] + 29), (h[0] + .6, .6, h[2]), 41, t, -5 + 5 * t, .6); return scene(cam, road(), [Who("carvajal_cut", a, dict(JOY, look=(-.2, .1), sweat=1.), t)] + oth + clouds_of_dust(t, lambda q: V3(-14, G + .2, 0) + euler(0, 64, 0) @ V3(0, 0, v * q - 1.5), 12, (-4, 2.6, 0), 1.0, .8, 101, spread=.8), t, 28, 1.)
# 26 "stops at an orchard to steal green apples,"
@shot(26)
def s26(t, c):
    pl = said(120 + 6, 26) + .12; u = pop(t, .35, .75) * (1 - ease(t, pl + .1, pl + .55)); gl = keys(t, (0, 0), (.45, 0), (.62, -1), (.95, -1), (1.1, .9), (1.3, .9), (1.45, .0)); a = Act(actor("carvajal_cut"), .3, 0, 8); a.torso(0, .2 - .5 * u, 0, (0, 0, 0), (2 - 7 * u, 0, -5 * u), (-9 * u + 4, float(24 * gl), 0)); a.stand(.4, .3); ap = V3(-3.5, 11.2, 2.6); near = a.shoulder("R") + a.F @ V3(1.6, -1.0, 4.0); got = t > pl; w = lerp(near, ap + V3(.1, -1.5, -.1), u)
    a.hand("R", (0, 0, 0), (1, -.6, -.2), lerp((.45, .2, 1), (-.05, 1, .15), u), lerp((.2, 1, .1) if 0 else (.1, -1, .3), (.1, -.2, 1), u), (40, 46, 50, 54), 6, (30, 18), w=w); a.hand("L", (.02, -.62, .52), (1, -.5, -.3), (-1, .10, .25), (.15, -.55, 1), (28, 32, 36, 40), 3, (6, 0)); a.done(); cen = a.p.P["wrist.L"]; stash = [apple(cen + a.F @ V3(-1.5 + dx, 1.05 + dy, dz + .1), .98, i % 2 == 0) for i, (dx, dy, dz) in enumerate(((0, 0, .3), (-1.7, .25, .2), (-.8, 1.45, .0), (1.4, .35, -.2)))]
    wr = a.p.P["wrist.R"]; fg = a.p.Rg["wrist.R"]; hand_c = wr + (a.p.P["finger3-1.R"] - wr) * 1.15 + a.F @ V3(0, .35, .75); A = apple(hand_c if got else ap + V3(0, .1 * math.sin(t * 9) * (t > .7), 0), 1.05)
    cam = cam_((1.4 - 1.2 * t, 4.4, 28.5 - 2.2 * t), (-.3, 3.7, 0), 43, t, 2 - 2 * t); tr = tree(-8.5, -4.5, 35, 3, 10, 14); tr2 = tree(13, -24, 34, 5, 8, 13); tr3 = tree(-26, -34, 34, 7, 6, 13)
    return scene(cam, meadow(), [Obj(tr3, blur=1.4), Obj(tr2, blur=.9), Obj(tr, z=33), Who("carvajal_cut", a, dict(KNOW, smile=.55, teeth=.7 * (t > pl), lid=.32, look=(float(.7 * gl), .35 * u)), t, group="c")] + [Obj(q, group="c") for q in stash] + [Obj(A, group="c")] + weeds([(-6, 5), (6.5, 4)], t), t, 28, 1.)
# 27 "gets a stomachache,"
@shot(27)
def s27(t, c):
    g = said(130, 27); u = pop(t, g - .22, g + .08); w = .35 * math.sin(t * 34) * u; a = Act(actor("carvajal_cut"), 0, 0, -8); a.torso(w * .5, .3 + 1.3 * u, 0, (8 * u, 0, 0), (4 + 28 * u, 0, w * 4), (2 - 14 * u, 6, 6 * u)); a.stand(.3 + .3 * u)
    for S, s in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.1, -.3), (-1, -.15 * s, .15), (.1, .1, 1), (26, 30, 34, 38), 5, (14, 6), w=a.p.root + a.F @ V3(1.75 * s, 1.9 + .5 * s, 2.7))
    a.done(); it = [Who("carvajal_cut", a, dict(PAIN, puff=.7 * u, teeth=.9 * u, tear=.4 * u, lid=.2), t)] + [Obj(apple((x, G + .7, z), .95, False, True, V3(.8, .5, .4)), lw=.8) for x, z in ((-4.2, 5), (3.6, 6), (5.5, 1))]
    cam = cam_((.8, 3.2, 25 - 3.2 * ease(t, .2, .9)), (0, 2.4 - 1.0 * u, 0), 42, t, 4 * u); return scene(cam, meadow(), [Obj(tree(-9, -14, 35, 3), blur=.8), Obj(tree(11, -20, 34, 5), blur=1.)] + it, t, 24, 1.)
# 28 "and naps on the grass."
@shot(28)
def s28(t, c):
    b = math.sin(t * 4.4); a = supine("carvajal_cut", 0, -.5, 0, t, 3 * b, (4 * b, 14, 8), (.9, 0.)); s = a.shoulder
    for S, q in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, 0, -.1), (-1, .35, -.1), (0, 1, -.4), 10, 4, w=a.sh["head"] + V3(2.0 * q, -.7, -1.0)) if S == "L" else a.hand(S, (0, 0, 0), (1, .2, -.1), (.9, -.1, .4), (.1, 1, .1), (16, 20, 24, 28), 6, (12, 4), w=a.p.root + V3(-1.3, 2.0 + .25 * b, -2.6))
    a.done(); cam = Cam((1.2 - .9 * t, 24 - 2.2 * t, 6.0), (0.4, G, -3.4), 46, roll=-14 + 5 * t); L = [moved(leaf_((0, 0, 0), (1, 0, .2), 1.3, .3, "leaf_l"), rot(Y, 200 * t + 70 * i) @ rot(X, 40 * math.sin(3 * t + i)), V3(-5 + 3.4 * i + math.sin(2 * t + i), 5 - 7 * t - i * .6 + 3, -5 + 2.3 * i)) for i in range(4)]
    def zz(im, cam_v):
        h = cam_v.proj((a.p.P["head"] + V3(1.6, 1, -1.2))[None])[0]; im = np.ascontiguousarray(im)
        for i in range(3):
            u = (t * .9 + i / 3) % 1.; s = 1.6 + 3.2 * u; al = min(1, 5 * u) * (1 - u) ** .5; q = h[:2] + V3(60 + 170 * u + 26 * math.sin(6 * u + i), -40 - 330 * u, 0)[:2]; P = np.array([(-1, -1), (1, -1), (-1, 1), (1, 1)]) * 22 * s * .5 @ np.array([[math.cos(.2), math.sin(.2)], [-math.sin(.2), math.cos(.2)]]) + q; m = np.zeros((H, W), np.uint8); m2 = m.copy(); Q = np.round(P * 8).astype(np.int32); cv2.polylines(m, [Q], False, 255, int(9 * s), cv2.LINE_AA, 3); cv2.polylines(m2, [Q], False, 255, int(4.2 * s), cv2.LINE_AA, 3); im = im * (1 - m[..., None] / 255. * al) + np.array((20, 13, 28), np.float32) / 255 * (m[..., None] / 255.) * al; im = im * (1 - m2[..., None] / 255. * al) + np.array((235, 250, 255), np.float32) / 255 * (m2[..., None] / 255.) * al
        return im.astype(np.float32)
    return scene(cam, meadow(), [Who("carvajal_cut", a, dict(lid=1., smile=.45, open=.22 + .2 * b, brow=.04), t)] + [Obj(apple((x, G + .6, z), .95, False, True, V3(.8, .4, .5)), lw=.8) for x, z in ((-4.6, 2), (4.4, 4.5), (-3.8, 6.5))] + [Obj(L, lw=.6, shadow=False)] + [Obj([tuft(x, z, 1.8, i, 7, t)], lw=.55, shade=.4) for i, (x, z) in enumerate(((-6, -4), (6, -6), (5.6, 0), (-5.6, 7), (6.2, 8)))], t, 28, .5, light=(-.5, 1.0, -.2), post=zz)

# 29 "Meanwhile, American Fred Lorz"
@shot(29)
def s29(t, c):
    v = 11.; st_ = 1.02; d = v * min(t, st_) + 1.6 * ease(t, st_, st_ + .3); z = d; cam = cam_((-3 + 2 * t, 1.2, z + 28 - 1.6 * t), (0, 1.3 - .6 * ease(t, 1.1, 1.5), z), 43, t, 2)
    if t < st_: a = run(actor("lorz"), d, 0, 0, 4, 12.2, 15)
    else:
        q = ease(t, st_, st_ + .35); h_ = abs(math.sin((t - st_) * 9)); a = Act(actor("lorz"), 0, d, 4); a.o[1] = .7 * h_; a.torso(-.4, .4 + 1.0 * q, 0, (10 * q, 0, 4), (16 + 26 * q, 0, -6 * q), (-4 - 10 * q, 0, 6)); a.foot("R", .2, 0, 12); a.foot("L", .3, lerp(0, 1.6, q), 10, 3.3 * q, 24 * q); a.done(); k_ = a.p.P["lowerleg01.L"]; cf = lerp(k_, a.p.P["foot.L"], .32)
        for S, s in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, .1, -.5), (-.5 * s if S == "L" else .8, -.8, .2), (.9, .1, .3), (40, 46, 50, 54), 4, (24, 12), w=lerp(a.shoulder(S) + V3(s, -3, 2), cf + V3(1.55 * s, 1.6, .8), q))
        blend(a, snap(run(actor("lorz"), v * st_, 0, 0, 4, 12.2, 15)), ease(t, st_ - .04, st_ + .26))
    a.done(); e = dict(PUFF, knit=.4) if t < st_ - .05 else dict(PAIN, pop=(.3, .3), squint=(.1, .5)); return scene(cam, road_z(), [Who("lorz", a, e, t)] + clouds_of_dust(t, lambda q: V3(0, G + .2, v * min(q, st_) - 3) if q < st_ + .2 else V3(0, -99, 0), 9, (0, 2, -2), .9, .7, 121, spread=1.4), t, 27, 1.)
# 30 "cramps up and quits."
@shot(30)
def s30(t, c):
    g = ease(t, .85, 1.05); sh_ = math.sin(t * 30) * (1 - g) * .8; a = bust("lorz", t, 10, 18 - 8 * g, (4 + 8 * g, -6 + sh_ * 2 + 16 * math.sin((t - .85) * 12) * g, 5), 2.); rest_arms(a, t); a.hand("R", (.12, .06, .72), (.9, -.9, .1), (-.3, 1, .15), (.1, -.1, -1), 8, 8, (4, 0)) if g > .4 and 0 else None; a.done(); h = a.p.P["head"]
    cam = cam_(h + V3(-.7, .5, 13.6 - 2 * t), h + V3(0, .2, 0), 31, t, -3 + 3 * t); e = {k: v for k, v in PAIN.items()}; e.update(squint=(.75 * (1 - g), .55 * (1 - g)), lid=.25 + .45 * g, teeth=.9 * (1 - g), knit=.9 - 1.3 * g, puff=.8 * g, smile=-.7 + .2 * g); return scene(cam, road_z(), [Who("lorz", a, e, t)], t, 13, 1.2)

BACK = np.array([-2.4, 11.4, -10.6])
def rider(t, x, z, yaw, rk, y, up=1., wave=True, look_=(0, 0, 0)):
    """Lorz perched on the back of the seat."""
    P0 = car_at(BACK, x, z, yaw, rk, 0, y); P1 = car_at((-9.5, 8.6, -5.0), x, z, yaw); P = lerp(P1, P0, up); a = Act(actor("lorz"), P[0], P[2], yaw + 40 * (1 - up)); a.o[1] = P[1] - (a.hipy - 1.2) + 2.0 * math.sin(math.pi * up); a.torso(0, 0, 0, (0, 0, rk), (2 + 14 * (1 - up), 0, rk), look_)
    for S, s in (("L", 1), ("R", -1)): sit = car_at(BACK + V3(1.0 * s, -4.8, 4.6), x, z, yaw, rk, 0, y); st = P + a.F @ V3(1.2 * s, -7.2 + (1.5 if s > 0 else 0), 1.2 * s); a.foot(S, w=lerp(st, sit, up), pole=(.15, 1, .7))
    v = math.sin(t * 13); a.hand("R", lerp((.4, .2, .5), (.62 + .10 * v, .66, .20), up), (.9, -.5, -.3), lerp((.2, .3, 1), (.18 * v, 1, .1), up), (.05, .15, -1), 8, 9, (4, 0)); a.hand("L", (.42, -.62, .30), (.9, .2, -.6), (-.1, -1, .4), (.9, .4, 0), 30, 4); return a
# 31 "He climbs into his manager's car"
@shot(31)
def s31(t, c):
    u = ease(t, .12, .80); rk = 1.5 * spring(t - .75, 2.2, 4); y = -.35 * spring(t - .75, 2.4, 4); yw = -28; a = rider(t, 0, 0, yw, rk, y, u, look_=(-2, 10, 0)); a.done(); d = drive_in("driver", 0, 0, yw, t, rk, y, turn=(0, -40 * ease(t, .5, .8), 0)); d.done()
    cam = cam_((-4 + 3 * t, 5.4, 46 - 4 * t), (-.6, 3.6, 0), 41, t); return scene(cam, road(), [Obj(car(0, 0, yw, 0, rk, 0, 0, 0, y), group="car"), Who("driver", d, dict(KNOW, look=(-.6, .1)), t, group="car"), Who("lorz", a, dict(smile=.4 + .3 * u, teeth=.7 * u, knit=.2, look=(.2, 0), sweat=.6), t, group="car")], t, 45, .9)
# 32 "and waves from the back seat"
@shot(32)
def s32(t, c):
    v = 20.; X_ = v * t; rk = 1.6 * math.sin(t * 10); y = .25 * abs(math.sin(t * 12)); a = rider(t, X_, 0, 38, rk, y, 1., look_=(-4, -24, 6 * math.sin(t * 4))); a.done(); h = a.p.P["head"]; cam = cam_(h + V3(1.0 - 1.2 * t, -.4, 21 - 1.6 * t), h + V3(-.6, -1.8, 0), 40, t, 3 - 3 * t, .5)
    return scene(cam, road(), [Obj(car(X_, 0, 38, X_, rk, 0, 0, 0, y), group="car"), Who("lorz", a, dict(JOY, lid=.35, arch=(.1, .8), smirk=.3, open=.15, look=(.1, .1)), t, group="car")], t, 21, 1.)
# 33 "for miles."
@shot(33)
def s33(t, c):
    v = 34.; X_ = v * t - 8; rk = 1.2 * math.sin(t * 12); y = .3 * abs(math.sin(t * 14)); a = rider(t, X_, 0, 90, rk, y, 1., look_=(-4, -50, 0)); a.done(); d = drive_in("driver", X_, 0, 90, t, rk, y); d.done(); cam = cam_((X_ + 4 - 6 * t, 5.0, 55), (X_ - 0, 4.4, 0), 44, t, 0, .5)
    return scene(cam, road(), [Obj(car(X_, 0, 90, X_, rk, 0, 0, 0, y), group="car"), Who("driver", d, dict(KNOW), t, group="car"), Who("lorz", a, JOY, t, group="car")] + clouds_of_dust(t, lambda q: V3(v * q - 24, G + .8, 0), 16, (-6, 5, 0), 2.6, .9, 131, spread=1.), t, 55, .7)
# 34 "When the car breaks down, Lorz hops out,"
@shot(34)
def s34(t, c):
    b = said(161, 34) - .08; go = 17 * (min(t, b) + .16 * ease(t, b, b + .5)) - 17 * b; k_ = t - b; rk = 3.5 * spring(k_, 3.2, 4) + 1.2 * math.sin(t * 13) * (t < b); pt = 4 * spring(k_, 2.2, 4); y = -.8 * ease(t, b, b + .3) + .5 * spring(k_, 4, 4); hop = ease(t, said(164, 34) - .10, said(164, 34) + .46); yw = 42; bon = pop(t, b + .15, b + .4) * .55; X_, Z_ = go * math.sin(math.radians(yw)), go * math.cos(math.radians(yw))
    d = drive_in("driver", X_, Z_, yw, t, rk, y, pt, turn=(8 * (t > b), 0, 0)); d.done(); it = [Obj(car(X_, Z_, yw, go, rk, pt, bon, 0, y), group="car"), Who("driver", d, dict(FEAR, open=.3) if t > b else KNOW, t, group="car")]
    if hop < .02: a = rider(t, X_, Z_, yw, rk, y, 1., look_=(0, -30, 0)); a.done(); it.append(Who("lorz", a, JOY if t < b else dict(FEAR, sweat=0), t, group="car"))
    else:
        P0 = car_at(BACK, X_, Z_, yw); P1 = V3(-2.6, 0, 14.0); P = lerp(P0, P1, hop); a = Act(actor("lorz"), P[0], P[2], lerp(yw, 14, hop)); a.o[1] = (P0[1] - a.hipy + 1.2) * (1 - hop) ** 1.6 + 4.2 * math.sin(math.pi * hop); land_ = spring(t - said(164, 34) - .46, 2.5, 6) * (hop >= 1); tk = math.sin(math.pi * hop); a.torso(0, .3 + 1.2 * abs(land_) + .8 * hop * (1 - ease(t, 2.05, 2.2)), 0, (6, 0, 0), (12, 0, 0), (-6, 0, 0)); a.foot("L", .4, .5, 12, .0 + 1.6 * tk, 20 * tk).foot("R", .4, -.6, 12, .4 * tk, 34 * tk)
        for S, s in (("L", 1), ("R", -1)): a.hand(S, (.75, -.1 + .5 * tk, .25), (.6, -.6, -.6), (.8, .5, .3), (.1, .3, -1), 10, 9, (4, 0))
        blend(a, snap(rider(t, X_, Z_, yw, rk, y, 1., look_=(0, -30, 0))), ease(hop, 0, .45)); a.done(); it.append(Who("lorz", a, dict(JOY, open=.1), t, group="car"))
    if t > b: bp = car_at((0, 13, 12), X_, Z_, yw); it += clouds_of_dust(min(t - b, 9), lambda q: bp + V3(0, 0, .5) if q > 0 else V3(0, -300, 0), 12, (1.5, 11, 0), 1.7, 1.2, 141, spread=1.3, col="#d9d2cc", dark="#6d6470", a=.9)
    cam = cam_((1 + 1 * t, 6.2, 57 - 3 * t), (2.2, 3.6, 3), 43, t, 2 - 2 * t); return scene(cam, road(), it, t, 50, .8)
# 35 "jogs into the stadium,"
@shot(35)
def s35(t, c):
    v = 11.; d = v * t; a = run(actor("lorz"), d - 6, 0, 0, 3, 11.6, 8, head=(-6, 14 * math.sin(t * 4), 0)); a.done(); z = d - 6; cam = cam_((3.5 - 2 * t, -.8 + .8 * t, z + 29), (0, 1.0, z), 42, t, -3 + 3 * t); return scene(cam, lanes_z(), [Who("lorz", a, dict(KNOW, smile=.6, teeth=.6, look=(.4 * math.sin(t * 4), .1), sweat=.4), t)], t, 28, .8, "cheer", .8)
# 36 "and steals the crowd's cheers."
@shot(36)
def s36(t, c):
    j = abs(math.sin(t * 5.6)); a = Act(actor("lorz"), 0, 0, 0 + 16 * math.sin(t * 2.6)); a.o[1] = .9 * j; a.torso(0, .5 - .3 * j, 0, (0, 0, 0), (-7, 0, 0), (-10, 12 * math.sin(t * 2.6), 0)); a.stand(.8)
    for S, s in (("L", 1), ("R", -1)): (a.fist if S == "L" else a.hand)(S, (.55, .72 + .08 * j, .10), (1, -.2, -.2), (.15, 1, .05), (.1, .1, 1 if S == "L" else -1), **({} if S == "L" else dict(curl=6, spread=10, thumb=(2, 0))))
    a.done(); H_ = []
    for i in range(11):
        r = np.random.default_rng(i); t0 = r.uniform(-.7, 1.3); u = t - t0
        if 0 < u < 1.7: P = V3(r.uniform(-11, 11), G + 8 + 30 * u - 17 * u * u, r.uniform(-32, -10)); kd, co, ba = (("boater", "straw", "scarlet"), ("bowler", "brown_d", "ink_b"), ("cap", "moss", "moss_d"), ("boater", "straw", "navy"))[i % 4]; H_.append(Obj(hat(None, kd, co, ba, P, rot(nrm(r.normal(0, 1, 3)), 380 * u * r.uniform(.5, 1.2)), 1.7), lw=.8, shadow=False, blur=.5))
    cam = cam_((-1.6 + 1.6 * t, 1.6, 29 - 2.0 * t), (0, 3.0, 0), 45, t, -3 + 3 * t); return scene(cam, stadium(), H_ + [Who("lorz", a, dict(JOY, open=.35), t)], t, 28, .8, "cheer", 1.2)
# 37 "Officials expose the fake victory"
def pointing(n, S, x, z, yaw, t, u, tgt, lean=8, head=(0, 0, 0)):
    a = Act(actor(n), x, z, yaw); a.torso(0, 0, .5 * u, (0, 0, 0), (2 + lean * u, 0, 0), head); a.stand(.3, .8); o = "R" if S == "L" else "L"; d = nrm(np.asarray(tgt, float) - a.shoulder(S)); dl = a.F.T @ d * V3(1 if S == "L" else -1, 1, 1); a.hand(S, (0, 0, 0), (.7, -.8, -.2), lerp((0, -1, .2), dl, u), (.15, 1, .1), (4, 66, 70, 74), 0, (38, 28), w=lerp(a.shoulder(S) + a.L2W(S, (.25, -.85, .15)) * a.La, a.shoulder(S) + d * a.La * .96, u)); a.fist(o, (.34, -.56, .12), (1, .1, -.5), (-.8, -.5, .4), (.3, .5, .8)); return a
@shot(37)
def s37(t, c):
    u = pop(t, .42, .72); v = pop(t, .58, .88); ch = ease(t, .55, .8); L = Act(actor("lorz"), 0, -5, 0); L.torso(0, .2 + .5 * ch, -.6 * ch, (0, 0, 0), (-4 - 4 * ch, 0, 0), (-2, 0, 0)); L.stand(.5)
    for S, s in (("L", 1), ("R", -1)): L.hand(S, lerp((.55, .70, .1), (.30, -.10, .55), ch), (1, -.5, -.3), lerp((.15, 1, .05), (.1, 1, .25), ch), lerp((.1, .1, -1), (.05, .2, -1), ch), 8, 9, (4, 0))
    L.done(); T_ = L.p.P["head"] + V3(0, -1.5, 0); a = pointing("judge", "L", -5.9, 3.4, 128, t, u, T_ + V3(-1.2, .6, 0), 8, (0, -34, 0)); a.done(); b = pointing("clerk", "R", 6.3, 2.6, -126, t, v, T_ + V3(1.2, .4, 0), 8, (0, 34, 0)); b.done()
    cam = cam_((1.0 - 1.2 * t, 3.8, 33 - 2.6 * t), (0, 1.9, 0), 43, t, 2 - 2 * t); return scene(cam, stadium(), [Who("lorz", L, dict(FEAR, open=.25, sweat=1.) if ch > .4 else JOY, t), Who("judge", a, dict(RAGE, open=.35), t), Who("clerk", b, dict(RAGE, open=.3), t)], t, 36, .9, "cheer" if t < .8 else "boo")
# 38 "and boo him off the track."
@shot(38)
def s38(t, c):
    p_ = math.sin(t * 9); a = Act(actor("judge"), -4.0, 0, 34); a.torso(0, 0, .2, (0, 0, 0), (12 + 4 * p_, 0, 0), (-3 + 4 * p_, -4, 0)); a.stand(.4, .6); a.hand("L", (.25, -.02 + .10 * p_, .86), (.7, -.8, -.2), (.35, .15 + .3 * p_, 1), (.1, 1, -.1), (4, 66, 70, 74), 0, (38, 28)); a.fist("R", (.34, -.56, .12), (1, .1, -.5), (-.8, -.5, .4), (.3, .5, .8)); a.done(); d = 4.4 * t; L = walk(actor("lorz"), d + 1, -.2, -12, 72, 4.6, lean=14, head=(20, -10, 0)); L.done()
    m = a.p.at("head", V3(0, -.7, 1.6)); it = [Who("judge", a, dict(RAGE, open=.55 + .3 * abs(p_), teeth=.6), t), Who("lorz", L, dict(WOE, sweat=1., look=(-.2, -.5)), t, blur=.3)]; r = np.random.default_rng(3)
    for i in range(7):                                            # hats and apple cores thrown at him
        t0 = .05 + i * .17; u = t - t0
        if 0 < u < .75: tgt = V3(1.6 + 4.2 * (t0 + .75), 5.5, -12.5); s0 = V3(r.uniform(-2, 12), 9, -60); it.append(Obj(apple(lerp(s0, tgt, u / .75) + V3(0, 9 * math.sin(math.pi * u / .75), 0), 1., False, True, rot(X, 700 * u) @ Y), lw=.7, shadow=False))
    cam = cam_((-.6 + .6 * t, 4.2, 24 - 1.6 * t), (.2, 3.5, 0), 43, t, -3 + 3 * t); return scene(cam, stadium(), it, t, 24, .9, "boo", 1.3)

# 39 "Now only Thomas Hicks can win,"
@shot(39)
def s39(t, c):
    v = 8.5; d = v * t; a = run(actor("hicks"), d, 0, 0, 0, 9.6, 14, head=(4 - 6 * ease(t, .9, 1.2), 4 * math.sin(t * 7), 7 * math.sin(t * 5)), bounce=.8); a.done(); h = a.p.P["head"]; u = ease(t, 0, 2.1); cam = cam_((1.8 - 2.2 * u, h[1] - .2, d + 26 - 10.5 * u), (0, h[1] - 2.6 + 2.3 * u, d), 39, t, 3 - 4 * u, .5)
    return scene(cam, road_z(), [Who("hicks", a, dict(SPENT, lid=.45 - .22 * ease(t, .9, 1.2), knit=-.4 + 1.1 * ease(t, .9, 1.2), look=(0, .1)), t, wind=.6)] + clouds_of_dust(t, lambda q: V3(0, G + .2, v * q - 3), 7, (0, 2, -1), .8, .8, 151), t, 24 - 10 * u, 1.)
# 40 "except his legs give out."
@shot(40)
def s40(t, c):
    g = said(195, 40); k = ease(t, g - .02, g + .34); wob = math.sin(t * 17) * ease(t, .2, .9) * (1 - k); d = 5.5 * min(t, g) + 1.2 * k; bn = spring(t - g - .34, 3.2, 6) * (t > g + .34)
    if k <= 0: a = walk(actor("hicks"), d, 0, 0, 5, 5.0, drop=1.2 + .5 * abs(wob), lean=12, head=(6, 0, 9 * wob)); a.p.root[0] += .5 * wob
    else: a = kneel("hicks", 0, d, 5, t, k, (4 * k, 0, 0), (18 + 14 * k + 6 * bn, 0, 5), (8 + 14 * k - 10 * ease(t, 1.62, 1.8), 0, 7))
    if k > 0:
        for S, s in (("L", 1), ("R", -1)): a.hand(S, lerp((.5, -.3, .3), (.36, -.80, .42), k), (1, .1, -.5), (.15, -1, .5), (.8, .3, .2), 18, 6)
        o_ = walk(actor("hicks"), 5.5 * g, 0, 0, 5, 5.0, drop=1.2, lean=12, head=(6, 0, 0)); blend(a, snap(o_), ease(t, g - .06, g + .24))
    a.done(); it = [Who("hicks", a, dict(FEAR, open=.35, sweat=1.) if t < g + .3 else dict(PAIN), t, wind=.6 * k)]
    if t > g + .2: it += clouds_of_dust(t - g - .2, lambda q: V3(0, G + .2, d - 1) if 0 <= q < .15 else V3(0, -300, 0), 40, (0, 2.6, 1.5), 1.2, .8, 161, spread=2.6)
    cam = cam_((4.8 - 2.4 * t, .4 - 1.4 * k, d + 28 - 2 * t), (0, 1.2 - 1.6 * k, d), 43, t, -4 + 3 * t); return scene(cam, road_z(), it, t, 27, 1.)
def beg(t, dy=0., z=0., yaw=0., rockk=1.):
    r = math.sin(t * 11) * rockk; a = kneel("hicks", 0, z, yaw, t, 1., (2, 0, 0), (12 + 3 * r, 0, 0), (-16 + 2 * r, 0, 8)); m = (a.shoulder("L") + a.shoulder("R")) / 2 + a.F @ V3(0, -1.1 + .35 * r, 3.3)
    for S, s in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.6, -.3), (-.32, 1, .15), (.75, .2, .55), (52, 56, 60, 62), 0, (20, 10), w=m + a.F @ V3(.62 * s, -.9 + .05 * s, -.10 * s))
    return a
# 41 "Hicks begs to"
@shot(41)
def s41(t, c):
    a = beg(t, yaw=-10); a.done(); T = []
    for n, x, S in (("lucas", -5.6, "L"), ("train2", 5.4, "R")): b = bust(n, t, 58 if x < 0 else -58, 2, (12, 0, 0), .6, x, -4.5); folded(b); b.done(); T.append(Who(n, b, dict(lid=.45, knit=.5, smile=-.35, look=(0, -.5)), t))
    cam = cam_((1.4 - 1.4 * t, 1.6, 32 - 2 * t), (0, 1.6, 0), 43, t); return scene(cam, road(), [Who("hicks", a, dict(WOE, open=.35, teeth=.4, tear=.9, sweat=1., lid=.22), t)] + T, t, 29, 1.)
def folded(a):
    """Arms folded across the chest."""
    c_ = (a.shoulder("L") + a.shoulder("R")) / 2
    a.hand("L", (0, 0, 0), (1, -.7, .1), (-1, .16, .1), (.05, .25, 1), (24, 28, 32, 36), 2, (10, 4), w=c_ + a.F @ V3(-.75, -2.55, 2.75)); a.hand("R", (0, 0, 0), (1, -.7, .1), (-1, .28, -.05), (.05, .3, 1), (24, 28, 32, 36), 2, (10, 4), w=c_ + a.F @ V3(.65, -2.05, 3.45)); return a
# 42 "lie down in the dirt."
@shot(42)
def s42(t, c):
    a = beg(t, yaw=-6, rockk=.7); a.done(); h = a.p.P["head"]; cam = cam_(h + V3(.5, 2.0, 15.5 - 1.6 * t), h + V3(0, -.45, 0), 34, t, 3 - 3 * t); return scene(cam, road(), [Who("hicks", a, dict(knit=-1., brow=.07, smile=-.8, open=.2 + .2 * abs(math.sin(t * 9)), tear=1., lid=.12, look=(0, .45), crease=.4, sweat=1., low=.6), t, after=veins(a.p, .7))], t, 15, 1.2)
