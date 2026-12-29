"""The stray dogs: one smooth body grown from capsules, a small skeleton, a painted coat and pen marks."""
import functools
from garb import *
from inkedkit import mh

for n, c in dict(fur="#c98d45", fur_d="#7d4f28", fur_l="#eccb8f", fur2="#8f8078", fur2_d="#4d4348", fur2_l="#d0c4b6", earin="#a5564a", gum="#8f2f3a", tongue_="#e0647a", fang="#fbf4e2", dogeye="#f2c431", nose_="#241a20").items(): colour(n, c)
NECK, HEAD, JAW = np.array([0, 6.2, 2.7]), np.array([0, 8.1, 4.5]), np.array([0, 7.75, 5.0]); C0 = np.array([0, 5.4, 0.])
LEG = {"f": ((.85, 5.4, 2.1), (.9, 2.7, 1.7), (.9, .55, 1.95), -1), "h": ((.85, 5.4, -2.6), (.95, 2.7, -3.5), (.9, .55, -3.0), -1)}
def _caps():
    c = [("body", (0, 5.6, -2.5), (0, 5.3, 1.9), 1.15, 1.75, .82), ("body", (0, 5.0, 1.2), (0, 5.4, 2.4), 1.55, 1.25, .85), ("neck", (0, 6.0, 2.4), (0, 7.8, 4.2), 1.30, 1.0, .85), ("head", (0, 8.2, 4.4), (0, 8.15, 5.0), 1.18, 1.0, .95), ("head", (0, 7.95, 5.2), (0, 7.75, 7.3), .74, .52, .88)]
    for s, n in ((1, "L"), (-1, "R")):
        m = np.array([s, 1, 1])
        for k in "fh": a, b, l, _ = LEG[k]; a, b, l = np.array(a) * m, np.array(b) * m, np.array(l) * m; c += [(k + "u" + n, a, b, 1.0 if k == "f" else 1.35, .46 if k == "f" else .52, .8), (k + "l" + n, b, l, .44, .33, 1.), (k + "f" + n, l + [0, -.15, 0], l + [0, -.22, .65], .40, .36, 1.1)]
    return c
def grow(caps, st=.17, kb=.38, ks=.18):
    from skimage.measure import marching_cubes
    caps = [(n, np.array(a, float), np.array(b, float), ra, rb, sx) for n, a, b, ra, rb, sx in caps]; P = np.array([q for c in caps for q in c[1:3]]); lo, hi = P.min(0) - 2.4, P.max(0) + 2.4; n = ((hi - lo) / st).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + st * np.arange(n[i]) for i in range(3)], indexing="ij"), -1); f = None
    def dist(p, a, b, ra, rb, sx): q = p - a; d = b - a; t = np.clip((q @ d) / (d @ d + 1e-9), 0, 1); e = q - t[..., None] * d; return np.sqrt((e[..., 0] / sx) ** 2 + e[..., 1] ** 2 + e[..., 2] ** 2) - (ra + (rb - ra) * t)
    for c in caps: d = dist(g, *c[1:]); k = kb if c[0] in ("body", "neck", "head") else ks; f = d if f is None else -k * np.logaddexp(-f / k, -d / k)
    V, T, _, _ = marching_cubes(f, 0., spacing=(st,) * 3); V = V + lo; T = T.astype(np.int64); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if np.einsum("ij,ij->", N, V[T].mean(1) - V.mean(0)) < 0: T = T[:, ::-1]
    names = list(dict.fromkeys(c[0] for c in caps)); D = np.full((len(V), len(names)), 1e3)
    for c in caps: j = names.index(c[0]); D[:, j] = np.minimum(D[:, j], np.maximum(dist(V, *c[1:]), 0))
    for j, nm in enumerate(names):
        if len(nm) == 3: D[(V[:, 0] * (1 if nm[-1] == "L" else -1)) < 0, j] = 1e3
    w = 1 / (D + .16) ** 4; w /= w.sum(1, keepdims=True); T = np.ascontiguousarray(T); return dict(V=V, T=T, W=w, names=names, an=Anchors(V, T), N=vnormals(V, T))
@functools.lru_cache(None)
def rest(): return grow(_caps())

class DogPose:
    """root: (x, height, z). feet: {"fL": (forward, up, pitch)}. jaw 0 shut .. 1 wide open. neck, head: degrees, + is down."""
    def __init__(s, root=(0, 0, 0), yaw=0., pitch=0., feet=None, neck=0., head=0., turn=0., jaw=0., roll=0., tail=0., size=1.):
        D = rest(); s.D, s.k, s.jaw, s.tail = D, size, jaw, tail; k = size; R0 = euler(0, yaw, 0); Rb = R0 @ euler(pitch, 0, roll); base = np.array([root[0], GROUND + root[1], root[2]], float); s.R0 = R0
        place = lambda p: base + k * (R0 @ C0 + Rb @ (np.asarray(p, float) - C0)); Rg, P, H_ = {}, {}, {}; Rg["body"], P["body"], H_["body"] = Rb, place(C0), C0
        Rn = Rb @ euler(neck, turn * .4, 0); Rg["neck"], P["neck"], H_["neck"] = Rn, place(NECK), NECK; Rh = Rn @ euler(head, turn * .6, 0); Rg["head"], P["head"], H_["head"] = Rh, P["neck"] + k * Rn @ (HEAD - NECK), HEAD; feet = feet or {}
        for q in "fh":
            for S, sx in (("L", 1), ("R", -1)):
                m = np.array([sx, 1, 1]); a, b, l = (np.array(v, float) * m for v in LEG[q][:3]); dz, dy, pit = feet.get(q + S, (0, 0, 0)); tgt = base + R0 @ (k * l + np.array([0, dy, dz])); A = place(a); L1, L2 = k * np.linalg.norm(b - a), k * np.linalg.norm(l - b); v = tgt - A; dd = np.linalg.norm(v); dm = (L1 + L2) * .997
                if dd > dm: tgt = A + v / dd * dm; dd = dm
                u = nrm(tgt - A); w = (L1 ** 2 - L2 ** 2 + dd ** 2) / (2 * dd); y = math.sqrt(max(0, L1 ** 2 - w * w)); pole = R0 @ np.array([0, 0, -1.]); M = A + u * w + nrm(pole - u * np.dot(pole, u)) * y
                Rg[q + "u" + S], P[q + "u" + S], H_[q + "u" + S] = mh.between(b - a, Z, M - A, R0 @ Z), A, a; Rg[q + "l" + S], P[q + "l" + S], H_[q + "l" + S] = mh.between(l - b, Z, tgt - M, R0 @ Z), M, b; Rg[q + "f" + S], P[q + "f" + S], H_[q + "f" + S] = R0 @ euler(pit, 0, 0), tgt, l
        s.Rg, s.P, s.H = Rg, P, H_; V = np.zeros_like(D["V"])
        for j, nm in enumerate(D["names"]): V += D["W"][:, j, None] * (k * (D["V"] - H_[nm]) @ Rg[nm].T + P[nm])
        s.V = V
    def at(s, b, p): return s.P[b] + s.k * (np.asarray(p, float) - s.H[b]) @ s.Rg[b].T
def dog_run(dist, x=0., z0=0., yaw=0., seed=0, stride=15., jaw=.5, turn=0., size=1., head=0., bite=None):
    """A gallop: fore legs gather and reach together, then the hind legs drive."""
    ph = dist / stride + seed * .37; F = {}; w = 2 * math.pi * ph
    for q, o in (("fL", 0.), ("fR", .12), ("hL", .52), ("hR", .62)):
        a = w - 2 * math.pi * o; c = math.cos(a); F[q] = ((3.1 * c + (.5 if q[0] == "f" else -.2)) * size, max(0., 2.1 * math.sin(a + math.pi)) * size, 30 * max(0, -c) - 18 * max(0, c))
    d = euler(0, yaw, 0) @ Z; b = math.sin(w + .6)
    return DogPose((x + d[0] * dist, (.5 + .55 * b) * size, z0 + d[2] * dist), yaw, -7 * math.sin(w - .3), F, 20 + 7 * b, -16 - 6 * b + head, turn, jaw if bite is None else bite, 0, .5 + .4 * b, size)

class Dog:
    """One dog in a scene. coat 0 tan, 1 grey."""
    def __init__(s, p, coat=0, seed=0, lw=1., blur=0., grade=None, angry=1., look=(0, 0), group=None, sdir=None, shadow=True, z=None, slaver=0.): s.p, s.seed, s.lw, s.blur, s.grade, s.angry, s.look, s.group, s.sdir, s.shadow, s.z, s.c, s.slaver = p, seed, lw, blur, grade, angry, look, group, sdir, shadow, z, ("fur", "fur2")[coat], slaver
    def prep(s, skirts):
        p, D, c = s.p, s.p.D, s.c; k = p.k; m = Mesh(p.V, D["T"], np.full(len(D["T"]), ID[c]), "dog"); m.A = D["V"]
        def paint(a):
            x, y, z = a.T; j = .14 * np.sin(z * 9 + x * 5) + .10 * np.sin(z * 17 + y * 6); id = np.full(len(a), ID[c]); id[(y > 6.25 + j - .10 * z) & (z < 2.6) & (y > 5.9)] = ID[c + "_d"]; id[(y < 4.75 + j) & (np.abs(x) < .85) & (z < 3.4) & (y > 3.4)] = ID[c + "_l"]; id[(z > 2.2) & (z + .75 * (6.4 - y) > 3.2 + j) & (y < 7.0)] = ID[c + "_l"]; id[(z > 5.35 + j * .5) & (y < 8.25)] = ID[c + "_l"]; id[(z > 5.6) & (np.abs(x) < .16) & (y > 8.1)] = ID[c + "_d"]; id[(y < 1.0 + j) & (y > .0)] = ID[c + "_l"]; return id
        m.paint = paint; m.edges = [ID[c + "_d"], ID[c + "_l"]]; o = [m]; W_ = lambda q: np.array([p.at("head", v) for v in q]); g = p.jaw
        Rj = rot(X, 46 * g); jaw = lambda q: W_((np.asarray(q, float) - JAW) @ Rj.T + JAW)
        o.append(tube(jaw([(0, 7.42, 4.9), (0, 7.30, 5.6), (0, 7.26, 6.4), (0, 7.30, 7.0)]), k * np.array([.62, .52, .44, .26]), c + "_l", "horn", 14, flat=.62))
        if g > .08:
            o.append(tube(jaw([(0, 7.52, 5.0), (0, 7.48, 5.8), (0, 7.48, 6.8)]), k * np.array([.50, .42, .22]), "gum", "horn", 12, flat=.35)); o.append(tube(jaw([(.05, 7.62, 5.2), (.05, 7.66, 6.2), (.12, 7.56, 7.1 + .4 * g)]), k * np.array([.30, .32, .16]), "tongue_", "horn", 12, flat=.35))
            for sg in (-1, 1): o.append(tube(jaw([(sg * .30, 7.42, 6.65), (sg * .31, 7.98, 6.74)]), k * np.array([.12, .015]), "fang", "ring", 8)); [o.append(tube(jaw([(sg * .40, 7.44, zz), (sg * .40, 7.70, zz)]), k * np.array([.11, .02]), "fang", "ring", 6)) for zz in (5.6, 5.95, 6.3)]
        for sg in (-1, 1):
            if g > .08: o.append(tube(W_([(sg * .36, 7.52, 6.95), (sg * .37, 6.92, 7.0)]), k * np.array([.14, .015]), "fang", "ring", 8)); [o.append(tube(W_([(sg * .42, 7.40, zz), (sg * .42, 7.12, zz)]), k * np.array([.11, .02]), "fang", "ring", 6)) for zz in (5.8, 6.15, 6.5)]
            e = [(sg * .72, 8.95, 4.35), (sg * 1.05, 9.75, 4.15 - .25 * s.angry), (sg * 1.25, 10.55, 3.95 - .7 * s.angry)]; ear = tube(W_(e), k * np.array([.56, .44, .03]), c + "_d", "horn", 12, flat=.42); o.append(ear); e2 = [np.array(q) + [0, -.05, .16] for q in e]; o.append(tube(W_([e2[0], e2[1], np.array(e2[2]) - [0, .35, 0]]), k * np.array([.34, .26, .02]), "earin", "ring", 10, flat=.4))
        o.append(tube(W_([(0, 8.02, 7.45), (0, 7.98, 7.82)]), k * np.array([.34, .22]), "nose_", "horn", 12)); ta = p.tail; q = np.array([(0, 6.0, -3.3), (0, 6.5 + 1.0 * ta, -4.4), (.2, 7.0 + 1.8 * ta, -5.5), (.3, 7.3 + 2.2 * ta, -6.5)]); o.append(tube(np.array([p.at("body", v) for v in q]), k * np.array([.40, .48, .42, .04]), c + "_d", "horn", 12)); s.ms = o; return s
    def pos(s): return s.p.P["body"]
    def head(s): V = s.p.V; lo, hi = V.min(0) - 2.2, V.max(0) + 2.2; return np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1] + 1.8, hi[1]) for z in (lo[2], hi[2])])
    def draw(s, cam, boil, k, sc=None, others=()):
        p, D, an = s.p, s.p.D, s.p.D["an"]; V = p.V; hr = p.Rg["head"]; N = vnormals(V, D["T"]); r = np.random.default_rng(s.seed + 3)
        def marks(cv, cam_, W0, ppu):
            A, dv = _fur(); P3 = an.at(V, A); n = nrm(an.at(N, A)); vis = np.einsum("ij,ij->i", n, nrm(cam_.pos - P3)); pr = cam_.proj(P3 + n * .04); ok = cv.sc.visible(pr, .35); names = D["names"]
            for i in np.where(ok & (vis > .05))[0]: d = p.R0 @ dv[i]; d = nrm(d - n[i] * np.dot(d, n[i])); L = .55 * p.k; q = cam_.proj(np.array([P3[i], P3[i] + d * L * .5 + n[i] * .05, P3[i] + d * L + np.array([0, -.10, 0]) * p.k]))[:, :2]; cv.line(q, W0 * .5, sm=0, t0=.2, t1=1, seed=i, z=pr[i, 2], bias=.4)
            for sg in (-1, 1):
                a = an.pin([np.array([sg * .72, 8.55, 5.45])]); c = an.at(V, a)[0]; e = nrm(an.at(N, a)[0]); pc = cam_.proj(c[None])
                if np.dot(e, nrm(cam_.pos - c)) < .02 or not cv.sc.visible(pc, .4)[0]: continue
                fx = nrm(hr @ np.array([-sg, 0, .55]) - e * np.dot(hr @ np.array([-sg, 0, .55]), e)); fy = nrm(np.cross(e, fx)); fy = fy * np.sign(np.dot(fy, hr @ Y)); th = np.linspace(0, 2 * np.pi, 30); r_ = .33 * p.k; E = lambda kx, ky, ox=0, oy=0, t_=th: cam_.proj(c + e * .06 + (fx * (np.cos(t_) * kx + ox)[:, None] + fy * (np.sin(t_) * ky + oy)[:, None]) * r_)[:, :2]; kw = dict(z=pc[0, 2], bias=.4)
                cv.poly(E(1.25, 1.1), C["nose_"], **kw); cv.poly(E(1, .86), C["dogeye"], **kw); cv.poly(E(.42, .5, .15 + .3 * s.look[0], .3 * s.look[1]), C["ink"], **kw); cv.poly(E(.14, .16, .30, .25), C["white"], **kw)
                lid = np.array([(-1.4, 1.25), (-.2, 1.2), (1.3, .45), (1.5, .05), (.9, .20), (0, .62 - .35 * s.angry), (-1.0, .9)]) if s.angry > .3 else np.array([(-1.3, .5), (0, 1.35), (1.3, .5), (0, .95)]); cv.poly(cam_.proj(c + e * .08 + (fx * lid[:, :1] + fy * lid[:, 1:]) * r_)[:, :2], C[s.c + "_d"], **kw); ln = np.array([(-1.4, 1.0), (0, .62 - .35 * s.angry), (1.55, .02 if s.angry > .3 else .5)]); cv.line(cam_.proj(c + e * .09 + (fx * ln[:, :1] + fy * ln[:, 1:]) * r_)[:, :2], W0 * 1.5, sm=0, **kw)
                for j in range(3): q = np.array([(sg * (.50 + .02 * j), 8.05 + .10 * j, 6.7 - .32 * j), (sg * (.56 + .02 * j), 7.85 + .08 * j, 6.5 - .32 * j)]); q3 = np.array([p.at("head", v) for v in q]); cv.line(cam_.proj(q3)[:, :2], W0 * .7 * s.angry + .01, sm=0, z=pc[0, 2], bias=.8)
        return render_obj(s.ms, cam, p.P["body"] * .5 + p.P["head"] * .5, s.lw, boil, marks, s.sdir, None, s.grade, k, sc, others, extra=s.head())
@functools.lru_cache(None)
def _fur():
    D = rest(); V, T = D["V"], D["T"]; c = V[T].mean(1); r = np.random.default_rng(5); ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); ok = np.where((c[:, 1] > 2.6) & (c[:, 2] < 5.0))[0]; i = ok[r.choice(len(ok), 170, p=ar[ok] / ar[ok].sum())]; return D["an"].pin(list(c[i])), np.c_[r.normal(0, .15, 170), -.45 + r.normal(0, .15, 170), np.full(170, -1.)]
