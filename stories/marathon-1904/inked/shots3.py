"""Shots 43 to 62: strychnine, ghosts, and the finish."""
from stagecraft import *
from shots1 import haul, bust
from shots2 import folded, pointing

# 43 "His trainers refuse, crack"
@shot(43)
def s43(t, c):
    w = math.sin(t * 10) * ease(t, said(207, 43), said(207, 43) + .1); it = []
    for n, x, s, sd in (("lucas", -3.7, 1, 0.), ("train2", 3.7, -1, .4)): br, dr = breathe(t, sd); a = Act(actor(n), x, 0, 8 * s); a.torso(br, -.1, 0, (0, 0, 0), (-3 + dr, 0, 0), (6, 16 * math.sin(t * 10 + sd) * ease(t, .5, .65), 0)); a.stand(.6); folded(a); a.done(); it.append(Who(n, a, dict(lid=.42, knit=.8, brow=-.01, smile=-.5, look=(0, -.45), crease=.4), t))
    cam = cam_((1.2 - 1.4 * t, -3.8 + .5 * t, 30 - 2 * t), (0, 1.5, 0), 43, t, 2 - 2 * t); return scene(cam, road(), it, t, 29, 1.)

# 44 "open a vial of strychnine, rat poison,"
@shot(44)
def s44(t, c):
    o = pop(t, said(209, 44) - .1, said(209, 44) + .25); fc = said(215, 44); u = ease(t, .75, 1.05); a = bust("lucas", t, 0, 8, (10 - 4 * u, 0, -4), .8); V_ = V3(-.9, 2.0 + .10 * math.sin(t * 3), 5.6); held(a, "R", V_ + V3(0, .5, -.35), Y, (0, 0, -1), (40, 48, 54, 60), (10, 24)); k = V_ + V3(0, 2.5, .3); cork = k + V3(2.6 * o, 1.6 * o + .5 * math.sin(math.pi * o), .3); a.hand("L", (0, 0, 0), (1, -.4, -.3), (-.75, -.35, .2), (.1, .9, .5), (30, 44, 56, 64), 2, (36, 26), w=cork + V3(2.0, .65, -.35)); a.done(); h = a.p.P["head"]
    vm = vial(V_ - V3(0, 1.0, -.3), V3(.10 * math.sin(t * 4), 1, .05), Z, .92, False, .8); cam = cam_(V3(1.6 - 1.2 * t, 4.0, 22.5 - 3.6 * u), lerp((.2, 4.4, 2), (-.1, 4.5, 3), u), 41, t, -3 + 3 * t)
    gl = Obj(star(V_ + V3(.7, 2.0, 1.4), cam, .95 * pop(t, fc - .05, fc + .12) * (1 - ease(t, fc + .3, fc + .55)) + .001, 5, ("sun_",) * 3), lw=.5, shadow=False, shade=0)
    return scene(cam, road(), [Who("lucas", a, dict(KNOW, smile=.7, teeth=.75, lid=.40, look=(-.15, -.55), arch=(.1, .9)), t, group="v"), Obj(vm, group="v"), Obj([lathe([(0, -.35), (.36, -.35), (.42, .35), (0, .35)], "bark_d", cork, "ring", 14)], group="v")] + [Obj([blob(k + V3(.3 * math.sin(5 * t + i) - 1.9 * ((t * .9 + i / 4) % 1), .6 + 2.6 * ((t * .9 + i / 4) % 1), 0), .16 + .5 * ((t * .9 + i / 4) % 1) * (1 - ((t * .9 + i / 4) % 1)) * 1.0, "sickg", i)], lw=.5, shadow=False, shade=.3) for i in range(4) if o > .5] + [gl], t, 17, 1.2)
colour("sickg", "#b9d65a")

# 45 "wash it down"
@shot(45)
def s45(t, c):
    u = ease(t, .02, .30); g = abs(math.sin(max(0, t - .3) * 10)); a = bust("hicks", t, 66, 2, (-24 - 4 * g, 0, 3), .5); a.done(); m = a.p.at("head", V3(0, -.85, 1.65)); up = nrm(lerp((.2, .9, -.2), (-.45, -.62, -.62), u)); up = nrm(a.F @ V3(0, .1, 1) * .15 + (m - (m + a.F @ V3(-.7, 1.6, 2.3)))) if u > .98 else nrm(lerp(V3(0, 1, -.1), nrm(-(a.F @ V3(-.7, 1.6, 2.3))), u)); base = lerp(m + V3(1.0, -4.2, 3.0), m - up * 3.0, u)
    held(a, "L", base + up * 1.1 - a.F @ V3(0, .35, 0) * 0, up, a.F @ V3(1, .1, -.2), (46, 52, 56, 60)); rest_arms(a, t, S="R"); a.done(); h = a.p.P["head"]; cam = cam_(h + V3(1.4 - .8 * t, .2, 19 - 1.6 * t), h + V3(.8, -.5, 0), 38, t, 3 - 3 * t)
    return scene(cam, road(), [Who("hicks", a, dict(squint=(.8, .8), knit=-.6, open=.45, smile=-.2, puff=.8 * g, sweat=1., tear=.4), t, group="v"), Obj(vial(base, up, a.F @ V3(-.2, .2, 1), .86, False, .8 * (1 - ease(t, .3, .9)) + .02), group="v")], t, 17, 1.2)

def whites(p, t, amt=1.):
    """Raw egg white hanging off his moustache and chin."""
    o = []
    for i, (x, y, L) in enumerate(((-.52, -1.0, .95), (-.2, -1.45, .8), (.24, -1.45, 1.25), (.52, -1.0, .75))): l = L * amt * (1 + .22 * math.sin(t * 5 + i)); A = p.at("head", V3(x, y, 1.78 - .3 * abs(x))); o.append(drip([A, A + V3(.03, -.45 * l, .12), A + V3(.05 * math.sin(t * 6 + i), -l, .08)], .10, "eggw", 1.1)); o.append(blob(A + V3(.05 * math.sin(t * 6 + i), -l, .08), .19, "eggw", i, 14, .03, (1, 1.25, 1)))
    return o
colour("eggw", "#f4f1d2"); colour("yolk", "#f7b52a")
# 46 "with raw egg whites,"
@shot(46)
def s46(t, c):
    u = ease(t, .0, .35); a = bust("hicks", t, -14, 6, (-10 + 12 * ease(t, .5, .7), 6, -4), .8); a.done(); m = a.p.at("head", V3(0, -.85, 1.7)); E_ = m + V3(1.2, 2.5, .8); tr = train_arm = None; b = bust("train2", t, -52, 4, (0, 0, 0), .5, 5.6, -1.6); held(b, "R", E_ + V3(.6, .1, 0), nrm(V3(1, .5, .2)), (0, .3, 1), (30, 34, 38, 42), (12, 14)); b.done(); rest_arms(a, t); a.done(); h = a.p.P["head"]
    fl = drip([E_ + V3(-.2, -.4, 0), E_ + V3(-.9, -1.3, .1), m + V3(.2, .1, .15)], .24 + .05 * math.sin(t * 20), "eggw", 1.4); y = lerp(E_ + V3(-.3, -.4, .2), m + V3(.05, .1, .1), ease(t, .3, .62)); cam = cam_(h + V3(.6 - .8 * t, -.2, 16.5 - 1.6 * t), h + V3(.7, -.6, 0), 36, t, -3 + 3 * t)
    return scene(cam, road(), [Who("train2", b, dict(KNOW), t, blur=.5), Who("hicks", a, dict(squint=(.5, .85), knit=.8, open=.5, teeth=.3, smile=-.5, puff=.4, sweat=1., crease=.5), t, group="e")] + [Obj(whites(a.p, t, ease(t, .1, .5)) + [fl] + ([put([lathe([(0, -.42), (.34, -.28), (.42, 0), (.34, .28), (0, .42)], "yolk", (0, 0, 0), "horn", 18)], y, np.eye(3), 1.)[0]] if t < .62 else []), lw=.6, group="e"), Obj([shell(E_, V3(-.9, -.5, .3), .72), shell(E_ + V3(.7, .55, .1), V3(-.5, .9, .3), .72)], group="e2")], t, 16, 1.2)

def stagger(name, t, sp=5., wild=1., z0=0., x0=0., yaw=0.):
    """A drunken, high-stepping walk that swings from side to side."""
    s = math.sin(t * 4.2); d = sp * t; a = walk(actor(name), d, x0 + 1.5 * wild * s, z0, yaw + 13 * wild * math.cos(t * 4.2), 5.0, lean=9 + 7 * math.sin(t * 5), head=(4, 8 * s, 15 * wild * s), drop=.7, width=.7, arms=False); w1, w2 = math.sin(t * 8), math.cos(t * 7); a.hand("L", (.74, .02 + .25 * w1, .32), (.5, -.6, -.6), (.75, .15 + .4 * w1, .6), (.1, 1, -.2), (16, 22, 28, 34), 7, (4, 0)); a.hand("R", (.62, .10 + .25 * w2, .42), (.5, -.6, -.6), (.6, .3 + .4 * w2, .7), (.1, 1, -.2), (20, 26, 30, 36), 7, (4, 0)); return a, d
# 47 "and he staggers forward,"
@shot(47)
def s47(t, c):
    a, d = stagger("hicks", t, 6.); a.done(); cam = cam_((4 - 3.2 * t, .2, d + 29 - 2 * t), (0, 1.0, d), 43, t, 7 * math.sin(t * 3.2), .7); return scene(cam, road_z(), [Who("hicks", a, dict(pop=(.7, .3), lid=.1, open=.4, smile=-.4, knit=-.4, look=(.4 * math.sin(t * 6), 0), sweat=1.), t, wind=.5), Obj(whites(a.p, t, .55), lw=.6)] + clouds_of_dust(t, lambda q: V3(1.5 * math.sin(q * 4.2), G + .2, 6 * q - 1.5), 8, (0, 2, -1), .8, .8, 171), t, 28, 1.)

# 48 "eyes bulging at ghosts on the road."
@shot(48)
def s48(t, c):
    v = 4.; d = v * t; a = run(actor("hicks"), d, 0, 0, 0, 7.5, 10, head=(-4, 22 * math.sin(t * 4.5), 4 * math.sin(t * 9)), bounce=.6); s3 = pop(t, .85, 1.25)
    for S, s in (("L", 1), ("R", -1)): a.hand(S, (.50, .12 + .06 * math.sin(t * 13 + s), .42), (1, -.5, -.3), (.35, 1, .1), (.05, .1, -1), (14, 18, 22, 28), 10, (6, 2))
    a.done(); g = []
    for i, (x, z, k, t0) in enumerate(((-5.0, -6, 1.12, .72), (5.4, -8, 1.2, .92), (-2.9, -22, 1.2, 1.10), (3.4, -26, 1.3, 1.22), (-9.5, -30, 1.3, 1.32))):
        u = pop(t, t0, t0 + .4)
        if u > .02: g.append(Obj([m for m in ghostm(V3(x + .7 * math.sin(3 * t + i), G + 3.6 + .9 * math.sin(4 * t + i) - 14 * (1 - min(1, u)), z + d), t + i, k * min(1.06, u), i, -1. if 0 else 1.)], lw=1., shade=.6, shadow=False, blur=.3 * (z < -10)))
    z_ = ease(t, .3, .8); cam = cam_((.8 - .8 * t, 5.2 - 1.6 * s3 * 0, d + 20 + 9 * s3), (0, 4.8 - 1.5 * s3, d), 41, t, 5 * math.sin(t * 3)); b = pop(t, .38, .62); return scene(cam, sick_z(), g + [Who("hicks", a, dict(pop=(.5 + .6 * b, .5 + .5 * b), brow=.10, knit=-.7, open=.25 + .35 * s3, smile=-.5, look=(-.7 * math.sin(t * 4.5), 0), sweat=1.), t, after=veins(a.p, .9))], t, 22 + 7 * s3, 1.)

# 49 "Miles later, he turns grey,"
@shot(49)
def s49(t, c):
    v = 5.; d = v * t; sw = said(238, 49); g = ease(t, sw - .15, sw + .35); nod = math.sin(t * 6); a = run(actor("hicks" if g < .5 else "hicks_grey"), d, 0, 0, 4, 7.2, 14, head=(10 + 5 * nod, 5 * math.sin(t * 3), 8 * math.sin(t * 3)), bounce=.55); a.done(); h = a.p.P["head"]
    cam = cam_((.8 - .9 * t, h[1] + .3, d + 20 - 3.2 * t), (0, h[1] - .5, d + 1), 36, t, -3 + 3 * t, .5); def_ = dict(SPENT, lid=.45 + .2 * g + .3 * (abs(t - 1.62) < .06), open=.25)
    def post(im, cam_v): m = im.mean(2, keepdims=True); k = .55 * ease(t, .7, 1.6); return np.clip(im * (1 - k * .6) + (m * V3(1.02, 1.0, .92)) * k * .6, 0, 1).astype(np.float32)
    w = Who("hicks" if g < .5 else "hicks_grey", a, def_, t, after=veins(a.p, .6)); mix_ = g if g < .5 else 1 - g; w.tone = None if mix_ < .01 else getattr(w, "tone", None); return scene(cam, sick_z(), [w], t, 19, 1.1, post=post)

# 50 "so his trainers dose him with"
@shot(50)
def s50(t, c):
    u = ease(t, .1, .55); g = abs(math.sin(max(0, t - .6) * 11)) * (t > .6); a = bust("hicks_grey", t, 6, 6, (-20 - 3 * g, 0, 9), .6, .4); rest_arms(a, t); a.done(); m = a.p.at("head", V3(0, -.85, 1.7)); up = nrm(lerp((.1, 1, .3), (.72, -.62, -.42), u)); base = lerp(m + V3(-5.6, -1.5, 2.5), m - up * 2.95, u); L = bust("lucas", t, 46, 6, (4, 0, 6), .5, -6.0, -.6); held(L, "L", base + up * .9, up, nrm(V3(-.3, .1, -1)), (44, 50, 54, 58)); K = bust("train2", t, -50, 6, (6, 0, -4), .5, 6.4, -.8); rest_arms(K, t); L.done(); K.done()
    cam = cam_((1.0 - 1.4 * t, 5.6, 26 - 2 * t), (.1, 4.6, 0), 41, t, 3 - 3 * t); return scene(cam, sick(), [Who("train2", K, dict(RAGE, teeth=.5), t, group="d"), Who("lucas", L, dict(KNOW, teeth=.7, smile=.6), t, group="d"), Who("hicks_grey", a, dict(lid=.55, squint=(.4, .2), knit=-.9, open=.45, puff=.8 * g, smile=-.3, sweat=1.), t, group="d"), Obj(vial(base, up, V3(0, .3, 1), .84, False, .7 * (1 - ease(t, .6, 1.2)) + .02), group="d")], t, 26, 1.1)

# 51 "rat poison again"
@shot(51)
def s51(t, c):
    fl = min(1, t / .26); q_ = t * (1 - .35 * t); zz = -6 + 10.5 * q_; y = G + .9 + 5 * (1 - fl) ** 2 + .6 * abs(math.sin(max(0, t - .26) * 13)) * math.exp(-5 * max(0, t - .26)); ax = nrm(V3(1, .5 * (1 - fl), .18 + .12 * math.sin(t * 5))); P = V3(-1.6, y, zz); face = rot(X, 620 * q_ - 330) @ Z; x = 0; cam = cam_((1.4 - 1.2 * t, -2.0 + .2 * t, 15.5 - 1.5 * t), (.1, -6.9, 0), 42, t, 5 - 5 * t); vm = vial(P, ax, face, 1.0, False, .04)
    ft = []; w = Act(actor("hicks_grey"), -2.4 + 3.2 * t, -9 + 0 * t, 70); q = walk(actor("hicks_grey"), 5 * t, -3.5, -8, 70, 5.0, lean=14, head=(12, 0, 10)); q.done(); sh_ = shell((3.6, G + .7, 3.2), V3(.4, .8, .5), 1.1); return scene(cam, sick(), [Who("hicks_grey", q, SPENT, t, blur=1.2), Obj([sh_, shell((-3.4, G + .6, 4.4), V3(-.7, .6, .3), 1.1)], lw=.8), Obj(vm)] + clouds_of_dust(t, lambda s: V3(0, G + .1, -6.6 + 10.5 * s * (1 - .35 * s)) if s > .26 else V3(0, -300, 0), 16, (0, 1.8, -1.4), .5, .6, 181, spread=.5) + weeds([(-5, -3), (5.4, -2), (4.8, 5.5)], t, 2.6), t, 14, 1.3)

# 52 "with a slug of brandy."
@shot(52)
def s52(t, c):
    g = abs(math.sin(t * 9.5)); u = ease(t, 0, .22); a = bust("hicks_grey", t, 64, 0, (-26 - 3 * g, 0, 5), .4); a.done(); m = a.p.at("head", V3(0, -.85, 1.7)); up = nrm(a.F @ V3(.42, -.70, -.58)); up = nrm(lerp(V3(0, 1, 0), up, u)); base = m - up * lerp(6.4, 5.45, u); rest_arms(a, t, S="R"); held(a, "L", base + up * 2.4, up, a.F @ V3(1, .2, .1), (32, 38, 42, 46), (20, 6)); a.done(); h = a.p.P["head"]; B = []
    for i in range(5):
        q = (t * 2.2 + i / 5) % 1; B.append(blob(base + up * (4.6 - 3.8 * q) + a.F @ V3(.2 * math.sin(9 * q + i), 0, 1.02), .13 + .10 * q, "sun_", i, 12, .05))
    dr = [drip([a.p.at("head", V3(x, -1.5, 1.55)), a.p.at("head", V3(x * 1.1, -2.2, 1.45)), a.p.at("head", V3(x * 1.1, -2.7 - .5 * math.sin(t * 6), 1.2))], .10, "brandy", 1.8) for x in (-.9, .85)]; cam = cam_(h + V3(1.6 - 1.0 * t, -.2, 24 - 2.0 * t), h + V3(1.3, .3, 0), 39, t, -4 + 4 * t); return scene(cam, sick(), [Who("hicks_grey", a, dict(lid=.35 + .6 * (g > .85), pop=(.3, .1), open=.4, puff=.9 * g, knit=-.5, smile=0, sweat=1., low=.8), t, group="b"), Obj(bottle(base, up, a.F @ V3(0, .3, 1), 1.0) + B + dr, group="b")], t, 20, 1.2)
colour("brandy", "#c8742c")

# 53 "Hicks hallucinates the finish line,"
@shot(53)
def s53(t, c):
    v = 5.; d = v * t; u = ease(t, .15, .9); a = Act(actor("hicks_grey"), -.6, d, 172); q = math.sin(t * 6); wk = walk(actor("hicks_grey"), d, 1.7, 20, 180 + 6 * math.sin(t * 3), 5.0, lean=12, head=(-4, 22, 8 * q), arms=False); r = pop(t, .35, .75); wk.hand("L", lerp((.3, -.8, .1), (.30, .28 + .04 * q, .86), r), (.6, -.8, -.2), lerp((0, -1, .2), (.05, .25, 1), r), (.1, 1, -.1), (10, 14, 18, 24), 9, (6, 0)).hand("R", (.45, -.5, .35), (.8, -.3, -.6), (.3, -.6, .8), (.8, .5, .1), 20, 6); wk.done(); zf = -26 + 5 * t; P1, P2 = V3(-8.8, 0, zf), V3(8.8, 0, zf); m = []
    for x in (-8.8, 8.8): m += post(x, zf, 19, "tapec")
    m += [tape((-8.8, 2.6, zf), (8.8, 2.6, zf), .8, t, .3)]; fl = [tri_flag for tri_flag in []]; bw = [blob((-8.8 + 17.6 * i / 10, 10.4 - 1.5 * math.sin(math.pi * i / 10) + .2 * math.sin(4 * t + i), zf), .62, ("scarlet", "tapec", "navy")[i % 3], i, 12, .02) for i in range(11)]; cp = cup((0, 4.2 + .5 * math.sin(t * 4), zf - 2), 1.15)
    hand = -20 + t; cam = cam_((-3.4 + 1.2 * t, 5.2, 20 - d + 23 - 1.5 * t), (.2, 2.6, 6 - d), 44, t, 5 * math.sin(t * 2.6))
    def mid(im, cv_):
        q = cv_.proj(np.array([[0, 4.5, zf - 3]]))[0]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); th = np.arctan2(yy - q[1], xx - q[0]); rr = np.hypot(xx - q[0], yy - q[1]); ray = (.5 + .5 * np.sin(th * 14 + t * 1.6)) ** 2; g = np.exp(-(rr / 520) ** 2) * u; k = np.clip(g * (.55 + .35 * ray), 0, .92)[..., None]; return (im * (1 - k) + np.array((.72, .95, 1.), np.float32) * k).astype(np.float32)
    def post_(im, cv_):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); A = 5 * u * np.clip(1 - np.abs(yy - H * .42) / (H * .4), 0, 1); return cv2.remap(im.astype(np.float32), xx + A * np.sin(yy / 38 + t * 9), yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return scene(cam, sick_z(), ([Obj(m + bw, lw=.6 + .4 * u, shadow=False, shade=.4), Obj(cp, lw=.8, shadow=False)] if u > .05 else []) + [Who("hicks_grey", wk, dict(pop=(.5, .4), open=.4, smile=.5), t)], t, 30, .8, mid=mid, post=post_)

# 54 "so his trainers grab him under both arms,"
@shot(54)
def s54(t, c):
    g = said(261, 54); u = ease(t, g - .30, g + .06); h, a, b = haul(t, -4, 3.2, gap=lerp(8.4, 4.7, u), sag=lerp(1.6, 2.6, u)); z = -4 + 3.2 * t
    if u < 1:
        w = math.sin(t * 7); S_ = [snap(q) for q in (h, a, b)]
        for S, s in (("L", 1), ("R", -1)): h.hand(S, (.35, -.75 + .1 * w * s, .25), (.6, .5, -.6), (.6, -.5, .5), (.3, .6, .7), 26, 5)
        for q, S, s in ((a, "L", 1), (b, "R", -1)): q.hand(S, (.55, -.12, .72), (.6, -.7, -.3), (.1, .3, 1), (.1, 1, -.1), (12, 16, 20, 26), 9, (6, 0))
        for q, s0 in zip((h, a, b), S_): blend(q, s0, 1 - ease(t, g - .26, g + .06))
    cam = cam_((3.6 - 2 * t, 2.6, z + 33 - 2.2 * t), (0, 1.4, z), 43, t, 3 - 3 * t); return scene(cam, road_z(), [Who("hicks_grey", h, dict(SPENT, lid=.6), t, group="g"), Who("lucas", a, dict(RAGE, look=(.4, -.2)), t, group="g"), Who("train2", b, dict(RAGE, look=(-.4, -.2)), t, group="g")] + clouds_of_dust(t, lambda q: V3(0, G + .2, -4 + 3.2 * q - 3), 6, (0, 2, -1), .8, .8, 191, spread=3.), t, 32, .9)

# 55 "and lift his dead weight as his shoes pedal thin air"
@shot(55)
def s55(t, c):
    up = 3.7 * pop(t, .10, .55); cut = 1.12; h, a, b = haul(t, -8, 4.4, sag=2.7, up=up, feet="pedal", d0=.6); z = -8 + 4.4 * t; w = t * 15
    for S, s in (("L", 0.), ("R", math.pi)): c_, q = math.cos(w + s), math.sin(w + s); h.foot(S, w=h.p.root + V3(.85 if S == "L" else -.85, -6.0 + 1.35 * q, .9 + 2.5 * c_), pole=(.1, .25, 1), pitch=18 * c_)
    if t < cut: cam = cam_((4.6 - 2.6 * t, 1.0 + 1.2 * t, z + 35 - 2 * t), (0, 1.6, z), 43, t, 3 - 3 * t)
    else: q = t - cut; cam = cam_((6.4 - 2.6 * q, -5.0, z + 17.5 - 1.2 * q), (0, -4.7, z), 42, t, 5 - 4 * q)
    return scene(cam, lanes_z(), [Who("hicks_grey", h, dict(SPENT, lid=.78, open=.3), t, group="g"), Who("lucas", a, dict(PAIN, look=(.2, 0)), t, group="g"), Who("train2", b, dict(PAIN, look=(-.2, 0)), t, group="g")] + clouds_of_dust(t, lambda q: V3(0, G + .2, -8 + 4.4 * q - 2), 8, (0, 1.8, -1), .7, .7, 201, spread=4.), t, 33 if t < cut else 17, .9, "cheer")

# 56 "across the tape."
@shot(56)
def s56(t, c):
    v = 8.5; z = -8 + v * t; sn = .50; h, a, b = haul(t, -8, v, sag=2.7, up=1.6, feet="pedal"); w = t * 15
    for S, s in (("L", 0.), ("R", math.pi)): c_, q = math.cos(w + s), math.sin(w + s); h.foot(S, w=h.p.root + V3(.85 if S == "L" else -.85, -5.8 + 1.2 * q, .7 + 2.2 * c_), pole=(.1, .25, 1), pitch=18 * c_)
    zt = -8 + v * sn + 2.7; it = [Obj(post(x, zt, 13.5), group=None) for x in (-10.5, 10.5)]
    ch = h.p.root + V3(0, 3.4, 2.5)
    if t < sn: k = ease(t, sn - .12, sn); it.append(Obj([ribbon([(-10.5, 1.4, zt), (-5, 1.3 + .1 * math.sin(t * 11), zt), (0, 1.25, zt + .5 * k), (5, 1.3 - .1 * math.sin(t * 11), zt), (10.5, 1.4, zt)], .42, Y)], lw=1.))
    else:
        u = t - sn
        for s in (-1, 1): it.append(Obj([ribbon([ch + V3(.15 * s, .2 * math.sin(20 * u), 0), ch + V3(2.8 * s, .9 * math.sin(16 * u + s) + .3, -.6 - 2 * u), ch + V3(5.6 * s, -.4 + 1.2 * math.sin(16 * u - 1.4), -2 - 7 * u), ch + V3(8.0 * s, .8 + 1.2 * math.sin(16 * u - 2.8), -4 - 11 * u)], .40, Y)], lw=1.))
    H_ = []
    for i in range(46): r = np.random.default_rng(i); q = max(0, t - sn); H_.append(box(V3(r.uniform(-11, 11), 17 * q * r.uniform(.4, 1.5) - 9 * q * q + r.uniform(1, 9), zt + r.uniform(-7, 9)), (.5, .34, .06), ("scarlet", "tapec", "navy", "sash")[i % 4], rot(nrm(r.normal(0, 1, 3)), 500 * t + 50 * i)))
    if t > sn: it.append(Obj(H_, lw=.35, shadow=False))
    cam = cam_((-3.6 + 3 * t, .6, zt + 31.5 + .0 * t), (0, 1.0, lerp(z, zt, .5)), 43, t, -4 + 4 * t); return scene(cam, lanes_z(zt), it + [Who("hicks_grey", h, dict(SPENT, lid=.6), t, group="g"), Who("lucas", a, dict(JOY, knit=.4), t, group="g"), Who("train2", b, dict(JOY, knit=.5), t, group="g")], t, 29, .9, "cheer", 1.3)

def patient(t, x=0., z=0., yaw=-90.):
    """Hicks laid out on the grass, head to the right."""
    b = math.sin(t * 7); a = supine("hicks_grey", x, z, yaw, t, 2.5 * b, (2 * b, 0, 0)); return a
# 57 "Doctors rush in"
@shot(57)
def s57(t, c):
    a = Act(actor("hicks_grey"), 0, 0, 0); a = supine("hicks_grey", 0, 6.0, 0, t, 2 * math.sin(t * 7), (30, 0, 6)); a.hand("L", (.75, .0, -.5), (.5, 1, 0), (1, 0, .1), (0, .6, -1), 18, 6).hand("R", (.80, .0, -.45), (.5, 1, 0), (1, 0, .1), (0, .6, -1), 18, 6); a.done(); it = [Who("hicks_grey", a, dict(lid=.95, open=.3, smile=-.3), t)]
    for i, (n, x0, x1, z) in enumerate((("doctor", -9.5, -4.6, -2.0), ("clerk", 10.5, 4.8, -4.2))):
        k = min(1, t / .72); e = k * (1.6 - .6 * k); X_ = lerp(x0, x1, e); yw = 62 if x0 < 0 else -62; L = abs(x1 - x0) * e; r = run(actor(n), L, x0, z, 90 if x0 < 0 else -90, 11, 20, head=(12, 0, 0)); r.done(); it.append(Who(n, r, dict(FEAR, open=.3, knit=.4), t))
    cam = cam_((1.6 - 1.4 * t, 5.0, 35 - 3 * t), (0, .4, 0), 43, t, -3 + 3 * t); return scene(cam, lanes_z(), it, t, 34, .9, "calm")
# 58 "and save his life,"
@shot(58)
def s58(t, c):
    n_ = math.sin(t * 9); a = kneel("doctor", 0, -1.0, 14, t, 1., (4, 0, 0), (22, 0, 0), (4 + 3 * n_, -6, 4)); W_ = a.p.root + a.F @ V3(-.6, 2.2, 3.9) + V3(0, .12 * n_, 0); held(a, "L", W_ + V3(.55, .1, -.15), V3(1, .1, .2), (0, .2, 1), (30, 36, 40, 44), (18, 10)); a.hand("R", (.42, -.30, .62), (.9, -.7, -.1), (-.45, .75, .35), (.1, -.35, 1), (46, 54, 60, 64), 2, (30, 20)); a.done(); wt = a.p.P["wrist.R"] + a.F @ V3(1.0, 1.3, .9); w_ = put([lathe([(0, -.14), (.72, -.14), (.80, 0), (.72, .14), (.6, .16), (0, .12)], "sash", (0, 0, 0), "horn", 26, R=rot(X, 90)), lathe([(0, .13), (.58, .13), (.58, .17), (0, .17)], "white_", (0, 0, 0), "ring", 24, R=rot(X, 90)), box((0, .22, .20), (.05, .26, .02), "ink_b", rot(Z, -90 - 340 * t)), box((.12, 0, .20), (.18, .05, .02), "ink_b")], wt, aim(V3(.1, .2, 1)), .8)
    h = supine("hicks_grey", 4.6, 5.2, -86, t, 3 * math.sin(t * 7), (22, -20, 0)); h.o[1] += .3; h.hand("R", (0, 0, 0), (.4, 1, .2), h.F.T @ nrm(V3(-.95, .15, 0)) * V3(-1, 1, 1), h.F.T @ V3(0, .9, .5) * V3(-1, 1, 1), 24, 4, w=W_ + V3(.9, -.1, .1)); h.done()
    cam = cam_((1.0 - 1.0 * t, 1.6, 22.5 - 1.8 * t), (-.1, -.6, 0), 42, t, 2 - 2 * t); return scene(cam, stadium(), [Who("doctor", a, dict(knit=-.5, smile=.25 + .3 * ease(t, .5, .7), open=.12, lid=.2, look=(.1, -.4 + .3 * n_), sweat=.6), t, group="p"), Obj(w_, group="p"), Who("hicks_grey", h, dict(lid=.7 - .4 * ease(t, .45, .7), open=.15, smile=-.1), t)], t, 22, 1.)

# 59 "and judges hand him the trophy,"
@shot(59)
def s59(t, c):
    g = said(296, 59) if 0 else .72; u = ease(t, .45, 1.05); dz = pop(t, 1.05, 1.3); J = Act(actor("judge"), -4.6, -.4, 48); J.torso(0, 0, .2, (0, 0, 0), (4 + 7 * u, 0, 0), (0, 8, 0)); J.stand(.4, .5); h = Act(actor("hicks_grey"), 4.0, 0, -26); sw = math.sin(t * 5); h.torso(.25 * sw, .5 + .5 * dz, 0, (0, 0, 3 * sw), (10 + 4 * dz, 0, 3 * sw), (6, 0, 9 * sw * (1 - .4 * dz))); h.stand(.5); C_ = lerp(V3(-2.2, 1.0, 4.2), V3(1.4, .7 - .5 * dz, 4.4), u); k = .82
    for q, S, off in ((J, "L", V3(-1.1, .9, 1.0)), (J, "R", V3(-1.5, .7, .3)), (h, "R", V3(1.0, .5, 1.1)), (h, "L", V3(1.8, .5, -.2))):
        s = 1 if S == "L" else -1; out = nrm(off * V3(1, 0, 1)); free = q.shoulder(S) + q.F @ V3(1.2 * s, -4.6, 2.4); w = C_ + off * k if q is J else lerp(free, C_ + off * k, ease(t, .5, 1.0)); q.hand(S, (0, 0, 0), (1, -.6, -.3), q.F.T @ nrm(V3(-out[0] * .3, .35, -.1) + V3(.7 * (1 if q is J else -1), 0, .5)) * V3(s, 1, 1), q.F.T @ nrm(out + V3(0, -.4, .2)) * V3(s, 1, 1), (28, 34, 38, 42), 4, (22, 10), w=w)
    J.done(); h.done(); cam = cam_((-1.2 + 1.2 * t, 3.4, 30 - 2.4 * t), (0, 2.3, 0), 43, t, -2 + 2 * t); gl = Obj(star(C_ + V3(1.2, 4.6, 1.6), cam, 1.3 * pop(t, 1.1, 1.25) * (1 - ease(t, 1.38, 1.6)) + .001, 4, ("sun_",) * 3), lw=.5, shadow=False, shade=0)
    return scene(cam, stadium(), [Who("judge", J, dict(smile=.65, teeth=.6, open=.15, lid=.25, arch=(.3, .3)), t, group="t"), Who("hicks_grey", h, dict(SPENT, lid=.62 - .4 * dz, smile=-.2, open=.2), t, group="t"), Obj(cup(C_, k), group="t"), gl], t, 29, 1., "cheer")

# 60 "Hicks lost eight pounds in one afternoon,"
@shot(60)
def s60(t, c):
    sw = math.sin(t * 3.4); a = Act(actor("hicks_grey"), 0, 0, 6 + 5 * sw); a.torso(.3 * sw, .5, 0, (0, 0, 4 * sw), (11 + 3 * math.sin(t * 6.8), 0, 4 * sw), (4, 10 * math.sin(t * 2), 9 * sw)); a.stand(.25); g = pop(t, .45, .8); pl = .5 + .5 * math.sin(max(0, t - .8) * 7); hp = a.p.root + a.F @ V3(-2.0, .1, .9)
    a.hand("R", (0, 0, 0), (1, .1, -.7), (-.25, -.6, .8), (-.9, .1, .3) if 0 else (.9, .3, .2), (40, 48, 52, 56), 3, (26, 14), w=lerp(a.shoulder("R") + a.F @ V3(-1.4, -4.8, .5), hp + a.F @ V3(-1.2 - .9 * pl, 0, .9 * pl), g)); a.hand("L", (.26, -.92, .10), (.9, -.2, -1), (.05, -1, .15), (1, .1, .2), (14, 20, 26, 32), 3, (18, 8)); a.done(); fr = a.p.P["wrist.R"] + a.F @ V3(.35, -.6, .8)
    cam = cam_((1.4 - 1.1 * t, 2.0, 32 - 3.4 * ease(t, 0, 2.3)), (0, 1.5, 0), 42, t, 2 - 2 * t); return scene(cam, stadium(), [Who("hicks_grey", a, dict(SPENT, lid=.38 + .55 * (abs(t - 1.2) < .06), look=(-.3 * g, -.6 * g), open=.12, puff=-.4), t, group="b")], t, 30, 1.)

# 61 "won Olympic gold,"
@shot(61)
def s61(t, c):
    g = said(307, 61) if 0 else .74; u = pop(t, .12, .5); gr = ease(t, .5, .85); a = bust("hicks_grey", t, -6, 4, (-3 - 5 * gr, 0, 7 * math.sin(t * 4)), 1.); h0 = a.sh["head"]; M = lerp(h0 + V3(-2.6, -8, 3.2), h0 + a.F @ V3(-2.3, -1.5, 2.4), u); w = .25 * math.sin(t * 9); a.hand("R", (0, 0, 0), (1, -.8, -.2), (.35, 1, .1), (.25, -.2, 1), (56, 60, 64, 68), 1, (32, 26), w=M + V3(-1.15, -2.7, -.5)); a.done(); h = a.p.P["head"]; nk = [a.p.P["head"] + a.F @ V3(1.3, -2.9, 1.6), M + V3(1.5, -1.8, .8), M + V3(.1, .95, .1)]; cam = cam_(h + V3(.4 - .5 * t, -.2, 19 - 2.4 * t), h + V3(-.9, -.7, 0), 38, t, 3 - 3 * t)
    gl = Obj(star(M + V3(.5, .5, .6), cam, .85 * pop(t, g, g + .15) * (1 - ease(t, g + .25, g + .42)) + .001, 7, ("sun_",) * 3), lw=.5, shadow=False, shade=0); return scene(cam, stadium(), [Who("hicks_grey", a, dict(lid=.42 - .2 * gr, smile=.8 * gr - .2, teeth=.9 * gr, open=.1, wide=1. + .15 * gr, look=(-.3, 0), knit=-.5, low=.8, sweat=.8, crease=.4), t, group="m", after=veins(a.p, .8)), Obj(medal(M, 1.1, V3(.25 + w, .05, 1)) + [ribbon(nk, .22, V3(.8, .5, 0), "scarlet")], group="m"), gl], t, 18, 1.1, "cheer")

# 62 "and learned the real race was surviving his own corner."
@shot(62)
def s62(t, c):
    j = math.sin(t * 5); L_ = said(314, 62) if 0 else 1.35; lk = keys(t, (0, 0), (1.15, 0), (1.3, -.75), (1.85, -.75), (2.0, .75), (2.7, .75)); up = pop(t, 1.0, 1.4); a = Act(actor("hicks_grey"), 0, 0, 0); a.torso(.1 * j, .9, 0, (0, 0, 2 * j), (10, 0, 2 * j), (2, float(18 * lk) * -1 * -1 * .8, 4 * j)); a.stand(.3)
    C_ = a.p.root + V3(0, 1.3, 3.0)
    for S, s in (("L", 1), ("R", -1)): a.hand(S, (0, 0, 0), (1, -.5, -.3), (-.55, .5, .55), (.9, -.2, .35), (28, 34, 38, 42), 4, (18, 10), w=C_ + V3(1.6 * s, .8, .1))
    a.done(); T = []; P = []
    for n, x, S, s in (("lucas", -4.2, "L", 1), ("train2", 4.2, "R", -1)):
        b = Act(actor(n), x, -1.6, 14 * s); b.torso(.1 * j, .1, 0, (0, 0, -3 * s), (3, 0, -3 * s), (0, 14 * s, -4 * s)); b.stand(.45); o = "R" if S == "L" else "L"; sh = a.shoulder("R" if S == "L" else "L"); b.hand(S, (0, 0, 0), (.7, .4, -.6), b.F.T @ nrm(V3(s * .7, -.25, .5)) * V3(1 if S == "L" else -1, 1, 1), b.F.T @ V3(0, 1, .25) * V3(1 if S == "L" else -1, 1, 1), (18, 24, 28, 34), 5, (10, 4), w=sh + (V3(-.8, 1.05, .1) if s > 0 else V3(1.2, -1.5, 1.3))); W_ = lerp(b.shoulder(o) + V3(-1.0 * s, -4.0, 2.4), b.shoulder(o) + V3(.9 * s, -1.3 + .25 * j, 3.2), up); held(b, o, W_, V3(-.12 * s, 1, 0), (0, -.1, 1) if 0 else (-s * .5, 0, -1), (40, 46, 50, 54), (18, 16)); b.done(); T.append(Who(n, b, dict(KNOW, smile=.75, teeth=.9 * up, lid=.38, arch=(.8, .1) if s > 0 else (.1, .8), look=(.5 * s, 0)), t, group="z")); P += (bottle(W_ - V3(0, 1.5, -.1), V3(-.12 * s, 1, 0), Z, .92) if n == "train2" else vial(W_ - V3(0, .9, -.1), V3(-.12 * s, 1, 0), Z, .95, True, .7))
    cam = cam_((1.2 - .9 * t, 3.4 + .3 * t, 34 - 3.0 * ease(t, 0, 2.8)), (0, 2.5, 0), 43, t, 2 - 1.2 * t); C2 = []
    for i in range(34): r = np.random.default_rng(i); y = (r.uniform(0, 26) - 7 * t) % 26 - 7; C2.append(box(V3(r.uniform(-12, 12) + math.sin(2 * t + i), y, r.uniform(-9, 6)), (.5, .34, .06), ("scarlet", "tapec", "navy", "sash")[i % 4], rot(nrm(r.normal(0, 1, 3)), 300 * t + 50 * i)))
    return scene(cam, stadium(), [Obj(C2, lw=.35, shadow=False)] + T + [Who("hicks_grey", a, dict(pop=(.45, .4), lid=.12 + .8 * (abs(t - 1.22) < .05), brow=.05, knit=-.8, smile=-.5, teeth=.4, open=.08, look=(float(lk), .05), sweat=1., low=.7), t, group="z"), Obj(P + cup(C_ - V3(0, 1.2, 0), .8), group="z")], t, 32, 1., "cheer", 1.1)
