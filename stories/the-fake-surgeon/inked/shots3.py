"""Shots 35 to 46: famous, found out, thrown out, and back to the table."""
from shots2 import *
def kitchen_top(): return G + 7.45

def paper(at, R, k=1., t=0., bend=.6, wave=.05, back=False): m = card(at, 7.2 * k, 9.6 * k, R, bend, wave, t); return m, (m, newsback_tex() if back else news_tex())
@shot(35)
def s35(t, c):
    """Papers spin up out of the presses, and one stops in our face."""
    T = dur(35); hit = said(168, 35) + .05; it, pr = [], []; r = np.random.default_rng(6)
    for i in range(7):
        v = (t * .75 + i / 7) % 1; x = (-1) ** i * r.uniform(3.2, 7); m, p = paper((x * (.6 + .6 * v), -13 + 27 * v, -5 - 5 * r.uniform(0, 1)), euler(20 * math.sin(t * 5 + i), 30 * math.cos(t * 4 + i), t * 330 * (-1) ** i + i * 50), .62, t); it.append(Obj([m], marks=printed(p), shadow=False))
    u = ease(t, .10, hit); u = u ** 1.4; spin = 1080 * (1 - ease(t, .10, hit)); z = lerp(-26, 9.6, u); w = t - hit; sq = .30 * math.exp(-max(w, 0) * 6) * math.sin(max(w, 0) * 24) * (w > 0); lv = ease(t, T - .16, T + .1); m, p = paper((.0 + .3 * math.sin(t * 3), .3 - 2 * lv, z + 1.6 * max(w, 0) + sq * 2), euler(-4 + 6 * math.sin(t * 2.2), 7 * math.sin(t * 2.6), spin - 4 + 4 * math.sin(t * 2.)), .90, t, .35, .06); it.append(Obj([m], marks=printed(p), shadow=False))
    cam = orb(t, T, V3(0, 0, 9), V3(0, .3, 9), 17., 16., -6, 5, .8, -.4, 42, -5, 5, .3); jolt = Zoom(w).jolt(t) * .5 if w > 0 else 0; cam.pos = cam.pos + jolt
    return scene(cam, radio(), it, t, focus=17, bg=lambda cm: burst_bg(np.ones((H, W, 3), np.float32) * np.array((.25, .55, .95), np.float32), t * 1.3, 1., .5, "#e07b2a", "#ffd66b"))

@shot(36)
def s36(t, c):
    """He reads his own headline. The blood leaves his face."""
    T = dur(36); u = ease(t, .55, .95); a = pose("demara", 0, 0, 0, t, lean=(8, 0, 0), head=(12 - 14 * u, 4 * math.sin(t * 3), 0)); R = euler(-28, 0, 3 * math.sin(t * 3)); C_ = V3(0, 1.1 - .7 * u + .06 * math.sin(t * 40) * u, 5.2); m, p = paper(C_, R @ euler(0, 180, 0), .74, t, -.5, .05, False)
    for S, s in (("L", 1), ("R", -1)): held(a, S, C_ + R @ V3(s * 2.75, .6, -.1), V3(-s * .9, .3, .2), V3(s * .5, .1, .8), curl=(58, 64, 68, 72))
    a.done(); h = a.p.P["head"]; ex = blink(mix(dict(SMUG, look=(.25 * math.sin(t * 16), -.7), smile=.7), dict(pop=(1., 1.), pupil=.45, brow=.13, knit=-1., open=.25, wide=.5, smile=-.6, look=(0, .0), sweat=1.), u), t, .42)
    w = Who("demara", a, ex, t, extra=[m], after=printed((m, mirrored(newsback_tex())))); cam = cam_(V3(*path(t, (0, 5.0, 11.4, 15.0), (.5, 2., 9.4, 15.8), (.95, .4, 7.6, 11.6), (T, -.6, 7.4, 10.4))), lerp(h + V3(0, -1.6, 0), h + V3(0, -.6, 0), u), 40, t, float(path(t, (0, -6.), (T, 5.))[0]), .4); w.kw = dict(tone=pale(u)); return scene(cam, cabin(), [w], t, focus=13)

TABLE2 = lambda: Obj(round_table(0, 3, 8.4, 6.6) if False else round_table(0, 3), group="k")
@shot(37)
def s37(t, c):
    """In Canada the paper slaps down beside somebody's breakfast."""
    T = dur(37); hit = .38; u = t - hit; f = ease(t, 0, hit) ** 1.7; top = kitchen_top(); y = lerp(top + 11, top + .22, f); sp = max(0, .8 * math.exp(-max(u, 0) * 7) * abs(math.sin(max(u, 0) * 16))) if u > 0 else 0; m, p = paper((-.6, y, 4.2), euler(-90 + 55 * (1 - f), 0, 8 + 130 * (1 - f)), .92, t, .35 * (1 - f) + .02, .12 * (1 - f)); mg = mug((5.0, top + sp * .9, .6), 9 * math.sin(t * 28) * math.exp(-max(u, 0) * 5) * (u > 0), 1.15, "redp"); pl = plate((-5.0, top + sp * .7, -.8), 1.25)
    cam = cam_(V3(*path(t, (0, -6., 13.5, 20.), (hit, -1.5, 14.5, 17.), (T, 3.6, 13., 13.))) + V3(0, .5 * sp, 0), V3(*path(t, (0, 0, 3.5, 1.), (hit, 0, .2, 2.4), (T, -.2, -.6, 3.4))), 44, t, float(path(t, (0, -10.), (T, 7.))[0]), .4, 0.); it = [Obj(round_table(0, 3), group="k"), Obj(mg, group="k"), Obj(pl, group="k"), Obj([m], marks=printed(p), group="k"), Obj(chair(0, -7.5, 0))]; it += [Obj(bits(u, V3(5, top + 2.4, .6), 7, "coffee", 7., 2, 5., 26., .22), shadow=False)] if 0 < u < .8 else []
    return scene(cam, kitchen(), it, t, focus=19)

@shot(38)
def s38(t, c):
    """Two hands and a newspaper. Behind it, the real Doctor Cyr. The coffee goes over."""
    T = dur(38); hit = said(182, 38); u = t - hit; top = kitchen_top(); a = sit("cyr", 0, -3.6, 0, t, 5.4, 2, (0, 0, 0), feet=False); sh = .10 * math.sin(t * 55) * (u > 0); up = .9 * ease(u, 0, .12) if u > 0 else 0; C_ = V3(sh, 5.4 + .10 * math.sin(t * 4) + up * .8, .9 + up * .5); R = euler(-7, 4 * math.sin(t * 2), 2 * math.sin(t * 3) + sh * 20); m, p = paper(C_, R, .90, t, .5, .04)
    for S, s in (("L", 1), ("R", -1)): held(a, S, C_ + R @ V3(s * 3.35, -.9, -.45), V3(0, .8, .6), V3(s * .3, -.1, 1), curl=(56, 62, 66, 70))
    a.done(); tl = 88 * ease(u, .10, .42) if u > 0 else 5 * math.sin(t * 9); mx = mug((3.7, top + .1 + .9 * math.sin(math.radians(min(tl, 88))) * .9, 2.2), -tl, 1.15, "redp", tl < 40); sp = ease(u, .28, 1.0) if u > 0 else 0; pud = [lathe([(0, .02), (3.6 * sp, .02), (3.8 * sp, .08), (0, .10)], "coffee", (5.4, top + .02, 4.4), "ring", 34)] if sp > .02 else []
    if pud: pud[0].V[:, 2] = 4.4 + (pud[0].V[:, 2] - 4.4) * .8
    k = Zoom(u) if u > 0 else Zoom(-1); cam = cam_(V3(*path(t, (0, -5.0, 6.8, 21.), (hit, 0.5, 7.0, 19.5), (T, 3.4, 8.4, 18.4))), V3(*path(t, (0, .2, 3.2, 0), (hit, .6, 3.3, 0), (T, 1.1, 2.6, 1))), 44, t, float(path(t, (0, -5.), (hit, 0.), (T, 6.))[0]), .45, 0.); cam.pos = cam.pos + (k.jolt(t) * .5 if u > 0 else 0)
    return scene(cam, kitchen(), [Who("cyr", a, {}, t, extra=[m], after=printed(p)), Obj(round_table(0, 3), group="k"), Obj(mx + pud, group="k"), Obj(plate((-4.8, top, 3.4), 1.1), group="k")], t, focus=18)

@shot(39)
def s39(t, c):
    """Radio room. The strip comes chattering out, and he reads it as it comes."""
    T = dur(39); n = ease(t, 0, T * .95); a = pose("tar3", 0, 0, 0, t, lean=(9 + 4 * n, 0, 0), head=(6, 10 * math.sin(t * 7), 0)); L = 3 + 13 * n; j = .08 * math.sin(t * 90)
    f = lambda u, v: V3(*path(u, (0, 5.1, -1.6 + j, 4.4), (.25, 3.6, .3, 5.2), (.55, 0., 1.1, 5.2), (.8, -3.0, .4, 4.6), (1., -4.4, -4.6 - 2 * n, 4.4))) + V3(0, 2.9 + .85 * (v - .5) * 1.7 + .12 * math.sin(u * 20 - t * 22), .25 * math.sin(u * 9 - t * 12)); st = page(f, 60, 5); st.A = st.A * [.38, 1, 0] + [.6 - n * .55, 0, 0]
    [held(a, S, f(uu, .5) + V3(0, 0, -.3), V3(s * -.5, .8, .3), V3(s * .3, -.1, 1), curl=(54, 60, 64, 68)) for S, s, uu in (("L", 1, .38), ("R", -1, .72))]; a.done(); h = a.p.P["head"]; ex = blink(mix(dict(lid=.2, look=(.6, -.6), knit=.2), dict(pop=(.8, .8), brow=.13, look=(.5 - 1. * ((t * 2.6) % 1), -.5), open=.35 + .1 * math.sin(t * 20), knit=-.7, sweat=1.), ease(t, .55, .8)), t, .45)
    mach = [box((7.2, -2.5 + j, 4.2), (4.6, 4.4, 4.6), "poleb"), box((7.2, G, 4.2), (5.4, 5.8, 5.4), "woodk"), box((4.9, .6 + j, 4.4), (.5, 1.3, 1.6), "brassc")] + [lathe([(0, 0), (1.5, 0), (1.5, .5), (0, .5)], "brassc", (7.2, 3.0 + j, 4.2), "horn", 26, R=euler(90 * 0, 0, 0) @ euler(90, 0, t * 400))]
    cam = cam_(V3(*path(t, (0, 7., 5.4, 17.5), (T * .5, 2.4, 6.4, 16.), (T, -2.4, 8.4, 13.6))), V3(*path(t, (0, 1.8, 4.6, 2), (T, 0, h[1] - 1.7, 2))), 44, t, float(path(t, (0, 7.), (T, -5.))[0]), .45); return scene(cam, radio(), [Who("tar3", a, ex, t, extra=[st] + phones(a.p), after=printed((st, strip_tex()))), Obj(mach), lamp(t, (0, 14.7, 2.), 3.6)], t, focus=16)

@shot(40)
def s40(t, c):
    """The captain reads it. "Your surgeon is a fake." """
    T = dur(40); hit = 71.86 - start(40); u = t - hit; z = Zoom(u); k = z.k; dn = ease(u, .0, .12) if u > 0 else 0; a = pose("captain", 0, 0, 0, t, lean=(5 - 3 * dn, 0, 0), head=(8 - 9 * dn, 0, 3 * math.sin(t * 3))); C_ = V3(0, 4.3 - 2.6 * dn + .05 * math.sin(t * 9), 4.7); R = euler(-14, 3 * math.sin(t * 2), 2 * math.sin(t * 2.6)); m = card(C_, 6.2, 4.5, R, .25, .05, t); [held(a, S, C_ + R @ V3(s * 2.95, -.5, -.35), V3(-s * .2, .9, .3), V3(s * .4, -.1, .9), curl=(56, 62, 66, 70)) for S, s in (("L", 1), ("R", -1))]; a.done(); h = a.p.P["head"]
    j = .1 * math.sin(t * 44) * k; rd = -.55 + 1.1 * ((t * 1.9) % 1); ex = blink(mix(dict(lid=.15, look=(rd, -.55), knit=.2 + .3 * ease(t, .6, 1.4), brow=.0, smile=-.2), dict(SHOCK, look=(j, 0), open=.7, pupil=.45), k), t, .75, hit + .72); it = [Who("captain", a, ex, t, extra=[m], after=printed((m, wire_tex())))]
    if u < 0: cam = cam_(V3(*path(t, (0, -5., 6.6, 20.), (hit, .9, 6.6, 17.6))), V3(0, lerp(5.6, 5.3, t / hit), 2.5), 42, t, float(path(t, (0, -5.), (hit, 4.))[0]), .4)
    else: foc = h + V3(0, -.2, 0); J = z.jolt(t); cam = cam_(foc + V3(.5 - .8 * u, .1, z.dist(17, 9.6)) + J, foc + J * .5, 37, t, -7 * k + 9 * u + 3 * z.sh * math.sin(t * 50))
    return scene(cam, radio(), it, t, focus=12, bg=lambda cm: burst_bg(radio().render(cm, t=t, focus=12), t, k, .5, "#7a2436", "#f2b04a"))

@shot(41)
def s41(t, c):
    """He will not have it. He tears it up and throws an arm round his friend."""
    T = dur(41); rip = said(198, 41) + .02; u = t - rip; hug = ease(t, 1.12, 1.42); a = pose("demara", -3.9 + .5 * hug, 0, 16, t, 1, lean=(2 + 3 * hug, 0, -4 * hug), head=(2, -6, 6 * hug), sway=.8); b = pose("captain", 2.6 - .5 * hug, -1.2, -16 + 8 * hug, t, 0, lean=(5 * (1 - hug), 0, 5 * hug), head=(4 - 8 * hug, 10 * hug, 8 * hug))
    op = ease(u, 0, .16) if u > 0 else 0; C_ = V3(2.2, 3.7, 3.4); sh = .07 * math.sin(t * 60) * (u < 0) * ease(t, .4, .8); held(b, "L", C_ + V3(1.0 + 1.6 * op + sh, .3 + .8 * op, 0), V3(-.2, .9, .3), V3(.4, 0, .9), curl=(58, 64, 68, 72))
    if hug < .02: held(b, "R", C_ + V3(-1.0 - 1.0 * op - sh, .1 - .2 * op, 0), V3(.2, .9, .3), V3(-.4, 0, .9), curl=(58, 64, 68, 72))
    else: S0 = C_ + V3(-2.0, -.1, 0); b.hand("R", (0, 0, 0), (1, .1, -.7), tuple(lerp((-.2, .3, .9), (.75, -.25, .55), hug)), tuple(lerp((.9, .3, .2), (.2, 1, .2), hug)), tuple(lerp((58, 64, 68, 72), (14, 20, 26, 32), hug)), 7 * hug, tuple(lerp((38, 26), (14, 6), hug)), w=lerp(S0, a.shoulder("L") + V3(-.1, 1.3, 1.3), hug))
    [a.hand(S, (-.06, -.52, .56), (1, -.4, -.4), (-.85, .1, .5), (.2, .3, 1), (30, 36, 42, 48), 3, (18, 8)) for S in "LR"]; a.done(); b.done(); h, g = a.p.P["head"], b.p.P["head"]; ps = []
    for s, w in ((1, 1), (-1, 1)):
        if u <= 0: continue
        q = min(u, 1.2); at = C_ + V3(s * (1.1 + 2.2 * q) + (0 if s > 0 else 0), .3 + 4.5 * q - 9 * q * q, 1.4 * q); ps.append(card(at, 2.0, 2.9, euler(200 * q, 90 * q * s, 160 * q * s), .2)); ps[-1].A = ps[-1].A * [.5, 1, 0] + [.5 * (s > 0), 0, 0]
    if u <= 0: ps = [card(C_ + V3(0, .4, .15), 4.0, 2.9, euler(-12, 0, 0), .2, .05, t)]; pr = [(ps[0], wire_tex())]
    else: pr = [(m, wire_tex()) for m in ps]; r = np.random.default_rng(3); ps += [card(C_ + V3(r.uniform(-1, 1) * 5 * u, (2 + 4 * r.uniform()) * u - 8 * u * u, (1 + r.uniform() * 2) * u), .55, .7, euler(*(r.uniform(-400, 400, 3) * u))) for _ in range(9)]
    exa = blink(dict(smile=.85, teeth=.8, wide=1.1, open=.05, knit=-1., brow=.10, look=(.7 * (1 - hug), .15), sweat=1., pop=(.3, .3)), t, .7, 1.75); exb = blink(mix(dict(knit=1., lid=.2, smile=-.6, look=(-.2, -.6), teeth=.7, open=.12), dict(JOY, squint=(.3, .3), look=(-.6, -.2)), ease(t, rip + .15, rip + .35)), t, 1.55)
    cam = cam_(V3(*path(t, (0, 6., 7.6, 18.), (rip, 2.4, 7.4, 18.6), (T, -3.8, 7.0, 15.6))), V3(*path(t, (0, 1.5, 5.6, 0), (rip, .6, 5.2, 0), (T, -1.0, 5.6, 0))), 45, t, float(path(t, (0, 6.), (T, -5.))[0]), .5); return scene(cam, deck(), [Obj(rail()), Who("demara", a, exa, t), Who("captain", b, exb, t, extra=[gap(b.p)]), Obj(ps, marks=printed(*pr), shadow=False)], t, focus=18, light=(-.45, .8, .45))

def _peak(cam, t):
    """We are the captain: the peak of his cap and the gold band over the top of the picture."""
    R, U = cam.R[0], cam.R[1]; F = nrm(cam.R[2]); 
    if np.dot(U, V3(0, 1, 0)) < 0: U = -U
    if np.dot(F, V3(0, 0, -1)) < 0: F = -F
    y = .02 * math.sin(t * 2.3); P = lambda a, v: cam.pos + R * (2.2 * math.sin(a)) + U * (1.10 + y - .27 * math.cos(a) ** 2 * v + .5 * (1 - v)) + F * (3.0 + .25 * v); return page(lambda u, v: P((u - .5) * 2.0, 1 - v), 30, 6, "ink_b"), page(lambda u, v: P((u - .5) * 2.0, .16 - .16 * v) + F * -.05, 30, 3, "gold_b")
def _wait(t, T, n):
    """What the captain sees: Demara, cap in hand, waiting for the verdict."""
    a = pose("demara", 0, 0, 0, t, 0, lean=(3, 0, 0), head=(-10, 0, 6 * math.sin(t * 2.2)), sway=1.2); return a
def _pov(t0, T0, a, h): f = np.clip(t0 / T0, 0, 1); return cam_(V3(2.6 - 5.0 * f, h[1] + 3.0 - .8 * f, 21.5 - 3.0 * f), h + V3(.1 - .2 * f, -1.0, 0), 42, t0, 4 - 8 * f, .6, 1.)
@shot(42)
def s42(t, c):
    """So you're the captain. Like this to keep him: a heart comes up beside him."""
    T, T2 = dur(42), dur(42) + dur(43); hit = said(206, 42); u = t - hit; a = _wait(t, T2, 0); wring = .06 * math.sin(t * 9); [a.hand(S, (-.04, -.42 + (wring if S == "L" else -wring), .60), (1, -.5, -.3), (-.8, .35, .4), (.1, .4, 1), (44, 50, 56, 62), 2, (24, 12)) for S in "LR"]; a.done(); h = a.p.P["head"]; g = ease(u, 0, .25); hp = ease(u, .1, .3)
    ex = blink(mix(dict(knit=-1., brow=.10, look=(0, .15), smile=.15, sweat=1., tear=.25), dict(knit=-.8, brow=.12, smile=.85, teeth=.8, open=.12, look=(.5, .15), pop=(.35, .35)), hp), t, .7, 2.3); cam = _pov(t, T2, a, h); beat = 1 + .16 * max(0, math.sin(t * 8.4)) ** 3 + .5 * spring(u, 5, 6) * (u > 0); it = [Obj(_peak(cam, t), shadow=False)]
    if u > 0: it.append(Obj(heart(V3(2.75, h[1] + 1.0 - 7 * (1 - g) + .25 * math.sin(t * 4), .6), 1.05 * beat * max(g, .05), euler(0, -10 + 10 * math.sin(t * 3), -10)), shadow=False))
    return scene(cam, cabin(), [Who("demara", a, ex, t)] + it, t, focus=17)

@shot(43)
def s43(t, c):
    """Comment "arrest": handcuffs swing in on the other side."""
    T1, T2 = dur(42), dur(42) + dur(43); hit = 79.6 - start(43); tt = t + T1; u = t - (hit - .15); a = _wait(tt, T2, 0); w = ease(t, .55, .8); [a.hand(S, (-.04, -.42, .60) if w < .01 else tuple(lerp((-.04, -.42, .60), (.10, -.30 if S == "L" else -.10, .64), w)), (1, -.5, -.3), tuple(lerp((-.8, .35, .4), (-.15, 1, .1), w)), tuple(lerp((.1, .4, 1), (.2, .1, -1), w)), tuple(np.array([44, 50, 56, 62]) * (1 - w) + 8), 2 + 10 * w, (24 - 16 * w, 12)) for S in "LR"]; a.done(); h = a.p.P["head"]; g = ease(u, 0, .28) if u > 0 else 0; shut = ease(t, hit - .05, hit + .02); hw = ease(t, .45, .7)
    ex = blink(mix(dict(knit=-.8, brow=.12, smile=.85, teeth=.8, open=.12, look=(.5, .15), pop=(.35, .35)), dict(knit=-1., pop=(.8, .8), brow=.13, look=(-.75, .1), open=.3, wide=.6, smile=-.7, sweat=1.), hw), t, .5, 1.75); cam = _pov(tt, T2, a, h); beat = 1 + .16 * max(0, math.sin(tt * 8.4)) ** 3; it = [Obj(_peak(cam, tt), shadow=False), Obj(heart(V3(2.75, h[1] + 1.0 + .25 * math.sin(tt * 4), .6), 1.05 * beat, euler(0, -10 + 10 * math.sin(tt * 3), -10)), shadow=False)]
    if u > 0: it.append(Obj(cuffs(V3(-3.35 - 6 * (1 - g), h[1] + .9 + .2 * math.sin(tt * 4) + 1.5 * (1 - g), .8), tt * 1.6 + 2 * (1 - g), .56, 1 - shut), shadow=False))
    return scene(cam, cabin(), [Who("demara", a, ex, t)] + it, t, focus=17, post=lambda im, cam: glint(im, cam, V3(-3.6, h[1] + .8, 1.4), math.exp(-((t - hit - .1) / .07) ** 2), 1.))

@shot(44)
def s44(t, c):
    """The cap comes off. Between two guards he is walked over the line, his case bursting with diplomas."""
    T = dur(44); go = 1.20
    if t < go:
        off = ease(t, .82, 1.0); a = pose("captain" if False else "demara_navy", 0, 0, 0, t, lean=(3 + 3 * off, 0, 0), head=(4 + 8 * off, 0, 4 * math.sin(t * 3))); a.done(); h = a.p.P["head"].copy(); a = pose("demara_navy", 0, 0, 0, t, lean=(3 + 3 * off, 0, 0), head=(4 + 8 * off, 0, 4 * math.sin(t * 3))); fl = ease(t, .86, 1.2); b = pose("guard1", 6.0, -.8, -46, t, 2, head=(2, -6, 0)); b.hand("R", (0, 0, 0), (1, -.2, -.3), (-.4, .5, .8), (.3, 1, .1), (30, 36, 42, 48), 5, (22, 10), w=lerp(h + V3(1.9, 1.7, 1.2), h + V3(3.5, 4.0, 1.6), off)); b.hand("L", (.3, -.8, .1)); a.hand("L", (.24, -.88, .1)); a.hand("R", (.24, -.88, .1)); a.done(); b.done(); ex = blink(dict(knit=-1., lid=.25, smile=-.7, look=(.1, -.4 + .6 * off), brow=.06, sweat=0, tear=.4), t, .5)
        cam = cam_(V3(*path(t, (0, -4., 6.8, 19.), (go, 1.2, 8.2, 16.))), h + V3(1.2, -.8 + .9 * off, 0), 42, t, float(path(t, (0, -5.), (go, 4.))[0]), .5, 1.); D_ = Who("demara_navy", a, ex, t, hatted=off <= 0); lid_ = hat(a.p, *HATS["demara_navy"], tip=(-4, 0, 0), y=-.05) if off > 0 else []
        for m in lid_: m.V = (m.V - h) @ euler(0, 0, -16 * off).T + h + V3(1.9, 3.0, .6) * off
        return scene(cam, deck(), [Obj(rail()), D_] + ([Obj(lid_, shadow=False)] if lid_ else []) + [Who("guard1", b, dict(knit=.5, lid=.2, look=(-.3, -.2)), t)], t, focus=16, light=(-.45, .8, .45))
    s = t - go; d = 5.6 * s; it = []; a = walk(actor("demara_civ"), d, 0, -6.5, 0, 5.2, lean=8, head=(9, 10 * math.sin(s * 5), 3)); H_ = a.shoulder("L") + V3(1.1, -4.6, .8 + .3 * math.sin(s * 7)); held(a, "L", H_, V3(0, .1, 1), V3(1, 0, 0)); a.hand("R", (.22, -.90, .1)); a.done(); h = a.p.P["head"]; sc_ = suitcase(H_ + V3(0, .1, 0), euler(4 * math.sin(s * 7), 46, 0), .80, True, t); pp = [(m, diploma_tex()) for m in sc_ if getattr(m, "A", None) is not None and len(m.V) == 99]
    for n, x in (("guard1", -5.0), ("guard2", 5.6)): b = walk(actor(n), d + 1.4, x, -7.9, 0, 5.8, lean=2, head=(0, -x * 3, 0)); b.done(); it.append(Who(n, b, blink(dict(knit=.55, lid=.22, smile=-.3, look=(-x * .08, -.2)), s, .8 + .1 * x), s))
    r = np.random.default_rng(5); fl = []
    for i in range(3): v = s - .3 - .5 * i; (v > 0) and fl.append(card((3.4 + 1.8 * v, -1 + 2.2 * v - 1.6 * v * v, -4 + 2 * i), 2.6, 1.95, euler(70 * v, 160 * v, 50 * v), .2))
    ex = blink(dict(knit=-1., lid=.22, smile=-.55, look=(.3 * math.sin(s * 3), -.2), brow=.05), s, .6, 1.7); cam = cam_(V3(*path(s, (0, -5.5, 3.6, 17.), (1., -.5, 5.0, 22.), (2.2, 4.4, 6.6, 27.))), V3(0, lerp(1.6, .6, s / 2.1), h[2]), 47, s, float(path(s, (0, -6.), (2.1, 4.))[0]), .6, 0.)
    it += [Who("demara_civ", a, ex, s, extra=sc_, after=printed(*pp)), Obj(gate(-9, .75)), Obj(hut(-15, -12, 14))] + ([Obj(fl, marks=printed(*[(m, diploma_tex()) for m in fl]), shadow=False)] if fl else []); return scene(cam, border(), it, s, focus=20, light=(-.45, .8, .45), post=lambda im, cam: flakes(im, cam, t))

def _table_view(t, n):
    """The view from the operating table: the same one the film opened with."""
    T = dur(45) + dur(46); lean = float(path(t, (0, .25), (1.9, 1.), (4.4, .85), (T, 1.))[0]); a = Act(actor("demara_mask" if n == 0 else "demara"), .1, -2.6 + .9 * lean, 2 * math.sin(t * 1.3)); a.torso(.10 * math.sin(t * 2.2), .3 * lean, 0, (0, 0, 0), (14 + 9 * lean + 1.2 * math.sin(t * 2.7), 0, 0), (12 + 3 * lean, 0, 5 * math.sin(t * 1.5))); a.stand(.2); return a, lean
def _table_cam(t, h):
    T = dur(45) + dur(46); p = path(t, (0, -2.0, -8.0, 9.4), (2., .8, -7.4, 8.4), (4.2, 1.2, -7.0, 7.6), (T, -1.0, -6.8, 7.8)); return cam_(h + V3(p[0], p[1], p[2]) + V3(0, 1.0, 0), h + V3(.1, -.4, 0), 46, t, float(path(t, (0, 7.), (2.2, -4.), (4.2, -1.), (T, 5.))[0]), .5, .8)
@shot(45)
def s45(t, c):
    """Now you are on the table. He leans in."""
    a, lean = _table_view(t, 0); up = ease(t, .9, 1.5); f = nrm(V3(.30, .95, .30 - .2 * up)); P = lerp(V3(-2.8, .9, 3.4), V3(-2.2, 2.7, 3.0), up) + V3(.12 * math.sin(t * 3.1), .16 * math.sin(t * 2.3), 0); dn = ease(t, 2.9, 3.5); P = P + V3(-.1, -.9, .2) * dn; held(a, "R", P - f * .9, f, V3(-.7, 0, .7)); palm(a, "L", (.36, -.12 + .04 * math.sin(t * 3), .62), 0, 14); a.done(); h = a.p.P["head"]
    ex = blink(dict(CALM, look=(.1 * math.sin(t * 1.7), -.45), lid=lerp(.30, .18, dn), knit=-.35 * dn + .1, brow=.02 + .06 * dn), t, 1.1, 2.7, 3.8); cam = _table_cam(t, h); return scene(cam, sickbay(), [Who("demara_mask", a, ex, t, extra=scalpel(P, f, V3(-.2, .3, 1))), lamp(t + .4, (1.6, 15.7, -5.0), 2.4, 2.6)], t, focus=11, post=lambda im, cam: glint(im, cam, tip(P, f, V3(-.2, .3, 1)), max(math.exp(-((t - 1.72) / .09) ** 2), .7 * math.exp(-((t - 3.4) / .08) ** 2))))

@shot(46)
def s46(t, c):
    """The mask comes down. No smile, no guilt. He waits for our answer."""
    tt = t + dur(45); a, lean = _table_view(tt, 0); u = ease(t, .10, .50); a.done(); h = a.p.P["head"].copy(); a, lean = _table_view(tt, 0); a.hand("R", (0, 0, 0), (1, -.6, -.1), (-.55, .75, .25), (-.2, .3, 1), (50, 56, 60, 64), 2, (30, 18), w=lerp(h + V3(-1.7, -1.6, 2.2), h + V3(-1.6, -4.0, 2.0), u)); a.hand("L", (.30, -.80, .2)); a.done(); h = a.p.P["head"]
    ex = blink(dict(lid=.20 + .05 * math.sin(tt * 2), look=(.06 * math.sin(tt * 1.6), -.42), knit=-.22, brow=.03, smile=.0), t, .72, 1.75); cam = _table_cam(tt, h); w = Who("demara_mask", a, ex, t, mask=u); return scene(cam, sickbay(), [w, lamp(tt + .4, (1.6, 15.7, -5.0), 2.4, 2.6)], t, focus=11)
