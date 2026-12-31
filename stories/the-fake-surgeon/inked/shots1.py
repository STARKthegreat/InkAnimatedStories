"""Shots 1 to 16."""
from stagecraft import *

@shot(1)
def s1(t, c):
    """We are on the table. The blade cuts past our eyes and the camera chases it up to him."""
    T = dur(1); u = ease(t, 0, .75); a = Act(actor("demara_mask"), 0, -2.0, 6 * math.sin(t * 2.2)); a.torso(.5 * math.sin(t * 2.4), .3 * (1 - u), 1.6 - .9 * u, (6 - 3 * u, 0, 0), (32 - 16 * u + 2 * math.sin(t * 5), -14 + 18 * u, -5 + 7 * u), (14 - 4 * u, 10 - 12 * u, 6 * math.sin(t * 2.6))); a.stand()
    h = a.p.root + V3(0, 9.5, 2.8); P = V3(*path(t, (0, -.9, 2.4, 6.0), (.22, .5, 3.6, 5.8), (.55, 2.3, 4.9, 3.6), (1.1, 2.5, 5.6, 2.2), (T, 2.2, 5.2, 2.6))) * [-1, 1, 1]; f = nrm(V3(*path(t, (0, .95, .15, .35), (.22, .8, .45, .3), (.55, .25, 1, .15), (1.1, -.05, 1, .30), (T, .30, .95, .30)))); up = V3(-.2, .3, 1)
    held(a, "R", P - f * .9, f, V3(-.7, 0, .7)); a.hand("L", (.34, -.62, .62), (.9, -.4, -.8), (-.3, .5, 1), (.2, 1, -.1), (16, 22, 28, 34), 9, (12, 6)); a.done(); h = a.p.P["head"]
    pos = V3(*path(t, (0, 4.6, -.6, 12.6), (.35, 2.0, .6, 11.6), (.85, 1.9, 1.4, 11.4), (T, 3.6, 2.4, 10.6))); look = V3(*path(t, (0, -.4, 4.2, 2.), (.35, .3, 6.2, .5), (.85, -.7, h[1] + .3, h[2]), (T, -.9, h[1] + .6, h[2]))); roll = float(path(t, (0, -24.), (.45, -8.), (1.0, 7.), (T, 10.))[0]); cam = cam_(pos, look, 62 - 6 * u, t, roll, .5)
    ex = blink(dict(CALM, knit=.35, look=(.35 * math.sin(t * 3 + 2), -.25)), t, 1.36); g = max(math.exp(-((t - .10) / .07) ** 2), .9 * math.exp(-((t - 1.02) / .10) ** 2)); v = max(0., 1 - t / .24)
    return scene(cam, sickbay(), [Who("demara_mask", a, ex, t, extra=scalpel(P, f, up)), lamp(t + .55, (1.2, 15.7, -5.6), 2.2, 3.0)], t, focus=11, post=lambda im, cam: smear(glint(im, cam, tip(P, f, up), g, 1.25), 46 * v, -26 * v))

@shot(2)
def s2(t, c):
    """Down over the blade to the man on the table, who trusts it completely."""
    T = dur(2); top = G + 9.2; b = math.sin(t * 5); a = supine("hurt1", 7.4, top, 4., 90, t, 2 * b, (10 + 2 * b, 6 * math.sin(t * 2.6), 5), (.2, 0.)); a.hand("L", (-.02, .22, .74), (1, -.1, .1), (-1, -.12, .25), (0, 1, .1), (16, 20, 24, 28), 5, (12, 6)); a.hand("R", (-.02, .22, .74), (1, -.1, .1), (-1, -.12, .25), (0, 1, .1), (16, 20, 24, 28), 5, (12, 6)); a.done(); h = a.p.P["head"]
    P = h + V3(*path(t, (0, 6.5, 9.0, 6.5), (.35, 4.6, 6.0, 4.4), (T, 3.6, 4.9, 4.3))); f = nrm(V3(-.50, -.55, -.62 + .16 * math.sin(t * 4))); d = Act(actor("demara_mask"), 8.5, 15, 180); up = V3(.3, 1, 0)
    pos = h + V3(*path(t, (0, 15.5, 16., 7.), (.45, 12., 10.5, 1.5), (T, 9.6, 8.4, -2.2))); cam = cam_(pos, h + V3(-.2, .6, .0), 44 - 5 * ease(t, 0, T), t, float(path(t, (0, 22.), (.5, 5.), (T, -7.))[0]), .45); tp = tip(P, f, up) - h
    ex = blink(dict(JOY, smile=.75, teeth=.5, open=.12, brow=.05, knit=-.45, look=(.35 * math.sin(t * 3), .5)), t, .62); v = max(0., 1 - t / .16)
    return scene(cam, sickbay(), [Obj(optable(0, 4.) + [box((-6.6, top, 4), (4.6, 1.0, 5.2), "sheet", taper=.82)], group="t"), Who("hurt1", a, ex, t, group="t"), Obj(scalpel(P, f, up))], t, focus=13, post=lambda im, cam: smear(glint(im, cam, tip(P, f, up), math.exp(-((t - .95) / .09) ** 2)), 10 * v, 60 * v))

@shot(3)
def s3(t, c):
    """Clash. He spins round to us and drags the mask down: nobody else can see this face."""
    T = dur(3); w = ease(t, .02, .26); tug = ease(t, .30, .50); pan = ease(t, .40, .56); tr = pan * math.sin(t * 58); a = Act(actor("demara_chin"), 0, 0, -78 * (1 - w)); a.torso(.10 * tr, .4 * pan, .8 * pan, (0, 0, 0), (6 + 8 * pan, 10 * math.sin(math.pi * w) , 1.4 * tr), (-6 * pan, -22 * (1 - w), 5 * math.sin(t * 2.4) + 1.5 * tr)); a.stand(); a.done(); hs = prep("demara")["hs"]; m0, m1 = a.p.at("head", V3(-.52, -.20, 1.28) * hs), a.p.at("head", V3(-.50, -1.06, 1.18) * hs); m = lerp(m0, m1, tug) + V3(0, -.3 * ease(t, .5, .9), .3)
    a.hand("R", (0, 0, 0), (1, -.7, -.4), (.10, .95, -.10), (0, .0, 1), (58, 62, 66, 70), 2, (40, 26), w=m + V3(-.25, -1.9, .55)); a.hand("L", (.34 + .02 * tr, -.05 + .02 * tr, .52), (1, -.8, -.3), (-.1, 1, .1), (-.2, -.1, 1), (6, 8, 12, 18), 14, (6, 2)); a.done(); h = a.p.P["head"]
    d = float(path(t, (0, 25.), (.26, 19.), (.55, 13.6), (T, 11.6))[0]); sd = float(path(t, (0, -9.), (.30, 0.), (T, 3.6))[0]); cam = cam_(h + V3(sd, .7, d), h + V3(0, -.15, 0), 36, t, float(path(t, (0, -12.), (.32, 5.), (T, -5.))[0]), .6)
    ex = blink(mix(dict(CALM, look=(-.4, 0)), dict(PANIC, look=(.12 * math.sin(t * 31), .08 * math.sin(t * 23))), pan), t, .36, 1.16); v = max(0., 1 - abs(t - .13) / .13)
    return scene(cam, sickbay(), [Who("demara_chin", a, ex, t, mask=tug, slip=.12 * pan + .008 * tr), lamp(t + 2., (3.4, 15.7, -5.), 3.6, 2.)], t, focus=15, post=lambda im, cam: smear(im, 70 * v))

@shot(4)
def s4(t, c):
    """The mask snaps up. Calm. Then the shock lands and the camera lands on his eyes."""
    T = dur(4); hit = 6.26 - start(4); z = Zoom(t - hit); up = ease(t, .02, .14); k = z.k; b = 1 - k; n = .06 * spring(t - .14, 3., 5.); a = Act(actor("demara_mask"), 0, 0, 8 * b * math.sin(t * 1.6)); a.torso(.18 * math.sin(t * 2.8) * b, .5 * n, 0, (0, 0, 0), (2 + 1.4 * math.sin(t * 5), 7 * math.sin(t * 2.1) * b, 2 * math.sin(t * 2.4) * b), (3 * math.sin(t * 3) - 6 * k + 30 * n, (9 * math.sin(t * 2.6)) * b, 5 * math.sin(t * 2.2) * b)); a.stand()
    a.hand("L", (.24, -.44 + .06 * math.sin(t * 6), .52), (.9, -.4, -.8), (-.35, .6, .8), (.2, .7, .6), (20, 26, 30, 36), 6, (12, 6)); q = lerp(V3(.34, -.10, .50), V3(.26, -.34 + .05 * math.sin(t * 6 + 1.5), .54), ease(t, .14, .45)); a.fist("R", tuple(q), (1, -.6, -.4), (-.15, .9, .5), (0, -.2, 1)); a.done(); h = a.p.P["head"]
    ex = blink(dict(CALM, look=(.45 * math.sin(t * 2.7) * b, .05)), t, .30, .98)
    if t > hit: j = .10 * math.sin(t * 47); ex = blink(dict(pop=(z.pop, z.pop), brow=.15 * z.pop, knit=-.9 * z.pop, sweat=1., pupil=1 - .50 * z.pop, look=(j, j * .5)), t, hit + .74)
    orb = float(path(t, (0, 4.2), (hit, -3.4), (T, -3.4))[0]) * b; far = float(path(t, (0, 21.), (hit, 16.5), (T, 16.5))[0]); foc = h + V3(0, -.9 * b + .75 * k, 0); J = z.jolt(t); cam = cam_(foc + V3(orb, .4, z.dist(far, 9.6)) + J, foc + J * .5, 36, t, 5 * k + 4 * z.sh * math.sin(t * 55) + 3 * math.sin(t * 1.9) * b, .45)
    drop = ease(t, .7, hit) ; items = [Who("demara_mask", a, ex, t, mask=1 - up, slip=.05 * z.pop + .008 * math.sin(t * 40) * z.pop)] + ([lamp(t + 3.5, (3.4, 15.7, -5.), 3.6, 2.)] if k < .5 else [])
    return scene(cam, sickbay(), items, t, focus=17, bg=lambda cm: burst_bg(sickbay().render(cm, t=t, focus=17), t, k))

@shot(5)
def s5(t, c):
    """He pulls the gown shut, very pleased. It will not stay shut."""
    T = dur(5); hit = said(24, 5) + .05; u = t - hit; tug = ease(t, .15, .55); sp = spring(u, 4.5, 5) if u > 0 else 0; op = ease(u, 0, .09); a = pose("demara" if u > 0 else "demara_shut", 0, 0, 8 - 10 * ease(t, 0, T), t, lean=(-4 * tug + 9 * sp, 0, 0), head=(-6 + 16 * op - 10 * ease(u, .35, .6), 6 * (1 - op), 3 * sp))
    for S in "LR": a.hand(S, tuple(lerp(lerp((.36, -.62, .42), (.02 if S == "L" else -.02, (-.26 if S == "L" else -.52) + .02 * math.sin(t * 30) * tug, .66), tug), (.52, -.30, .62), op)), (1, -.3, -.3), tuple(lerp((-.8, .1, .35), (.35, .75, .5), op)), tuple(lerp((.2, .3, 1), (.3, .4, .7), op)), 58 - 46 * op, 2 + 11 * op, (24 - 16 * op, 14))
    a.done(); h = a.p.P["head"]; ch = V3(0, h[1] - 3.6, 3.1); z = Zoom(u) if u > 0 else Zoom(-1); d = 1.1 * math.exp(-max(u, 0) * 5) * math.sin(max(u, 0) * 30); ex = blink(mix(dict(SMUG, look=(.3, 0)), dict(pop=(.8, .8), brow=.14, open=.35, round=.5, look=(0, -.75), sweat=1.), op if u < .55 else 1 - ease(u, .55, .7)), t, .4); ex = ex if u < .62 else blink(dict(GRIN, look=(0, 0), sweat=1.), t, hit + .66)
    cam = orb(t, T, h + V3(.6, -2.3, 0), h + V3(0, -1.2, 0), 19, 13.6, -26, 12, -1.6, 1.0, 38, -6, 4); cam.pos = cam.pos + V3(d, -d * .6, 0) * .3
    return scene(cam, sickbay(), [Who("demara" if u > 0 else "demara_shut", a, ex, t), lamp(t + 1, (4.4, 15.7, -6), 3.2, 2.)] + ([Obj(bits(u, ch, 9, "gold_b", 13., 4, 5., 20., .30, 1.3), shadow=False)] if 0 < u < 1. else []), t, focus=17)

@shot(6)
def s6(t, c):
    """Down the deck between two rows of salutes."""
    T = dur(6); a = walk(actor("demara"), 7.5 * t, 0, -9, 0, 6.6, lean=-2, head=(-5, 8 * math.sin(t * 5), 0)); a.hand("R", (.40, .10 + .06 * math.sin(t * 13), .46), (1, -.7, -.3), (.25 * math.sin(t * 13), 1, .1), (.2, .1, -1), (8, 12, 16, 20), 8, (8, 4)); a.done(); h = a.p.P["head"]; it = [Who("demara", a, blink(dict(SMUG, look=(.5 * math.sin(t * 5), 0)), t, .7), t)]
    for i, (n, x, z, y) in enumerate((("tar2", -5.2, -5.5, 40), ("tar1", 5.4, -7, -40), ("aide", -5.8, -12, 36), ("tar3", 6.2, -14, -36))):
        u = ease(t, .02 + .13 * i, .20 + .13 * i); b = pose(n, x, z, y, t, i, lean=(2 - 5 * u, 0, 0), head=(-5 * u, 0, 0), drop=.25 * spring(t - .2 - .13 * i, 4, 6)); salute(b, "R", u); b.hand("L", (.16, -.93, .04), (.9, -.1, -1), (0, -1, .05), (1, .05, 0), (8, 9, 10, 12), 1, (8, 2)); it.append(Who(n, b, blink(dict(lid=.05, brow=.05, knit=.15, smile=.15, look=(0, .1)), t, .55 + .1 * i), t))
    cam = cam_(V3(2.2 - 3.4 * t, 3.6 + .5 * t, h[2] + 17.5 - 1.2 * t), h + V3(0, -2.2, 0), 50, t, -5 + 7 * t / T); return scene(cam, deck(), it + [Obj(rail()), Obj(turret(3, -17.4, 160, 24), shadow=False)], t, focus=20, light=(-.45, .8, .45))

@shot(7)
def s7(t, c):
    """The badge. He straightens it. It drops crooked again."""
    T = dur(7); pu = ease(t, .10, .34); off = ease(t, .62, .78); an = -17 * (1 - pu) * (1 - .3 * math.sin(t * 9)) - 21 * ease(t, .72, .80) + 30 * spring(t - .8, 3.2, 5.) * (t > .8); a = pose("demara", 0, 0, 0, t, lean=(3, 0, 0), sway=.5); a.done(); h = a.p.P["head"]; B = V3(.35, h[1] - 3.75, 3.35 + .06 * math.sin(t * 5)); R = euler(-7, 5, an); m = card(B, 3.9, 1.56, R, .12); pin = V3(0, .55, .1)
    tip_ = B + R @ V3(1.75, -.62, .15) + V3(1.0, -1.4, .3) * off * 1.5; a.hand("L", (0, 0, 0), (1.2, -.7, .1), (-.86, .50, .05), (.42, .55, .7), (4, 62, 72, 76), 0, (26, 20), w=tip_ + V3(2.55, -1.42, .0)); a.hand("R", (.3, -.86, .1)); a.done(); ex = blink(dict(CALM, look=(.1, -.8)), t, 1.0)
    cam = orb(t, T, B + V3(.7, 1.1, 0), B + V3(0, .8, 0), 14.5, 10.6, 26, -9, .5, .9, 36, 8, -5, .3); return scene(cam, sickbay(), [Who("demara", a, ex, t, extra=[m], after=printed((m, badge_tex())))], t, focus=9, post=lambda im, cam: glint(im, cam, B + R @ V3(1.5, .5, .1), math.exp(-((t - .42) / .08) ** 2), .5))

def cyr_back(t, x, z, yaw, seed=0.): return pose("cyr", x, z, yaw, t, seed, lean=(5, 0, 0), head=(6, 0, 0))
@shot(8)
def s8(t, c):
    """Snow at the window. A doctor, from behind, and a boy who says aah."""
    T = dur(8); a = cyr_back(t, -2.0, 1.2, 158); a.hand("R", (.12, -.30 + .10 * math.sin(t * 5), .72), (1, -.5, -.3), (-.3, .1, 1), (.5, .8, 0), (48, 54, 58, 62), 2, (26, 16)); rest = a.hand("L", (.30, -.42, .56), (1, -.6, -.5), (-.4, .3, 1), (.2, 1, -.1), (10, 14, 18, 24), 8, (10, 4)); a.done()
    b = sit("boy", 4.4, -3.4, -34, t, 6.9, feet=False, head=(-9 + 4 * math.sin(t * 4), 0, 0)); hang(b, "L", .22 + .22 * math.sin(t * 6)); hang(b, "R", .22 - .22 * math.sin(t * 6)); [b.hand(q, (.24, -.80, .20), (1, 0, -.4), (0, -.6, .9), (.1, 1, .5), (30, 36, 40, 44), 5, (14, 6)) for q in "LR"]; b.done(); h = b.p.P["head"]
    op = .35 + .5 * abs(math.sin(t * 2.4)); ex = blink(dict(open=op, smile=.2, brow=.06, look=(-.5, .1)), t, .8, 1.9); cam = cam_(V3(*path(t, (0, 14, 7.5, 17), (T * .5, 7, 5.6, 18.5), (T, -.5, 4.6, 19))), V3(*path(t, (0, 2.0, 4.6, -3), (T, .9, 2.6, -2))), 42, t, float(path(t, (0, 5.), (T, -4.))[0]), .4, 0.)
    return scene(cam, clinic(), [Obj([box((5.2, G, -4.6), (9.5, 6.4, 5.6), "woodl"), box((5.2, G + 6.4, -4.6), (9.9, .7, 6.), "leath")], group="b"), Who("boy", b, ex, t, group="b"), Who("cyr", a, {}, t)], t, focus=20)

@shot(9)
def s9(t, c):
    """Tap. Kick."""
    T = dur(9); hit = said(40, 9) + .24; u = t - hit; sw = ease(t, hit - .16, hit) - .55 * ease(u, 0, .22); kick = (ease(u, .03, .13) - ease(u, .30, .75)) if u > 0 else 0; b = sit("boy", 3.6, -1.6, -50, t, 6.9, feet=False, lean=-6 - 14 * kick, head=(-4 - 9 * kick, 0, 0)); hang(b, "R", .05 + .95 * kick); hang(b, "L", .10 + .08 * math.sin(t * 7)); [b.hand(q, (.40, -.62, -.10), (1, .3, -.4), (.2, -1, .1), (.3, .2, -1), (20, 26, 30, 34), 6, (14, 6)) for q in "LR"]; b.done(); h = b.p.P["head"]; kn = b.p.P["lowerleg01.R"]
    a = cyr_back(t, -4.4, 2.8, 128); P = kn + V3(-2.0, 2.6 - 2.0 * sw, 1.4); f = nrm(lerp(V3(.4, 1, -.3), V3(.80, -.42, -.55), sw)); held(a, "R", P, f, V3(-.4, .8, .5)); a.hand("L", (.30, -.50, .52), (1, -.6, -.5), (-.4, .3, 1), (.2, 1, -.1), (10, 14, 18, 24), 8, (10, 4)); a.done()
    ex = mix(dict(look=(-.4, -.5), smile=.2), dict(pop=(.5, .5), brow=.14, open=.55, smile=.6, teeth=.6, look=(-.2, -.6)), ease(u, .04, .14)); k = .5 * math.exp(-max(u, 0) * 9) * math.sin(max(u, 0) * 50) * (u > 0)
    cam = orb(t, T, V3(.4, h[1] - 3.6, 0), V3(1.2, h[1] - 2.6, 0), 22, 18.0, -26, -12, 2.6, 1.4, 42, -5, 4, .4, 0.); cam.pos = cam.pos + V3(0, k, 0); return scene(cam, clinic(), [Obj([box((4.6, G, -3.6), (9.5, 6.4, 5.6), "woodl"), box((4.6, G + 6.4, -3.6), (9.9, .7, 6.), "leath")], group="b"), Who("boy", b, ex, t, group="b"), Who("cyr", a, {}, t, extra=hammer(P, f))], t, focus=18)

@shot(10)
def s10(t, c):
    """He writes his notes. On the wall his shadow has gone to war."""
    T = dur(10); a = cyr_back(t, 6.6, .2, 84, .3); a.hand("L", (.06, -.34, .62), (1, -.7, -.4), (-.6, .1, .8), (.1, -1, .2), (20, 24, 28, 32), 4, (20, 10)); a.hand("R", (.02 + .05 * math.sin(t * 17), -.22 + .02 * math.sin(t * 26), .62), (1, -.6, -.3), (-.4, -.35, .9), (.5, .9, 0), (52, 58, 62, 66), 1, (30, 18)); a.done(); h = a.p.P["head"]
    up = ease(t, said(43, 10) - .15, said(45, 10) + .1); s = pose("tar1", 0, 0, 0, t, 1, head=(0, -28, 0), lean=(-3, 0, 0)); s.hand("R", (.30, -.86, .1)); gun = V3(2.3, 6.4, 1.6); held(s, "L", V3(2.5, 1.0, 1.9), V3(-.08, 1, -.05), V3(1, 0, .4)); s.done(); W_ = Who("tar1", s, {}, t, hatted=False); W_.prep({}); ms = W_.ms + helmet(s.p) + [rod(V3(2.75, -3.6, 2.0), V3(2.05, 11.6, 1.4), .30, "ink_b"), rod(V3(2.02, 11.4, 1.4), V3(1.86, 14.2, 1.3), .12, "ink_b"), box((2.72, -5.2, 2.0), (1.5, 3.2, .8), "ink_b", euler(0, 0, 4))]
    k = 1.30; low = -15.5 * (1 - up); flat = lambda V: np.c_[np.full(len(V), 17.75), (V[:, 1] - G) * k + G + low + .15 * math.sin(t * 5), 9.0 - V[:, 0] * k]
    plain = Who("cyr", a, {}, t); plain.prep({}); own = lambda V: np.c_[np.full(len(V), 17.75), (V[:, 1] - G) * 1.16 + G, 1.5 + 3.4 + (V[:, 2] - 1.5) * 1.16]
    pre = lambda im, cam: wall_shadow(wall_shadow(im, cam, plain.ms, own, .5 * (1 - up)), cam, ms, flat, .62 * min(1, up * 2)) if up > .01 else wall_shadow(im, cam, plain.ms, own, .5)
    cam = cam_(V3(*path(t, (0, -9.5, 1.0, -7.5), (T * .5, -9.5, 3.0, -4.6), (T, -8.2, 4.2, -2.8))), V3(*path(t, (0, 9, 2.4, 1.0), (T * .5, 11, 4.0, 3.2), (T, 13, 4.6, 4.2))), 46, t, float(path(t, (0, -4.), (T, 4.))[0]), .4, 0.); S_ = scene(cam, clinic(), [Who("cyr", a, {}, t, extra=[box(a.p.P["wrist.L"] + V3(1.0, .3, .6), (4.2, .2, 3.2), "woodk", euler(0, 0, 22))], shadow=False)], t, focus=22, blur=.5); S_["pre"] = pre; return S_

TABLE = lambda: [box((0, G + 6.3, 4.5), (6.8, .9, 22), "woodl"), box((0, G, 4.5), (3, 6.3, 12), "woodk")]
@shot(11)
def s11(t, c):
    """Down the long table: one head after another turns to him."""
    T = dur(11); a = pose("demara", 0, -8.6, 0, t, lean=(5, 0, 0), head=(4, 6 * math.sin(t * 2), 0)); a.hand("L", (.42, -.62, .72), (1, .1, -.5), (0, -.2, 1), (0, 1, .1), (6, 8, 10, 12), 10, (8, 2)); a.hand("R", (.42, -.62, .72), (1, .1, -.5), (0, -.2, 1), (0, 1, .1), (6, 8, 10, 12), 10, (8, 2)); a.done(); h = a.p.P["head"]; it = [Obj(TABLE()), Who("demara", a, blink(dict(CALM, look=(.5 * math.sin(t * 3.2), 0)), t, .5, 1.5), t)]
    for i, (n, s, z) in enumerate((("tar2", -1, 11.5), ("captain", 1, 8.5), ("tar1", -1, 4.), ("aide", 1, 1.4), ("tar3", -1, -3.4), ("clerk", 1, -4.4))):
        u = ease(t, .10 + .24 * i, .30 + .24 * i); b = sit(n, s * 5.9, z, -s * 90, t, 5.4, 2, (3 - 6 * u, s * (-20 + 62 * u) , 0), i); [b.hand(q, (.10, -.40, .66), (1, -.2, -.4), (-.5, -.1, 1), (.1, 1, .2), (12, 16, 20, 26), 6, (10, 4)) for q in "LR"]; b.done(); it += [Who(n, b, blink(dict(lid=.06, brow=.09, open=.12, look=(s * .3, .1)), t, .3 + .24 * i), t), Obj(stool(s * 5.9, z, 5.4))]
    cam = cam_(V3(*path(t, (0, -2.2, 6.6, 25.), (T * .5, 1.6, 6.0, 20.), (T, -.4, 5.2, 12.))), h + V3(0, lerp(-3.4, -1.6, t / T), 0), 50, t, float(path(t, (0, 6.), (T * .5, -4.), (T, 4.))[0])); return scene(cam, wardroom(), it + [lamp(t, (0, 15.7, -1.), 4.6)], t, focus=20)

@shot(12)
def s12(t, c):
    """The smile does not move. The eyes come round to us."""
    T = dur(12); u = ease(t, .55, .72); a = pose("demara", 0, -8.6, -14 + 8 * u, t, lean=(5, 0, 0), head=(3, 5 * u, 7 * u), sway=.6); j = .02 * math.sin(t * 40) * u; a.hand("R", (.02, -.16 + j, .60), (1, -.8, -.3), (-.25, .9, .1), (.1, .2, 1), (40, 52, 60, 66), 3, (22, 12)); a.hand("L", (.30, -.86, .1)); a.done(); h = a.p.P["head"]
    ex = blink(dict(GRIN, look=(-.85 + .85 * u, .02), lid=.10, sweat=u, pop=(.35 * u, .35 * u), knit=-.25 - .6 * u, pupil=1 - .3 * u, brow=.10 * u), t, .50); cam = orb(t, T, h + V3(0, -.7, 0), h + V3(0, .1, 0), 14.5, 8.6, 24, -7, .8, .1, 36, -7, 6, .38); return scene(cam, wardroom(), [Who("demara", a, ex, t)], t, focus=11)

@shot(13)
def s13(t, c):
    """An X-ray, upside down, studied with great care. The boy with the tray works it out."""
    T = dur(13); hit = 25.11 - start(13); u = t - hit; tap = max(0, math.sin((t - 1.1) * 9)) * (1.1 < t < 2.5); a = pose("demara", -3.4, 0, 26, t, lean=(3, 0, 0), head=(-6 + 5 * math.sin(t * 5.5) * (t > 2.4), 14, 6 * math.sin(t * 1.7))); X_ = V3(2.0, 7.0 + .15 * math.sin(t * 3), 2.6); R = euler(0, -8, 180 + 4 * math.sin(t * 2.1)); m = card(X_, 5.6, 6.7, R, .25, .05, t, "sheet")
    a.hand("L", (0, 0, 0), (1, -.8, -.2), (-.05, 1, -.1), (.1, -.1, 1), (30, 34, 38, 42), 5, (30, 16), w=X_ + V3(-1.6, -4.5, -.25)); chin_hand(a, "R"); a.done(); h = a.p.P["head"]
    seen = ease(t, 2.2, 2.7); b = pose("aide", 5.0, -.8, -16, t, 2, lean=(6, 0, 8 * seen), head=(-10, -6, -30 * ease(t, 1.6, 2.4) * (1 - ease(u, -.05, .05)))); [b.hand(q, (.12, -.44, .60), (1, -.5, -.5), (-.35, 0, 1), (.1, -1, .1), (18, 22, 26, 30), 4, (22, 10)) for q in "LR"]; b.done(); g = b.p.P["head"]; tray = (b.p.P["wrist.L"] + b.p.P["wrist.R"]) / 2 + V3(-.4, .65, 1.2)
    k = ease(u, 0, .08); j = .1 * math.sin(t * 46) * k; exb = blink(mix(mix(dict(lid=.1, brow=.06, look=(-.6, .5), open=.08), dict(knit=.6, squint=(.5, 0), look=(-.6, .5), smile=-.3), seen), dict(SHOCK, look=(j, j * .6)), k), t, .8, 1.9); exa = blink(dict(SOLEMN, look=(.75, .35 - .3 * tap)), t, .6, 2.0, 2.9)
    it = [Who("demara", a, exa, t, extra=[m], after=printed((m, xray_tex()))), Who("aide", b, exb, t, extra=[box(tray, (4.6, .25, 3.0), "steel", euler(0, -16, 0)), box(tray + V3(-1.0, .25, 0), (.9, 1.4, .9), "lampg"), box(tray + V3(.6, .25, .2), (.8, 1.1, .8), "redp")])]
    if u < 0: cam = cam_(V3(*path(t, (0, -5.5, 7.4, 23), (1.5, .4, 6.6, 23), (hit, 5.0, 6.2, 17.0))), V3(*path(t, (0, -1.5, 5.6, 0), (1.5, .6, 5.4, 0), (hit, 2.0, 5.2, 0))), 40, t, float(path(t, (0, -5.), (1.5, 2.), (hit, -3.))[0]))
    else:
        n = min(2, int(u / .20)); z = Zoom(u - .20 * n); d = (17., 13., 10.6)[n], (13., 10.6, 8.4)[n]; J = z.jolt(t); foc = g + V3((0, -.3, -.7)[n], .1 + .2 * (n == 2), 0); cam = cam_(foc + V3(.4, .2, z.dist(*d)) + J, foc + J * .5, 36, t, (-6, 5, -4)[n] * z.k + 3 * z.sh * math.sin(t * 50)); it = it[1:]
    kk = Zoom(u).k if u > 0 else 0; return scene(cam, sickbay(), it, t, focus=19, bg=lambda cm: burst_bg(sickbay().render(cm, t=t, focus=19), t, kk, .5, "#1f6f8f", "#8fdcc8"))

@shot(14)
def s14(t, c):
    """Night, a dark office. Two eyes come up behind the desk, and a hand walks off with a diploma."""
    T = dur(14); X = -12.; up = .8 + .2 * ease(t, 0, .22) + .05 * ease(t, 1.12, 1.36); a = Act(actor("demara_civ"), X - .4, -5.2, 6); a.sink(1.); a.torso(.15 * math.sin(t * 4), 1.0 + 4.6 * (1 - up), 0, (0, 0, 0), (5, 0, 0), (-5, 14 * math.sin(t * 5), 0)); a.stand(.3); top = G + 7.75; g = ease(t, .30, .55); pull = ease(t, .66, 1.05); D_ = V3(X + 3.4, top + .10, 1.9) + V3(-3.2, 0, -.3) * pull + V3(0, 0, 0); crawl = abs(math.sin(t * 22)) * (t < .6)
    a.hand("L", (0, 0, 0), (.3, 1, -.9), (.25, -.18, 1), (0, 1, .15), (20 + 18 * crawl, 30, 24 + 16 * crawl, 34), 8, (14, 6), w=lerp(V3(X + 2.2, top + .9 + .3 * crawl, -1.4), D_ + V3(-1.0, .75, -2.5), g)); a.hand("R", (0, 0, 0), (1, -.4, -.5), (.1, -.15, 1), (0, 1, .1), (34, 40, 44, 48), 4, (16, 8), w=V3(X - 3.4, top + .75, -1.6)); a.done(); h = a.p.P["head"]; m = card(D_, 6.4, 4.8, euler(-90, 0, 0) @ euler(0, 0, -8 + 14 * pull), 0.)
    ex = blink(dict(SMUG, look=(.9 * math.sin(t * 7.) * (1 - g) + .5 * g, -.35 * g), lid=.16, brow=.08), t, .95); cam = orb(t, T, V3(X + 1.2, 1.4, 0), V3(X + .5, 1.5, 0), 21., 16., 24, -9, 6.6, 5.4, 38, -6, 5, .4, 0.); return scene(cam, office(), [Obj([box((X, G, 2.4), (15, 7.1, 5.2), "woodl"), box((X, G + 7.1, 2.4), (16, .65, 6.2), "woodl")], group="k"), Obj([m], marks=printed((m, diploma_tex())), group="k", shadow=False), Who("demara_civ", a, ex, t, group="k")], t, focus=16, dark=.85)

def _door(look, t, T, n, away=0.):
    a = walk(actor(look), 8.2 * t, .5, -11.5, 0, 6.8, lean=0, head=(-3, 0, 0)); return a
@shot(15)
def s15(t, c):
    """In he strides, a civilian with a suitcase."""
    T = dur(15); a = _door("demara_civ", t, T, 15); sw = math.sin(t * 8) * .12; H_ = a.shoulder("L") + V3(1.4, -4.4, .6 + sw * 4); held(a, "L", H_, V3(0, .1, 1), V3(1, 0, 0)); tip_ = ease(t, .7, .9) - ease(t, 1.2, 1.4); a.done(); h = a.p.P["head"]; b = pose("clerk", -9.4, -4.5, 48, t, 1, head=(0, -14 + 20 * ease(t, .3, .7), 0)); [b.hand(q, (.10, -.40, .62), (1, -.2, -.4), (-.5, -.1, 1), (.1, 1, .2), (12, 16, 20, 26), 6, (10, 4)) for q in "LR"]
    cam = cam_(V3(*path(t, (0, 5.5, 1.5, 9), (T * .5, 2.5, 2.4, 13.5), (T, -1.5, 3.6, 18.5))), h + V3(1.1, -2.4, 0), 46, t, float(path(t, (0, 7.), (T, -4.))[0]), .45, 0.); return scene(cam, office(), [Who("demara_civ", a, blink(dict(SMUG, look=(-.3, 0)), t, .9), t, extra=suitcase(H_ + V3(0, .1, 0), euler(0, 90 + 6 * sw, sw * 40), .72, False)), Who("clerk", b, blink(dict(brow=.05, look=(.5, 0)), t, .6), t), Obj(desk(-10, .2, 30, (10, 7.6, 5)))], t, focus=19)

@shot(16)
def s16(t, c):
    """Same door, same stride. An officer."""
    T = dur(16); hit = said(85, 16); a = _door("demara_navy", t, T, 16); u = ease(t, hit - .1, hit + .12); a.hand("R", tuple(lerp((.30, -.80, .2), (.14, .56, .36), u)), (1, -.3, -.1), tuple(lerp((0, -1, .2), (-.75, .60, .2), u)), tuple(lerp((1, .1, .2), (.4, .5, .65), u)), (8 + 30 * (1 - u), 10, 12, 14), 2, (8, 2)); a.done(); h = a.p.P["head"]; b = pose("clerk", -8.6, -5.5, 52, t, 1, lean=(-3, 0, 0), drop=.2 * spring(t - .4, 4, 6)); salute(b, "R", ease(t, .22, .40)); rest_arms(b, t, 0, "L")
    cam = cam_(V3(*path(t, (0, -5.5, 1.2, 9), (T * .5, -2.5, 2.2, 14), (T, 1.8, 3.4, 19.5))), h + V3(0, -2.2, 0), 46, t, float(path(t, (0, -7.), (T, 4.))[0]), .45, 0.); return scene(cam, office(), [Who("demara_navy", a, blink(dict(SMUG, smile=.6, look=(.25, 0)), t, .8), t), Who("clerk", b, dict(brow=.06, knit=.2), t), Obj(desk(-11, -.4, 30, (8, 7.6, 5)))], t, focus=19, post=lambda im, cam: glint(im, cam, h + V3(.5, 2.1, 1.6), math.exp(-((t - hit - .2) / .08) ** 2), .8))
