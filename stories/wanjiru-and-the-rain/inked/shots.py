"""The shots. Times inside a shot are seconds since its cut; the sound effects they land on are named in the comments."""
from inkedkit import *
from sets import *
from creatures import *
from inkedkit import faces, mh

faces.EX0["trail"] = 1.                                            # tears leave a wet track and roll

DRY = (-.55, .75, .55)                                            # the high sun of the drought, from the left
SUNNY = (-.50, .80, .50)
WET = (.70, .78, .98)                                             # storm light on people
SHD = dict(blur=4, dark=.5)
def T_(n, t): return start(n) + t                                 # film time, for say()

# ---------------------------------------------------------------- how the village moves
BEAT = 1.55                                                       # claps a second
def cape(a, colr, t, length=11., wide=1., lift=0.):
    """A cloak of skins hanging from the shoulders, behind the arms."""
    p = a.p; L_, R_ = p.P["upperarm01.L"], p.P["upperarm01.R"]; Rc = p.Rg["spine01"]; fw, up, sd = Rc @ Z, Rc @ Y, nrm(L_ - R_); hz = nrm(fw * [1, 0, 1]); nu, nv = 25, 15; V = []; mid = (L_ + R_) / 2; half = np.linalg.norm(L_ - R_) / 2
    for v in np.linspace(0, 1, nv):
        for u in np.linspace(-1, 1, nu):
            c = mid + sd * half * .98 * u + up * (.62 - .30 * abs(u) ** 2) - fw * (.55 + .95 * math.sqrt(max(0, 1 - u * u))); d = v * length; w = (.20 + .85 * v) * wide; f = (.10 + .42 * v) * math.sin(u * 8.5 + .8 * math.sin(t * 2 + v * 2)); V.append(c + sd * u * w * 1.5 - hz * (.55 * v * (1 - .5 * abs(u)) + f * .55 - lift * v) + sd * f * .25 - Y * d + X * .15 * math.sin(t * 2.1 + v * 3) * v)
    V = np.array(V); V[:, 1] = np.maximum(V[:, 1], GROUND + .1); q = tris([[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]); m = Mesh(V, q, np.full(len(q), ID[colr]), "cape"); m.A = np.array([(u * 2.4, v * 6, 0) for v in np.linspace(0, 1, nv) for u in np.linspace(-1, 1, nu)]); m.paint = hide(ID[colr], (colr + "_s", .16, 5)); m.edges = [ID[colr + "_s"]]; return m
VOICE = dict(mother=0, father=1, uncle=2, youth=3, aunt=4, neighbour=5, girl=6, elder=7, elder2=8)
def singing(look, t, q=1.):
    """Each one sings in their own way: long vowels, short shouts, eyes shut, eyes wide."""
    i = VOICE[look]; w = .5 + .5 * math.sin(2 * math.pi * BEAT * t * (1 if i % 2 else .5) + i * 1.1); w2 = .5 + .5 * math.sin(2 * math.pi * BEAT * t + i * 2.3)
    return [dict(open=.2, knit=-.6), dict(open=.16 + .34 * w, round=.35, knit=.2, lid=.40, smile=-.15), dict(open=.22 + .50 * w, teeth=.25, brow=.07, lid=.30, look=(.3, .3)), dict(open=.20 + .38 * w2, round=.6, lid=.62, brow=.05), dict(open=.18 + .55 * w, teeth=.2, lid=1.1, brow=.08, knit=-.3), dict(open=.15 + .42 * w2, round=.25, lid=.34, brow=.04, look=(-.4, .1)), dict(open=.20 + .40 * w2, round=.4, lid=.12, brow=.06, look=(.2, .4)), dict(open=.18 + .36 * w, teeth=.15, lid=.45, knit=.2), dict(open=.14 + .40 * w2, round=.5, lid=.9, brow=.05)][i] | (dict() if q == 1 else dict(knit=-.8))
def sing(look, x, z, yaw, t, how="clap", **k):
    """Someone in the crowd, singing. how: clap, raise, sway, call."""
    i = VOICE[look]; a = Act(actor(look), x, z, yaw); w = 2 * math.pi * BEAT * t + i * .35; s = math.sin(w / 2 + i); b = abs(math.sin(w / 2)); a.torso(.42 * s, .55 - .38 * b, 0, (0, 5 * s, 3 * s), (3 - 4 * b, -6 * s, -4 * s), (-7 + 6 * b, 6 * s + 4 * math.sin(t + i), 5 * s))
    if how == "clap":
        g = .16 + .62 * abs(math.cos(w / 2)) ** .8
        for S in "LR": a.hand(S, (g - .43 if 0 else -.30 + g * .5, -.18 + .05 * b, .60), (1, -.7, -.2), (-.12, .75, .7), (1, .1, -.1), 6, 3, (10, 4))
    elif how == "raise":
        for S, o in (("L", 0), ("R", .9)): h = math.sin(w / 2 + o); a.hand(S, (.34 + .14 * h, .66 + .10 * h, .30), (1, -.2, -.1), (.18 + .2 * h, 1, .15), (.25, .1, -1), 10 + 8 * h, 9, (12, 4))
    elif how == "call": a.hand("L", (.28 + .1 * s, .70 + .06 * b, .32), (1, -.2, -.1), (.15 + .2 * s, 1, .2), (.3, .1, -1), 10, 10, (12, 4)).hand("R", (-.28, -.38, .44), (1, -.6, 0), (-1, .25, .1), (0, .25, 1), 14, 4, (12, 4))
    else: a.hand("L", (.24, -.80 + .06 * s, .24 + .12 * s), curl=22).hand("R", (.24, -.80 - .06 * s, .24 - .12 * s), curl=22)
    a.foot("L", .15, .25, 12, pitch=16 * max(0, s)).foot("R", .15, -.25, 12, pitch=16 * max(0, -s)).done(); return Fig(look, a, singing(look, t), sk=f"{look}{x}", sway=(.05 * s, 0), extra=[cape(a, dict(elder="ash", elder2="tan")[look], t, 10.)] if look in ("elder", "elder2") else [], **k)
def weep(look, x, z, yaw, t, how="face", down=0., **k):
    """Someone in the crowd, weeping. how: face (hands over it), chest, bow; down=1 kneels."""
    i = VOICE[look]; a = Act(actor(look), x, z, yaw); sb = .5 + .5 * math.sin(t * 7.5 + i * 1.7); r_ = math.sin(t * 1.9 + i)
    if down: a.sink(1., -2.)
    a.torso(.2 * r_, (.3 if not down else 1.0) + .10 * sb, -.6 * down, (4, 0, 0), (12 + 4 * sb + 6 * (how == "bow"), 3 * r_, 2 * r_), (17 + 5 * sb, 4 * r_, 4 * r_)); (a.foot("L", .3).foot("R", .3) if down else a.stand(.1, .2))
    if how == "face":
        for S, sx in (("L", 1), ("R", -1)): p = a.p.solve().at("head", (sx * .42, -.62, 1.42)); a.hand(S, (0, 0, 0), (.9, -.8, .1), (-.16, 1, -.12), (.25, .1, 1), (10, 12, 14, 18), 3, (8, 4), w=p - a.F @ np.array([0, .25, 0]))
    elif how == "chest": a.hand("L", (-.18, -.30, .42), (1, -.7, 0), (-.9, .5, .1), (.1, .3, 1), 22, 3, (12, 4)).hand("R", (-.10, -.42, .46), (1, -.7, 0), (-.9, .4, .1), (.1, .3, 1), 22, 3, (12, 4))
    else: a.hand("L", (.12, -.86, .30), curl=24).hand("R", (.12, -.86, .30), curl=24)
    a.done(); return Fig(look, a, dict(lid=1.1 if i % 2 else .75, knit=-1., brow=.03, smile=-.75, open=.10 + .16 * sb * (i % 3 == 0), teeth=.15 * (i % 3 == 0), tear=.8, st=t, sweat=.5, look=(0, -.5)), sk=f"w{look}{x}", extra=[cape(a, dict(elder="ash", elder2="tan")[look], t, 10.)] if look in ("elder", "elder2") else [], **k)
def drop(a, d):
    """Lower a finished pose by d, feet, hands and all."""
    p = a.p; p.root = p.root - [0, d, 0]; v = np.array([0, d, 0]); p.legs = {S: (f - v, q, R) for S, (f, q, R) in p.legs.items()}; p.arms = {S: (f - v, q, R) for S, (f, q, R) in p.arms.items()}; return a
def dry_ground(cam, im, t=0., **k): return crackle(im, cam, **k)
def scene(cam, items, mood, t, focus, blur=.8, light=DRY, pre=None, post=None, **k): return dict(cam=cam, bg=lambda cam: village(mood).render(cam, focus=focus, blur=blur, t=t), items=items, light=light, shadow=SHD, pre=pre or (lambda im, cam: crackle(im, cam) if mood == "dry" else im), post=post, **k)

# ---------------------------------------------------------------- 1 "The ground is swallowing her,"
@shot(1)
def s1(t, c):
    k = t / dur(1); s = 8.6 + 1.5 * ease(t, 0, 1.7) + .10 * math.sin(t * 9); a = Act(actor("wanjiru"), 0, 2.6, 0, lift=-s); q = math.sin(t * 5.2); a.torso(.22 * q, 0, 0, (0, 0, 0), (-4 + 3 * q, 9 * q, 4 * q), (-12, -8 * q, -6 * q))
    a.hand("L", (.50 + .10 * q, .60 + .06 * math.sin(t * 7), .40), (1, -.3, -.2), (.30 + .2 * q, 1, .25), (.25, .15, -1), 12 + 6 * q, 9, (10, 4)).hand("R", (.44 - .10 * q, .40 - .08 * q, .58), (1, -.4, -.2), (.20 - .2 * q, 1, .35), (.2, .25, -1), 14 - 6 * q, 9, (10, 4)); a.stand().done()
    it = [Sunk("wanjiru", a, dict(pop=(.55, .55), brow=.09, knit=-.8, open=.26 + .16 * math.sin(t * 6), smile=-.45, lid=.10, look=(.1 * q, .15)), soil=1.7), sinkhole((0, 2.6), 4.3, 2.3, t=t), ground_lid((0, 2.6), 4.3)]
    it += [sing(*q_, t) if len(q_) == 4 else sing(*q_[:4], t, q_[4], **(q_[5] if len(q_) > 5 else {})) for q_ in [("aunt", -8.0, -6.5, 34), ("youth", -3.9, -10, 14, "raise"), ("elder", 4.3, -9.5, -16, "sway"), ("neighbour", 8.4, -6.0, -36), ("uncle", .3, -14, 0, "raise"), ("father", 11.0, -13.5, -26), ("girl", -11.0, -12.0, 30)]]
    cam = Cam(np.array([-2.4 + 2.2 * k, 3.2 - .9 * k, 27.5 - 2.4 * k]) + shake("INVESTIGATION", t)[0] * .4, (0, -.2 - .3 * k, 0), 48, roll=-2 + 2 * k); pf = [(3.4 * math.sin(i * 2.4), 2.6 + 3.4 * math.cos(i * 2.4), (t * 1.3 + i * .17) % 1.0, i) for i in range(5)]
    return scene(cam, it, "dry", t, 23, .7, pre=lambda im, cam: dust(crackle(im, cam, (0, 2.6)), cam, pf, "#e8bd86"))

# ---------------------------------------------------------------- 2 "and the whole village is singing."
@shot(2)
def s2(t, c):
    k = ease(t, 0, dur(2)) * .75 + .25 * t / dur(2); it = [sing("uncle", -9.6, -1.5, 16, t, "call"), sing("aunt", -5.3, .6, 12, t, "clap"), sing("youth", -1.6, -2.4, 4, t, "raise"), sing("neighbour", 1.6, .4, -4, t, "clap"), sing("elder2", 9.8, -3.4, -20, t, "sway"), sing("father", 4.6, -5.4, -8, t, "sway")]
    m = Act(actor("mother"), 6.0, 1.6, -14); sb = .5 + .5 * math.sin(t * 7); m.torso(.2 * math.sin(t * 2), .1, 0, (0, 0, 0), (7 + 3 * sb, 0, 2), (10 + 3 * sb - 8 * ease(t, .9, 1.3), -8, 7)); m.stand(); m.hand("L", (-.20, -.16, .46), (1, -.7, 0), (-.85, .7, .1), (.1, .2, 1), 24, 3, (12, 4)).hand("R", (-.14, -.26, .50), (1, -.7, 0), (-.85, .6, .1), (.1, .2, 1), 24, 3, (12, 4)).done()
    it.append(Fig("mother", m, dict(knit=-1., brow=.04, lid=.40 + .15 * sb, low=.3, look=(-.35, -.25), smile=-.85, open=.05 + .05 * sb, tear=1., st=t))); cam = Cam((-7.6 + 12.4 * k, 6.6 - .6 * k, 17.8 - 2.4 * k), (-6.0 + 11.6 * k, 6.3 - .7 * k, 0), 44, roll=2 - 3 * k)
    return scene(cam, it, "dry", t, 17, .9)

# ---------------------------------------------------------------- 3 "In Kikuyu legend, her name is Wanjiru."
@shot(3)
def s3(t, c):
    k = ease(t, 0, dur(3)); up = ease(t, 1.72, 2.05); al = ease(t, .55, .80) * (1 - ease(t, 1.35, 1.6)); br = .05 * math.sin(t * 2.4); bl = max(math.exp(-((t - 1.62) / .055) ** 2), math.exp(-((t - .12) / .06) ** 2))
    a = Act(actor("wanjiru"), 0, 0, 5); a.torso(.10 * math.sin(t * 1.3), -br, 0, (0, 0, 0), (1 - 2 * up, 0, 1.5), (11 - 13 * up - 4 * al, -12 + 26 * al - 2 * al + 10 * up, 5 - 5 * up)); a.stand().hand("L", (.22, -.84, .15)).hand("R", (.22, -.84, .15)).done()
    e = dict(lid=.40 - .08 * up + .9 * bl, look=(-.35 * (1 - up) + .85 * al, -.55 * (1 - up) + .25 * al), knit=-.85 + .5 * up, brow=.02, smile=-.35 + .15 * up, low=.12, tear=.35 + .65 * ease(t, .7, 1.7), st=t, open=0)
    it = [Fig("wanjiru", a, e, shadow=False, sdir=(-.6, 1., .7), sway=(.03 * math.sin(t * 2), 0))] + [sing(lk, x, z, y, t, h, blur=3.6, shadow=False) for lk, x, z, y, h in [("youth", -5.4, -12, 18, "raise"), ("aunt", 5.6, -13, -18, "clap"), ("uncle", 10.4, -17, -20, "raise"), ("neighbour", -10.0, -16, 22, "clap")]]
    cam = Cam((-.9 + 1.0 * k, 7.55 + .10 * k, 13.0 - 2.7 * k), (.05, 7.35 + .15 * k, 0), 40, roll=-2 + 2 * k); return scene(cam, it, "dry", t, 11, 1.15)

# ---------------------------------------------------------------- 4 "The rivers are dust."
def pour(im, cam, p, t, t0, col="#f4ddb0", seed=2, amt=1.25):
    """Dust running out of a gourd and smoking away along the ground."""
    lay = np.zeros((H, W), np.float32)
    for i, u in enumerate(np.random.default_rng(seed).random((340, 5))):
        a = (t * 1.25 + u[0]) % 1.; v = a * .95
        if t - v < t0: continue
        y = p[1] - 1.2 * v - 17. * v * v; x = p[0] + (u[1] - .5) * (.25 + 1.1 * v) + 1.1 * v * v; z = p[2] + (u[2] - .5) * (.2 + .8 * v)
        if y < GROUND: b = min(1, (v - math.sqrt(max(0, (p[1] - GROUND) / 17.))) * 2.5); y = GROUND + .25 + .9 * b * u[3]; x += (u[4] - .3) * 4.0 * b
        q = cam.proj(np.array([[x, y, z]]))[0]; r = (.07 + .30 * v * u[3]) * cam.f / q[2]; cv2.circle(lay, (int(q[0] * 8), int(q[1] * 8)), int(r * 8), float(.75 * amt * (1 - .6 * a)), -1, cv2.LINE_AA, 3)
    a = cv2.GaussianBlur(lay, (0, 0), 6.)[..., None] * .85; return im * (1 - a) + np.array(bgr(col), np.float32) / 255 * a
@shot(4)
def s4(t, c):
    k = t / dur(4); tip = ease(t, .02, .30); a = Act(actor("girl"), .8, 1.0, -34); a.torso(0, .15, 0, (0, 0, 0), (8, 0, -3), (13 + 5 * tip, -6, 5)); a.stand(.15, .2); g = a.p.root + np.array([-2.5, .95, 2.3]); d = nrm(lerp((-.3, 1, .15), (-.72, -.62, .35), tip))
    a.hand("L", (0, 0, 0), (1, -.6, -.2), (-.5, .15, .9), (.9, .3, .2), 28, 5, (20, 8), w=g + np.array([1.25, .35, .35])).hand("R", (0, 0, 0), (1, -.6, -.2), (-.55, .25, 1), (.35, -1, .2), 26, 5, (16, 6), w=g + d * .75 + np.array([-.55, -.75, -.35])); a.done(); mouth = g + d * 2.0
    it = [Fig("girl", a, dict(knit=-.9, brow=.03, lid=.42, look=(-.35, -.8), smile=-.55, open=.04)), Obj([gourd(g - d * 1.1, d, .98)], sdir=(-.5, .9, .4)), Obj([dead_tree(-8.2, -15, 21, 4)], lw=.9, blur=.6)] + [Obj(soar((-10 + 6.5 * i + (4 - i) * t * 1.6, 17.5 + 2.6 * ((i * 2) % 3) + 1.5 * i, -34 - 9 * i), 60 + 40 * i + 22 * t, 48 - 8 * i, 1.25, t + i), shadow=False) for i in range(4)] + [Obj([bone((4.6, GROUND + .25, 5.2), (6.6, GROUND + .3, 6.4), .2)])]
    cam = Cam((-3.4 + 3.2 * k, -.8 + .5 * k, 27.5 - 1.8 * k), (-.4, .6, -6), 45, roll=1.5 - 2 * k); return dict(cam=cam, bg=lambda cam: riverbed().render(cam, focus=26, blur=.6, t=t), light=DRY, shadow=SHD, items=it, pre=lambda im, cam: crackle(im, cam, cell=4.2, w=.18, seed=6), post=lambda im, cam: pour(im, cam, mouth, t, .12))

# ---------------------------------------------------------------- 5 "The cattle are bones."
@shot(5)
def s5(t, c):
    k = ease(t, 0, dur(5)) * .7 + .3 * t / dur(5); ld = ease(t, 0, .40); fo = ease(t, .40, .74); fl = math.sin(t * 24) * (1 - ease(t, .28, .5)); at = np.array([3.2 + 4.0 * (1 - ld), GROUND + 4.85 + 6.5 * (1 - ld) ** 1.3 + .22 * spring(t - .40, 4, 9), -3.6]); trn = -20 + 60 * ease(t, .86, 1.0) - 30 * ease(t, 1.15, 1.25)
    v = vulture(at, -52, 1 - fo, .75 * fl + .25 * (1 - fo), .25 + .45 * ease(t, .9, 1.05) * (1 - ease(t, 1.18, 1.3)), trn, 1.12, -18 * (1 - ld)); eye = v[1]
    def eyes(cv, cam_, W0, ppu):
        q = cam_.proj(np.array([eye + [-.10, .05, .34]]))[0]; r = .085 * ppu; th = np.linspace(0, 6.28, 16); P = np.c_[np.cos(th), np.sin(th)] * r + q[:2]; cv.poly(P, C["gold"]); cv.poly(q[:2] + (P - q[:2]) * .5, C["ink"]); cv.line(np.r_[P, P[:1]], W0 * .5, sm=0, t0=0, t1=0)
    it = [Obj(ribcage((2.6, GROUND - .9, -3.6), 78, k=1.12), lw=.95), Obj(skull(rot(Z, -20) @ rot(Y, 24) @ rot(X, 14), np.array([-1.2, GROUND + 1.0, 4.2]), 1.15), lw=1.05), Obj(v[0], marks=eyes), Obj([bone((3.2, GROUND + .2, 5.4), (5.6, GROUND + .2, 4.5), .22), bone((-5.6, GROUND + .2, .4), (-4.2, GROUND + .25, 2.2), .2)]), Obj(clods((-1.5, 3.5), 2.6, 5.4, 9, 7))]
    cam = Cam(np.array([-2.6 + 2.2 * k, -4.4 + .5 * k, 21.0 - 2.6 * k]) + jitter(t, [.40], .07), (.6, -4.3 + .3 * k, 0), 44, roll=2 - 2.5 * k); return dict(cam=cam, bg=lambda cam: riverbed().render(cam, focus=18, blur=.8, t=t), light=DRY, shadow=SHD, items=it, pre=lambda im, cam: dust(crackle(im, cam, cell=4.2, w=.18, seed=6), cam, [(3.2, -3, t - .40, 4), (2.2, -2.6, t - .44, 5)], "#e8bd86"))

# ---------------------------------------------------------------- 6 "The elders say the gods want a sacrifice."
@shot(6)
def s6(t, c):
    m = say(T_(6, t), .8); up = ease(t, .72, 1.02) * (1 - ease(t, 1.52, 1.72)); pt = ease(t, 1.55, 1.78); q = spring(t - 1.76, 3.4, 6); k = t / dur(6); a = Act(actor("elder"), 0, 0, 4); a.torso(.12 * math.sin(t * 2), .1, .5 * pt, (0, 0, 0), (2 - 4 * up + 8 * pt, 6 * up - 12 * pt, 0), (4 - 14 * up + 2 * pt, -8 + 10 * up + 4 * pt, 4 * math.sin(t * 2.6))); a.stand(.25, .2)
    rest = (.06, -.40, .52); w = lerp(lerp(rest, (.12, .52, .46), up), (-.06, -.06 + .05 * q, .84), pt); d = lerp(lerp((.1, .9, .4), (.10, 1, .05), up), (.05, .30 + .15 * q, 1.), pt); h, dd = a.grip("R", w, d, lerp((-.3, .2, 1), (.6, .7, .1), pt), pole=(1, -.5, -.3)); g, e_ = a.grip("L", (.16, -.36, .56), (0, 1, .03), (1, .1, .25), pole=(.7, -1, -.2)); a.done()
    ms, lk = whisk(h, dd, (-.4 * math.sin(t * 2.4) + .8 * up * math.sin(t * 6), .1 - .4 * pt, -.4 * pt), k=1.); ex = ms + [tube([g + e_ * q_ for q_ in np.linspace(GROUND - g[1], 2.6, 16)], .15, "wood", "spear"), cape(a, "ash", t, 11.)]
    e = dict(open=.95 * m, teeth=.22, knit=.35 + .5 * pt - .3 * up, brow=.03 + .05 * up - .04 * pt, lid=.36 - .10 * up, look=(-.05, .7 * up), smile=-.35, crease=.3)
    it = [Fig("elder", a, e, extra=ex, locks=lk, sdir=(-.6, 1, .7))]
    for lk_, x, z, y in (("elder2", -5.6, -7.6, 20), ("uncle", 5.6, -8.0, -20)):
        b = Act(actor(lk_), x, z, y); nd = 7 * max(0, math.sin(t * 4.2 + x)) * (t > 1.6); b.torso(.1 * math.sin(t * 1.7 + x), .1, 0, (0, 0, 0), (3, 0, 0), (6 + nd, 0, 2)); b.stand(.1).hand("L", (.02, -.46, .40), (1, -.6, 0), (-1, .1, .1), (0, .5, 1), 30, 2).hand("R", (.02, -.38, .48), (1, -.6, 0), (-1, .1, .1), (0, .5, 1), 30, 2).done(); it.append(Fig(lk_, b, dict(lid=.44, knit=.4, smile=-.4, look=(-.3 if x > 0 else .3, 0)), blur=1.8, extra=[cape(b, "tan", t, 10.)] if lk_ == "elder2" else []))
    cam = Cam((1.8 - 1.6 * k, 2.4 + .9 * k, 20.0 - 2.4 * k), (-.15, 5.5 + .25 * k, 0), 44, roll=2.5 - 3 * k); return scene(cam, it, "dry", t, 15, 1.05)

# ---------------------------------------------------------------- 7 "Her family reluctantly agrees."
@shot(7)
def s7(t, c):
    k = t / dur(7); nod = ease(t, 1.02, 1.28) - .5 * ease(t, 1.38, 1.6); sb = .5 + .5 * math.sin(t * 7.2); lo = ease(t, .2, .9)
    m = Act(actor("mother"), -3.15, .4, 56); m.torso(0, .1, .2, (0, 0, 0), (8 + 3 * sb, -6, 0), (-6 + 24 * nod + 3 * sb, 6, 6 * nod)); m.stand(.1, .3); w = Act(actor("wanjiru"), 3.05, 0, -54); w.torso(0, 0, 0, (0, 0, 0), (3, 4, 0), (12 - 4 * lo, 0, -5)); w.stand(.05, .2); mid = np.array([.10, 2.35 + .06 * math.sin(t * 3), 1.9])
    m.hand("L", (0, 0, 0), (.7, -.9, -.3), (-.25, .1, 1), (.9, .1, .2), 34, 1, (18, 8), w=mid + np.array([-.55, .05, -.75])).hand("R", (0, 0, 0), (.9, -.8, -.2), (-.15, .15, 1), (1, .1, .0), 34, 1, (18, 8), w=mid + np.array([-.85, .15, .55])); w.hand("R", (0, 0, 0), (.7, -.9, -.3), (-.1, .1, 1), (.35, 1, .1), 26, 1, (16, 6), w=mid + np.array([.95, .0, .15])).hand("L", (0, 0, 0), (.9, -.8, -.2), (-.3, .1, 1), (.35, 1, .1), 26, 1, (16, 6), w=mid + np.array([.90, .0, -.55])); m.done(); w.done()
    f = Act(actor("father"), .1, -5.6, -4); f.torso(.1 * math.sin(t * 1.6), .1, 0, (0, 0, 0), (7, -4, 0), (18 + 6 * lo, 26 * lo, 4)); f.stand(.1); f.hand("R", (.24, -.84, .2)).hand("L", (.24, -.84, .2)).done()
    it = [Fig("mother", m, dict(knit=-1., brow=.04 - .03 * nod, lid=.38 + .75 * nod, look=(.5, .30 - .6 * nod), smile=-.9, open=.12 * (1 - nod) + .05 * sb, tear=1., st=t, low=.3), extra=[]), Fig("wanjiru", w, dict(knit=-.75, lid=.40 + .06 * lo, look=(.45, -.45 + .15 * lo), smile=-.30 + .22 * lo, tear=.5, st=t)), Fig("father", f, dict(knit=-.7, lid=.60 + .3 * lo, look=(.4, -.6), smile=-.6), blur=1.1)] + [sing(l, x, z, y, t, "sway", blur=3.) for l, x, z, y in (("aunt", -9.4, -14, 20), ("youth", 8.6, -15, -20))]
    cam = Cam((-1.8 + 2.6 * k, 5.2, 22.6 - 2.4 * k), (.05, 4.7 + .3 * k, 0), 43, roll=-1.5 + 2 * k); return scene(cam, it, "dry", t, 18, .95)

# ---------------------------------------------------------------- 8 "So she walks out, and the earth opens."
def crowd_dry(t, blur=0., z=0., spec=None): return [sing(l, x, q + z, y, t, h, blur=blur) for l, x, q, y, h in spec or [("father", -9.6, -4, 16, "sway"), ("aunt", -5.8, -7, 10, "clap"), ("elder", .6, -9, 0, "sway"), ("uncle", 5.0, -7, -8, "raise"), ("neighbour", 9.4, -4, -16, "clap"), ("youth", -2.8, -12, 4, "raise"), ("girl", 12.6, -9, -22, "clap"), ("elder2", -13.4, -9, 22, "sway")]]
@shot(8)
def s8(t, c):
    go = 1.42; d = 8.8 * (min(t, go) - .5 * max(0, min(t, go) - 1.05) ** 2 / .37 * .9); op = ease(t, 1.45, 2.0); fall = ease(t, 1.62, 2.27); wob = math.sin(t * 13) * ease(t, 1.5, 1.8); z0 = -13.; P = np.array([0, z0 + d])
    a = walk(actor("wanjiru"), d, 0, z0, 0, step=5.6, heavy=.7, arms=False, head=(13 + 5 * op, 6 * math.sin(t * 2), 0)); w = math.sin(2 * math.pi * a.p.ph); u = ease(t, 1.5, 1.72)
    for S, sg in (("L", 1), ("R", -1)): a.hand(S, lerp((.20, -.84, .10 - .22 * w * sg), (.86, .06 + .16 * wob * sg, .20), u), (1, -.4, -.4), lerp((0, -1, .3), (.9, .15, .4), u), lerp((1, 0, .1), (0, 1, 0), u), 18 - 8 * u, 4 + 6 * u, (14, 5))
    b = Act(actor("wanjiru"), 0, z0 + d, 0); b.stand(); h = ease(t, 1.02, 1.44)       # the last step brings her feet together
    for S in "LR": (f, q_, R), (f1, _, R1) = a.p.legs[S], b.p.legs[S]; a.p.legs[S] = (lerp(f, f1, h) + [0, .55 * math.sin(math.pi * h) * (S == "R"), 0], q_, R @ mh.slerp(R.T @ R1, h))
    drop(a, 1.9 * fall); a.done(); it = [Sunk("wanjiru", a, dict(lid=.38 - .24 * u, pop=(.35 * u, .35 * u), brow=.10 * u, knit=-.7, look=(0, -.25 - .55 * u), open=.30 * u, smile=-.3, tear=.4, st=t), soil=.9 * op + .35, group="pit" if t > 1.46 else None)] + crowd_dry(t, .8, -15.)
    if t > 1.46: it += [sinkhole(P, 1.9 + 2.1 * op, .3 + 1.4 * op, tilt=.2 + .8 * op, t=t), ground_lid(P, 1.9 + 2.1 * op)]
    k = t / dur(8); cam = Cam(np.array([3.6 - 3.0 * k, -2.6 + 4.4 * ease(t, .6, 2.1), 24.0 - 2.4 * k]) + jitter(t, [1.47, 1.9], .20), (.2, .9 - 1.6 * ease(t, .9, 2.1), P[1] * .5 - 1), 46, roll=2.5 - 3 * k); fr = 26 * ease(t, 1.40, 2.05)
    pf = [(3 * math.sin(i * 2.1), P[1] + 3 * math.cos(i * 2.1), t - 1.5 - .05 * i, i) for i in range(8)]
    return scene(cam, it, "dry", t, 24, .75, pre=lambda im, cam: dust(crackle(crackle(im, cam, P, seed=1, amt=.75), cam, P, 1., 26, 2.6, 9, "#24141a", .34, 90., grow=lambda r: float(np.clip((fr - r) / 6, 0, 1)) * max(.25, 1 - r / 26)) if t > 1.4 else crackle(im, cam, P, seed=1, amt=.75), cam, pf, "#e8bd86"))

# ---------------------------------------------------------------- 9 "Up to her knees. Her waist. Her shoulders."
@shot(9)
def s9(t, c):
    s = keys(t, (0., 1.6), (.40, 1.9), (.80, 5.0), (1.22, 5.4), (1.62, 9.4), (2.05, 9.8), (2.45, 13.2), (2.82, 13.5)); D = 1.9; beat = [.64, 1.45, 2.24]; j = sum(spring(t - b, 3, 7) for b in beat); b1, b2, b3 = ease(t, .45, .85), ease(t, 1.25, 1.6), ease(t, 2.1, 2.5); q = math.sin(t * 5.5); calm = ease(t, 2.35, 2.7)
    a = Act(actor("wanjiru"), 0, 0, 0, lift=-(s + D)); a.torso(.25 * q * (1 - b3), 0, .2 * j, (0, 0, 0), (6 * b1 - 10 * b2 - 2 * b3 + 5 * j, 8 * q * (1 - b3), 4 * q * (1 - b3)), (10 - 14 * b2 - 14 * calm, -8 * q * (1 - calm), -5 * q * (1 - calm)))
    for S, sg in (("L", 1), ("R", -1)): a.hand(S, lerp(lerp(lerp((.84, .02 + .12 * q * sg, .24), (.52, -.38 + .08 * q * sg, .62), b1), (.62, .10 + .10 * q * sg, .58), b2), (.20, .62 + .05 * q * sg, .52), b3), (1, -.3, -.4), lerp(lerp((.9, .2, .4), (.45, -.15, .9), b1), (.15, 1, .25), b3), lerp(lerp((0, 1, 0), (0, 1, .1), b1), (.3, .1, -1), b3), 10 + 6 * q * sg, 9, (12, 4))
    a.stand().done(); e = dict(pop=(.7 * (1 - calm), .7 * (1 - calm)), brow=.09, knit=-.9, lid=.08 + .50 * calm, look=(.2 * q * (1 - calm), -.5 * (1 - b1) + .1 * b2 + .7 * calm), open=(.18 + .22 * max(0, j) + .20 * b2) * (1 - .8 * calm), smile=-.45 + .3 * calm, tear=.8, st=t)
    it = [Sunk("wanjiru", a, e, soil=D * .75), sinkhole((0, 0), 4.4 + .5 * b2, D, t=t), ground_lid((0, 0), 4.4 + .5 * b2)] + crowd_dry(t + 2.3, 2.2, -8.); k = t / dur(9)
    cam = Cam(np.array([-2.6 + 3.4 * k, 4.4 - 1.8 * b2 - 1.6 * b3, 26.0 - 4.6 * ease(t, .2, 2.7)]) + jitter(t, beat, .16), (0, 1.4 - 1.9 * b1 - 1.4 * b2 - 1.7 * b3, 0), 46, roll=-2 + 3 * k); pf = [(4.0 * math.sin(i * 1.9), 3.8 * math.cos(i * 1.9), t - beat[i % 3] - .04 * (i // 3), i) for i in range(15)]
    return scene(cam, it, "dry", t, 21, .8, pre=lambda im, cam: dust(crackle(crackle(im, cam, amt=.75), cam, (0, 0), 1., 26, 2.6, 9, "#24141a", .30, 90., grow=lambda r: max(.2, 1 - r / 26)), cam, pf, "#e8bd86"))

# ---------------------------------------------------------------- 10 "And the rain comes. Drops hit"
_r = np.random.default_rng(8)
DROPS = [(.31, -.75, 2.6), (.74, 1.25, 1.2), (1.02, -1.15, .5), (1.18, .35, 3.1)] + [(1.30 + 1.0 * (i / 70) ** .62 * 1.0, _r.uniform(-4.5, 4.5), _r.uniform(-7, 4.4)) for i in range(70)]
def wet_spots(im, cam, t, col="#4a2a2c"):
    lay = np.zeros((H, W), np.float32); th = np.linspace(0, 2 * np.pi, 22, endpoint=False)
    for i, (t0, x, z) in enumerate(DROPS):
        u = t - t0
        if u <= 0: continue
        g = np.random.default_rng(i); r = (.34 + .16 * g.random()) * min(1, .45 + u * 5) * (1 + .10 * g.normal(0, 1, 22)); q = cam.proj(np.c_[x + r * np.cos(th), np.full(22, GROUND), z + r * np.sin(th)]); cv2.fillPoly(lay, [np.round(q[:, :2] * 16).astype(np.int32)], .78, cv2.LINE_AA, 4)
    a = cv2.GaussianBlur(lay, (0, 0), 1.6)[..., None]; return im * (1 - a) + np.array(bgr(col), np.float32) / 255 * a
def fallers(im, cam, t):
    """The drops themselves, drawn, and the crowns of dust and water they throw up."""
    im = np.ascontiguousarray(im).astype(np.float32); out = lambda P, cl, w: (cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], cl, cv2.LINE_AA, 4), cv2.polylines(im, [np.round(P * 16).astype(np.int32)], True, (.06, .05, .08), w, cv2.LINE_AA, 4))
    for i, (t0, x, z) in enumerate(DROPS):
        u = t - t0
        if -.16 < u < 0: q = cam.proj(np.array([[x, GROUND + 46 * -u, z]]))[0]; s = .20 * cam.f / q[2]; P = catmull(np.array([(0, -2.9), (.55, -.7), (.80, .45), (0, 1.2), (-.80, .45), (-.55, -.7)]) * s, 5, closed=True) + q[:2]; out(P, (.95, .86, .74), max(2, int(s * .22))); cv2.ellipse(im, (int(q[0] - s * .25), int(q[1] + s * .2)), (max(1, int(s * .16)), max(1, int(s * .34))), 10, 0, 360, (1, 1, 1), -1, cv2.LINE_AA)
        if 0 <= u < .34:
            im = ring3(im, cam, x, z, .2 + 2.4 * u, .05, .8 * (1 - u / .34), (.80, .90, .97)); g = np.random.default_rng(i + 50); a = u / .34
            for j in range(9): an = j * .70 + g.random(); rr = (.25 + 1.0 * a) * g.uniform(.7, 1.2); h = 1.5 * math.sin(math.pi * min(1, a * 1.05)) * g.uniform(.6, 1.1); q = cam.proj(np.array([[x + rr * math.cos(an), GROUND + h, z + rr * math.sin(an)]]))[0]; s = .085 * cam.f / q[2] * (1 - .5 * a); P = np.c_[np.cos(np.linspace(0, 5.6, 9)), 1.25 * np.sin(np.linspace(0, 5.6, 9))] * s + q[:2]; out(P, tuple(np.array(bgr("#dba869" if j % 3 else "#dfeaf6")) / 255.), max(1, int(s * .28)))
    return im
@shot(10)
def s10(t, c):
    k = t / dur(10); g = ease(t, .9, 2.2); lk = np.array([.35, .40, .62]) if 0 else None; gr = tuple(lerp((1, 1, 1), (.70, .74, .92), g)); rg = np.array([.15, GROUND + .62, 1.9]); n = nrm(np.array([.35, .62, .72])); wob = 0.
    it = [sinkhole((.1, -1.6), 4.0, .15, tilt=.35, seed=5, heave=.55, grade=gr), Obj([beadring(rg, n, .80, .165)], lw=1.05, grade=gr), Obj(clods((.1, -1.0), 2.8, 6.0, 12, 3), grade=gr, lw=.9)]; it[0].group = None
    cam = Cam((1.6 - 1.5 * k, -1.2 - .9 * k, 11.8 - 1.7 * k), (.1 + .1 * k, -7.9, .2), 40, roll=-4 + 5 * k)
    def pre(im, cam): im = wet_spots(crackle(im, cam, (.1, -1.6), cell=2.6, w=.12, seed=9, reach=26), cam, t); return im * (1 - g[None, None, None] * (1 - np.array([.88, .70, .62], np.float32))) if 0 else im * (np.array([.92, .72, .66], np.float32) * g + (1 - g))
    return scene(cam, it, "dry", t, 11, .9, pre=pre, light=(-.35 - .2 * k, .75, .4), post=lambda im, cam: rain(fallers(im, cam, t), t, .75 * ease(t, 1.35, 2.3), .10, near=False) if t > 1.3 else fallers(im, cam, t)) | dict(shadow=dict(blur=4, dark=.5 * (1 - .7 * g)))

# ---------------------------------------------------------------- 11 "the dust, and the singing turns to weeping."
FL = .966                                                         # the thunder lands here
def flash_at(t, t0): u = t - t0; return 0. if u < -.034 else (1. if u < .05 else .25 if u < .10 else .85 * math.exp(-(u - .10) * 7))
@shot(11)
def s11(t, c):
    k = t / dur(11); f = flash_at(t, FL); g = tuple(np.array(WET) * (1 + .30 * f)); it = [weep("mother", .6, 1.5, -8, t, "face", 1., grade=g), weep("father", 4.6, -2.4, -30, t, "bow", 0., grade=g), weep("aunt", -5.6, -4.4, 24, t, "face", grade=g), weep("youth", -9.4, -9.0, 26, t, "chest", grade=g), weep("elder", -1.6, -9.6, 6, t, "bow", grade=g), weep("neighbour", 8.8, -6.6, -28, t, "face", grade=g), weep("uncle", 3.0, -13.2, -8, t, "chest", grade=g), weep("girl", -3.4, -.8, 30, t, "face", grade=g)]
    mound = sinkhole((.3, 5.4), 3.2, .15, tilt=.3, wet=True, seed=5, heave=.6, grade=g); mound.group = None; it.append(mound); cam = Cam((3.4 - 3.2 * k, 4.4 - .4 * k, 30.5 - 3.6 * k), (.2, .3, -1), 45, roll=2 - 2 * k)
    s = scene(cam, it, "storm", t, 29, .6, light=(.3, .8, -.9), pre=lambda im, cam: splashes(im, cam, t, 1.3), post=lambda im, cam: np.clip(rain(im, t, 1.25, .16) * (1 + .10 * f) + np.array([.10, .08, .07], np.float32) * f, 0, 1)); bg = s["bg"]; s["bg"] = lambda cam: (lambda im: bolt(im, 330, -20, 900, 5, min(1, f * 1.3), 10.) if f > .04 else im)(np.clip(bg(cam) * (1 + .35 * f) + np.array([.30, .24, .20], np.float32) * f, 0, 1)); s["shadow"] = dict(blur=6, dark=.25 + .4 * f); return s

# ---------------------------------------------------------------- 12 "But one man is not singing. A young warrior who loves her."
def wet_face(t): return dict(sweat=1., st=t * 5.)
@shot(12)
def s12(t, c):
    k = ease(t, 0, dur(12)); up = ease(t, 2.20, 2.65); cl = ease(t, 1.45, 1.75); bl = max(math.exp(-((t - 1.18) / .055) ** 2), math.exp(-((t - 2.28) / .06) ** 2)); br = .07 * math.sin(t * 2.6); a = Act(actor("warrior"), 0, 0, -7); a.torso(.08 * math.sin(t * 1.1), -br, 0, (0, 0, 0), (3 - 3 * up, -4, 0), (18 - 17 * up, -4 + 9 * up, -3 + 3 * up)); a.stand(.3)
    hd = np.array([.15, 4.95 + .4 * up - .12 * cl, 4.0]); a.hand("R", (0, 0, 0), (.9, -1, -.1), lerp((.55, .55, .70), (.35, .80, .45), cl), lerp((.35, -.8, .55), (.65, -.1, .75), cl), (22 + 40 * cl, 26 + 40 * cl, 30 + 38 * cl, 36 + 34 * cl), 3 * (1 - cl), (24 + 14 * cl, 12 + 12 * cl), w=hd).fist("L", (.28, -.86, .12)); a.done(); pr = a.p.P["finger2-2.R"] * .5 + a.p.P["finger3-1.R"] * .3 + a.p.P["finger1-3.R"] * .2
    ring_ = beadring(pr - a.F @ np.array([.05, .66, -.10]), a.F @ np.array([.35 + .1 * math.sin(t * 3), .12, 1.]), .60, .125); e = dict(lid=.44 - .14 * up + .9 * bl, look=(-.15 * (1 - up), -.85 * (1 - up) + .02), knit=.30 + .60 * cl - .10 * up, brow=.0, smile=-.45, low=.15, crease=.25 * cl, sneer=0, **wet_face(t))
    it = [Fig("warrior", a, e, grade=WET, shadow=False, sdir=(.5, 1., .7), extra=[ring_], sway=(.05 * math.sin(t * 2.2), -.05))] + [weep(l, x, z, y, t, h, blur=3.8, grade=WET, shadow=False) for l, x, z, y, h in [("aunt", -6.4, -13, 18, "face"), ("uncle", 6.4, -14, -16, "bow"), ("neighbour", 11, -18, -18, "face"), ("father", -11.5, -18, 18, "chest")]]
    cam = Cam((1.5 - 1.5 * k, 7.0 + .5 * k, 15.8 - 3.0 * k), (-.05, 7.7 + .45 * k, 0), 41, roll=2 - 2 * k); return scene(cam, it, "storm", t, 13, 1.15, pre=lambda im, cam: im, post=lambda im, cam: rain(im, t, 1., .12, 2))

# ---------------------------------------------------------------- 13 "He stands where she vanished and chants sacred words."
CH = [27.009, 27.369, 27.809]
@shot(13)
def s13(t, c):
    T = T_(13, t); m = say(T, .95) * (T > 26.95); up = ease(t, 1.08, 1.48); k = t / dur(13); b = sum(math.exp(-((T - q - .12) / .16) ** 2) for q in CH); a = Act(actor("warrior"), 0, 0, 5); q = math.sin(t * 4); a.torso(0, .45 - .15 * up, 0, (0, 0, 0), (12 * (1 - up) - 9 * up - 3 * b, 0, 0), (22 * (1 - up) - 20 * up - 4 * b, 4 * q * up, 0)); a.foot("L", .85, .4, 18).foot("R", .85, -.4, 18)
    for S, sg in (("L", 1), ("R", -1)): a.hand(S, lerp((.30, -.82, .22), (.62, .56 + .06 * b, .34), up), (1, -.35, -.2), lerp((0, -1, .3), (.30, 1, .25), up), lerp((1, 0, .2), (.15, .35, -1), up), 40 - 30 * up, 10 * up, (18, 6))
    a.done(); it = [Fig("warrior", a, dict(open=m, round=.35, teeth=.12, lid=.62 - .25 * up, brow=.05 * up, knit=.55, look=(0, .5 * up), smile=-.2, **wet_face(t)), grade=WET, sway=(.08 * q, -.2 * up), sdir=(.3, 1, .8)), Obj(spear_mesh((-4.7, GROUND - .3, -1.4), (-5.6, GROUND + 17.5, -2.2), r=.12, blade=3.2, bw=.5), grade=WET)]
    it += [weep(l, x, z, y, t, h, 1., grade=WET, blur=.5) for l, x, z, y, h in [("mother", 8.6, -7.0, -40, "chest"), ("aunt", -9.4, -9.0, 36, "face"), ("neighbour", 13.5, -14, -30, "face"), ("father", 4.4, -16, -10, "bow")]] + [weep(l, x, z, y, t, h, 0., grade=WET, blur=.7) for l, x, z, y, h in [("uncle", -5.2, -19, 10, "chest"), ("elder", -14.6, -16, 26, "bow")]]
    def pre(im, cam):
        im = splashes(im, cam, t, 1.2)
        for i, q_ in enumerate(CH + [28.2]):
            for j in range(3): u = T - q_ - .11 * j; im = ring3(im, cam, 0, 0, 1.6 + 13 * u, .13 - .02 * j, .85 * (1 - u / .85) * ease(u, 0, .06)) if 0 < u < .85 else im
        return crackle(im, cam, (0, 0), 1., 22, 2.6, 9, "#120c18", .26, 90., grow=lambda r: float(np.clip((15 * ease(t, 1.5, 2.5) - r) / 5, 0, 1)) * max(.2, 1 - r / 20)) if t > 1.5 else im
    cam = Cam(np.array([-5.0 + 5.2 * k, -3.4 + .9 * k, 30.5 - 2.2 * k]) + np.array([math.sin(t * 60), math.cos(t * 51), 0]) * .05 * b, (.1, 1.5, 0), 50, roll=-3 + 3.5 * k); return scene(cam, it, "storm", t, 24, .7, light=(.3, .8, -.9), pre=pre, post=lambda im, cam: rain(im, t, 1.2, .12, 3)) | dict(shadow=dict(blur=6, dark=.35))

# ---------------------------------------------------------------- 14 "The earth gives her back."
@shot(14)
def s14(t, c):
    up = ease(t, .22, .46); r2 = ease(t, .92, 1.44); gr = ease(t, .72, .94); q = spring(t - .44, 3, 6); lift = -22.4 + 4.7 * up + 2.4 * r2 + .25 * q; k = t / dur(14); cen = (0, 0); a = Act(actor("wanjiru"), .6, -.2, -8, lift=lift); a.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (-10 + 6 * r2, 6, 5)); w = math.sin(t * 16) * (1 - gr)
    a.hand("R", (.12 + .05 * w, .985, .16), (1, .1, -.3), (.10 + .25 * w, 1, .1), (.25, .1, -1), (26 + 10 * w - 4 * gr, 24 - 8 * w, 22 + 8 * w, 30) if t < .9 else (46, 48, 52, 56), 8 * (1 - gr), (14 + 14 * gr, 6)); a.hand("L", (.04, .52 + .30 * r2, .60), (1, -.2, -.2), (.1, .55, .9), (.2, .8, -.5), 24, 7, (12, 4)); a.stand().done(); wr = a.p.P["wrist.R"]
    b = Act(actor("warrior"), .9, -6.4, 0).sink(1., -2.); b.torso(0, 1.0 + .5 * gr, .4 + 1.0 * gr - 1.2 * r2, (6, 0, 0), (34 + 6 * gr - 16 * r2, 0, 0), (4 + 6 * (1 - gr), -4, 0)); b.foot("L", .4).foot("R", .4); tg = lerp(b.shoulder("R") + np.array([-.6, -2.6, 2.6]), wr + np.array([.15, .25, -1.0]), gr); b.hand("R", (0, 0, 0), (.9, .2, -.2), (-1.0 * 0 + .35, -.25, 1), (.35, .9, .2), 12 + 38 * gr, 7 * (1 - gr), (16 + 18 * gr, 8 + 10 * gr), w=tg); b.hand("L", (.22, -.62, .62), (1, -.2, -.3), (0, -.6, 1), (0, 1, .4), 14, 8); b.done()
    it = [Sunk("wanjiru_mud", a, dict(pop=(.5, .5), lid=.10, brow=.08, knit=-.6, look=(.3, .5), open=.2), soil=.9, grade=WET), sinkhole(cen, 3.9, .55 * ease(t, .2, 1.2), tilt=-.5 * ease(t, 0, .4) - .3 * q, wet=True, seed=5, t=t, heave=.9 * ease(t, 0, .25) * (1 - .6 * r2) + .3 * q, grade=WET), ground_lid(cen, 3.9), Fig("warrior", b, dict(open=.18 + .22 * gr, teeth=.3, knit=-.7, brow=.07, pop=(.12 * up, .12 * up), lid=.34 - .10 * up, look=(-.1, -.7), smile=-.2 + .5 * r2, **wet_face(t)), grade=WET, sdir=(.3, 1, .8))]
    def fling(im, cam):
        im = rain(splash_mud(im, cam, t, [(.42, .2, .1, 1), (.95, .6, .2, 2)]), t, 1.1, .12, 4); return im
    cam = Cam(np.array([-2.2 + 1.8 * k, -.6 + .6 * k, 20.6 - 1.6 * k]) + jitter(t, [.30, .90], .14), (.25, -3.6 + .3 * k, 0), 43, roll=3 - 4 * k); return scene(cam, it, "storm", t, 15, 1., light=(.3, .8, -.9), pre=lambda im, cam: splashes(im, cam, t, 1.2, (-7, 7, -14, 8)), post=fling) | dict(shadow=dict(blur=6, dark=.3))
def splash_mud(im, cam, t, hits, col="#6d5560"):
    """Lumps of wet earth thrown up."""
    im = np.ascontiguousarray(im).astype(np.float32)
    for t0, x, z, sd in hits:
        u = t - t0; r = np.random.default_rng(sd)
        for i in range(18):
            v, a, s0 = r.uniform(3, 11), r.uniform(0, 6.28), r.uniform(.10, .30)
            if not 0 < u < .8: continue
            p = np.array([x + v * .45 * math.cos(a) * u + .8 * math.cos(a), GROUND + .3 + v * 1.35 * u - 17 * u * u, z + v * .45 * math.sin(a) * u + .8 * math.sin(a)])
            if p[1] < GROUND: continue
            q = cam.proj(p[None])[0]; s = s0 * cam.f / q[2]; P = np.round(blob(q[:2], s, i + sd, 14, .22) * 16).astype(np.int32); cv2.fillPoly(im, [P], tuple(np.array(bgr(col)) / 255.), cv2.LINE_AA, 4); cv2.polylines(im, [P], True, (.06, .05, .08), max(1, int(s * .16)), cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- 15 "Wanjiru climbs out, alive."
@shot(15)
def s15(t, c):
    p1, p2 = ease(t, .08, .50), ease(t, .58, 1.06); out = ease(t, 1.0, 1.35); q = spring(t - 1.06, 2.6, 6); lift = -10.6 + 5.0 * p1 + 4.0 * p2 + 1.2 * out; k = t / dur(15); D = 1.5 * (1 - .4 * out); pull = p1 * (1 - ease(t, .5, .62)) + p2 * (1 - .7 * out); br = math.sin(t * 9) * ease(t, 1.1, 1.3)
    a = Act(actor("wanjiru_mud"), 1.8, 0, -34, lift=lift); a.torso(-.3 * pull, 0, .2 * pull, (0, 0, 0), (16 * (1 - out) + 5 * q - 4 * out - 2 * br, -10 * (1 - out), -3), (-6 - 12 * out + 3 * br, 6 + 8 * out, 4)); b = Act(actor("warrior"), -4.6, -.4, 62); lo = 1 - p2; b.torso(0, .9 + 1.3 * lo + .4 * pull, .5 * lo - 1.4 * pull * p2 + .2 * out, (4 * lo - 6 * pull * p2, 0, 0), (6 + 34 * lo - 22 * pull * p2 - 6 * pull * lo, 0, 0), (12 - 4 * pull - 10 * lo, 4, 0)); b.foot("L", .5, 2.4, 10).foot("R", .6, -2.2, 30)
    mid = np.array([-1.15 - .5 * lo, -2.8 + 2.1 * p1 + 1.9 * p2 + 1.0 * out, 1.5]) + np.array([-.9, .5, 0]) * pull
    for S, dz in (("L", .55), ("R", -.55)): b.hand(S, (0, 0, 0), (1, -.7, -.3), (-.1, .0, 1), (.4, 1, .1), 46, 1, (30, 14), w=mid + np.array([-1.0, .1, -dz]))
    for S, dz in (("L", -.55), ("R", .55)): a.hand(S, (0, 0, 0), (1, -.6, -.3), (-.05, .1, 1), (.4, -1, .1), 42, 1, (28, 12), w=mid + np.array([.85, .0, -dz]))
    a.stand(.1, .4 * out); a.done(); b.done(); glad = ease(t, 1.15, 1.5)
    mo = weep("mother", 8.2, -5.6, -44, t, "face", grade=WET, blur=.6); m = Act(actor("mother"), 8.4, -6.0, -46); m.torso(0, .2, .5 * p2, (0, 0, 0), (-3, 0, 0), (-4, 6, 4)); m.stand(.1, .3); [m.hand(S, (-.16, .10, .52), (1, -.7, 0), (-.35, 1, .0), (.3, .1, 1), 16, 3, (10, 4)) for S in "LR"]; m.done()
    it = [Sunk("wanjiru_mud", a, dict(lid=.75 - .55 * out, pop=(.25 * out, .25 * out), brow=.05 + .03 * out, knit=-.6, open=.30 * (1 - .4 * glad) + .10 * br, smile=-.3 + .95 * glad, teeth=.3 * glad, look=(.5, .3 * out), **wet_face(t)), soil=D * .75, grade=WET), sinkhole((1.8, 0), 4.0, D, wet=True, seed=5, t=t, grade=WET), ground_lid((1.8, 0), 4.0), Fig("warrior", b, dict(knit=.75 * (1 - glad) - .5 * glad, teeth=.9 * pull, open=.14 * pull + .10 * glad, wide=1.08, smile=-.55 * (1 - glad) + .7 * glad, lid=.34 - .10 * glad, look=(.4, -.1), brow=.05 * glad, **wet_face(t)), grade=WET, sway=(.1, -.3 * pull), group=None),
          Fig("mother", m, dict(pop=(.7 * ease(t, .6, .9),) * 2, lid=.10, brow=.10, knit=-.8, open=.35, look=(-.5, 0), tear=.8, st=t), grade=WET, blur=.6), weep("aunt", -9.6, -12, 30, t, "chest", grade=WET, blur=1.6), weep("youth", 2.4, -15, 0, t, "chest", grade=WET, blur=1.8)]
    cam = Cam((2.8 - 2.4 * k, .8 + 2.0 * ease(t, .2, 1.4), 28.6 - 2.6 * k), (-1.5, .4 + 1.9 * ease(t, .1, 1.3), 0), 44, roll=-2 + 2.5 * k); return scene(cam, it, "storm", t, 23, .8, light=(.3, .8, -.9), pre=lambda im, cam: splashes(im, cam, t, 1.2), post=lambda im, cam: rain(splash_mud(im, cam, t, [(.12, 1.8, 1, 3), (.62, 1.8, 1, 4)]), t, .95, .12, 5)) | dict(shadow=dict(blur=6, dark=.35))

# ---------------------------------------------------------------- 16 "Then he turns on her people."
@shot(16)
def s16(t, c):
    hd = ease(t, .36, .58); tr = ease(t, .44, .78); q = spring(t - .76, 3, 6); k = t / dur(16); a = Act(actor("warrior"), -.9, 0, 118 - 108 * tr); a.torso(0, .1, .3 * tr, (0, 0, 0), (2 + 4 * tr, -14 * (1 - tr) * hd, 0), (6 - 1 * tr + 3 * q, -52 * hd * (1 - tr) + 6 * tr, -4 + 4 * tr)); a.stand(.4, .3); a.fist("L", (.26, -.84, .18)).fist("R", lerp((.26, -.84, .18), (.34, -.50, .44), tr)); a.done()
    w = Act(actor("wanjiru_mud"), 3.5, -4.4, -30); w.torso(0, 0, 0, (0, 0, 0), (6, 0, 0), (6, -6, -6)); w.stand().hand("L", (-.20, -.30, .44), (1, -.7, 0), (-.9, .5, .1), (.1, .2, 1), 22, 3).hand("R", (-.16, -.40, .48), (1, -.7, 0), (-.9, .5, .1), (.1, .2, 1), 22, 3).done(); gl = 1 - ease(t, .3, .5)
    e = dict(knit=.15 + .85 * hd, brow=.02 - .05 * hd, lid=.34, look=(.35 * (1 - hd), 0), smile=.45 * gl - .65 * hd, teeth=.85 * ease(t, .95, 1.2), open=.16 * ease(t, .95, 1.2), wide=1 + .12 * hd, sneer=.35 * ease(t, .8, 1.), crease=.6 * hd, **wet_face(t))
    it = [Fig("warrior", a, e, grade=WET, shadow=False, sdir=(.5, 1, .7), sway=(-.55 * (tr * (1 - ease(t, .74, 1.05))), -.1)), Fig("wanjiru_mud", w, dict(lid=.36, knit=-.5, smile=-.05, look=(-.3, -.1), **wet_face(t + .4)), grade=WET, blur=1.6, shadow=False)]
    cam = Cam(np.array([1.2 - 1.2 * k, 8.0, 17.0 - 3.6 * ease(t, .3, 1.1)]) + jitter(t, [.78], .08), (-.35 + .2 * k, 8.0 + .1 * k, 0), 41, roll=-3 + 4 * ease(t, .3, .9)); return scene(cam, it, "storm", t, 14, 1.1, pre=lambda im, cam: im, post=lambda im, cam: rain(im, t, .85, .12, 6))

# ---------------------------------------------------------------- 17 "You treated her shamefully."
@shot(17)
def s17(t, c):
    hit = ease(t, .62, .766); q = spring(t - .766, 3.6, 6); m = say(T_(17, t), .75); k = t / dur(17); rec = ease(t, .72, 1.0); a = Act(actor("warrior"), -4.6 + .5 * hit, .8, 62); a.torso(0, .4 + .2 * hit, .9 * hit - .4 * (1 - hit), (0, 0, 0), (2 + 10 * hit + 3 * q, 14 - 30 * hit, 0), (6 + 3 * m, -20 + 14 * hit, 0)); a.foot("L", .3, 2.3 * ease(t, .5, .72), 8).foot("R", .4, -1.8, 28)
    a.hand("R", lerp((.40, .05, .06), (-.10, -.02 + .06 * q, .93), hit), (1, -.1, -.3), lerp((.2, .8, .6), (-.05, .02, 1), hit), lerp((1, .2, 0), (.35, 1, 0), hit), (4 + 40 * (1 - hit), 70, 76, 80), 0, (42, 30)).fist("L", (.42, -.66, -.10)); a.done()
    b = Act(actor("elder"), 5.8 + .8 * rec, -.4, -60); sh = math.sin(t * 27) * .05 * rec; b.torso(sh, .2 + .5 * rec, -1.5 * rec, (0, 0, 0), (4 - 15 * rec, 0, 0), (4 - 5 * rec, 4, 5 * rec)); b.foot("L", .3, .9 - 1.0 * rec, 12).foot("R", .3, -1.0 - 1.4 * rec, 26); b.hand("L", lerp((.30, -.72, .30), (.22, -.16, .50), rec), (1, -.6, -.1), lerp((0, -1, .3), (-.1, 1, .15), rec), lerp((1, 0, .2), (.1, .1, -1), rec), 14, 7).hand("R", lerp((.30, -.72, .30), (.26, -.32, .46), rec), (1, -.6, -.1), lerp((0, -1, .3), (-.05, 1, .2), rec), lerp((1, 0, .2), (.1, .1, -1), rec), 16, 7); b.done()
    fw = max(0, t - .80); wp = np.array([4.3, max(GROUND + .35, 1.2 + 2 * fw - 24 * fw * fw), 1.6]); wd = nrm(np.array([math.cos(2 + 7 * min(fw, .7)), math.sin(2 + 7 * min(fw, .7)) * (1 if wp[1] > GROUND + .4 else .05), .3])); ms, lk = whisk(b.p.P["wrist.R"] + b.p.Rg["wrist.R"] @ np.array([0, 0, .0]) if fw <= 0 else wp, nrm(np.array([-.2, 1, .2])) if fw <= 0 else wd, (0, 0, 0))
    w = Act(actor("wanjiru_mud"), -8.4, -4.6, 48); w.torso(0, 0, 0, (0, 0, 0), (5, 0, 0), (6, 4, -5)); w.stand().hand("L", (-.20, -.30, .44), (1, -.7, 0), (-.9, .5, .1), (.1, .2, 1), 22, 3).hand("R", (-.16, -.40, .48), (1, -.7, 0), (-.9, .5, .1), (.1, .2, 1), 22, 3).done()
    it = [Fig("warrior", a, dict(open=.12 + m, teeth=.7, wide=1.12, knit=1., brow=-.03, lid=.32, smile=-.55, crease=.6, look=(.3, -.2), **wet_face(t)), grade=WET, sway=(.1 * q, -.25 * hit), sdir=(.3, 1, .8)), Fig("elder", b, dict(pop=(.8 * rec, .8 * rec), lid=.30 - .22 * rec, brow=.09 * rec, knit=-.8 * rec, open=.34 * rec, smile=-.5, look=(-.4, .3), **wet_face(t)), grade=WET, extra=[cape(b, "ash", t, 10., lift=.6 * rec)] + (ms if fw <= 0 else []), locks=lk if fw <= 0 else (), sdir=(.3, 1, .8)), Fig("wanjiru_mud", w, dict(lid=.34, knit=-.5, look=(.5, 0), smile=-.1, **wet_face(t)), grade=WET, blur=.7)]
    if fw > 0: it.append(Obj(ms, at=wp, grade=WET, extra=wp + np.array([[0, 5, 0], [3, -1, 0], [-3, -1, 0]]), marks=lambda cv, cam_, W0, ppu: [lock(cv, cam_, W0, ppu, 0, **q_) for q_ in lk]))
    for l, x, z, y in (("father", 8.6, -7.5, -34), ("mother", 3.4, -8.6, -20), ("aunt", -1.4, -13, 0), ("uncle", 12.4, -12.5, -30)): it.append(weep(l, x + .5 * rec, z - .8 * rec, y, t, "bow", grade=WET, blur=1.))
    cam = Cam(np.array([-1.6 + 2.4 * k, 1.6 + .5 * k, 29.4 - 2.4 * k]) + jitter(t, [.766], .16), (1.6, 2.5, 0), 46, roll=2.5 - 3.5 * k); return scene(cam, it, "storm", t, 21, .8, light=(.3, .8, -.9), pre=lambda im, cam: splashes(im, cam, t, 1.), post=lambda im, cam: rain(im, t, .7, .12, 7)) | dict(shadow=dict(blur=6, dark=.35))

# ---------------------------------------------------------------- 18 "And he marries her, grudgingly paying her bride price."
MEADOW = [(-6.5, 9.2, 1.9, 1), (6.8, 8.6, 2.1, 2), (1.0, 10.4, 1.7, 3), (-10.5, 3, 2.0, 4), (11, 2.5, 1.9, 5), (-3.4, 11.4, 1.5, 6)]
@shot(18)
def s18(t, c):
    k = t / dur(18); tug = [.95, 1.45, 1.95, 2.4]; p = sum(math.exp(-((t - q) / .13) ** 2) for q in tug); s = .75 * math.sin(2 * math.pi * (t - .7) / 1.0) * ease(t, .6, .9) * (1 - ease(t, 2.5, 2.75)); gv = ease(t, 2.45, 2.7); look_ = ease(t, .15, .4) * (1 - ease(t, .75, .95))
    a = Act(actor("warrior"), -4.7, .2, 78 - 20 * look_); a.torso(0, .6 + .3 * abs(s), -.5 - .7 * s, (0, 0, 0), (-8 - 6 * s + 8 * gv, 0, 0), (8 + 4 * s, -16 - 40 * look_, 4)); a.foot("L", .4, 2.2, 10).foot("R", .5, -2.0, 30); f = Act(actor("father"), 5.4, .4, -76); f.torso(0, .5 + .3 * abs(s), -.7 + .8 * s, (0, 0, 0), (-8 + 7 * s, 0, 0), (6, 6, -3)); f.foot("L", .4, 2.0, 10).foot("R", .5, -2.0, 30)
    y = 2.7; A = np.array([-1.35 + .85 * s, y, 1.5]); B = np.array([2.15 + .85 * s, y - .1, 1.6]); d = nrm(B - A)
    a.grip("L", A + d * .55, d, (.2, 1, .3), pole=(1, -.8, -.2), world=True, flip=1).grip if 0 else None
    for S, o in (("R", -.75), ("L", .55)): a.fist(S, (0, 0, 0), (1.1, -.7, -.1), (-.05, -.05, 1), (.6, .8, .1), w=A + d * o - a.F @ np.array([0, -.1, 1.25]))
    for S, o in (("R", .75), ("L", -.55)): f.fist(S, (0, 0, 0), (1.1, -.7, -.1), (-.05, -.05, 1), (.6, .8, .1), w=B + d * o - f.F @ np.array([0, -.1, 1.25]))
    a.done(); f.done(); w = Act(actor("wanjiru"), .3, -5.0, 4); lg = math.sin(t * 13) * ease(t, 1., 1.2); w.torso(0, .1, 0, (0, 0, 0), (2 + 2 * lg, 0, 2 * math.sin(t * 3)), (-3 + 3 * lg, -16 + 26 * ease(t, 1.4, 1.7), 6)); w.stand().hand("R", (-.22, .20, .52), (1, -.8, -.1), (-.75, .8, -.1), (.2, .2, 1), 18, 3, (10, 4)).hand("L", (-.30, -.42, .40), (1, -.5, 0), (-1, .15, .1), (0, .3, 1), 20, 2).done()
    e_ = Act(actor("elder"), 9.6, -5.4, -36); n = int(t * 4) % 5; e_.torso(0, .1, 0, (0, 0, 0), (8, 0, 0), (14, 0, 0)); e_.stand(.1).hand("L", (.02, -.22, .56), (1, -.7, 0), (-.2, .9, .4), (.1, .2, -1), (4, 4 + 60 * (n < 1), 6 + 60 * (n < 2), 8 + 60 * (n < 3)), 6, (12, 5)).hand("R", (-.10, -.18, .50), (1, -.7, 0), (-.9, .4, .3), (.2, .8, .5), (4, 66, 72, 76), 0, (36, 24)).done()
    G_ = [Goat(goat_walk(.9 * t, -10.5, 4.2, 82, t, 0, 1.0, head=6), 0), Goat(goat_walk(.5 * s + .3, -.8, 4.4, 66, t, 1, .92, neck=-10 * ease(t, .85, .95) * (1 - ease(t, 1.4, 1.5)) + 4, head=-14 * ease(t, .85, .95) * (1 - ease(t, 1.4, 1.5))), 2, open=1.), Goat(GoatPose(7.4, 4.6, -52, None, 38 + 4 * math.sin(t * 7), 18, 6 * math.sin(t * 2), k=.95, ear=.2 * math.sin(t * 9), tail=math.sin(t * 15)), 3), Goat(goat_walk(.7 * t, -11.5, -3.6, 74, t, 3, 1.), 1)]
    neck = lambda g: g.p.at("neck", (0, 6.3, 2.9)); rp = [rope(A - d * .9, B + d * .9, .05 + .10 * abs(s), r=.085)] + [rope(A - d * .7, neck(G_[1]), .7), rope(A - d * .8, neck(G_[0]), 1.2)] + [tube(np.array([g.p.at("neck", (.92 * math.sin(u), 6.35 + .35 * math.cos(u) * -1, 2.75 + .80 * math.cos(u))) for u in np.linspace(0, 2 * np.pi, 16)]), .085, "cord", "spear", 7, cap=False) for g in G_[:2]]
    it = [Fig("warrior", a, dict(knit=.7 - .5 * look_, brow=.0, teeth=.75 * max(0, abs(s)) * (1 - gv), open=.05, smile=.55 * look_ - .5 * (1 - look_), look=(.25 - .7 * look_, -.05), lid=.36, puff=.5 * abs(s), squint=(.10, .04), smirk=0), sway=(.15 * s, -.1), sdir=(-.5, 1, .7)), Fig("father", f, dict(smile=.45, teeth=.55, open=.06 + .05 * abs(s), lid=.40, squint=(.1, .1), look=(.1, -.1), arch=(.3, .5)), sdir=(-.5, 1, .7)), Fig("wanjiru", w, dict(smile=1., teeth=.6, open=.22 + .12 * lg, lid=.40, squint=(.22, .22), look=(-.4 + .8 * ease(t, 1.4, 1.7), 0), brow=.04)), Fig("elder", e_, dict(lid=.5, look=(0, -.7), knit=.3, open=.10 + .10 * (n % 2), smile=.1), extra=[cape(e_, "ash", t, 10.)]), sing("mother", 4.6, -9.4, -14, t, "clap"), sing("youth", -4.0, -12, 10, t, "raise"), sing("aunt", -9.4, -10, 20, t, "clap")] + G_ + [Obj(rp, sdir=(-.5, 1, .7), shade=.4), Tufts(MEADOW, t)]
    it[4].ex = dict(smile=.9, open=.25, teeth=.5, lid=.5, squint=(.2, .2), tear=0); [it[j].ex.update(smile=.85) for j in (5, 6)]; cam = Cam((-3.6 + 5.0 * k, 1.2 + .6 * k, 37.0 - 3.0 * k), (.2, .2 + .2 * k, 0), 44, roll=1.5 - 2 * k); return scene(cam, it, "green", t, 28, .55, light=SUNNY)

# ---------------------------------------------------------------- 19 "They sang to give her away."
@shot(19)
def s19(t, c):
    k = t / dur(19); tr = ease(t, .25, .8); d = 3.2 * t; a = walk(actor("wanjiru"), d, .2, .4, 4, step=5.2, heavy=.6, head=(8 - 4 * tr, -4 - 58 * tr, 2)); a.done(); it = [Fig("wanjiru", a, dict(lid=.42, knit=-.9, brow=.03, look=(-.55 * tr, -.3 + .2 * tr), smile=-.4, tear=.9, st=t))] + crowd_dry(t + .4, .9, -7., [("aunt", -5.6, -3, 14, "raise"), ("elder", -9.8, -6, 18, "sway"), ("uncle", 5.6, -4, -12, "raise"), ("neighbour", 9.8, -6.4, -20, "clap"), ("youth", -1.6, -9, 2, "raise"), ("father", 3.0, -11, -4, "sway")])
    cam = Cam((-2.2 + 2.0 * k, 3.6 + .4 * k, 24.0 - 1.0 * k), (.2, 3.4 + .3 * k, 0), 44, roll=-1.5 + 1.5 * k); pf = [(2.0 * math.sin(i * 2.2), 1 + 3.2 * t - i * .8, (t + i * .21) % .9, i) for i in range(5)]
    def old(im, cam):                                           # a memory: colour drained towards dust, light round the edge
        g = im @ np.array([.114, .587, .299], np.float32); s_ = g[..., None] * np.array([.70, .90, 1.06], np.float32) + np.array([.05, .05, .05], np.float32); im = im * .60 + s_ * .40; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = np.clip(np.hypot((xx - W / 2) / (W * .62), (yy - H / 2) / (H * .60)) - .72, 0, 1)[..., None] * 1.1; return im * (1 - v) + np.array([.72, .86, .96], np.float32) * v
    return scene(cam, it, "dry", t, 23, .8, pre=lambda im, cam: dust(crackle(im, cam), cam, pf, "#e8bd86"), post=old)

# ---------------------------------------------------------------- 20 "He sang to bring her home."
def motes(im, cam, t, n=46, seed=5, col=(.62, .90, 1.)):
    """Seeds and gold dust drifting in the evening light."""
    lay = np.zeros((H, W), np.float32)
    for u in np.random.default_rng(seed).random((n, 6)): x = (u[0] * 1.2 - .1 + .03 * math.sin(t * (1 + u[1]) + u[2] * 6)) * W; y = ((u[1] - t * (.03 + .05 * u[3])) % 1.1 - .05) * H; r = 2.5 + 8 * u[4] ** 3; cv2.circle(lay, (int(x * 8), int(y * 8)), int(r * 8), float((.35 + .45 * u[5]) * (.6 + .4 * math.sin(t * 3 + u[2] * 9))), -1, cv2.LINE_AA, 3)
    a = cv2.GaussianBlur(lay, (0, 0), 2.2)[..., None]; return im * (1 - a) + np.array(col, np.float32) * a
@shot(20)
def s20(t, c):
    k = ease(t, 0, dur(20)); T = T_(20, t); m = say(T, .55) * (T < 40.0) + .16 * max(0, math.sin((T - 40.0) * 7)) * (T >= 40.0); ln = ease(t, .55, 1.25); cl = ease(t, 1.45, 1.75); sw = math.sin(t * 2.3); a = Act(actor("warrior"), -2.05, 0, 24); a.torso(.10 * sw, .2, 0, (0, 0, 0), (0, 0, -2 + 1.2 * sw), (4 + 3 * ln, 10 + 10 * ln, -7 * ln)); a.stand(.2).hand("R", (.24, -.84, .2)); b = Act(actor("wanjiru"), 2.35, .55, -26); b.torso(-.55 * ln + .10 * sw, -.25, 0, (0, 0, 0), (0, 0, 3 * ln + 1.2 * sw), (3 + 4 * ln, 4 + 8 * ln, 15 * ln)); b.stand()
    b.hand("R", (0, 0, 0), (1, -.8, -.2), (.1, .55, .9), (.4, .5, .8), 16, 4, (12, 5), w=a.shoulder("L") + np.array([-.65, -2.6, 2.7])).hand("L", (.24, -.84, .2)); a.hand("L", (.30, -.78, .3)); a.done(); b.done()
    it = [Fig("warrior", a, dict(open=m, round=.40, smile=.35 + .35 * ln, lid=.52 + .55 * ease(t, .5, .75) * (1 - ease(t, 1.5, 1.8)), look=(.55, -.25), brow=.05, knit=-.35), grade=(1.08, .98, .90), sway=(.06 * sw, 0), shadow=False, sdir=(-.8, .7, .5)), Fig("wanjiru", b, dict(smile=.75 + .25 * ln, lid=.38 + .75 * cl, squint=(.08, .08), look=(-.6, .35), brow=.03, smirk=0), grade=(1.08, .98, .90), shadow=False, sdir=(-.8, .7, .5))]
    cam = Cam((.9 - .9 * k, 7.6, 18.4 - 3.4 * k), (-.05, 7.55 + .2 * k, 0), 41, roll=1.5 - 1.5 * k); return scene(cam, it, "gold", t, 16, 1.05, light=(-.8, .5, .4), post=lambda im, cam: motes(im, cam, t))
