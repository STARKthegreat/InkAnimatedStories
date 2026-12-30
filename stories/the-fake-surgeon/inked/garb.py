"""Suits, hats, glasses and shoes, taken from this repo's Eiffel Tower and marathon films, and small things to build props with."""
import functools, copy
from inkedkit import *
from inkedkit.draw import prep, waist, liner
from inkedkit.mh import euler
from inkedkit.people import lr, sstep
from inkedkit.ink3d import Mesh, tris, catmull

for k, v in dict(teal="#1f6468", teal_d="#143f47", teal_l="#2f8184", pearl="#8d8aa0", pearl_d="#5d5a74", pearl_l="#aaa7ba", ink_b="#1d1722", wine="#7d2338", wine_d="#4f1427", navy="#2c3f69", navy_d="#1a2745", moss="#69703a", moss_d="#434a25", brown="#7a4a2c", brown_d="#4e2c1c", camel="#c2924f", camel_d="#8c6230", coal="#3b3743", coal_d="#231f2b",
                 linen="#f4ead6", linen_d="#cfc0a6", scarlet="#c22a30", scarlet_d="#85172a", brass="#e2a73a", brass_d="#a46c22", silver="#cfd3dd", silver_d="#8c92a6", straw="#e5c06d", straw_d="#a87a35", glove="#efe6d6", glove_d="#bfb19c", greyhair="#a7a2a5", grey_d="#726d73", ginger="#b1552a", ginger_d="#74331a", sandy="#c79a55", felt="#2c2733", felt_d="#16121c", visor="#3f8a57", shade_="#2a1b33").items(): colour(k, v)
DARK = dict(teal="teal_d", pearl="pearl_d", wine="wine_d", navy="navy_d", moss="moss_d", brown="brown_d", camel="camel_d", coal="coal_d", linen="linen_d")
TICKC = dict(teal="#0d2a30", pearl="#45425a", wine="#33091a", navy="#101a34", moss="#2c3118", brown="#33180e", camel="#6b4720", coal="#141018", linen="#a5967c")
THIN = {"mouth/mouth-lowerlip-volume-decr": .35, "mouth/mouth-lowerlip-height-decr": .35, "mouth/mouth-upperlip-volume-decr": .3}
CAU, UNI = "macrodetails/caucasian-male-", "macrodetails/universal-male-"
def skin(h, l, lip): return dict(skin=h, skin_l=l, skin_d="#8a4a34", lip=lip, lipf=lip)
def T_(face=8): return [("hands", 26, 60, .10, "#7b3b24"), ("face", face, 80, .05, "#8a4a30")]
def moustache(kind, col="hair"):
    def f(pen):
        y, w = pen.mouth + .10, pen.mouthw
        for s in (-1, 1):
            if kind == "bushy": P = [(0, y + .10), (.45 * w * s, y + .135), (1.0 * w * s, y + .06), (1.42 * w * s, y - .07), (1.50 * w * s, y - .16), (1.18 * w * s, y - .13), (.80 * w * s, y - .06), (.40 * w * s, y - .035), (0, y - .02)]
            elif kind == "waxed": P = [(0, y + .06), (.5 * w * s, y + .08), (1.05 * w * s, y + .02), (1.42 * w * s, y + .07), (1.66 * w * s, y + .20), (1.50 * w * s, y + .02), (1.10 * w * s, y - .05), (.5 * w * s, y - .01), (0, y)]
            elif kind == "pencil": P = [(.03 * s, y + .035), (.5 * w * s, y + .045), (1.05 * w * s, y - .02), (1.0 * w * s, y - .04), (.5 * w * s, y + .010), (.03 * s, y + .005)]
            elif kind == "tooth": P = [(0, y + .10), (.36 * w * s, y + .10), (.42 * w * s, y - .02), (0, y - .02)]
            else: P = [(0, y + .11), (.55 * w * s, y + .14), (1.15 * w * s, y + .02), (1.45 * w * s, y - .26), (1.30 * w * s, y - .44), (1.02 * w * s, y - .22), (.6 * w * s, y - .07), (0, y - .02)]
            pen.fill(P, col); pen.line(P[1:-1] if kind != "pencil" else P, .5, t=4)
            if kind in ("bushy", "walrus"):
                for a in (.25, .55, .85): pen.line([(a * w * s, y + .085 - .05 * a), ((a + .16) * w * s, y - .02 - .09 * a)], .4, col=bgr("#6f6068") if col == "hair" else INKC, t=4)
    return f
def jacket(hem, sleeve, high=.75):
    """Everything from the hips to the root of the neck, and the arms."""
    return lambda r: (r.head < .25) & (r.y > r.b.head["root"][1] + hem + .04 * r.noise) & (r.y < r.b.head["neck01"][1] + high) & ((r.arm < .5) | (r.along("upperarm01", "wrist") < sleeve + .01 * r.noise))
def suit(kind, col, vest=None, tie=None, square=None, buttons="brass", lapel=None, double=False, plain=False, stripe=None, cuff="linen"):
    """A jacket with lapels, shirt front, waistcoat, buttons and cuffs. tie: a colour for a long tie, None leaves the neck to a bow tie."""
    dk = DARK[col]; lp = lapel or dk
    def paint(a):
        x, y, z = a[:, 0], a[:, 1], a[:, 2]; h = body(kind).head; ny, ry = h["neck01"][1], h["root"][1]; arm = np.abs(x) > np.abs(h["upperarm01.L"][0]) + .15; f = (z > .1) & ~arm; id = np.full(len(a), ID[col]); y0 = ry + 1.25; u = np.clip((y - y0) / (ny - y0), 0, 1.2)
        if stripe is not None: id[np.abs(((x + z * .25) / .42) % 1 - .5) < .07] = ID[stripe]
        if not plain:
            w = 1.02 * np.clip(u, 0, 1) ** .85; id[~arm & (y > ny + .30)] = ID["linen"]; lw = .52 * np.clip(u * 2.2, 0, 1) * np.clip((1.12 - u) * 6, .25, 1); v = f & (y > y0); id[v & (np.abs(x) < w + lw)] = ID[lp]; id[v & (np.abs(x) < w)] = ID["linen"]
            if vest: id[v & (np.abs(x) < w) & (np.abs(x) > (u - .30) * 1.45)] = ID[vest]; vb = v & (np.abs(x) < .075) & (np.abs(((y - y0) / .55) % 1 - .5) < .14) & (u < .31); id[vb] = ID[buttons]
            if tie: id[v & (np.abs(x) < .13 + .09 * np.sin(np.pi * np.clip((u - .25) / .8, 0, 1))) & (u > (.29 if vest else .02))] = ID[tie]
            id[f & (y <= y0) & (np.abs(x) < .035)] = ID["shade_"]
            for i in range(2): id[f & (np.hypot(x - (.32 if double else 0) - .0, y - (y0 - .25 - i * .85)) < .135)] = ID[buttons]; (double and id.__setitem__(f & (np.hypot(x + .32, y - (y0 - .25 - i * .85)) < .135), ID[buttons]))
        else:
            id[f & (np.abs(x) < .035)] = ID["shade_"]
            for i in range(6): id[f & (np.hypot(x - .02, y - (ny - .55 - i * .95)) < .13)] = ID[buttons]
            id[(y > ny - .12) & ~arm] = ID[dk]
        px, py = 1.32, ny - 2.15; id[f & (np.abs(x - px) < .42) & (np.abs(y - py) < .05)] = ID[dk]
        if square: id[f & (np.abs(x - px) < .34) & (y > py) & (y < py + .42 - .3 * np.abs(((x - px) / .34 * 1.5) % 1 - .5))] = ID[square]
        for s in (-1, 1): id[f & (np.abs(x - s * 1.45) < .55) & (np.abs(y - (ry + .15)) < .055)] = ID[dk]
        for S, m in (("L", x > 0), ("R", x < 0)):
            A, B = h["upperarm01." + S], h["wrist." + S]; d = B - A; t = ((a - A) @ d) / (d @ d); id[m & arm & (t > .905)] = ID[cuff]; g = m & arm & (t > .84) & (t < .90); id[g & (np.abs(((t - .84) / .03) % 1 - .5) < .22) & (z < h["wrist." + S][2] - .1)] = ID[buttons]
        return id
    e = [lp, "linen", "shade_", buttons, dk] + [q for q in (vest, tie, square) if q]; return grown(jacket(-.85, .955, .75), col, off=.24, paint=paint, edges=list(dict.fromkeys(e)), folds=46, tick=TICKC[col], name="jacket")
def collar(col="linen", top=.52, off=.13): return grown(lambda r: (r.head + r.neck > .30) & (r.y > r.b.head["neck01"][1] - .10) & (r.y < r.b.head["neck01"][1] + top + .22 * np.clip(-r.z, -.3, .8)) & (r.head < .75), col, off=off, folds=0, drape=6, smooth=False, name="collar")
def gloves(col="glove"): return grown(lambda r: (r.arm > .5) & (r.along("upperarm01", "wrist") > .93), col, off=.045, folds=10, tick="#9a8a74", tl=.12, drape=1, name="glove")
def pants(col, **k): return trousers(col, leg=.955, off=.20, tick=TICKC[col], folds=30, **k)
@functools.lru_cache(None)
def _skull(kind):
    """How big a hat this head takes: scale across, up and along, how far back it sits, and how high the band is."""
    D = prep(kind); u = np.unique(D["T"]); u = u[D["parts"]["head"][u] > .5]; q = D["R"][u] - D["hc"]; hs = D["hs"]; y0 = 0.; b = q[q[:, 1] > .92 * hs]; f, k = b[:, 2].max(), b[:, 2].min()
    g_ = .20 if kind == 'judge' else .09; return (np.abs(b[:, 0]).max() + g_) / (.87 * .97), q[:, 1].max() - .92 * hs + .14, ((f - k) / 2 + g_) / (.87 * 1.10), (f + k) / 2, .92 * hs - 1.
CROWN = dict(officer=[(.87, 1.0), (.875, 1.10), (.88, 1.24), (1.02, 1.36), (1.17, 1.48), (1.19, 1.55), (1.06, 1.62), (.55, 1.67), (.01, 1.68)], bowler=[(.87, 1.0), (.885, 1.12), (.90, 1.30), (.89, 1.52), (.82, 1.74), (.66, 1.92), (.42, 2.02), (.18, 2.06), (.01, 2.07)], homburg=[(.87, 1.0), (.875, 1.14), (.87, 1.34), (.85, 1.58), (.80, 1.82), (.72, 1.98), (.55, 2.06), (.30, 2.03), (.01, 1.99)], top=[(.87, 1.0), (.86, 1.2), (.85, 1.6), (.86, 2.1), (.90, 2.55), (.90, 2.62), (.85, 2.65), (.4, 2.66), (.01, 2.66)],
             boater=[(.87, 1.0), (.87, 1.12), (.87, 1.30), (.87, 1.46), (.85, 1.53), (.78, 1.55), (.4, 1.56), (.01, 1.56)], cap=[(.86, .98), (.93, 1.06), (1.06, 1.20), (1.12, 1.34), (1.02, 1.50), (.74, 1.62), (.38, 1.68), (.01, 1.69)], kepi=[(.87, 1.0), (.865, 1.12), (.85, 1.30), (.82, 1.52), (.80, 1.68), (.77, 1.72), (.4, 1.70), (.01, 1.69)], visor=[(.88, .98), (.89, 1.06), (.89, 1.18), (.885, 1.22)], pill=[(.80, 1.02), (.80, 1.2), (.80, 1.42), (.77, 1.47), (.4, 1.48), (.01, 1.48)])
BRIM = dict(officer=(.46, None), bowler=(.40, .20), homburg=(.46, .13), top=(.40, .20), boater=(.44, 0.), cap=(.52, None), kepi=(.44, None), visor=(.80, None))
def hat(p=None, kind="bowler", col="ink_b", band="teal_d", at=(0, 0, 0), R=np.eye(3), k=1., tip=(0, 0, 0), y=0.):
    """A hat. On a head when given a pose p, else lying at `at` with its brim there."""
    if p is not None: sx, need, sz, zo, y0 = _skull(p.b.kind); c = CROWN[kind][-1][1] - 1.; sy = 1. if kind == "visor" else float(np.clip(need / c, 1.12 if kind == 'bowler' else .92, 1.5)); y += 0 if kind == "visor" else max(0, need - sy * c); Rh = p.Rg["head"] @ euler(*tip); o0 = p.P["head"]; put_ = lambda V: ((np.asarray(V) - [0, 1., 0]) * [sx, sy, sz] + [0, 1. + y + y0, zo]) @ Rh.T + o0
    else: put_ = lambda V: k * (np.asarray(V, float) - [0, 1., 0]) @ np.asarray(R).T + np.asarray(at, float)
    n = 56; th = np.linspace(0, 2 * np.pi, n, endpoint=False); ring = np.c_[np.sin(th) * .97, np.zeros(n), np.cos(th) * 1.10]; prof = CROWN[kind]; V, A, Q = [], [], []
    for r, h in prof:
        q = ring * r; f = np.clip((h - 1.5) / .5, 0, 1) if kind == "homburg" else 0.
        if kind == "homburg": pinch = .13 * f * np.exp(-((np.abs(np.sin(th)) - .75) / .34) ** 2) * (np.cos(th) > .1); q[:, 0] *= 1 - pinch; q[:, 1] = h - .24 * f * np.exp(-(q[:, 0] / .24) ** 2)
        elif kind == "cap": q[:, 1] = h - .10 * np.cos(th) * (h - .98) / .7; q[:, 2] += .16 * np.clip((h - 1.0) / .3, 0, 1)
        elif kind == "kepi": q[:, 1] = h - .13 * np.cos(th) * (h - 1.) / .7; q[:, 2] += .08 * (h - 1.) / .7
        else: q[:, 1] = h
        V.append(q); A += [(0, h, a) for a in th]
    for j in range(len(prof) - 1): Q += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    cr = Mesh(put_(np.vstack(V)), tris(Q), np.full(2 * len(Q), ID[col]), "hat"); cr.A = np.array(A); bh = dict(bowler=1.25, homburg=1.27, top=1.30, boater=1.28, kepi=1.17, officer=1.25, visor=1.3).get(kind, 0); cr.paint = lambda a: np.where(a[:, 1] < bh, ID[band], ID[col]); cr.edges = [ID[band]]; o = [cr]
    if kind in BRIM:
        W_, curl = BRIM[kind]; m = 6; B, Q = [], []; front = curl is None; keep = np.cos(th) > (.10 if kind != "visor" else -.15)
        for side, dy in ((0, .030), (1, -.030)):
            for j in range(m):
                u = j / (m - 1)
                if front: q = ring * (.85 + W_ * u * np.clip((np.cos(th) - .02) * 1.5, 0, 1) ** .6)[:, None]; q[:, 1] = 1.02 + dy - (.30 if kind != "visor" else .34) * u * np.clip(np.cos(th), 0, 1)
                else: q = ring * (.84 + W_ * u); q[:, 1] = 1.02 + dy + curl * u ** 1.6 * (np.sin(th) ** 2 * (1.35 if kind in ("bowler", "top") else 1.1) - .30 * np.cos(th) ** 2) - (.07 * u * np.cos(th) if kind == "homburg" else 0)
                B.append(q)
        for j in range(m - 1): Q += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i][::-1] for i in range(n)]; Q += [[(m + j) * n + i, (m + j) * n + (i + 1) % n, (m + j + 1) * n + (i + 1) % n, (m + j + 1) * n + i] for i in range(n)]
        Q += [[(m - 1) * n + i, (m - 1) * n + (i + 1) % n, (2 * m - 1) * n + (i + 1) % n, (2 * m - 1) * n + i] for i in range(n)]; q1 = np.array(Q)
        if front: q1 = q1[keep[q1 % n].all(1)]
        c2 = dict(kepi="ink_b", officer="ink_b", cap=band).get(kind, col); o.append(Mesh(put_(np.vstack(B)), tris(q1), np.full(2 * len(q1), ID[c2]), "hat"))
    return o
def head_at(p, x, y, z): s = prep(p.b.kind)["hs"]; return p.at("head", (x * s, y * s, z * s))
@functools.lru_cache(None)
def _eye3(kind, side):
    D = prep(kind); F = PEOPLE[kind]["face"]; hs = D["hs"]; q = np.array([[side * F["x"] * hs + D["hc"][0], F["y"] * hs + D["hc"][1]]]); a = D["an"].cast(q, "z", 1, D["headtri"]); return D["an"].at(D["R"], a)[0] - D["hc"]
def glasses(p, col="brass", r=.30, off=.17, w=.030, slip=0.):
    """Round wire spectacles, standing off the face."""
    k = p.b.kind; hs = prep(k)["hs"]; r = r * hs; o = []; e = [_eye3(k, s) + [0, (-.02 - slip) * hs, (off + .25 * slip) * hs] for s in (-1, 1)]; z = max(q[2] for q in e); W_ = lambda q: p.at("head", q)
    for s, c in zip((-1, 1), e):
        c = np.array([c[0], c[1], z - .02]); th = np.linspace(0, 2 * np.pi, 33); o.append(tube([W_(c + [r * math.cos(t), r * math.sin(t), -.05 * abs(math.cos(t)) * (math.cos(t) * s > 0)]) for t in th], w * hs, col, "ring", 7, cap=False)); o.append(tube([W_(c + [s * r, .04 * hs, -.05]), W_(np.array([s * .98 * hs, c[1] + .06 * hs, .45 * hs])), W_(np.array([s * 1.02 * hs, c[1] + .05 * hs, -.05 * hs]))], w * hs * .8, col, "ring", 6))
    a, b = e; o.append(tube([W_(np.array([a[0] + r, a[1] + .02, z - .02])), W_(np.array([0, a[1] + .09 * hs, z + .03])), W_(np.array([b[0] - r, b[1] + .02, z - .02]))], w * hs, col, "ring", 6)); return o
def bow(p, col="scarlet", k=1., dx=0., tilt=0., dy=0.):
    """A bow tie at the throat."""
    h = p.b.head; c = h["neck01"]; D = prep(p.b.kind); u = np.unique(D["T"]); q = D["R"][u]; m = (np.abs(q[:, 0]) < .2) & (np.abs(q[:, 1] - c[1] - .05) < .15); z = q[m, 2].max() + .36; o = []; R0 = rot(Z, tilt); f = lambda V: p.P["neck01"] + ((np.asarray(V) @ R0.T) * k + [dx, .10 + dy, z - c[2]]) @ p.Rg["spine01"].T
    for s in (-1, 1):
        P = np.array([(.08 * s, 0, 0), (.45 * s, 0, .05), (.85 * s, 0, .02), (1.02 * s, 0, -.03)]); hh = [.13, .27, .42, .40]; V, T = [], []
        for (x, y, zz), a in zip(P, hh): V += [(x, a, zz), (x, a * .3, zz + .13), (x, -a * .3, zz + .13), (x, -a, zz), (x, 0, zz - .10)]
        for i in range(3):
            for j in range(5): a, b = i * 5 + j, i * 5 + (j + 1) % 5; T += [[a, b, b + 5], [a, b + 5, a + 5]] if s > 0 else [[a, b + 5, b], [a, a + 5, b + 5]]
        T += [[15, 16, 17], [15, 17, 18], [15, 18, 19]] if s > 0 else [[15, 17, 16], [15, 18, 17], [15, 19, 18]]; o.append(Mesh(f(V), np.array(T), np.full(len(T), ID[col]), "ring"))
    o.append(tube([f((0, .19, .06)), f((0, 0, .12)), f((0, -.19, .06))], .15 * k, col + "_d" if col + "_d" in ID else col, "ring", 10)); return o
def chain(p):
    """A gold watch chain across the waistcoat."""
    h = p.b.head; D = prep(p.b.kind); u = np.unique(D["T"]); q = D["R"][u]; y = h["root"][1] + 1.65; P = []
    for x, dy in zip(np.linspace(-1.5, 1.5, 9), .42 * np.linspace(-1, 1, 9) ** 2): m = (np.hypot(q[:, 0] - x, q[:, 1] - y - dy) < .3); P.append((x, y + dy, q[m, 2].max() + .40))
    return [tube([p.at("spine05", np.array(a) - h["spine05"]) for a in P], .055, "brass", "ring", 6)]
@functools.lru_cache(None)
def _boot(kind):
    """Which body points make each shoe: a hull round the toes and one round the heel, so no toes show."""
    from scipy.spatial import ConvexHull
    D = prep(kind); R = D["R"]; h = D["b"].head; used = np.zeros(len(R), bool); used[np.unique(D["T"])] = True; o = []
    for S in "LR":
        a = h["foot." + S]; f = used & (D["parts"]["leg" + S] > .5) & (R[:, 1] < a[1] + .55); low = R[:, 1] - GROUND
        for sel in (f & (low < (a[1] - GROUND) * .80), f & (R[:, 2] < a[2] + .75)): i = np.where(sel)[0]; q = ConvexHull(R[i]); T = i[q.simplices]; c = R[i].mean(0); n = np.cross(R[T[:, 1]] - R[T[:, 0]], R[T[:, 2]] - R[T[:, 0]]); fl = np.einsum("ij,ij->i", n, R[T].mean(1) - c) < 0; T[fl] = T[fl][:, ::-1]; u, inv = np.unique(T, return_inverse=True); inv = inv.reshape(-1, 3); o.append((S, u, inv, vnormals(R[u], inv)))
    return o
def shoes3(p, col): V = p.verts(); return [Mesh(V[u] + N @ p.Rg["foot." + S].T * .23, T, np.full(len(T), ID[col]), "ring") for S, u, T, N in _boot(p.b.kind)]

# ---------------------------------------------------------------- building things
def V3(*a): return np.array(a, float)
def rnd(a): return np.abs(np.sin(np.asarray(a) * 127.1 + 3.7) * 43758.5453) % 1
def loft(P, rx, ry, col, n=24, up=Y, name="prop", cap=True):
    P = np.asarray(P, float); m = len(P); rx, ry = (np.broadcast_to(np.asarray(r, float), (m,)) for r in (rx, ry)); d = nrm(np.gradient(P, axis=0)); th = np.linspace(0, 2 * math.pi, n, endpoint=False); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, A = [], []
    for i in range(m): u = nrm(up - d[i] * np.dot(up, d[i])); r = np.cross(u, d[i]); V.append(P[i] + np.sin(th)[:, None] * r * rx[i] + np.cos(th)[:, None] * u * ry[i]); A.append(np.c_[th / (2 * math.pi), np.full(n, s[i]), np.full(n, i)])
    T = tris([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]); V, A = np.concatenate(V), np.concatenate(A)
    if cap:
        for i, sg in ((0, 1), (m - 1, -1)): V = np.vstack([V, P[i]]); A = np.vstack([A, [0, s[i], i]]); c = len(V) - 1; T = np.vstack([T, [[c, i * n + (j + 1) % n, i * n + j][::sg] for j in range(n)]])
    q = Mesh(V, T, np.full(len(T), ID[col]), name); q.A = A; return q
F6 = [((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, -1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0))]
def box(c, size, col, R=np.eye(3), name="prop", taper=1., n=1, paint=None, edges=()):
    """A box round c. A = (u, v, face) with u, v in 0..1; faces: right, left, top, bottom, front, back."""
    s = np.asarray(size, float) / 2; V, T, A = [], [], []; g = np.linspace(-1, 1, n + 1)
    for i, (w, u, v) in enumerate(F6):
        w, u, v = map(np.array, (w, u, v)); b = len(V)
        for e in g:
            for a in g: q = (w + u * a + v * e).astype(float); q = q * [taper if q[1] > 0 else 1, 1, taper if q[1] > 0 else 1]; V.append(q * s); A.append(((a + 1) / 2, (e + 1) / 2, i))
        T += [t for r in range(n) for q in range(n) for t in ((b + r * (n + 1) + q, b + r * (n + 1) + q + 1, b + (r + 1) * (n + 1) + q + 1), (b + r * (n + 1) + q, b + (r + 1) * (n + 1) + q + 1, b + (r + 1) * (n + 1) + q))]
    m = Mesh(np.array(V) @ np.asarray(R).T + c, np.array(T), np.full(len(T), ID[col]), name); m.A = np.array(A, float)
    if paint: m.paint = paint; m.edges = [ID[e] for e in edges]
    return m
def join(ms, name="prop"):
    V, T, M, o = [], [], [], 0
    for m in ms: V.append(m.V); T.append(m.T + o); M.append(m.mat); o += len(m.V)
    return Mesh(np.concatenate(V), np.concatenate(T), np.concatenate(M), name)
def moved(m, R=np.eye(3), at=(0, 0, 0), k=1.): q = copy.copy(m); q.V = (m.V @ np.asarray(R).T) * k + np.asarray(at, float); return q
def placed(ms, R=np.eye(3), at=(0, 0, 0), k=1.): return [moved(m, R, at, k) for m in ms]
def frame_of(n, up): n = nrm(np.asarray(n, float)); u = nrm(np.asarray(up, float) - n * np.dot(up, n)); return np.stack([np.cross(u, n), u, n], 1)
def stubble(R, hc): x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .02 * np.sin(R[:, 0] * 31 + R[:, 2] * 17); u = np.clip((z - .1) / .6, 0, 1); return (y < .12 - .32 * u + j + .06 * (x < .3)) & (z > -.05) & (y > -1.35)
