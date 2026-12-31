"""New shots 5 to 13: the calm face, the badge, the friend, the table full of eyes."""
from shots import *
from sets import once, Box, Ocean, Tex, steelwall, pipes, deckfloor, hatch, flakes, wardroom, clinic, box, rod, lamp, lamp_at, optable, stool, sickbay
from cast import mask3
from props import badge_tex
from inkedkit.film import stage
import shots1

def hold(a, v, S, p, f, back=None, curl=(60, 66, 70, 74), thumb=(38, 26), pole=(1, -.45, .1)):
    """A tool in either fist, as he sees it. The tool hangs from the hand: returns the point it is held at, and its direction."""
    s = 1 if S == "R" else -1; back = back or (-.3 * s, .5, -.8); P = v.at(*p); f = nrm(v.to(*f)); b = v.to(*back); n = nrm(b - f * np.dot(b, f)); d = np.cross(n, f) * s; q = a.p; k = np.linalg.norm(q.b.head["finger3-1." + S] - q.b.head["wrist." + S])
    q.arm(S, P - d * k * 1.02 + n * k * .30, a.L2W(S, pole), q.hand_R(S, d, n)); q.fingers(S, curl, 0, thumb); a.done(); d, n = (q.Rg["wrist." + S] @ e for e in q.hand_rest(S)); return q.P["wrist." + S] + d * k * 1.02 - n * k * .30, np.cross(d, n) * s
def facing(cam, turn=0., tilt=0., swing=0.):
    """A turn that makes a flat thing look at him."""
    return np.stack([cam.R[0], cam.R[1], -cam.R[2]], 1) @ euler(tilt, swing, turn)

_ty, _tx = np.mgrid[0:H, 0:W].astype(np.float32)
def in_steel(im, room, t, turn):
    """What a polished tray shows of a picture: turned round, a little bent, cool, with streaks of light; and the tray round it."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); x, y = _tx - W / 2 - 10 * math.sin(t * 2.3), _ty - 900 - 12 * math.sin(t * 1.9); u, v = x * c + y * s, -x * s + y * c
    q = cv2.remap(im.astype(np.float32), W / 2 - u * 1.04 + 9 * np.sin(v / 120 + t * 5), v * 1.02 + 900 + 7 * np.sin(u / 95 + t * 4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); q = q * np.array((.98, .93, .86), np.float32) + np.array((.055, .04, .02), np.float32)
    st = np.exp(-((u + v * .42 + 330 - 160 * t) / 46.) ** 2) * .26 + np.exp(-((u + v * .42 + 430 - 160 * t) / 15.) ** 2) * .22; q = q * (1 - st[..., None]) + st[..., None]
    rr = lambda a, b, r: np.hypot(np.maximum(np.abs(u) - a + r, 0), np.maximum(np.abs(v) - b + r, 0)) + np.minimum(np.maximum(np.abs(u) - a + r, np.abs(v) - b + r), 0) - r; d = rr(468, 830, 120); m = lambda e: np.clip(.5 - e, 0, 1)[..., None]
    o = room * .62; sh = np.clip(1 - np.maximum(rr(500, 862, 140), 0) / 60, 0, 1)[..., None] * .45; o = o * (1 - sh); lip = np.array((.84, .78, .70), np.float32) * (1. + .16 * np.sin(np.arctan2(v, u) * 3 + 1))[..., None]; ink = np.array((.13, .09, .11), np.float32)
    o = o * (1 - m(d - 52)) + ink * m(d - 52); o = o * (1 - m(d - 43)) + lip * m(d - 43); o = o * (1 - m(d - 9)) + ink * m(d - 9); return (o * (1 - m(d)) + q * m(d)).astype(np.float32)

@shot(5)
def s5(t, c):
    """His own face in the steel tray. Panic, pushed down into calm. One eyebrow will not obey."""
    T = dur(5); go = word(24) - start(5) - .35; u = ease(t, go, go + .45); tw = max(0, math.sin((t - go) * 21)) * ease(t, go + .3, go + .5); a = Act(actor("demara_mask"), 0, 0, 3 * math.sin(t * 2)); sh = (1 - u) * math.sin(t * 60); a.torso(.05 * sh, .10 * math.sin(t * 6) * (1 - u) + .25 * u, 0, (0, 0, 0), (4 + 2 * math.sin(t * 5), 0, sh), (2 - 5 * u, 9 * math.sin(t * 3.3) * (1 - .6 * u), 5 * math.sin(t * 2.4) + sh)); a.stand(); rest_arms(a, t); a.done(); h = a.p.P["head"]
    e = mix(dict(PANIC, look=(.25 * math.sin(t * 17), .1)), dict(CALM, lid=.30, look=(.1 * math.sin(t * 4), 0), sweat=1., smile=.36, arch=(.95 * tw, 0), brow=.03), u); e = blink(e, t, go + .2, 1.62); ic = cam_(h + V3(*path(t, (0, 1.6, -.2, 11.5), (go, .2, .2, 9.6), (T, -.7, .3, 8.4))), h + V3(0, -.35, 0), 40, t, float(path(t, (0, -9.), (T, 6.))[0]), .4)
    cam = cam_(V3(0, 7, 14), V3(0, 6.4, 0), 50, t, 0, .4); v = View(cam); b = body(cam, t); tn = 4 * math.sin(t * 2.1) + 1.5 * sh
    for S, s in (("L", -1), ("R", 1)): v.hand(b, S, (s * .86, -1.95 + .05 * math.sin(t * 5 + s) + .02 * sh, 4.3), (-s * .22, .95, .22), (-s * .60, .05, .80), curl=(20, 30, 38, 44), spread=6, thumb=(8, 4))
    b.done(); bg = lambda cm: in_steel(stage(sickbay().render(ic, t=t, focus=9), ic, [Who("demara_mask", a, e, t, mask=1.)], c.setdefault("inner", {}), (int(round(t * 30)) // 3) * .9), sickbay().render(cm, t=t, focus=60), t, tn)
    return scene(cam, sickbay(), [Mine(b, cam, t)], t, bg=bg)

@shot(6)
def s6(t, c):
    """They lean in round the table and stare. At us."""
    T = dur(6); it = []; b = patient(t, 10); tr = tremble(t, .8)
    for i, (n, x, z, l, m) in enumerate((("tar1", 2.7, 7.8, .0, 1), ("aide", .1, 10.6, 1.9, 0), ("tar2", -2.6, 8.0, -.3, 1))):
        u = ease(t, .05 + .22 * i, .30 + .22 * i); a = pose(n, x * (1.12 - .12 * t / T), z - .7 * u, 180 + x * 7, t, i * 1.7, lean=(8 + 15 * u, 0, 0), head=(4 - 10 * u, x * 9 * (1 - u), (4, -7, 5)[i] * u), lift=l); rest_arms(a, t, i); a.done(); e = blink(mix(dict(look=(0, -.7), lid=.35), dict(pop=(.45, .45), brow=.10, knit=(-.2, -.6, .3)[i], look=(0, .12), open=.10 if n == "aide" else 0, lid=.04), u), t, .75 + .3 * i); it.append(Who(n, a, e, t, extra=mask3(a.p, 0.) if m else ()))
    eye = V3(*path(t, (0, 1.6, G + 18.6, -7.2), (T * .5, -.6, G + 19.0, -6.4), (T, .4, G + 18.2, -4.9))); cam = cam_(eye, V3(*path(t, (0, 1.6, G + 14.6, 7), (T * .55, -1.0, G + 15.3, 7), (T, .1, G + 15.0, 7))), 50, t, float(path(t, (0, -6.), (T, 5.))[0]), .5); v = View(cam); me = body(cam, t); v.hand(me, "L", (-1.15 + tr(3), -3.1 + tr(4), 5.4), (.25, .85, .45), (.35, -.45, .8), curl=(14, 18, 24, 32), spread=12, thumb=(12, 6)); v.hand(me, "R", (1.15 + tr(1), -3.2 + tr(2), 5.4), (-.25, .85, .45), (-.35, -.45, .8), curl=(14, 18, 24, 32), spread=12, thumb=(12, 6)); me.done()
    return scene(cam, sickbay(), it + [table(), Who("hurt1", b, dict(JOY, look=(0, .3)), t, group="t"), Mine(me, cam, t)], t, focus=15, post=seen(t, blink_=max(0., 1 - abs(t - 1.02) / .08)))

@shot(8)
def s8(t, c):
    """He looks down at his own chest. The badge hangs crooked; he sets it straight with both hands."""
    T = dur(8); go = word(36) - start(8); u = ease(t, go + .25, go + .55); an = -19 * (1 - u) + 7 * spring(t - go - .55, 3.4, 5) * (t > go + .55) + 1.6 * math.sin(t * 3); dn = ease(t, -.15, .35); cam = cam_(V3(*path(t, (0, -.5, 10.9, 1.), (T, .4, 10.3, .8))), V3(*path(t, (0, -.3, 7.5, 6.), (.4, -.1, 3.6, 5.6), (T, .1, 2.6, 5.0))), 52, t, float(path(t, (0, 9.), (.5, -3.), (T, 4.))[0]), .5); v = View(cam); a = body(cam, t, down=1.7, back=1.7, lean=4)
    C = v.at(.05 * math.sin(t * 2.2), .28 + .05 * math.sin(t * 4), lerp(5.2, 4.5, ease(t, 0, T))); R = facing(cam, an, -8 + 4 * math.sin(t * 2.6), 7 * math.sin(t * 1.9)); m = card(C, 1.95, .78, R, .06)
    for S, s in (("L", -1), ("R", 1)): v_ = cam.R; w = C + R @ V3(s * 1.06, -1.42, .05); m_ = V3(1 if S == "L" else -1, 1, 1); a.hand(S, (0, 0, 0), (1, -.6, -.3), tuple(a.F.T @ v.to(-s * .22, .96, .08) * m_), tuple(a.F.T @ v.to(-s * .55, .1, .80) * m_), (34, 44, 52, 58), 3, (10, 6), w=w)
    a.done(); return scene(cam, sickbay(), [table(), Mine(a, cam, t, chest=True), Obj([m], marks=printed((m, badge_tex())), shadow=False, z=.5)], t, focus=9, post=seen(t, lambda im, cam: glint(im, cam, C + R @ V3(.75, .27, .1), math.exp(-((t - go - .72) / .08) ** 2), .7)))

@shot(10)
def s10(t, c):
    """Two friends on a bench in the snow. One of them has the other one's diploma behind his back."""
    T = dur(10); top = G + 5.0; a = sit("cyr", -2.5, 0, 180, t, 5., 4, (4, 16 * math.sin(t * 2 + .5), -5), 0.); b = sit("demara_civ", 2.6, 0, 180, t, 5., 3, (2, -8 + 46 * ease(t, .32, .55), 4), 1.4); b.done(); a.done(); jo = .14 * math.sin(t * 15)
    far = b.shoulder("R") + V3(-.5, .25 + jo, 1.75); a.hand("R", (0, 0, 0), (.3, .5, -1.2), (.95, -.10, .30), (.1, .1, 1), (16, 20, 24, 30), 9, (10, 4), w=far); a.hand("L", (.3, -.75, .4)); hp = V3(.75, 2.2 + .35 * math.sin(t * 9), 2.5); f = nrm(V3(-.45, 1, .15)); held(b, "L", hp, f, V3(.2, 0, 1)); b.hand("R", (.3, -.75, .4)); a.done(); b.done(); roll = [tube([hp + f * k for k in (-1.5, 0, 2.6)], .42, "sheet", "horn", 14), tube([hp + f * k for k in (.75, 1.15)], .47, "redp", "horn", 14)]
    seat = [box((0, G + 4.3, 0), (13.5, .6, 4.2), "woodl"), box((0, G + 6.6, 2.0), (13.5, 1.1, .5), "woodl"), box((-5.6, G, 0), (.8, 4.4, 3.6), "woodk"), box((5.6, G, 0), (.8, 4.4, 3.6), "woodk")]
    cam = cam_(V3(*path(t, (0, -5.5, 5.6, 19.), (T, 3.8, 4.6, 16.))), V3(.35, 2.6, 0), 45, t, float(path(t, (0, -5.), (T, 4.))[0]), .4, 0.); return scene(cam, Ocean("snow"), [Obj(seat, group="k"), Who("cyr", a, {}, t, group="k"), Who("demara_civ", b, blink(dict(GRIN, look=(.9, .1)), t, .7), t, extra=roll, group="k")], t, focus=900, light=(-.45, .8, .45), post=lambda im, cam: flakes(im, cam, t))

@shot(12)
def s12(t, c):
    """He writes his notes. On the wall his shadow swells into somebody else: round, with tiny round glasses."""
    from inkedkit.ink3d import Scene
    T = dur(12); a = shots1.cyr_back(t, 6.6, .2, 84, .3); a.hand("L", (.06, -.34, .62), (1, -.7, -.4), (-.6, .1, .8), (.1, -1, .2), (20, 24, 28, 32), 4, (20, 10)); a.hand("R", (.02 + .05 * math.sin(t * 17), -.22 + .02 * math.sin(t * 26), .62), (1, -.6, -.3), (-.4, -.35, .9), (.5, .9, 0), (52, 58, 62, 66), 1, (30, 18)); a.done(); up = ease(t, word(56) - start(12) - .35, word(57) - start(12) + .15); s = pose("demara", 0, 0, 0, t, 1, head=(0, 0, 8 * math.sin(t * 3)), sway=1.6); hip(s, "L"); s.hand("R", (.30, .10 + .06 * math.sin(t * 9), .3), (1, -.8, -.2), (.2 * math.sin(t * 9), 1, 0), (0, .1, -1), (6, 9, 13, 18), 14, (4, 2)); s.done(); me = Who("demara", s, {}, t); me.prep({}); g = glasses(s.p, "ink_b", r=.31, w=.03); plain = Who("cyr", a, {}, t); plain.prep({})
    k = lerp(.95, 1.52, up) + .05 * spring(t - 1.5, 3, 4) * (t > 1.5); mid = 7.4; flat = lambda V: np.c_[np.full(len(V), 17.75), (V[:, 1] - G) * k + G - 1.5 * up, mid - V[:, 0] * k]; own = lambda V: np.c_[np.full(len(V), 17.75), (V[:, 1] - G) * 1.16 + G, 4.9 + (V[:, 2] - 1.5) * 1.16]
    def mask(cam, ms, f, blur):
        sc = Scene(cam, 1); [sc.add(Mesh(f(m.V), m.T, m.mat, "s")) for m in ms]; return cv2.GaussianBlur((sc.ib >= 0).astype(np.float32), (0, 0), blur)
    def disc(V): q = V.mean(0); th = np.linspace(0, 2 * np.pi, 33)[:-1]; r = .84 * np.linalg.norm(V - q, axis=1).mean(); return Mesh(np.vstack([[q], q + np.c_[r * np.cos(th), r * np.sin(th), 0 * th]]), np.array([[0, i + 1, (i + 1) % 32 + 1] for i in range(32)]), np.full(32, ID["sheet"]), "s", two_sided=True)
    def pre(im, cam):
        A = mask(cam, plain.ms, own, 5) * .5 * (1 - up)
        if up > .01: B = mask(cam, me.ms, flat, 4) * (1 - mask(cam, [disc(g[0].V), disc(g[2].V)], flat, 1.5)); B = np.maximum(B, mask(cam, g, flat, 1.5)); A = np.maximum(A, B * .66 * min(1, up * 2))
        return im * (1 - A[..., None]) + im * np.array((.52, .36, .34), np.float32) * A[..., None]
    cam = cam_(V3(*path(t, (0, -9.5, 1.0, -7.5), (T * .5, -9.5, 3.0, -4.6), (T, -8.2, 4.2, -2.8))), V3(*path(t, (0, 9, 2.4, 1.0), (T * .5, 11, 4.0, 3.2), (T, 13, 4.6, 4.2))), 46, t, float(path(t, (0, -4.), (T, 4.))[0]), .4, 0.); S_ = scene(cam, clinic(), [Who("cyr", a, {}, t, extra=[box(a.p.P["wrist.L"] + V3(1.0, .3, .6), (4.2, .2, 3.2), "woodk", euler(0, 0, 22))], shadow=False)], t, focus=22, blur=.5); S_["pre"] = pre; return S_

@shot(13)
def s13(t, c):
    """From the end of the long table: one head after another turns to us."""
    T = dur(13); it = [Obj([box((0, G + 6.3, 6.), (4.6, .9, 26), "woodl"), box((0, G, 6.), (2, 6.3, 16), "woodk")])]
    for i, (n, s, z) in enumerate((("tar2", 1, 1.2), ("aide", -1, 2.6), ("tar1", 1, 7.2), ("tar3", -1, 8.6), ("captain", 0, 14.5))):
        u = ease(t, .12 + .30 * i, .34 + .30 * i); y0 = -s * 90 if s else 180; b = sit(n, s * 4.3, z, y0 - s * 30 * u, t, 5.4, 2 + 6 * u, (4 - 8 * u, -s * (-12 + 52 * u) + (0 if s else 30 * (1 - u)), 4 * s * u), i); [b.hand(q, (.10, -.40, .66), (1, -.2, -.4), (-.5, -.1, 1), (.1, 1, .2), (12, 16, 20, 26), 6, (10, 4)) for q in "LR"]; b.done(); it += [Who(n, b, blink(mix(dict(lid=.35, look=(0, -.4)), dict(lid=.05, brow=.10, open=.12, pop=(.25, .25), look=(-s * .35, .05)), u), t, .55 + .3 * i, 1.9 + .07 * i), t), Obj(stool(s * 4.3, z, 5.4))]
    for x, z, col in ((1.2, -1.2, "redp"), (-1.1, 4.8, "blues"), (1.2, 9.5, "redp")): it.append(Obj(mug((x, G + 7.2, z), 0, .8, col)))
    cam = cam_(V3(*path(t, (0, .8, 7.6, -11.), (T, -.3, 6.8, -8.6))), V3(*path(t, (0, 2.6, 4.6, 6), (.6, -2.4, 4.8, 6), (1.15, 1.8, 4.4, 9), (T, -.1, 4.6, 12))), 54, t, float(path(t, (0, 6.), (T * .5, -4.), (T, 4.))[0]), .5); v = View(cam); me = body(cam, t, lean=12)
    for S, s in (("L", -1), ("R", 1)): v.hand(me, S, (s * 1.35, -3.25 + .1 * math.sin(t * 8 + s), 5.6), (-s * .30, .35, .9), (0, 1, -.35), curl=(10 + 14 * max(0, math.sin(t * 16)), 14 + 14 * max(0, math.sin(t * 16 - 1)), 18, 24), spread=9, thumb=(10, 4))
    me.done(); return scene(cam, wardroom(), it + [Mine(me, cam, t)], t, focus=17, post=seen(t))
