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
