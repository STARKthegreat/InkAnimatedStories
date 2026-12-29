"""Shots 1 to 12: the birds, the farmers, the army."""
from stagecraft import *

# 1 "Australian soldiers set up machine guns in a wheat field."
@shot(1)
def s1(t, c):
    k = t / dur(1); at, aim = (1.4, 2.7, 3.), nrm(np.array([-.50, .0, .86])); d = ease(t, .5, 1.12); kick = spring(t - 1.12, 3.2, 7.); w = gun_at(at, aim, (0, 0, .2)); lift = (1 - d)
    g = at_gun("gunner", at, aim, bend=12 + 5 * kick, head=(-6 + 10 * d - 14 * ease(t, 1.9, 2.4), 18 * ease(t, 1.9, 2.4), 0))
    s = Act(actor("sergeant"), -4.6, -.6, 58); s.torso(0, .4, .2, (0, 0, 0), (10 + 12 * d - 12 * ease(t, 1.5, 2.1), 0, 0), (8 * d - 14 * ease(t, 1.6, 2.2), -34 * ease(t, 1.6, 2.2), 0)); s.stand(.5, .8); P = w + np.array([0, .85 + 4.0 * lift + .12 * kick, 0]); off = ease(t, 1.35, 1.9); rest = s.shoulder("L") + s.L2W("L", (.3, -.80, .25)) * s.La
    for S, q in (("L", (1.75, .0, .5)), ("R", (-1.75, .0, -.3))): s.hand(S, (0, 0, 0), (.8, -.5, -.3), (.1, .0, 1), (.2, 1, .1), 16, 8, w=lerp(P + s.F @ np.array([q[0], -.1, -1.0]), s.shoulder(S) + s.L2W(S, (.25, -.82, .25)) * s.La, off))
    s.done(); drum = lewis(at, aim)[3] if False else None
    m = Act(actor("major"), 3.6 - .6, -9, -12); m.torso(0, 0, 0, (0, 0, 0), (-4, 0, 0), (-4, -10 + 24 * ease(t, 1.4, 2.6), 0)); m.stand(.5); p = pop(t, 1.9, 2.5); m.fist("R", (.35, -.62, .35), (1, -.2, -.6), (-.6, -.2, .8), (.3, 1, .2)); m.hand("L", lerp((.35, -.75, .2), (.30, .22, .92), p), (.6, -.6, -.3), lerp((0, -1, .3), (.1, .1, 1), p), lerp((1, 0, .2), (.2, 1, 0), p), (6, 66, 70, 74), 0, (40, 28)); m.done()
    from props import lewis as L_; gun = L_(at, aim); dr = gun[3]; dr.V = dr.V + np.array([0, 4.0 * lift + .10 * kick, 0]); f = nrm(aim * [1, 0, 1]); b = np.asarray(at) + f * 5.6
    cam = cam_((-1.6 + 1.6 * k, 3.4 + 1.2 * k, 31 - 3 * k), (-.8, 2.6, 0), 45, t, -2 + 2 * k); it = [who("gunner", g, dict(look=(-.2, -.5), brow=.03, lid=.2, open=.12 * kick), group="n"), who("sergeant", s, dict(knit=.6, smile=-.3, look=(.2, -.6 + .6 * off), puff=.5 * (1 - d)), group="n"), Obj(gun, group="n", sdir=np.array([-.5, 1, .6])), who("major", m, dict(knit=.4, lid=.3, look=(-.3, 0), smile=.2)), Obj(crate((b[0], at[1] - 5.65, b[2]), -20)), Obj(crate((b[0], at[1] - 8.35, b[2]), -33)), Obj(crate((b[0], at[1] - 11.03, b[2]), -14))]
    return scene(cam, day(), it + field(t, 10, cam=cam, focus=26, tall=clearing((0, 6, 11, 11, .62))), t, 26)

# 2 "The enemy is birds."
@shot(2)
def s2(t, c):
    up = pop(t, .35, .85); lk = ease(t, 1.05, 1.25); y = -9.5 * (1 - up)
    e = EmuPose((-1.3, y, 0), 44 - 12 * lk, 0, None, TALL + np.array([-4, 6, 0, 0]) * (1 - up) + 2 * spring(t - .85, 3, 5), 2 + 4 * lk, 6 - 10 * lk, 0, 0, 0, -7 * lk)
    cam = cam_((1.5, 6.6, 16.5 - 2.6 * ease(t, .9, dur(2))), (.6, 5.6 + .5 * lk, 0), 40, t)
    return scene(cam, day(), [Emu(e, lid=.10 + .34 * ease(t, 1.2, 1.4) + .5 * (abs(t - 1.62) < .05), look=(.3 * (1 - lk), 0), lw=1.05, n=190)] + field(t, 7.5, cam=cam, focus=16, wind=1.3), t, 16, 1.2)

# 3 "It's 1932. The Great Depression has crushed wheat prices,"
@shot(3)
def s3(t, c):
    k = t / dur(3); pour = ease(t, 1.0, 1.4); a = Act(actor("farmer"), 0, 0, 10); a.torso(0, .2, 0, (0, 0, 0), (10 + 3 * k, 0, 0), (9 - 5 * ease(t, 2.6, 3.2), -8, 4)); a.stand(.4); h = np.array([-.2, 1.9, 4.6]); tilt = 34 * pour
    for S, s in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.8, -.2), (-.55 - .1 * pour, -.05 - .35 * pour, .8), (.35, -1, .1), 28 - 8 * pour, 6, (14, 8), w=h + np.array([s * 1.55, -.15 - .3 * pour * (s > 0), -1.5]))
    a.done(); r = np.random.default_rng(2); G = []
    for i in range(170):                                          # a handful of grain, then most of it runs out between his fingers
        q = r.normal(0, 1, 3) * [.62, .16, .50]; go = .85 + 2.7 * r.random() ** .8; P0 = h + q + [0, .28 - .28 * np.hypot(q[0], q[2]) - .15 * pour, 0]
        if t > go: u = t - go; P0 = h + np.array([.35 * q[0] + .25, -.35, .35 * q[2] + .2]) + np.array([.4 * q[0], -1. - 26 * u, .5 * q[2]]) * u
        if P0[1] > -7: R = rot(nrm(q + [0, .1, 0]), 80 * i + 500 * max(0, t - go)); G.append(moved([lathe([(0, -.17), (.085, -.10), (.10, 0), (.08, .10), (0, .16)], "gold" if i % 3 else "straw", n=9)], P0, R, 1.15)[0])
    cam = cam_((.6 - 1.2 * k, 5.6 - .3 * k, 23.5 - 3 * k), (0, 4.6, 1), 42, t, 1.5 - 2 * k); e = dict(WOE, look=(-.1, -.75 + .75 * ease(t, 2.6, 3.0)), open=.0)
    return scene(cam, dirt(), [who("farmer", a, e, group="h"), Obj(G, lw=.5, shade=0., shadow=False, group="h"), Obj(sack((5.6, GROUND, -3), 14)), Obj(sack((8.2, GROUND, -5.5), -20)), Obj(fence(-32, 30, -15, broken=(6,)), blur=.8)], t, 22, 1.1, light=(-.4, .7, -.7))

# 4 "and farmers across Western Australia are struggling."
@shot(4)
def s4(t, c):
    k = ease(t, 0, dur(4)); _, P = map_sheet(); a, b = P([(133.5, -26), (120.2, -30.5)]); z = lerp(a, b, ease(t, .25, 1.7)); im, M = map_view(z[0], z[1], 2500 - 1250 * ease(t, .1, 1.9) - 60 * t, -3 + 5 * k); W_ = lambda q: (M @ np.r_[P([q])[0], 1.])
    def post(im_, cam):
        s = M[0, 0]; im_ = stamp(im_, "WESTERN\nAUSTRALIA", W_((121.8, -23.6)), 118 * s, turn=-3 + 5 * k, k=pop(t, .55, .85)) if t > .55 else im_
        r = np.random.default_rng(4); L = np.zeros((H, W, 3), np.float32)
        for i in range(15):                                       # little farms across the wheat belt; one after another they go dark
            q = W_((117.2 + 1.5 * r.normal() + i % 3 * .9, -30.7 + 1.15 * r.normal())); u = pop(t, .8 + i * .045, 1.0 + i * .045); off = t > 1.75 + .06 * i; w = 30 * s * u
            if u <= 0: continue
            for poly, col in ((np.array([(-1.1, 1), (1.1, 1), (1.1, -.15), (-1.1, -.15)]), "#f7ead0" if not off else "#6d5a55"), (np.array([(-1.5, -.1), (0, -1.35), (1.5, -.1)]), "#b8432f" if not off else "#46363a"), (np.array([(-.3, 1), (.3, 1), (.3, .2), (-.3, .2)]), "#5a2a22")):
                Q = np.round((q + poly * w) * 16).astype(np.int32); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [Q], 255, cv2.LINE_AA, 4); m = m[..., None] / 255.; im_ = im_ * (1 - m) + np.array(bgr(col), np.float32) / 255 * m; e = np.zeros((H, W), np.uint8); cv2.polylines(e, [Q], True, 255, max(2, int(6 * s)), cv2.LINE_AA, 4); e = e[..., None] / 255.; im_ = im_ * (1 - e) + np.array((14, 11, 18), np.float32) / 255 * e
        return im_
    return dict(cam=Cam((0, 0, 30), (0, 0, 0), 40), bg=lambda cam: im, items=[], post=post)

# 5 "Many of them are war veterans,"
@shot(5)
def s5(t, c):
    k = t / dur(5); s = pop(t, .55, 1.0); a = Act(actor("farmer"), 0, 0, -14); a.torso(0, 0, 0, (0, 0, 0), (4 - 8 * s, 0, 0), (6 - 9 * s, 4, 0)); a.stand(.2)
    hd = a.sh["head"] + a.F @ np.array([-1.35, 1.35, 1.0]); a.hand("L", (.22, -.90, .02), (.6, -.2, -1), (0, -1, .1), (1, 0, 0), 30, 0).hand("R", (0, 0, 0), (1, -.15, .1), lerp((0, -1, .2), (-.85, .55, .1), s), lerp((1, 0, 0), (.4, .5, .75), s), 6, 0, (10, 4), w=lerp(a.shoulder("R") + a.L2W("R", (.25, -.88, .1)) * a.La, a.sh["head"] + a.F @ np.array([-2.55, .55, 1.15]), s)); a.done(); p = a.p; ms = []
    ch = "spine01"
    f = a.F; o = p.P[ch]; base = (a.shoulder("L") + a.shoulder("R")) / 2
    for i, (x, col, rb) in enumerate(((.55, "brass", "red"), (1.05, "gunmetal", "blue"), (1.55, "brass", "red"))):
        c0 = base + f @ np.array([x, -1.75, 0]); c0 = c0 + f @ np.array([0, 0, 2.02 - .14 * i]); sw = .06 * math.sin(t * 5 + i); ms += [box((.38, .62, .08), rb, c0 + [0, .45, 0], f), tube([c0 + f @ np.array([sw, -.12, .02]), c0 + f @ np.array([sw, -.12, .14])], .27, col, "ring", 18)]
    cam = cam_((1.4 - 2.2 * k, 6.4, 18.5 - 2.6 * k), (0, 6.0, 0), 42, t, -1.5)
    return scene(cam, dirt(), [who("farmer", a, dict(lid=.22, brow=.02 + .03 * s, smile=-.15, look=(.1, .1)), group="v"), Obj(ms, group="v", lw=.8, shade=0.)], t, 17, 1.3)

# 6 "settled on marginal land by the government."
@shot(6)
def s6(t, c):
    k = t / dur(6); a = Act(actor("farmer"), -2.0, 3, 66); w = math.sin(2 * math.pi * (t / 1.15)); dig = .5 + .5 * w; a.torso(0, .8 + .5 * (1 - dig), .3, (4, 0, 0), (18 + 22 * (1 - dig), 10, 0), (4, 0, 0)); a.stand(.7, 1.1); hs = a.sh["neck01"]; top = lerp(hs + a.F @ np.array([.3, -5.2, 5.0]), hs + a.F @ np.array([.5, 2.4, 2.6]), dig); d = nrm(lerp(a.F @ np.array([0, -.75, .66]), a.F @ np.array([.1, .75, -.1]), dig))
    a.grip("L", top - d * .9, d, (1, .1, 0), (.8, -.6, -.2), flip=1, world=True); a.grip("R", top - d * 3.1, d, (1, .1, 0), (.5, -1, -.5), flip=-1, world=True); a.done(); u = nrm(np.cross(d, X)); hoe = tube([top - d * 4.6, top + d * 4.4], .17, "wood", "spear", 10); tip = top + d * 4.3; pk = tube([tip + u * 2.0 - d * .55, tip + u * .9, tip, tip - u * .9, tip - u * 2.0 - d * .55], [.05, .2, .28, .2, .05], "gunmetal", "blade", 10)
    cam = cam_((-3.4 + 5 * k, 7 + 3.5 * k, 33 + 7 * k), (4.6, -.2, -8), 42, t, 1); P = [(1.2 + .5 * i, 1.6, (t / 1.15 - .25 + i * 0) % 1.0 * 1.15 - .1, i + int(t / 1.15 - .25) * 7) for i in range(2)]
    return scene(cam, dirt(), [who("farmer", a, group="d"), Obj([hoe, pk], group="d"), Obj(fence(-32, 34, -13, broken=(4, 7)), blur=.6), Obj(windmill(-31, -48, t), blur=1.2, lw=.8)], t, 34, .9, light=(-.5, .55, -.75), post=lambda im, cam: dust(im, cam, [(x - 1.5, z - 3, a_, s_) for x, z, a_, s_ in P], "#d9a27a"))

# 7 "Now thousands of emus"
def horde(t, n, x0, x1, z0, z1, v=9., seed=1, down=0., yaw=0., spread=16):
    r = np.random.default_rng(seed); o = []
    for i in range(n): x, z = r.uniform(x0, x1), z0 + (z1 - z0) * (i + r.random() * .7) / n; o.append((x, z, yaw + r.uniform(-spread, spread), v * r.uniform(.85, 1.15), i, r.uniform(.90, 1.10)))
    return o
@shot(7)
def s7(t, c):
    k = t / dur(7); it = []
    for x, z, yw, v, i, sz in [(-3.9, -1.5, 8, 7.6, 1, 1.06), (3.8, -6, -9, 8.6, 2, 1.), (.2, -13, 2, 9., 3, 1.05)] + horde(t, 13, -19, 19, -24, -92, 9.5, 5): it.append(Emu(emu_walk(v * t, x, z, yw, t, i, size=sz, turn=8 * math.sin(t * 1.4 + i)), i, lid=.30 + .1 * (i % 3), n=170 if z > -20 else 60, blur=0 if z > -22 else .7, wind=.2, lw=1. if z > -20 else .8))
    cam = cam_((0, -1.0 + 2.6 * k, 38), (0, 2.6 + .5 * k, -10), 44, t, 2 - 3 * k, .6)
    return scene(cam, hot(), it + field(t, -30, cam=cam, focus=28, hcol="#f0b860"), t, 26, .9, light=(.2, .42, 1.), shadow=dict(dark=.5, col="#4a2030"), post=lambda im, cam: dust(im, cam, [(x + .6 * j, z + 7.6 * (t - (t * 2 + j * .5) % 1 / 2), ((t * 2 + j * .5) % 1) * .6, int(t * 2 + j * .5) + 9 * j) for j, (x, z) in enumerate([(-3.9, -1.5), (3.8, -5), (0, -12), (-9, -22), (9, -24)])], "#f2c890"))

# 8 "are destroying their crops."
def stalk(a, b, n=1, bend=1.2, seed=0):
    """A pulled wheat stalk from a to b with its ear at b."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = nrm(b - a); s = nrm(np.cross(d, Z) + [1e-3, 0, 0]); o = [tube(catmull([a, lerp(a, b, .5) + s * bend * .3, b], 6), .085, "straw", "spear", 7)]; r = np.random.default_rng(seed); u = nrm(b - lerp(a, b, .8))
    for i in range(6):
        for q in (-1, 1): c0 = b + u * (.34 * i) + s * q * .17; o.append(moved([lathe([(0, -.24), (.13, -.12), (.15, 0), (.10, .16), (0, .27)], "gold" if (i + q) % 2 else "straw", n=9)], c0, np.stack([np.cross(u, s), nrm(u + s * q * .3), s], 1))[0])
    o.append(moved([lathe([(0, -.24), (.13, -.12), (.15, 0), (.10, .16), (0, .3)], "gold", n=9)], b + u * 2.1, np.stack([np.cross(u, s), u, s], 1))[0]); return o
@shot(8)
def s8(t, c):
    k = t / dur(8); d = 1 - pop(t, .42, .72); ch = max(0, math.sin((t - .8) * 17)) * (t > .8); e = emu_stand(-3.4, 0, 62, .62 * d, t, 1, turn=-16 * (1 - d), head=-6 * (1 - d) + 3 * ch, beak=.25 + .75 * ch if t > .72 else .5 * d, tilt=9 * ease(t, 1.0, 1.3)); m = e.at("head", (0, 15.62, 5.9)); dr = e.Rg["head"] @ np.array([1., .10, .1]); ms = []
    for i, (a, b) in enumerate(((2.8, 2.0), (2.2, 2.8), (3.1, 2.3))): q = nrm(np.array([1., .16 * (i - 1) - .1, .30])); m2 = m + np.array([0, .22 + .10 * (i - 1), .35]); ms += stalk(m2 - q * a * .22 - [0, .5, 0], m2 + q * b * .85 + [0, .25 * ch * (i - 1) - .5, 0], seed=i, bend=(-1) ** i)
    r = np.random.default_rng(5); B = []
    for i in range(26):
        u = t - .55 - .02 * i
        if 0 < u < .9: B += [moved([lathe([(0, -.17), (.09, 0), (0, .17)], "gold", n=8)], m + np.array([r.uniform(-7, 8), r.uniform(2, 9), r.uniform(-3, 7)]) * u + [0, -17 * u * u, 0], rot(nrm(r.normal(0, 1, 3)), 700 * u + 50 * i), 1.3)[0]]
        else: r.uniform(-7, 8), r.uniform(2, 9), r.uniform(-3, 7), r.normal(0, 1, 3)
    cam = cam_((2.4 + 1.6 * d, 6.4 - .4 * k, 17.5 - 1.5 * k + 2.5 * d), (.9 + 1.9 * d, 4.6 + 1.2 * (1 - d), 0), 42, t, -2, .5)
    return scene(cam, day(), [Emu(e, 1, lid=.42 - .2 * (t < .5), look=(.1, .1), lw=1.05, group="e"), Obj(ms, lw=.7, shade=0., shadow=False, group="e")] + ([Obj(B, lw=.45, shade=0., shadow=False, z=14.)] if B else []) + field(t, 5.0, cam=cam, focus=17, tall=clearing((3, 1, 5, 5, .5)), wind=1.2), t, 17, 1.2)

# 9 "The farmers ask for help,"
@shot(9)
def s9(t, c):
    k = t / dur(9); p = pop(t, .30, .55); sh = math.sin(t * 15) * p; a = Act(actor("farmer"), -.5, 0, 6); a.torso(0, 0, .3 * p, (0, 0, 0), (6 + 8 * p, -10 + 14 * p, 0), (2 + 3 * sh * .5, 4, 3 * sh * .4)); a.stand(.5, .6)
    a.fist("R", lerp((.35, -.6, .4), (.12, .36 + .07 * sh, .62), p), (1, -.7, 0), *swing((0, -.2, 1), (1, .2, 0), (.05, 1, .1), (.35, 0, 1), p)).hand("L", (.42, -.45, .55), (1, -.5, -.3), (.3, .2, 1), (0, -1, .2), 22, 8); a.done()
    b = Act(actor("farmer2"), 5.6, -5.5, -22); b.torso(0, 0, 0, (0, 0, 0), (8, 0, 0), (0, 6, 4 * math.sin(t * 6))); b.stand(.4); q = math.sin(t * 9 + 1); b.hand("L", (.35, .50 + .08 * q, .35), (1, -.2, 0), (.2, 1, .1), (0, .1, -1), 14, 10).hand("R", (.35, .42 - .08 * q, .4), (1, -.2, 0), (.2, 1, .1), (0, .1, -1), 14, 10); b.done(); y = .5 + .5 * math.sin(t * 11 + .5)
    z_ = ease(t, .45, 1.05); hd = a.p.P["head"]; cam = cam_(lerp((.4, 6.6, 20.5), hd + [.2, .3, 10.6 - 1.2 * k], z_), lerp((-.5, 6.3, 0), hd + [-.5, .1, 0], z_), 42, t, -2 - 2 * z_, .7)     # push in on the anger
    return scene(cam, dirt(), [who("farmer", a, dict(RAGE, open=.30 + .45 * y * p, look=(0, 0), sweat=.5, st=t)), who("farmer2", b, dict(knit=-.8, brow=.08, open=.2 + .4 * (1 - y), smile=-.4, look=(-.3, 0)), blur=.7)], t, 16, 1.4)

# 10 "so the government sends an army."
@shot(10)
def s10(t, c):
    k = t / dur(10); a = Act(actor("farmer"), 2.5, 8.0, -24); a.torso(0, 0, 0, (0, 0, 0), (-5, 0, 0), (-3, 12 + 5 * math.sin(t * 1.4), 3)); a.stand(.2); ch = (a.shoulder("L") + a.shoulder("R")) / 2
    for S, q in (("L", 1), ("R", -1)): a.fist(S, (0, 0, 0), (1, -.5, -.3), (-.55, .75, .25), (.15, .1, 1), w=ch + a.F @ np.array([q * 1.35, -2.35 + .06 * math.sin(t * 6), 2.0]))
    a.done(); it = [who("farmer", a, dict(KNOW, look=(-.35 + .3 * math.sin(t * 1.4), 0), lid=.40 + .6 * (abs(t - 1.2) < .05)))]
    for n, x, z, ph in (("major", -3.6, -21, 0), ("gunner", -7.4, -28, .02), ("sergeant", -.6, -30, .5)): w = walk(actor(n), 11.5 * t, x, z, 9, cadence=ph, heavy=1.2, head=(-4, 0, 0)); w.done(); it.append(who(n, w, dict(knit=.5, lid=.3, smile=-.2), blur=.5))
    z_ = ease(t, .55, 1.25); hd = a.p.P["head"]; cam = cam_(lerp((.2, 5.2, 27.5), hd + [-1.6, .2, 11.2 - 1.0 * k], z_), lerp((-.1, 5.0, 0), hd + [-1.0, -.1, 0], z_), 42, t, 1.5 + 1.5 * z_)     # push in on the smugness
    return scene(cam, dayfarm(), it + field(t, -44, cam=cam, focus=24), t, 24, 1.1, light=(-.3, .6, -.9), post=lambda im, cam: dust(im, cam, [(-3.6 + j * 3 - 3, -21 + 11.5 * (t - ((t * 1.6 + j * .3) % 1) * .6), ((t * 1.6 + j * .3) % 1) * .7, j + int(t * 1.6 + j * .3) * 5) for j in range(3)], "#e8c08a"))

# 11 "Its orders are simple: help the farmers."
@shot(11)
def s11(t, c):
    k = t / dur(11); s = pop(t, .15, .5) * (1 - ease(t, 1.35, 1.7)); a = Act(actor("major"), 0, 0, 12); a.torso(0, 0, 0, (0, 0, 0), (-5, 0, 0), (-5 + 2 * math.sin(t * 2), -8, 0)); a.stand(.35); g = pop(t, 1.6, 2.0)
    a.hand("R", (0, 0, 0), (1, -.1, .2), lerp((0, -1, .2), (-.80, .58, .15), s), lerp((1, 0, 0), (.45, .45, .77), s), 5, 0, (8, 3), w=lerp(lerp(a.shoulder("R") + a.L2W("R", (.28, -.80, .25)) * a.La, a.shoulder("R") + a.L2W("R", (.22, .05, .80)) * a.La, g), a.sh["head"] + a.F @ np.array([-2.75, .75, 1.25]), s)) if g < .02 else a.hand("R", lerp((.28, -.80, .25), (.30, .02 + .04 * math.sin(t * 7), .74), g), (1, -.7, -.2), *swing((0, -1, .2), (1, 0, 0), (-.05, 1, .12), (.25, 0, 1), g), (4, 66, 70, 74), 0, (38, 26))
    a.fist("L", (.42, -.62, -.05), (1, 0, -.6), (-.7, -.3, .5), (.2, .9, .2)); a.done()
    cam = cam_((-.8 + 1.0 * k, 5.4, 22 - 3.0 * k), (-.5, 5.7, 0), 42, t, 1.5 - 2 * k)
    return scene(cam, day(), [who("major", a, dict(KNOW, open=.35 * max(0, math.sin((t - 1.6) * 9)) * (1.5 < t < 2.9), look=(.1, .05), smile=.55, teeth=.5 * (t > 1.6)))] + field(t, -5, cam=cam, focus=16), t, 16, 1.4)

# 12 "Nobody has planned for birds."
@shot(12)
def s12(t, c):
    k = t / dur(12); lean = ease(t, .9, 1.5); a = Act(actor("major"), -4.0, 0, 88); a.torso(0, 0, .5 * lean, (0, 0, 0), (4 + 9 * lean, 0, 0), (-2 - 4 * lean, 6, 0)); a.stand(.2, .4); a.hand("R", (.25, -.85, .1), (.6, -.2, -1), (0, -1, .1), (1, 0, 0), 40, 0).hand("L", (.22, -.86, .1), (.6, -.2, -1), (0, -1, .1), (1, 0, 0), 40, 0); a.done()
    e = emu_stand(7.7, 0, -91, 0, t, 2, turn=7, head=-3 + 5 * lean, tilt=-20 * ease(t, 1.25, 1.55), neck=TALL + np.array([10, -4, -4, -2]) * lean); bl = abs(t - .8) < .05 or abs(t - 1.9) < .05
    cam = cam_((.4, 6.3, 30 - 4 * k), (.4, 4.9, 0), 38, t, 0, .25)
    return scene(cam, day(), [who("major", a, dict(lid=.26 - .16 * lean, arch=(0, .9 * lean), brow=.04 * lean, look=(.5, 0), smile=-.25)), Emu(e, 2, lid=.96 if bl else .40, look=(.4, 0), lw=1.05)] + field(t, 7, cam=cam, focus=22), t, 22, 1.3)
