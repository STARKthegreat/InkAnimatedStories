"""Goats, a vulture, old bones: smooth inked bodies grown from capsules, like the kit's cattle."""
import functools
from inkedkit import *
from inkedkit import mh
from inkedkit.mh import euler

def capsule_mesh(caps, st=.16, soft=.22, pad=.6):
    """caps: (name, a, b, radius a, radius b, squash across). Returns vertices, triangles and which capsule each vertex belongs to."""
    from skimage.measure import marching_cubes
    lo = np.min([np.minimum(c[1], c[2]) - max(c[3], c[4]) for c in caps], 0) - pad; hi = np.max([np.maximum(c[1], c[2]) + max(c[3], c[4]) for c in caps], 0) + pad; n = ((hi - lo) / st).astype(int) + 2; g = np.stack(np.meshgrid(*[lo[i] + st * np.arange(n[i]) for i in range(3)], indexing="ij"), -1); f = None
    def dist(p, a, b, ra, rb, sx): a, b = np.array(a, float), np.array(b, float); q = p - a; d = b - a; t = np.clip((q @ d) / (d @ d + 1e-9), 0, 1); e = q - t[..., None] * d; return np.sqrt((e[..., 0] / sx) ** 2 + e[..., 1] ** 2 + e[..., 2] ** 2) - (ra + (rb - ra) * t)
    for c in caps: d = dist(g, *c[1:]); f = d if f is None else -soft * np.logaddexp(-f / soft, -d / soft)
    V, T, _, _ = marching_cubes(f, 0., spacing=(st,) * 3); V = V + lo; T = T.astype(np.int64); nn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if np.einsum("ij,ij->", nn, V[T].mean(1) - V.mean(0)) < 0: T = T[:, ::-1]
    names = list(dict.fromkeys(c[0] for c in caps)); D = np.full((len(V), len(names)), 1e3)
    for c in caps: j = names.index(c[0]); D[:, j] = np.minimum(D[:, j], np.maximum(dist(V, *c[1:]), 0))
    for j, nm in enumerate(names):
        if len(nm) == 3 and nm[-1] in "LR": D[(V[:, 0] * (1 if nm[-1] == "L" else -1)) < 0, j] = 1e3
    w = 1 / (D + .10) ** 4; w /= w.sum(1, keepdims=True); return V, np.ascontiguousarray(T), names, w

# ---------------------------------------------------------------- goats
GLEG = {"f": dict(top=(.72, 4.9, 1.55), mid=(.74, 2.6, 1.45), low=(.74, .62, 1.5), bend=1), "h": dict(top=(.72, 5.0, -2.5), mid=(.76, 2.7, -3.15), low=(.76, .62, -2.85), bend=-1)}
GJ = {"neck": (0, 5.7, 1.9), "head": (0, 7.7, 3.35)}
def _gcaps():
    c = [("body", (0, 5.35, -2.6), (0, 5.25, 1.5), 1.25, 1.28, .92), ("body", (0, 4.85, -1.8), (0, 4.75, 1.0), 1.28, 1.25, 1.), ("body", (0, 5.0, 1.7), (0, 5.3, 2.1), 1.02, .85, .9), ("neck", (0, 5.6, 1.9), (0, 7.5, 3.3), .92, .60, .78), ("head", (0, 7.75, 3.35), (0, 7.55, 3.95), .66, .60, .86), ("head", (0, 7.5, 3.95), (0, 6.75, 5.05), .55, .36, .82), ("head", (0, 6.9, 4.0), (0, 6.55, 4.85), .40, .28, .7)]
    for s, n in ((1, "L"), (-1, "R")):
        c += [("fu" + n, (s * .68, 5.0, 1.6), (s * .74, 2.7, 1.45), .66, .30, .85), ("fl" + n, (s * .74, 2.6, 1.45), (s * .74, .75, 1.5), .27, .20, 1.), ("ff" + n, (s * .74, .62, 1.5), (s * .74, .24, 1.68), .23, .28, 1.),
              ("hu" + n, (s * .66, 5.1, -2.5), (s * .76, 2.9, -3.05), .92, .36, .8), ("hl" + n, (s * .76, 2.7, -3.15), (s * .76, .75, -2.85), .30, .21, 1.), ("hf" + n, (s * .76, .62, -2.85), (s * .76, .24, -2.66), .23, .28, 1.)]
    return c
@functools.lru_cache(None)
def goat_rest(): V, T, names, W_ = capsule_mesh(_gcaps(), .15, .20); return dict(V=V, T=T, W=W_, names=names, an=Anchors(V, T), N=vnormals(V, T))
class GoatPose:
    def __init__(s, x=0, z=0, yaw=0., feet=None, neck=0., head=0., turn=0., lift=0., pitch=0., ear=0., tail=0., k=1.):
        D = goat_rest(); s.D = D; s.k = k; R0 = euler(0, yaw, 0); Rb = R0 @ euler(pitch, 0, 0); c = np.array([0, 5.2, -.6]); base = np.array([x, GROUND + lift, z], float); s.R0 = R0; s.ear, s.tail = ear, tail
        place = lambda p: base + k * (Rb @ (np.asarray(p, float) - c) + R0 @ c); Rg, P, H_ = {}, {}, {}; Rg["body"], P["body"], H_["body"] = Rb, place(c), c; jn, jh = (np.array(GJ[q], float) for q in ("neck", "head"))
        Rn = Rb @ euler(neck, turn * .5, 0); Rg["neck"], P["neck"], H_["neck"] = Rn, place(jn), jn; Rh = Rn @ euler(head, turn * .5, 0); Rg["head"], P["head"], H_["head"] = Rh, P["neck"] + k * (Rn @ (jh - jn)), jh; feet = feet or {}
        for q in "fh":
            for S, sx in (("L", 1), ("R", -1)):
                L = GLEG[q]; m = np.array([sx, 1, 1]); a, b, l = (np.array(L[w], float) * m for w in ("top", "mid", "low")); dz, dy, pit = feet.get(q + S, (0, 0, 0)); tgt = base + k * (R0 @ (l + [0, dy, dz])); A = place(a); L1, L2 = k * np.linalg.norm(b - a), k * np.linalg.norm(l - b); v = tgt - A; dd = np.linalg.norm(v); dm = (L1 + L2) * .998
                if dd > dm: tgt = A + v / dd * dm; dd = dm
                u = nrm(tgt - A); w = (L1 ** 2 - L2 ** 2 + dd ** 2) / (2 * dd); y = math.sqrt(max(0, L1 ** 2 - w * w)); rp = np.array([0, 0, 1.]); pole = R0 @ (rp * L["bend"]); M = A + u * w + nrm(pole - u * np.dot(pole, u)) * y
                Rg[q + "u" + S] = mh.between(b - a, rp, M - A, R0 @ rp); P[q + "u" + S] = A; H_[q + "u" + S] = a; Rg[q + "l" + S] = mh.between(l - b, rp, tgt - M, R0 @ rp); P[q + "l" + S] = M; H_[q + "l" + S] = b; Rg[q + "f" + S] = R0 @ euler(pit, 0, 0); P[q + "f" + S] = tgt; H_[q + "f" + S] = l
        s.Rg, s.P, s.H = Rg, P, H_; V = np.zeros_like(D["V"])
        for j, nm in enumerate(D["names"]): V += D["W"][:, j, None] * (k * (D["V"] - H_[nm]) @ Rg[nm].T + P[nm])
        s.V = V
    def at(s, b, p): return s.P[b] + s.k * (np.asarray(p, float) - s.H[b]) @ s.Rg[b].T
GCOAT = [("#efe6d2", "#8a4a2a", .30), ("#3a2a2a", "#e9dcc2", .16), ("#a8623a", "#f0e4cc", .22), ("#cfc3b0", "#5c4640", .34)]
for i, (a, b, _) in enumerate(GCOAT): colour("goat%da" % i, a); colour("goat%db" % i, b)
def goat_walk(dist, x=0., z0=0., yaw=0., t=0., seed=0, k=1., neck=0., head=0., turn=None):
    st = 2.3 * k; cyc = st / .62; ph = dist / cyc + seed * .31; F = {}
    for q, o in (("hL", 0.), ("fL", .25), ("hR", .5), ("fR", .75)):
        u = (ph + o) % 1.
        if u < .62: F[q] = (st / k * (.5 - u / .62), 0, 0)
        else: s = (u - .62) / .38; F[q] = (st / k * (-.5 + s * s * (3 - 2 * s)), .75 * math.sin(math.pi * s), 40 * math.sin(math.pi * s) * (1 - s))
    d = euler(0, yaw, 0) @ np.array([0, 0, 1.]); b = math.sin(4 * math.pi * ph); return GoatPose(x + d[0] * dist, z0 + d[2] * dist, yaw, F, neck + 3 * math.sin(2 * math.pi * ph), head, 8 * math.sin(t * 1.7 + seed) if turn is None else turn, .05 * b, 0, .2 * math.sin(t * 7 + seed), math.sin(t * 13 + seed), k)
class Goat:
    def __init__(s, p, coat=0, lw=.95, blur=0., grade=None, group=None, sdir=None, shadow=True, open=0., z=None, eye=1.): s.p, s.coat, s.lw, s.blur, s.grade, s.group, s.sdir, s.shadow, s.open, s.z, s.eye = p, coat, lw, blur, grade, group, sdir, shadow, open, z, eye
    def prep(s, skirts):
        p, D, co = s.p, s.p.D, s.coat; a_, b_ = ID["goat%da" % co], ID["goat%db" % co]; r = np.random.default_rng(co * 7 + 3); K = r.normal(0, .8, (5, 3)); ph = r.uniform(0, 6.3, 5); am = GCOAT[co][2]; m = Mesh(p.V, D["T"], np.full(len(D["T"]), a_), "goat"); m.A = D["V"]
        def paint(a): n = sum(np.sin(a @ K[i] + ph[i]) for i in range(5)) / 5 + .06 * np.sin(a[:, 0] * 7 + a[:, 2] * 8); id = np.where(n > .60 - am * 1.1, b_, a_); x, y, z = a.T; id[(z > 3.4) & (np.abs(x) < .17) & (y > 6.6)] = b_; id[(z > 4.98) & (y > 6.45)] = ID["clay_d"]; id[y < .38] = ID["ink"]; return id
        m.paint = paint; m.edges = [b_, ID["clay_d"]]; o = [m]
        for sg in (-1, 1):
            t = np.linspace(0, 1, 12); q = np.c_[sg * (.24 + .30 * t), 8.25 + 1.35 * t - .35 * t * t, 3.35 - .25 * t - 1.0 * t * t]; o.append(tube(np.array([p.at("head", v) for v in q]), s.p.k * (.21 * (1 - t) ** .6 + .03), "hornc", "horn", 10))
            e = np.linspace(0, 1, 9); w = .30 * np.sin(np.pi * np.clip(e, .04, 1) ** .7); c = np.c_[sg * (.50 + 1.05 * e), 7.95 - .10 * e - (.55 - .3 * p.ear) * e * e, 3.25 - .25 * e]; V = np.array([p.at("head", v) for i in range(9) for v in (c[i] + [0, w[i], .06], c[i] + [0, 0, -.09], c[i] + [0, -w[i], .06])]); T = tris([[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(8) for j in range(2)]); o.append(Mesh(V, T, np.full(len(T), a_), "ear", contour=False))
        tl = np.linspace(0, 1, 6); o.append(tube(np.array([p.at("body", (.25 * p.tail * u, 6.1 + 1.0 * u, -3.65 - .75 * u)) for u in tl]), p.k * .24 * (1.1 - .75 * tl), "goat%da" % co, "horn", 8)); s.ms = o; return s
    def pos(s): return s.p.P["body"]
    def head(s): return s.p.V[:4]
    def draw(s, cam, boil, k, sc=None, others=()):
        p, D = s.p, s.p.D; an, V = D["an"], p.V; dark = s.coat == 1; ln = bgr("#8d7c78") if dark else INKC
        def mk(cv, cam_, W0, ppu):
            L = liner(cv, cam_, boil); N = vnormals(V, D["T"]); hr = p.Rg["head"]
            for a in _gmarks():
                P3 = an.at(V, a)
                if np.einsum("ij,ij->i", an.at(N, a), nrm(cam_.pos - P3)).mean() > .05: L(P3, W0 * .42, t=5, eps=.12, col=ln)
            for sg in (-1, 1):                                  # the eye, with its flat pupil, and the mouth
                a = an.pin([np.array([sg * .50, 7.72, 3.92])]); q3 = an.at(V, a)[0]; n = nrm(an.at(N, a)[0]); vs = np.dot(n, nrm(cam_.pos - q3)); zz = cam_.proj(q3[None])[0, 2]
                if vs > .08 and cv.sc.visible(cam_.proj(q3[None]), .3)[0]:
                    th = np.linspace(0, 2 * np.pi, 20); fz, fy = hr @ nrm([0, -.45, 1.]), hr @ nrm([0, 1., .45]); E = lambda kx, ky: cam_.proj(q3 + n * .03 + (fz * (np.cos(th) * kx)[:, None] + fy * (np.sin(th) * ky)[:, None]) * .17 * p.k)[:, :2]; cv.poly(E(1.25, .95 * s.eye), C["gold"], z=zz, bias=.3); cv.poly(E(.75, .26), C["ink"], z=zz, bias=.3); cv.line(E(1.25, .95 * s.eye), W0 * .7, z=zz, bias=.3, sm=0, t0=0, t1=0)
                L(np.array([p.at("head", (sg * u, 6.52 - .10 * abs(u) * 4 - .02, 5.18 - 1.6 * abs(u) ** 1.2 * 1.4)) for u in np.linspace(0, .30, 8)]) if 0 else an.at(V, an.cast(catmull([(5.15, 6.62), (4.75, 6.68), (4.35, 6.92)], 5), "x", sg)), W0 * .7, t=6, eps=.15, col=ln)
            for j in range(5): b = p.at("head", (-.12 + .06 * j, 6.42, 4.55)); lock(cv, cam_, W0, ppu, boil, np.array([b, b + p.k * (hr @ np.array([(j - 2) * .05, -.35, .05])), b + p.k * (hr @ np.array([(j - 2) * .09, -.95 + .08 * abs(j - 2), -.05]))]), .10 * p.k, C["goat%da" % s.coat], z=cam_.proj(b[None])[0, 2] - .2, seed=j, inner=0)
        return render_obj(s.ms, cam, V.mean(0), s.lw, boil, mk, others=others, scale=k, sc=sc, grade=s.grade, shadow_dir=s.sdir, extra=np.array([p.at("head", (0, 5.0, 4.6)), p.at("head", (0, 9.8, 3))]))
@functools.lru_cache(None)
def _gmarks():
    D = goat_rest(); V, T, an = D["V"], D["T"], D["an"]; r = np.random.default_rng(5); c = V[T].mean(1); ok = np.where(c[:, 1] > .9)[0]; ar = np.linalg.norm(np.cross(V[T[ok, 1]] - V[T[ok, 0]], V[T[ok, 2]] - V[T[ok, 0]]), axis=1); o = []
    for i in ok[r.choice(len(ok), 150, p=ar / ar.sum())]: d = np.array([0, -.24, -.14]) * r.uniform(.6, 1.4); o.append(an.pin([c[i], c[i] + d * .5, c[i] + d]))
    return o

# ---------------------------------------------------------------- bones
def moved(m, R=np.eye(3), at=(0, 0, 0), k=1.): m = Mesh(k * m.V @ np.asarray(R).T + np.asarray(at, float), m.T, m.mat, m.name, m.contour, m.border, m.quiet, m.two, m.lw); return m
@functools.lru_cache(None)
def _skull():
    c = [("s", (0, 0, 0), (0, -.1, 1.1), 1.02, .92, .95), ("s", (0, -.15, 1.2), (0, -.62, 3.5), .80, .50, .82), ("s", (0, -.62, 3.4), (0, -.72, 4.0), .50, .42, 1.1), ("s", (-.72, .42, -.05), (.72, .42, -.05), .42, .42, 1.), ("s", (0, -.75, .9), (0, -1.0, 2.6), .52, .30, .9)]
    V, T, _, _ = capsule_mesh(c, .12, .16); return V, T
def skull(R, at, k=1.):
    """A cow's skull with its horns, long picked clean. It faces +z."""
    V, T = _skull(); m = Mesh(k * V @ R.T + at, T, np.full(len(T), ID["bone"]), "prop"); m.A = V
    def paint(a):
        x, y, z = np.abs(a[:, 0]), a[:, 1], a[:, 2]; id = np.full(len(a), ID["bone"]); id[(np.hypot((z - 1.15) / .46, (y - .10) / .38) < 1 + .06 * np.sin(y * 20)) & (x > .52)] = ID["ink"]; id[(z > 3.72) & (np.hypot((x - .24) / .16, (y + .42) / .26) < 1)] = ID["ink"]; id[(np.hypot((z - .2) / .6, (y + .6) / .3) < 1) & (x > .6)] = ID["bone_d"]; return id
    m.paint = paint; m.edges = [ID["ink"], ID["bone_d"]]; o = [m]; t = np.linspace(0, 1, 18)
    for sg in (-1, 1): q = np.c_[sg * (.9 + 2.3 * np.sin(t * 2.0) * (1 - .25 * t)), .45 + 3.6 * t ** 1.2, -.05 - .9 * t + 1.1 * t * t]; o.append(tube(k * q @ R.T + at, k * (.40 * (1 - t) ** .55 + .03), "hornc", "horn", 12))
    return o
def ribcage(at, yaw=0., n=8, k=1.):
    """Backbone and ribs, half sunk in the dust."""
    R = rot(Y, yaw); at = np.asarray(at, float); o = []; Lg = 8.6
    sp = lambda u: np.array([.12 * math.sin(u * 9), 4.35 + .55 * math.sin(math.pi * u) - 1.2 * max(0, u - .8), -Lg / 2 + Lg * u])
    o.append(tube([k * R @ sp(u) + at for u in np.linspace(0, 1, 26)], k * .24, "bone", "prop", 10))
    for i in range(17): u = (i + .5) / 17; c = sp(u); o.append(tube([k * R @ (c + [0, v, 0]) + at for v in (-.05, .35, .72 + .12 * math.sin(i * 3))], k * np.array([.20, .16, .07]), "bone", "spear", 8))
    for i in range(n):
        u = .10 + .72 * i / (n - 1); c = sp(u); big = 1 - .28 * abs(2 * u - .85)
        for sg in (-1, 1):
            t = np.linspace(0, 1, 16); l = 2.35 if not (i == 5 and sg > 0) else 1.15; a = l * t; P = np.c_[sg * 2.15 * big * np.sin(a), c[1] - (1 - np.cos(a)) * 2.55 * big, c[2] - .55 * t + 0 * t]; o.append(tube(k * P @ R.T + at, k * (.17 * (1 - .45 * t)), "bone", "spear", 9))
    return o
def bone(a, b, r=.22): a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, 13); return tube(a + (b - a) * t[:, None], r * (1 + .75 * np.exp(-((t - .02) / .07) ** 2) + .75 * np.exp(-((t - .98) / .07) ** 2)), "bone", "prop", 12)

# ---------------------------------------------------------------- the vulture
colour("vult", "#3f3230"); colour("vult_l", "#6d564c"); colour("vult_h", "#c98a78"); colour("vult_r", "#d9cbb4")
@functools.lru_cache(None)
def _vbody():
    c = [("b", (0, 2.1, -.9), (0, 2.9, .9), 1.0, .92, .95), ("b", (0, 1.7, -2.0), (0, 1.9, -1.0), .30, .70, 1.1), ("r", (0, 3.35, 1.05), (0, 3.55, 1.2), .58, .50, 1.05)]; V, T, _, _ = capsule_mesh(c, .13, .20); return V, T
def vulture(at, yaw=0., spread=0., flap=0., neck=0., turn=0., k=1., pitch=0.):
    """spread 0 folded .. 1 wings open; flap -1 down .. 1 up."""
    R = rot(Y, yaw) @ rot(X, pitch); at = np.asarray(at, float); W_ = lambda P: k * np.asarray(P, float) @ R.T + at; V, T = _vbody(); m = Mesh(W_(V), T, np.full(len(T), ID["vult"]), "prop"); m.A = V; m.paint = lambda a: np.where((a[:, 1] > 3.0 + .10 * np.sin(a[:, 0] * 14)) & (a[:, 2] > .3), ID["vult_r"], ID["vult"]); m.edges = [ID["vult_r"]]; o = [m]
    hp = np.array([0, 4.55 - 1.3 * neck, 2.0 + .7 * neck]); t = np.linspace(0, 1, 10)[:, None]; b0 = np.array([0, 3.35, 1.2]); mid = np.array([0, 3.95 - .2 * neck, 1.9 + .3 * neck]); P = (1 - t) ** 2 * b0 + 2 * t * (1 - t) * mid + t * t * hp; o.append(tube(W_(P), k * .24, "vult_h", "prop", 10))
    Rh = rot(Y, turn) @ rot(X, 20 * neck); H_ = lambda q: W_(hp + np.asarray(q, float) @ Rh.T); o.append(tube(np.array([H_(q) for q in ((0, .02, -.22), (0, .06, .05), (0, .02, .35), (0, -.04, .55))]), k * np.array([.22, .36, .31, .20]), "vult_h", "prop", 12)); o.append(tube(np.array([H_(q) for q in ((0, -.02, .5), (0, -.02, .85), (0, -.14, 1.08), (0, -.36, 1.14))]), k * np.array([.19, .17, .11, .02]), "clay_d", "prop", 10))
    for sg in (-1, 1):
        o.append(tube(W_([(sg * .38, 1.5, -.1), (sg * .42, .75, .15), (sg * .42, .08, 0)]), k * np.array([.22, .13, .10]), "vult_h", "prop", 8)); [o.append(tube(W_([(sg * .42, .10, 0), (sg * .42 + dx, .06, dz)]), k * np.array([.10, .04]), "clay_d", "spear", 6)) for dx, dz in ((0, .7), (.28, .5), (-.28, .5), (0, -.35))]
        n = 11; up, lo = [], []                                  # the wing: folded along the back, or stretched with split fingers
        for i in range(n):
            u = i / (n - 1); f = np.array([sg * (.92 + .18 * math.sin(u * 3)), 3.05 - 1.15 * u, .75 - 3.3 * u]); a = np.array([sg * (.8 + 5.4 * u), 3.0 + flap * 2.6 * u ** 1.2 + .5 * math.sin(math.pi * u), .7 + .7 * math.sin(math.pi * u * .9) - 1.1 * u * u]); c = f * (1 - spread) + a * spread
            chord = (1.15 * (1 - .5 * u) + .2) * (1 - spread) + (2.5 - .9 * u + (.55 if i % 2 else -.35) * (u > .45)) * spread; dd = np.array([sg * .10, -.75, -.55]) * (1 - spread) + np.array([0, -.10 - .15 * flap, -1.]) * spread; up.append(c); lo.append(c + dd * chord)
        VV = W_(up + [(p + q) / 2 + [0, .10, 0] for p, q in zip(up, lo)] + lo); T = tris([[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(2) for i in range(n - 1)]); w = Mesh(VV, T, np.where(np.arange(len(T)) % (2 * (n - 1)) < n - 1, ID["vult_l"], ID["vult"]), "prop", contour=False); o.append(w)
    return o, H_((0, .10, .42)), H_((.0, .1, .3)), k
def vulture_marks(info):
    _, _, _, k = info
    def f(cv, cam, W0, ppu):
        for sg in (-1, 1): pass
    return f
def soar(at, yaw, bank=0., k=1., t=0.):
    """A far vulture, only a shape in the sky."""
    R = rot(Y, yaw) @ rot(Z, bank); at = np.asarray(at, float); o = [tube((np.array([(0, 0, -1.5), (0, .05, -.6), (0, .08, .5), (0, 0, 1.3)]) * k) @ R.T + at, k * np.array([.30, .34, .32, .12]), "vult", "ear", 8)]
    for sg in (-1, 1):
        n = 9; U, L_ = [], []
        for i in range(n): u = i / (n - 1); c = np.array([sg * 4.6 * u, .9 * u * u + .12 * math.sin(t * 2.2) * u, .45 + .35 * math.sin(math.pi * u) - .7 * u * u]); U.append(c); L_.append(c + [0, 0, -(1.5 - .55 * u + (.45 if i % 2 else -.1) * (u > .6))])
        o.append(Mesh((np.array(U + L_) * k) @ R.T + at, tris([[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]), np.full(2 * (n - 1), ID["vult"]), "ear", contour=False))
    return o
