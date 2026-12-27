"""Shots 13 to 26: the gift, the wedding, the hut, the secret and the knife."""
from film import *
from scenes1 import *
HUT = lambda: once("hut", lambda: Room(fire=(8., GROUND + 1.6, 6.), door=.55))
FIRE = np.array([8., GROUND, 6.])
HG = (1.05, .86, .74)                                          # figures lit by the hearth
HS = (.75, .15, .9)                                            # light comes from low on the right
WHIDE = lambda p, L: HUT().wall_plane(p, L)
def petals(im, cam, t, n=46, seed=3, col=("#d8342e", "#f6ecd8", "#e9a93a"), box=(13, 26, 14)):
    """Drawn petals tumbling through the air."""
    r = np.random.default_rng(seed); im = np.ascontiguousarray(im)
    for i in range(n):
        p = np.array([r.uniform(-box[0], box[0]), r.uniform(0, box[1]), r.uniform(-10, box[2])]); v = r.uniform(5, 9); ph, w, s = r.uniform(0, 6.3), r.uniform(5, 9), r.uniform(.16, .30); y = GROUND + 20 - (p[1] + v * t) % box[1]; q = cam.proj(np.array([[p[0] + 1.1 * math.sin(t * 2 + ph), y, p[2]]]))[0]
        if q[2] < 2 or y < GROUND: continue
        k = cam.f / q[2] * s; a = np.linspace(0, 2 * np.pi, 14, endpoint=False); e = np.c_[np.cos(a) * k, np.sin(a) * k * (.25 + .75 * abs(math.sin(t * w + ph)))]; c_, s_ = math.cos(t * w * .6 + ph), math.sin(t * w * .6 + ph); P = np.round((e @ np.array([[c_, s_], [-s_, c_]]) + q[:2]) * 16).astype(np.int32); cv2.fillPoly(im, [P], [float(x) / 255 for x in bgr(col[i % len(col)])], cv2.LINE_AA, 4); cv2.polylines(im, [P], True, [.05, .03, .08], max(1, int(round(k * .11))), cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- 13 "If they cannot beat him, they will send him a gift:"
@shot(13)
def s13(t, c):
    v = 7.6; d = v * t; it = []; b = walk(actor("bride"), d, 0, -17, step=5.4, arms=False, heavy=.7); w = 2 * math.pi * b.p.ph
    b.hand("L", (.04, -.66, .40), (1, -.3, -.6), (-1, -.12, .12), (0, .35, 1), 16, 1, (6, 4)).hand("R", (.04, -.60, .47), (1, -.3, -.6), (-1, -.12, .12), (0, .35, 1), 16, 1, (6, 4)); b.done(); sm = ease(t, 1.5, 2.1)
    it.append(Fig("bride", b, dict(lid=.42 - .1 * sm, low=.05, look=(.55 * math.sin(t * 1.9), 0), smile=.35 + .5 * sm, squint=(.1 * sm, .25 * sm), arch=(.2, .3 + .5 * sm)), sway=(.1 * math.sin(w), 0)))
    for i, (x, z, ph) in enumerate([(-4.4, -22, .1), (4.5, -23, .6)]):
        e = walk(actor("warrior"), d, x, z, 0, step=5.4, arms="L" if x < 0 else "R", cadence=ph); S = "R" if x < 0 else "L"; h, q = e.grip(S, (.42, -.25, .5), (0, 1, .04), (-.2, .1, 1), pole=(1, -.6, -.5), flip=-1 if S == "R" else 1); e.done(); it.append(Fig("warrior", e, dict(look=(.7 if x < 0 else -.7, 0), lid=.4, knit=.7, smile=-.3, sweat=.5, st=t), sk=f"e{i}", extra=[spear_mesh(h - q * (h[1] - GROUND - .8), h + q * 6.5)]))
    for i, (look, x, z, yaw, pp) in enumerate([("man_o", -10.6, 1.5, 112, (1.2, .8)), ("woman_w", 7.8, 2.0, -120, (.8, .4)), ("man_b", -8.6, -8, 100, (.9, 1.2)), ("woman_o", 8.8, -9, -100, (.5, .9)), ("elder", 10.4, -2.5, -108, (.6, .8))]):
        a = Act(actor(look), x, z, yaw); f = ease(t, .2 + .15 * i, .6 + .15 * i); tr = math.degrees(math.atan2(0 - x, (-17 + d) - z)) - yaw; tr = (tr + 180) % 360 - 180; a.torso(0, .15, -.3 * f, (0, 0, 0), (4 - 7 * f, tr * .3, 0), (2 - 5 * f, np.clip(tr, -70, 70), 4)); a.stand(.1, .2); a.hand("L", (.25, -.8 + .3 * f, .3), curl=24); a.hand("R", lerp((.3, -.82, .15), (.05, .02, .62), f if i in (0, 3) else 0), (1, -.8, 0), lerp((0, -1, .3), (-.6, .8, .1), f if i in (0, 3) else 0), lerp((1, 0, .2), (.3, 0, 1), f if i in (0, 3) else 0), 16, 3); a.done(); it.append(Fig(look, a, dict(open=.55 * f, wide=.8, pop=tuple(q * f for q in pp), brow=.12 * f, knit=-.4), sk=f"v{i}", blur=1.6 if z > 3 else 0))
    k = t / 2.3; cam = Cam((3.4 - 3.2 * k, -2.6 + 1.6 * k, 19.5 - 1.5 * k), (.4 - .3 * k, 1.4 + .6 * k, -10 + 7 * k), 48, roll=-2.5 + 2.5 * k); return dict(cam=cam, bg=lambda cam: VILL().render(cam, focus=26, blur=.7, t=t), light=(-.55, .8, .55), shadow=dict(blur=4, dark=.5), items=it)

# ---------------------------------------------------------------- 14 "a beautiful bride."
@shot(14)
def s14(t, c):
    w = ease(t, .35, .62); a = Act(actor("bride"), 0, 0, 12); a.torso(0, 0, 0, (0, 0, 0), (2, 0, 2 - 4 * w), (6 - 8 * w, 26 - 36 * w, 5 - 13 * w)); a.stand().hand("L", (.3, -.8, .2)).hand("R", (.3, -.8, .2)); a.done(); k = t / 1.115; cam = Cam((-.6 + .8 * k, 7.7, 10.6 - 1.1 * k), (.1, 7.75, 0), 40, roll=2 - 3 * k)
    return dict(cam=cam, bg=lambda cam: VILL().render(cam, focus=10, blur=1.15, t=t), items=[Fig("bride", a, dict(lid=.55 - .22 * w, look=(-.75 + .8 * w, 0), smile=.25 + 1.0 * w, smirk=.7 * (1 - w), squint=(.05 + .1 * w, .35 - .2 * w), arch=(.1, .8 * (1 - w) + .2), brow=.04 * w, wide=1 + .1 * w), sdir=(-.5, 1, .7), shadow=False)], post=lambda im, cam: petals(im, cam, t + 1, 14, 5, box=(5, 16, 7)))

# ---------------------------------------------------------------- 15 "The Luo elders warn him:"
@shot(15)
def s15(t, c):
    wg = math.sin(max(0, t - .25) * 15) * ease(t, .2, .35); aw = ease(t, .75, 1.15); a = Act(actor("elder"), -2.9, .6, 58); a.torso(0, .15 - .3 * abs(wg) * .5, .4, (0, 0, 0), (2, 0, 3 * wg), (-24, -6, 4 * wg)); a.hand("R", (.10, .62 + .05 * wg, .52), (1, -.3, -.2), (.22 * wg, 1, .35), (.6, 0, -.7), (4, 68, 74, 78), 0, (40, 30)); h, d = a.grip("L", (.35, -.42, .45), (0, 1, 0), (.3, 0, 1), pole=(1, -.5, -.4)); a.foot("L", .1, .4, 12, pitch=14).foot("R", .1, -.2, 12, pitch=14); a.done()
    l = Act(actor("luanda"), 3.1, -1.0, -34 + 14 * aw); l.torso(0, .1, 0, (0, 0, 0), (-3, 4 + 18 * aw, 0), (12 - 22 * aw, -14 + 62 * aw, 5 * aw)); l.hand("L", (.12, -.42, .40), (1, -.6, .1), (-1, .12, .25), (0, .5, 1), 40, 0).hand("R", (.10, -.34, .50), (1, -.7, .1), (-1, .05, .2), (0, .6, 1), 40, 0); l.stand(.3, .2, 14).done()
    m = .35 + .55 * abs(math.sin(t * 13)); k = t / 1.5; cam = Cam((-1.8 + 1.0 * k, 2.6, 20.5 - 2 * k), (.1, 5.3, 0), 45, roll=2 - k)
    return dict(cam=cam, bg=lambda cam: VILL().render(cam, focus=20, blur=.9, t=t), light=(-.55, .8, .55), items=[Fig("elder", a, dict(open=m, teeth=.3, knit=1.2, brow=.04, pop=(.75, .35), look=(.4, .7), stretch=.08 * m, sweat=.4, st=t * 2), extra=[tube([h - d * (h[1] - GROUND), h + d * 2.4], .13, "wood", "spear")]), Fig("luanda", l, dict(lid=.45 + .5 * aw, look=(-.5 * (1 - aw), -.6), smile=.8 + .3 * aw, smirk=.6, arch=(0, .6), wide=1.1, brow=.03))])

# ---------------------------------------------------------------- 16 "never trust a gift from your enemy."
@shot(16)
def s16(t, c):
    f = ease(t, .82, 1.0); sh_ = math.sin(t * 24) * .06 * f; a = Act(actor("elder"), 0, 0, -8); a.torso(.1 * math.sin(t * 5), .1, .8 * f, (0, 0, 0), (8 + 8 * f, 4 * math.sin(t * 4), 0), (-20 - 4 * f, 4 * math.sin(t * 5), 5 * math.sin(t * 3.3)))
    for S in "LR": a.hand(S, lerp((.24, -.05, .66), (.02, .10 + sh_, .60), f), (1, -.7, -.1), lerp((.25, .45, .8), (-.25, 1, .1), f), lerp((.1, -.9, .3), (.5, 0, .9), f), 14 + 62 * f, 8 * (1 - f), (14 + 28 * f, 8 + 22 * f))
    a.stand(.2).done(); m = max(.12, say(T0[15] + t, .9)); k = t / 1.64; cam = Cam((1.0 - 1.2 * k, 9.4, 12.2 - 2.0 * k), (0, 4.5 + .4 * k, 1.0), 42, roll=-3 + 3 * k); L = Act(actor("luanda"), 4.7, 7.6, 188); L.torso(); L.stand().fist("L", (.4, -.8, 0)).fist("R", (.4, -.8, 0)).done()
    return dict(cam=cam, bg=lambda cam: VILL().render(cam, focus=11, blur=1., t=t), light=(-.55, .8, .55), items=[Fig("elder", a, dict(open=m, teeth=.45, knit=1.1 * f - .5 * (1 - f), brow=.14 * (1 - f) + .02, pop=(.6 + .5 * f, .9 - .2 * f), look=(0, .55), stretch=.12 * m, tear=.0, sweat=.6, st=t * 2, smile=-.6), sdir=(-.5, 1, .7))])

# ---------------------------------------------------------------- 17 "He marries her anyway."
@shot(17)
def s17(t, c):
    up = ease(t, .22, .52); q = spring(t - .5, 3, 5); b_ = abs(math.sin(math.pi * (t * 2.3))) * ease(t, .5, .7); top = np.array([.15, 10.6 + .25 * q + .3 * b_, 1.4]); mid = lerp((-.1, -1.0, 1.6), top, up); it = []
    l = Act(actor("luanda"), -2.55, 0, 14); l.torso(0, .25 - .2 * b_, 0, (0, 0, 0), (-6 * up, 0, -3 * up), (-8 * up, 12 * up, 4)); l.hand("L", (0, 0, 0), (1, .2, -.4), lerp((0, -1, .2), (0, 1, .1), up), lerp((0, 0, 1), (.6, 0, -.8), up), 62, 0, (40, 26), w=mid + [-.25, -.55 * up + .3 * (1 - up), 0]).fist("R", lerp((.45, -.8, .1), (.55, .72, .2), up), f=lerp((0, -1, .3), (0, 1, 0), up), n=(1, 0, 0)); l.stand(.4).done()
    b = Act(actor("bride"), 2.6, .7, -12); b.torso(0, .1 - .1 * b_, 0, (0, 0, 0), (-3 * up, 0, 3 * up), (-5, -14, -5)); b.hand("R", (0, 0, 0), (1, .1, -.4), lerp((0, -1, .2), (-.3, 1, 0), up), lerp((0, 0, 1), (.6, 0, -.8), up), 58, 0, (40, 26), w=mid + [.10, -.95 * up + .3 * (1 - up), .45]).hand("L", (.42, -.72, .25), curl=22); b.stand(.1).done()
    it += [Fig("luanda", l, dict(open=.75 * up, teeth=1, smile=1.2, squint=(.2, .2), lid=.35, wide=1.15, stretch=.08 * up, brow=.04)), Fig("bride", b, dict(smile=1.0, look=(-.7 + .5 * up, 0), lid=.45, smirk=.4, arch=(0, .6), squint=(.05, .25)))]
    it += crowd([("man_b", -8.0, -8, 14, up), ("woman_o", 7.6, -7, -12, up), ("man_w", 12.4, -11, -16, up), ("woman_b", -12.8, -12, 16, up), ("man_o", .5, -13, 0, up), ("woman_w", -9.8, -20, 8, up)], t + 3)
    k = t / 1.22; cam = Cam((.6 - .8 * k, -5.6 + .4 * k, 24.5 - 2.2 * k), (-.1, 1.9 + .9 * k, 0), 48, roll=2 - 3 * k); return dict(cam=cam, bg=lambda cam: VILL().render(cam, focus=22, blur=.7, t=t), light=(-.55, .8, .55), shadow=dict(blur=4, dark=.5), items=it, post=lambda im, cam: petals(im, cam, t + 2))

# ---------------------------------------------------------------- the hut
def hutshot(cam, items, t, focus=20., blur=.9, cast_=True, light=None, pre=None, post=None, dark=.6): return dict(cam=cam, bg=lambda cam: HUT().render(cam, focus, blur, t), items=items, light=(FIRE + [0, 3.2, 0] if light is None else np.array(light, float)) if cast_ else None, shadow=dict(plane=lambda V, L: HUT().wall_plane(V, L), blur=9, dark=dark, col="#120a1e"), pre=pre, post=post)
def hearth(t, pot=True, blur=0.):
    o = [Obj(logs(FIRE), at=FIRE, grade=HG, shadow=False, blur=blur, back=lambda cv, cam_, W0, ppu: flames(cv, cam_, FIRE + [0, .9, 0], t, 2.6 if pot else 3.4, 1.7, 5, W0), extra=np.array([FIRE + [x, y, 0] for x in (-3.5, 3.5) for y in (0, 6)]))]
    if pot: o.append(Obj([lathe([(0, 0), (1.3, .1), (2.35, 1.1), (2.45, 2.0), (1.75, 3.1), (1.6, 3.4), (1.95, 3.75), (1.8, 3.8), (1.5, 3.45), (1.45, 3.0)], "clay", FIRE + [0, 2.0, 0], n=40)], at=FIRE + [0, 3.5, 0], grade=HG, shadow=False, sdir=(0, -1, .6)))
    return o

# ---------------------------------------------------------------- 18 "She cooks for him. She sings for him."
@shot(18)
def s18(t, c):
    sg = ease(t, .98, 1.18); w = t * 6.5; a = Act(actor("bride"), .9, 5.0, 76).sink(1., -2.); a.torso(0, .2, 0, (0, 0, 0), (16 - 12 * sg, 4 * math.sin(w), 3 * math.sin(t * 5) * sg), (10 - 26 * sg, -14 - 16 * sg, 8 * math.sin(t * 5) * sg)); a.foot("L").foot("R"); tip = FIRE + np.array([-.2 + .5 * math.cos(w), 4.6, .3 * math.sin(w)]); hd = tip + np.array([-.7 + .3 * math.cos(w), 4.1, .4 + .2 * math.sin(w)]); dd = nrm(hd - tip); a.grip("R", hd, dd, (.4, .6, .3), pole=(1, -.4, -.3), world=True); a.hand("L", lerp((.25, -.6, .55), (.28, -.18, .55), sg), (1, -.6, -.2), lerp((0, -.4, 1), (.2, .9, .4), sg), lerp((.2, 1, .3), (.3, -.4, -1), sg), 16, 6); a.done(); m = .30 + .5 * abs(math.sin(t * 8))
    l = Act(actor("luanda_home"), -2.4, -12.5, 24).sink(1., -2.); l.torso(0, .8, -.6, (0, 0, 0), (4, 0, 3 * math.sin(t * 5)), (2, 10, 7 * math.sin(t * 5))); l.foot("L", .5).foot("R", .5).hand("L", (.3, -.72, .45)).hand("R", (.3, -.72, .45)).done()
    st = lambda cv, cam_, W0, ppu: [cv.line(cam_.proj(np.array([FIRE + np.array([-.6 + .7 * i + .5 * math.sin(u * 5 + t * 5 + i * 2), 6.2 + u * 3.4 + ((t * 1.6 + i * .3) % 1) * 1.6, 0]) for u in np.linspace(0, 1, 12)]))[:, :2], W0 * .8, C["cream"], sm=0, t0=8, t1=8) for i in range(3)]
    k = t / 1.96; cam = Cam((2.6 + 1.4 * k, -.6 + .6 * k, 25.6 - 1.6 * k), (4.4, .2, 0), 47, roll=1.5 - 2 * k); H_ = hearth(t); H_[1].marks = st; H_[1].ext = np.array([FIRE + [0, 12.5, 0], FIRE + [-2, 8, 0]])
    return hutshot(cam, [Fig("bride", a, dict(open=m * sg, teeth=.4 * sg, smile=.7 + .4 * sg, lid=.45 + .35 * sg, look=(.2 * (1 - sg), -.5 * (1 - sg)), brow=.08 * sg, stretch=.05 * m * sg, squint=(.1, .1)), grade=HG, sdir=(1, -.1, .4), extra=[tube([tip - dd * .8, hd + dd * 1.3], .12, "wood", "spear")]), Fig("luanda_home", l, dict(smile=1.0, squint=(.12, .12), lid=.38, wide=1.1, smirk=.3, look=(.6, .1)), grade=(.80, .66, .66), sdir=HS)] + H_, t, 21, .8)

# ---------------------------------------------------------------- 19 "And she watches."
@shot(19)
def s19(t, c):
    s = ease(t, .30, .48); a = Act(actor("bride"), 0, 3, -10); a.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (5, 12 - 8 * s, -3 - 3 * s)); a.stand().hand("L", (.3, -.8, .2)).hand("R", (.3, -.8, .2)); a.done(); k = t / .994; cam = Cam((.1, 8.15, 11.2 - .8 * k), (.05, 8.1, 3), 36, roll=-2 * k)
    return hutshot(cam, [Fig("bride", a, dict(lid=.36 + .16 * s, look=(-.15 + 1.05 * s, -.35 * (1 - s)), smile=.75 * (1 - s) - .15 * s, squint=(.1 + .25 * s, .1 + .1 * s), arch=(0, .8 * s), smirk=.4 * s, brow=.02 - .03 * s, knit=.5 * s), grade=HG, sdir=(1, .25, .7), shadow=False)], t, 9, 1.2, False)

# ---------------------------------------------------------------- 20 "Then one season, he falls sick."
@shot(20)
def s20(t, c):
    f = ease(t, 1.36, 1.84) ** 1.6; st = ease(t, .15, .55); s2 = ease(t, .75, 1.1); sw = math.sin(t * 3.4); q = spring(t - 1.86, 4, 7); a = Act(actor("luanda_home"), -1.8, -3.0, 16).sink(f); a.torso(.55 * sw * (1 - f) + .5 * s2, .35 + .5 * s2 * (1 - f) - .15 * abs(q), .4, (4 + 8 * f, 0, 6 * sw * (1 - f)), (14 + 8 * s2 + 14 * f + 5 * q, -8, -9 * sw * (1 - f)), (20 + 6 * s2 + 10 * f + 8 * q, 8 * sw, 12 * sw + 6))
    a.foot("L", .3 + .25 * st, .4 + .9 * s2, 16, lift=1.0 * math.sin(math.pi * s2) if 0 < s2 < 1 else 0).foot("R", .4 * st, -.6, 18, lift=.6 * math.sin(math.pi * st) if 0 < st < 1 else 0); a.hand("R", (-.30, -.30, .42), (1, -.5, .2), (-1, .25, .1), (.1, .2, 1), 22, 7); a.hand("L", lerp((.62, -.35 + .12 * sw, .35), (.35, -.95, .50), f), (1, -.2, -.3), lerp((.5, -.5, .5), (.1, -.75, .7), f), (0, 1, .5), 14, 9); a.done(); p = a.p
    b = Act(actor("bride"), -7.4, -13.0, 22); b.torso(0, .1, 0, (0, 0, 0), (3, 0, 0), (8, -6, 0)); b.stand().hand("L", (.12, -.42, .5), (1, -.4, 0), (-1, .1, .2), (0, .6, 1), 22).hand("R", (.12, -.48, .5), (1, -.4, 0), (-1, .1, .2), (0, .6, 1), 22).done()
    k = t / 2.16; cam = Cam(np.array([-2.5 + 1.0 * k, -3.4 + .2 * k, 24.0 - 2.4 * k]) + jitter(t, [1.86], .28), (.3, 1.4 - 2.6 * ease(t, 1.3, 2.0), -3), 45, roll=3 * sw)
    return hutshot(cam, [Fig("luanda_home", a, dict(lid=.55, low=.12, look=(.3 * sw, -.3), knit=-.9, brow=.05, open=.28 + .35 * f, teeth=.3, smile=-1., sweat=1., st=t * 2.5, wide=.95, jawx=.2 * sw, stretch=.08), grade=HG, sdir=HS, cracks=dict(amount=.35, glow=.5, n=12, where=("torso", "arms"), seed=4)), Fig("bride", b, dict(lid=.45, look=(-.5, -.1), smile=-.1, squint=(0, .25), arch=(0, .8)), grade=(.78, .62, .64), sdir=HS)], t, 21, .8, pre=lambda im, cam: dust(im, cam, [(-2.4, 2.4, t - 1.86, 2), (.4, 2.4, t - 1.87, 3)], "#d08a58"))

# ---------------------------------------------------------------- 21 "Fever burns through the stone."
@shot(21)
def s21(t, c):
    pu = .5 + .5 * math.sin(t * 8.5); sw = math.sin(t * 2.6); a = Act(actor("luanda_home"), 0, 3, 0); a.torso(0, 0, 0, (0, 0, 0), (2 + 2 * pu, 0, 0), (-6 + 8 * sw, 12 * sw, 9 * math.sin(t * 2.1 + .6))); a.stand().fist("L", (.4, -.8, .1)).fist("R", (.4, -.8, .1)).done(); k = t / 1.7; cam = Cam((.3, 9.0, 11.9 - 1.2 * k), (.0, 9.05, 3), 38, roll=2.5 * sw); hot = np.array(bgr("#d8421f"), np.float32)
    return hutshot(cam, [Fig("luanda_home", a, dict(lid=.72 - .14 * pu, low=.16, look=(.2 * sw, .5), knit=-.8, brow=.03, open=.30 + .25 * pu, teeth=.75, smile=-.9, sweat=1., st=t * 2.6, stretch=.05 * pu, squint=(.2, .05)), grade=(1.10, .84, .70), sdir=(1, .1, .8), shadow=False, tone=lambda C_: C_ * (1 - .10 - .14 * pu) + hot * (.10 + .14 * pu), cracks=dict(amount=.25 + .75 * k + .1 * pu, glow=.45 + .75 * pu, n=13, where=("head", "torso", "arms"), seed=12))], t, 10, 1.2, False, post=lambda im, cam: im * (1 + np.array([-.02, .01, .07], np.float32) * pu))

# ---------------------------------------------------------------- lying down
LIE = np.stack([np.array([0, 0, -1.]), np.array([-1., 0, 0]), np.array([0, 1., 0])], 1)     # head to the left, face up
def lying(t, prop=0., turn=0., nod=0.):
    a = Act(actor("luanda_home"), R=LIE); b = a.b; a.p.torso(np.array([3.4, GROUND + 1.45, 3.]) - b.head["root"], LIE, LIE @ euler(2 + 26 * prop, 0, 0), LIE @ euler(2 + 34 * prop + nod, -turn, 0)); a.sh = b.solve(a.p.G, a.p.root)[1]; return a
def blanket(x0=-1.2, x1=13.5, z=3., hgt=2.75, t=0., side=3.6):
    """A blue blanket over the sleeper: long folds, a striped border."""
    nx, nz = 60, 34; V, A = [], []; br = .10 * math.sin(t * 2.4)
    for i in range(nx):
        u = i / (nx - 1); x = x0 + (x1 - x0) * u; h = hgt + br * (1 - u) - .9 * sstep(u, .25, .5) + .55 * math.exp(-((u - .95) / .05) ** 2)
        for j in range(nz): v = -1 + 2 * j / (nz - 1); w = side * (1 - .16 * u); y = GROUND + .06 + h * max(0, 1 - abs(v) ** 2.6) + .10 * math.sin(v * 9 + 2 * math.sin(u * 7)) * (1 - abs(v)) + .06 * math.sin(u * 40 + v * 3) * abs(v); V.append((x + .18 * math.sin(v * 5), y, z + v * w)); A.append((u, v))
    T = tris([[i * nz + j, i * nz + j + 1, (i + 1) * nz + j + 1, (i + 1) * nz + j] for i in range(nx - 1) for j in range(nz - 1)]); m = Mesh(np.array(V), T, np.full(len(T), ID["blue"]), "prop"); m.A = np.array(A)
    def pt(a): u = a[:, 0]; id = np.full(len(u), ID["blue"]); id[(u > .035) & (u < .085) | (u > .12) & (u < .14)] = ID["cream"]; id[(u > .05) & (u < .07)] = ID["red"]; return id
    m.paint = pt; m.edges = [ID["cream"], ID["red"]]; return m
def folds(m, nx=60, nz=34):
    P = m.V.reshape(nx, nz, 3)
    def f(cv, cam_, W0, ppu):
        L = liner(cv, cam_, 0)
        for j, a, b in ((20, 8, 30), (24, 14, 44), (28, 6, 26), (17, 24, 50), (30, 30, 55), (12, 10, 26)): L(P[a:b, j] + [0, .04, 0], W0 * .7, t=22, eps=.2)
    return f
def headrest(at, h=1.4): return lathe([(0, 0), (1.0, .05), (.42, .3 * h), (.40, .7 * h), (1.25, .9 * h), (1.2, h), (0, .9 * h)], "wood", at, n=28)

# ---------------------------------------------------------------- 22 "He calls her close and whispers his secret:"
@shot(22)
def s22(t, c):
    cl = ease(t, .35, 1.15); wh = say(T0[21] + t, .4) * ease(t, .9, 1.2); a = lying(t, .10, 34 * cl + 10, 0); rise = 1 - ease(t, .7, 1.15); a.hand("R", (0, 0, 0), (-.2, .2, 1), (0, 0, 0) if 0 else lerp((-.4, .3, .8), (-.4, .1, .6), .5), (0, 1, .2), 22, 6, w=a.p.root * 0 + lerp((2.6, -4.6, 4.9), (-1.6, -1.2 + .5 * math.sin(t * 9), 4.9), rise)); a.hand("L", (.2, -.8, .3), curl=30); ft = [(12.2, GROUND + 1.5, 3 + s_ * 1.0) for s_ in (-1, 1)]; a.foot("L", w=ft[0]).foot("R", w=ft[1]); a.done(); hd = a.p.at("head", (0, .5, 0))
    b = Act(actor("bride"), hd[0] + 1.6, hd[2] - 5.0, -6).sink(1., -2.); b.torso(0, .4 + 1.5 * cl, -.2 - 1.2 * cl, (4 * cl, 0, 0), (8 + 58 * cl, -8 * cl, 4 * cl), (8 + 30 * cl, 48 * cl, 16 * cl)); b.foot("L").foot("R"); [b.hand(S, (0, 0, 0), curl=18, f=(0, -.6, 1), n=(0, 1, .4), w=np.array([hd[0] + 1.6 + sg * 1.5, GROUND + 3.0, hd[2] - 3.5])) for S, sg in (("L", 1), ("R", -1))]; b.done(); bl = blanket(hd[0] + 4.4, 14, t=t); mat = lathe([(0, 0), (8.2, 0), (8.4, .18), (8.2, .3), (0, .3)], "ochre", (0, 0, 0), n=60); mat.V = mat.V * [1.25, 1, .62] + [3.2, GROUND, 3.2]
    k = t / 2.29; cam = Cam((-2.0 - 1.6 * k, 1.8 - .8 * k, 23.5 - 5.5 * k), (-2.0 - 1.4 * k, -2.0 - 1.7 * k, 1), 45, roll=-1.5 + 1.5 * k)
    return hutshot(cam, [Obj([mat], at=(0, GROUND, 9), grade=HG, shadow=False, z=60, lw=.8), Obj([headrest(np.array([hd[0] + .1, GROUND + .2, hd[2]]), max(.5, hd[1] - GROUND - 1.15))], grade=HG, z=30), Fig("luanda_home", a, dict(lid=.6, low=.1, look=(-.3, .3), open=.12 + wh, teeth=.2, knit=-.6, sweat=.8, st=t * 2, smile=-.4), grade=HG, sdir=(1, .3, .5), z=24, sway=(0, 0)), Obj([bl], grade=HG, marks=folds(bl), z=20, sdir=(1, .4, .5)), Fig("bride", b, dict(lid=.5, look=(-.4, -.5), smile=.1, brow=.04, squint=(0, .15)), grade=HG, sdir=(1, .4, .4), z=32)], t, 19, .8)

# ---------------------------------------------------------------- 23 "My body cannot be cut."
@shot(23)
def s23(t, c):
    m = say(T0[22] + t, .34); g = ease(t, .7, 1.0); a = Act(actor("luanda_home"), 0, 3, 0); a.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (-10 + 6 * g, 16 - 6 * g, -13 + 4 * math.sin(t * 2))); a.stand().fist("L", (.4, -.8, .1)).fist("R", (.4, -.8, .1)).done(); k = t / 1.4; cam = Cam((.5 - .4 * k, 8.6, 10.7 - .8 * k), (.05, 8.95, 3), 35, roll=-16 + 4 * k)
    return hutshot(cam, [Fig("luanda_home", a, dict(lid=.42, low=.12, look=(.75 - .5 * g, 0), open=.10 + m, teeth=.75, smile=-.3 + .6 * g, knit=.4 + .6 * g, brow=-.01, sweat=.9, st=t * 2, sneer=.5 * g, stretch=.10 * m), grade=(1.08, .84, .72), sdir=(1, .2, .7), shadow=False, cracks=dict(amount=.45, glow=.35 + .15 * math.sin(t * 8), n=9, where=("head", "torso"), seed=12))], t, 9, 1.2, False)

# ---------------------------------------------------------------- 24 "Treat my shadow, not my body."
def sitter(t, x, z, yaw, bow=0.):
    l = Act(actor("luanda_home"), x, z, yaw).sink(1., -2.); l.torso(0, 1.0, -.6, (0, 0, 0), (10 + 16 * bow, 0, 2 * math.sin(t * 2)), (10 + 28 * bow, 0, 4 * math.sin(t * 1.4))); l.foot("L", .5).foot("R", .5).hand("L", (.3, -.75, .4)).hand("R", (.3, -.75, .4)).done(); return l
class Ghost(Fig):
    """Someone out of the picture whose shadow is in it."""
    def draw(s, *a, **k): return None
@shot(24)
def s24(t, c):
    s1 = ease(t, .55, .72) * (1 - ease(t, 1.02, 1.18)); sl = ease(t, 1.1, 1.4); a = Act(actor("bride"), -1.0, 6.4, 6); a.torso(0, 0, 0, (0, 0, 0), (2, 0, 0), (4, 24 * s1 - 6, -4 - 5 * sl)); a.stand().hand("L", (.3, -.8, .2)).hand("R", (.3, -.8, .2)).done(); k = t / 1.8; cam = Cam((-.4, 7.9, 16.8 - 1.2 * k), (-.35, 8.2, 6), 42, roll=2 * k); l = sitter(t, 11.0, -10, -70, .15)
    return hutshot(cam, [Fig("bride", a, dict(lid=.18 + .25 * sl, look=(.95 * s1, .1 * s1), pop=(.7 * (1 - sl), .35 * (1 - sl)), brow=.09 * (1 - sl), open=.18 * (1 - sl), teeth=.3, smile=1.0 * sl, smirk=.8 * sl, squint=(.05 * sl, .4 * sl), arch=(0, .7 * sl)), grade=HG, sdir=(1, .2, .7), shadow=False), Ghost("luanda_home", l)], t, 11, .7, dark=.80, light=(6.6, -6.0, 16))

# ---------------------------------------------------------------- 25 "She takes a knife to his shadow on the wall. And the shadow bleeds."
def wallp(az, y): return np.array([(27 - .12) * math.sin(az), y, -(27 - .12) * math.cos(az)])
def bleed(im, cam, t, az, y, L=2.3, tilt=.35):
    """A glowing cut in the shadow; then it runs."""
    c_ = ease(t, .82, .94)
    if c_ <= 0: return im
    im = np.ascontiguousarray(im); col = [float(v) / 255 for v in bgr("#c81a22")]; ink = [.05, .03, .09]; r = np.random.default_rng(4); lens = lambda n=16: [(u, .30 * (1 - (2 * u - 1) ** 2)) for u in np.linspace(0, c_, n)]; P = np.array([wallp(az + (u - .5) * L / 27, y + (u - .5) * L * tilt + s * w) for s, seq in ((1, lens()), (-1, lens()[::-1])) for u, w in seq]); q = cam.proj(P)[:, :2]
    k = cam.f / 32; drips = []
    for i in range(15):
        u = (i + .5) / 15; s0 = .95 + 1.35 * r.random() ** .7 if i % 3 else .9 + .3 * r.random(); v = max(0, t - s0); ln = min((1.0 + 2.6 * r.random()) * v + (13. + 8 * r.random()) * max(0, t - 2.55 - .25 * r.random()) ** 1.25, y - GROUND + .2)
        if ln <= .05: continue
        w = r.uniform(.10, .24) * (1 + 1.1 * ease(t, 2.6, 3.2)); a0 = az + (u - .5) * L * .94 / 27; y0 = y + (u - .5) * L * tilt; n = 14; ys = np.linspace(0, ln, n); wd = w * np.r_[np.linspace(1.3, .7, n - 3), [.95, 1.15, .7]]; wb = .07 * np.sin(ys * 1.3 + i); D = [wallp(a0 + (wb[j] + wd[j]) / 27, y0 - ys[j]) for j in range(n)] + [wallp(a0 + wb[-1] / 27, y0 - ln - wd[-2] * .7)] + [wallp(a0 + (wb[j] - wd[j]) / 27, y0 - ys[j]) for j in range(n - 1, -1, -1)]; drips.append(cam.proj(np.array(D))[:, :2])
    g = np.zeros((H // 4, W // 4), np.float32); cv2.fillPoly(g, [np.round(q / 4).astype(np.int32)], 1.); g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 14), (W, H))[..., None]; im = np.ascontiguousarray(np.clip(im + g * np.array([.10, .12, .85], np.float32) * (1.1 * math.exp(-3 * max(0, t - .9)) + .45), 0, 1).astype(np.float32)); th = max(2, int(k * .085)); sh = lambda p: [np.round(p * 16).astype(np.int32)]
    for d in drips: cv2.polylines(im, sh(d), True, ink, th * 2, cv2.LINE_AA, 4)
    cv2.polylines(im, sh(q), True, ink, th * 2, cv2.LINE_AA, 4); [cv2.fillPoly(im, sh(d), col, cv2.LINE_AA, 4) for d in drips]; cv2.fillPoly(im, sh(q), col, cv2.LINE_AA, 4)
    for d in drips[::2]: m = len(d) // 2; cv2.polylines(im, sh((d[2:m - 3] * .72 + d[::-1][2:m - 3] * .28)), False, [.45, .45, .95], max(1, th // 2), cv2.LINE_AA, 4)
    return im
@shot(25)
def s25(t, c):
    ra = ease(t, .05, .55); sl = ease(t, .74, .94); bk = ease(t, 1.15, 1.7); shk = ease(t, 2.5, 2.8); az, y = -.09, 3.0; l = sitter(t, 4.0, -15, -90, .4); wp = wallp(az, y); a = Act(actor("bride"), 5.6 + .5 * bk - .5 * shk, -20.6 + 2.2 * bk, 205 + 60 * bk + 58 * shk); a.torso(0, .2, .3 * sl, (0, 0, 0), (2 + 8 * sl - 14 * shk, 0, -4 * ra), (-4, 28 - 40 * bk - 20 * shk, 0)); a.stand(.2, .3)
    p0 = np.array([5.4, 1.5, -18.8]); p1 = np.array([1.9, 9.4, -22.6]); p2 = np.array([-1.0, 3.6, -24.0]); w = lerp(lerp(p0, p1, ra), p2, sl); rest = a.shoulder("L") + a.L2W("L", (.35, -.55, .45)) * a.La; w = lerp(w, rest, bk); d = nrm(lerp(lerp((-.2, .9, -.4), (-.4, .8, -.7), ra), (-.85, -.55, -.55), sl) * (1 - bk) + np.array([-.2, .9, .4]) * bk)
    a.grip("L", w, d, (.3, .3, 1), pole=(1, -.3, -.4), world=True); a.hand("R", lerp((.3, -.8, .2), (.06, .06, .50), shk), (1, -.6, -.1), lerp((0, -1, .3), (-.35, .9, .1), shk), lerp((1, 0, .2), (.3, 0, 1), shk), 18, 7); a.done(); kn = [tube([w - d * .9, w + d * .7], .17, "wood", "spear")] + [m for m in spear_mesh(w + d * .2, w + d * 3.4, r=.05, blade=2.9, bw=.34)]
    z1 = ease(t, 2.62, 2.92); cam = Cam(lerp(lerp((1.1, 1.0, 9.0), (1.0, 1.2, 6.0), ease(t, 0, 2.6)), (1.0, 4.6, .6), z1) + jitter(t, [.86], .16), lerp((.5, 1.9, -24), (2.7, 4.3, -21), z1), lerp(47, 48, z1), roll=-2 + 3 * t / 3.4)
    return hutshot(cam, [Fig("bride", a, dict(lid=.35 - .3 * shk, look=(.0 - .5 * shk, 0), knit=.9 * (1 - shk) - .5 * shk, open=.95 * shk, teeth=.5, pop=(1.3 * shk, .8 * shk), brow=.14 * shk, smile=-.3 * shk, stretch=.14 * shk, sweat=.7 * shk, st=t * 2), extra=kn, grade=HG, sdir=(.6, .1, 1)), Ghost("luanda_home", l)], t, 26, .45, dark=.82, light=(4., -6.3, 10)) | dict(mid=lambda im, cam: bleed(im, cam, t, az, y))

# ---------------------------------------------------------------- 26 "Now she knows."
@shot(26)
def s26(t, c):
    s = ease(t, .28, .5); a = Act(actor("bride"), 0, -12, 0); a.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (14 - 10 * s, -30 + 34 * s, 4 - 7 * s)); a.stand().hand("L", (.3, -.8, .2)).hand("R", (.3, -.8, .2)).done(); k = t / 1.065; cam = Cam((0, 8.0, -1.0 - 1.4 * k), (.1, 8.15, -12), 34, roll=3 * k); l = sitter(t, 7.4, -17, -100, .5)
    return hutshot(cam, [Fig("bride", a, dict(lid=.5 - .12 * s, look=(-.5 + .5 * s, -.4 * (1 - s)), smile=1.15 * s, smirk=.7 * s, squint=(.02, .30 * s), arch=(0, .8 * s), knit=.5 * s, brow=-.02 * s, wide=1 + .15 * s), grade=HG, sdir=(1, .0, .8), shadow=False), Ghost("luanda_home", l)], t, 10, .8, dark=.8, light=(1., -3, 4))
