"""The ready-made actions. Each is a start and then a loop that joins up with itself, so a shot can be any length."""
import math
from inkedkit import *
import cast

TAU = 2 * math.pi
ACTIONS = {}
def action(key, start, loop, fps=15, talk=True, travel=0., yaw=0, aim=(0, 0, 0)):
    """start, loop: seconds. talk: the mouth can follow a voice. travel: how far she moves in a loop, along `yaw`. aim: how far the camera stands to the side in each framing, in units."""
    def d(f0):
        def f(t, u): a, e = f0(t, u); return a, dict(dict(lower=0), **e)
        ACTIONS[key] = dict(f=f, start=start, loop=loop, fps=fps, talk=talk, travel=travel, yaw=yaw, aim=aim); return f0
    return d
def s(u, k=1, ph=0.): return math.sin(TAU * (k * u + ph))
def blink(u, *at): return max(0., *[1 - abs(((u - a + .5) % 1) - .5) / .030 for a in at])
def face(u, *at, **e): b = blink(u, *at); e["lid"] = e.get("lid", .16) + (1.1 if b > 0 else 0); return e
def bump(u, a, b, soft=.08): return ease(u, a, a + soft) * (1 - ease(u, b - soft, b))          # 0..1..0 inside a loop
INDEX = (3, 74, 78, 82)                                          # one finger out
def hip(a, S): return a.hand(S, (.42, -.70, -.02), (1, .1, -.35), (-.55, -.55, .55), (.75, .1, -.55), 34, 5, (10, 6))
def rest(a, S, sw=0.): return a.hand(S, (.30, -.90, .10 + sw), (.8, -.2, -.8), (.02, -1, .22), (1, .1, .2), 26, 3)

@action("talk", 0, 3.6)
def talk(t, u):
    a = Act(actor("tausi"), 0, 0, 10); b = s(u, 2); q = bump(u, .05, .42); r = bump(u, .52, .92)
    a.torso(.22 * s(u), .10 + .05 * b, 0, (0, 3 * s(u), 1.5 * s(u)), (2, -4 * s(u) - 4 * q, -1.5 * s(u)), (1 - 3 * r + 1.5 * s(u, 3), -10 + 8 * r, 4 * s(u, 1, .1)))
    a.hand("L", (.16 + .20 * q + .10 * r, -.52 + .16 * q + .20 * r, .52 + .10 * r + .02 * s(u, 6)), (.8, -.7, -.3), (.30 + .25 * q, .30 + .2 * r, .9), (.55, -.80 + .3 * r, .15), 24 - 10 * q, 7, (12, 6)); hip(a, "R"); a.stand(.15).done()
    return a, face(u, .12, .58, brow=.02 + .04 * r, smile=.18, look=(.18 - .18 * r, 0), arch=(0, .3 * r))

@action("explain", 0, 3.2)
def explain(t, u):
    a = Act(actor("tausi"), 0, 0, -4); q = bump(u, .02, .45); r = bump(u, .5, .95); c = .03 * s(u, 5)
    a.torso(-.15 * s(u), .15, 0, (0, 2 * s(u), 0), (4 - 3 * q, 5 * s(u), 0), (3 - 6 * r + 2 * s(u, 3), 5 * s(u, 1, .2), -4 * s(u)))
    for S, k in (("L", 1), ("R", -1)):
        a.hand(S, (-.10 + .48 * q + .10 * r, -.50 + .16 * q + .24 * r + c, .60 - .08 * q), (.9, -.6, -.2), (.15 + .45 * q - .25 * r, .25 + .35 * r, .85), (.70 - .3 * q, -.55 * q + .1, .1), 20 - 8 * q + 14 * r, 9, (8, 6))
    a.stand(.2).done(); return a, face(u, .47, .97, brow=.05 * r, knit=-.25 * r, smile=.12, look=(-.1, 0))

@action("point", .5, 2.4, aim=(.6, 2.3, 1.6))
def point(t, u):
    g = pop(t, .05, .42); j = .05 * s(u, 2) * g; back = bump(u, .35, .85) * (t > .5); a = Act(actor("tausi"), 0, 0, 6)
    a.torso(.25 * g, .12, 0, (0, 6 * g, 0), (2, 12 * g, -2 * g), (0, (34 - 38 * back) * g, 3 * g)); a.hand("L", lerp((.25, -.80, .20), (.72, .10 + j, .42), g), (.5, -.9, -.2), lerp((.1, -.9, .4), (1, .12 + j, .18), g), lerp((1, 0, .2), (0, .9, -.35), g), INDEX, 0, (44, 30)); hip(a, "R"); a.stand(.25).done()
    return a, face(u, .33, .84, brow=.06 * g, smile=.15, look=((.55 - .5 * back) * g, .05), arch=(0, .4 * g))

@action("wave", .4, 1.6, 30, aim=(-.3, -.7, -.5))
def wave(t, u):
    g = pop(t, .02, .36); w = s(u, 4) * g; a = Act(actor("tausi"), 0, 0, 4)
    a.torso(.18 * s(u), .10 - .06 * abs(s(u, 2)), 0, (0, 0, 2 * s(u)), (0, -5 * g, -2 * s(u) + 3 * g), (-3, 3, 7 * g + 2 * s(u)))
    a.hand("R", lerp((.30, -.86, .15), (.36 + .06 * w, .32, .38), g), (.7, -.8, -.1), lerp((0, -1, .2), (.10 + .42 * w, 1, .10), g), lerp((1, 0, .2), (.05, .05, -1), g), 6, 13, (4, 2)); rest(a, "L", .03 * s(u)); a.stand(.1).done()
    return a, face(u, .70, brow=.05, smile=.75, teeth=.25, squint=(.05, .05), look=(0, 0))

@action("laugh", .35, 1.6, 30, talk=False)
def laugh(t, u):
    g = ease(t, 0, .35); h = abs(s(u, 3)); big = .65 + .35 * s(u, 1, -.1); a = Act(actor("tausi"), 0, 0, 12)
    a.torso(.1 * s(u), .25 * g + .16 * h * g, -.35 * g, (0, 0, 0), (-9 * g - 3 * h * g * big, 0, 2 * s(u)), ((-15 * big - 3 * h) * g, 5 * s(u), 5 * s(u)))
    a.hand("L", lerp((.30, -.86, .15), (-.10, -.66 + .03 * h, .62), g), (1, -.3, .1), (-.95, .1, .22), (.12, .2, 1), 22, 6, (10, 6)); a.hand("R", lerp((.30, -.86, .15), (.42, -.40 + .06 * h, .42), g), (.9, -.6, -.2), (.35, .7, .5), (-.2, -.5, -.8), 16, 12, (4, 2)); a.stand(.3).done()
    return a, dict(open=(.42 + .30 * h) * g, smile=1.05 * g, teeth=.8 * g, squint=(.42 * g, .42 * g), brow=.05 * g, wide=1.08, lid=.2)

@action("shock", .45, 1.2, 30, talk=False)
def shock(t, u):
    g = pop(t, .02, .22); k = spring(t - .2, 3, 6) * 5; tr = .012 * s(u, 9) * g; a = Act(actor("tausi"), 0, 0, 5)
    a.torso(0, .30 * g, -.7 * g - .04 * k, (0, 0, 0), (-9 * g - k + 1.2 * s(u), 0, 0), (-6 * g - k, 0, 2 * s(u)))
    for S, d in (("L", 0), ("R", .02)): a.hand(S, lerp((.30, -.86, .15), (.08 + tr, .08 + d + tr, .56), g), (1, -.55, .0), lerp((0, -1, .2), (-.12, 1, -.02), g), lerp((1, 0, .2), (.82, .0, .55), g), 12, 11, (2, 0))
    a.stand(.35).done(); return a, dict(open=.75 * g + .05 * s(u, 2), round=.5 * g, pop=(1. * g, 1. * g), brow=.13 * g, knit=-.6 * g, lid=.2 - .15 * g, smile=-.2 * g, look=(.03 * s(u, 3), 0))

@action("cry", .7, 2.4)
def cry(t, u):
    g = ease(t, 0, .65); h = max(0, s(u, 3)) * g; a = Act(actor("tausi"), 0, 0, 14)
    a.torso(.1 * s(u), .30 * g - .10 * h, 0, (0, 0, 0), (13 * g - 3 * h, 0, 0), (20 * g - 4 * h, -6, 6 * g + 2 * s(u))); w = .05 * s(u, 2) * g
    a.hand("R", lerp((.30, -.86, .15), (.02 + w, .06, .60), g), (1, -.7, .1), lerp((0, -1, .2), (-.22, .97, .02), g), lerp((1, 0, .2), (.85, .15, .45), g), (12, 40, 60, 66), 3, (16, 10)); a.hand("L", lerp((.30, -.86, .15), (-.12, -.62, .60), g), (1, -.3, .1), (-1, .05, .20), (.1, .2, 1), 30, 3, (12, 8)); a.stand(0).done()
    return a, dict(lid=(.55 + .25 * h) * g + .16 * (1 - g), knit=-1. * g, brow=.02, smile=-.75 * g, open=.18 * h, tear=(.45 + .35 * ((u * 2) % 1)) * g, low=.4 * g)

@action("angry", .35, 1.4, 30, aim=(.2, .5, .3))
def angry(t, u):
    g = pop(t, .02, .32); w = s(u, 4) * g; a = Act(actor("tausi"), 0, 0, 12)
    a.torso(0, .15 + .06 * abs(s(u, 2)), .5 * g, (0, 0, 0), (9 * g, 4 * s(u), 0), (4 * g + 2.5 * s(u, 2), -8, -5 * g + 2 * s(u)))
    a.hand("L", lerp((.30, -.86, .15), (.04 + .06 * w, .02 + .04 * s(u, 2), .68), g), (.9, -.8, -.1), lerp((0, -1, .2), (.05 + .40 * w, 1, .18), g), lerp((1, 0, .2), (.55, .0, -.8), g), INDEX, 0, (44, 30)); hip(a, "R"); a.stand(.35).done()
    return a, face(u, .52, knit=.95 * g, brow=-.03 * g, smile=-.55 * g, crease=.25 * g, lid=.24, look=(.12, 0), wide=1.06)

@action("think", .6, 3.6, talk=False)
def think(t, u):
    g = ease(t, 0, .55); tap = max(0, s(u, 5)) * bump(u, .55, .95); a = Act(actor("tausi"), 0, 0, -14)
    a.torso(-.25 * g, .10, 0, (0, 0, -2 * g), (2, 0, 2 * g), ((-5 + 2 * s(u)) * g, 10 * g + 3 * s(u), (-7 + 2 * s(u)) * g))
    a.hand("L", lerp((.30, -.86, .15), (-.16, -.06 + .012 * tap, .58), g), (.6, -1, .1), lerp((0, -1, .2), (-.38, .90, .10), g), lerp((1, 0, .2), (.60, .10, .75), g), (18 + 10 * tap, 58, 66, 72), 2, (8, 4)); a.hand("R", lerp((.30, -.86, .15), (-.20, -.58, .62), g), (1, -.3, .1), (-1, .10, .10), (.1, .25, 1), 40, 2, (14, 8)); a.stand(.1).done()
    return a, face(u, .22, .80, look=((.45 + .1 * s(u)) * g, .75 * g), brow=.05 * g, arch=(0, .8 * g), smirk=.25 * g, lid=.14)

STEP = 5.6
@action("walk", 0, 34 / 30, 30, travel=2 * STEP * .977, yaw=62, aim=(.5, 1., 1.5))
def walk_(t, u):
    d = 2 * STEP_(actor("tausi"), STEP) * u; F = rot(Y, 62) @ np.array([0, 0, d]); a = walk(actor("tausi"), d, -F[0], -F[2], 62, step=STEP_(actor("tausi"), STEP), clench=28, head=(0, -14, 0)); a.done()
    return a, face(u, .3, smile=.2, brow=.02, look=(-.15, 0))
def STEP_(act, k): b = act.D["b"].head; return k * (np.linalg.norm(b["lowerleg01.L"] - b["upperleg01.L"]) + np.linalg.norm(b["foot.L"] - b["lowerleg01.L"])) / 8.95 * 1.12
@action("run", 0, 20 / 30, 30, talk=False, travel=1., yaw=64, aim=(1.1, 1.9, 2.7))
def run_(t, u):
    act = actor("tausi"); h = act.D["b"].head; Lg = (np.linalg.norm(h["lowerleg01.L"] - h["upperleg01.L"]) + np.linalg.norm(h["foot.L"] - h["lowerleg01.L"])) / 8.95; st = 9.4; d = 2 * st * Lg * u; F = rot(Y, 64) @ np.array([0, 0, d]); a = run(act, d, -F[0], -F[2], 64, step=st, lean=15, head=(-6, -10, 0)); a.done()
    return a, dict(lid=.10, knit=-.45, brow=.05, smile=-.15, open=.0, look=(-.1, 0), sweat=.6, st=u * 3)
@action("dance", 0, 1.6, 30, talk=False)
def dance_(t, u):
    a = Act(actor("tausi"), 0, 0, 14 * s(u)); w = s(u, 2); b = abs(w)
    a.torso(.55 * w, .55 - .42 * b, 0, (0, 8 * w, 5 * w), (-3 + 4 * b, -9 * w, -6 * w), (-6 + 7 * b, 6 * w, 8 * w))
    for S, q in (("L", 0), ("R", .22)): h = s(u, 4, q); a.hand(S, (.46 + .10 * h, .42 + .13 * h, .34), (1, -.5, -.1), (.12 + .2 * h, 1, .12), (.35, .1, -.9), 16 + 10 * h, 9, (8, 4))
    a.foot("L", .15, .2, 14, pitch=24 * max(0, w)).foot("R", .15, -.2, 14, pitch=24 * max(0, -w)); a.done()
    return a, face(u, .62, smile=.95, teeth=.7, open=.16 + .12 * b, squint=(.14, .14), brow=.06)

# where the camera stands: position, what it looks at, field of view
FRAMES = {"wide": Cam((0, .7, 36), (0, -.1, 0), 45), "middle": Cam((0, 3.3, 21.5), (0, 2.6, 0), 45), "close": Cam((0, 5.2, 15.2), (0, 4.55, 0), 45)}
def camera(key, fr):
    c = FRAMES[fr]; a = ACTIONS[key]["aim"][list(FRAMES).index(fr)]; return Cam(c.pos + [a, 0, 0], c.pos + [a, 0, 0] + c.R[2], 45) if a else c
LIGHT = (-.45, .60, -.85)
