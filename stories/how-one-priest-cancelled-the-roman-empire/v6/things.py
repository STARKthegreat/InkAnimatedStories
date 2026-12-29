"""Things people touch, ride on or run from: the horse, the two serpents, the ships, weapons and shields, and the small drawn effects."""
import functools, copy
from inkedkit import *
from inkedkit.draw import liner, catmull
from inkedkit.ink3d import Mesh, tris
from inkedkit import mh
G = GROUND

def loft(P, rx, ry, col, n=28, up=Y, sq=1., name="prop", cap=True, th0=0., th1=2 * math.pi, twist=0.):
    """A skin over ellipses strung along a path. A = (angle 0..1 from the top, distance along, step). sq < 1 makes the section boxier."""
    P = np.asarray(P, float); m = len(P); rx, ry = (np.broadcast_to(np.asarray(r, float), (m,)) for r in (rx, ry)); d = nrm(np.gradient(P, axis=0)); full = th1 - th0 > 6.28; th = np.linspace(th0, th1, n, endpoint=not full); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V = []; A = []
    for i in range(m):
        u = nrm(up - d[i] * np.dot(up, d[i])); r = np.cross(u, d[i]); q = th + twist * i; c, w = np.sin(q), np.cos(q); c, w = np.sign(c) * np.abs(c) ** sq, np.sign(w) * np.abs(w) ** sq; V.append(P[i] + c[:, None] * r * rx[i] + w[:, None] * u * ry[i]); A.append(np.c_[(th / (2 * math.pi)), np.full(n, s[i]), np.full(n, i)])
    k = n if full else n - 1; Q = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(k)]; T = tris(Q); V, A = np.concatenate(V), np.concatenate(A)
    if cap and full:
        for i, sg in ((0, 1), (m - 1, -1)): V = np.vstack([V, P[i]]); A = np.vstack([A, [0, s[i], i]]); c = len(V) - 1; T = np.vstack([T, [[c, i * n + (j + 1) % n, i * n + j][::sg] for j in range(n)]])
    ms = Mesh(V, T, np.full(len(T), ID[col]), name); ms.A = A; return ms
def box(c, size, col, R=np.eye(3), name="prop", taper=1.):
    x, y, z = np.asarray(size, float) / 2; V = np.array([(a * x * (taper if b > 0 else 1), b * y, d * z * (taper if b > 0 else 1)) for d in (1, -1) for b in (-1, 1) for a in (-1, 1)]) @ np.asarray(R).T + c; F = [(0, 1, 3, 2), (5, 4, 6, 7), (4, 0, 2, 6), (1, 5, 7, 3), (2, 3, 7, 6), (4, 5, 1, 0)]; W = []; T = []
    for f in F: i = len(W); W += [V[j] for j in f]; T += [(i, i + 1, i + 2), (i, i + 2, i + 3)]                 # every face on its own, so edges stay hard
    m = Mesh(np.array(W), np.array(T), np.full(len(T), ID[col]), name); m.A = np.array([(a, b, k) for k in range(6) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], float); return m
def moved(m, R=np.eye(3), at=(0, 0, 0), k=1., about=(0, 0, 0)):
    q = copy.copy(m); q.V = (m.V - about) @ (np.asarray(R).T * k) + about * np.asarray(1. if k == 1 else 1.) + at; return q
def join(ms, name="prop"):
    """Several meshes as one, keeping their colours. Paint is lost."""
    V, T, M, o = [], [], [], 0
    for m in ms: V.append(m.V); T.append(m.T + o); M.append(m.mat); o += len(m.V)
    return Mesh(np.concatenate(V), np.concatenate(T), np.concatenate(M), name)
def rnd(a): return np.abs(np.sin(a * 127.1 + 3.7) * 43758.5453) % 1

# ---------------------------------------------------------------- the horse
def planks(rows, length, seed=0, axis=0):
    """Boards along a loft: rows round it, butt joints staggered, dark seams between."""
    def pt(A):
        r = A[:, 0] * rows; k = np.floor(r); f = r - k; x = A[:, 1] / length + rnd(k + seed) * 1.; j = np.floor(x); g = x - j; q = rnd(k * 7 + j * 3.3 + seed); id = np.select([q < .34, q < .72], [ID["pine_d"], ID["pine"]], ID["pine_l"]); id[(np.abs(f - .5) > .465) | (np.abs(g - .5) * length > length / 2 - .16)] = ID["seam"]; return id
    return pt
NZ, NTH = 57, 72
HK, HO = 1.16, np.array([0, 50.5, 36.])                          # the head: how big, and where its middle sits
def HS(p): return (np.asarray(p, float) - [0, 60., 30.]) * HK + HO
@functools.lru_cache(None)
def horse_parts():
    """The horse at rest, standing on y = 0 and looking along +z. About 62 tall to the ears: three and a half men."""
    o = {}; z = np.linspace(-22, 22, NZ); u = z / 22; ry = 11.0 * np.maximum(0, 1 - np.abs(u) ** 3.2) ** .5 + .05; rx = 10.4 * np.maximum(0, 1 - np.abs(u) ** 3.2) ** .5 + .05; c = 27.5 + 1.6 * u ** 2 + .6 * u; P = np.c_[0 * z, c, z]
    b = loft(P, rx, ry, "pine", NTH, sq=.94); b.paint = planks(18, 15., 1); b.edges = [ID["seam"]]; o["body"] = b
    q = loft(P, rx * .93, ry * .93, "tar", NTH, sq=.94); o["dark"] = q
    zz = np.array([12., 16.5, 21., 25., 28.5, 31.5]); yy = np.array([30., 36.5, 42.5, 47.5, 51., 52.8]); nk = catmull(np.c_[0 * zz, yy, zz], 5); t = np.linspace(0, 1, len(nk)); rn = 12.4 - 6.4 * t ** .75; m = loft(nk, 7.4 - 3.1 * t, rn, "pine", 40, up=np.array([0, .7, -1.])); m.paint = planks(12, 9., 5); m.edges = [ID["seam"]]; o["neck"] = m
    hd = HS(catmull(np.array([(0, 63.5, 23.5), (0, 62.0, 28.), (0, 58.5, 33.), (0, 54.8, 38.), (0, 52.4, 41.6)]), 6)); t = np.linspace(0, 1, len(hd)); m = loft(hd, HK * np.interp(t, [0, .12, .4, .75, .95, 1], [1.5, 4.1, 4.0, 2.9, 3.1, 2.2]), HK * np.interp(t, [0, .12, .4, .75, .95, 1], [2, 5.4, 5.2, 3.4, 3.5, 2.4]), "pine_l", 40, sq=.85); m.paint = planks(8, 11., 9); m.edges = [ID["seam"]]; o["head"] = m
    for s in (-1, 1): e = HS([(1.9 * s, 66.6, 26.2), (2.4 * s, 69.4, 26.4), (2.9 * s, 72.2, 27.4)]); o["ear%d" % s] = loft(e, [1.45, 1.15, .05], [1.15, .8, .05], "pine_d", 12)
    mane = []                                                   # upright boards along the neck, like a brush
    for i in range(11): k = i / 10; j = k * (len(nk) - 1); p = nk[int(j)]; tn = nrm(np.gradient(nk, axis=0)[int(j)]); bk = nrm(np.array([0, tn[2], -tn[1]])); bk = bk if bk[2] < 0 else -bk; rr = rn[int(j)]; mane.append(box(p + bk * (rr + 1.0), (1.3, 4.6 - 1.2 * k, 2.5), "crimson" if i % 2 else "crimson_d", np.stack([X, bk, np.cross(X, bk)], 1), taper=.8))
    for i, (yy, zz) in enumerate(((68.6, 25.4), (69.0, 28.6), (67.2, 31.4))): mane.append(box(HS((0, yy - .3, zz)), (1.4, 3.7, 2.6), "crimson" if i % 2 else "crimson_d", rot(X, 12 * i), taper=.8))
    o["mane"] = join(mane)
    tl = catmull(np.array([(0, 34., -21.), (0, 36.5, -25.5), (0, 31., -29.5), (0, 22., -30.), (0, 14., -28.5)]), 6); t = np.linspace(0, 1, len(tl)); r = (.75 + 1.5 * np.sin(np.pi * t ** 1.3)) * (1 - .75 * t ** 6); q = loft(tl, r, r, "crimson_d", 20); q.paint = lambda a: np.where(np.sin(a[:, 0] * 2 * np.pi * 5 + a[:, 1] * .8) > .55, ID["crimson"], ID["crimson_d"]); q.edges = [ID["crimson"]]; o["tail"] = q
    for s in (-1, 1):
        for zf, nm in ((14.5, "f"), (-14.5, "b")):
            sg = 1 if nm == "f" else -1; L = catmull(np.array([(6.2 * s, 27., zf), (6.8 * s, 20., zf + .8 * sg), (7.0 * s, 13.5, zf + (.9 if nm == "f" else -2.6)), (7.0 * s, 9., zf + (.2 if nm == "f" else -1.2)), (7.0 * s, 5.4, zf + .4)]), 5); t = np.linspace(0, 1, len(L)); r = np.interp(t, [0, .28, .52, .62, .85, 1], [4.6, 3.3, 2.0, 2.2, 1.6, 2.3]); m = loft(L, r * .92, r * 1.08, "pine_d", 22, up=Z); m.paint = planks(5, 9., 20 + zf + s); m.edges = [ID["seam"]]; o["leg%s%d" % (nm, s)] = m
            o["hoof%s%d" % (nm, s)] = loft([(7. * s, 6.4, zf + .5), (7. * s, 5.2, zf + .8)], [2.2, 2.9], [2.4, 3.3], "leather_d", 18, up=Z)
    pf = box((0, 4.1, 0), (23, 2.2, 54), "pine_d")
    def deck(A): f = np.round(A[:, 2]); u_ = np.where((f == 2) | (f == 3), A[:, 0] * 6, np.where(f >= 4, A[:, 1] * 9, A[:, 0] * 1)); k = np.floor(u_); q = rnd(k + f * 5); id = np.where(q < .5, ID["pine_d"], ID["pine"]); id[(np.abs(u_ - k - .5) > .475) & (f > 1.5)] = ID["seam"]; return id
    pf.paint = deck; pf.edges = [ID["seam"]]; o["deck"] = pf
    rib = []                                                   # iron-coloured straps round the barrel
    for i in (9, 47): rib.append(loft(P[i:i + 3], rx[i:i + 3] + .28, ry[i:i + 3] + .28, "leather_d", NTH, sq=.94, cap=False))
    o["straps"] = join(rib); o["bridle"] = join([loft(hd[j:j + 2] , (np.interp(j / (len(hd) - 1), [0, .12, .4, .75, .95, 1], [1.5, 4.1, 4.0, 2.9, 3.1, 2.2]) * HK + .22,) * 2, (np.interp(j / (len(hd) - 1), [0, .12, .4, .75, .95, 1], [2, 5.4, 5.2, 3.4, 3.5, 2.4]) * HK + .22,) * 2, "crimson", 32, sq=.85, cap=False) for j in (9, 17)]); o["hd"] = hd; o["P"] = P; o["rx"], o["ry"] = rx, ry; return o
WHEELS = [(s * 13.2, z) for s in (-1, 1) for z in (-19, 0, 19)]
@functools.lru_cache(None)
def wheel():
    m = lathe([(0, -.9), (4.4, -.9), (4.4, .9), (0, .9)], "pine", n=40, R=rot(Z, 90)); m.A = m.V.copy()
    def pt(a): r = np.hypot(a[:, 1], a[:, 2]); an = np.arctan2(a[:, 1], a[:, 2]); sp = np.abs(((an / (2 * np.pi) * 8) % 1) - .5) * 2 * np.pi / 8 * r; id = np.full(len(a), ID["tar"]); id[sp < .42] = ID["pine_l"]; id[r > 3.45] = ID["pine_d"]; id[r < 1.15] = ID["crimson"]; return id
    m.paint = pt; m.edges = [ID["tar"], ID["crimson"]]; return m
DOOR = dict(th=(int(NTH * .245), int(NTH * .405)), z=(22, 36))  # the piece of his left flank that gets chopped out: steps round, steps along
def _cut(m, keep_door):
    """The barrel without its door, or the door alone."""
    a, b = DOOR["th"]; c, d = DOOR["z"]; n = NTH; q = copy.copy(m); k = (NZ - 1) * n; i = np.arange(k); row, col = i // n, i % n; inn = (col >= a) & (col < b) & (row >= c) & (row < d); inn = np.r_[inn, inn]; full = np.zeros(len(m.T), bool); full[:len(inn)] = inn; sel = full if keep_door else ~full; q.T = m.T[sel]; q.mat = m.mat[sel]; return q
class Horse:
    """The wooden horse. at: middle of its foot on the ground; yaw 0 looks at +z. door 0..1 swings the flank open; jolt bumps the boards; roll turns the wheels (units travelled)."""
    def __init__(s, at=(0, 0), yaw=0., k=1., door=None, jolt=0., roll=0., nod=0., tilt=0., sink=0.): s.R = rot(Y, yaw) @ rot(X, tilt); s.at = np.array([at[0], G - sink, at[1]], float); s.k, s.door, s.jolt, s.roll, s.nod = k, door, jolt, roll, nod
    def w(s, p): return s.at + (np.asarray(p, float) @ s.R.T) * s.k            # a point on the horse -> the world
    def meshes(s, group_door=True):
        H_ = horse_parts(); o = []; hR = rot(X, s.nod); piv = HS([0, 60., 25.])
        for nm in ("dark", "body", "neck", "head", "ear-1", "ear1", "mane", "tail", "straps", "bridle", "deck", "legf-1", "legf1", "legb-1", "legb1", "hooff-1", "hooff1", "hoofb-1", "hoofb1"):
            m = H_[nm]
            if nm in ("body", "dark") and s.door is not None: m = _cut(m, False)
            elif nm == "dark": continue
            elif nm == "neck" and s.door is not None: m = copy.copy(m); c_ = m.V[m.T].mean(1); k_ = ~((c_[:, 2] < 15) & (c_[:, 1] < 35)); m.T, m.mat = m.T[k_], m.mat[k_]       # nothing of the neck shows inside the belly
            q = copy.copy(m); V = m.V
            if nm in ("head", "ear-1", "ear1", "bridle") and s.nod: V = (V - piv) @ hR.T + piv
            if s.jolt and nm == "body": f = np.exp(-(((m.A[:, 0] - .33) / .07) ** 2 + ((V[:, 2] - 2) / 6.) ** 2)); N = V - H_["P"][np.clip(m.A[:, 2].astype(int), 0, NZ - 1)]; V = V + nrm(N) * (f * s.jolt)[:, None]
            q.V = s.w(V); o.append(q)
        if s.door is not None:
            d = _cut(H_["body"], True); a, b = DOOR["th"]; c, e = DOOR["z"]; g = H_["body"].V[:(NZ) * NTH].reshape(NZ, NTH, 3); h0, h1 = g[c, b], g[e, b]; ax = nrm(h1 - h0); q = copy.copy(d); R = rot(ax, -128 * s.door); q.V = s.w((d.V - h0) @ R.T + h0 + nrm(g[(c + e) // 2, (a + b) // 2] - H_["P"][(c + e) // 2]) * .2); o.append(q); s.hinge = s.w((h0 + h1) / 2)
        for x, z in WHEELS: m = wheel(); q = copy.copy(m); q.V = s.w(m.V @ rot(X, math.degrees(s.roll / (4.4 * s.k))).T + [x, 4.4, z]); o.append(q)
        return o
    def marks(s, cv, cam, W0, ppu):
        """Eye, nostril, nails and the grain of the wood."""
        f = liner(cv, cam); H_ = horse_parts(); hR = rot(X, s.nod); piv = HS([0, 60., 25.]); hw = lambda p: s.w((HS(p) - piv) @ hR.T + piv)
        for sd in (-1, 1):
            c = np.array([4.02 * sd, 60.0, 30.4]); n = s.R @ np.array([sd, .12, .1]); vis = np.dot(nrm(n), nrm(cam.pos - hw(c)))
            if vis > .08:
                th = np.linspace(0, 2 * np.pi, 26); E = lambda a, b, dy=0, dz=0: cam.proj(np.array([hw(c + [-.10 * sd * (math.cos(t) ** 2) * a, dy + b * math.sin(t) - .30 * a * math.cos(t) * .6, dz + a * math.cos(t)]) for t in th]))
                for a, b, col, dy, dz, w in ((2.1, 1.45, "cream", 0, 0, 1.1), (1.05, 1.15, "tar", .12, .15, .6), (.36, .36, "white", .48, -.2, 0)):
                    q = E(a, b, dy, dz); cv.poly(q, C[col], z=q[:, 2].mean() - 1.); w and cv.line(q, W0 * w, sm=0, t0=0, t1=0, z=q[:, 2].mean() - 1.)
                q = cam.proj(np.array([hw(c + [0, 2.2 + .25 * math.sin(u * 3.1), -2.9 + 5.4 * u]) for u in np.linspace(0, 1, 9)])); cv.line(q, W0 * 1.7, z=q[:, 2].mean() - 1., taper=16)
                c2 = np.array([2.75 * sd, 53.6, 40.2]); q = cam.proj(np.array([hw(c2 + [0, .55 * math.sin(t), .8 * math.cos(t)]) for t in th])); cv.poly(q, C["tar"], z=q[:, 2].mean() - 1.)
            q = [hw(np.array([2.6 * sd, 50.6 + .5 * u, 40.6 - 5.2 * u])) for u in np.linspace(0, 1, 8)]; f(q, W0 * 1.1, eps=1.2)
        rng = np.random.default_rng(6); P, rx, ry = H_["P"], H_["rx"], H_["ry"]
        for i in range(230):
            j, th = int(rng.integers(3, NZ - 6)), rng.uniform(0, 2 * np.pi); L = int(rng.integers(1, 4)); q = []
            for k in range(L + 1): c_, w_ = math.sin(th), math.cos(th); q.append(P[j + k] + [np.sign(c_) * abs(c_) ** .94 * (rx[j + k] + .06), np.sign(w_) * abs(w_) ** .94 * (ry[j + k] + .06), 0])
            f([s.w(p) for p in catmull(q, 3)] if len(q) > 1 else [s.w(p) for p in q], W0 * .42, bgr("#6b3f20"), t=5, eps=.25 * s.k, seed=i, sm=0)
        if s.door is None or 1:
            for i in range(18):
                th = (i + .5) / 18 * 2 * np.pi
                for j in (10, 48): c_, w_ = math.sin(th), math.cos(th); p = s.w(P[j] + [np.sign(c_) * abs(c_) ** .94 * (rx[j] + .34), np.sign(w_) * abs(w_) ** .94 * (ry[j] + .34), 0]); q = cam.proj(p[None]); r = .30 * s.k * cam.f / q[0, 2]; (r > .8 and cv.sc.visible(q, .5 * s.k)[0]) and cv.poly(np.c_[np.cos(np.linspace(0, 6.28, 10)), np.sin(np.linspace(0, 6.28, 10))] * r + q[0, :2], C["bronze"], z=q[0, 2] - .5)
    def obj(s, **k): return Obj(s.meshes(), at=s.w((0, 27, 0)), marks=s.marks, **k)

# ---------------------------------------------------------------- the serpents
colour("skin_g", "#8aa04a"); colour("skin_s", "#778c3e"); colour("skin_d", "#38402a"); colour("skin_r", "#a8392c"); colour("skin_y", "#dcc37a"); colour("belly_l", "#ece0b4"); colour("belly_d", "#cdb983"); colour("gum", "#e39a93"); colour("throat", "#7d2b38")
def scales(A):
    """A viper's back: dark diamonds with a pale rim and a blood-red heart, blotches on the flanks, small scales between. Belly: broad pale plates."""
    a, d, c = A.T; off = np.arccos(np.clip(c, -1, 1)) / math.pi; r = d / .62; k = np.floor(r); q = np.abs(((a * 30 + .5 * (k % 2)) % 1) - .5) * 2; id = np.where((r - k) < .16 + .42 * q ** 2.2, ID["skin_s"], ID["skin_g"])
    L = 4.6; u = np.abs(((d / L) % 1) - .5) * 2; m = u + off / .44; id[m < 1.16] = ID["skin_y"]; id[m < 1.0] = ID["skin_d"]; id[m < .42] = ID["skin_r"]
    v = np.abs((((d / L) + .5) % 1) - .5) * 2; id[(v / .42) ** 2 + ((off - .52) / .085) ** 2 < 1] = ID["skin_d"]; b = off > .665; id[b] = np.where((d[b] / .95) % 1 < .16, ID["belly_d"], ID["belly_l"]); return id
def head_scales(A):
    """Head, seen from above: an arrow mark on the crown, a dark stripe from the eye to the corner of the mouth, pale lips, and the pink roof of the mouth."""
    d, c = A[:, 1], A[:, 2]; off = np.arccos(np.clip(c, -1, 1)) / math.pi; r = d / .46; k = np.floor(r); q = np.abs(((A[:, 0] * 22 + .5 * (k % 2)) % 1) - .5) * 2; id = np.where((r - k) < .16 + .42 * q ** 2.2, ID["skin_s"], ID["skin_g"]); f = .31 - .070 * d
    id[(np.abs(off - f) < .050) & (d > .5) & (d < 3.9)] = ID["skin_d"]; id[(np.abs(off - (.445 + .012 * (3.4 - d))) < .050) & (d < 3.5)] = ID["skin_d"]; id[off > .545] = ID["belly_l"]; id[off > .640] = ID["gum"]; return id
def jaw_scales(A): d, c = A[:, 1], A[:, 2]; off = np.arccos(np.clip(c, -1, 1)) / math.pi; return np.where(off < .40, ID["gum"], np.where((off > .80) & ((d / .8) % 1 < .15), ID["belly_d"], ID["belly_l"]))
class Serpent:
    """A sea serpent along a curve of points, head last: a snake's flat arrow head on a narrow neck. gape 0..1 opens the jaws; look: where the head points."""
    def __init__(s, pts, look, r=1.9, gape=.4, k=1., t=0., crest=1., stars=False, dazed=False):
        s.t, s.k, s.dazed = t, k, dazed; P = catmull(np.asarray(pts, float), 9); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(24, int(L[-1] / .55)); u = np.linspace(0, L[-1], n); P = np.stack([np.interp(u, L, P[:, i]) for i in range(3)], 1); s.P = P; f = nrm(np.asarray(look, float)); up = nrm(Y - f * f[1]); side = np.cross(up, f); s.M = np.stack([side, up, f], 1); h = P[-1]; s.h = h
        w = u / L[-1]; rad = r * (.62 + .48 * np.sin(np.pi * np.clip(w * .92 + .12, 0, 1)) ** .8) * (1 - .34 * np.clip((w - .62) / .38, 0, 1) ** 1.3); rad = lerp(rad, 1.12 * k, np.clip((w - .90) / .10, 0, 1)); H_ = lambda q: h + (np.asarray(q, float) * k) @ s.M.T; s.H = H_
        cosA = lambda m: (setattr(m, "A", np.c_[m.A[:, 0], m.A[:, 1], np.cos(2 * np.pi * m.A[:, 0])]), m)[1]
        m = cosA(loft(P, rad, rad * .96, "skin_g", 28, up=nrm(-f * .8 + Y * .55))); m.A[:, 1] = m.A[:, 1] - L[-1] + 400; m.paint = scales; m.edges = [ID["skin_d"], ID["skin_y"], ID["skin_r"], ID["belly_d"], ID["belly_l"]]; s.ms = [afloat(m)]; Z_ = lambda p, rx, ry, c, **kw: loft(np.array([H_(q) for q in p]), np.asarray(rx) * k, np.asarray(ry) * k, c, up=up, **kw)
        z = [-2.3, -2.0, -1.4, -.7, 0, .8, 1.6, 2.5, 3.4, 4.1, 4.55, 4.75]; top = cosA(Z_([(0, y, q) for q, y in zip(z, (-.34, -.26, -.10, .02, .12, .16, .18, .14, .06, -.02, -.10, -.14))], [.35, .85, 1.28, 1.58, 1.88, 2.06, 1.96, 1.62, 1.28, 1.02, .66, .22], [.25, .62, .90, 1.02, 1.06, 1.04, .98, .84, .68, .54, .36, .12], "skin_g", n=32)); top.A[:, 1] = top.A[:, 1] / k - 1.0; top.paint = head_scales; top.edges = [ID["skin_d"], ID["belly_l"], ID["gum"]]; s.ms.append(top)
        ang = 2 + 50 * gape; Rj = rot(X, ang); J = lambda q: Rj @ (np.asarray(q, float) - [0, -.42, .1]) + [0, -.42, .1]; jz = [-.9, -.2, .7, 1.6, 2.5, 3.4, 4.0, 4.3]; jaw = cosA(Z_([J((0, -.50 - (.10 if 0 < i < 5 else 0), q)) for i, q in enumerate(jz)], [1.0, 1.62, 1.86, 1.72, 1.40, 1.06, .70, .25], [.50, .52, .48, .42, .36, .30, .22, .10], "belly_l", n=28)); jaw.A[:, 1] /= k; jaw.paint = jaw_scales; jaw.edges = [ID["gum"], ID["belly_d"]]; s.ms.append(jaw)
        if gape > .10: s.ms.append(Z_([(0, -.30 - .95 * gape * (q + .6) / 1.6, q) for q in (.0, .4, .8, 1.15)], [.8, 1.25, 1.15, .4], [.26 + .10 * gape, .36 + .36 * gape, .34 + .55 * gape, .2], "throat", n=20))
        fg = .35 + 1.0 * min(1, gape * 2.2)                       # the two fangs fold away when the mouth shuts
        for sd in (-1, 1): p = np.array([.70 * sd, -.30, 3.55]); s.ms.append(loft(catmull(np.array([H_(p), H_(p + [.02 * sd, -.62 * fg, .10]), H_(p + [.02 * sd, -1.22 * fg, -.10]), H_(p + [0, -1.72 * fg, -.50])]), 4), np.linspace(.21, .02, 13) * k, np.linspace(.21, .02, 13) * k, "tooth", 10, up=f)) if gape > .08 else None
        if gape > .08:
            w_ = math.sin(t * 19); tg = [J(q) for q in ((0, -.36, .9), (0, -.26, 2.6), (.10 * w_, -.12 + .16 * w_, 4.4), (.22 * w_, .10 + .42 * w_, 6.0))]; C_ = catmull(np.array([H_(q) for q in tg]), 5); s.ms.append(loft(C_, .13 * k, .08 * k, "tar", 9, up=up)); e = np.array(tg[-1]); d_ = nrm(e - tg[-2])
            for sd in (-1, 1): s.ms.append(loft(catmull(np.array([H_(e), H_(e + d_ * .5 + [.20 * sd, .05, 0]), H_(e + d_ * 1.1 + [.62 * sd, .20 + .1 * w_, 0])]), 4), np.linspace(.10, .02, 9) * k, np.linspace(.07, .02, 9) * k, "tar", 8, up=up))
        s.ms = [q for q in map(afloat, s.ms) if len(q.T)]
    def marks(s, cv, cam, W0, ppu):
        for sd in (-1, 1):
            n = s.M @ nrm(np.array([sd, .50, .30])); c = s.H((1.72 * sd, .62, 2.05))
            if c[1] < G + .3 or np.dot(n, nrm(cam.pos - c)) < .04: continue
            th = np.linspace(0, 2 * np.pi, 24); e1, e2 = nrm(np.array([-.36 * sd, .10, .93])), nrm(np.array([-.42 * sd, .90, -.10])); c0 = np.array([1.70 * sd, .58, 2.05]); E = lambda a, b, o=0.: cam.proj(np.array([s.H(c0 + e1 * (o + a * math.cos(q)) + e2 * b * math.sin(q)) for q in th])); big = 1.5 if s.dazed else 1.
            q = E(.50 * big, .44 * big); z = q[:, 2].mean() - .6; cv.poly(q, C["gold"] if not s.dazed else C["cream"], z=z); cv.line(q, W0 * 1.1, sm=0, t0=0, t1=0, z=z)
            if s.dazed: q = cam.proj(np.array([s.H(c0 + e1 * .10 * u * math.cos(u * 1.5 + s.t * 9) + e2 * .09 * u * math.sin(u * 1.5 + s.t * 9)) for u in np.linspace(0, 6.4, 28)])); cv.line(q, W0 * .8, sm=0, z=z)
            else:
                q = E(.10, .40, .04); cv.poly(q, C["ink"], z=z - .1); q = E(.09, .09, .22); q[:, 1] -= .12 * s.k * cam.f / q[0, 2]; cv.poly(q, C["white"], z=z - .15)
                q = cam.proj(np.array([s.H(c0 + e1 * (-.72 + 1.5 * u) + e2 * (.50 - .30 * u + .16 * math.sin(math.pi * u)) + [.06 * sd, 0, 0]) for u in np.linspace(0, 1, 8)])); cv.line(q, W0 * 2.6, z=z - .1, taper=8)      # the brow scale that makes a snake look cross
            q = cam.proj(np.array([s.H((.52 * sd, .30, 4.22))])); cv.poly(np.c_[np.cos(th), .6 * np.sin(th)] * .12 * s.k * cam.f / q[0, 2] + q[0, :2], C["ink"], z=q[0, 2] - .6)
    def obj(s, **k): return Obj(s.ms, at=s.h, marks=s.marks, **k)
def afloat(m): m.T = m.T[(m.V[m.T][:, :, 1] > G - .05).any(1)]; m.mat = m.mat[:len(m.T)]; return m      # what is under the water is not drawn
def foam(x, z, r, t, seed=0.):
    """A ring of foam where something stands in the water."""
    m = lathe([(r + .1, -.1), (r + .35, .75), (r + 1.0, .55), (r + 1.9, -.1)], "white", (0, 0, 0), n=36); a = np.arctan2(m.V[:, 0], m.V[:, 2]); m.V[:, 1] *= 1 + .55 * np.sin(a * 7 + t * 6 + seed); m.V[:, [0, 2]] *= (1 + .07 * np.sin(a * 5 - t * 5 + seed))[:, None]; m.V = m.V * [1, 1, .8] + [x, G, z]; return m
def loop(a, b, h, r=1.6, seed=0., t=0.):
    """A stretch of the body arching out of the water between a and b."""
    a, b = np.asarray(a, float), np.asarray(b, float); P = np.array([lerp(a, b, u) + [0, h * math.sin(math.pi * u) ** .8 * (1 + .05 * math.sin(t * 3 + seed)) - 1.2, 0] for u in np.linspace(0, 1, 26)]); m = loft(P, r, r, "skin_g", 28, up=Y); m.A = np.c_[m.A[:, 0], m.A[:, 1] + seed * 3, np.cos(2 * np.pi * m.A[:, 0])]; m.paint = scales; m.edges = [ID["skin_d"], ID["skin_y"], ID["skin_r"], ID["belly_d"], ID["belly_l"]]; return afloat(m)

# ---------------------------------------------------------------- ships
class Ship:
    """A long black galley, bow along +z. at: middle of the waterline; sail 0..1 fills it; oars: angle of the stroke in turns, None for none."""
    def __init__(s, at, yaw=0., k=1., t=0., sail=1., oars=None, emblem="wave", cols=("wool", "crimson"), water=G, pitch=0., roll=0.):
        s.R = rot(Y, yaw) @ rot(X, pitch) @ rot(Z, roll); s.at = np.array([at[0], water, at[1]], float); s.k = k; s.w = lambda p: s.at + (np.asarray(p, float) @ s.R.T) * s.k; nz, nt = 45, 13; z = np.linspace(-1, 1, nz); V, A = [], []
        for v in z:
            hw = 4.3 * max(0, 1 - abs(v) ** 2.6) ** .75 + .12; gy = 3.0 + 1.1 * v * v + 5.5 * max(0, abs(v) - .80) ** 1.2 * 5 * (1.0 if v > 0 else 1.25); ky = -2.2 + 3.2 * max(0, abs(v) - .55) ** 1.5 * 4.; zz = v * 21 + (2.6 * max(0, abs(v) - .82) / .18 * (1 if v > 0 else -.7))
            for q in np.linspace(-1, 1, nt): a = abs(q); V.append((np.sign(q) * hw * a ** .42 * (1 + .06 * a), ky + (gy - ky) * a ** 2.0, zz)); A.append((q, v, gy - (ky + (gy - ky) * a ** 2.0)))
        Q = [[i * nt + j, i * nt + j + 1, (i + 1) * nt + j + 1, (i + 1) * nt + j] for i in range(nz - 1) for j in range(nt - 1)]; T = tris(Q); V, A = np.array(V), np.array(A); hull = Mesh(V, T, np.full(len(T), ID["tar"]), "prop"); hull.A = A
        def pt(a): d, v = a[:, 2], a[:, 1]; id = np.full(len(a), ID["tar"]); id[(d < 1.0)] = ID["crimson"]; id[d < .36] = ID["bronze"]; id[(np.abs((d / 1.15) % 1 - .5) < .045) & (d > 1.1)] = ID["leather"]; e = ((v - .86) / .055) ** 2 + ((d - 2.6) / 1.05) ** 2; id[e < 1] = ID["cream"]; id[e < .28] = ID["ink"]; return id
        hull.paint = pt; hull.edges = [ID["crimson"], ID["bronze"], ID["cream"]]; inn = Mesh(V * [.94, 1, .985] + [0, .08, 0], T[:, ::-1], np.full(len(T), ID["leather"]), "prop"); ms = [hull, inn]
        ms += [box((0, 1.6, q), (7.4 * max(.2, 1 - abs(q / 21) ** 3), .4, 1.1), "pine_d") for q in (-15, -11, -7, 3.4, 7, 11, 15)]; stern = catmull(np.array([(0, 6.6, -22.5), (0, 10., -24.), (0, 13., -22.6), (0, 13.6, -20.)]), 5); ms.append(loft(stern, np.linspace(.6, .25, len(stern)), np.linspace(.7, .3, len(stern)), "tar", 10)); bow = catmull(np.array([(0, 6.2, 23.2), (0, 9.2, 24.6), (0, 11.6, 24.8)]), 5); ms.append(loft(bow, np.linspace(.55, .3, len(bow)), np.linspace(.6, .3, len(bow)), "tar", 10))
        if sail is not None:
            ms.append(tube([(0, -1, 0), (0, 25.5, 0)], .42, "pine_d")); ms.append(tube([(-10.5, 23.2, .5), (0, 24., .5), (10.5, 23.2, .5)], [.24, .36, .24], "pine")); nu, nv = 25, 17; P, B = [], []
            for v in np.linspace(0, 1, nv):
                for u in np.linspace(-1, 1, nu): bl = 4.4 * sail * math.sin(math.pi * min(1, v * .92 + .06)) * (1 - .55 * u * u) + .5 * math.sin(t * 5 + u * 3 + v * 4) * v; P.append((u * (10. + .6 * v), 23.4 + .6 * (1 - abs(u)) - v * (16.4 - 1.2 * sail) + 1.3 * v * u * u, .9 + bl)); B.append((u, v, 0))
            S = Mesh(np.array(P), tris([[i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j] for i in range(nv - 1) for j in range(nu - 1)]), np.full(1, 0), "prop"); S.mat = np.full(len(S.T), ID[cols[0]]); S.A = np.array(B)
            def sp(a): id = np.full(len(a), ID[cols[0]]); id[np.floor((a[:, 0] + 1) * 4.5 + .5) % 2 == 1] = ID[cols[1]]; id[(a[:, 1] > .94)] = ID["bronze"]; return id
            S.paint = sp; S.edges = [ID[cols[1]], ID["bronze"]]; ms.append(S)
            for a, b in (((0, 24.6, 0), (0, 6., -21)), ((0, 24.6, 0), (0, 7.4, 23)), ((-10.4, 7.4, 3.), (-4., 3.6, -7)), ((10.4, 7.4, 3.), (4., 3.6, -7))): ms.append(tube([a, b], .09, "cream_d", "spear", 6))
        if oars is not None:
            for sd in (-1, 1):
                for i, q in enumerate(np.linspace(-14, 14, 8)): an = 2 * math.pi * (oars + .012 * i); sw = 25 * math.sin(an); dp = 20 + 9 * math.cos(an); d = np.array([sd * math.cos(math.radians(sw)), -math.sin(math.radians(dp)), math.sin(math.radians(sw))]); a = np.array([sd * 4.0, 2.9, q]); ms.append(tube([a - d * 1.6, a + d * 9.], .16, "pine", "spear", 7)); ms.append(tube([a + d * 8.6, a + d * 9.4, a + d * 12.2], [.16, .62, .5], "pine_l", "spear", 8, flat=.25))
            st = [np.array([sd * 3.2, 5., -18.]) for sd in (1,)]; ms += [tube([p, p + np.array([1.6, -8.5, -3.])], .2, "pine", "spear", 7) for p in st]
        s.ms = [moved_w(m, s.w) for m in ms]
    def obj(s, **k): return Obj(s.ms, at=s.w((0, 3, 0)), **k)
def moved_w(m, w): q = copy.copy(m); q.V = w(m.V); return q
def wake(im, cam, ship, t, amt=1., sp=9.):
    """Foam along the hull and a spreading trail behind it."""
    lay = np.zeros((H, W), np.float32); r = np.random.default_rng(4)
    for i in range(150):
        u = r.random(5); a = (t * (.5 + .5 * u[0]) + u[1]) % 1; sd = 1 if u[2] < .5 else -1; back = -46 * a + 24; hw = 4.6 * max(0, 1 - abs(min(back, 21) / 23) ** 3) + (.6 + 9. * max(0, a - .35)); p = ship.w((sd * hw * (.85 + .3 * u[3]), 0, back)); p[1] = G + .08; q = cam.proj(p[None])[0]
        if q[2] < 4: continue
        k = cam.f / q[2] * ship.k; cv2.ellipse(lay, ((float(q[0]), float(q[1])), (float(k * (1. + 2.2 * u[4])), float(max(1.2, k * .28))), float(r.uniform(-6, 6))), float(.8 * (1 - a) ** .7 * amt), -1, cv2.LINE_AA)
    a = cv2.GaussianBlur(lay, (0, 0), 2.6)[..., None]; return im * (1 - a) + np.array([.98, .97, .93], np.float32) * a

# ---------------------------------------------------------------- weapons and gear
def spear(a, b): ms = spear_mesh(a, b, r=.10, blade=2.2, bw=.40); ms[1].mat = np.where(ms[1].mat == ID["steel"], ID["bronze_l"], ID["bronze_d"]); return ms
def axe(h, d, face, L=9.5, at=.30, k=1.):
    """A bronze double axe. h: the hand, d: along the shaft towards the head, face: which way the blades cut."""
    h, d = np.asarray(h, float), nrm(np.asarray(d, float)); f = nrm(np.asarray(face, float) - d * np.dot(face, d)); s = np.cross(d, f); a, b = h - d * L * at, h + d * L * (1 - at); c = b - d * .9; ms = [tube([a, h, b], [.24, .21, .22], "wood", "spear", 10)]
    for sg in (1, -1):
        pts = []; n = 9
        for u in np.linspace(-1, 1, n): pts.append((3.0 * k + .35 * (1 - u * u), u * 2.05 * k))
        V, A = [], []
        for x_, y_ in ((.18, .60), (1.4, .72)): V += [c + f * sg * x_ + d * y_ * k * u + s * th for u in np.linspace(-1, 1, n) for th in (.26, -.26)]; A += [(0, 0, 0)] * (2 * n)
        V += [c + f * sg * x_ + d * y_ + s * th for x_, y_ in pts for th in (.03, -.03)]; V += []; T = []
        for r in range(2):
            for i in range(n - 1):
                for w in (0, 1): p, q = r * 2 * n + 2 * i + w, (r + 1) * 2 * n + 2 * i + w; T += [[p, p + 2, q + 2], [p, q + 2, q]]
            for i in (0, n - 1): p, q = r * 2 * n + 2 * i, (r + 1) * 2 * n + 2 * i; T += [[p, p + 1, q + 1], [p, q + 1, q]]
        m = Mesh(np.array(V), np.array(T), np.where(np.arange(len(T)) < len(T) // 2, ID["bronze"], ID["bronze_l"]), "prop"); ms.append(m)
    ms.append(tube([c - d * .8 * k, c + d * .8 * k], .46, "leather_d", "prop", 12)); return ms
def _rays(a): x, v, e = a.T; r = np.hypot(x, v); an = np.arctan2(v, x); id = np.where(((an / (2 * np.pi) * 8) % 1) < .5, ID["azure"], ID["wool"]); id[r < .34] = ID["bronze_l"]; id[r > .86] = ID["bronze"]; return id
def _hide(a): x, v, e = a.T; id = np.where(np.sin(x * 5.1 + 2 * np.sin(v * 3.3)) + np.sin(v * 6.1 + 1.7) > .55, ID["leather_d"], ID["linen"]); id[np.abs(e) > .86] = ID["crimson"]; id[np.hypot(x, v) < .20] = ID["bronze"]; return id
def _star(a): x, v, e = a.T; r = np.hypot(x, v); an = np.arctan2(v, x); id = np.where(r < .30 + .42 * np.abs(((an / (2 * np.pi) * 7) % 1) - .5) * 2, ID["gold"], ID["crimson_d"]); id[r > .86] = ID["bronze"]; return id
def disc(c, face, up, r=3.1, paint=_rays, edges=("wool", "azure", "bronze", "bronze_l"), bulge=.9, waist=0., tall=1.):
    """A round shield, or a waisted one of ox hide."""
    f = nrm(np.asarray(face, float)); u = nrm(np.asarray(up, float) - f * np.dot(up, f)); s = np.cross(u, f); nr, n = 9, 40; V, A = [], []
    for i in range(nr):
        for j in range(n): a = 2 * np.pi * j / n; q = i / (nr - 1); x, y = math.sin(a) * q, math.cos(a) * q; w = 1 - waist * math.exp(-(math.cos(a) / .38) ** 2) * q ** 2; V.append(c + s * x * r * w + u * y * r * tall + f * bulge * (1 - q * q)); A.append((x, y, q))
    T = tris([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(nr - 1) for j in range(n)]); m = Mesh(np.array(V), T, np.full(len(T), ID["bronze"]), "prop"); m.A = np.array(A); m.paint = paint; m.edges = [ID[e] for e in edges]; return m
def oxhide(c, face, up, r=2.6): return disc(c, face, up, r, _hide, ("leather_d", "crimson", "bronze"), .8, .34, 1.45)
def starred(c, face, up, r=2.9): return disc(c, face, up, r, _star, ("gold", "bronze"), .9)
def goblet(c, up, k=1., col="gold"): u = nrm(np.asarray(up, float)); e = nrm(np.cross(u, X if abs(u[0]) < .8 else Z)); R = np.stack([e, u, np.cross(e, u)], 1); return [lathe([(0, -1.3 * k), (.62 * k, -1.25 * k), (.18 * k, -.95 * k), (.17 * k, -.3 * k), (.62 * k, .1 * k), (.86 * k, .9 * k), (.80 * k, .9 * k), (.55 * k, .3 * k), (0, .2 * k)], col, c, n=26, R=R)]
def leg_of_meat(c, d, k=1.): d = nrm(np.asarray(d, float)); c = np.asarray(c, float); return [tube([c - d * 1.9 * k, c - d * .3 * k], .20 * k, "bone_", n=10), loft(np.array([c + d * u * k for u in (-.5, -.1, .5, 1.3, 2.1, 2.6)]), np.array([.25, .62, 1.05, 1.22, .92, .1]) * k, np.array([.25, .60, .98, 1.10, .85, .1]) * k, "rust", 20, up=Y if abs(d[1]) < .9 else X), tube([c - d * 2.05 * k + [.16 * k, 0, 0], c - d * 1.8 * k], .24 * k, "bone_", n=8)]
colour("bone_", "#eadfc8"); colour("grape", "#6b2f57"); colour("bread", "#d59a4e"); colour("fig_", "#4c3557")

# ---------------------------------------------------------------- worn things that hang or stand up
def crest_(p, col="crimson", col2="crimson_d", h=1.15, back=1.0, t=0., front=.55, base=1.18):
    """A horsehair crest along the top of a helmet, falling behind."""
    V, T, M = [], [], []; n = 22; a = np.linspace(front, -2.35, n)
    for i, q in enumerate(a): u = i / (n - 1); r0 = base; r1 = base + h * (1 - .30 * u) * (.75 + .25 * (i % 2)); dr = np.array([0, math.cos(q), math.sin(q)]); off = np.array([.10 * math.sin(t * 5 + u * 5) * u, -.55 * back * max(0, u - .55) ** 1.2 * 2, -.5 * back * max(0, u - .55)]); V += [np.array([0, .30, -.02]) + dr * [1, .95, 1.0] * r0 + off * .7, np.array([0, .30, -.02]) + dr * r1 + off]
    V = np.array([p.at("head", v) for v in V]); s = p.Rg["head"] @ X * .13; W_ = np.concatenate([V + s, V - s]); m = len(V)
    for i in range(n - 1):
        for o, fl in ((0, 1), (m, -1)): q = [2 * i + o, 2 * i + 1 + o, 2 * i + 3 + o, 2 * i + 2 + o][::fl]; T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; M += [ID[col if i % 4 < 2 else col2]] * 2
        T += [[2 * i + 1, 2 * i + 1 + m, 2 * i + 3 + m], [2 * i + 1, 2 * i + 3 + m, 2 * i + 3]]; M += [ID[col if i % 4 < 2 else col2]] * 2
    return Mesh(W_, np.array(T), np.array(M), "prop")
def ribbons(p, t, wind=(0, 0, -1.), cols=("azure", "wool"), L=3.2, at=(0, .55, -1.12)):
    """The loose ends of the priest's band, blowing behind him."""
    o = []; w = nrm(np.asarray(wind, float))
    for i, c in enumerate(cols):
        a = p.at("head", np.array(at) + [.16 * (i * 2 - 1), 0, 0]); V = []; n = 15
        for u in np.linspace(0, 1, n): d = w * L * u * (1 - .15 * i) + np.array([0, -1.5 * u ** 1.5 * L * .42, 0]) + np.cross(w, Y) * .42 * math.sin(t * 7 - u * 6 + i * 2) * u + Y * .30 * math.sin(t * 6 - u * 5 + i) * u; e = Y * .26 * (1 + .25 * u) ; V += [a + d + e, a + d - e]
        T = [[2 * j, 2 * j + 1, 2 * j + 3] for j in range(n - 1)] + [[2 * j, 2 * j + 3, 2 * j + 2] for j in range(n - 1)]; o.append(Mesh(np.array(V), np.array(T), np.full(len(T), ID[c]), "cape"))
    return o
def cloak(a, col, t, length=9., wide=1., lift=0., wind=0., trim=None, sway=1.):
    """A cloak pinned at the shoulders. lift: how far it streams out behind; wind: sideways."""
    p = a.p; L_, R_ = p.P["upperarm01.L"], p.P["upperarm01.R"]; Rc = p.Rg["spine01"]; fw, up, sd = Rc @ Z, Rc @ Y, nrm(L_ - R_); hz = nrm(fw * [1, 0, 1]); nu, nv = 25, 17; V, A = [], []; mid = (L_ + R_) / 2; half = np.linalg.norm(L_ - R_) / 2
    for v in np.linspace(0, 1, nv):
        for u in np.linspace(-1, 1, nu):
            c = mid + sd * half * .98 * u + up * (.70 - .30 * abs(u) ** 2) - fw * (.62 + .95 * math.sqrt(max(0, 1 - u * u))); d = v * length; w = (.20 + .85 * v) * wide; f = (.10 + .46 * v) * math.sin(u * 8.5 + .8 * math.sin(t * 2 + v * 2)); q = c + sd * u * w * 1.5 - hz * (.5 * v * (1 - .5 * abs(u)) + f * .55 + lift * length * v ** .8) + sd * (f * .25 + wind * v * 2) - Y * d * math.sqrt(max(.08, 1 - min(.92, lift ** 2)))
            V.append(q + sway * v * (Y * .55 * lift * math.sin(t * 11 - v * 5 + u) + sd * .35 * math.sin(t * 9 - v * 4) * (.3 + lift)))
            A.append((u, v, 0))
    V = np.array(V); V[:, 1] = np.maximum(V[:, 1], G + .1); q = tris([[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]); m = Mesh(V, q, np.full(len(q), ID[col]), "cape"); m.A = np.array(A)
    if trim: m.paint = lambda a_: np.where((np.abs(a_[:, 0]) > .90) | (a_[:, 1] > .94), ID[trim], ID[col]); m.spots = [ID[trim]]
    return m
def laurel(p, col="laurel", col2="laurel_d", y=.70, r=(1.02, 1.14), n=11):
    """A wreath of leaves, open at the front."""
    o = []
    for sd in (-1, 1):
        for i in range(n):
            a = .16 + i * .245; c = np.array([sd * math.sin(a) * r[0], y + .10 - .12 * i / n * 1.5, math.cos(a) * r[1] - .02]); d = nrm(np.array([sd * -math.cos(a) * .8, .55 if i % 2 else .16, math.sin(a) * .8])); nn = nrm(c * [1, 0, 1]); s = np.cross(d, nn); V = [c, c + d * .28 + s * .13 + nn * .10, c + d * .28 - s * .13 + nn * .10, c + d * .62 + nn * .05]; o.append(Mesh(np.array([p.at("head", v) for v in V]), np.array([[0, 1, 2], [1, 3, 2]]), np.full(2, ID[col if (i + (sd > 0)) % 2 else col2]), "prop"))
    return join(o)

def wild(cam, p, t, col="wool", sway=(0., 0.), beard=1.05, seed=3, side=9, amt=1., line=None):
    """Loose, wavy locks round an old man's ears and at the end of his beard, for Fig(locks=...)."""
    r = np.random.default_rng(seed); o = []; hs = 1.
    def one(b, d, l, w, z=0., bend=.3):
        n = 7; P = []; ph = r.uniform(0, 6)
        for u in np.linspace(0, 1, n): P.append(p.at("head", np.asarray(b) + np.asarray(d) * l * u + np.array([.10 * math.sin(u * 7 + ph) + sway[0] * u * u + .05 * math.sin(t * 5 + ph) * u, -bend * l * u * u, sway[1] * u * u])))
        P = np.array(P); o.append(dict(pts=P, w=w, col=col, z=cam.proj(P[:1])[0, 2] + z, seed=len(o), taper=.75, fat=.2) | (dict(line=line) if line else {}))
    for sd in (-1, 1):
        for i in range(side): u = i / (side - 1); y = .72 - 1.45 * u; one((sd * (1.02 + .06 * math.sin(i * 2.)), y, -.22 - .25 * u), (sd * (.62 - .25 * u), .10 - .75 * u, -.35), r.uniform(.42, .72) * amt, .115, .1)
    if beard:
        for i in range(8): u = -1 + 2 * i / 7; one((.34 * u, -1.35 - beard * .62 * (1 - .55 * abs(u)), .74 - .05 * abs(u)), (.30 * u, -1., .05), r.uniform(.42, .62) * amt, .12, -.35, .1)
    return o

# ---------------------------------------------------------------- drawn effects
def puff(im, cam, puffs, col="#fff2dc", line=True):
    """Cartoon clouds of dust or magic: (point, age 0..1, size, seed). They swell, break up and go."""
    im = np.ascontiguousarray(im).astype(np.float32); c0 = np.array(bgr(col), np.float32) / 255
    for p, a, size, sd in sorted(puffs, key=lambda q: -np.dot(np.asarray(q[0]) - cam.pos, cam.R[2])):
        if not 0 < a < 1: continue
        r = np.random.default_rng(int(sd) + 11); q = cam.proj(np.asarray(p, float)[None])[0]; k = cam.f / q[2] * size; grow = 1 - (1 - a) ** 3; pd = 80; m = np.zeros((H + 2 * pd, W + 2 * pd), np.uint8)
        for i in range(11): an = i * 2.4 + r.uniform(-.3, .3); d = (.18 + .82 * grow) * r.uniform(.45, 1.) * (0 if i == 0 else 1); R = (.62 if i == 0 else r.uniform(.28, .46)) * (.55 + .7 * grow) * (1 - max(0, a - .45) / .55) ** .8; cv2.circle(m, (int((q[0] + pd + math.cos(an) * d * k) * 8), int((q[1] + pd - math.sin(an) * d * k * .8 - .35 * a * k) * 8)), max(1, int(R * k * 8)), 255, -1, cv2.LINE_AA, 3)
        al = (m.astype(np.float32) / 255)[..., None]; sh = np.roll(m, (-int(k * .16), int(k * .10)), (0, 1)).astype(np.float32)[..., None] / 255; al, sh = al[pd:-pd, pd:-pd], sh[pd:-pd, pd:-pd]; im = im * (1 - al) + (c0 * (.80 + .20 * sh)) * al
        if line:
            for ct in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
                if len(ct) > 20: cv2.polylines(im, [ct - pd], True, (.06, .05, .08), max(2, int(k * .022)), cv2.LINE_AA)
    return im
def splash(im, cam, x, z, a, size=5., seed=1, y=G):
    """A crown of water thrown up round something that breaks the surface. a: age 0..1."""
    if not 0 < a < 1: return im
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for lay, (col, k0) in enumerate(((("#cfe6ea"), 1.), (("#ffffff"), .7))):
        P = []; n = 15; h = size * 1.5 * math.sin(math.pi * min(1, a * 1.05)) * k0
        for i in range(n): u = -1 + 2 * i / (n - 1); pk = h * (1 - .45 * abs(u)) * r.uniform(.6, 1.2) if i % 2 else h * .25 * r.uniform(.5, 1.1); P.append((x + u * size * (.55 + .7 * a) * (1.0 if i % 2 == 0 else 1.12) * k0, y + max(pk, .05), z))
        q = cam.proj(np.array(P + [(x + size * .5 * k0, y - .6, z + .5), (x - size * .5 * k0, y - .6, z + .5)]))[:, :2]; q = np.round(catmull(q, 4, closed=True) * 16).astype(np.int32); cv2.fillPoly(im, [q], tuple(float(v) / 255 for v in bgr(col)), cv2.LINE_AA, 4); lay == 0 and cv2.polylines(im, [q], True, (.10, .07, .06), 3, cv2.LINE_AA, 4)
    for i in range(26):
        v = np.array([r.uniform(-1, 1) * size * 1.7, r.uniform(1.1, 3.0) * size, r.uniform(-.4, .8) * size]); p = np.array([x, y, z]) + v * a - np.array([0, 3.0 * size * a * a, 0])
        if p[1] < y: continue
        q = cam.proj(p[None])[0]; R = max(1., size * .035 * r.uniform(.6, 1.6) * cam.f / q[2]); cv2.circle(im, (int(q[0] * 8), int(q[1] * 8)), int(R * 8 + 8), (.10, .07, .06), -1, cv2.LINE_AA, 3); cv2.circle(im, (int(q[0] * 8), int(q[1] * 8)), int(R * 8), (.98, .97, .92), -1, cv2.LINE_AA, 3)
    return im
def chips(im, cam, at, t, n=16, seed=1, speed=1., size=.42, cols=("#dca566", "#c98a4b", "#a96c38")):
    """Splinters of wood thrown by a blow, t seconds after it."""
    if not 0 <= t < .9: return im
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        v = np.array([r.uniform(-9, 9), r.uniform(4, 17), r.uniform(2, 14)]) * speed; p = np.asarray(at, float) + v * t + np.array([0, -30, 0]) * t * t
        if p[1] < G: continue
        q = cam.proj(p[None])[0]; k = size * cam.f / q[2] * r.uniform(.5, 1.5); a = r.uniform(0, 6) + t * r.uniform(-20, 20); c, s_ = math.cos(a), math.sin(a); P = np.array([(-1, -.18), (.7, -.26), (1.1, .05), (.5, .22), (-1.1, .16)]) @ np.array([[c, s_], [-s_, c]]) * k + q[:2]; P = np.round(P * 16).astype(np.int32); cv2.fillPoly(im, [P], tuple(float(v_) / 255 for v_ in bgr(cols[i % 3])), cv2.LINE_AA, 4); cv2.polylines(im, [P], True, (.08, .06, .07), 2, cv2.LINE_AA, 4)
    return im
def slashes(im, cam, at, t, n=9, seed=1, r0=1.2, r1=3.6, col=(.08, .06, .07)):
    """Short radiating strokes round a knock or a clash."""
    if not 0 <= t < .22: return im
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(at, float)[None])[0]; k = cam.f / q[2]; r = np.random.default_rng(seed); u = t / .22
    for i in range(n): a = 2 * np.pi * (i + r.uniform(-.2, .2)) / n; l0, l1 = (r0 + (r1 - r0) * u ** .6) * k, (r0 + (r1 - r0) * min(1, u + .45) ** .6) * k * r.uniform(.8, 1.1); d = np.array([math.cos(a), math.sin(a)]); n_ = np.array([-d[1], d[0]]) * k * .07 * (1 - u); P = np.array([q[:2] + d * l0 + n_, q[:2] + d * l1, q[:2] + d * l0 - n_]); cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], col, cv2.LINE_AA, 4)
    return im
