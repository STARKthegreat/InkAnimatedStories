"""Who is in the story: a major, two soldiers and two farmers. Nobody here is a likeness of a real person."""
import functools
from inkedkit import *
from inkedkit.mh import euler
from inkedkit.people import lr

for n, c in dict(khaki="#a58c55", khaki_d="#6f5c36", khaki_l="#c4ab74", felt="#8c7743", felt_d="#5a4a2c", straw="#dcb55c", straw_d="#8a5a2c", leather="#6f3a22", leather_d="#43201a", brass="#e3b03c", gunmetal="#4d5c73", gunmetal_d="#262b3b", crate="#b98747", crate_d="#704825", paper="#efe5c9", denim="#4c6280", drill="#e9dfc4", drill_d="#c9bb99", blueshirt="#6a9dbd", stub="#a6654a", grey="#9d9790", brown="#5b4030").items(): colour(n, c)

def moustache(kind):
    def f(pen):
        y, w = pen.mouth + .155, pen.mouthw
        for s in (-1, 1):
            if kind == "handlebar": P = [(0, y + .07), (.5 * w * s, y + .10), (1.05 * w * s, y + .015), (1.42 * w * s, y + .03), (1.72 * w * s, y + .17), (1.55 * w * s, y - .055), (1.1 * w * s, y - .10), (.5 * w * s, y - .035), (0, y - .02)]
            else: P = [(0, y + .09), (.55 * w * s, y + .09), (1.05 * w * s, y - .03), (1.12 * w * s, y - .15), (.9 * w * s, y - .11), (.6 * w * s, y - .10), (.3 * w * s, y - .05), (0, y - .06)]
            pen.fill(P, "hair")
    return f
def stubble(R, hc): x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .02 * np.sin(R[:, 0] * 31 + R[:, 2] * 17); u = np.clip((z - .1) / .6, 0, 1); return (y < .12 - .32 * u + j + .06 * (x < .3)) & (z > -.05) & (y > -1.35)

LIPS = {"mouth/mouth-lowerlip-height-decr": .6, "mouth/mouth-lowerlip-volume-decr": .5, "mouth/mouth-upperlip-volume-decr": .5}
person("major", {**LIPS, "macrodetails/caucasian-male-young": 1, "macrodetails/universal-male-young-averagemuscle-averageweight": 1, "torso/torso-vshape-incr": .6, "head/head-rectangular": .7, "chin/chin-width-incr": .6, "chin/chin-height-incr": .5, "chin/chin-prominent-incr": .5, "nose/nose-hump-incr": .5, "nose/nose-scale-vert-incr": .3, **lr("cheek/*-cheek-bones-incr", .7)},
       prop=dict(hand=1.32, foot=1.24, head=(1.24, 1.28, 1.20), neck=.10, legs=1.0), art=moustache("handlebar"), face=dict(x=.335, y=.470, w=.41, h=.135, iris=.100, bg=.095, bt=.085), colours=dict(skin="#d98d62", skin_l="#efb48a", lip="#a8563f", hair="#3a221c"))
person("gunner", {**LIPS, "macrodetails/caucasian-male-young": 1, "macrodetails/universal-male-young-averagemuscle-minweight": 1, "head/head-oval": .6, "head/head-scale-vert-incr": .5, "chin/chin-width-decr": .5, "nose/nose-point-up": .5, "nose/nose-scale-vert-incr": .3, "neck/neck-scale-horiz-decr": .5, **lr("ears/*-ear-scale-incr", 1), **lr("ears/*-ear-wing-incr", 1)},
       prop=dict(hand=1.40, foot=1.34, head=(1.20, 1.36, 1.20), neck=.85, legs=1.06), face=dict(x=.330, y=.480, w=.44, h=.175, iris=.105, bg=.115, bt=.055), colours=dict(skin="#e6a57c", skin_l="#f7c8a2", lip="#b8654c", hair="#b4562a"))
person("sergeant", {**LIPS, "macrodetails/caucasian-male-young": .6, "macrodetails/caucasian-male-old": .4, "macrodetails/universal-male-young-averagemuscle-maxweight": 1, "head/head-round": .6, "head/head-fat-incr": .5, "chin/chin-width-incr": .7, "nose/nose-volume-incr": .8, "nose/nose-scale-horiz-incr": .5, "neck/neck-scale-horiz-incr": .5},
       prop=dict(hand=1.40, foot=1.28, head=(1.28, 1.18, 1.22), legs=.84, sink=.25), art=moustache("brush"), face=dict(x=.350, y=.470, w=.37, h=.118, iris=.095, bg=.085, bt=.105), colours=dict(skin="#cf7a56", skin_l="#ec9f78", lip="#9d4a39", hair="#33211e"))
person("farmer", {**LIPS, "macrodetails/caucasian-male-old": .8, "macrodetails/caucasian-male-young": .2, "macrodetails/universal-male-old-averagemuscle-averageweight": 1, "head/head-square": .7, "chin/chin-width-incr": .7, "chin/chin-height-incr": .4, "nose/nose-hump-incr": .5, "nose/nose-volume-incr": .4, **lr("cheek/*-cheek-bones-incr", .9), **lr("cheek/*-cheek-inner-decr", .5), **lr("ears/*-ear-scale-incr", .7)},
       prop=dict(hand=1.44, foot=1.30, head=(1.32, 1.28, 1.26), legs=.95), beard=stubble, edges=["hair"], wrinkles=3, face=dict(x=.345, y=.470, w=.41, h=.140, iris=.100, cant=-.02, bg=.090, bt=.088), colours=dict(skin="#c4714a", skin_l="#e09a70", lip="#94493a", hair="#9d9790", beard="#b0644a"))
person("farmer2", {**LIPS, "macrodetails/caucasian-male-young": .7, "macrodetails/caucasian-male-old": .3, "macrodetails/universal-male-young-averagemuscle-minweight": 1, "head/head-diamond": .5, "head/head-rectangular": .3, "nose/nose-scale-vert-incr": .6, "nose/nose-point-down": .4, **lr("cheek/*-cheek-bones-incr", 1), **lr("ears/*-ear-wing-incr", .6)},
       prop=dict(hand=1.36, foot=1.28, head=(1.18, 1.28, 1.18), neck=.4, legs=1.02), face=dict(x=.330, y=.475, w=.41, h=.140, iris=.100, bg=.105, bt=.070), colours=dict(skin="#d48a60", skin_l="#ecb088", lip="#a05540", hair="#5b4030"))

# ---------------------------------------------------------------- clothes: painted on the cloth's resting shape
def tunic(kind, strap):
    def paint(a):
        x, y, z = a[:, 0], a[:, 1], a[:, 2]; h = body(kind).head; top, hip = h["neck01"][1], h["root"][1]; f = z > .25; id = np.full(len(a), ID["khaki"]); c = top - 2.0; b = hip + 1.15
        id[y > top - .20 - .25 * f * np.clip(1 - np.abs(x), 0, 1)] = ID["khaki_d"]
        px = np.abs(np.abs(x) - 1.12); pk = f & (px < .56); id[pk & (y < c + .12) & (y > c - .95)] = ID["khaki_l"]; id[pk & (y < c + .30) & (y > c - .10 - .10 * np.cos(px * 5))] = ID["khaki_d"]
        for i in range(4): id[f & (np.hypot(x, y - (top - 1.05 - i * 1.12)) < .13)] = ID["brass"]
        if strap: id[(np.abs((y - (top - .55)) - 1.02 * (x + 1.15) * -1 * np.where(z > 0, 1, .9)) < .30) & (y > b)] = ID["leather"]
        id[np.abs(y - b) < .33] = ID["leather"]; id[f & (np.abs(x) < .40) & (np.abs(y - b) < .40)] = ID["brass"]
        if not strap: id[f & (np.abs(np.abs(x) - 1.35) < .48) & (y - b < .36) & (y - b > -.72)] = ID["leather"]
        return id
    return paint
def soldier(name, strap=False): look(name, name, skirt=False, top=None, clothes=[trousers("khaki_d", leg=.70, tick="#3a2c18"), shoes("leather_d", top=.60, off=.12), shirt("khaki", sleeve=.95, hem=-.55, neck=.12, paint=tunic(name, strap), edges=["khaki_d", "khaki_l", "leather", "brass"], tick="#5a4522")])
soldier("major", True); soldier("gunner"); soldier("sergeant")
def braces(kind, patch):
    def paint(a):
        x, y, z = a[:, 0], a[:, 1], a[:, 2]; h = body(kind).head; top = h["neck01"][1]; base = ID["drill" if patch else "blueshirt"]; id = np.full(len(a), base); f = z > .2; q = 1.02 - .06 * (top - y) if True else 0
        for i in range(5): id[f & (np.hypot(x, y - (top - 1.35 - i * 1.0)) < .085)] = ID["brown"]
        if patch: id[f & (np.abs(x - 1.55) < .42) & (np.abs(y - (top - 3.1)) < .46)] = ID["drill_d"]
        id[np.abs(np.abs(x) - q) < .19] = ID["red_d"] if patch else ID["leather"]; return id
    return paint
def farmhand(name, patch, boot, leg): look(name, name, skirt=False, top=None, clothes=[trousers("denim" if patch else "brown", leg=leg, rise=1.25, tick="#26364c" if patch else "#2c1c16"), shoes(boot, top=.84, off=.12), shirt("drill" if patch else "blueshirt", sleeve=.46, hem=.95, neck=.60, paint=braces(name, patch), edges=["red_d", "leather", "brown", "drill_d"], tick="#8a7a58" if patch else "#2f5a78")])
farmhand("farmer", True, "leather", .93); farmhand("farmer2", False, "leather_d", .93)

# ---------------------------------------------------------------- hats
@functools.lru_cache(None)
def _skull(kind):
    """How big a hat this head takes: scale across, up and along, how far back it sits, and how high the band is."""
    D = prep(kind); u = np.unique(D["T"]); u = u[D["parts"]["head"][u] > .5]; q = D["R"][u] - D["hc"]; y0 = PEOPLE[kind]["hair"] - 1.0 + .02; b = q[q[:, 1] > .98 + y0]; ear = np.abs(b[:, 0]); f, k = b[:, 2].max(), b[:, 2].min()
    return (ear.max() + .07) / (.87 * .97), max(.9, (q[:, 1].max() - 1 - y0 + .10) / .80), ((f - k) / 2 + .07) / (.87 * 1.10), (f + k) / 2 - .03, y0
def hat(p=None, kind="slouch", at=(0, 0, 0), R=np.eye(3), k=1., tip=(0, 0, 0), y=0.):
    """A slouch hat with one side pinned up, or a wide straw one. On a head when given a pose p, else lying at `at` with its brim there."""
    if p is not None:
        sx, sy, sz, zo, y0 = _skull(p.b.kind); y = y + y0 + .07 * (kind == 'straw'); Rh = p.Rg["head"] @ euler(*tip); o0 = p.P["head"]; put_ = lambda V: ((np.asarray(V) - [0, 1., 0]) * [sx, sy, sz] + [0, 1. + y, zo]) @ Rh.T + o0
    else: put_ = lambda V: k * (np.asarray(V, float) - [0, 1., 0]) @ np.asarray(R).T + np.asarray(at, float)
    slouch = kind == "slouch"; n = 56; th = np.linspace(0, 2 * np.pi, n, endpoint=False); col, dk = ("felt", "felt_d") if slouch else ("straw", "straw_d"); ring = np.c_[np.sin(th) * .97, np.zeros(n), np.cos(th) * 1.10]; V, A, Q = [], [], []
    prof = [(.87, 1.0), (.875, 1.10), (.87, 1.30), (.85, 1.55), (.80, 1.80), (.72, 1.96), (.55, 2.03), (.30, 1.99), (.02, 1.95)]
    for j, (r, h) in enumerate(prof):
        f = np.clip((h - 1.5) / .5, 0, 1); q = ring * r; pinch = .15 * f * np.exp(-((np.abs(np.sin(th)) - .75) / .34) ** 2) * (np.cos(th) > .1); q[:, 0] *= 1 - pinch; dent = .24 * f * np.exp(-(q[:, 0] / .26) ** 2) * (.45 + .55 * (np.cos(th) > -.4)); q[:, 1] = h - dent + .05 * f * np.cos(th); V.append(q); A += [(0, h, a) for a in th]
    for j in range(len(prof) - 1): Q += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    cr = Mesh(put_(np.vstack(V)), tris(Q), np.full(2 * len(Q), ID[col]), "hat"); cr.A = np.array(A); band = "red_d" if slouch else "straw_d"; cr.paint = lambda a: np.where(a[:, 1] < 1.29, ID[band], ID[col]); cr.edges = [ID[band]]
    m = 7; B, Q = [], []; W_ = .92 if slouch else 1.12                                       # the brim, two skins so it has an edge
    up = np.exp(-((np.angle(np.exp(1j * (th - math.pi / 2)))) / .62) ** 2) if slouch else np.zeros(n)
    for side, dy in ((0, .035), (1, -.035)):
        for j in range(m):
            u = j / (m - 1); r = .84 + W_ * u; flat = ring * r; flat[:, 1] = 1.02 + dy - (.20 if slouch else .30) * u ** 1.5 * (1 - .4 * np.abs(np.cos(th))) + (.03 * np.sin(3 * th + 1) if not slouch else 0) * u
            stood = ring * (.84 + W_ * .28 * u); stood[:, 1] = 1.02 + dy * .3 + 1.02 * W_ * u; stood[:, 0] += dy; B.append(flat * (1 - up[:, None]) + stood * up[:, None])
    for j in range(m - 1): Q += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i][::-1] for i in range(n)]; Q += [[(m + j) * n + i, (m + j) * n + (i + 1) % n, (m + j + 1) * n + (i + 1) % n, (m + j + 1) * n + i] for i in range(n)]
    Q += [[(m - 1) * n + i, (m - 1) * n + (i + 1) % n, (2 * m - 1) * n + (i + 1) % n, (2 * m - 1) * n + i] for i in range(n)]; q1 = np.array(Q); T = tris(q1); mat = np.where(np.tile(q1.min(1) >= m * n, 2), ID[dk if slouch else col], ID[col]); o = [cr, Mesh(put_(np.vstack(B)), T, mat, "hat")]
    if slouch:                                                   # a rising-sun badge on the pinned side
        c = np.array([(.84 + .92 * .62 * .28) * .97 + .10, 1.0 + .92 * .62, 0]); P = [c]; g = 15
        for i in range(g): a = -.15 * math.pi + 1.3 * math.pi * i / (g - 1); r = .24 if i % 2 == 0 else .15; P.append(c + [.02 * math.sin(a), r * math.sin(a) - .04, r * math.cos(a)])
        o.append(Mesh(put_(P), np.array([[0, i, i + 1] for i in range(1, g)] + [[0, i + 1, i] for i in range(1, g)]), np.full(2 * (g - 1), ID["brass"]), "ring", contour=False))
    return o
HATS = dict(major="slouch", gunner="slouch", sergeant="slouch", farmer="straw", farmer2="straw")

@functools.lru_cache(None)
def _boot(kind):
    """Which body points make each boot: a hull round the toes and one round the heel, so no toes show."""
    from scipy.spatial import ConvexHull
    D = prep(kind); R = D["R"]; h = D["b"].head; used = np.zeros(len(R), bool); used[np.unique(D["T"])] = True; o = []
    for S, sx in (("L", 1), ("R", -1)):
        a = h["foot." + S]; f = used & (D["parts"]["leg" + S] > .5) & (R[:, 1] < a[1] + .55); low = R[:, 1] - GROUND
        for sel in (f & (low < (a[1] - GROUND) * .80), f & (R[:, 2] < a[2] + .75)):
            i = np.where(sel)[0]; q = ConvexHull(R[i]); T = i[q.simplices]; c = R[i].mean(0); n = np.cross(R[T[:, 1]] - R[T[:, 0]], R[T[:, 2]] - R[T[:, 0]]); fl = np.einsum("ij,ij->i", n, R[T].mean(1) - c) < 0; T[fl] = T[fl][:, ::-1]; u, inv = np.unique(T, return_inverse=True); inv = inv.reshape(-1, 3); o.append((u, inv, vnormals(R[u], inv)))
    return o
def boots(p, kind, col):
    V = p.verts(); o = []
    for j, (u, T, N) in enumerate(_boot(kind)): R = p.Rg["foot." + "LLRR"[j]]; o.append(Mesh(V[u] + N @ R.T * (.26 if kind.startswith("farmer") else .13), T, np.full(len(T), ID[col]), "ring"))
    return o
BOOTS = dict(major="leather_d", gunner="leather_d", sergeant="leather_d", farmer="leather", farmer2="leather_d")
class Person(Fig):
    """A Fig lit mostly from the front, so a hat brim shades the brow and not the whole face."""
    def draw(s, cam, *a, **k):
        old = s.sdir
        if old is None: s.sdir = nrm(nrm(cam.pos - s.p.P["head"]) * [1, 0, 1]) * 1.0 + np.array([0, .06, 0]) - .55 * cam.R[0]
        r = Fig.draw(s, cam, *a, **k); s.sdir = old; return r
def who(name, act, ex=None, hatted=True, tip=(0, 0, 0), extra=(), booted=True, **k):
    """A dressed person with a hat on."""
    if not hasattr(act.p, "Rg"): act.p.solve()
    return Person(name, act, ex, extra=([hat(act.p, HATS[name], tip=tip)] if hatted else []) + [boots(act.p, name, BOOTS[name])] * booted + list(extra), **k)
