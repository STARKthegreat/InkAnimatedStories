"""Shots 26 to 37: the report, the count, and who won."""
from stagecraft import *
LAMP = (1.02, .86, .70)
def lampglow(c, r=9., amt=.42, t=0.):
    def f(im, cam): q = cam.proj(np.asarray(c, float)[None])[0]; yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; g = np.exp(-((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (cam.f / q[2] * r) ** 2) * amt * (1 + .06 * math.sin(t * 13) + .04 * math.sin(t * 29)); g = cv2.resize(g, (W, H))[..., None]; return im + (1 - im) * g * np.array(bgr("#ffb65c"), np.float32) / 255
    return f
def lantern(at): return [m for m in moved([lathe([(0, 0), (.9, 0), (.95, .5), (.6, .7), (.55, .8)], "red_d", n=24), lathe([(.55, .8), (.85, 1.3), (.85, 1.9), (.5, 2.5)], "glow", n=24), lathe([(.5, 2.5), (.72, 2.6), (.6, 3.0), (.2, 3.2), (0, 3.2)], "red_d", n=24), tube([(1.0 * math.cos(a), 2.4 + 1.7 * math.sin(a), 0) for a in np.linspace(.1, 3.04, 14)], .06, "gunmetal_d", "spear", 6)], at)]
def desk(y=-1.6, z=4.2, w=11.): return [box((w, .45, 6.2), "wood", (0, y - .22, z)), box((w - .6, 1.6, .3), "crate_d", (0, y - 1.2, z + 2.8))] + [box((.6, 6.4, .6), "crate_d", (s * (w / 2 - .6), y - 3.6, z + q)) for s in (-1, 1) for q in (-2.6, 2.6)]

# 26 "Then the major files his report."
@shot(26)
def s26(t, c):
    k = t / dur(26); n = int(t * 11); a = Act(actor("major"), 0, 0, 0); hit = burst_at(t, 11); L_ = n % 2 == 0; bell = said(186, 26); push = pop(t, bell, bell + .3); y = -1.6
    a.torso(0, 4.2, 0, (0, 0, 0), (15, 0, 0), (4 - 8 * push, 4 * math.sin(t * 2.2), 0)); a.stand(.6, 0)
    for S, s, on in (("L", 1, L_), ("R", -1, not L_)): d = .55 * hit * on; r = np.random.default_rng(n + s * 50 + 100); a.hand(S, (0, 0, 0), (1, -.4, -.4), (-.15 * s * 1, -.55, 1), (0, 1, .4), (30 + 18 * hit * on, 24, 26, 34), 6, (12, 8), w=np.array([s * (1.5 + .5 * r.random()), y + 2.55 - d + .3, 1.5]) + (np.array([-1.2, .9, 1.2]) * push if S == "R" else 0))
    a.done(); T_ = typewriter((0, y, 3.9), 180, n % 9, (.9 - 1.9 * ((t * .8) % 1)) * (1 - push) - .9 * push, .74, .22 + .16 * k)
    cam = cam_((6.6 - 2.4 * k, 8.4, 22 - 2.4 * k), (.1, 1.7, 1.5), 37, t, -2 + 2 * k); lp = np.array([-4.2, y, 3.2])
    return scene(cam, night(), [who("major", a, dict(lid=.42, look=(0, -.75), knit=.25, smile=.1 + .5 * push, smirk=.4 * push), hatted=False, group="d", grade=LAMP, sdir=np.array([-.8, .5, .9])), Obj(T_, group="d", grade=LAMP, shade=.5), Obj(desk(y), group="d", grade=LAMP, shade=.5), Obj(lantern(lp), group="d", shade=0.), Obj(hat(None, "slouch", at=(4.0, y + .1, 4.6), R=euler(0, 40, 0), k=1.5), group="d", grade=LAMP)], t, 22, 1.2, light=(.5, .6, -.5), shadow=dict(dark=.4, col="#0a0c1c"), post=lampglow(lp + [0, 1.6, 0], 9, .44, t))

# 27 "Nine hundred and eighty-six birds dead, from nearly ten thousand rounds."
@shot(27)
def s27(t, c):
    k = t / dur(27); a = Act(actor("major"), 0, 0, 6); up = pop(t, .1, .55); two = t > said(194, 27) - .1; a.torso(0, 0, 0, (0, 0, 0), (2, 0, 0), (-2 + 2 * math.sin(t * 3), 10, 0)); a.stand(.3); P = lerp((1.0, -1, 4.2), (1.35, 3.3, 4.4), up) + np.array([0, .10 * math.sin(t * 4), 0]); n_ = nrm(np.array([-.12, .06, 1.])); w, h = 4.3, 5.5
    a.hand("L", (0, 0, 0), (1, -.7, 0), (-.7, .5, .0), (.3, .1, -1), 14, 3, (6, 4), w=P + np.array([w / 2 + .62, -1.7, -2.0])).hand("R", (0, 0, 0), (1, -.8, -.2), (.25, .55, .75) if two or 1 else 0, (.6, .3, -.8), (4, 62, 66, 70), 0, (38, 26), w=P + np.array([-w / 2 - 1.55 + .35 * pop(t, .9, 1.2) - .10 * math.sin(t * 8), .10 - 2.0 * ease(t, said(193, 27) - .1, said(193, 27) + .25), .5])); a.done()
    s = sheet_of(P, n_, Y, w, h, "REPORT\n\nBIRDS DEAD\n986\n\nROUNDS\n9,860", 92, curl=.12, tex=(560, 718)); M = [s]; cam = cam_((.8 - .6 * k, 5.4, 22 - 2.0 * ease(t, .2, dur(27))), (.4, 4.8, 0), 42, t, 1 - 2 * k)
    return scene(cam, day(), [who("major", a, dict(KNOW, smile=.5, look=(.45, -.1), open=.35 * max(0, math.sin(t * 13)) * (t > .2) * (t < dur(27) - .5)), group="r"), Obj(M, group="r", lw=.8, shade=.4)] + field(t, -6, cam=cam, focus=19), t, 19, 1.3)

# 28 "Ten rounds for every bird."
@shot(28)
def s28(t, c):
    M = []; k = t / dur(28); y0 = -1.0
    for i in range(10):
        u = t - .08 - .085 * i
        if u > 0: x = (i - 4.5) * .78; M += round303((x, y0 + (6 * (1 - u / .13) ** 1 if u < .13 else .25 * abs(spring(u - .13, 4, 9))), 3.2 + .12 * math.sin(i * 2)), rot(Z, 5 * spring(u - .13, 4, 6)) @ Y, 1.0)
    d = pop(t, .75, 1.1); e = emu_stand(-9.0 + 0, -3.2, 84, 0, t, 3, neck=TALL * .4 + np.array([28, 26, 10, -4]) * d, turn=-12 - 16 * d, head=10 * d, tilt=14 * ease(t, 1.25, 1.5), beak=.2 * d); top = [box((16, .5, 7), "wood", (0, y0 - .27, 2.4)), box((15.4, 1.8, .3), "crate_d", (0, y0 - 1.4, 5.6))]
    J = jitter(t, [.21 + .085 * i for i in range(10)], .03); cam = cam_(np.array([.8 - 1.2 * k, 3.4, 22 - 2 * k]) + J, np.array([-.2, 2.0, 0]) + J, 40, t, -1.5)
    return scene(cam, day(), [Emu(e, 3, lid=.44 + .5 * (abs(t - 1.3) < .05), look=(.5, -.3)), Obj(top, lw=.9)] + ([Obj(M, lw=.9, sdir=np.array([-.6, .7, .7]), z=12.)] if M else []) + field(t, -7, cam=cam, focus=20), t, 20, 1.3, shadow=dict(dark=.35))

# 29 "On the tenth of December, he is recalled."
@shot(29)
def s29(t, c):
    k = t / dur(29); rd = said(210, 29) - .25; r = pop(t, rd, rd + .35); a = Act(actor("major"), .4, 0, -10); a.torso(0, .4 * r, 0, (0, 0, 0), (6 + 4 * r, 0, 0), (12 - 4 * r + 8 * ease(t, rd + .6, rd + 1.1), 4, 0)); a.stand(.3); P = a.sh["neck01"] + a.F @ np.array([0, -1.5 - .8 * r, 4.4]); n_ = nrm(a.F @ np.array([0, .55, -1.])); sh = .06 * math.sin(t * 34) * r
    for S, s in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.7, 0), (-.62, .70, .10), (.1, 0, -1.), (26, 30, 34, 40), 3, (12, 8), w=P + a.F @ np.array([s * 2.35, -1.55 + sh, .55]))
    a.done(); sg_ = Act(actor("sergeant"), -4.6, -6, 24); sg_.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (2, 6 + 10 * r, 0)); sg_.stand(.4); sg_.hand("L", (.2, -.9, .05), (.6, -.2, -1), (0, -1, .1), (1, 0, 0), 34, 0).hand("R", (.2, -.9, .05), (.6, -.2, -1), (0, -1, .1), (1, 0, 0), 34, 0); sg_.done()
    cam = cam_((-.6 + .8 * k, 5.6, 21 - 4.0 * ease(t, 0, dur(29))), (.2, 5.4, 0), 42, t, -1 + 2 * k)
    return scene(cam, eve(), [who("major", a, dict(lid=.34 - .24 * r + .2 * ease(t, rd + .6, rd + 1.1), look=(0, -.6), knit=.4 - 1.2 * r, brow=.06 * r, open=.30 * r * (1 - ease(t, rd + .7, rd + 1.1)), smile=-.2 - .6 * r), group="t", grade=(.96, .84, .84)), Obj([sheet_of(P, -n_, Y, 4.2, 3.0, "TELEGRAM", 86, curl=-.15, tex=(560, 400))], group="t", lw=.8, shade=0., grade=(.96, .84, .84)), who("sergeant", sg_, dict(look=(.6, 0), brow=.05 * r, lid=.3, smile=-.2), blur=1., grade=(.92, .80, .82))] + field(t, -9, cam=cam, focus=19, hcol="#e08a50", grade=(.90, .74, .76)), t, 19, 1.4)

# 30 "The campaign is over. The farms are still wrecked."
@shot(30)
def s30(t, c):
    k = t / dur(30); cut = ease(t, 1.1, 2.4); it = [Obj(fence(-30, 34, -9, broken=(1, 3, 4, 6, 8), gap=(5,), seed=8)), Obj(windmill(-20, -44, t * .5), blur=.8, lw=.9), Obj(sign((6.6, GROUND, -1), "FOR\nSALE", -12, 9, w=6.4, h=4.4, size=170, post=9.4))]
    it += [Emu(emu_walk(5.2 * t, -9.5, -4, 82, t, 1, down=.0, turn=-12), 1), Emu(emu_stand(3.5, -26, 40, .7 + .3 * math.sin(t * 3), t, 2), 2, n=70, blur=.5), Emu(emu_walk(4 * t, 9, -34, -70, t, 3), 3, n=60, blur=.7)]
    r = np.random.default_rng(7); hits = [Obj([m for i in range(16) for m in round303((r.uniform(-7, 7), GROUND + .15, r.uniform(1, 13)), nrm(np.array([r.normal(), .04, r.normal()])), .5)[:1]], lw=.7)]
    cam = cam_((-3.5 + 6 * k, 4.8 + 2.2 * k, 33 + 3 * k), (-.5 + 1.0 * k, .6, -8), 44, t, 1.5 - 2 * k)
    return scene(cam, once("wreck", lambda: Plain(DIRT, seed=18, sun_az=(.34, .5), trees=5, bushes=60, keep=lambda x, z: z < -24 and not (abs(x + 2) < 44 and z > -80), ridge=.6, huts=farm(-2, -60))), hits + it + field(t, 9, -14, cam=cam, focus=33, step=3.4, stubble=True), t, 33, .9, light=(-.5, .55, -.75), post=lambda im, cam: dust(im, cam, [(-14 + 26 * ((t * .35 + j * .27) % 1), -5 - 6 * j, ((t * .35 + j * .27) % 1) * .85, j) for j in range(4)], "#e0b08a"))

# 31 "The army goes home."
@shot(31)
def s31(t, c):
    k = t / dur(31); it = []; G_ = (.80, .68, .78)
    for n, x, z, ph in (("major", -.4, -4, 0), ("gunner", 3.4, -9, .3), ("sergeant", -4.0, -10, .55)): w = walk(actor(n), 7.4 * t, x, z, 180, cadence=ph, heavy=1.3, lean=7, head=(16, 0, 0)); w.done(); it.append(who(n, w, {}, grade=G_))
    for i, (x, z, yw) in enumerate(((-6.6, 5, 160), (6.4, 3, 200))): it.append(Emu(emu_stand(x, z, yw, 0, t, i + 1, turn=(34 if i else -30) + 6 * math.sin(t * 2 + i), tilt=6 * math.sin(t * 1.3 + i)), i, lid=.42, grade=G_, n=150))
    cam = cam_((.2, 4.0 + 1.2 * k, 33), (0, 2.4, -10), 42, t)
    return scene(cam, eve(), it + field(t, -30, cam=cam, focus=30, hcol="#e08a50", grade=(.86, .70, .74)), t, 30, .9, light=(-.12, .22, -1.), shadow=dict(dark=.55, col="#2a1430"), post=lambda im, cam: dust(im, cam, [(-.4 + 3.6 * (j - 1), -5 - 7.4 * t + 3 * ((t * 1.7 + j * .3) % 1), ((t * 1.7 + j * .3) % 1) * .7, j + 7 * int(t * 1.7 + j * .3)) for j in range(3)], "#e89a68"))

# 32 "Nobody can say exactly how many birds died in the early days."
@shot(32)
def s32(t, c):
    k = t / dur(32); sh = pop(t, .35, .75) * (1 - ease(t, 1.35, 1.7)) + pop(t, 2.0, 2.35) * (1 - ease(t, 3.1, 3.5)); it = []
    for i, (n, x, z, yw, dl) in enumerate((("major", -.2, 1.5, 2, 0), ("gunner", 4.4, -4.5, -14, .12), ("sergeant", -5.0, -4.5, 14, .2))):
        q = pop(t - dl, .35, .75) * (1 - ease(t - dl, 1.35, 1.7)) + pop(t - dl, 2.0, 2.35) * (1 - ease(t - dl, 3.1, 3.5)); a = Act(actor(n), x, z, yw); a.torso(0, -.12 * q, 0, (0, 0, 0), (2 - 4 * q, 0, 0), (2 + 3 * q, (14 if i == 1 else -10 if i == 2 else 0) * (1 - q), 9 * q * (-1 if t > 1.8 else 1))); a.stand(.35)
        for S in "LR": a.p.clav(S, euler(0, 0, (10 if S == "L" else -10) * q)); a.hand(S, lerp((.24, -.88, .08), (.52, -.34, .40), q), lerp((.6, -.2, -1), (.3, -1, -.3), q), lerp((0, -1, .1), (.75, .25, .6), q), lerp((1, 0, 0), (.1, -1, .15), q), 26 - 14 * q, 8 * q, (14, 8))
        a.done(); it.append(who(n, a, [dict(brow=.09 * q, lid=.28, smile=-.55 * q, look=(0, .3 * q), low=.4 * q), dict(brow=.07 * q, smile=-.4, look=(-.4 * (1 - q), 0), lid=.2), dict(brow=.06 * q, smile=-.5, look=(.4 * (1 - q), 0), lid=.34)][i], blur=0 if i == 0 else .6))
    cam = cam_((-.8 + 1.6 * k, 5.6, 26.5 - 3.0 * k), (-.1, 5.0, 0), 42, t, 1 - 2 * k)
    return scene(cam, day(), it + field(t, -10, cam=cam, focus=24), t, 24, 1.2, light=(-.3, .6, -.9))

# 33 "The official count is the major's own."
@shot(33)
def s33(t, c):
    k = t / dur(33); gl = ease(t, 1.05, 1.2) * (1 - ease(t, 1.65, 1.8)); a = Act(actor("major"), 0, 0, -8); w = math.sin(t * 17) * (gl < .5) * (t < 1.9); a.torso(0, 0, 0, (0, 0, 0), (6, 0, 0), (13 - 9 * gl, -4 + 20 * gl, 0)); a.stand(.2); P = a.sh["neck01"] + a.F @ np.array([.55, -1.75, 4.0]); n_ = nrm(a.F @ np.array([-.05, .90, .55])); upv = a.F @ np.array([0, .5, -.9])
    a.hand("L", (0, 0, 0), (1, -.8, 0), (-.7, .1, .6), (.2, -1, .2), 22, 4, (16, 10), w=P + a.F @ np.array([2.35, -2.2, -.9])).hand("R", (0, 0, 0), (1, -.5, -.2), (.45, -.35, .75), (.4, .8, -.2), (46, 52, 60, 66), 0, (30, 22), w=P + a.F @ np.array([-1.95 + .12 * w, 1.05 + .10 * w, -.6])); a.done(); r = nrm(np.cross(upv, n_)); u = nrm(upv - n_ * np.dot(upv, n_)); W_ = lambda x, y, z=.05: P + r * x + u * y + n_ * z
    tip = W_(-.55 + .10 * w, -.2 + .2 * w); pn = tube([tip, tip + nrm(a.p.P["finger2-1.R"] + [0, .3, 0] - tip) * 2.7], [.05, .13], "red", "spear", 8); T_ = []
    for g in range(4):                                            # five-bar gates, one more every glance
        x, y = -1.0 + (g % 2) * 1.35, .95 - (g // 2) * 1.0
        if g < 3 or t > 1.0:
            for i in range(4): T_.append(tube([W_(x + .20 * i, y - .3), W_(x + .20 * i + .03, y + .3)], .035, "ink", "spear", 5))
            T_.append(tube([W_(x - .14, y - .22), W_(x + .76, y + .22)], .035, "ink", "spear", 5))
    cam = cam_((-1.0 + 1.6 * k, 7.6, 17.5 - 1.8 * k), (.1, 5.3, 0), 42, t, 2 - 2 * k)
    return scene(cam, day(), [who("major", a, dict(KNOW, lid=.38 + .1 * gl, look=(1. * gl, -.7 * (1 - gl)), smile=.25 + .4 * ease(t, 1.7, 2.0)), group="w"), Obj([sheet_of(P, n_, upv, 3.7, 3.9, curl=.02)], group="w", lw=.8, shade=.3), Obj([pn] + T_, group="w", lw=.6, shade=0., shadow=False)] + field(t, -6, cam=cam, focus=17), t, 17, 1.4)

# 34 "So who won?"
@shot(34)
def s34(t, c):
    k = t / dur(34); a = Act(actor("major"), -3.6, 0, 66); f = Act(actor("farmer"), 3.8, -1.5, -58); q = ease(t, .55, .8)
    for m, s in ((a, 1), (f, -1)): m.torso(0, 0, 0, (0, 0, 0), (2, 0, 0), (0, s * (6 - 22 * q), 0)); m.stand(.3); m.hand("L", (.24, -.88, .08), (.6, -.2, -1), (0, -1, .1), (1, 0, 0), 34, 0).hand("R", (.24, -.88, .08), (.6, -.2, -1), (0, -1, .1), (1, 0, 0), 34, 0); m.done()
    e = emu_stand(.3, -5.5, 4, 0, t, 3, turn=30 * math.sin(t * 5.2) * (1 - q), tilt=10 * q, neck=TALL + 1.5 * spring(t - .2, 3, 4)); cam = cam_((0, 5.8, 30 - 6 * ease(t, 0, 1.1)), (0, 5.2, 0), 42, t, -1)
    return scene(cam, day(), [who("major", a, dict(lid=.36, look=(.8 - .3 * q, 0), knit=.4, smile=-.2)), who("farmer", f, dict(lid=.34, look=(-.8 + .3 * q, 0), knit=.4, smile=-.3)), Emu(e, 3, lid=.40, size=1.) if False else Emu(e, 3, lid=.40)] + field(t, 6, cam=cam, focus=25, wind=1.3), t, 25, 1.2)

# 35 "The army has its tally."
@shot(35)
def s35(t, c):
    k = t / dur(35); s = pop(t, .15, .5); a = Act(actor("major"), 0, 0, 4); a.torso(0, 0, 0, (0, 0, 0), (-6 * s, 0, 0), (-7 * s, 0, 0)); a.stand(.3); P = lerp((1.3, -2, 3.6), (1.5, 3.7, 3.4), s); a.hand("L", (0, 0, 0), (1, -.4, 0), (-.6, .7, 0), (.3, .1, -1), 14, 3, (6, 4), w=P + np.array([2.45, -1.5, -2.0])).fist("R", (.42, -.62, -.05), (1, 0, -.6), (-.7, -.3, .5), (.2, .9, .2)); a.done()
    cam = cam_((-.6 + .8 * k, 4.6, 22 - 2.5 * k), (.5, 5.2, 0), 42, t, -2 + 2 * k)
    return scene(cam, day(), [who("major", a, dict(KNOW, smile=.9, teeth=.85, lid=.5, look=(0, .1)), group="r"), Obj([sheet_of(P + np.array([0, .08 * math.sin(t * 5), 0]), nrm(np.array([-.1, .02, 1.])), rot(Z, -5) @ Y, 4.1, 4.2, "986", 230, curl=.12, tex=(560, 586), inkc="red_d", font=FONT)], group="r", lw=.8, shade=.4)] + field(t, -6, cam=cam, focus=20), t, 20, 1.3)

# 36 "The farmers have their ruined fields."
@shot(36)
def s36(t, c):
    k = t / dur(36); a = Act(actor("farmer"), -1.6, 0, 20); a.sink(1.); dr = ease(t, .5, 1.2); a.torso(0, 0, -.3, (0, 0, 0), (16 + 6 * dr, 0, 0), (16 - 6 * dr, -6, 0)); a.foot("L").foot("R"); a.hand("L", (.10, -.70, .52), (1, -.3, 0), (-.2, -.4, 1), (.1, 1, .2), 24, 4).hand("R", (.05, -.38, .74), (1, -.6, 0), (.1, .0, 1), (.2, -1, .1), 34 - 10 * dr, 5, (24, 16)); a.done(); h = a.p.P["wrist.R"] + a.p.Rg["wrist.R"] @ np.array([0, 0, 0]); hd = a.F @ np.array([.0, .1, 1.]); H0 = h + hd * 1.3 + [0, .35, 0]; S_ = stalk(H0 + [-.2, -.5, .1], H0 + a.F @ np.array([-.9, 2.0 - 1.4 * dr, .8 + .8 * dr]), bend=2.4 * dr)
    f = Act(actor("farmer2"), 5.0, -9, -30); f.torso(0, .1, 0, (0, 0, 0), (6, 0, 0), (22, 0, 0)); f.stand(.3); f.hand("L", (.22, -.9, .06), (.6, -.2, -1), (0, -1, .1), (1, 0, 0), 30, 0).hand("R", (.22, -.9, .06), (.6, -.2, -1), (0, -1, .1), (1, 0, 0), 30, 0); f.done()
    cam = cam_((1.6 - 1.4 * k, 1.8 + 1.8 * k, 24 + 5 * k), (-.2, .2, 0), 42, t, -1)
    return scene(cam, dayfarm(DIRT, 16, -84, "f36"), [who("farmer", a, dict(WOE, look=(-.2, -.6 + .3 * dr), lid=.38, tear=1., st=t), group="k"), Obj(S_, group="k", lw=.7, shade=0.), who("farmer2", f, dict(WOE), blur=.8)] + field(t, 12, -60, cam=cam, focus=25, step=3.6, stubble=True), t, 25, 1.1, light=(-.4, .6, -.8), post=lambda im, cam: dust(im, cam, [(-12 + 24 * ((t * .4 + j * .31) % 1), -3 - 7 * j, ((t * .4 + j * .31) % 1) * .85, j) for j in range(4)], "#e0b08a"))
from shots1 import stalk

# 37 "The emus have the wheat."
@shot(37)
def s37(t, c):
    k = t / dur(37); ch = math.sin(t * 13); mu = .5 + .5 * ch; tr = ease(t, 1.5, 1.9); G_ = (1.0, .86, .80); e = emu_stand(-2.2, 0, 60 - 8 * tr, 0, t, 4, turn=-8 * tr, head=3 * mu - 3 * tr, beak=.10 + .30 * mu, tilt=-7 * tr); R = e.Rg["head"]; hb = e.at("head", (0, 16.52, 4.12)); bk = e.at("head", (0, 15.48, 5.75)); side = R @ np.array([1., 0, 0]); fw = R @ np.array([0, 0, 1.])
    st_ = stalk(bk + side * .05 - fw * .05, bk + side * 2.7 + [0, .9 + .30 * ch, 0], bend=1.0); it = [Emu(e, 4, lid=.44 + .52 * (abs(t - 2.45) < .06 or abs(t - .7) < .05), look=(.2, .05), group="e", grade=G_, lw=1.05), Obj(hat(None, "slouch", at=hb + R @ np.array([0, -.12, -.12]), R=R @ euler(5, 8, -9), k=.92), group="e", grade=G_, shadow=False), Obj(st_, group="e", grade=G_, lw=.7, shade=0., shadow=False)]
    for i, (x, z, yw) in enumerate(((6.8, -9, -60), (-8.6, -13, 70), (3.4, -22, 40), (-3.4, -30, -80), (10, -34, -40))): s = math.sin(t * 1.5 + i * 1.9); it.append(Emu(emu_walk(1.6 * t, x, z, yw, t, i, down=float(np.clip(.5 + s, 0, 1)), beak=.3), i, n=110 if z > -15 else 60, grade=G_, blur=.4 if z > -20 else .9))
    cam = cam_((1.2 - 1.0 * k, 5.6 + .8 * k, 20 + 7 * ease(t, 1.0, dur(37))), (.1, 6.0 - 1.0 * k, 0), 42, t, -1.5 + 1.5 * k)
    return scene(cam, eve(), it + field(t, 9, cam=cam, focus=21, hcol="#f0a050", grade=(1.0, .84, .74), wind=1.2), t, 21, 1.2)
