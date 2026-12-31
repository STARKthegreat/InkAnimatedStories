"""Shots 17 to 34: the lie at sea, the captain's tooth, the wounded, the book."""
from shots1 import *

def on_ship(t, at, yaw):
    """Puts something on the rolling ship: the same rocking as sets.ship."""
    Q = euler(0, yaw, 0) @ euler(roll_(t) * 26, 0, 2.2 * math.sin(t * 1.3)); P = np.asarray(at, float) + [0, .5 * math.sin(t * 1.3 + 1), 0]; return lambda v: P + Q @ np.asarray(v, float)
def foam(t, f):
    """White water: a wave thrown up at the bow, and the wash along the side."""
    o = []
    for s in (-1, 1):
        o.append(page(lambda u, v: f((37.5 - 74 * u, -.6 + (4.6 * math.exp(-u * 9) + 1.0 + .7 * math.sin(u * 46 + t * 17)) * v, s * (1.3 + 4.6 * min(1, u * 3.4) ** .6 + (1.6 + 2.2 * math.exp(-u * 7)) * (1 - v)))), 60, 4, "foam"))
        o.append(page(lambda u, v: f((37 - 88 * u, .05 + .5 * v * abs(math.sin(u * 30 + t * 14)), s * (5 + 22 * u + 1.2 * math.sin(u * 40 + t * 12) + (1.6 + 3 * u) * (v - .5)))), 60, 3, "foam"))
    return o
def _alone(t, T):
    """The dot, up close: alone at the rail with a calm wave, until he counts the doctors on board."""
    k = ease(t, T * .52, T * .72); a = pose("demara", .3, -8.6, 8, t, 1.2, lean=(3 - 5 * k, 0, 0), head=(-2 + 4 * k, 10 * math.sin(t * 3.4) * k, 5 * math.sin(t * 5) * (1 - k)), sway=1.4)
    w = math.sin(t * 15) * (1 - .8 * k); a.hand("L", (.02 + .08 * w, .30 - .24 * k, .52), (1, -.9, -.2), (.40 * w, 1, .08), (.15, .1, -1), tuple(lerp((5, 8, 11, 15), (40, 46, 50, 56), k)), 13 - 8 * k, (6, 2)); a.hand("R", (.40, -.62, .10), (1, .2, -.7), (0, -1, .2), (1, .1, .1), (14, 18, 24, 30), 5, (12, 6)); a.done(); h = a.p.P["head"]
    lo = dict(CALM, look=(.1, 0)); hi = dict(WORRY, pop=(.5, .5), look=(.75 * math.sin(t * 7), .1)); ex = blink(hi if k > .5 else lo, t, .35)
    cam = cam_(h + V3(*path(t, (0, -5.5, 2.6, 21.), (T * .55, -1., .8, 14.5), (T, 2.4, .2, 9.6))), h + V3(lerp(1.5, .5, ease(t, 0, T)), lerp(-2.8, -1.0, ease(t, 0, T)), 0), 42, t, float(path(t, (0, 7.), (T, -5.))[0]), .5, 0.); return scene(cam, deck(), [Obj(rail()), Who("demara", a, ex, t)], t, focus=14, light=(-.45, .8, .45))
@shot(17)
def s17(t, c):
    """The destroyer runs through a blue sea. One white dot at the rail is the only surgeon on board."""
    tc = said(92, 17) - .06
    if t >= tc: return _alone(t - tc, dur(17) - tc)
    T = dur(17); at = V3(-22 + 15 * t, SEA_Y, 0); yaw = -22.; f = on_ship(t, at, yaw); k = path(t, (0, 0.), (.9, .20), (tc, .62))[0]; dot = f((17.5, 7.6, 3.2)); up = nrm(f((17.5, 9, 3.2)) - dot); w = .5 + .5 * math.sin(t * 12); L = f((1, 0, 0)) - f((0, 0, 0))
    man = [tube([dot, dot + up * .7, dot + up * 1.5], [.50, .56, .34], "gown", "horn", 12), lathe([(0, -.36), (.36, -.2), (.42, .1), (.3, .4), (0, .48)], "tan" if "tan" in ID else "camel", dot + up * 1.95, "horn", 14), lathe([(.43, .12), (.34, .42), (0, .52)], "woodk", dot + up * 1.95, "horn", 14), tube([dot + up * 1.3 + L * .4, dot + up * (1.7 + .3 * w) + L * 1.0, dot + up * (2.2 + .5 * w) + L * (1.1 - .3 * w)], .16, "gown", "horn", 8)]
    foc = lerp(at + V3(4, 9, 0), dot + up * 1.2, k); d = lerp(118, 18, k); cam = cam_(foc + V3(d * lerp(.34, .22, k), lerp(4.5, 3.2, k), d * .94), foc + V3(0, lerp(4, .3, k), 0), 44, t, float(path(t, (0, -5.), (2., 3.), (T, -3.))[0]), 1.2, 1.4)
    return scene(cam, Ocean(), [Obj(ship(t, at, yaw) + foam(t, f), shadow=False), Obj(man, shadow=False)], t, focus=900)

@shot(18)
def s18(t, c):
    """The first patient ducks through the door, one hand on his jaw."""
    T = dur(18); a = walk(actor("captain_sore"), 6.5 * min(t, 1.25), -15.5, -2.4, 78, 6.4, lean=30 * (1 - ease(t, .12, .55)) + 5, head=(12 * (1 - ease(t, .4, .7)), -44 * ease(t, .15, .6), 9 + 4 * math.sin(t * 9))); rest_arms(a, t, 0, "R"); a.done(); R_ = a.p.Rg["head"]; ck = a.p.at("head", (1.35, -1.75 + .1 * math.sin(t * 16), .75)); fw = a.F.T @ R_; a.hand("L", (0, 0, 0), (1, -.7, .2), tuple(fw @ V3(-.12, .98, .10)), tuple(fw @ V3(.95, .1, .25)), (10, 14, 20, 26), 6, (14, 8), w=ck); a.done(); h = a.p.P["head"]
    ex = blink(dict(knit=-.8, squint=(.30 + .3 * math.sin(t * 8), 0), smile=-.5, look=(.1, .1), sweat=1., tear=.6 if t > .7 else 0, throb=.5 + .5 * math.sin(t * 15), open=.12 + .1 * math.sin(t * 8)), t, 1.05); j = .5 * math.exp(-max(t - .13, 0) * 9) * math.sin(max(t - .13, 0) * 60) * (t > .13)
    cam = cam_(V3(*path(t, (0, 4., 3.4, 17), (T, .5, 6.4, 11.6))) + V3(0, j, 0), lerp(h + V3(2.0, -3.0, 0), h + V3(.4, -1.0, 0), ease(t, .3, T)), 42, t, float(path(t, (0, 7.), (T, -5.))[0]), .45); return scene(cam, sickbay(), [Who("captain_sore", a, ex, t), lamp(t, (0, 15.7, -5), 2.6, 1.6)], t, focus=15)

@shot(19)
def s19(t, c):
    """From inside the mouth: teeth above and below, and one enormous eye looking in."""
    T = dur(19); a = pose("demara", 0, -1.6, 0, t, lean=(20, 0, 0), head=(-14, 0, 12 * math.sin(t * 6 + .4)), sway=1.2); a.hand("R", (.26, .10, .70), (1, -.8, -.2), (-.25, .9, .3), (.1, .3, -1), (10, 64, 72, 78), 0, (22, 18)); a.done(); h = a.p.P["head"]; e = h + V3(.55, .55, 1.7); cam = cam_(e + V3(.4 - 1.2 * t, .2, lerp(8.4, 4.7, ease(t, 0, T))), e + V3(-.35, -.1, 0), 46, t, 9 - 22 * t, .2, .6); R, U, F = cam.R[0], cam.R[1], nrm(e - cam.pos)
    U = np.cross(R, F) if np.dot(U, V3(0, 1, 0)) < 0 else U; op = 1.0 + .05 * math.sin(t * 9); P = lambda x, y, z: cam.pos + R * x + U * y + F * z
    n = 48; V = []; [V.extend([P(.80 * math.cos(q) * r, 1.22 * op * math.sin(q) * r, 3.6 - .5 * (r > 1)) for r in (1., 5.)]) for q in np.linspace(0, 2 * np.pi, n, endpoint=False)]; T_ = [x for i in range(n) for x in ([2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1], [2 * i, 2 * ((i + 1) % n) + 1, 2 * ((i + 1) % n)])]; lip = Mesh(np.array(V), np.array(T_), np.full(len(T_), ID["gum_"]), "prop", two_sided=True); W_ = np.stack([R, U, -F], 1); o = [lip]
    for s in (1, -1):
        for i in range(5): x = (i - 2) * .35; y = s * (1.20 - .09 * (i - 2) ** 2) * op; o += tooth(P(x, y - s * .02, 3.35), W_ @ euler(0, 0, 0 if s < 0 else 180) @ euler(0, 0, (i - 2) * 9), .225, (s, i) == (-1, 3))
    o += [lathe([(0, -.1), (.42, -.1), (.5, .1), (.38, .24), (0, .30)], "tong_", P(0, -1.32 * op, 3.0), "horn", 26, R=W_)]
    ex = dict(pop=(.9, .25), squint=(0, .5), brow=.10, arch=(.6, 0), look=(-.1 + .15 * math.sin(t * 9), -.05), open=.15); return scene(cam, sickbay(), [Who("demara", a, ex, t), Obj(o, shadow=False)], t, focus=10)

def _needles(t, a, small, big):
    o = []
    for S, P, k, col in (("R", small, .55, 0), ("L", big, 1.15, 0)):
        if P is not None: held(a, S, P, V3(0, -1, .15), V3(0, 0, -1) if k > 1 else V3(0, .1, -1), **(dict(curl=(52, 58, 62, 66)) if k > 1 else {})); o += syringe(P + V3(0, .4 * k, 0), V3(-.05 if S == "R" else .05, 1, .06), k, up=V3(0, 0, 1))
    return o
@shot(20)
def s20(t, c):
    """The small needle, or the big one? He has no idea."""
    T = dur(20); u = ease(t, .85, 1.05) - ease(t, 1.62, 1.80) + ease(t, 2.05, 2.2); a = pose("demara", 0, 0, 0, t, lean=(3, 0, 0), head=(-1, -20 + 40 * u, -6 + 12 * u), sway=1.3); s_ = V3(-3.3, 3.8 + .7 * (1 - u) + .1 * math.sin(t * 11), 3.2); b = V3(3.4, 2.6 + .9 * u + .1 * math.sin(t * 10 + 1), 3.2); it = _needles(t, a, s_, b); a.done(); h = a.p.P["head"]
    ex = blink(dict(knit=-.75, brow=.08, look=(-.8 + 1.6 * u, .02), smile=-.35, open=.12 + .12 * u, sweat=1., pop=(.3 * u, .5 * u), lid=.05, crease=.6), t, .86, 1.64); foc = h + V3(0, -1.2, 1); cam = orb(t, T, foc + V3(-.5, 0, 0), foc + V3(.4, .2, 0), 21., 18., -14, 12, -.8, 1.0, 40, 6, -6)
    return scene(cam, sickbay(), [Who("demara", a, ex, t, extra=it), lamp(t, (0, 15.7, -6), 3., 1.8)], t, focus=16, post=lambda im, cam: glint(im, cam, needle(b, V3(.05, 1, .06), 1.15, V3(0, 0, 1)), math.exp(-((t - 1.43) / .08) ** 2), .9))

@shot(21)
def s21(t, c):
    """He guesses: the big one. The small one goes over his shoulder and off the assistant's head."""
    T = dur(21); hit = 41.6 - start(21); toss = ease(t, .50, .68); u = t - hit; a = pose("demara", -1.6, 1.5, 8, t, 1, lean=(2 - 6 * toss, 0, 0), head=(-4, 8, 5)); b_ = V3(1.5, 2.6 + 1.2 * ease(t, .4, .75) + .08 * math.sin(t * 12), 5.0); it = _needles(t, a, None, b_); a.hand("R", tuple(lerp((.22, -.05, .60), (.30, .42, -.05), toss)), (1, -.4, -.2), tuple(lerp((-.1, 1, .2), (.1, .9, -.6), toss)), (.1, .3, -1), tuple(np.array([60, 66, 70, 72]) * (1 - toss) + 8), 4 + 8 * toss, (20, 10)); a.done(); h = a.p.P["head"]
    b = pose("aide", 6.4, -2.5, -20, t, 2, lean=(-2, 0, 0), head=(-4 + 14 * spring(u, 5, 7) * (u > 0), -8, -6)); [b.hand(q, (.10, -.30, .42), (1, -.6, -.5), (-.55, .75, .3), (-.8, -.1, -.4), (50, 56, 60, 64), 2, (18, 8)) for q in "LR"]; b.done(); g = b.p.P["head"]; gulp = ease(t, .7, .85) - ease(t, .95, 1.1)
    exb = mix(dict(look=(-.7, .2), pop=(.5, .5), knit=-.9, brow=.10, open=.04, smile=-.6 - .3 * gulp, sweat=1.), dict(squint=(.95, .95), knit=-.9, open=.35, teeth=.8, wide=.8, smile=-.5), ease(u, 0, .05) - ease(u, .3, .4)); ta = V3(-3.6, h[1] + 1.2, 1.); tb = g + V3(0, 2.55, .4); fl = np.clip((t - .62) / (hit - .62), 0, 1); s = ta + (tb - ta) * fl + V3(0, 7.5 * fl * (1 - fl) * 1.5, 0) + (V3(3.6, 2 - 24 * u, 2.) * u * 3 if u > 0 else 0); it2 = [Obj(syringe(s, V3(math.cos(t * 17), math.sin(t * 17), .2), .55, up=V3(0, 0, 1)), shadow=False)] if .55 < t else []
    j = .22 * math.exp(-max(u, 0) * 8) * math.sin(max(u, 0) * 60) * (u > 0); cam = orb(t, T, V3(1.2, h[1] - 1.4, 0), V3(1.6, h[1] - 1.0, 0), 22.5, 19.5, 8, -8, .6, .8, 42, -5, 5); cam.pos = cam.pos + V3(0, j, 0); return scene(cam, sickbay(), [Who("demara", a, blink(dict(SMUG, smile=.7, look=(.6, .25), lid=.2), t, .34), t, extra=it), Who("aide", b, blink(exb, t, .6), t)] + it2, t, focus=17)

@shot(22)
def s22(t, c):
    """A foot on the chair, both fists on the pliers. Pop."""
    T = dur(22); hit = 42.5 - start(22); u = t - hit; go = ease(u, 0, .10) if u > 0 else 0; st = ease(t, 0, hit); sh = .10 * math.sin(t * 70) * (1 - go); q = sit("captain_sore", 3.6, -1.6, -52, t, 5.2, -8 - 10 * go, (-14 - 14 * go, 0, 3 * math.sin(t * 60) * (1 - go))); [q.hand(S_, (.34, -.70, .30), (1, 0, -.6), (0, -.6, .9), (0, 1, .4), (60, 66, 70, 74), 1, (30, 16)) for S_ in "LR"]; q.done(); g = q.p.P["head"]; m = q.p.at("head", (.1, -.75, 2.1)); D_ = nrm(m - V3(-5.2, 3.2, 3.4)); back = V3(-2.6, 1.3, .8) * go
    a = Act(actor("demara"), -4.6 - .9 * go, 2.0 + .4 * go, 104); a.torso(0, .8, 0, (0, 0, 0), (-10 - 12 * st - 10 * go, 0, 0), (12, 0, 0)); a.foot("R", w=V3(-3.4 - go, G + .5, 4.2), pitch=0, pole=(.3, 1, .8)).foot("L", w=V3(.6 - 1.6 * go, G + 4.2 + 1.5 * go, 1.2), pitch=-24, pole=(.2, 1, .6)); P = m - D_ * 4.3 + V3(sh, sh * .5, 0) + back; held(a, "R", P - D_ * .7, D_, V3(0, .5, 1)); held(a, "L", P - D_ * 2.0 + V3(0, .2, 0), D_, V3(0, 1, .2)); a.done(); h = a.p.P["head"]; tip_ = P + D_ * 3.6
    exq = mix(dict(squint=(.9, .9), open=.75, wide=.6, teeth=.3, knit=-1., sweat=1., tear=.5, throb=1.), dict(pop=(1., 1.), open=.9, round=.5, brow=.16, throb=0., knit=-.6), go); exa = mix(dict(knit=.9, squint=(.6, .6), teeth=1., open=.18, wide=1.1, sweat=1.), dict(pop=(.8, .8), brow=.14, open=.5, smile=.5, look=(.5, 0)), go)
    it = [Obj(chair(3.6, -1.6, -52), group="q"), Who("captain_sore", q, exq, t, group="q"), Who("demara", a, exa, t, extra=pliers(P, D_, .6, .95, up=V3(0, 0, 1)) + tooth(tip_ - D_ * .1 + V3(0, -.2, 0), euler(0, 30, 160), .55 * (1 if u > 0 else .01)))] + ([Obj(bits(u, m, 9, "foam", 11., 5, 5., 22., .22), shadow=False)] if u > 0 else [])
    k = Zoom(u) if u > 0 else Zoom(-1); cam = orb(t, T, V3(-.6, 2.4, 0), V3(-.2, 3.4, 0), 24., 20., 12, -8, 1.2, .8, 42, -7, 5, .3); J = k.jolt(t) if u > 0 else 0; cam.pos = cam.pos + J; return scene(cam, sickbay(), it, t, focus=20)

@shot(23)
def s23(t, c):
    """Next morning the captain beams, one tooth short, and nearly pumps his arm off."""
    T = dur(23); pump = math.sin(t * 15); Wd = V3(-.6, 2.2 + .65 * pump, 1.9); a = pose("demara", -4.0, 0, 58, t, 0, lean=(3 + 3 * pump, 0, 0), head=(0 + 6 * math.sin(t * 15 - .8), -30, 0), drop=.18 * (1 - pump) / 2); b = pose("captain", 3.7, .4, -40, t, 2, lean=(13, 0, 0), head=(2 - 6 * ease(t, .9, 1.2), 14, 4 * math.sin(t * 7)))
    a.hand("R", (0, 0, 0), (1, -.9, -.4), (.05, .12, 1), (.95, .1, .1), (40, 46, 50, 54), 1, (22, 26), w=Wd + V3(-1.15, 0, -.1)); b.hand("R", (0, 0, 0), (1, -.9, -.4), (.05, .12, 1), (.95, .1, .1), (52, 58, 62, 66), 1, (26, 30), w=Wd + V3(1.05, .05, .1)); a.hand("L", (.36, -.40, .50), (1, -.5, -.4), (.35, .9, .3), (.2, .1, -1), (10, 14, 18, 24), 12, (8, 4)); b.hand("L", (0, 0, 0), (1, .2, -.4), (-.6, -.2, .8), (.3, 1, .2), (14, 18, 22, 28), 7, (12, 6), w=a.shoulder("R") + V3(.9, .9, 1.2)) if False else b.hand("L", (.40, .28, .42), (1, -.4, -.2), (.2, 1, -.1), (.1, .2, -1), (8, 12, 16, 20), 10, (6, 2)); a.done(); b.done(); h, g = a.p.P["head"], b.p.P["head"]
    exb = blink(dict(smile=1., teeth=1., open=.42, wide=1.05, lid=.10, squint=(.18, .18), brow=.06, look=(-.45, -.2)), t, 1.3); exa = blink(dict(GRIN, knit=-.6, look=(.5 + .1 * pump, .35), sweat=1., pop=(.3, .3)), t, .5, 1.6); cam = cam_(V3(*path(t, (0, -4.5, 5., 19.5), (T * .5, .6, 6.2, 19.), (T, 3.2, 7.2, 17.))), V3(*path(t, (0, .2, 4.8, 0), (T, .9, 5.9, 0))), 42, t, float(path(t, (0, 5.), (T, -5.))[0]), .5, 0.); return scene(cam, deck(), [Obj(rail()), Who("demara", a, exa, t), Who("captain", b, exb, t, extra=[gap(b.p)])], t, focus=18, light=(-.45, .8, .45))

@shot(24)
def s24(t, c):
    """Then the wounded arrive, over the rail, on the run."""
    T = dur(24); d = 11.5 * t; z0 = -11.; li = 2.6 * (1 - ease(t, 0, .45)); bob = .25 * abs(math.sin(t * 11)); zz = z0 + d; y = .55 + li + bob; it = []
    f = walk(actor("tar1"), d, 0, z0 + 7.5, 0, 6.2, lean=12, head=(-6, 12 * math.sin(t * 5), 0)); b = walk(actor("tar2"), d + 3, 0, z0 - 11.0, 0, 6.2, lean=8, head=(-4, -6, 0))
    for q, zf in ((f, 5.0), (b, -7.0)):
        for S, s in (("L", 1), ("R", -1)): held(q, S, V3(s * 2.5, y, zz + zf), V3(0, 0, 1), V3(s, .1, 0))
        q.done()
    p = supine("hurt2", 0, y + .1, zz + 3.4, 0, t, 12, (26, 16 * math.sin(t * 6), 0), (.3, .1)); p.hand("L", (.02, -.02, .62), (1, -.2, -.2), (-1, .2, .1), (0, .3, 1), (20, 24, 28, 34), 5, (14, 6)); p.hand("R", (.46, .30 + .1 * math.sin(t * 13), .30), (1, 0, -.2), (.5, .8, .2), (.1, -.1, 1), (14, 18, 24, 30), 9, (8, 4)); p.done()
    w = walk(actor("hurt1"), 7 * t + 2, -8.4, -9, -10, 5, lean=16, head=(8, -12, 9)); w.hand("R", (-.05, -.28, .38), (1, -.7, -.2), (-1, .1, .1), (0, .2, -1), (24, 28, 32, 36), 4, (16, 8)); rest_arms(w, t, 0, "L"); w.done(); pass
    ex = lambda **k: blink(dict(dict(knit=-.8, open=.45, wide=.4, teeth=.4, sweat=1.), **k), t, .5 + len(k) * .2); it += [Who("tar1", f, ex(look=(0, -.2)), t), Obj(stretcher((0, y, zz - 1.0), 0, 17.5, 5.0), group="s"), Who("hurt2", p, ex(squint=(.6, .6), open=.6, tear=.5), t, group="s"), Who("tar2", b, ex(knit=.5), t), Who("hurt1", w, ex(squint=(.4, .4), smile=-.5), t)] 
    cam = cam_(V3(*path(t, (0, 6.5, 10.5, 14), (T, 13.0, 12.6, 20.))), V3(-.6, lerp(2.6, 1.6, t / T), zz + .6), 48, t, float(path(t, (0, -8.), (T, 5.))[0]), .8, 1.4); return scene(cam, deck(), it + [Obj(rail())], t, focus=22, light=(-.45, .8, .45))

@shot(25)
def s25(t, c):
    """Six faces turn at once."""
    T = dur(25); hit = said(129, 25); it = []
    for i, (n, x, z, l, y) in enumerate((("hurt1", -2.9, 2.4, -2.6, 1), ("aide", 3.0, 2.8, -1.4, -1), ("tar1", 0, -1.2, .4, 1), ("tar3", -5.4, -3.8, 1.6, 1), ("tar2", 5.2, -3.4, 1.0, -1), ("hurt3", .4, -6.6, 3.6, -1))):
        u = ease(t, hit + .015 * i, hit + .13 + .015 * i); a = pose(n, x, z, y * 38 * (1 - u) - x * 1.6, t, i * 1.4, lean=(4 + 4 * u, 0, 0), head=(12 * (1 - u) - 4, y * 44 * (1 - u), (3 - i) * 2), lift=l); rest_arms(a, t, i); a.done(); it.append(Who(n, a, blink(mix(dict(look=(y * .5, -.4), knit=-.3, lid=.15), dict(pop=(.55, .55), brow=.11, knit=-.55, open=.10, look=(0, .05), smile=-.2), u), t, .35 + .06 * i), t))
    k = ease(t, hit, hit + .15); cam = cam_(V3(*path(t, (0, -4., 7.8, 21.5), (hit, -1.6, 7.6, 20.), (hit + .16, 0., 7.6, 20.5), (T, .8, 7.4, 18.))), V3(0, 5.6, 0), 48, t, float(path(t, (0, -5.), (hit, -2.), (T, 4.))[0]), .5); return scene(cam, sickbay(), it, t, focus=18)

@shot(26)
def s26(t, c):
    """The doctor nods, slowly, like a man who has a plan."""
    T = dur(26); nod = math.sin(t * 8.5); a = pose("demara", 0, 0, 6 - 10 * t / T, t, lean=(3, 0, 0), head=(5 + 9 * nod, 0, 3)); chin_hand(a, "R"); a.done(); h = a.p.P["head"]; ex = blink(dict(CALM, knit=.35, lid=.34, look=(0, -.05), sweat=1., smile=-.05, crease=.5), t, .42); cam = orb(t, T, h + V3(.2, -.6, 0), h + V3(0, -.2, 0), 14., 9.8, 22, -4, -.6, .3, 38, 6, -4); return scene(cam, sickbay(), [Who("demara", a, ex, t)], t, focus=12)

@shot(27)
def s27(t, c):
    """...for a book. He tiptoes out. The man on the stretcher sees him go."""
    T = dur(27); hit = 49.95 - start(27); u = t - hit
    if u < 0:
        a = walk(actor("demara"), 7.5 * t + .6, -5.0, 1, 74, 4.4, lean=16, head=(-6, -50 + 8 * math.sin(t * 9), 0)); lif = abs(math.sin(t * 13)); [a.hand(q, (.20, .02 + .08 * math.sin(t * 13 + (q == "L") * 3), .50), (1, -.4, -.5), (.1, .15, 1), (0, 1, .1), (26, 32, 38, 44), 5, (14, 6)) for q in "LR"]; a.done(); h = a.p.P["head"]; ex = blink(dict(smile=.55, teeth=.8, wide=1.1, open=.05, look=(-.75, .05), knit=-.8, brow=.08, sweat=1.), t, .3)
        cam = cam_(V3(*path(t, (0, -1., 5.6, 18.5), (hit, 4.8, 5.4, 17.))), V3(h[0] - .5, 3.8, 0), 42, t, float(path(t, (0, 5.), (hit, -6.))[0]), .5); return scene(cam, sickbay(), [Who("demara", a, ex, t)], t, focus=18)
    a = supine("hurt2", 1.6, G + 7.2, 4., 90, t, 36, (10, -46 + 3 * math.sin(t * 6), 6), (.2, 0)); a.hand("L", (.12, .10, .60), (1, -.2, -.3), (.1, 1, .1), (.2, .1, -1), (12, 16, 22, 28), 9, (10, 4)); a.hand("R", (.36, -.5, .3), (1, 0, -.4), (0, -.6, .9), (0, 1, .3), (40, 46, 50, 54), 3, (18, 8)); a.done(); h = a.p.P["head"]; z = Zoom(u); J = z.jolt(t); j = .1 * math.sin(t * 44); foc = h + V3(.5, .1, 0); D_ = nrm(a.p.Rg["head"] @ V3(0, 0, 1) + V3(.1, .1, .55)); cam = cam_(foc + D_ * z.dist(20, 8.6) + J, foc + J * .5, 38, t, 12 * z.k - 5 * z.u + 3 * z.sh * math.sin(t * 50))
    return scene(cam, sickbay(), [Obj(optable(2.6, 4.), group="t"), Who("hurt2", a, blink(dict(SHOCK, look=(.35 + j * .5, .1), open=.85), t, hit + .7), t, group="t")], t, focus=12, bg=lambda cm: burst_bg(sickbay().render(cm, t=t, focus=12), t, z.k, .55, "#8c2f3c", "#f6b98a"))

@shot(28)
def s28(t, c):
    """The cabin door slams. The calm face falls off."""
    T = dur(28); hit = 51.3 - start(28); u = t - hit; k = ease(t, .0, hit); sp = spring(u, 5, 6) if u > 0 else 0; a = Act(actor("demara"), 0, lerp(23.5, 19.6, k), 180 + 60 * (1 - k)); w = t * 22; a.torso(.12 * math.sin(w) * (u > 0), .35 + .3 * sp + .8 * ease(u, .5, 1.5), 0, (0, 0, 0), (-6 - 5 * sp, 0, 1.5 * math.sin(w)), (3 - 8 * sp, 16 * math.sin(t * 5) * ease(u, .5, .7), 2 * math.sin(w * .7))); a.stand(.3)
    for S in "LR": a.hand(S, tuple(lerp((.30, -.30, .5), (.72, -.42 + (.10 if S == "L" else -.02), -.12), k)), (1, -.2, -.5), (.75, .55 if S == "L" else -.1, -.1), (.1, .1, 1), (4, 7, 11, 16), 14, (2, 0))
    a.done(); h = a.p.P["head"]; ex = mix(dict(CALM, sweat=1.), dict(PANIC, look=(.35 * math.sin(t * 9), 0), open=.35 + .35 * abs(math.sin(t * 8.5))), ease(u, .02, .10)); j = .8 * math.exp(-max(u, 0) * 7) * math.sin(max(u, 0) * 55) * (u > 0)
    cam = cam_(V3(*path(t, (0, -3.4, 4., -1.), (hit, -1.6, 4.6, .5), (T, 1.4, 7.0, 8.2))) + V3(j * .5, j, 0), V3(0, lerp(2.4, h[1] - .6, ease(t, hit, T)), 19), 44, t, float(path(t, (0, -7.), (hit, -2.), (T, 7.))[0]), .55); return scene(cam, cabin(), [Who("demara", a, blink(ex, t, .95), t), lamp(t, (0, 14.7, 13), 3.6, 1.8)], t, focus=16)

def _reader(t, dy=0., **k):
    a = Act(actor("demara"), 0, -5.2, 0); a.torso(.1 * math.sin(t * 5), .8 + dy, 0, (0, 0, 0), (20, 0, 0), (12 + 2 * math.sin(t * 9), 0, 0)); a.stand(.3); return a
DESK = lambda: [box((0, G, 0), (17, 7.1, 7.2), "woodl"), box((0, G + 7.1, 0), (18, .65, 8.4), "woodl")]
@shot(29)
def s29(t, c):
    """A surgery textbook, dropped open on the desk."""
    T = dur(29); hit = 53.9 - start(29); u = t - hit; top = G + 7.75; f = ease(t, .55, hit) ** 1.6; y = lerp(top + 3.4, top + .25, f); op = ease(t, .8, hit + .03); sp = .5 * spring(u, 5, 7) if u > 0 else 0; a = _reader(t, .5 * ease(u, 0, .2)); B = V3(0, y, .9 + 1.6 * f); R = euler(-90 + 34 * (1 - f), 0, 0) @ euler(0, 0, 180 + 5 * (1 - f)) @ euler(0, 74 * (1 - op), 0); B = B + V3(2.4 * (1 - op), 0, 0); bk, pr = book(B, R, .72, max(.02, op), t=t, flips=[u * 2.4] if u > 0 else ())
    for S, s in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.2, -.4), tuple(lerp((-.6, -.2, .8), (.15, .05, 1), op)), (0, 1, .1) if u > 0 else (.8, .3, .2), 34 - 24 * op, 5 + 8 * op, (20, 8), w=lerp(B + R @ V3(-s * (1.1 + 4.6 * op), 1.0, 3.0 * (1 - op) + .6) * .72, V3(s * 6.6, top + .65, -.8), ease(u, .02, .15)))
    a.done(); h = a.p.P["head"]; ex = blink(mix(dict(PANIC, look=(0, -.6), open=.2), dict(pop=(.9, .9), brow=.13, look=(0, -.75), open=.5, round=.4, sweat=1., knit=-.8), ease(u, .02, .12)), t, .5); j = .9 * math.exp(-max(u, 0) * 7) * math.sin(max(u, 0) * 55) * (u > 0)
    cam = cam_(V3(*path(t, (0, -5., 9.5, 17.), (hit, 1., 8.6, 15.), (T, 3.4, 8.8, 12.2))) + V3(0, j, 0), V3(0, lerp(2.8, 2.4, t / T), -.5), 46, t, float(path(t, (0, -6.), (T, 5.))[0]), .4)
    return scene(cam, cabin(), [Obj(DESK(), group="k"), Who("demara", a, ex, t, group="k"), Obj(bk, marks=printed(*pr), group="k", shadow=False), lamp(t, (3.6, 14.7, -4), 3.2, 1.8)], t, focus=15)

@shot(30)
def s30(t, c):
    """And reads. Fast."""
    T = dur(30); top = G + 7.75; a = _reader(t, .9); ph = t * 11; B = V3(0, top + .4, 2.2); bk, pr = book(B, euler(-88, 0, 0) @ euler(0, 0, 180), .50, .92, t=t, flips=[(ph + i / 4) % 1 for i in range(4)]); [a.hand(S, (0, 0, 0), (1, -.3, -.4), (-.3, .3, 1), (.2, 1, -.2), (20, 26, 32, 38), 7, (20, 10), w=B + V3(s * 4.0, .5 + .5 * math.sin(t * 24 + s), -.8)) for S, s in (("L", 1), ("R", -1))]; a.done(); h = a.p.P["head"]; r = np.random.default_rng(8); fly, fp = [], []
    for i in range(9): v = (t * 1.5 + i / 9) % 1; x = (-1) ** i * r.uniform(3.4, 7.5); m = card((x * (.55 + .7 * v), B[1] + 15 * v, -1. - 6 * r.uniform(0, 1)), 3.4, 4.7, euler(60 * math.sin(t * 6 + i), 60 * math.cos(t * 5 + i * 2), t * 200 * (-1) ** i), .5, .1, t); fly.append(m); fp.append((m, book_tex(i % 2)))
    sw = math.sin(t * 20); ex = dict(look=(.75 * sw, -.45), pop=(.5, .5), knit=.5, brow=.03, open=.15 + .12 * abs(math.sin(t * 17)), sweat=1.); cam = orb(t, T, h + V3(0, -2.2, 1), h + V3(0, -1.4, 1), 18., 13.4, -18, 14, 4.2, 3.4, 42, 7, -8); far = [i for i, m in enumerate(fly) if m.V[:, 2].mean() < h[2] + 2.2]
    return scene(cam, cabin(), [Obj(DESK(), group="k"), Who("demara", a, ex, t, group="k"), Obj(bk, marks=printed(*pr), group="k", shadow=False), Obj(fly, marks=printed(*fp), shadow=False)], t, focus=13, post=lambda im, cam: smear(glint(glint(im, cam, h + V3(-.75, .85, 2.2), max(0, math.sin(t * 13)) ** 4, .7), cam, h + V3(.85, .85, 2.2), max(0, math.sin(t * 13 - .5)) ** 4, .7), 0, 5 * abs(sw)))

@shot(31)
def s31(t, c):
    """A breath. His hand comes down over his face like a blind, and the calm one is underneath."""
    T = dur(31); u = ease(t, .16, .50); a = pose("demara", 0, 0, 0, t, lean=(-3 + 5 * u, 0, 0), head=(-8 + 10 * u, 0, 0), drop=-.35 * (1 - u) + .1); a.done(); h = a.p.P["head"].copy(); a = pose("demara", 0, 0, 0, t, lean=(-3 + 5 * u, 0, 0), head=(-8 + 10 * u, 0, 0), drop=-.35 * (1 - u) + .1); y = lerp(3.0, -3.8, u); a.hand("R", (0, 0, 0), (1, -.6, .1), (-.95, .28, 0), (0, .1, 1), (3, 5, 7, 10), 3, (12, 4), w=h + V3(-1.9, y, 3.4)); rest_arms(a, t, 0, "L"); a.done(); h = a.p.P["head"]
    ex = mix(dict(PANIC, open=.3), CALM, ease(t, .28, .40)); cam = orb(t, T, h + V3(0, -.3, 0), h + V3(0, -.5, 0), 13., 10.4, 10, -6, .2, .4, 40, -5, 4); return scene(cam, cabin(), [Who("demara", a, ex, t)], t, focus=12)

@shot(32)
def s32(t, c):
    """The hand shakes, closes on the knife, and stops shaking."""
    T = dur(32); cl = ease(t, .42, .58); up = ease(t, .62, .98); sh = (1 - cl) * .16; P = lerp(V3(-2.2, 2.2, 4.3), V3(-.9, 3.9, 6.0), up) + V3(math.sin(t * 75), math.sin(t * 61 + 1), 0) * sh; f = nrm(lerp(V3(.9, .25, .3), V3(.35, 1, .1), up)); a = pose("demara_mask", 0, 0, 10, t, lean=(8, 0, 0), head=(6 - 6 * up, 0, 0), sway=.5); K = lerp(V3(-2.2, 1.55, 4.6), P, cl)
    if cl < .5: a.hand("R", (0, 0, 0), (1, -.3, -.3), (.55, -.2, .8), (0, 1, .1), (14, 20, 26, 32), 10, (10, 4), w=P + V3(-1.2, .7, -.8))
    else: held(a, "R", P, f, V3(-.7, 0, .7))
    a.hand("L", (.30, -.62, .4)); a.done(); h = a.p.P["head"]; ex = blink(dict(knit=.35 * cl - .6 * (1 - cl), lid=.12 + .16 * cl, look=(-.25, -.5 + .4 * up), sweat=1. - .5 * cl), t, .30); tray = [box((-2.2, 1.0, 5.1), (6.6, .3, 3.0), "steel"), box((-2.2, G, 5.1), (.6, 9.3, .6), "steel_d")]
    cam = cam_(V3(*path(t, (0, 3.6, 9.0, 15.2), (.5, 1.8, 8.0, 14.4), (T, -1.6, 4.8, 17.6))), lerp(V3(-1.6, 2.4, 4), lerp(h, P, .5) + V3(0, .6, 0), up), 40, t, float(path(t, (0, 8.), (T, -5.))[0]), .35); return scene(cam, sickbay(), [Obj(tray), Who("demara_mask", a, ex, t, extra=scalpel(K if cl < .5 else P + f * .9, f, V3(0, 0, 1)))], t, focus=11, post=lambda im, cam: glint(im, cam, tip(P + f * .9, f, V3(0, 0, 1)), math.exp(-((t - 1.0) / .07) ** 2)))

@shot(33)
def s33(t, c):
    """Morning. The assistant pulls the curtain, and the light comes in."""
    T = dur(33); op = ease(t, .15, .85); a = pose("aide", -12.6 + 7.4 * op, -10.4, 150 - 115 * ease(t, .75, 1.05), t, lean=(0, 0, 0), head=(-8, 30 * (1 - op) - 14, 0)); xc = -16 + 10.0 * op; go = ease(t, .74, 1.10); rl = a.shoulder("R") + a.F @ V3(-1.2, -1.6, 3.2); a.hand("R", (0, 0, 0), (1, -.4, -.2), tuple(lerp((0, .8, .6), (.1, .9, .3), go)), tuple(lerp((.9, .1, -.2), (.4, .2, -1), go)), tuple(lerp((60, 66, 70, 72), (10, 14, 20, 26), go)), 1 + 8 * go, tuple(lerp((30, 14), (8, 4), go)), w=lerp(V3(xc + 1.0, 6.4, -13.0), rl, go)); a.hand("L", (.26, -.86, .12), (1, -.2, -.8), (0, -1, .2), (1, .1, .1), (12, 16, 22, 28), 4, (14, 6)); a.done(); h = a.p.P["head"]; ex = blink(mix(dict(lid=.4, look=(-.3, .3)), dict(smile=.9, teeth=.9, open=.3, brow=.10, wide=.9, look=(.2, 0)), ease(t, .8, 1.0)), t, .7)
    cur = [curtain(-16.5, -4.4, G + 3.5, 15.2, -13.6, t, 8, "aqua", op * .82), rod((-17, 15.4, -13.6), (-3.6, 15.4, -13.6), .22, "brassc")]; cam = cam_(V3(*path(t, (0, -13., 4.4, 9.5), (T, -4.2, 5.8, 7.))), V3(*path(t, (0, -10.5, 4.6, -12), (T, -6.0, 4.6, -11))), 44, t, float(path(t, (0, -6.), (T, 4.))[0]), .5)
    def lightin(im, cam):
        g = np.linspace(1, .15, im.shape[1], dtype=np.float32)[None, :, None]; return np.clip(im * (1 + .12 * op * g) + np.array((.02, .09, .15), np.float32) * op * g * .75, 0, 1)
    return scene(cam, sickbay(), [Obj(cur, shadow=False), Who("aide", a, ex, t)], t, focus=17, out="dawn", post=lightin)

@shot(34)
def s34(t, c):
    """Every one of them alive."""
    T = dur(34); hit = 59.73 - start(34); j = ease(t, hit - .12, hit + .12); it = []
    for i, (n, x, z, l, S) in enumerate((("hurt1", -4.3, 3.0, -2.6, "L"), ("hurt3", 4.3, 2.8, -3.2, "R"), ("hurt2", 5.6, -4.6, 1.6, "L"), ("tar1", -5.8, -5.0, 2.4, "R"))):
        hop = .9 * abs(math.sin((t - hit) * 7.5 + i)) * j; a = pose(n, x, z, -x * 3, t, i * 1.3, lean=(-3 * j, 0, 0), head=(-4 * j, 0, 5 * math.sin(t * 7 + i) * j), lift=l + hop * .5); thumb_up(a, S, tuple(lerp((.25, -.65, .4), ((.12 if i > 1 else -.02), (.26 if i > 1 else .04) + .10 * math.sin(t * 14 + i), .62), j))); a.hand("L" if S == "R" else "R", tuple(lerp((.2, -.88, .1), (.42, .80, .15), j if i > 1 else 0)), (1, -.2, -.2), tuple(lerp((0, -1, .2), (.1, 1, .1), j if i > 1 else 0)), (.2, .1, -1), 62 if i > 1 else 18, 3, (28, 14)); a.done(); it.append(Who(n, a, blink(mix(dict(smile=.3, lid=.3), dict(JOY, look=(-.02 * x, 0)), j), t, .5 + .2 * i, 1.4 + .13 * i), t))
    d = pose("demara", 0, -1.6, 0, t, 2, lift=2.2, lean=(-2, 0, 0), head=(4 - 10 * j, 0, 4 * math.sin(t * 4)), drop=-.2 * j); [d.hand(S, tuple(lerp((.10, -.35, .40), (.55, .42, .40), j)), (1, -.6, -.3), tuple(lerp((-.7, .6, .2), (.4, .9, .15), j)), (.1, .2, -1), (6, 9, 13, 18), 12, (4, 2)) for S in "LR"]; d.done(); h = d.p.P["head"]; ex = blink(mix(dict(knit=-.8, look=(-.5, 0), sweat=1., smile=-.2), dict(pop=(.3, .3), brow=.13, knit=-.35, smile=.95, teeth=.9, open=.45, wide=.9, tear=.5, look=(0, .15)), j), t, .4, 1.55)
    cam = cam_(V3(*path(t, (0, -5., 7.6, 19.), (hit, -2., 7.4, 21.), (T, 2.4, 7.0, 24.))), V3(0, 5.6, 0), 46, t, float(path(t, (0, -5.), (T, 4.))[0]), .55); return scene(cam, sickbay(), it + [Who("demara", d, ex, t)], t, focus=20, out="dawn")
