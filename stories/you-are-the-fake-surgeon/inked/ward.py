"""New shots 23 to 37: the needle, the handshake, the swagger, the held question, the steady hands."""
from crew import *
from shots2 import rail
from sets import deck, radio, chair
from props import stretcher, gap, syringe, needle, pliers
from inkedkit.ink3d import Scene

@shot(23)
def s23(t, c):
    """Small needle in one hand, giant one in the other. He looks from one to the other."""
    T = dur(23); lk = float(path(t, (0, -.55), (T * .30, -.50), (T * .62, .55), (T, .48))[0]); cap = sit("captain_sore", 0, 7.5, 180, t, 5.2, -4, (6, 0, 7 * math.sin(t * 5))); [cap.hand(S, (.34, -.70, .30), (1, 0, -.6), (0, -.6, .9), (0, 1, .4), (60, 66, 70, 74), 1, (30, 16)) for S in "LR"]; cap.done(); h = cap.p.P["head"]
    cam = cam_(V3(*path(t, (0, .5, 6.6, -5.8), (T, -.4, 6.2, -4.6))), h + V3(-lk * 1.1, -1.7, 0), 54, t, -lk * 9, .45); v = View(cam); a = body(cam, t); K = []; P = {}
    for S, x, y, z, k, f in (("L", -.80 - .20 * lk, -1.42 + .25 * max(0, -lk), 4.6, .34, (.10, 1, -.05)), ("R", .80 - .30 * lk, -1.50 + .35 * max(0, lk), 4.6, .60, (-.06, 1, -.05))): p, f = hold(a, v, S, (x + .03 * math.sin(t * 41 + k), y + .03 * math.sin(t * 37), z), f, curl=(52, 58, 62, 66)); K += syringe(p + f * .4 * k, f, k, up=v.to(0, 0, -1)); P[S] = needle(p + f * .4 * k, f, k, up=v.to(0, 0, -1))
    ex = dict(knit=-.9, pop=(.7, .7), look=(lk * 1.2, .1), open=.30, wide=.6, smile=-.5, sweat=1., brow=.12, throb=.5 + .5 * math.sin(t * 15), pupil=.6)
    return scene(cam, sickbay(), [Obj(chair(0, 7.5, 180), group="q"), Who("captain_sore", cap, blink(ex, t, .2), t, group="q"), Mine(a, cam, t, extra=K)], t, focus=13, post=seen(t, lambda im, cam: glint(im, cam, P["R"], math.exp(-((t - T * .70) / .08) ** 2), 1.)))

@shot(26)
def s26(t, c):
    """The captain beams, one tooth short, and pumps our arm off."""
    T = dur(26); pump = math.sin(t * 15); cam = cam_(V3(*path(t, (0, -.8, 8.2, -4.6), (T, .5, 7.8, -3.6))) + V3(0, .16 * pump, 0), V3(*path(t, (0, .8, 7.4, 7), (T, -.1, 7.6, 7))), 52, t, float(path(t, (0, 5.), (T, -4.))[0]) + 1.3 * pump, .5); v = View(cam); W_ = v.at(.05, -1.50 + .38 * pump, 5.6); b = pose("captain", .2, 7.2, 180, t, 2, lean=(9 + 2 * pump, 0, 0), head=(-6 + 4 * math.sin(t * 15 - .8), 0, 5 * math.sin(t * 7))); a = body(cam, t)
    b.hand("R", (0, 0, 0), (1, -.9, -.4), (.10, .12, 1), (.95, .1, .1), (50, 56, 60, 64), 1, (24, 28), w=W_ + V3(.34, .02, 1.00)); b.hand("L", (.36, .22, .42), (1, -.4, -.2), (.2, 1, -.1), (.1, .2, -1), (8, 12, 16, 20), 10, (6, 2)); b.done()
    a.hand("R", (0, 0, 0), (1, -.7, -.3), (.10, .12, 1), (.95, .1, .1), (40, 46, 50, 54), 1, (22, 26), w=W_ + V3(-.34, .30, -.95)); v.hand(a, "L", (-1.5, -2.9 + .1 * math.sin(t * 9), 5.2), (.2, .9, .3), (.3, -.3, .9), curl=(14, 20, 26, 32), spread=11, thumb=(10, 5)); a.done()
    ex = blink(dict(smile=1., teeth=1., open=.42, wide=1.05, lid=.08, squint=(.15, .15), brow=.07, look=(0, .05)), t, 1.25); return scene(cam, deck(), [Obj(rail()), Who("captain", b, ex, t, extra=[gap(b.p)], group="shake"), Mine(a, cam, t, group="shake")], t, focus=11, light=(-.45, .8, .45), post=seen(t))

def _passage():
    a, h, zb, zf = 7.5, 20., -46., 26.; L = zf - zb; B = steelwall(15, h, 61); hatch(B, 7.5); l = steelwall(L, h, 63); r = steelwall(L, h, 65); pipes(l, 15.6); pipes(r, 15.6); c = Tex(15, L, "#d9e2d4", seed=67, px=18); [c.line([(0, y), (15, y)], .5, "#9fb5ac") for y in np.arange(4, L, 6.5)]
    for x in (12., 40., 62.): hatch(l, x)
    for x in (22., 50.): hatch(r, x)
    [l.port(x, 11.5, 1.6) for x in (26., 51.)]; [r.port(x, 11.5, 1.6) for x in (36., 64.)]; [q.done() for q in (B, l, r, c)]; return Box(a, h, zb, zf, dict(back=B, left=l, right=r, front=B, floor=deckfloor(15, L, 69).done(), ceil=c), lamp=lambda t: lamp_at(t, (0, 11., 0), 4.)[0])
def passage(): return once("passage", _passage)
def twirl(a, S, w, turn, k=.62):
    """The pliers spun round one stretched finger, like a gun."""
    a.hand(S, (0, 0, 0), (1, -.6, -.3), (-.55, .75, .35), (.35, -.1, .9), (6, 66, 72, 78), 0, (30, 20), w=w); a.done(); q = a.p.P["finger2-3." + S]; f = V3(math.sin(turn) * .96, math.cos(turn), .12); return pliers(q + V3(0, 0, .35) - f * -.9, f, .3, k, up=V3(0, 0, 1))
@shot(27)
def s27(t, c):
    """Down the passage he strolls, very pleased, spinning the pliers."""
    T = dur(27); d = 9.5 * t; z0 = -17.; a = walk(actor("demara"), d, 0, z0, 0, 6.4, lean=-5, head=(-5, 10 * math.sin(t * 5), 7 * math.sin(t * 6.2))); a.done(); w = a.shoulder("R") + V3(-.75, -1.7 + .2 * math.sin(t * 9), 3.7); a.hand("L", (.44, -.72, .06 + .12 * math.sin(t * 6.2)), (1.2, .1, -.8), (-.8, -.45, .5), (.3, .3, .8), (30, 36, 40, 46), 4, (12, 6)); K = twirl(a, "R", w, t * 17); h = a.p.P["head"]
    ex = blink(dict(SMUG, smirk=.8, smile=.62, teeth=.35, lid=.40, arch=(0, 1.), look=(.35 * math.sin(t * 4), .05)), t, .7); cam = cam_(V3(*path(t, (0, -4.6, .6, h[2] + 17.5), (T, 2.2, 4.8, h[2] + 14.))), h + V3(-1.1, -2.2, 0), 46, t, float(path(t, (0, -8.), (T, 6.))[0]), .45); q = K[0].V.mean(0)
    return scene(cam, passage(), [Who("demara", a, ex, t, extra=K)], t, focus=14, post=lambda im, cam: glint(im, cam, q, math.exp(-((t - .82) / .07) ** 2), .9))

@shot(28)
def s28(t, c):
    """He blows on the pliers like a gunslinger. A stretcher's shadow slides over the grin, and it drops."""
    T = dur(28); go = .62; u = ease(t, go + .10, go + .34); bl = ease(t, .03, .13) - ease(t, .50, .62); a = pose("demara", 0, 0, 8 - 10 * t, t, lean=(-3 + 4 * u, 0, 0), head=(-3 + 3 * bl, -12 + 34 * u, 5 - 7 * u)); a.done(); h = a.p.P["head"]; dn = ease(t, go + .2, T); w = h + V3(-2.15, -3.25 - 1.6 * dn + .05 * math.sin(t * 50) * u, 3.4); held(a, "R", w, V3(.42 + .1 * dn, 1, .10), V3(-.7, 0, .7)); a.hand("L", (.42, -.74, .02), (1.2, .1, -.8), (-.8, -.45, .5), (.3, .3, .8), (30, 36, 40, 46), 4, (12, 6)); f = nrm(V3(.42 + .1 * dn, 1, .10)); a.done(); h = a.p.P["head"]
    ex = mix(mix(dict(SMUG, smirk=.8, smile=.6, arch=(0, 1.), look=(-.4, -.4)), dict(lid=.45, round=1., open=.16, smile=0., look=(-.45, -.45), wide=.5, arch=(0, .8)), bl), dict(pop=(.8, .8), brow=.12, knit=-.9, smile=-.5, open=.22, look=(.8, .1), sweat=1., pupil=.6), u); cam = orb(t, T, h + V3(-.4, -1.0, 0), h + V3(-.2, -.6, 0), 14.5, 10.8, -16, 8, .2, .6, 40, 5, -6); 
    def shadow(im, cm):
        s = t - go
        if s < 0: return im
        x = lerp(17., -19., s / (T - go + .12)); v2 = Cam(V3(0, 1.5, 34), V3(0, 1.2, 0), 40); sc = Scene(v2, 1); fig = []
        for n, dx, k in (("tar1", -7.2, 0), ("tar2", 7.2, 1.7)): b = walk(actor(n), 16 * s + k, 0, 0, -90, 6.2, lean=10); b.p.solve(); fig.append((n, b, V3(x + dx - (-(16 * s + k)), 0, 0)))
        for n, b, off in fig: q = Who(n, b, {}, t); q.prep({}); [sc.add(Mesh(m.V + off, m.T, m.mat, "s")) for m in q.ms]
        p = supine("hurt1", x + 2.6, 1.0, 0, -90, t); p.done(); q = Who("hurt1", p, {}, t); q.prep({}); [sc.add(Mesh(m.V, m.T, m.mat, "s")) for m in q.ms + stretcher((x, .9, 0), 90, 17.5, 5.0)]
        k = cv2.GaussianBlur((sc.ib >= 0).astype(np.float32), (0, 0), 9)[..., None] * .62; return (im * (1 - k) + im * np.array((.50, .30, .28), np.float32) * k).astype(np.float32)
    return scene(cam, passage(), [Who("demara", a, blink(ex, t, .60), t, extra=pliers(w + f * .7, f, .3, .62, up=V3(0, 0, 1)))], t, focus=13, post=shadow)

@shot(31)
def s31(t, c):
    """What do you do? They press in. Our two empty hands come up, shaking. Nobody says a word."""
    T = dur(31); cl = t / T; it = []; beat = max(0, math.sin(t * 7.4)) ** 5
    for i, (n, x, z, l) in enumerate((("hurt1", 2.3, 10.0, -.7), ("aide", -2.3, 10.4, -.3), ("tar1", 4.9, 14.0, 1.7), ("tar2", -4.9, 14.4, 1.5), ("hurt3", .1, 13.6, 1.3))):
        a = pose(n, x * (1 - .16 * cl), z - 2.0 * ease(t, 0, T) - .12 * beat, 180 + x * 4, t, i * 1.4, lean=(8 + 9 * cl, 0, 0), head=(-2 - 6 * cl, 0, (6, -7, 5, -6, 3)[i] * cl), lift=l); rest_arms(a, t, i); a.done(); g = (t - .7 - .22 * i) ; it.append(Who(n, a, blink(dict(pop=(.55 + .3 * cl,) * 2, brow=.11 + .03 * cl, knit=(-.7, -.9, -.5, .3, -.8)[i], open=(.10, .22, .04, .0, .15)[i] + .06 * beat, look=(0, .10), smile=(-.2, -.4, -.2, -.25, -.4)[i], pupil=1 - .3 * cl, sweat=float(i in (1, 2))), t, .5 + .17 * i, 1.55 + .11 * i), t))
    cam = cam_(V3(*path(t, (0, 1.0, 8.0, -6.4), (T * .5, -.6, 8.2, -5.0), (T, .1, 7.9, -3.7))), V3(*path(t, (0, .7, 6.0, 8), (T * .5, -.5, 6.0, 8), (T, .0, 6.2, 8))), 50, t, float(path(t, (0, -6.), (T * .5, 4.), (T, -3.))[0]), .6); v = View(cam); me = body(cam, t, 1.6, -1.0); r = ease(t, .45, .95); tr = tremble(t, .55 + .75 * beat)
    for S, s in (("L", -1), ("R", 1)): v.hand(me, S, (s * (.98 + .04 * math.sin(t * 2)) + tr(s), -5.0 + 1.62 * r + tr(2 + s), 5.4), (s * .12, .95, .28), (s * .20, -.25, .95), curl=(16 + 5 * beat, 22 + 5 * beat, 28, 34), spread=13, thumb=(10, 6))
    me.done(); vg = np.clip((np.hypot((crew_x() - W / 2) / W, (crew_y() - H / 2) / H) - .28) / .4, 0, 1)[..., None]
    return scene(cam, sickbay(), it + [Mine(me, cam, t)], t, focus=13, post=lambda im, cam: rims(im * (1 - vg * (.25 * cl + .30 * beat)), t, 0., 1.5))
def crew_x(): return _tx_
def crew_y(): return _ty_
_ty_, _tx_ = np.mgrid[0:H, 0:W].astype(np.float32)

for n_, c_ in dict(drape="#3f9d78", drape_d="#2a6f56").items(): colour(n_, c_)
DARK.update(drape="drape_d"); TICKC.update(drape="#1d4f3d")
def sheetm(f, nu=44, nv=10): return page(f, nu, nv, "drape")
@shot(37)
def s37(t, c):
    """The same two hands. Now they are steady. A fold of green sheet hides the work."""
    T = dur(37); b = patient(t * .5, -14); pull = (t * 1.35) % 1; up = ease(pull, .10, .55) - ease(pull, .70, .98); eye = V3(*path(t, (0, -1.2, G + 19.2, -5.6), (T, 1.0, G + 18.0, -4.4))); cam = cam_(eye, V3(*path(t, (0, -.4, G + 10.8, 1.8), (T, .4, G + 10.9, 2.4))), 56, t, float(path(t, (0, -7.), (T, 5.))[0]), .4); v = View(cam); a = body(cam, t)
    over = sheetm(lambda q, w: V3((q - .5) * 11, TOP + 3.45 + .55 * math.cos((q - .5) * 3) - 1.5 * abs(q - .5) ** 2 * 4 + .10 * math.sin(q * 24 + t * 2) + .14 * math.sin(w * 9), -4.8 + 7.6 * w))
    v.hand(a, "L", (-1.20 + .04 * math.sin(t * 4), -1.95, 5.4), (.45, .70, .55), (.35, -.85, .2), curl=(18, 24, 34, 42), spread=6, thumb=(14, 8)); v.hand(a, "R", (1.05 + .22 * up, -1.75 + .95 * up, 5.3), (-.62, .55, .55), (-.45, -.80, .2), curl=(34, 52, 60, 66), spread=3, thumb=(24, 20)); a.done()
    q = (a.p.P["finger2-3.R"] + a.p.P["finger1-3.R"]) / 2; S0 = (a.p.P["finger2-3.L"] + a.p.P["finger1-3.L"]) / 2; d = nrm(S0 - q); th = tube([lerp(q, S0, w) + v.to(0, -.10 * math.sin(math.pi * w) * (1 - up), 0) for w in np.linspace(0, 1, 9)], .022, "foam", "ring", 6); nd = v.to(-.75, .65, .1); K = [tube([q - nd * .15, q + nd * .40 + v.to(0, .06, 0), q + nd * .75 - v.to(0, .04, 0)], [.03, .03, .012], "steel", "ring", 6)]
    return scene(cam, sickbay(), [table(), Who("hurt1", b, dict(lid=1.06, smile=.45, brow=.02), t, group="t"), Obj([over], group="t"), Mine(a, cam, t, extra=K + [th])], t, focus=11, post=seen(t))

from props import wire_tex, ringm, cuffs, heart
def _capt(t, dn, look, ex, seed=0.):
    """The captain with the message in his fists. dn: how far he has lowered it."""
    b = pose("captain", 0, 9.4, 180, t, seed, lean=(7, 0, 0), head=(3 - 3 * dn, 0, 3 * math.sin(t * 2.2)), sway=.7); C = V3(0, 7.25 - 5.4 * dn + .05 * math.sin(t * 8), 4.7); R = euler(-10, 180 + 4 * math.sin(t * 2), 2 * math.sin(t * 2.6)); m = card(C, 5.0, 3.7, R @ euler(0, 180, 0), -.25, .05, t)
    for S, s in (("L", -1), ("R", 1)): held(b, S, C + V3(s * 2.40, -.35, .30), V3(-s * .2, .9, .2), V3(s * .4, -.1, -.9), curl=(56, 62, 66, 70))
    b.done(); return b, m
@shot(46)
def s46(t, c):
    """Over the top of the paper his blue eyes come up, slowly, and lock on ours."""
    T = dur(46); u = ease(t, .30, .72); b, m = _capt(t, 0, None, None); h = b.p.P["head"]; e = blink(mix(dict(lid=.34, look=(.5 * math.sin(t * 9) * (1 - u), -.85), knit=.2, brow=0.), dict(lid=.10, look=(0, .06), knit=.95, brow=-.01, squint=(.12, .12)), u), t, .30)
    cam = cam_(V3(*path(t, (0, 1.1, 7.9, -3.0), (T, -.3, 7.6, .7))), h + V3(*path(t, (0, -.4, -.6, 0), (T, 0, .1, 0))), 46, t, float(path(t, (0, -5.), (T, 4.))[0]), .5); tr = tremble(t, .5)
    return scene(cam, radio(), [Who("captain", b, e, t, extra=[m], after=printed((m, mirrored(wire_tex()))))], t, focus=11, post=seen(t, None, 0., 1.4))

def _choice(t, T2, dn=1.):
    """He waits. t runs through both halves of the choice, so the camera never starts again."""
    b, m = _capt(t, dn, None, None, 1.); h = b.p.P["head"]; cam = cam_(V3(*path(t, (0, -.9, 7.8, -3.0), (T2 * .5, .9, 8.1, -2.2), (T2, -.4, 7.7, -1.5))), V3(*path(t, (0, .4, 7.3, 9), (T2 * .5, -.3, 7.5, 9), (T2, .1, 7.5, 9))), 52, t, float(path(t, (0, 5.), (T2 * .5, -4.), (T2, 4.))[0]), .55); return b, m, cam
def _heart(a, v, t, g, x=-.76):
    """A beating heart above his left palm."""
    bt = 1 + .16 * max(0, math.sin(t * 8.4)) ** 3; y = -4.6 + 2.90 * g; v.hand(a, "L", (x, y, 5.0), (.30, .55, .75), (.05, -.80, .60), curl=(22, 28, 34, 42), spread=15, thumb=(6, 2)); return heart(v.at(x + .16, y + 1.32 + .06 * math.sin(t * 4), 5.6), .60 * bt, facing(v.cam, -8 + 4 * math.sin(t * 3), 0, 12 * math.sin(t * 3)))
@shot(47)
def s47(t, c):
    """Like this to keep your secret: our left hand holds up a beating heart. He waits."""
    T, T2 = dur(47), dur(47) + dur(48); hit = word(223) - start(47); g = pop(t, hit - .08, hit + .34); b, m, cam = _choice(t, T2, ease(t, -.1, .3)); v = View(cam); a = body(cam, t, 1.6, -1.0); H_ = _heart(a, v, t, g); a.hand("R", (.2, -.9, .1)); a.done()
    ex = blink(mix(dict(knit=.95, lid=.12, look=(0, .05)), dict(knit=.55, lid=.10, look=(.45, -.45), arch=(0, .6), smile=-.10), ease(t, hit + .05, hit + .30)), t, 1.2)
    return scene(cam, radio(), [Who("captain", b, ex, t, extra=[m], after=printed((m, mirrored(wire_tex())))), Mine(a, cam, t), Obj(H_, shadow=False, z=.6)], t, focus=13, post=seen(t))
@shot(48)
def s48(t, c):
    """Comment confess: our right hand comes up in handcuffs. Heart or cuffs. He is still waiting."""
    T1, T2 = dur(47), dur(47) + dur(48); tt = t + T1; hit = word(230) - start(48); g = pop(t, hit - .12, hit + .28); b, m, cam = _choice(tt, T2); v = View(cam); a = body(cam, tt, 1.3, -1.7); H_ = _heart(a, v, tt, 1.); jig = .05 * math.sin(tt * 23) * g
    v.hand(a, "R", (.95 + .7 * jig, -4.9 + 4.12 * g, 5.0), (-.06, 1, .10), (-.2, -.1, 1), curl=(66, 70, 74, 78), spread=0, thumb=(40, 28)); a.done(); w = a.p.P["wrist.R"]; f = nrm(w - a.p.P["lowerarm01.R"]); R1 = frame_(f, v.to(0, 0, -1)); ws = w - f * .28; sw = .5 * math.sin(tt * 5) + 1.2 * math.exp(-max(0, t - hit) * 3) * math.sin(max(0, t - hit) * 13); ring = [ringm((0, 0, 0), .50, .09, "cuffc", R1), box((0, 0, 0), (.22, .20, .3), "cuff_d")]; ring[0].V = ring[0].V + ws; ring[1].V = ring[1].V + ws + v.to(-.50, -.12, -.15)
    p0 = ws + v.to(-.55, -.12, -.2); hang_ = lambda k: p0 + v.to(math.sin(sw * .6) * k * .5 - .10 * k, -k * math.cos(sw * .6), -.05); ch = [ringm(hang_(.10 + .15 * i), .10, .035, "cuff_d", facing(cam, 0, 0, 80 * (i % 2)), 14) for i in range(4)]; e = hang_(1.00); ring2 = [ringm(e, .40, .09, "cuffc", facing(cam, 20 * sw, 0, 25 * math.sin(tt * 3)), a0=110, a1=425)]
    ex = blink(mix(dict(knit=.55, lid=.10, look=(.45, -.45), arch=(0, .6), smile=-.10), dict(knit=.8, lid=.14, look=(-.55, -.35), smile=-.35), ease(t, hit, hit + .25)), t, 1.45); ex = ex if t < 1.35 else blink(dict(knit=.7, lid=.12, look=(0, .05), smile=-.2, arch=(.5, 0)), t, 1.45)
    return scene(cam, radio(), [Who("captain", b, ex, tt, extra=[m], after=printed((m, mirrored(wire_tex())))), Mine(a, cam, tt), Obj(H_, shadow=False, z=.6), Obj(ring + ch + ring2, shadow=False, z=.55)], t, focus=13, post=seen(tt, lambda im, cam: glint(im, cam, e + v.to(.4, .4, -.2), math.exp(-((t - hit - .35) / .08) ** 2), .9)))
def frame_(ax, up):
    """A turn whose third axis is ax."""
    x = nrm(np.cross(up, ax)); return np.stack([x, np.cross(ax, x), ax], 1)

def _back(t, cam, k=1., low=0.):
    """The hands of the first shot: the knife in one, the other open, both shaking by k."""
    tr = tremble(t, k); v = View(cam); a = body(cam, t); m, q = knife(a, v, (.42 + .75 * low, -1.75 - 1.05 * low, 5.2), (-.30 + .20 * low, .74, .60), tr); v.hand(a, "L", (-1.3 + tr(5) - .1 * low, -2.2 - .7 * low + tr(6), 5.2), (.25, .85, .45), (.35, -.45, .8), curl=(14, 18, 24, 32), spread=12, thumb=(12, 6)); a.done(); return a, m, q
@shot(52)
def s52(t, c):
    """Back to the table: the first picture again, dropping in from under the lamp."""
    T = dur(52); b = patient(t); u = ease(t, 0, .45); w = max(0., 1 - t / .22); cam = cam_(V3(*path(t, (0, -5.2, G + 21., -7.8), (.5, -1.4, G + 19.3, -5.6), (T, .4, G + 18.5, -4.6))), V3(*path(t, (0, -2.6, G + 13., -1.), (.5, -.2, G + 10.7, 2.4), (T, .1, G + 10.8, 2.9))), 60, t, float(path(t, (0, 28.), (.5, -6.), (T, 4.))[0]), .5); a, m, q = _back(t, cam, 1., .95)
    return scene(cam, sickbay(), [table(), Who("hurt1", b, blink(dict(JOY, brow=.06, knit=-.45, look=(0, .4)), t, .7), t, group="t"), Mine(a, cam, t, extra=m)], t, focus=11, post=seen(t, lambda im, cam: smear(glint(im, cam, q, max(0, math.sin(t * 9 + 1)) ** 6, .5), -50 * w, 30 * w)))

def doorway(t, z=-2.0):
    """The sick bay door standing open on a dark passage, and swinging."""
    y0 = G + 1.2; d = page(lambda u, v: V3(-16.8, y0 + 17.2 * v, z - 3.9 + 7.8 * u), 2, 2, "ink_b"); an = 52 + 34 * math.sin(t * 5.2); R = euler(0, an, 0); hinge = V3(-16.6, y0, z - 4.0); pr = [box((0, 0, 3.9), (.35, 17.0, 7.7), "paintw_d"), box((.2, 8.4, 3.9), (.1, .5, 3.2), "brassc"), box((.2, 7.0, 3.9), (.1, 3.2, .5), "brassc")]
    for m in pr: m.V = m.V @ R.T + hinge
    return Obj([d], shadow=False, group="door"), Obj(pr, group="door")
@shot(53)
def s53(t, c):
    """Left: nobody. Right: an empty doorway, swinging. Then back to him."""
    T = dur(53); K = (0, .12, .55, .80, 1.12, 1.62, T - .05); Y = (0., 0., 72., 72., -66., -72., 0.); yaw = float(path(t, *[(k, y) for k, y in zip(K, Y)])[0]); v0 = abs(float(path(min(t + .02, T), *[(k, y) for k, y in zip(K, Y)])[0]) - yaw); lk = np.clip(abs(yaw) / 50, 0, 1); y = math.radians(yaw); eye = V3(.2, G + 18.4, -4.6); fl = V3(.1, G + 10.8, 2.9) - eye; far = V3(math.sin(y), -.06, math.cos(y)) * 9; cam = cam_(eye, eye + lerp(fl, far, lk), 58, t, 4 * math.sin(t * 3) - .05 * yaw, .5); a, m, q = _back(t, cam, .9, .95 - .4 * lk + 1.5 * math.exp(-((yaw - 28) / 20) ** 2)); b = patient(t)
    d1, d2 = doorway(t); st = [Obj(stool(12.5, .5, 5.4)), Obj([rod((13.6, G, 2.8), (13.6, G + 15.5, 2.8), .16, "steel_d"), rod((12.4, G + 15.2, 2.8), (14.8, G + 15.2, 2.8), .14, "steel_d")])]
    return scene(cam, sickbay(), [table(), Who("hurt1", b, blink(dict(JOY, brow=.09, knit=-.7, smile=.4, look=(0, .4)), t, 1.8), t, group="t"), d1, d2] + st + [Mine(a, cam, t, extra=m)], t, focus=15, post=seen(t, lambda im, cam: smear(im, float(np.clip(v0 * 9, 0, 60)))))

@shot(54)
def s54(t, c):
    """He looks up at us. The knife slows, and stops. He waits for the answer."""
    T = dur(54); st = ease(t, .9, 1.5); b = patient(t * .7, 6); h = b.p.P["head"]; cam = cam_(h + V3(*path(t, (0, .6, 8.4, -6.8), (T * .5, -.5, 7.4, -5.6), (T, .2, 6.4, -4.7))), h + V3(*path(t, (0, .1, -1.1, -.9), (T, 0, -.5, -.4))), 54, t, float(path(t, (0, 5.), (T * .5, -4.), (T, 3.))[0]), .5); a, m, q = _back(t, cam, 1 - .82 * st, 1.15); lk = .22 * math.sin(t * 2.1)
    ex = blink(mix(dict(JOY, smile=.7, teeth=.6, brow=.07, knit=-.5, look=(lk, .35)), dict(smile=.30, brow=.12, knit=-.95, lid=.04, pop=(.35, .35), look=(lk, .38), open=.05, pupil=1.25), ease(t, .55, 1.15)), t, .60, 1.75)
    return scene(cam, sickbay(), [table(), Who("hurt1", b, ex, t, group="t"), Mine(a, cam, t, extra=m)], t, focus=10, post=seen(t, lambda im, cam: glint(im, cam, q, math.exp(-((t - 1.52) / .09) ** 2), .8)))
