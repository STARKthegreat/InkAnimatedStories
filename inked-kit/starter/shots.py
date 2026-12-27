"""The shots. Each one is a function of t, the seconds since its cut, and returns a camera, a place and the people in it."""
from inkedkit import *
from sets import *

NIGHT_ON = (.80, .88, 1.06)                                      # moonlight on people and things: red, green, blue
def cord(a, b, sag=.0): return tube([lerp(a, b, u) - [0, sag * 4 * u * (1 - u), 0] for u in np.linspace(0, 1, 9)], .08, "cream", "spear", 6)

# ---------------------------------------------------------------- 1 "Baraka throws his net at the sea."
@shot(1)
def s1(t, c):
    wind, go = ease(t, .10, .92), ease(t, .98, 1.26); w_ = wind * (1 - go); settle = spring(t - 1.3, 1.6, 4.)       # wind up, let go, settle
    a = Act(actor("baraka"), -3.0, 1.5, 66); a.torso(0, .5 + 1.0 * w_ + .4 * go, -1.3 * w_ + 1.8 * go + .3 * settle, (0, -30 * w_ + 14 * go, 0), (4 - 12 * w_ + 22 * go, -66 * w_ + 30 * go, 0), (2 - 6 * w_ + 2 * go, -22 * w_ + 6 * go, 0))
    a.foot("L", .3, 2.0, 8).foot("R", .3, -2.0, 28, pitch=32 * go)
    a.hand("L", keys(t, (.10, (.10, -.55, .48)), (.92, (-.05, -.40, .55)), (1.24, (.30, .20, .92)), (2.2, (.34, -.10, .86))), curl=62 - 44 * go).hand("R", keys(t, (.10, (.12, -.58, .46)), (.92, (.50, -.34, -.22)), (1.24, (.12, .36, .90)), (2.2, (.28, .0, .86))), curl=62 - 44 * go); a.done()
    hand = a.p.P["wrist.R"]; u = t - 1.16; away = nrm(np.array([1., 0, -.30]))
    if u < 0: n = net(hand + [0, .2, 0], lerp((0, -1, .1), -away * .7 + [0, -.8, 0], wind) if t < .98 else lerp(-away * .7 + [0, -.8, 0], (.2, -1, 0), ease(t, .98, 1.16)), .55 + .3 * wind, 3.6)
    else:                                                        # it flies out, opens, and lies down on the water
        fall = ease(u, .75, 1.1); tip = s1.off + away * 13.5 * (1 - math.exp(-2.7 * u)) + np.array([0, 11. * u - 15. * u * u, 0]); tip[1] = max(tip[1], GROUND + .5 + 1.2 * (1 - fall)); n = net(tip, nrm(np.array([0, -1., 0]) - away * 1.6 * (1 - ease(u, .05, .6))), .8 + 4.4 * ease(u, .12, .62), 3.6 - 1.4 * ease(u, .1, .6) - 1.7 * fall, 2.2 * u)
    line = [cord(a.p.P["wrist.L"], n[0].V[:5].mean(0), 1.6 * ease(u, 0, .3))] if u > 0 else []
    k = t / dur(1); pan = 5.5 * ease(t, .95, 1.9); cam = Cam((.6 + .8 * k + pan * .7, -1.2 + .4 * k, 45 - 2.5 * k), (.6 + pan, 2.2, -4), 45, roll=-1.5 + 2 * k)
    e = dict(knit=.7 * wind * (1 - go), look=(.5, .2), lid=.2, teeth=.9 * go, open=.30 * go * (1 - ease(t, 1.7, 2.1)), smile=-.2 + 1.2 * ease(t, 1.3, 1.9), wide=1.1)
    return dict(cam=cam, bg=lambda cam: shore().render(cam, focus=34, blur=.6, t=t), light=(-.30, .55, -1.), shadow=dict(blur=5, dark=.5, col="#0b1830"),
                items=[Fig("baraka", a, e, grade=NIGHT_ON), Obj([boat((-12.5, 0, -8), 62)], grade=NIGHT_ON, blur=1.), Obj(n + line, lw=.55, grade=NIGHT_ON, shade=0.)])
s1.off = np.array([2.0, 7.1, 6.2])                                # where the net leaves his hands

# ---------------------------------------------------------------- 2 "Tonight, it is heavy."
@shot(2)
def s2(t, c):
    p = .5 - .5 * math.cos(2 * math.pi * (t / .74 + .12)); slip = spring(t - 1.5, 2.4, 5.)                      # three long pulls
    a = Act(actor("baraka"), -2.0, 0, -72); a.torso(.2 * slip, 2.3 + .7 * p, -2.6 - 1.3 * p, (-10, 0, 0), (-24 - 14 * p, 10 * p - 12, 2), (12 + 4 * p, 40 - 8 * p, 3 * slip)); a.foot("L", .5, 3.0, 12).foot("R", .6, -1.0, 30)
    d = nrm(np.array([-1., -.42, .22])); h = a.shoulder("L") * .5 + a.shoulder("R") * .5 + np.array([-5.4 + 1.9 * p, -2.2 + .5 * p, 1.6]); k_ = 1.5 * a.F @ np.array([0, .1, -1.])
    for S, u in (("L", 1.5), ("R", -1.3)): a.fist(S, (0, 0, 0), (1.2, -.6, -.1), (-.15, -.35, 1), (.55, .85, .2), w=h + d * u + k_)          # the cord runs through both fists
    a.done()
    k = t / dur(2); loc, _ = shake("INVESTIGATION", t); cam = Cam(np.array([-1.6 + 1.0 * k, .2, 29.5 - 3.5 * k]) + loc * .5, (-1.0, 1.7, 0), 45, roll=4 - 5 * k)
    e = dict(knit=1., brow=-.02, teeth=.9, open=.14 + .14 * p, wide=1.15, smile=-.75, crease=.5, squint=(.12 * p, .05 * p), lid=.24, look=(-.5, -.5), sweat=.8, st=t * 2, puff=.3 * p, stretch=-.03 + .06 * p)
    return dict(cam=cam, bg=lambda cam: beach().render(cam, focus=24, blur=.9, t=t), light=(.35, .7, .9), shadow=dict(blur=5, dark=.5, col="#0b1830"),
                items=[Fig("baraka", a, e, grade=NIGHT_ON, sdir=(-.5, .8, .8), extra=[cord(h + d * .9, h + d * 24, -.3)]), Obj([boat((12, 0, -19), -30)], grade=NIGHT_ON, blur=2.)])

# ---------------------------------------------------------------- 3 "He has caught the moon."
@shot(3)
def s3(t, c):
    up = ease(t, .10, .85); see = ease(t, .55, .80); glad = ease(t, 1.55, 2.0); bob = .10 * math.sin(t * 3.2); r = 1.75
    a = Act(actor("baraka"), 0, 0, 8); a.torso(0, .2, 0, (0, 0, 0), (8 - 10 * up, 0, 0), (18 - 8 * up - 6 * glad, -6, 7 * glad)); a.stand(.3); m = np.array([.4, .4 + 3.9 * up + bob, 5.0])
    for S, s in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.75, -.1), (-.55, .18, .80), (.25, -.95, .1), 26, 9, (10, 4), w=m + np.array([s * 1.75, -1.75, -1.15]))
    a.done(); k = t / dur(3); cam = Cam((-1.0 + 1.2 * k, 6.6 + .9 * k, 24.0 - 4.4 * ease(t, 0, 2.6)), (0, 6.6 + .5 * k, 0), 42, roll=2 - 2 * k)
    e = dict(look=(.05, -.85 + .4 * glad), lid=.25 * (1 - see), pop=(.65 * see - .45 * glad, .50 * see - .35 * glad), brow=.08 * see, knit=-.3 * see, open=.50 * see - .10 * glad, smile=-.2 * (1 - glad) + 1.2 * glad, teeth=.9 * glad, squint=(.12 * glad, .12 * glad), stretch=.06 * see - .05 * glad)
    return dict(cam=cam, bg=lambda cam: shore(False).render(cam, focus=18, blur=1.1, t=t), post=lambda im, cam: halo(im, cam, m, 5.5, .30 + .02 * math.sin(t * 6)),
                items=[Fig("baraka", a, e, grade=(1.0, .96, .90), sdir=(-.3, 1, .5), shade=.7, shadow=False, group="hold"), Obj([ball(m, r)], lw=1.05, shade=0., shadow=False, group="hold"), Obj(bagged(m, r, sway=.3 * math.sin(t * 2.6)), lw=.45, shade=0., shadow=False, z=16.)])
