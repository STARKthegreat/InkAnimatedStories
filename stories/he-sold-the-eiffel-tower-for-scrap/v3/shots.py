"""The shots. Times inside a shot are seconds since its cut. cap(i, n) is when caption i starts, in shot n."""
import copy
from inkedkit import *
from inkedkit import faces, mh
from story import cap
from cast import *
from sets import *
from things import *

DAYL, NIGHT_, ROOM_ = (-.7, .85, .5), (.4, .9, .35), (.15, .9, .5)     # where the light comes from
SHD = dict(blur=4, dark=.42); NIGHT_G = (.60, .62, .92); EVE_G = (1., .92, .92); ROOM_G = (1., .95, .88); DARK_G = (.80, .72, .86)
def bump(t, a, w=.06): return math.exp(-((t - a) / w) ** 2)
def hit(t, a, up=.05, down=.35): return 0. if t < a - up else (t - a + up) / up if t < a else math.exp(-(t - a) / down)
def breathe(t, s=0., a=1.): return .06 * a * math.sin(t * 2.3 + s), .05 * a * math.sin(t * 2.3 + s)
def rest(a, S, sw=0., out=.20, curl=26): return a.hand(S, (out, -.88, .10 + sw), curl=curl)
def dn(a, *v): """A direction given in the room, as the Act wants it for a left hand."""; return a.F.T @ nrm(V3(*v))
def lv(a, S, *v): """A direction given in the room, as the Act wants it for hand S."""; return (a.F.T @ nrm(V3(*v))) * [1 if S == "L" else -1, 1, 1]
def tips(p, S):
    """Where the thumb and the first finger end."""
    f = lambda k: p.P[k + S] + p.Rg[k + S] @ (p.b.tail[k + S] - p.b.head[k + S]); return f("finger1-3."), f("finger2-3.")
def pinch(a, S, at, f, n, pole=(.7, -.6, -.4), curl=(30, 44, 56, 64), thumb=(22, 20), spread=2, u=.5, n_it=4):
    """Hold something between thumb and first finger, at a point in the room. f: where the fingers go, n: the back of the hand, both in the room's directions."""
    at = np.asarray(at, float); w = at - nrm(V3(*f)) * 1.7; ff, nn = lv(a, S, *f), lv(a, S, *n)
    for _ in range(n_it): a.hand(S, None, pole, ff, nn, curl, spread, thumb, w=w); a.p.solve(); A, B = tips(a.p, S); w = w + (at - (A * (1 - u) + B * u)) * .9
    a.hand(S, None, pole, ff, nn, curl, spread, thumb, w=w); return a
def wpt(a, S, at, pole=(.6, -.4, -.6), f=(0, -1, .3), n=(1, 0, .2), curl=30, spread=3, thumb=(16, 8)): """A hand by where the wrist goes and which way it points, all in the room."""; return a.hand(S, None, pole, lv(a, S, *f), lv(a, S, *n), curl, spread, thumb, w=np.asarray(at, float))
def chain_(*f):
    def g(im, cam):
        for q in f: im = q(im, cam) if q else im
        return im
    return g
def scene(place, cam, items, t, focus, blur=.8, light=ROOM_, shadow=None, **k): return dict(cam=cam, bg=lambda cam: place.render(cam, focus=focus, blur=blur, t=t), items=together(items), light=light, shadow=shadow or dict(blur=6, dark=.40), **k)
def together(items):
    """Props that share a group are drawn as one, which is several times quicker than sorting them one by one."""
    o, seen = [], {}
    for i in items:
        if not isinstance(i, Obj) or i.group is None or i.tone is not None or i.sdir is not None: o.append(i); continue
        k = (i.group, i.grade, i.lw, i.blur, i.shade, i.shadow, i.z)
        if k not in seen: q = copy.copy(i); q.ms = list(i.ms); q.mk = [i.marks] if i.marks else []; seen[k] = q; o.append(q)
        else: q = seen[k]; q.ms += i.ms; q.mk += [i.marks] if i.marks else []
    for q in seen.values(): (len(q.mk) > 0) and setattr(q, "marks", glyph_marks(*q.mk))
    return o
def O(ms, **k): return Obj(ms if isinstance(ms, (list, tuple)) else [ms], **k)
def birds(cx, cy, z, t, n=5, seed=0, k=1., col="#4a3b52"):
    """A few gulls, drawn as pen ticks."""
    r = np.random.default_rng(seed); B = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 6)) for _ in range(n)]
    def f(im, cam):
        cv = np.ascontiguousarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
        for x, y, s in B:
            q = cam.proj(np.array([[cx + x * 34 + 9 * t, cy + y * 16 + 1.2 * math.sin(t * 2 + s), z]]))[0]
            if q[2] < 1: continue
            w = cam.f / q[2] * 3.2 * k; u = .35 * math.sin(t * 11 + s); P = np.array([(-1, -.25 - u), (-.45, -.42 - u * .4), (0, 0), (.45, -.42 - u * .4), (1, -.25 - u)]) * w + q[:2]; cv2.polylines(cv, [np.round(catmull(P, 6) * 8).astype(np.int32)], False, tuple(int(v) for v in bgr(col)), max(1, int(w * .13)), cv2.LINE_AA, 3)
        return cv.astype(np.float32) / 255
    return f

# ---------------------------------------------------------------- 1 "A man signs / a cheque."
@shot(1)
def s1(t, c):
    br, dr = breathe(t); T = dur(1); u = float(np.clip((t - .10) / (T - .45), 0, 1)); R = rot(Y, 192) @ FLAT; o = V3(.2, -.98, 1.2); st = scrawl(.80); drawn, p = along(st, ease(u) * .5 + u * .5); base = o + R @ V3(-1.2, -1.72, .06)
    nib = base + R @ V3(p[0], p[1], 0); lean = nrm(V3(-.72, 1., -.10) + .05 * V3(math.sin(t * 13), 0, math.cos(t * 11)))
    a = Act(actor("dealer"), 1.3, -6.3, -3, -2.9); a.torso(br, .2 + dr, 1.0, (6, 0, 0), (13, 4, 3), (5 - 7 * ease(t, .7, 1.2), 6, 5)); pinch(a, "R", nib + lean * 1.7, (.42, -.72, .60), (-.55, .60, .45), (1, -.5, -.2), (34, 40, 58, 66), (24, 26)); wpt(a, "L", V3(6.0, -.35, -1.1), (1, -.5, -.3), (-.50, -.12, .82), (.05, 1, .10), 12, 6)
    s = t / T; cam = Cam((2.2 - 1.2 * s, 6.4 - .5 * s, 9.6 - 1.4 * s), (.1, 1.7 - .3 * s, -3.4), 58, roll=-3 + 1.4 * s); g = dict(group="d")
    it = [Who("dealer", a, dict(lid=.34, look=(.10, -.65), brow=.055, smile=.75, open=.10 + .05 * math.sin(t * 5), teeth=.5, squint=(.2, .2)), t, grade=ROOM_G, **g), O(table(-1.5, -1.05, 34, 13), **g), O(sheet(cheque_tex(), o, R, 8.6), marks=ink_on(drawn, base, R, .03, .085), **g), O(pen_mesh(nib + [0, .02, 0], lean, 1.05), **g), O(bundle(V3(-5.2, -.70, -1.4), rot(Y, 24) @ FLAT, .8), **g)]
    return scene(salon(), cam, it, t, 13, .9)

# ---------------------------------------------------------------- 2 "Paris, 1925."
@shot(2)
def s2(t, c):
    s = t / dur(2); k = ease(s, 0, 1) * .6 + s * .4; tw = Tower((-6, -430), 1., 24); cam = Cam((26 - 10 * k, 2 + 5 * k, 52 - 26 * k), (2 - 4 * k, 104 + 6 * k, -430), 54, roll=1.2 - 1.2 * k)
    return scene(paris("evening"), cam, [tw.obj()], t, 420, .5, DAYL, post=birds(-60, 168, -330, t, 6, 4))

def reach(look, S, at, frm, dist=6.6, up=3.6, lean=12, turn=0., **k):
    """Someone just out of the picture, reaching in: the shoulder stands `dist` from `at`, on the side frm points to. Returns an Act to pose the hand with."""
    at, frm = np.asarray(at, float), nrm(np.asarray(frm, float) * [1, 0, 1]); yaw = math.degrees(math.atan2(-frm[0], -frm[2])) + turn; a = Act(actor(look), 0, 0, yaw); a.torso(0, 0, 0, (0, 0, 0), (lean, 0, 0), (0, 0, 0)); d = at + frm * dist + V3(0, up, 0) - a.shoulder(S)
    a = Act(actor(look), d[0], d[2], yaw, d[1]); a.torso(0, 0, 0, (0, 0, 0), (lean, 0, 0), (0, 0, 0)); o = "R" if S == "L" else "L"; wpt(a, o, a.shoulder(o) + frm * 5.2 - V3(0, 1.5, 0), (0, -1, .1), tuple(frm), (0, 1, .1)); return away(a, frm)
def away(a, frm):
    """Legs swung back out of the picture, so nobody seen from above seems to stand on the table."""
    a.p.solve()
    for S in "LR": a.p.leg(S, a.p.P["upperleg01." + S] + nrm(frm) * 9 + V3(0, 1.5, 0), V3(0, 1, 0), a.F @ euler(60, 0, 0))
    return a
def top_scene(kind, cam, items, t, focus=19., blur=.7, sh=None, tint=None, **k): return dict(cam=cam, bg=lambda cam: desk(kind, **(tint or {})).render(cam, focus=focus, blur=blur, t=t), items=together(items), light=(-.45, 1., .35), shadow=sh or dict(blur=5, dark=.45, plane=on_table), **k)
def on_table(V, L): V = np.maximum(V, [-1e9, .02, -1e9]); return V - L * ((V[:, 1] - .02) / L[1])[:, None]
def lie(ang=0.): """Flat on a table, turned by ang."""; return rot(Y, ang) @ FLAT
def drop(t, a, h=7., f=.16, bounce=.35): """Height of something falling onto a table so that it lands at a."""; return h * (max(0., (a - t) / f)) ** 1.0 if t < a else bounce * max(0, math.sin((t - a) * 16)) * math.exp(-(t - a) * 9)

# ---------------------------------------------------------------- 3 "He thinks / he owns"
@shot(3)
def s3(t, c):
    br, dr = breathe(t * 1.6); a = Act(actor("dealer"), -1.2, 0, 16); u = ease(t, 0, .5); a.torso(br, dr, 0, (-3, 0, 0), (-7 - 4 * u, 4, 0), (-6 - 6 * u, 4, -4)); sh = a.shoulder
    for S, s in (("L", 1), ("R", -1)): a.fist(S, (-.12, -.34, .40), (1, -.35, -.25), (-.62, .55, .55), (.30, .35, .85))
    a.stand(.2, .1); s = t / dur(3); cam = Cam((3.0, 3.6, 17.5 - 2.0 * s), (1.6, 6.4, 0), 60, roll=2.0)
    return scene(paris("evening"), cam, [Tower((58, -430), .92, 28).obj(blur=1.2), Who("dealer", a, dict(lid=.42, look=(.45, .55), brow=.07, smile=.95, open=.06 + .10 * say(start(3) + t), teeth=.35, squint=(.25, .25)), t, grade=EVE_G)], t, 20, .75, DAYL, SHD)

# ---------------------------------------------------------------- 4 "the Eiffel Tower."
@shot(4)
def s4(t, c):
    u = pop(t, .05, .38); b = abs(math.sin(t * 9)); a = Act(actor("dealer"), -2, -84, 184); a.torso(0, .3 - .3 * b + .6 * (1 - u), 0, (0, 0, 0), (-10 * u, 0, 0), (-24 * u, 0, 0))
    for S in "LR": a.hand(S, lerp((.4, -.7, .3), (.80, .52, .16), u), (1, -.3, -.3), lerp((.4, -.7, .4), (.75, .65, .1), u), (.2, .3, -1), 10, 10, (4, 4))
    a.stand(.5, .2); s = t / dur(4); cam = Cam((4 + 2 * s, -4.6, 9 - 4 * s), (2, 84 + 14 * s, -430), 66, roll=-1.5)
    return scene(paris("evening"), cam, [Tower((0, -330), 1., 45).obj(), Who("dealer", a, {}, t, grade=EVE_G, shod=True, lw=.9)], t, 160, .45, DAYL, SHD, post=birds(70, 120, -240, t, 5, 9))

# ---------------------------------------------------------------- 5 "He does not."
@shot(5)
def s5(t, c):
    u = ease(t, .22, .40); v = ease(t, .55, .95); br, dr = breathe(t); a = Act(actor("dealer"), 0, 0, -5); a.torso(br, dr, 0, (0, 0, 0), (-4 + 7 * u, 0, 0), (-8 + 12 * u - 4 * v, -4 + 6 * v, 3 - 6 * u)); a.stand(); rest(a, "L"); rest(a, "R")
    a.done(); h = a.p.P["head"] + [0, .9, 0]; s = t / dur(5); cam = Cam(h + V3(.6, -.7 - .2 * s, 10.6 - 2.0 * s), h + V3(0, -.75, 0), 46, roll=-1 + 4 * s)
    e = dict(lid=lerp(.42, .06, u), look=(lerp(.2, 0, u), lerp(.3, -.05, u)), brow=lerp(.06, .10, u), knit=-.75 * v, smile=lerp(.9, -.65, u), open=lerp(.16, .03, u) + .10 * hit(t, .40, .05, .12), teeth=.5 * (1 - u), pop=(.6 * u, .6 * u), sweat=.9 * v, squint=(.2 * (1 - u),) * 2)
    return scene(salon(), cam, [Who("dealer", a, e, t, grade=ROOM_G)], t, 11, 1.25)

# ---------------------------------------------------------------- 6 "The seller / calls himself / Count Victor Lustig."  A card where a face should be
@shot(6)
def s6(t, c):
    br, dr = breathe(t); u = ease(t, .62, 1.12); up = ease(t, 0, .4) - ease(t, .8, 1.3); a = Act(actor("lustig"), 0, 0, 8 - 6 * u); a.torso(br, dr, 0, (0, 0, 0), (4 - 4 * u, 0, 0), (41 - 12 * u, -6, 5 * up)); a.done(); H_ = a.p.P["head"]; brim = a.p.at("head", (-1.35, 1.55, 1.75))
    at = lerp(V3(4.4, -1.5, 5.0), H_ + V3(1.55, -.75, 4.4), u) + V3(0, .05 * math.sin(t * 3), 0); pinch(a, "L", at, lerp((-.3, .55, .8), (-.42, .88, .22), u), lerp((.6, .5, -.4), (.55, .05, -.84), u), (1, -.9, -.2), (26, 38, 54, 62), (14, 16))
    pinch(a, "R", lerp(a.shoulder("R") + V3(-1.4, -4.6, 2.2), brim, up), lerp((.1, -.9, .4), (.55, .72, -.40), up), lerp((-.9, 0, .3), (-.70, .35, .62), up), (1, -.5, 0), (16, 22, 30, 38), (14, 12)); a.stand(.1)
    R = lerp(rot(Y, 50) @ rot(X, 20), rot(Y, 3 + 2 * math.sin(t * 1.7)) @ rot(X, -5), u); R = np.linalg.svd(R); R = R[0] @ R[2]; w = 4.6; cc = at + R @ V3(-w / 2 + .5, .55, .22); s = ease(t, 0, 2.9) * .5 + t / 2.9 * .5; cam = Cam(H_ + V3(-.6 + .6 * s, -1.4 + .6 * s, 19 - 4.4 * s), H_ + V3(-.2, -1.6 + 1.0 * s, 1), 46, roll=1.5 - 1.5 * s)
    return scene(salon_night(), cam, [Who("lustig", a, dict(lid=1.1, open=0), t, group="l", grade=(.97, .93, .95)), O(slab(card_tex(), cc, R, w, None, .07), group="l")], t, 16, 1.0)

# ---------------------------------------------------------------- 7 "A fake count. / A con man / with forty-seven names."
@functools.lru_cache(None)
def alias_tex(k, back=False):
    f = Leaf(500, 760, ("teal", "wine", "camel")[k % 3] if back else "paper_l")
    if back: f.rect((34, 34, 466, 726), None, "brass", 8); f.oval((150, 280, 350, 480), "brass"); return f.done()
    f.rect((22, 22, 478, 738), None, "brass", 7); f.text((250, 130), "ALIAS", 92, "wine", SERIFB, sp=8); f.line([(120, 200), (380, 200)], "brass", 5); f.text((250, 330), "Nº", 120, "inkk", ITAL); f.text((250, 540), str(k), 270, "inkk", SERIFB); return f.done()
@functools.lru_cache(None)
def faux_tex(): f = Leaf(900, 360, "stamp"); f.rect((26, 26, 874, 334), "paper_l", "stamp", 8); f.text((450, 184), "FAUX", 270, "stamp", SLAB, sp=18); return f.done()
@shot(7)
def s7(t, c):
    a0, a1 = 1.17, 1.86; st = .60; v = ease(t, a0 - .10, a0 + .22); go = ease(t, a1 - .55, 3.05); k = int(round(lerp(1, 47, go))); it = []; cen = V3(.4, .06, 3.2)
    if v < 1: q = V3(-9 * v ** 1.5, 0, -1 * v); it += [O(slab(card_tex(), V3(0, .08, -.5) + q, lie(4 - 20 * v), 7.4, None, .08), z=22)]
    if st - .16 < t < a0 + .15: h = drop(t, st, 6, .15, 0); it += [O(stamp_mark(V3(.4, .18 + h, -.3) + q, lie(16 - 20 * v), 4.6), z=20, shadow=h > .1)]
    if v > 0:
        n = k; w0 = 66 * ease(t, a0 + .15, 3.0); D = []
        for i in range(n):
            u = i / max(1, n - 1) if n > 1 else 1.; g = lerp(-w0, w0 * .22, u) if n > 1 else 0; r = 5.4; R = rot(Y, -g) @ FLAT; D.append(slab(alias_tex(i + 1) if i > n - 2 else alias_tex(i % 3, True), cen + V3(9 * (1 - v), .04 + i * .012, 0) + V3(math.sin(math.radians(g)) * r, 0, -math.cos(math.radians(g)) * r), R, 3.9, None, .012))
        g = w0 * .22; tip = cen + V3(math.sin(math.radians(g)) * 7.0, .9, -math.cos(math.radians(g)) * 7.0) + V3(1.0, 0, .3); a = reach("lustig", "R", tip, (1, 0, .62), 6.8, 4.4); wpt(a, "R", tip + V3(1.9 + 5 * (1 - v), .25, 1.1), (1, .3, .5), (-.86, -.14, -.42), (-.18, .96, -.15), (14, 16, 20, 24), 5); it += [O(q, z=26 - .06 * i) for i, q in enumerate(D)] + [Who("lustig", a, {}, t, z=15, wear=False)]
    j = jitter(t, (st,), .22); s = t / dur(7); cam = Cam(V3(.3, 18.6 - 1.6 * s, 7.8) + j, V3(.1, 0, .7) + j, 47, roll=-2 + 3 * s); return top_scene("wood", cam, it, t)
def stamp_mark(c, R, w):
    """The word itself in red, with nothing round it but its frame."""
    m = slab(faux_tex(), c, R, w, None, .02, "stamp"); return m

# ---------------------------------------------------------------- 8 "That spring, / a newspaper."
@shot(8)
def s8(t, c):
    th = 14.36 - start(8); r = np.random.default_rng(5); h = drop(t, th, 12, .20, .25); u = ease(t, th - .20, th); P = []
    for i in range(26):
        x, z, y0, ph, vv = r.uniform(-7, 7), r.uniform(-9, 9), r.uniform(1, 8.5), r.uniform(0, 6), r.uniform(2.6, 4.4); y = max(.06, y0 - vv * t); y == .06 and None; sw = 0 if y <= .06 else 1; push = ease(t, th, th + .4) * (3.2 if math.hypot(x, z) < 6.5 and y < 2 else 0); d = nrm(V3(x, 0, z)); p = V3(x + .5 * sw * math.sin(t * 2.4 + ph), y, z) + d * push; R = rot(Y, ph * 57 + 60 * t * sw) @ rot(X, -90 + 40 * sw * math.sin(t * 5 + ph)); P.append(petal(p, R, .34 + .1 * math.sin(ph)))
    R = rot(Y, -7 + 26 * (1 - u)) @ FLAT; pap = sheet(paper_tex(), V3(-.2, .07 + h, .3), R, 8.6, wave=.10 + .5 * (1 - u), curl=.35 * (1 + hit(t, th, .05, .2)), lift=(lambda q, w: 1.8 * (1 - u) * np.sin(q * 3.1) * 1.))
    it = [O(cup(V3(4.1, 0, -6.2), t), z=30), O(P[:18], z=26, lw=.7)] + ([O(pap, z=22)] if t > th - .22 else []) + [O(P[18:], z=14, lw=.7)]; j = jitter(t, (th,), .28); s = t / dur(8)
    cam = Cam(V3(1.2 - .8 * s, 19.5 - 2.2 * s, 9.5) + j, V3(.1, 0, -.5) + j, 47, roll=-4 + 3 * s); return top_scene("marble", cam, it, t, tint=dict(pool=(-3, -3, 24.), warm="#fff0cf", cool="#7d74a8", low=.45))
def petal(c, R, k): P = np.array([(0, -.9, 0), (.55, -.2, 0), (.50, .55, 0), (.12, .85, 0), (0, .65, 0), (-.12, .85, 0), (-.50, .55, 0), (-.55, -.2, 0)]) * k; V = np.vstack([P, [[0, .1 * k, 0]]]) @ np.asarray(R).T + c; T = [[i, (i + 1) % 8, 8] for i in range(8)]; m = Mesh(V, np.array(T + [q[::-1] for q in T]), np.full(16, ID["petal"]), "ring", contour=False); m.border = False; return m
def cup(c, t=0.): c = np.asarray(c, float); return [lathe([(0, 0), (2.0, .05), (2.35, .28), (2.3, .34), (1.2, .18), (0, .18)], "china", c, n=36), lathe([(.55, .2), (.95, .45), (1.25, 1.0), (1.32, 1.6), (1.24, 1.6), (1.18, 1.30)], "china", c, n=36), lathe([(0, 1.30), (1.19, 1.30)], "coffee", c, n=36), tube(catmull(np.array([c + V3(1.2, 1.4, 0), c + V3(1.9, 1.35, 0), c + V3(1.95, .85, 0), c + V3(1.15, .75, 0)]), 5), .12, "china", "prop", 8)]
colour("petal", "#f3a9ba"); colour("china", "#f3ead9"); colour("coffee", "#4a2a20"); colour("rusty", "#c4551f"); colour("rusty_d", "#8a3418")

# ---------------------------------------------------------------- 9 "The tower rusts."
@shot(9)
def s9(t, c):
    s = t / dur(9); tw = Tower((0, -60), 1., 0, base=-20, detail=1); r = np.random.default_rng(3); q0 = lambda h, i, j: tw.w((hw(h) - i * leg(h) + .1, h, hw(h) - j * leg(h) + .9))
    def rust(cv, cam, W0, ppu):
        tw.marks(cv, cam, W0, ppu); f = liner(cv, cam)
        for n in range(30):
            h = r_[n][0]; i, j = r_[n][1]; p = q0(h, i, j) + [0, 0, .3]; q = cam.proj(p[None])[0]
            if q[2] < 3: continue
            k = cam.f / q[2]; R_ = k * r_[n][2]; P = blob(q[:2], R_, n + 3, 20, .3); P[:, 0] = q[0] + (P[:, 0] - q[0]) * .62; cv.poly(P, C["rusty"]); cv.poly(q[:2] + (P - q[:2]) * [.55, .6] + [0, R_ * .1], C["rusty_d"]); L = k * r_[n][3]; cv.poly(np.array([q[:2] + [-.18 * R_, 0], q[:2] + [.18 * R_, 0], q[:2] + [.03 * R_, L], q[:2] + [-.03 * R_, L]]), C["rusty"])
    r_ = [(r.uniform(18, 52), ((0, 0), (1, 0), (0, 0))[r.integers(3)], r.uniform(.8, 1.7), r.uniform(2, 6)) for _ in range(30)]; F = []
    for i in range(34):
        x, y, z, v, w = r.uniform(24, 44), r.uniform(8, 50), r.uniform(-22, 6), r.uniform(6, 13), r.uniform(100, 400); p = V3(x + 1.2 * math.sin(t * 3 + i), y - v * t - 3 * t * t, z); R = euler(w * t, w * .7 * t + i * 40, i * 30); F.append(sheet(np.full((2, 2), ID["rusty" if i % 3 else "rusty_d"]), p, R, r.uniform(.5, 1.25), n=1, back="rusty_d"))
    cam = Cam((24 + 3 * s, 10 + 7 * s, 34 - 3 * s), (36, 25 + 5 * s, -20), 58, roll=5 - 2 * s); return scene(paris("day"), cam, [Obj(inked(tw.meshes()), at=tw.w((0, 40, 40)), marks=rust, extra=tw.w([(0, 330, 0), (0, 0, 0)]), shadow=False, shade=0., lw=1.), O(F, z=20, lw=.8, shadow=False)], t, 50, .7, DAYL)

def inked(ms):
    """The tower from close by: every bar gets its own ink line."""
    for m in ms:
        if m.name == "lattice": m.contour = True
    return ms

# ---------------------------------------------------------------- 10 "The upkeep / is crippling."
@shot(10)
def s10(t, c):
    th = .66; r = np.random.default_rng(8); ang = -9 + 22 * ease(t, .15, th + .06) + 5 * spring(t - th, 2.0, 2.6); at = V3(0, -7.0, 0); ms, pans = scales(at, ang, 1.0, t); L, R_ = pans; tw = Tower((L[0], L[2]), .0215, 24, base=L[1] - G + .02); C_ = []
    for i in range(44):
        rr = 1.5 * math.sqrt(r.random()); th_ = r.uniform(0, 6.28); lay = int(i / 11); y = .02 + lay * .30 + r.uniform(0, .1); p = R_ + V3(rr * math.cos(th_) * (1 - .15 * lay), y, rr * math.sin(th_) * (1 - .15 * lay)); a = .05 + i * .018; f = 0 if t > a + .22 else 14 * ((a + .22 - t) / .22); t > a and C_.append(coin(p + V3(.2 * f, f, 0), nrm(V3(r.normal(0, .25), 1, r.normal(0, .25))) if f == 0 else nrm(V3(math.sin(t * 20 + i), 1, math.cos(t * 17 + i))), .56))
    s = t / dur(10); j = jitter(t, (th,), .14); cam = Cam(V3(-1.5 + 2 * s, 2.2, 27 - 2.0 * s) + j, V3(0, -2.2, 0) + j, 52, roll=-2 + 3 * s); return scene(salon(), cam, [O(table(0, -7.0, 44, 12), z=40, shadow=False), O(ms, group="s"), Obj(tw.meshes(), at=tw.w((0, 120, 0)), marks=None, shadow=False, lw=.55, group="s", extra=tw.w([(0, 330, 0), (0, 0, 0)])), O([m for q in C_ for m in q] or coin((0, -40, 0)), group="s", lw=.8)], t, 22, .95)

# ---------------------------------------------------------------- 11 "Lustig hires / a forger."
@shot(11)
def s11(t, c):
    u = ease(t, .10, .58); v = ease(t, .72, 1.0); br, dr = breathe(t); a = Act(actor("forger"), .2, -5.6, 6, -2.6); a.torso(br, .2 + dr, .6 + .3 * v, (4, 0, 0), (16 - 3 * v, 0, 2), (12 - 11 * v, -8 + 4 * v, 5)); nib = V3(-1.6 + .5 * (1 - v) * math.sin(t * 7), -.92, -1.2 + .12 * math.sin(t * 15) * (1 - v)); lean = nrm(V3(-.45, 1, -.35)); pinch(a, "R", nib + lean * 1.35, (.40, -.75, .55), (-.6, .55, .5), (1, -.5, -.2), (34, 40, 58, 66), (24, 26))
    tgt = lerp(V3(3.2, -.55, -1.6), V3(2.3, -.45, 1.2), v); wpt(a, "L", tgt, (1, -.4, -.3), (-.45, -.18, .86), (.05, 1, .10), lerp(16, 34, v), 6)
    n = lerp(V3(-4.5, -.93, 9.5), V3(.9, -.93, 2.2), u); b = reach("lustig", "R", n, (-.62, 0, 1), 6.2, 4.4, 14); b.torso(0, 0, 0, (0, 0, 0), (14, 0, 0), (4, 14, 0)); wpt(b, "R", n + V3(-1.3, .38, 1.65), (-.3, .2, 1), (.62, -.14, -.76), (-.05, 1, -.12), (10, 12, 14, 18), 5); rest(b, "L")
    s = t / dur(11); g = dict(group="d"); cam = Cam((-1.0 + 1.6 * s, 5.4 - .5 * s, 13.4 - 1.2 * s), (.6, .7, -3), 58, roll=1.5 - 2 * s); pp = lambda q, w, a_=0: sheet(q, w, lie(a_), 4.6)
    e = dict(lid=lerp(.62, .16, v), look=(lerp(-.2, .1, v), lerp(-.8, -.15, v)), brow=.02 + .07 * v, arch=(.25 * v, .5 * v), knit=.25 * (1 - v), smile=.1 + .85 * v, open=.12 * v, teeth=.5, squint=(.25 * v, .1 * v))
    return scene(workshop(), cam, [Who("forger", a, e, t, grade=(1., .93, .84), **g), O(table(-1.5, -1.05, 34, 13), **g), O(pp(letterhead(0), V3(-1.4, -1.0, -.2), 176), **g), O(pen_mesh(nib, lean, .8), **g), O(lamp_desk((5.6, -1.05, -4.6), 1.1), **g), O(sheet(note_tex(), n, lie(-24), 4.6, wave=.05), **g), Who("lustig", b, {}, t, grade=(.92, .84, .88), **g)], t, 15, .9, pre=glow(V3(5.6, 4.4, -4.4), 9, "#ffb45a", .55))
def glow(p, r, col, amt=.5):
    """Lamplight in the air, behind everyone."""
    def f(im, cam):
        q = cam.proj(np.asarray(p, float)[None])[0]
        if q[2] < 2: return im
        yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; g = np.exp(-(((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (r * cam.f / q[2]) ** 2)) * amt; return np.clip(im + cv2.resize(g, (W, H))[..., None] * np.array(bgr(col), np.float32) / 255, 0, 1)
    return f

# ---------------------------------------------------------------- 12 "Government stationery."
@shot(12)
def s12(t, c):
    r = np.random.default_rng(4); it = []; s = t / dur(12)
    for i, (x, z, a_) in enumerate(((-2.6, -4.6, 14), (3.6, -3.2, -12), (-3.4, 1.6, -9))): it.append(O(sheet(letterhead(0), V3(x, .05 + .02 * i, z), lie(a_), 7.2, wave=.03), z=30 - i))
    u = pop(t, .02, .36); p = lerp(V3(7.5, 2.2, 7.5), V3(-.4, .16, -.9), u); R = lie(lerp(-46, -4, u)); it.append(O(sheet(letterhead(0), p, R, 6.9, curl=1.2 * (1 - u) + .15, wave=.04), group="h", z=20)); g = p + R @ V3(3.1, -2.4, .1); a = reach("forger", "R", g, (1, 0, .30), 5.0, 3.6); pinch(a, "R", g + V3(0, .02, 0), (-.55, -.52, -.62), (-.35, .82, -.42), (1, .2, .4), (24, 32, 40, 46), (16, 18)); it.append(Who("forger", a, {}, t, group="h", grade=(1., .93, .84), hatted=False)); it += [O(pen_mesh(V3(-4.6, .3, 5.4), V3(.9, .06, -.6), 1.1), z=18)]
    cam = Cam((.8 - .6 * s, 18.4 - 1.8 * s, 8.6), (.1, 0, -.2 - .5 * s), 47, roll=3 - 3 * s); return top_scene("wood", cam, it, t, tint=dict(pool=(2, -3, 17.)))

def point(a, S, at, f, n, pole=(.7, -.6, -.4), other=74, n_it=4):
    """One finger out, its tip at a point in the room."""
    at = np.asarray(at, float); w = at - nrm(V3(*f)) * 2.0; ff, nn = lv(a, S, *f), lv(a, S, *n); k = dict(pole=pole, f=ff, n=nn, curl=(4, other, other + 4, other + 8), spread=0, thumb=(44, 34))
    for _ in range(n_it): a.hand(S, None, w=w, **k); a.p.solve(); w = w + (at - tips(a.p, S)[1]) * .9
    a.hand(S, None, w=w, **k); return a

# ---------------------------------------------------------------- 13 "An official seal."
@shot(13)
def s13(t, c):
    th = 22.20 - start(13); d = 3.6 * max(0, (th - t) / .22) ** 1.2 if t < th else 5.2 * ease(t, .74, 1.16); o = V3(.2, .12, .3); j = jitter(t, (th,), .14); L = lie(-9); r = .95; it = [O(sheet(letterhead(2), V3(.4, .04, -4.2), L, 9.4), z=30)]
    squash = 1 + .28 * ease(t, th, th + .10); it.append(O(seal(o, lie(0), r * squash) if t >= th else [lathe([(1.05, 0), (1.10, .16), (.8, .34), (0, .36)], "seal", o, n=30)], z=22)); g = o + V3(0, .18 + d, 0); a = reach("lustig", "R", g + V3(0, 2.6, 0), (1, 0, .45), 4.6, 1.6, 4); a.grip("R", g + V3(0, 2.1, 0), (0, 1, 0), (.35, .15, .93), (1, .1, -.3), world=True)
    it += [O(sealer(g, lie(0), .92), group="h"), Who("lustig", a, {}, t, group="h", wear=False)]; s = t / dur(13); cam = Cam(V3(-2.6 + 1.0 * s, 9.4 - 1.2 * s, 12.6 - 1.6 * s) + j, V3(.4, 1.3 - .5 * s, -.4) + j, 44, roll=-3 + 3 * s)
    return top_scene("blotter", cam, it, t, 15.)

# ---------------------------------------------------------------- 14 "Five scrap dealers / get a letter."  Five hats, five envelopes
FIVE = ("baron", "bull", "dealer", "reed", "gent")
@shot(14)
def s14(t, c):
    th = 24.10 - start(14); P = [(-2.9, -5.4), (2.9, -5.6), (0, -.6), (-3.1, 4.0), (3.2, 3.6)]; it = []
    for i, k in enumerate(FIVE):
        x, z = P[i]; a = .02 + .11 * i; u = pop(t, a, a + .20); tall = 1.0; it.append(O(hat(None, *HATS[k], at=V3(x, .30 + 5 * (1 - u), z), R=rot(Y, (-20, 14, 8, 24, -16)[i]) @ euler(3 * spring(t - a - .18, 4, 7), 0, 0), k=1.18), z=20 - .3 * z, shadow=u > .5))
        b = th - .05 + .07 * i; v = pop(t, b - .16, b + .10); (t > b - .16) and it.append(O(slab(_envt(), lerp(V3(x * 1.2, .14, 15), V3(x + .25, .14 + .01 * i, z + 2.0), v), lie((8, -10, 5, -7, 12)[i] + 30 * (1 - v)), 4.4, None, .10, "env_d"), z=19.9 - .3 * z))
    s = t / dur(14); cam = Cam((0.6 - .8 * s, 19.8 - .8 * s, 10.5), (0, .2, .2), 50, roll=2 - 3 * s); return top_scene("wood", cam, it, t, 20., tint=dict(pool=(0, -1, 20.)))
def _envt():
    from things import _env
    return _env(True)

# ---------------------------------------------------------------- 15 "Strictly confidential."
@shot(15)
def s15(t, c):
    k = keys(t, (0, 0.), (.42, 0.), (.62, 1.), (.95, 1.), (1.22, -1.), (1.75, -1.)); br, dr = breathe(t, 0, 1.6); a = Act(actor("dealer"), -2.3, 0, 172); hun = ease(t, .4, .7); a.torso(br, dr + .3 * hun, 0, (3, 0, 0), (10 + 5 * hun, -4 * k, 0), (12 - 8 * abs(k), -58 * k, 0)); a.stand(); ctr = V3(1.9, 5.4 - .3 * hun, -5.4 + .7 * hun); R = rot(Y, -5) @ rot(X, -14) @ rot(Z, 2 * math.sin(t * 9)); w = 5.6; sh = sheet(letterhead(3), ctr, R, w, bend=.35, curl=.2)
    for S, sx in (("R", 1), ("L", -1)): pinch(a, S, ctr + R @ V3(sx * (w / 2 - .25), -1.2, .35), (-.30 * sx, .62, -.72), (.72 * sx, .10, .68), (1, -.7, -.2), (30, 38, 46, 52), (16, 14))
    s = t / dur(15); cam = Cam((3.0 - .4 * s, 9.8 - .3 * s, 9.2 - .8 * s), (.9, 4.9, -5), 56, roll=2 - 2 * s); return scene(office(), cam, [Who("dealer", a, dict(lid=.12, look=(-.55 * k, 0), brow=.06, knit=-.4, open=.02, smile=-.2, squint=(.1, .1)), t, group="d", grade=ROOM_G), O(sh, group="d")], t, 14, .95)

# ---------------------------------------------------------------- 16 "Hôtel de Crillon."
@shot(16)
def s16(t, c):
    s = t / dur(16); it = []
    for i, (k, x, z) in enumerate((("baron", -7, -30), ("bull", 3.5, -24), ("reed", -1.5, -37), ("gent", 9.5, -34), ("dealer", -13.5, -24))): it.append(Who(k, walk(actor(k), 5.6 * t + i * 1.7, x, z, 180 + (4, -4, 1, -6, 7)[i], cadence=i * .23), {}, t, grade=EVE_G, shod=True, sk=f"w{i}"))
    cam = Cam((-16 + 5 * s, -2.4 + 1.2 * s, 16 - 5 * s), (1, 25 - 1.5 * s, -90), 66, roll=-1.5); return scene(crillon(), cam, it, t, 60, .55, DAYL, SHD, post=birds(30, 70, -80, t, 4, 2, .45))

# ---------------------------------------------------------------- the five round the table
SEAT = dict(baron=(-4.7, -4.4, 14, -3.2), dealer=(.1, -4.0, 0, -2.7), gent=(4.8, -4.4, -14, -3.0), bull=(-2.9, -10.2, 8, .2), reed=(2.9, -10.4, -8, -.6))
TBL = -2.0
def seated(k, t, torso=(0, 0, 0), head=(0, 0, 0), fwd=0., drop=0., yaw=0., hands=True):
    x, z, yw, up = SEAT[k]; br, dr = breathe(t, x); a = Act(actor(k), x, z, yw + yaw, up); a.torso(br, dr + drop, fwd, (0, 0, 0), torso, head)
    if hands and k in ("baron", "dealer", "gent"):
        for S, sx in (("L", 1), ("R", -1)): h = a.shoulder(S); wpt(a, S, V3(h[0] - .5 * sx, TBL + .55, z + 4.4 + .4 * sx * (k == "gent")), (1, -.4, -.3), (-.55 * sx, -.12, .80), (.05, 1, .12), 16, 5)
    elif hands: rest(rest(a, "L"), "R")
    return a
def boardroom(t, who, cam, extra=(), focus=24, blur=.8, dim=None, pre=None, **k):
    """who: list of (name, act, face). dim: name -> colour grade."""
    it = [O(table(1.2, TBL, 34, 11, cloth=None), group="b", shadow=True)] + [Who(n, a, e, t, group="b" if n in ("baron", "dealer", "gent") else "c", grade=(dim or {}).get(n, ROOM_G), sk="b" + n) for n, a, e in who] + list(extra); return scene(k.pop("place", salon()), cam, it, t, focus, blur, pre=pre, **k)
FACE = dict(baron=dict(lid=.55, knit=.3, smile=-.25, look=(.2, 0)), bull=dict(lid=.45, knit=.6, smile=-.3, look=(.1, -.1)), dealer=dict(lid=.10, brow=.07, open=.05, smile=.2, look=(0, .1)), reed=dict(lid=.42, brow=.05, arch=(0, .6), smile=.05, look=(-.2, 0)), gent=dict(lid=.50, arch=(.6, 0), smile=.1, look=(-.3, 0)))
def lustig_back(x, z, yaw, t, nod=0., lift=0., **k): br, dr = breathe(t, 1.); a = Act(actor("lustig"), x, z, yaw, lift); a.torso(br, dr, 0, (0, 0, 0), (2, 0, 0), (2 + nod, 0, 0)); rest(rest(a, "L"), "R"); return a

# ---------------------------------------------------------------- 17 "He claims / a ministry post."
@shot(17)
def s17(t, c):
    u = pop(t, .34, .74); at = lerp(V3(-7.5, -2.0, 9.6), V3(-1.35, 3.0, 9.0), u) + V3(0, .04 * math.sin(t * 4), 0); w = 4.5; R = rot(Y, -8 + 40 * (1 - u)) @ rot(Z, 4 - 26 * (1 - u)); f = 0.; b = reach("lustig", "L", at + V3(-1.0, -1.4, 0), (-1, 0, .55), 5.6, 1.6); pinch(b, "L", at, (.52, .72, -.30), (-.62, .30, .72), (1, -.6, 0), (30, 40, 52, 60), (16, 14))
    v = ease(t, .62, .95); who = [(k, seated(k, t, (4 * v, 0, 0), (2 - 4 * v, 0, 0), .5 * v), dict(FACE[k], lid=lerp(FACE[k]["lid"], .10, v), brow=.08 * v, look=(-.25, .15), open=.06 * v * (k in ("bull", "dealer")), knit=-.1)) for k in FIVE]
    s = t / dur(17); cam = Cam((.6 - .8 * s, 7.0, 21.5 - 1.6 * s), (0, 3.2, 0), 50, roll=1 - 2 * s); return boardroom(t, who, cam, [Who("lustig", b, {}, t, group="h", wear=False, hatted=False), O(slab(ministry_tex(), at + R @ V3(w / 2 - .5, .55, .16), R, w, None, .06), group="h")], 12, .8)

# ---------------------------------------------------------------- 18 "The city / cannot afford it."  An empty purse
colour("purse", "#8a3a2c"); colour("purse_d", "#5c2322"); colour("moth", "#d9c39a")
def purse(at, R):
    """A leather purse held upside down: neck at the bottom with its brass clasp, open."""
    th = np.linspace(0, 2 * np.pi, 40, endpoint=False); V, Q = [], []; prof = [(.35, 5.0), (.75, 4.85), (1.25, 4.2), (1.85, 3.1), (2.1, 2.0), (1.75, .9), (1.5, .3), (1.7, 0), (1.45, .02), (1.2, .5), (1.4, 1.6), (0.1, 3.0)]
    for r, h in prof: k = 1 + .05 * np.sin(th * 7) * (h > .5); V.append(np.c_[np.sin(th) * r * k, np.full(40, h), np.cos(th) * r * .62 * k])
    for j in range(len(prof) - 1): Q += [[j * 40 + i, (j + 1) * 40 + i, (j + 1) * 40 + (i + 1) % 40, j * 40 + (i + 1) % 40][::-1] for i in range(40)]
    A = np.repeat([p[1] for p in prof], 40); T = tris(Q); mat = np.full(len(T), ID["purse"]); inner = np.arange(len(T)) % (len(Q)) >= 7 * 40; m = Mesh(np.vstack(V) @ R.T + at, T, np.where(inner, ID["purse_d"], mat), "prop"); W_ = lambda p: at + R @ np.asarray(p, float)
    return [m, tube([W_((1.72 * math.sin(a), 0, 1.08 * math.cos(a))) for a in np.linspace(0, 2 * np.pi, 41)], .16, "brass", "ring", 8, cap=False)]
@functools.lru_cache(None)
def label_tex(): f = Leaf(700, 420, "paper_l"); f.rect((18, 18, 682, 402), None, "brass_d", 12); f.text((350, 130), "VILLE DE", 100, "inkk", SERIFB, sp=6); f.text((350, 275), "PARIS", 170, "inkk", SERIFB, sp=8); return f.done()
def creases(at, R):
    """Folds in the leather, gathered at the clasp and at the fingers."""
    def f(cv, cam, W0, ppu):
        ln = liner(cv, cam)
        for a, h0, h1 in ((-.95, .5, 1.5), (-.45, .4, 1.1), (.1, .4, 1.3), (.6, .5, 1.0), (1.05, .5, 1.6), (-.6, 4.4, 3.5), (.0, 4.5, 3.8), (.55, 4.4, 3.4)):
            P = [at + R @ V3(math.sin(a) * r, h, math.cos(a) * r * .62 + .04) for h, r in ((h, float(np.interp(h, [.3, .9, 2.0, 3.1, 4.2, 4.85], [1.5, 1.75, 2.1, 1.85, 1.25, .75])) * 1.04) for h in np.linspace(h0, h1, 7))]; ln(np.array(P), W0 * .55, eps=.3)
    return f
def moth(p, t, k=1.):
    def f(im, cam):
        q = cam.proj(np.asarray(p, float)[None])[0]
        if q[2] < 1: return im
        cv = np.ascontiguousarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); s = cam.f / q[2] * k; fl = .35 + .65 * abs(math.sin(t * 24)); rr = rot(Z, 18 * math.sin(t * 5))[:2, :2]; ln = max(2, int(s * .032))
        for sd in (-1, 1):
            for P in ([(0, .10), (.35, .62), (.95, .70), (1.0, .30), (.45, -.02)], [(0, 0), (.45, -.02), (.72, -.35), (.45, -.70), (.08, -.35)]):
                A = catmull((np.array(P) * [sd * fl, 1]) @ rr.T * s * [1, -1] + q[:2], 5, closed=True); A = np.round(A * 8).astype(np.int32); cv2.fillPoly(cv, [A], tuple(int(v) for v in bgr("#f3e6f2")), cv2.LINE_AA, 3); cv2.polylines(cv, [A], True, (20, 14, 22), ln, cv2.LINE_AA, 3)
        A = np.array([(0, .32), (.10, .1), (.07, -.45), (-.07, -.45), (-.10, .1)]) @ rr.T * s * [1, -1] + q[:2]; cv2.fillPoly(cv, [np.round(A * 8).astype(np.int32)], (38, 40, 74), cv2.LINE_AA, 3); return cv.astype(np.float32) / 255
    return f
@shot(18)
def s18(t, c):
    sk = .5 * math.sin(t * 26) * (ease(t, .1, .2) - ease(t, .75, 1.0)); at = V3(.2 + sk * .3, 2.6 + abs(sk) * .8, 0); R = rot(Z, 7 * sk) * .72; g = at + R @ V3(0, 4.4, 0); a = Act(actor("gent"), 5.4, -2.6, -46); a.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (0, 0, 0)); pinch(a, "R", g, (-.45, -.85, .25), (-.35, .45, .82), (1, .2, -.3), (26, 32, 38, 44), (18, 18)); a.stand()
    tc = .34; it = [O(purse(at, R) + [slab(label_tex(), at + R @ V3(0, 2.25, 1.42), R @ rot(X, -4), 1.75, None, .06)], marks=creases(at, R), group="p"), Who("gent", a, dict(lid=.5, knit=-.6, smile=-.7, look=(.5, -.5)), t, group="p", grade=EVE_G, shod=True)]
    if t > tc: u = t - tc; y = at[1] - .5 - 2 * u - 16 * u * u; y = max(y, GROUND + .6 + abs(math.sin(u * 7)) * 1.2 * math.exp(-u * 3)); it.append(O(coin(V3(.2, y, .4), nrm(V3(math.sin(u * 14), .5, math.cos(u * 14))), .62)))
    m = V3(.1 + 1.6 * math.sin((t - .55) * 3.1), .4 + 0, 1.4) if t > .5 else None; k = t - .5; mp = V3(.2 - 2.6 * k + .5 * math.sin(k * 11), .6 - 1.2 * math.sin(min(k, .5) * 3.14) + 5.2 * max(0, k - .15), 1.6 + 1.2 * k)
    s = t / dur(18); cam = Cam((-1.0 + .8 * s, 3.2, 17 - 1.5 * s), (1.2, 2.7, 0), 52, roll=-2 + 2 * s); return scene(paris("evening"), cam, [Tower((-34, -430), .9, 24).obj(blur=1.6)] + it, t, 20, .9, DAYL, SHD, post=moth(mp, t, 1.15) if t > .5 else None)

# ---------------------------------------------------------------- 19 "Seven thousand tonnes."
@shot(19)
def s19(t, c):
    s = t / dur(19); k = ease(s) * .5 + s * .5; tw = Tower((0, -420), 2.6, 38); a = Act(actor("dealer"), 3.4, -58, 196); a.torso(0, 0, 0, (0, 0, 0), (-8, 0, 0), (-34, 0, 4)); a.stand(.2, .1); wpt(a, "L", a.p.P["head"] + V3(-1.7, .9, -.6) if hasattr(a.p, "P") else a.shoulder("L") + V3(-.4, 3.4, -1.2), (1, .2, -.3), (.6, .75, -.3), (-.5, .2, .8), 12, 5); rest(a, "R")
    cam = Cam((-12 + 5 * k, -6.2, 6 - 9 * k), lerp((20, 70, -420), (-10, 300, -420), k), lerp(60, 78, k), roll=3 - 5 * k); return scene(paris("day"), cam, [tw.obj(), Who("dealer", a, {}, t, shod=True)], t, 200, .4, DAYL, SHD, post=birds(-60, 330, -300, t, 5, 6, 1.4))

# ---------------------------------------------------------------- 20 "Sold for scrap."
def wreck(tw, t, seed=2):
    """The tower's own bars, let go: each one falls, turns and lands on the heap. t < 0: it still stands."""
    r = np.random.default_rng(seed); o = []; top = 300 * tw.k; base = tw.at[1]
    for m in tw.meshes():
        m = copy.copy(m); n = 8 if m.name == "lattice" else len(m.V) // (16 if m.V[:, 1].max() < base + 6 * tw.k else 1); B = m.V.reshape(-1, n, 3).copy(); N = len(B); cen = B.mean(1); h = cen[:, 1] - base; t0 = .05 + .30 * (1 - h / top) * .4 + r.uniform(0, .10, N); u = np.clip(t - t0, 0, None); rad = 15 * tw.k * 10 * np.sqrt(r.random(N)); an = r.uniform(0, 2 * np.pi, N); land = np.c_[tw.at[0] + np.cos(an) * rad * 1.15, base + (1 - rad / (150 * tw.k)) ** 1.0 * r.uniform(.0, 60, N) * tw.k + .3 * tw.k * 5, tw.at[2] + np.sin(an) * rad * .9]
        f = np.sqrt(np.clip(cen[:, 1] - land[:, 1], .01, None) / 26.); q = np.clip(u / f, 0, 1); P = cen.copy(); P[:, 1] = cen[:, 1] - np.clip(cen[:, 1] - land[:, 1], 0, None) * q ** 2; P[:, [0, 2]] += (land - cen)[:, [0, 2]] * (q ** 1.3)[:, None]; ax = nrm(r.normal(0, 1, (N, 3))); w = np.radians(r.uniform(60, 260, N)) * q
        if n > 8 and m.name != "lattice": ax[:] = nrm(V3(.4, .1, 1)); w = np.radians(24) * q; P[:, 0] -= 0
        D = B - cen[:, None]; c_, s_ = np.cos(w)[:, None, None], np.sin(w)[:, None, None]; K = ax[:, None]; D = D * c_ + np.cross(np.broadcast_to(K, D.shape), D) * s_ + K * (D * K).sum(-1, keepdims=True) * (1 - c_); m.V = (P[:, None] + D).reshape(-1, 3); o.append(m)
    return o
@shot(20)
def s20(t, c):
    th = .16; tw = Tower((0, -2), .047, 30, base=6.3); ms = wreck(tw, t - th) if t > th else tw.meshes(); j = jitter(t, (.62, .78), .16); s = t / dur(20); r = np.random.default_rng(1)
    def puff(im, cam):
        u = t - .55
        if u < 0: return im
        m = np.zeros((H, W), np.float32)
        for i in range(26): a = r_[i]; p = V3((a[0]) * (2 + 9 * u), tw.at[1] + .3 + a[1] * (1 + 3.4 * u), -2 + a[2] * (2 + 7 * u)); q = cam.proj(p[None])[0]; cv2.circle(m, (int(q[0]), int(q[1])), int(cam.f / q[2] * (.7 + 1.5 * u) * a[3]), float(.55 * math.exp(-u * 2.2)), -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 16)[..., None]; return im * (1 - m) + np.array(bgr("#d9a878"), np.float32) / 255 * m
    r_ = [(r.uniform(-1, 1), r.uniform(0, 1), r.uniform(-1, 1), r.uniform(.6, 1.2)) for _ in range(26)]
    cam = Cam(V3(2.0 - 2.5 * s, 7.5 - 1.5 * s, 21) + j, V3(0, 4.6 - 2.2 * ease(t, .3, .9), -2) + j, 50, roll=-2 + 3 * s); solid = [m for m in ms if m.name != "lattice"]; g = dict(group="t", shadow=t < th or t > .8)
    return scene(office(), cam, [O(table(-2, -2.05, 44, 12), z=40, shadow=False), Obj(ms, at=V3(0, 0, -2), shadow=False, lw=.7, shade=0., extra=tw.w([(0, 330, 0), (0, 0, 0)]))], t, 22, .95, post=puff)

# ---------------------------------------------------------------- 21 "Tell no one."
@shot(21)
def s21(t, c):
    u = pop(t, .06, .40); br, dr = breathe(t); a = Act(actor("lustig"), 0, 0, 10); a.torso(br, dr, 0, (0, 0, 0), (4, 0, 0), (31 + 2 * u, -5, -3)); a.p.solve(); lips = a.p.at("head", (.02, -.62, 1.62)); sh = a.shoulder("R"); point(a, "R", lerp(sh + V3(-1.5, -3.6, 4.4), lips + V3(-.02, .62, .42), u), lerp((.1, .5, .9), (.16, .98, .10), u), (-.80, .15, .58), (1, -.8, -.1)); rest(a, "L"); a.stand(); s = t / dur(21); H_ = a.p.P["head"]
    cam = Cam(H_ + V3(.8 - .5 * s, 3.1, 11.0 - 1.4 * s), H_ + V3(-.05, -.75, .6), 44, roll=-3 + 2 * s)
    return scene(salon_night(), cam, [Who("lustig", a, dict(lid=1.1, smile=.12, open=0), t, grade=(.90, .84, .90), shade=1.25, group="l")], t, 12, 1.3, post=None)

# ---------------------------------------------------------------- 22 "He watches them."
@shot(22)
def s22(t, c):
    who = [(k, seated(k, t, (2, 0, 0), {"baron": (0, 14, 0), "gent": (0, -16, 0), "bull": (4, -10, 0), "reed": (3, 8, 0)}.get(k, (0, 0, 0)) if t < 9 else (0, 0, 0)), dict(FACE[k], look=(({"baron": .6, "gent": -.6, "bull": -.4, "reed": .4}.get(k, .1)) * (1 - ease(t, .5, .8)), 0))) for k in FIVE]; s = t / dur(22); L = lustig_back(-2.7 - .2 * s, 9.5, 178 - 14 * s, t, 0, -5.0); cam = Cam((1.6 + 1.0 * s, 8.6, 24.5 - 1.0 * s), (.2, 4.0, -3), 50, roll=.8)
    return boardroom(t, who, cam, [Who("lustig", L, {}, t, grade=(.60, .55, .70), wear=False, z=8)], 26, .7)

# ---------------------------------------------------------------- 23 "One man / leans closer."
@shot(23)
def s23(t, c):
    u = ease(t, .50, 1.05); who = [(k, seated(k, t, (-3 * u, 0, 0), {"baron": (-3 * u, 14 * u, 0), "gent": (-3 * u, -16 * u, 0)}.get(k, (0, 0, 0))), dict(FACE[k], look=({"baron": .7, "gent": -.7, "bull": -.2, "reed": .5}.get(k, 0) * u, -.1), lid=.5)) for k in FIVE if k != "dealer"]
    a = seated("dealer", t, (3 + 21 * u, 0, 0), (2 - 24 * u, 3 * u, 5 * u), 1.9 * u, .25 * u); s = t / dur(23); H_ = V3(0, 5.2, -2); cam = Cam((-.9 + .7 * s, 6.6 - .6 * u, 19 - 1.5 * s - 1.7 * u), (.1, 4.4 - .5 * u, -2.5), 46, roll=-1 + 2 * s)
    return boardroom(t, who + [("dealer", a, dict(lid=lerp(.22, .06, u), brow=.05 + .05 * u, look=(0, .15), smile=.35 * u, open=.05 + .06 * u, teeth=.3, sweat=.4 * u))], cam, [], 20 - 3 * u, .8, dim={k: tuple(np.array(ROOM_G) * lerp(1, .80, u)) for k in FIVE if k != "dealer"})

# ---------------------------------------------------------------- 24 "New money."
colour("tag", "#f6ecd2")
def ringed(p, S, joints=("finger4-1.",), cols=("scarlet",)):
    """Big rings, stones up, on a pair of fingers."""
    o = []
    for j, col in zip(joints, cols):
        a = p.P[j + S]; b = tips_(p, j + S); d = nrm(b - a); c = a * .45 + b * .55; n = nrm(p.Rg["wrist." + S] @ p.hand_rest(S)[1]); Rq = np.stack([d, n, np.cross(d, n)], 1); o.append(lathe([(0, 0), (.40, 0), (.42, .12), (.33, .16), (0, .16)], "brass", c + n * .27, n=20, R=Rq)); o.append(lathe([(0, 0), (.27, 0), (.29, .10), (.16, .24), (0, .24)], col, c + n * .40, n=10, R=np.stack([d, n, np.cross(d, n)], 1)))
    return o
def tips_(p, k): return p.P[k] + p.Rg[k] @ (p.b.tail[k] - p.b.head[k])
@functools.lru_cache(None)
def tag_tex(): f = Leaf(400, 620, "tag"); f.rect((14, 14, 386, 606), None, "inkk", 8); f.oval((170, 40, 230, 100), "inkk"); f.text((200, 240), "PRIX", 90, "inkk", SERIFB); f.text((200, 400), "95 F", 150, "stamp", SERIFB); return f.done()
@shot(24)
def s24(t, c):
    br, dr = breathe(t); a = Act(actor("dealer"), 0, 0, 3); u = pop(t, .05, .4); a.torso(br, dr, 0, (0, 0, 0), (-5, 2, 0), (-6, -7, 3)); a.p.solve(); H_ = a.p.P["head"]; sh = a.shoulder("L"); wpt(a, "L", lerp(sh + V3(1, -5, 2), V3(H_[0] + 1.0, H_[1] - 3.7, 5.0), u), (1, -.5, .2), (-.55, .80, -.05), (.10, .10, .98), (22, 30, 40, 50), 7); rest(a, "R"); a.stand()
    a.p.solve(); br_ = a.p.at("head", (2.15, 1.05, .40)); sw = rot(Z, 14 * math.sin(t * 9) * math.exp(-t * 1.2)); w = 1.25; R = rot(Y, 8) @ sw; q = br_ + V3(.1, -1.0, .1) @ np.eye(3); tag = [tube([br_, br_ + sw @ V3(.02, -.75, .15)], .035, "inkk", "spear", 5), slab(tag_tex(), br_ + sw @ V3(.03, -1.72, .15), R, w, None, .05)]
    s = t / dur(24); cam = Cam(H_ + V3(.6 - .6 * s, -.6, 13.5 - 1.6 * s), H_ + V3(.4, -1.5, 0), 48, roll=2 - 3 * s)
    def shine(im, cam): return twinkle(im, cam, [(a.p.at("head", (1.02, .22, 1.3)), .30), (tips_(a.p, "finger4-1.L") + [0, .1, .5], .52)], t)
    return scene(salon(), cam, [Who("dealer", a, dict(lid=.38, brow=.07, arch=(.2, .5), smile=1., open=.12, teeth=.8, look=(-.2, 0)), t, group="d", grade=ROOM_G, extra=()), O(ringed(a.p, "L"), group="d"), O(tag, group="d")], t, 14, 1.1, post=shine)
def twinkle(im, cam, P, t, col="#fff6d0"):
    """Small four-pointed glints: (point, time)."""
    cv = np.ascontiguousarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
    for p, a in P:
        u = (t - a) / .30
        if not 0 < u < 1: continue
        q = cam.proj(np.asarray(p, float)[None])[0]; r = min(120., cam.f / q[2] * .75) * math.sin(math.pi * u); k = np.arange(8); P_ = q[:2] + (np.where(k % 2 == 0, 1., .16) * r)[:, None] * np.c_[np.cos(k * math.pi / 4 + .2), np.sin(k * math.pi / 4 + .2)]; P_ = np.round(P_ * 8).astype(np.int32); cv2.fillPoly(cv, [P_], tuple(int(v) for v in bgr(col)), cv2.LINE_AA, 3); cv2.polylines(cv, [P_], True, (20, 14, 22), max(1, int(r * .05)), cv2.LINE_AA, 3)
    return cv.astype(np.float32) / 255

# ---------------------------------------------------------------- 25 "Desperate to be / taken seriously."
@shot(25)
def s25(t, c):
    u = ease(t, .10, .45); v = ease(t, .78, 1.05); w = ease(t, 1.25, 1.55); who = []
    for k in FIVE:
        if k == "dealer": continue
        tr = dict(baron=(26, -6), gent=(-28, -7), bull=(18, 6), reed=(-14, 10))[k]; who.append((k, seated(k, t, (-3, tr[0] * .2 * v, 0), (tr[1] * v, tr[0] * (v - .55 * w), 0)), dict(FACE[k], look=({"baron": .8, "gent": -.8, "bull": .5, "reed": -.5}[k] * v, -.45 * v), lid=.62, knit=.35, smile=-.5 * v, arch=(.5 * v, 0) if k in ("baron", "bull") else (0, .6 * v), sneer=.4 * v)))
    a = seated("dealer", t, (3, 5 * math.sin(t * 7) * (1 - v), 0), (-2 + 5 * w, 10 * math.sin(t * 6) * (1 - v) - 16 * v + 32 * w, 0), .4, 0, hands=False); H_ = V3(0, 4.0, -3); a.p.solve(); nk = a.p.P["neck01"]
    for S, sx in (("L", 1), ("R", -1)): wpt(a, S, nk + V3(sx * (1.75 + .10 * math.sin(t * 18) * (1 - w)), -.55, 3.0), (1, -.7, -.1), (-.62 * sx, .45, -.35), (.45 * sx, .10, .88), (34, 44, 58, 66), 2, (26, 24))
    s = t / dur(25); cam = Cam((-.5 + 1.0 * s, 6.6, 19.5 - 2.0 * s), (.1, 4.2, -2.8), 46, roll=1.5 - 2 * s); e = dict(lid=lerp(.30, .10, v), smile=lerp(.9, .15, v) - .5 * w, open=.10 * (1 - v), teeth=.6, brow=.08, knit=-.7 * v, look=(.55 * math.sin(t * 6) * (1 - v) - .5 * v + 1.0 * w, 0), sweat=.8 * v)
    return boardroom(t, who + [("dealer", a, e)], cam, [], 21, .8)

# ---------------------------------------------------------------- 26 "Lustig picks him."
@shot(26)
def s26(t, c):
    u = ease(t, .25, .60); v = pop(t, .12, .48); dim = {k: tuple(np.array(ROOM_G) * lerp((1, 1, 1), (.42, .40, .58), u)) for k in FIVE if k != "dealer"}; who = [(k, seated(k, t), dict(FACE[k], look=(({"baron": .5, "gent": -.5}.get(k, .1)) * u, 0))) for k in FIVE if k != "dealer"]; g = ease(t, .55, .85)
    a = seated("dealer", t, (-3 * g, 0, 0), (-5 * g, 0, 0)); L = lustig_back(-5.6, 11.0, 164, t, 0, -4.6); tip = lerp(V3(-3.4, -1.0, 9.0), V3(-2.2, 3.3, 6.6), v); point(L, "R", tip, (.34, .20, -.92), (.10, .96, .22), (1, -.5, 0)); s = t / dur(26); cam = Cam((.5 - .4 * s, 7.4 - .5 * s, 21 - 2.6 * s), (.1, 3.8, -3), 46, roll=-1)
    def dark(im, cam): return im * (1 - u * np.array([.50, .60, .62], np.float32))
    return boardroom(t, who + [("dealer", a, dict(lid=lerp(.12, .04, g), brow=.09 * g, smile=.7 * g, open=.10 * g, teeth=.4, look=(0, .1)))], cam, [Who("lustig", L, {}, t, grade=(.62, .58, .74), wear=False, z=9)], 22, .8, dim=dim, pre=dark)

# ---------------------------------------------------------------- 27 "Then / the clever part."  He tosses a coin and closes his hand on it
@functools.lru_cache(None)
def coin_tex(k):
    f = Leaf(600, 600, "coinl"); f.oval((40, 40, 560, 560), None, "brass_d", 14)
    if k: f.text((300, 260), "20", 260, "brass_d", SERIFB); f.text((300, 430), "FRANCS", 84, "brass_d", SERIFB, sp=4)
    else: tower_glyph(f, 300, 500, 400, "brass_d")
    return f.done()
def gold(c, n, up, r):
    """A gold coin with a struck face on each side."""
    F = frame_of(n, up); o = [lathe([(0, -.075 * r), (r, -.075 * r), (r * 1.03, -.04 * r), (r * 1.03, .04 * r), (r, .075 * r), (0, .075 * r)], "brass", c, n=40, R=F @ rot(X, 90))]
    for k, sd in ((1, 1), (0, -1)):
        Q = F if sd > 0 else F @ rot(Y, 180); m = 40; V, A, T = [], [], []
        for i, q in enumerate(np.linspace(0, .93, 6)):
            for a in np.linspace(0, 2 * np.pi, m, endpoint=False): V.append(c + Q @ V3(q * r * math.cos(a), q * r * math.sin(a), .082 * r)); A.append((.5 + .5 * q * math.cos(a), .5 - .5 * q * math.sin(a), 0))
        for i in range(5):
            for a in range(m): p, w = i * m + a, i * m + (a + 1) % m; T += [(p, p + m, w + m), (p, w + m, w)]
        me = Mesh(np.array(V), np.array(T), np.full(len(T), ID["coinl"]), "sheet", contour=False); me.A = np.array(A); me.border = False; tx = coin_tex(k); me.paint = lambda a, tx=tx: tx[np.clip((a[:, 1] * 599).astype(int), 0, 599), np.clip((a[:, 0] * 599).astype(int), 0, 599)]; me.edges = []; o.append(me)
    return o
@shot(27)
def s27(t, c):
    t0, t1 = .10, .98; u = float(np.clip((t - t0) / (t1 - t0), 0, 1)); hop = .55 * hit(t, t0, .10, .12) - .30 * hit(t, t1, .02, .10); g = ease(t, t1 + .02, t1 + .26); at = V3(-.2, -.6 + hop, 0); a = reach("lustig", "R", at, (-.80, 0, .45), 5.8, 2.0, 6, -8); cl = lerp(8, 62, g); wpt(a, "R", at + V3(-1.9, -.1, .5), (1, -.7, 0), (.93, .06, -.20), (.04, -.98, -.16), (cl + 6, cl + 4, cl + 4, cl + 8), 5 * (1 - g), (lerp(4, 40, g), lerp(4, 30, g))); a.p.solve(); p = a.p
    palm = lerp(p.P["wrist.R"], p.P["finger3-1.R"], .92) + V3(.10, .66, .10); cen = palm + V3(0, 4.7 * 4 * u * (1 - u), .25 * math.sin(u * math.pi)); an = u * 360 * 3 + 90 * 0; n = rot(X, -90 + an + (0 if u < 1 else 0)) @ Z; up = rot(X, -90 + an) @ Y; n = rot(X, -8) @ n; s = t / dur(27)
    it = [Who("lustig", a, {}, t, group="h", wear=False, hatted=False)] + ([O(gold(cen, n, up, .78), group="h")] if g < .8 else []); cam = Cam((1.4 - 1.0 * s, 4.6 - .3 * s, 12.6 - 1.2 * s), (.1, 1.1, 0), 46, roll=-3 + 3 * s)
    return scene(salon_night(), cam, it, t, 13, 1.4, post=lambda im, cam: twinkle(im, cam, [(palm + V3(.6, 5.2, .4), .42)], t))

# ---------------------------------------------------------------- 28 "He asks / for a bribe."  Above the table, and below it
@shot(28)
def s28(t, c):
    u = pop(t, .06, .42); g = ease(t, .62, .92); w = .16 * math.sin(t * 24) * g; ty = 1.0; a = Act(actor("dealer"), 1.0, -5.6, -4, 0.); br, dr = breathe(t, 0, 1.5); a.torso(br, dr + .4, .4, (3, 0, 0), (9 + 5 * g, 0, 0), (10 + 8 * g, 6, -3)); n = lerp(V3(5.0, -2.4, .2), V3(2.1, -.7, 2.6), g) + V3(w, .3 * w, 0); pinch(a, "L", n + V3(1.15, .35, -.5), (-.72, -.42, .55), (.25, .75, .60), (1, -.3, -.4), (30, 38, 48, 54), (18, 16)); h = a.shoulder("R"); wpt(a, "R", V3(-3.2, ty + .55, -2.1), (1, -.4, -.3), (.62, -.12, .76), (.05, 1, .12), 18, 5)
    p = lerp(V3(-7.6, -4.2, 4.4), V3(-.7, -2.7, 3.4), u); b = reach("lustig", "R", p, (-1, 0, .45), 5.6, 2.2); wg = 7 * math.sin(t * 13) * ease(t, .9, 1.0); wpt(b, "R", p + V3(-1.8, -.1, .4), (1, -.6, -.2), (.94, .16, -.22), (.10, -.95, -.28), (12 + wg, 14 + wg, 18 + wg, 24 + wg), 8, (6, 4))
    R = frame_of(V3(-.25, .85, .55), V3(1, .2, 0)); it = [Who("dealer", a, dict(lid=lerp(.25, .08, g), look=(-.25, -.75), knit=-.8, brow=.07, smile=-.3, open=.04, sweat=.9 * g), t, group="d", grade=ROOM_G, shod=True), O(table(-3.0, ty, 34, 7), group="d"), O(bundle(n, R, .72), group="d"), Who("lustig", b, {}, t, group="d", wear=False, hatted=False)]
    s = t / dur(28); cam = Cam((.2, 3.2 - .8 * s, 17.5 - 1.5 * s), (.1, .9, -1), 50, roll=2 - 2 * s); return scene(salon(), cam, it, t, 18, .9)

# ---------------------------------------------------------------- 29 "Only an official / would want one."
@shot(29)
def s29(t, c):
    v = pop(t, .74, 1.02); br, dr = breathe(t); a = Act(actor("dealer"), 0, 0, 6); nd = math.sin((t - 1.0) * 11) * ease(t, 1.0, 1.1) * 5; a.torso(br, dr, 0, (0, 0, 0), (lerp(5, -4, v), 0, 0), (lerp(9, -6, v) + nd, lerp(-10, 3, v), lerp(9, -2, v))); a.p.solve(); H_ = a.p.P["head"].copy(); ch = a.p.at("head", (.35, -1.15, 1.45)); wpt(a, "L", V3(-.6, H_[1] - 5.6, 4.4), (1, -.7, 0), (-.9, .1, -.1), (.1, .1, .95), 34, 2)
    P1, P2 = ch + V3(.12, -.05, .25), ch + V3(-1.55, .55, .9); point(a, "R", lerp(P1, P2, v), lerp((.45, .86, -.25), (.10, .99, .05), v), lerp((-.75, .30, .60), (-.80, .05, .60), v), (1, -.9, -.1)); a.stand(); s = t / dur(29); cam = Cam(H_ + V3(.8 - .9 * s, -.6, 13.2 - 1.8 * s), H_ + V3(-.35, -1.0, 0), 48, roll=-2 + 3 * s)
    e = dict(lid=lerp(.42, .06, v), look=(lerp(.55, 0, v), lerp(.6, .05, v)), brow=lerp(.02, .10, v), knit=.25 * (1 - v), arch=(.5 * (1 - v), 0), smile=lerp(-.15, 1., v), open=.13 * v + .05 * hit(t, 1.0), teeth=.7); return scene(salon(), cam, [Who("dealer", a, e, t, grade=ROOM_G, group="d")], t, 13, 1.1)

# ---------------------------------------------------------------- 30 "The dealer / pays twice."
def heap(c, n, seed=1, k=1., wide=1): 
    """A neat pile of banded notes, n high, `wide` stacks across."""
    r = np.random.default_rng(seed); return [bundle(np.asarray(c, float) + V3((j - (wide - 1) / 2) * 2.6 * k + r.uniform(-.1, .1), .31 * k + i * .62 * k, r.uniform(-.1, .1)), lie(90 + r.uniform(-9, 9)), k) for j in range(wide) for i in range(n)]
@shot(30)
def s30(t, c):
    th = 48.72 - start(30); t1, t2 = (th, th + .52) if th < .8 else (th - .55, th); y = -1.6; a = Act(actor("dealer"), 0, -5.6, 0, -2.0); br, dr = breathe(t); k = hit(t, t1, .06, .16) + hit(t, t2, .06, .16); a.torso(.5 * hit(t, t1, .06, .2) - .5 * hit(t, t2, .06, .2), dr + .35 * k, 1.0, (4, 0, 0), (10 + 4 * k, 0, 0), (-1 + 3 * k, 0, 0)); it = []
    for S, sx, tt, n in (("R", -1, t1, 5), ("L", 1, t2, 3)):
        u = float(np.clip((t - tt + .20) / .20, 0, 1)) ** 1.6; back = ease(t, tt + .28, tt + .55); c0 = lerp(V3(sx * 5.4, y + 3.4, -.8), V3(sx * 2.65, y, 1.2), u); it.append(O(heap(c0, n, 3 + sx, 1.0), group="d")); top = c0 + V3(0, .62 * n + .30, 0); wpt(a, S, top + V3(sx * .75, .45 + .9 * back, -1.7 - .5 * back), (1, -.3, -.3), (-.36 * sx, -.12, .92), (.04 * sx, 1, .12), 10, 6)
    s = t / dur(30); j = jitter(t, (t1, t2), .22); cam = Cam(V3(-.8 + 1.4 * s, 6.4, 16 - 1.4 * s) + j, V3(0, 1.7, -2) + j, 50, roll=2 - 3 * s)
    return scene(salon(), cam, [Who("dealer", a, dict(lid=.18, brow=.06, smile=.7, open=.09, teeth=.6, sweat=.5, look=(-.35 * (t < t1 + .2) + .35 * (t > t2 - .15), -.4)), t, group="d", grade=ROOM_G, tip=(4 * k, 0, 0)), O(table(-.5, y, 34, 12), group="d")] + it, t, 17, .9)

# ---------------------------------------------------------------- 31 "For the tower."
@shot(31)
def s31(t, c):
    u = pop(t, .04, .36); p = lerp(V3(1.6, .12, -13), V3(1.35, .12, .7), u); a = reach("lustig", "L", p + V3(1.2, 0, -4.2), (.25, 0, -1), 8.2, 4.6); wpt(a, "L", p + V3(1.3, .45, -5.2), (1, -.3, .3), (-.12, -.16, .97), (.05, .98, .16), 12, 6); s = t / dur(31)
    cam = Cam((-1.2 + 1.0 * s, 17.4 - 1.4 * s, 10.5), (-.3, .4, .9), 47, roll=-3 + 2 * s); return top_scene("wood", cam, [O(sheet(deed_tex(1), p, lie(-5), 6.4, wave=.03), z=24), Who("lustig", a, {}, t, wear=False, hatted=False, z=20), O(heap(V3(-3.5, 0, 2.2), 5, 4, 1.05), z=17)], t)

# ---------------------------------------------------------------- 32 "And the bribe."
@shot(32)
def s32(t, c):
    u = ease(t, .10, .52); v = ease(t, .50, .82); w = ease(t, .92, 1.15); br, dr = breathe(t); a = Act(actor("lustig"), 0, 0, 14); a.torso(br, dr, 0, (0, 0, 0), (0, 0, 0), (12, 14, 0)); a.stand(); a.p.solve(); ny = a.p.P["neck01"][1]; F = a.F; q = lambda x, y, z: a.p.P["spine01"] * [1, 0, 1] + V3(0, ny, 0) + F @ V3(x, y, z)
    e = lerp(lerp(q(-4.6, -3.4, 5.4), q(-.3, -2.9, 3.0), u), q(1.5, -3.9 - .7 * w, 1.0 - .5 * w), v); R = F @ rot(Y, lerp(-10, 38, v)) @ rot(Z, lerp(-24, -8, v)); g = e + R @ V3(-1.0, .1, .16); pinch(a, "R", lerp(g, q(.2, -3.0, 2.6), w), (.82, .20, -.35), (-.30, .20, .92), (1, -.7, -.1), (26, 34, 42, 48), (18, 16)); rest(a, "L"); s = t / dur(32)
    cam = Cam(V3(-1.6 + 1.2 * s, ny - 3.6, 12.6 - 1.6 * s), V3(-.1, ny - 4.9 + .2 * s, 0), 46, roll=2 - 2 * s); return scene(salon_night(), cam, [Who("lustig", a, dict(lid=1.1), t, group="l", grade=(.95, .90, .95)), O(slab(_envb(), e, R, 3.1, 1.95, .34, "env_d"), group="l")][:1 if t > .86 else 2], t, 13, 1.1)
def _envb():
    from things import _env
    return _env(False)

# ---------------------------------------------------------------- 33 "Vienna by train."
for _k, _v in dict(loco="#263a4a", loco_d="#16222f", loco_l="#3f5a6c", car="#7a2436", car_d="#4c1526", lit="#ffd27a", rail="#5a5670").items(): colour(_k, _v)
def wheel(c, r, a, col="scarlet_d"):
    """A spoked driving wheel facing us, turned by a."""
    m = lathe([(0, -.4), (r, -.4), (r * 1.06, -.3), (r * 1.06, .3), (r, .4), (0, .4)], col, c, n=48, R=rot(X, 90)); m.A = np.c_[(m.V - c)[:, 0] / r, (m.V - c)[:, 1] / r, m.V[:, 2]]
    def pt(q): rr = np.hypot(q[:, 0], q[:, 1]); an = np.arctan2(q[:, 1], q[:, 0]) + a; id = np.full(len(q), ID["loco_d"]); sp = np.abs(((an / (2 * np.pi) * 10) % 1) - .5) < .13 + .05 / np.maximum(rr, .1); id[(rr > .84) | (rr < .26) | sp] = ID[col]; id[rr > .96] = ID["silver_d"]; return id
    m.paint = pt; m.edges = [col]; return m
@functools.lru_cache(None)
def board_tex(): f = Leaf(1400, 220, "car_d"); f.rect((12, 12, 1388, 208), None, "brass", 8); f.text((700, 112), "PARIS  WIEN", 150, "brass", SERIFB, sp=12); return f.done()
def train(x0, z, roll):
    """A steam train going right. x0: the front of its buffer beam; roll: how far the wheels have turned (degrees)."""
    y = G + 1.2; P = lambda x, h, d=0.: V3(x0 - x, y + h, z + d); a = math.radians(roll); o = [lathe([(0, 0), (4.3, 0), (4.6, .3), (4.6, 7), (4.4, 7.2), (4.4, 30), (0, 30)], "loco", P(3, 13.0), n=40, R=rot(Z, 90))]; dk = lambda *b, **k: box(*b, **k)
    o += [lathe([(0, 0), (3.7, 0), (3.9, .5), (1.2, 1.1), (0, 1.2)], "loco_l", P(2.6, 13.0), n=36, R=rot(Z, -90)), lathe([(1.5, 0), (1.35, 1.), (1.25, 4.6), (1.75, 5.4), (1.85, 6.2), (1.3, 6.2)], "loco_d", P(7, 16.8), n=28), lathe([(1.9, 0), (1.9, 1.6), (1.6, 2.9), (.7, 3.5), (0, 3.6)], "brass", P(16, 16.7), n=28), lathe([(1.5, 0), (1.5, 1.3), (1.1, 2.1), (0, 2.4)], "loco", P(24, 16.8), n=28)]
    o += [dk(P(17, 7.4), (36, 1.0, 8.6), "scarlet_d", name="prop"), dk(P(1, 6.0), (1.2, 2.6, 9.6), "scarlet", name="prop"), dk(P(36.5, 14.0), (8.5, 13.5, 9.6), "loco", name="prop", paint=lambda q: np.where((np.round(q[:, 2]) == 4) & (np.abs(q[:, 0] - .5) < .27) & (np.abs(q[:, 1] - .68) < .16), ID["lit"], ID["loco"]), edges=["lit"]), dk(P(36.8, 21.3), (10.5, .8, 11), "loco_d", name="prop"), dk(P(51.5, 11.5), (17, 9.5, 9.2), "loco", name="prop"), dk(P(51.5, 16.6), (15.4, 1.4, 7.6), "ink_b", name="prop"), dk(P(51.5, 6.2), (18, 1., 8.8), "scarlet_d", name="prop")]
    o += [lathe([(0, 0), (1.0, 0), (1.1, 1.2), (0, 1.3)], "lit", P(1.6, 9.6, 2.2), n=20, R=rot(Z, -90)), box(P(8.5, 5.4, 4.6), (6, 3.6, 1.8), "loco_l", name="prop")]
    ws = [(14, 4.1), (23, 4.1), (32, 4.1), (6.2, 2.0), (45.5, 2.1), (51.5, 2.1), (57.5, 2.1)]; o += [wheel(P(x, r - .4, 4.6), r, a * 4.1 / r) for x, r in ws]; pin = lambda x: P(x, 3.7, 5.3) + 1.9 * V3(math.cos(-a), math.sin(-a), 0); o += [tube([pin(14), pin(23), pin(32)], .34, "silver", "prop", 8), tube([P(9.5, 5.4, 5.6), pin(23) + [0, 0, .3]], .30, "silver", "prop", 8)]
    for i in range(3):
        X_ = 63 + 3 + i * 65
        def pt(q): f = np.round(q[:, 2]) == 4; id = np.full(len(q), ID["car"]); u = (q[:, 0] * 8) % 1; wn = f & (np.abs(u - .5) < .33) & (q[:, 1] > .48) & (q[:, 1] < .82); id[wn] = ID["lit"]; id[wn & (np.abs(u - .5) < .035)] = ID["car_d"]; id[f & (np.abs(q[:, 1] - .40) < .018)] = ID["brass"]; id[f & (np.abs(q[:, 1] - .90) < .018)] = ID["brass"]; return id
        o += [box(P(X_ + 30, 13.2), (60, 15.0, 10), "car", name="prop", n=6, paint=pt, edges=["lit", "car_d"]), box(P(X_ + 30, 21.6), (61, 2.0, 9.4), "loco_d", name="prop", n=6, taper=.86), box(P(X_ + 30, 5.0), (58, 1.2, 8), "ink_b", name="prop", n=6)] + [wheel(P(X_ + q, 1.8, 4.2), 2.2, a * 1.86) for q in (7, 14, 46, 53)]
        if i == 0: o.append(slab(board_tex(), P(X_ + 30, 9.6, 5.1), np.eye(3), 17, None, .2, "car_d"))
    return o
@shot(33)
def s33(t, c):
    v = 46.; X0 = -14 + v * t; sm = [(k * .055, k) for k in range(34)]
    def smoke(im, cam):
        cv = np.ascontiguousarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); r = np.random.default_rng(5); jt = r.normal(0, 1, (400, 3)); n0 = int(t / .055); B = []
        for k in range(34):
            m = n0 - k; age = t - m * .055; q = jt[(m + 60) % 400]; p = V3(-14 + v * (m * .055) - 7 + 5 * age, G + 24.5 + 15 * age ** .7 + q[1] * 1.2 * age, -24 + q[2] * 2.0 * age); w = cam.proj(p[None])[0]
            if w[2] > 2: B.append((w, cam.f / w[2] * (1.5 + 6.0 * age ** .75) * (1 + .12 * q[0]), age))
        for g, col in ((1.0, "#1a1430"), (.93, "#a79bc4")): [cv2.circle(cv, (int(w[0]), int(w[1])), int(R_ * g + (3 if g == 1 else 0)), tuple(int(x) for x in bgr(col)), -1, cv2.LINE_AA) for w, R_, a_ in B[::-1]]
        [cv2.circle(cv, (int(w[0] - .20 * R_), int(w[1] - .26 * R_)), int(R_ * .62), tuple(int(x) for x in bgr("#cfc4de")), -1, cv2.LINE_AA) for w, R_, a_ in B[::-1]]; return cv.astype(np.float32) / 255
    s = t / dur(33); k = ease(s, .18, 1.25); cam = Cam((X0 + 10 - 85 * k, 1.0 + 2 * s, 52 - 6 * s) + jitter(t, (0,), .1), (X0 - 19 - 81 * k, 8.0, -24), 62, roll=-3 + 2 * s); lamp = V3(X0 + 1, G + 10.8, -21.8)
    return scene(wien(), cam, [O([box((X0 - 40, G + .5, -24 + d), (400, .7, .8), "rail", n=8) for d in (-4.4, 4.4)], z=90, shadow=False), Obj(train(X0, -24, -v * t / 4.1 * 57.3), at=V3(X0 - 40, 0, -24), lw=.9)], t, 60, .6, NIGHT_, SHD, pre=smoke, post=glow(lamp, 11, "#ffd27a", .6))

# ---------------------------------------------------------------- 34 "A suitcase / of cash."
colour("hide", "#9a5a2e"); colour("hide_d", "#633519")
def suitcase(c, k=1., open_=0., yaw=0., full=True, notes="franc"):
    """A leather case lying flat: bottom at c, handle side towards us. open_: degrees."""
    R = rot(Y, yaw); W_ = lambda p: np.asarray(c, float) + R @ (np.asarray(p, float) * k); B = lambda p, sz, col, Q=np.eye(3): box(W_(p), np.array(sz) * k, col, R @ Q, name="prop"); w, d, h, th = 10.4, 7.0, 2.1, .30; o = [B((0, .15, 0), (w, .3, d), "wine_d"), B((0, h / 2, d / 2), (w, h, th), "hide"), B((0, h / 2, -d / 2), (w, h, th), "hide"), B((-w / 2, h / 2, 0), (th, h, d), "hide"), B((w / 2, h / 2, 0), (th, h, d), "hide")]
    o += [B((s * (w / 2 - .5), .5, d / 2 + .1), (1.3, 1.0, .25), "hide_d") for s in (-1, 1)] + [tube([W_((-1.3, 1.1, d / 2 + .15)), W_((-1.2, 1.0, d / 2 + .9)), W_((1.2, 1.0, d / 2 + .9)), W_((1.3, 1.1, d / 2 + .15))], .22 * k, "hide_d", "prop", 8)]; Q = rot(X, -open_); hg = V3(0, h, -d / 2); L = lambda p, sz, col: box(W_(hg + Q @ np.asarray(p, float)), np.array(sz) * k, col, R @ Q, name="prop"); o += [L((0, .95, d / 2), (w, .30, d), "hide"), L((0, .74, d / 2), (w - .6, .10, d - .6), "wine"), L((0, .45, d), (w, .9, th), "hide"), L((0, .45, .1), (w, .9, th), "hide"), L((-w / 2, .45, d / 2), (th, .9, d), "hide"), L((w / 2, .45, d / 2), (th, .9, d), "hide")] + [L((s * 2.9, .2, d + .2), (.8, .9, .2), "brass") for s in (-1, 1)]
    if full: r = np.random.default_rng(3); o += [bundle(W_(((i - 1) * 3.3, .7 + .62 * j, (q - .5) * 3.1)) + V3(r.uniform(-.06, .06), 0, 0), R @ lie(90 + r.uniform(-4, 4) if False else r.uniform(-4, 4)), .76 * k, notes) for i in range(3) for q in (0, 1) for j in (0, 1, 2)]
    return o, W_(hg + Q @ V3(3.6, .5, d + .15)), Q
@shot(34)
def s34(t, c):
    th = .62; op = 112 * pop(t, th - .10, th + .24) + 3 * math.sin(t * 12) * (t < th - .1); ms, edge, Q = suitcase((0, 0, -.6), 1., op, 6); s = t / dur(34); u = ease(t, .02, .34); hd = lerp(edge + V3(3.5, 3, 5), edge, u) if t < th + .3 else edge + V3(1.2, .4, 1.0) * ease(t, th + .3, th + .6) * 3; a = reach("lustig", "R", V3(3.6, 2.6, 3.4), (1, 0, .8), 6.2, 3.4); q = Q if t > th - .1 else np.eye(3); g = min(op, 80); pinch(a, "R", hd, tuple(rot(X, -g) @ V3(-.75, .05, -.62)), tuple(rot(X, -g) @ V3(-.15, .93, .32)), (1, -.2, .3), (20, 28, 36, 42), (20, 16))
    cam = Cam((-1.4 + 1.6 * s, 20.0 - 1.8 * s, 16.4 - 1.2 * s), (.1, 1.0 + .5 * ease(t, th, th + .3), -1.4), 46, roll=-3 + 3 * s); gl = ease(t, th, th + .35)
    return top_scene("wood", cam, [O(ms, group="c"), Who("lustig", a, {}, t, group="c", wear=False, hatted=False)], t, 19, post=lambda im, cam: twinkle(glow((0, 2, -.6), 6, "#ffd98a", .26 * gl)(im, cam), cam, [((-2.6, 3.2, .4), .80), ((2.2, 3.2, -1.6), .98), ((.4, 3.2, 1.6), 1.16)], t))

# ---------------------------------------------------------------- 35 "Every day / he checks / the papers."
@shot(35)
def s35(t, c):
    th = 56.40 - start(35); u = ease(t, th - .20, th + .26); br, dr = breathe(t); a = Act(actor("lustig"), -1.7, .6, 178, -2.6); scan = .5 + .5 * math.sin((t - .7) * 3.6); a.torso(br, dr, 0, (0, 0, 0), (6, 0, 0), (7 + 4 * u, lerp(10, 12 - 26 * scan, u), 0)); m = V3(.3, 2.6 + .3 * u, -7.6 + 1.6 * u); it = []; w = 5.0; op = lerp(60, 9, u)
    for sx, tx in ((1, ("Wiener Zeitung", "", "WIEN 1925", False, 3)), (-1, ("Neue Presse", "", "WIEN 1925", False, 6))): R = rot(X, -10) @ rot(Y, -sx * op); it.append(O(sheet(paper_tex(*tx), m + R @ V3(sx * w / 2, 0, 0), R, w, bend=.10, wave=.05), group="d"))
    for S, sx in (("R", 1), ("L", -1)): R = rot(X, -10) @ rot(Y, -sx * op); pinch(a, S, m + R @ V3(sx * (w - .15), -1.4, .25), (-.34 * sx, .50, -.80), (.80 * sx, .15, .55), (1, -.7, -.2), (28, 36, 44, 50), (16, 14))
    s = t / dur(35); cam = Cam((2.4 - .8 * s, 9.6 - .3 * s, 11.6 - 1.2 * s), (.45, 2.9, -5), 54, roll=2 - 2 * s); return scene(cafe(), cam, it + [Who("lustig", a, {}, t, group="d", wear=False), O(table(-9, -4.4, 34, 8), z=40, shadow=False), O(cup(V3(5.2, -4.4, -8.5), t), z=30, shadow=False)], t, 17, .95)

# ---------------------------------------------------------------- 36 "No arrest. / No scandal."
@shot(36)
def s36(t, c):
    p = keys(t, (0, (-3.0, 0, -3.6)), (.42, (-2.4, 0, .4)), (.80, (-.2, 0, -2.2)), (1.15, (-.4, 0, 1.8)), (1.6, (1.2, 0, -.6)), (1.97, (1.1, 0, .0))); at = V3(*p) + V3(.3, 1.5, 0); r = 2.05; d = nrm(V3(.55, .10, .83)); e1 = nrm(np.cross(d, Y)); n = nrm(np.cross(d, e1)) * -1; n = n if n[1] > 0 else -n; ring = [at + r * (math.cos(q) * d + math.sin(q) * e1) for q in np.linspace(0, 2 * np.pi, 49)]; hb = at + d * (r + 3.4)
    a = reach("lustig", "R", hb, (.55, 0, .83), 5.4, 2.8); a.grip("R", hb, tuple(d), (.1, .95, .2), (1, .1, .2), world=True, flip=-1); it = [O(sheet(paper_tex("Le Matin", "", "PARIS, JUIN 1925", False, 4), V3(0, .06, -.4), lie(-3), 10.6), z=26), O([tube(ring, .17, "brass", "ring", 10, cap=False), tube([at + d * r, at + d * (r + .8)], .16, "brass", "prop", 10), tube([at + d * (r + .8), at + d * (r + 4.6)], .30, "ink_b", "prop", 12)], group="m"), Who("lustig", a, {}, t, group="m", wear=False, hatted=False)]
    s = t / dur(36); cam = Cam((.5 - .4 * s, 18.4 - 1.0 * s, 8.4), (.1, 0, -.2), 47, roll=2 - 3 * s)
    def lens(im, cam):
        q = cam.proj(np.array(ring)); P = q[:, :2]; m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(P).astype(np.int32)], 255, cv2.LINE_AA); c0 = P[:-1].mean(0); z = 1.75; M = np.array([[1 / z, 0, c0[0] * (1 - 1 / z)], [0, 1 / z, c0[1] * (1 - 1 / z)]], np.float32); big = cv2.warpAffine(im.astype(np.float32), M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); k = (m / 255.)[..., None].astype(np.float32); R_ = np.linalg.norm(P[0] - c0); sh = np.zeros((H, W), np.float32); cv2.line(sh, tuple(int(v) for v in c0 + [-.62 * R_, -.10 * R_]), tuple(int(v) for v in c0 + [-.20 * R_, -.62 * R_]), .55, max(2, int(R_ * .12)), cv2.LINE_AA); big = np.clip(big * [1.0, 1.02, 1.03] + .02, 0, 1); big = big + (1 - big) * sh[..., None]; return im * (1 - k) + big * k
    sc = top_scene("marble", cam, it[1:], t, tint=dict(pool=(-3, -3, 24.), warm="#fff0cf", cool="#7d74a8", low=.45)); bg0 = sc["bg"]; sc["bg"] = lambda cam: lens(stage(bg0(cam).astype(np.float32), cam, [it[0]], {}, 0., 2), cam); return sc

# ---------------------------------------------------------------- 37 "The man / is too ashamed / to speak."
@shot(37)
def s37(t, c):
    u = ease(t, .15, .70); v = ease(t, 1.15, 1.4); br, dr = breathe(t, 0, 1.3); a = Act(actor("dealer_home"), 1.0, 0, 6); a.torso(br, .3 + .35 * u + dr, 0, (0, 0, 0), (9 + 7 * u, 0, 0), (12 + 13 * u, -8 - 7 * math.sin((t - 1.2) * 8) * v * math.exp(-(t - 1.2) * 1.3), 4)); a.stand(.05); a.p.solve(); b = a.p.P["spine03"] * [1, 0, 1] + V3(0, .4 - .5 * u, 0) + a.F @ V3(0, 0, 4.4); R = a.F @ rot(X, 62); tw = 5 * math.sin(t * 5)
    for S, sx in (("L", 1), ("R", -1)): pinch(a, S, b + a.F @ V3(sx * 1.05, .10, .35), (-.42 * sx, -.45, .78), (.55 * sx, .55, .62), (1, -.6, -.1), (30, 38, 46, 52), (20, 18))
    s = t / dur(37); hd = a.p.P["head"]; cam = Cam((-.8 + 1.0 * s, 4.6 + .2 * s, 19.5 - 2.4 * s), (.7, 3.6 + .2 * s, 0), 47, roll=-1.5 + 2 * s); e = dict(lid=lerp(.45, .72, u) + .4 * v, look=(-.15, -.8), knit=-.95, brow=.05, smile=-.75, open=0., tear=.55 * u, trail=0)
    return scene(home(), cam, [Who("dealer_home", a, e, t, group="d", hatted=False, grade=(.86, .82, .95)), O(hat(None, "bowler", "ink_b", "teal_d", at=b, R=R @ rot(Y, tw), k=1.22), group="d", grade=(.86, .82, .95))], t, 19, 1.0)

# ---------------------------------------------------------------- 38 "So Lustig / goes back."
@shot(38)
def s38(t, c):
    a = walk(actor("lustig"), 7.4 * t + 1, .8, -6, 180, arms="R", clench=66); a.p.solve(); F = a.F; h = a.shoulder("L"); sw = math.sin(t * 5.2); at = V3(h[0] - .5, h[1] - 6.6, h[2] - .5 - .8 * sw); a.grip("L", at, (0, 0, 1), (.0 - .3, .95, 0), (.6, -.3, -.6), world=True) if 0 else None
    a.hand("L", (.16, -.93, .08 - .12 * sw), (.7, -.2, -1), (0, -1, .10), (1, .05, .1), (62, 66, 70, 74), 0, (40, 28)); a.p.solve(); kn = lerp(a.p.P["finger3-1.L"], a.p.P["finger3-2.L"], .8) + V3(0, -.35, 0); Q = rot(X, 5 * sw) @ np.array([[0, 1., 0], [0, 0, 1.], [1., 0, 0]]); cs, _, _ = suitcase((0, 0, 0), .60, 0, 0, full=False); cs = placed(cs, Q, kn - Q @ V3(0, 1.0 * .60, (3.5 + .9) * .60))
    s = t / dur(38); cam = Cam((-2.8 + 1.6 * s, -1.2 + .6 * s, 21 - 3 * s), (.4, 9.5 + 1.0 * s, -30), 56, roll=2 - 2 * s); return scene(street("night"), cam, [Tower((3, -470), .92, 20).obj(grade=(.62, .60, .84)), Who("lustig", a, {}, t, grade=(.66, .64, .88), shod=True, group="l"), O(cs, group="l", grade=(.66, .62, .84))], t, 30, .6, NIGHT_, SHD)

# ---------------------------------------------------------------- 39 "And sells it / again."
@shot(39)
def s39(t, c):
    u = pop(t, .04, .42); v = ease(t, .55, .85); at = lerp(V3(-8.5, -3, 8.6), V3(-2.35, 1.5, 7.0), u); R = rot(Y, 9 + 30 * (1 - u)) @ rot(Z, -4 + 20 * (1 - u)); w = 4.0; b = reach("lustig", "L", at + V3(-1, -1, 0), (-1, 0, .6), 5.4, 1.4); pinch(b, "L", at, (.55, .70, -.30), (-.62, .30, .72), (1, -.6, 0), (30, 40, 52, 60), (16, 14))
    br, dr = breathe(t); a = Act(actor("mark2"), 2.7, -3.4, -14, -2.2); a.torso(br, dr, .5 * v, (0, 0, 0), (2 + 5 * v, 0, 0), (3 - 7 * v, -10, 3)); a.p.solve(); ch = a.p.at("head", (-.35, -1.25, 1.35)); P2 = V3(-.3, -.1, 5.4); wpt(a, "R", lerp(ch + V3(-1.0, -1.9, .3), P2 + V3(1.2, -.6, -1.4), v), (1, -.6, -.1), lerp((.45, .85, .10), (-.72, .30, .60), v), lerp((-.75, .35, .55), (.20, .90, -.35), v), lerp(38, 14, v), 5); wpt(a, "L", V3(5.8, -1.4, 1.2), (1, -.4, -.3), (-.55, -.12, .80), (.05, 1, .12), 16, 5)
    s = t / dur(39); cam = Cam((.8 - 1.0 * s, 6.6, 19.5 - 1.8 * s), (.2, 3.2, 0), 50, roll=1 - 2 * s); e = dict(lid=lerp(.45, .2, v), look=(-.55, -.35), brow=.07 * v, arch=(.4, 0), smile=.25 + .65 * v, open=.08 * v, teeth=.5, knit=.1)
    return scene(office(), cam, [Who("mark2", a, e, t, group="d", grade=ROOM_G), O(table(1.2, -2.0, 34, 11), group="d"), Who("lustig", b, {}, t, group="h", wear=False, hatted=False), O(sheet(deed_tex(2), at + R @ V3(w / 2 - .45, 1.4, .10), R, w, bend=.06, wave=.03), group="h")], t, 17, .85)

# ---------------------------------------------------------------- 40 "This time / someone calls / the police."
@shot(40)
def s40(t, c):
    u = ease(t, .46, .82); g = ease(t, .30, .48); br, dr = breathe(t); rg = math.exp(-((t - .1) / .5) ** 2) * (t < .5); a = Act(actor("mark2"), 1.4, -4.6, 2, -2.4); a.torso(br, dr, .3, (0, 0, 0), (7 - 4 * u, 0, 0), (7 - 6 * u, -4 + 8 * u, 2 - 9 * u)); a.p.solve(); y = -1.7; pc = V3(-2.1, y, .2); cr = pc + V3(0, 4.25, 0) + V3(.05 * math.sin(t * 90), .10 * abs(math.sin(t * 70)), 0) * rg
    ear, mo = a.p.at("head", (-1.62, .05, .15)), a.p.at("head", (-.85, -1.05, 1.75)); A = lerp(cr + V3(-1.9, 0, 0), ear, u); B = lerp(cr + V3(1.9, 0, 0), mo, u); up = lerp(V3(0, -1, 0), a.p.at("head", (0, 0, 0)) - lerp(ear, mo, .5), u); mid = lerp(A, B, .5) - nrm(up) * .85; dr_ = nrm(B - A); a.grip("R", lerp(V3(-3.2, 5.5, 2.4), mid, g) if t < .48 else mid, tuple(dr_), tuple(nrm(-up + V3(-.2, .15, .35))), (1, -.6, -.1), world=True)
    wpt(a, "L", V3(4.4, y + .55, .2), (1, -.4, -.3), (-.55, -.12, .80), (.05, 1, .12), 16 + 40 * ease(t, 1.1, 1.3), 5); T = start(40) + t; e = dict(lid=lerp(.40, .16, u), knit=lerp(.2, .95, u), brow=-.03 * u, look=(lerp(-.3, .15, u), lerp(-.5, 0, u)), open=(.03 + .16 * abs(math.sin(t * 13)) * (t > .85)), teeth=.6 * u, smile=-.55 * u, sneer=.35 * u)
    s = t / dur(40); cam = Cam((-1.6 + 1.5 * s, 5.0, 17.4 - 2.4 * s), (-.3, 3.1 + .4 * s, -2), 50, roll=-2 + 3 * s)
    def ring_(im, cam): return bell(im, cam, pc + V3(0, 4.4, 0), t) if t < .5 else im
    return scene(office(), cam, [Who("mark2", a, e, t, group="d", grade=ROOM_G), O(table(-1.2, y, 34, 9), group="d"), O(phone(pc), group="d"), O(handset(A, B, .9, up), group="d"), O(cord(pc + V3(1.2, .6, .6), B + V3(0, -.3, 0), 1.6), group="d")], t, 16, .95, post=ring_)
def bell(im, cam, p, t):
    """Little arcs off a ringing telephone."""
    cv = np.ascontiguousarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); q = cam.proj(np.asarray(p, float)[None])[0]; k = cam.f / q[2]
    for sd in (-1, 1):
        for i in range(3): r = k * (2.7 + .55 * i + .25 * math.sin(t * 40 + i)); a0 = 0 if sd > 0 else 180; [cv2.ellipse(cv, (int(q[0]), int(q[1] + .4 * k)), (int(r), int(r)), 0, a0 - 24 - 48 * sd, a0 + 24 - 48 * sd, col, w, cv2.LINE_AA) for col, w in (((20, 14, 22), int(k * .30)), (tuple(int(v) for v in bgr("#ffe2a0")), int(k * .15)))]
    return cv.astype(np.float32) / 255

# ---------------------------------------------------------------- 41 "He runs."
@shot(41)
def s41(t, c):
    v = 26.; it = []; L = run(actor("lustig"), v * t, 1.4, -30, -2, lean=20, head=(30, 0, 0), phase=.1, arms="L"); L.p.solve(); br_ = L.p.at("head", (-1.3, 1.5, 1.2)); wpt(L, "R", br_ + V3(-.5, .1, .5), (1, -.3, 0), (.80, .30, -.45), (-.35, .85, .35), (18, 24, 32, 40), 5, (14, 12)); it.append(Who("lustig", L, dict(lid=1.1, open=0.), t, grade=(.74, .70, .92), shod=True))
    for k, x, z, ph in (("agent", -5.6, -45, .35), ("agent2", 6.6, -50, .8)): a = run(actor(k), v * t, x, z, 1, lean=17, phase=ph, head=(-10, 0, 0)); it.append(Who(k, a, dict(lid=.22, knit=.9, brow=-.02, smile=-.5, open=0., look=(.1, .1), sweat=.4), t, grade=(.70, .68, .92), shod=True))
    s = t / dur(41); cam = Cam((-1.6 + 1.0 * s, 2.8, 14 + .62 * v * t) + jitter(t, (.1, .33, .56, .8), .12), (.4, 1.9, -12 + .62 * v * t), 54, roll=3 - 5 * s); return scene(street("night"), cam, it, t, 40, .8, NIGHT_, SHD, post=lambda im, cam: dust(im, cam, [(1.4 + .8 * (-1) ** i, -30 + v * (.05 + .19 * i) - 1, t - (.05 + .19 * i), i) for i in range(5)], "#8d86b8"))

# ---------------------------------------------------------------- 42 "They got him / in the end."
@shot(42)
def s42(t, c):
    th = .52; br, dr = breathe(t); a = Act(actor("lustig"), 0, -1.0, 0); a.torso(br, .3 + dr, 0, (0, 0, 0), (7, 0, 0), (47, 0, -3)); a.stand(); a.p.solve(); mid = V3(0, -.6, 4.6); 
    for S, sx in (("L", 1), ("R", -1)): wpt(a, S, mid + V3(sx * 1.15, 0, -.4), (1, -.6, -.4), (-.22 * sx, -.45, .86), (.35 * sx, .84, .40), 34, 2)
    a.p.solve(); Wd = {S: a.p.P["wrist." + S] + nrm(a.p.P["wrist." + S] - a.p.P["lowerarm01." + S]) * -.25 for S in "LR"}; ax = {S: nrm(a.p.P["wrist." + S] - a.p.P["lowerarm01." + S]) for S in "LR"}; it = [Who("lustig", a, dict(lid=1.1, open=0), t, group="l", grade=(.88, .88, 1.02)), O(cuffs((Wd["L"], ax["L"]), (Wd["R"], ax["R"])), group="l")]
    for k, sx in (("agent", -1), ("agent2", 1)):
        g = Act(actor(k), sx * 5.0, -3.4, -sx * 12); g.torso(0, dr, 0, (0, 0, 0), (0, 0, 0), (0, sx * 4, 0)); S = "L" if sx < 0 else "R"; el = a.p.P["lowerarm01." + ("R" if sx < 0 else "L")]; up = a.p.P["upperarm01." + ("R" if sx < 0 else "L")]; wpt(g, S, up + V3(sx * .95, 1.45, -.5), (1, -.6, -.2), (-sx * .42, -.12, .90), (-sx * .05, .98, .15), 30, 4); rest(g, "R" if S == "L" else "L"); g.stand(); it.append(Who(k, g, dict(lid=.4, knit=.5, smile=-.2, look=(-.4 * sx, -.1)), t, group="l", grade=(.86, .86, 1.0)))
    x = 15 * max(0., (th - t) / .22) if t < th else 0.; t > th - .22 and it.append(O(bars(-8.6 + x, 8.6 + x, G - 2, 15, 8, 6, .28), z=5, grade=(.8, .85, 1.0))); s = t / dur(42); j = jitter(t, (th,), .22); cam = Cam(V3(-.8 + 1.2 * s, 5.4, 20.5 - 1.6 * s) + j, V3(0, 3.5, 0) + j, 46, roll=1.5 - 2 * s); return scene(cell(), cam, it, t, 21, .9, (.2, .9, .4))

# ---------------------------------------------------------------- 43 "Counterfeiting."
@shot(43)
def s43(t, c):
    r = np.random.default_rng(6); it = []; tx = note_tex("buck"); th_, tw_ = tx.shape; big = np.full((th_ * 4 + 100, tw_ * 2 + 60), ID["paper_l"]); [big.__setitem__((slice(20 + i * (th_ + 20), 20 + i * (th_ + 20) + th_), slice(20 + q * (tw_ + 20), 20 + q * (tw_ + 20) + tw_)), tx) for i in range(4) for q in range(2)]; it.append(O(sheet(big, V3(-1.0, .05, -1.6), lie(-7), 9.6, wave=.02), z=26)); it.append(O(bundle(V3(-3.6, .35, 6.0), lie(18), 1.0, "buck"), z=16)); u = pop(t, .05, .40); p = lerp(V3(1.0, .10, 1.2), V3(.2, 3.0, 2.8), u); R = lie(-7) if u <= 0 else rot(Y, -7 + 6 * u) @ rot(X, -90 + 52 * u) @ rot(Z, 5 * math.sin(t * 7) * u); w = 4.5; g = p + R @ V3(w / 2 - .25, -.2, .05); a = reach("lustig", "R", V3(4, 2.6, 3.5), (1, 0, .6), 5.6, 2.6); pinch(a, "R", g, tuple(R @ nrm(V3(-.86, .35, -.2))), tuple(R @ nrm(V3(.25, .35, .9))), (1, -.3, .2), (28, 36, 46, 52), (18, 16)); it += [O(sheet(tx, p, R, w, curl=.25 * u, wave=.10 * u, back="buck_l"), group="h"), Who("lustig", a, {}, t, group="h", wear=False, hatted=False)]
    s = t / dur(43); cam = Cam((1.0 - .7 * s, 17.4 - 1.4 * s, 9.4), (.1, .5, .1), 47, roll=3 - 3 * s); return top_scene("wood", cam, it, t, tint=dict(pool=(0, 0, 13.), low=.24), post=lambda im, cam: twinkle(im, cam, [(p + R @ V3(-1.6, .6, .1), .52)], t))

# ---------------------------------------------------------------- a prison bed
def bed(x=0., z=-14., w=20., d=8.4, y=-3.2):
    """An iron bed, its head on the left."""
    o = [box((x, y - .9, z), (w, 1.8, d), "linen_d", name="prop", n=2), box((x, y - 2.0, z), (w + .4, .5, d + .3), "coal", name="prop")]
    for sx, h in ((-1, 5.4), (1, 3.4)):
        X_ = x + sx * (w / 2 + .3); o += [tube([(X_, G, z + s * d / 2), (X_, y + h, z + s * d / 2)], .32, "silver_d", "prop", 10) for s in (-1, 1)] + [tube([(X_, y + q, z - d / 2), (X_, y + q, z + d / 2)], .24, "silver_d", "prop", 10) for q in (h, h * .45)] + [tube([(X_, y - 1.6, z + s * d / 6), (X_, y + h, z + s * d / 6)], .16, "silver_d", "prop", 8) for s in (-1, 0, 1)]
    return o
def pillow(x, y, z): return loft([(x - .1, y, z - 2.7), (x, y + .1, z - 2.2), (x, y + .15, z), (x, y + .1, z + 2.2), (x - .1, y, z + 2.7)], [.5, 1.9, 2.1, 1.9, .5], [.2, .75, .85, .75, .2], "linen", 28)
def blanket(x0, x1, y, z, lump=0., br=0.):
    """A grey blanket over someone lying down, tucked at the foot. br: breathing."""
    n, m = 36, 24; V = []
    for i in range(n + 1):
        u = i / n; x = x0 + (x1 - x0) * u; hh = lump * (1.95 * math.exp(-((u - .14) / .22) ** 2) * (1 + br) + 1.35 * math.exp(-((u - .55) / .20) ** 2) + 1.5 * math.exp(-((u - .90) / .06) ** 2) + .55) * (1 - ease(u, .95, 1.0) * .8)
        for j in range(m + 1): q = (j / m - .5) * 2; a = abs(q); inn = min(1, a / .74); yy = y + .12 + hh * (1 - inn ** 2.4) if a < .74 else y + .12 - (a - .74) / .26 * 2.3; zz = z + np.sign(q) * (4.35 * inn + (0 if a < .74 else .12)); V.append((x + .10 * math.sin(q * 9 + u * 4) * (a > .7), yy + .05 * math.sin(u * 21 + q * 5), zz))
    k = m + 1; Q = [[i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j] for i in range(n) for j in range(m)]; T = tris(Q); me = Mesh(np.array(V, float), T, np.full(len(T), ID["blank"]), "sheet"); f = np.cross(me.V[T[:, 1]] - me.V[T[:, 0]], me.V[T[:, 2]] - me.V[T[:, 0]]); me.T = T if f[len(T) // 2, 1] > 0 else T[:, ::-1]; me.A = np.array([(i / n, j / m, 0) for i in range(n + 1) for j in range(m + 1)], float); me.paint = lambda a: np.where((np.abs(a[:, 0] - .06) < .022) | (np.abs(a[:, 0] - .14) < .012), ID["blank_l"], ID["blank"]); me.edges = []; return me
colour("blank", "#6f7690"); colour("blank_d", "#4a5170"); colour("blank_l", "#c4c8d8")
COLD = (.78, .82, 1.04)
# ---------------------------------------------------------------- 44 "Prison hospital. / He died there."
@shot(44)
def s44(t, c):
    y = -3.2; z = -13.; x = -.5; st = ease(t, 1.15, 1.75); br = .07 * math.sin(t * 2.6) * (1 - st); F = np.stack([V3(0, 0, -1), V3(-1, 0, 0), V3(0, 1, 0)], 1); a = Act(actor("patient"), 0, 0, 0, 0, R=F); hy = a.b.head["root"][1]; a.o = V3(0, 0, 0); a.torso(0, 0, 0, (0, 0, 0), (0, 0, 0), (-4, 74, 0)); rt = a.b.solve(a.p.G, a.p.root)[1]["root"]; d = V3(x - 1.9, y + .45, z) - rt; a.p.root = np.asarray(a.p.root, float) + d; a.sh = a.b.solve(a.p.G, a.p.root)[1]
    for S in "LR": h = a.sh["upperleg01." + S]; a.p.leg(S, h + V3((a.Lt + a.Ls) * .985, -.1, 0), V3(0, 1, 0), F)
    h = a.shoulder("R"); wpt(a, "R", lerp(h + V3(4.2, 1.0, .1), h + V3(3.0, -3.3, 2.7), st), (0, .3, 1), lerp((.8, .1, -.4), (.15, -.97, .15), st), lerp((0, 1, .2), (.3, .1, .95), st), lerp(24, 34, st), 3); h = a.shoulder("L"); wpt(a, "L", h + V3(4.6, .2, .4), (0, .4, -1), (.9, 0, .2), (0, 1, 0), 24)
    it = [O(bed(x, z, 21, 8.4, y), group="b", grade=COLD), O(pillow(x - 8.3, y + .75, z), group="b", grade=COLD), Who("patient", a, dict(lid=1.1, open=0), t, group="b", hatted=False, wear=False, grade=(.80, .82, 1.0)), O(blanket(x - 4.6, x + 10.2, y, z, 1.15, br), group="b", grade=COLD)]
    s = t / dur(44); cam = Cam((-3.5 + 2.0 * s, 4.6 + .6 * s, 15.5 - 2.5 * s), (-4.0, .9, -13), 48, roll=-1.5 + 1.5 * s); return scene(cell(), cam, it + [O(bars(-13.2, 8.4, G - 3, 20, 7, 4), z=6, blur=2.2, grade=(.62, .66, .92), shadow=False)], t, 28, .55, (.2, .9, .4), post=lambda im, cam: im * (1 - st * np.array([.18, .30, .34], np.float32)))

# ---------------------------------------------------------------- 45 "1947."
@functools.lru_cache(None)
def cal_tex():
    f = Leaf(900, 1150, "paper_l"); f.rect((0, 0, 900, 360), "stamp"); f.text((450, 180), "1947", 300, "paper_l", SERIFB); f.text((450, 440), "MARCH", 110, "inkk", SERIFB, sp=10); f.line([(60, 510), (840, 510)], "inkk", 5); d = 1
    for r_ in range(6):
        for q in range(7):
            if (r_ == 0 and q < 6) or d > 31: continue
            X_, Y_ = 110 + q * 113, 575 + r_ * 98; f.text((X_, Y_), str(d), 58, "stamp" if q == 0 else "inkk", SERIFB); d == 11 and f.oval((X_ - 52, Y_ - 46, X_ + 52, Y_ + 46), None, "stamp", 8); d += 1
    return f.done()
@shot(45)
def s45(t, c):
    y = -3.2; z = -15.; s = t / dur(45); k = ease(s) * .5 + s * .5; sw = 2.2 * math.sin(t * 2.2); R = rot(Z, sw); at = V3(4.6, 13.6, -25.5); it = [O(sheet(cal_tex(), at + R @ V3(0, -5.4, 0), R, 8.4), z=60, grade=COLD), O([tube([at + V3(0, .35, .1), at + V3(0, .35, .7)], .22, "silver_d", "prop", 8)], z=59, shadow=False), O(bed(-1.5, z, 21, 8.4, y), group="b", grade=COLD), O(pillow(-9.8, y + .75, z), group="b", grade=COLD), O(blanket(-6.8, 9.2, y, z, .06, 0), group="b", grade=COLD)]
    cam = Cam((3.0 - .8 * k, 3.4 + .8 * k, 14 - 5.5 * k), (1.8 + 1.4 * k, 3.6 + 1.8 * k, -22), 52, roll=1.5 - 1.5 * s); return scene(cell(), cam, it, t, 36, .45, (.2, .9, .4), post=beam)
def beam(im, cam):
    """Moonlight through the bars, lying across the wall and the bed."""
    q = cam.proj(np.array([(-7.4, 17.5, -25.8), (-.6, 17.5, -25.8), (7, -3, -13), (-3, -3, -13)])); m = np.zeros((H // 4, W // 4), np.float32); cv2.fillPoly(m, [np.round(q[:, :2] / 4).astype(np.int32)], .16, cv2.LINE_AA); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 7), (W, H))[..., None]; return np.clip(im + m * np.array([1.0, .86, .70], np.float32), 0, 1)

# ---------------------------------------------------------------- 46 "His death certificate. / Under Occupation, / one line."   47 "Apprentice salesman."
CW, CH = 8.6, 8.6 * 1900 / 1500; CERT = lie(0); ORG = lambda: V3((OCC[0] - .5) * CW, .12, (OCC[1] - .5) * CH)
def certificate(marks=None): return O(sheet(death_tex(), V3(0, .08, 0), CERT, CW), marks=marks, z=26)
def clerk(nib, lean, t): a = reach("reed", "R", nib + V3(1.2, 1.0, .5), (1, 0, .20), 4.7, 1.2, 0, 79); pinch(a, "R", nib + lean * 1.35, (-.60, -.55, -.58), (-.15, .80, -.45), (1, -.2, .3), (34, 40, 56, 64), (24, 26)); return a
@shot(46)
def s46(t, c):
    u = ease(t, 1.02, 2.10); v = ease(t, 2.45, 3.15); o = ORG(); s = t / dur(46); cam = Cam(lerp((1.0 - .8 * min(1, t), 18.0 - .8 * min(1.2, t), 7.4), (.30, 16.0 - .9 * v, o[2] + 8.2), u), lerp((.0, 0, .3), (.15, 0, o[2] + .35), u), 47, roll=lerp(-3, 0, u)); lean = nrm(V3(.42, 1, .62)); nib = lerp(o + V3(9.5, 3.5, 6), o + V3(.1, .30, -.1), v); a = clerk(nib, lean, t); it = [certificate()]
    if v > 0: it += [Who("reed", a, {}, t, group="h", hatted=False, wear=False), O(pen_mesh(nib, lean, .9), group="h")]
    return top_scene("wood", cam, it, t, 15)
@shot(47)
def s47(t, c):
    o = ORG(); st, L = written("Apprentice salesman", 1.0); k = 6.0 / L; st = [q * k for q in st]; u = float(np.clip((t - .02) / 1.16, 0, 1)); drawn, p = along(st, u); up = 1.6 * ease(t, 1.20, 1.45); lean = nrm(V3(.42, 1, .62) + .03 * V3(math.sin(t * 40), 0, 0)); nib = o + CERT @ V3(p[0], p[1], .03) + V3(1.2 * up, .9 * up, 1.0 * up); a = clerk(nib, lean, t); s = t / dur(47)
    cam = Cam((.30 + .2 * s, 15.1 - .8 * s, o[2] + 8.2 - .4 * s), (.15 + .15 * s, 0, o[2] + .35), 47); return top_scene("wood", cam, [certificate(nib_ink(drawn, o, CERT, .03, .072)), Who("reed", a, {}, t, group="h", hatted=False, wear=False), O(pen_mesh(nib, lean, .9), group="h")], t, 14)
