"""Zebu cattle: one smooth body grown from capsules, a small skeleton, coats painted per pixel, and pen marks."""
import math, functools
import numpy as np
from draw import *

def _caps():
    c = [("body", (0, 8.8, -4.6), (0, 8.5, 2.6), 2.15, 2.3, 1.), ("body", (0, 7.9, -2.6), (0, 7.7, 1.6), 2.25, 2.35, 1.), ("body", (0, 9.6, -5.4), (0, 9.4, -4.0), 1.75, 1.9, 1.), ("body", (0, 11.2, 1.7), (0, 11.7, 2.9), .85, 1.15, .7),
         ("body", (-1.15, 10.4, -4.4), (1.15, 10.4, -4.4), .75, .75, 1.), ("body", (0, 8.2, 3.6), (0, 8.8, 4.6), 1.9, 1.5, .9), ("neck", (0, 9.7, 4.2), (0, 11.7, 7.3), 1.65, 1.05, .72), ("neck", (0, 7.0, 4.9), (0, 9.7, 7.6), .62, .40, .42),
         ("head", (0, 12.0, 7.9), (0, 11.4, 9.0), 1.05, .92, .88), ("head", (0, 11.5, 8.9), (0, 10.1, 10.9), .82, .60, .85), ("head", (0, 10.0, 10.9), (0, 9.75, 11.15), .66, .60, 1.05), ("head", (0, 10.9, 8.4), (0, 9.8, 10.2), .72, .42, .75)]
    for s in (-1, 1):
        n = "L" if s > 0 else "R"
        c += [("fu" + n, (s * 1.35, 8.4, 3.0), (s * 1.45, 5.4, 2.5), 1.35, .86, .8), ("fu" + n, (s * 1.45, 5.4, 2.5), (s * 1.4, 3.6, 2.9), .80, .56, 1.), ("fl" + n, (s * 1.4, 3.6, 2.9), (s * 1.4, 1.0, 2.9), .56, .38, 1.), ("ff" + n, (s * 1.4, .95, 2.95), (s * 1.4, .32, 3.2), .43, .50, 1.),
              ("hu" + n, (s * 1.25, 9.2, -4.5), (s * 1.45, 6.4, -3.7), 1.65, 1.15, .8), ("hu" + n, (s * 1.45, 6.2, -3.8), (s * 1.4, 4.1, -5.4), 1.0, .54, .9), ("hl" + n, (s * 1.4, 4.1, -5.4), (s * 1.4, 1.0, -5.0), .56, .40, 1.), ("hf" + n, (s * 1.4, .95, -4.95), (s * 1.4, .32, -4.7), .44, .50, 1.)]
    return c
JOINTS = {"neck": (0, 9.6, 4.2), "head": (0, 11.9, 7.9)}

@functools.lru_cache(None)
def cow():
    from skimage.measure import marching_cubes
    st = .26; lo = np.array([-3.4, -.6, -8.2]); n = (np.array([6.8, 14.4, 20.6]) / st).astype(int); g = np.stack(np.meshgrid(*[lo[i] + st * np.arange(n[i]) for i in range(3)], indexing="ij"), -1); caps = _caps(); f = None
    def dist(p, a, b, ra, rb, sx): a, b = np.array(a, float), np.array(b, float); q = p - a; d = b - a; t = np.clip((q @ d) / (d @ d), 0, 1); e = q - t[..., None] * d; return np.sqrt((e[..., 0] / sx) ** 2 + e[..., 1] ** 2 + e[..., 2] ** 2) - (ra + (rb - ra) * t)
    for c in caps:
        d = dist(g, *c[1:]); k = .55 if c[0] in ("body", "neck") else .32
        f = d if f is None else -k * np.logaddexp(-f / k, -d / k)
    V, T, _, _ = marching_cubes(f, 0., spacing=(st,) * 3); V = V + lo; T = T[:, ::-1].astype(np.int64)
    if np.dot(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]).sum(0) * 0 + 1, [0, 0, 1]) and np.einsum("ij,ij->i", vnormals(V, T), V - V.mean(0)).mean() < 0: T = T[:, ::-1]
    names = sorted({c[0] for c in caps}); D = np.full((len(V), len(names)), 1e3)
    for c in caps: j = names.index(c[0]); D[:, j] = np.minimum(D[:, j], np.maximum(dist(V, *c[1:]), 0))
    for j, nm in enumerate(names):                              # left legs never pull on the right side
        if nm[-1] in "LR" and len(nm) == 3: D[(V[:, 0] * (1 if nm[-1] == "L" else -1)) < 0, j] = 1e3
    w = 1 / (D + .16) ** 4; w /= w.sum(1, keepdims=True); T = np.ascontiguousarray(T); an = Anchors(V, T); return dict(V=V, T=T, W=w, names=names, an=an, N=vnormals(V, T))

LEG = {"f": dict(top=(1.35, 8.4, 3.0), mid=(1.4, 3.6, 2.9), low=(1.4, 1.0, 2.9), bend=1), "h": dict(top=(1.25, 9.2, -4.5), mid=(1.4, 4.1, -5.4), low=(1.4, 1.0, -5.0), bend=-1)}
class CowPose:
    """root (x, y, z), heading (degrees about y), pitch; feet offsets per leg; neck and head angles."""
    def __init__(s, root=(0, 0, 0), yaw=0., pitch=0., feet=None, neck=0., head=0., turn=0., tail=0., roll=0.):
        D = cow(); s.D = D; R0 = euler(0, yaw, 0); Rb = R0 @ euler(pitch, 0, roll); c = np.array([0, 9., -1.]); base = np.array([root[0], GROUND + root[1], root[2]]); s.R0 = R0
        place = lambda p: base + R0 @ (np.array([0, 0, 0]) + np.array([0, 0, 0])) + Rb @ (np.asarray(p, float) - c) + R0 @ c; Rg, P, H = {}, {}, {}
        Rg["body"], P["body"], H["body"] = Rb, place(c), c; Rn = Rb @ euler(neck, turn * .5, 0); jn = np.array(JOINTS["neck"], float); jh = np.array(JOINTS["head"], float); Rg["neck"], P["neck"], H["neck"] = Rn, place(jn), jn; Rh = Rn @ euler(head, turn * .5, 0); Rg["head"], P["head"], H["head"] = Rh, P["neck"] + Rn @ (jh - jn), jh
        feet = feet or {}
        for k in ("f", "h"):
            for S, sx in (("L", 1), ("R", -1)):
                L = LEG[k]; m = np.array([sx, 1, 1]); a, b, l = (np.array(L[q], float) * m for q in ("top", "mid", "low")); dz, dy, pit = feet.get(k + S, (0, 0, 0)); tgt = base + R0 @ (l + [0, dy, dz]); A = place(a); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(l - b); v = tgt - A; dd = np.linalg.norm(v); dm = (L1 + L2) * .998
                if dd > dm: tgt = A + v / dd * dm; dd = dm
                u = nrm(tgt - A); x = (L1 ** 2 - L2 ** 2 + dd ** 2) / (2 * dd); y = math.sqrt(max(0, L1 ** 2 - x * x)); pole = R0 @ np.array([0, 0, 1. if L["bend"] > 0 else -1.]); q = nrm(pole - u * np.dot(pole, u)); M = A + u * x + q * y; rp = np.array([0, 0, 1.])
                Rg[k + "u" + S] = mh.between(b - a, rp, M - A, R0 @ rp); P[k + "u" + S] = A; H[k + "u" + S] = a; Rg[k + "l" + S] = mh.between(l - b, rp, tgt - M, R0 @ rp); P[k + "l" + S] = M; H[k + "l" + S] = b
                Rg[k + "f" + S] = R0 @ euler(pit, 0, 0); P[k + "f" + S] = tgt; H[k + "f" + S] = l
        s.Rg, s.P, s.H = Rg, P, H; V = np.zeros_like(D["V"])
        for j, nm in enumerate(D["names"]): V += D["W"][:, j, None] * ((D["V"] - H[nm]) @ Rg[nm].T + P[nm])
        s.V = V; s.tail = tail; s.feet_w = [P[k + "f" + S] for k in "fh" for S in "LR"]
    def at(s, b, p): return s.P[b] + (np.asarray(p, float) - s.H[b]) @ s.Rg[b].T

COATS = [("#a8482a", "#f0e4cf", .15, .9), ("#efe3cd", "#a4452a", .5, .55), ("#2b2028", "#efe3cd", .16, .8), ("#cf8a3d", "#f0e4cf", .1, .9), ("#8f8a96", "#e8dcc8", .3, .8), ("#6d3423", "#e6d5b8", .28, .7)]
for i, (a, b, *_) in enumerate(COATS): C["coat%da" % i], C["coat%db" % i] = bgr(a), bgr(b)
import chars as _c, draw as _d
ID.update({k: i for i, k in enumerate(C)}); _d.LUT = _c.LUT = LUT = np.array(list(C.values()), np.uint8)

def cow_meshes(p, coat=0, seed=0):
    D = p.D; m = Mesh(p.V, D["T"], np.full(len(D["T"]), ID["coat%da" % coat]), "cow", quiet=None); r = np.random.default_rng(seed + 3); K = r.normal(0, .55, (5, 3)); ph = r.uniform(0, 6.3, 5); a_, b_ = ID["coat%da" % coat], ID["coat%db" % coat]; am = COATS[coat][2]; m.A = D["V"]
    def paint(a):
        n = sum(np.sin(a @ K[i] + ph[i]) for i in range(5)) / 5 + .07 * np.sin(a[:, 0] * 5 + a[:, 2] * 6) * np.sin(a[:, 1] * 6); id = np.where(n > .55 - am * 1.1, b_, a_); x, y, z = a.T
        id[(y < 6.9) & (z > -4) & (z < 4) & (np.abs(x) < 1.8) & (y > 4)] = b_ if coat in (0, 2, 5) else id[(y < 6.9) & (z > -4) & (z < 4) & (np.abs(x) < 1.8) & (y > 4)]
        id[(z > 10.65) & (y > 8.5)] = ID["clay_d"]; id[y < .62] = ID["ink"]; return id
    m.paint = paint; m.edges = [b_, ID["clay_d"]] if coat not in (1,) else [a_, ID["clay_d"]]; out = [m]
    for s in (-1, 1):
        t = np.linspace(0, 1, 18); q = np.c_[s * (.55 + 1.9 * np.sin(t * 2.2) * (1 - .35 * t)), 12.75 + 4.3 * t ** 1.15, 7.65 - 1.1 * t + 1.5 * t * t]; out.append(tube(np.array([p.at("head", v) for v in q]), .36 * (1 - t) ** .55 + .03, "hornc", "horn", 12))
        e = np.linspace(0, 1, 12); w = .46 * np.sin(np.pi * np.clip(e, .03, 1) ** .75); c = np.c_[s * (.8 + 1.7 * e), 12.35 - .25 * e - .55 * e * e, 7.75 - .35 * e]; V = []
        for i in range(12): V += [c[i] + [0, w[i], .10], c[i] + [0, 0, -.12], c[i] + [0, -w[i], .10]]
        V = np.array([p.at("head", v) for v in V]); Q = [[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(11) for j in range(2)]; T = tris(Q); out.append(Mesh(V, T, np.full(len(T), a_), "ear", contour=False))
    return out

@functools.lru_cache(None)
def _marks():
    D = cow(); an = D["an"]; o = []
    side = lambda pts, sg, sel=None: an.cast(np.array([(z, y) for z, y in pts]), "x", sg, sel); hd = D["W"][:, D["names"].index("head")][D["T"]].min(1) > .5; leg = np.zeros(len(D["T"]), bool)
    for sg in (-1, 1):
        for j in range(5): z = -2.6 + j * 1.0; o.append((side(catmull([(z, 9.9 - .1 * j), (z - .25, 8.8), (z - .1, 7.7)], 6), sg), .5, 16))
        o.append((side(catmull([(2.2, 10.2), (1.7, 8.9), (2.0, 7.4), (2.7, 6.4)], 6), sg), .75, 22)); o.append((side(catmull([(-3.2, 10.1), (-2.7, 8.6), (-3.0, 7.2)], 6), sg), .75, 22))
        for j in range(4): o.append((side(catmull([(4.9 + j * .62, 9.7 + j * .42), (5.3 + j * .60, 8.6 + j * .5), (5.6 + j * .55, 7.7 + j * .62)], 6), sg), .55, 16))
        for j in range(3): o.append((side(catmull([(4.0 + .5 * j, 10.9 + .35 * j), (4.5 + .55 * j, 10.3 + .4 * j)], 5), sg), .5, 10))
        o.append((side(catmull([(10.9, 9.72), (10.2, 9.62), (9.6, 9.75)], 6), sg, hd), .9, 8)); o.append((side(catmull([(10.95, 10.35), (11.12, 10.25), (11.08, 10.05)], 5), sg, hd), 1.4, 3)); o.append((side(catmull([(9.4, 11.0), (9.0, 10.5), (8.5, 10.4)], 5), sg, hd), .5, 10))
    for sg in (-1, 1): o.append((an.cast(catmull([(.16 * sg, 10.45), (.36 * sg, 10.62), (.52 * sg, 10.38), (.46 * sg, 10.16)], 5), "z", 1, hd), 1.5, 3))
    o.append((an.cast(catmull([(-.62, 9.72), (0, 9.60), (.62, 9.72)], 6), "z", 1, hd), 1., 6)); o.append((an.cast([(0, 10.2), (0, 9.62)], "z", 1, hd), .7, 4))
    r = np.random.default_rng(3); T = D["T"]; c = D["V"][T].mean(1); ok = np.where(c[:, 1] > 1.2)[0]; ar = np.linalg.norm(np.cross(D["V"][T[ok, 1]] - D["V"][T[ok, 0]], D["V"][T[ok, 2]] - D["V"][T[ok, 0]]), axis=1)
    for i in ok[r.choice(len(ok), 210, p=ar / ar.sum())]: d = np.array([0, -.30, -.16]) * r.uniform(.6, 1.3); o.append((an.pin([c[i], c[i] + d * .5, c[i] + d]), .42, 5))
    return o

def draw_cow(p, cam, coat=0, seed=0, boil=0., lw=.95, eye=1., others=(), sway=0., ms=None, **kw):
    ms = ms or cow_meshes(p, coat, seed); D = p.D; an = D["an"]; V = p.V
    def tail(cv, cam_, W0, ppu):
        s = p.tail; q = np.array([[0, 10.2, -6.9], [.2 * s, 9.4, -7.9 - .5 * abs(s)], [.7 * s, 7.4, -8.3 - .7 * abs(s)], [1.0 * s, 5.4, -8.1 - .8 * abs(s)]]); P = np.array([p.at("body", v) for v in q]); lock(cv, cam_, W0, ppu, boil, P, .20, C["coat%da" % coat], inner=0, taper=.2)
        for j in range(5): e = P[-1] - (P[-1] - P[-2]) * .22; d = (P[-1] - P[-2]) * .85 + p.R0 @ np.array([(j - 2) * .16, 0, 0]); lock(cv, cam_, W0, ppu, boil, np.array([e, e + d * .5 + p.R0 @ np.array([(j - 2) * .12, 0, 0]), e + d]), .17, C["ink"] if coat != 1 else C["coat1b"], seed=j, inner=0)
    behind = np.dot(p.R0 @ Z, nrm(cam.pos - p.V.mean(0))) > -.05
    def mk(cv, cam_, W0, ppu):
        L = liner(cv, cam_, boil); N = vnormals(V, D["T"])
        for a, w, t in _marks():
            P3 = an.at(V, a); n = an.at(N, a)
            if np.einsum("ij,ij->i", n, nrm(cam_.pos - P3)).mean() > .05: L(P3, W0 * w, t=t, eps=.14, col=INKC if coat != 2 else bgr("#6d5c68"))
        for sg in (-1, 1):                                      # the eye: white, dark, with a heavy lid
            c = np.array([sg * .84, 11.62, 8.95]); a = an.pin([c]); q3 = an.at(V, a)[0]; n = an.at(N, a)[0]; vs = np.dot(nrm(n), nrm(cam_.pos - q3))
            if vs < .08 or not cv.sc.visible(cam_.proj(q3[None]), .3)[0]: continue
            fz, fy = p.Rg["head"] @ nrm([0, -.55, 1.]), p.Rg["head"] @ nrm([0, 1., .55]); th = np.linspace(0, 2 * np.pi, 22); r = .27 * (1 + .25 * (eye > 1)); E = lambda kx, ky, ox=0, oy=0: cam_.proj(q3 + nrm(n) * .03 + (fz[None] * (np.cos(th) * kx + ox)[:, None] + fy[None] * (np.sin(th) * ky + oy)[:, None]) * r)[:, :2]
            zz = cam_.proj(q3[None])[0, 2]; cv.poly(E(1.35, .8 * min(1, eye)), C["eye"], z=zz, bias=.3); cv.poly(E(.55, .55, .15, 0), C["ink"], z=zz, bias=.3); cv.line(E(1.35, .8 * min(1, eye)), W0 * .8, z=zz, bias=.3, sm=0, t0=0, t1=0); cv.line(E(1.6, 1.15, 0, .1)[2:10], W0 * .9, z=zz, bias=.3, sm=0)
        for j in range(5): b = p.at("head", (-.4 + .2 * j, 13.0, 8.0)); lock(cv, cam_, W0, ppu, boil, np.array([b, b + p.Rg["head"] @ np.array([(j - 2) * .06, -.4, .5]), b + p.Rg["head"] @ np.array([(j - 2) * .10, -1.0, .72])]), .11, C["coat%da" % coat], z=cam_.proj(b[None])[0, 2] - .3, seed=j, inner=0)
        if not behind: tail(cv, cam_, W0, ppu)
    return render_obj(ms, cam, V.mean(0), lw, boil, mk, others=others, back=tail if behind else None, extra=np.array([p.at("body", (s * 2, 5, -9.5)) for s in (-1, 1)]), **kw)

# ---------------------------------------------------------------- gaits
def cow_walk(dist, x=0., z0=0., yaw=0., graze=0., t=0., seed=0):
    """Ambling: feet planted while they carry weight. dist runs along the heading."""
    st = 3.6; cyc = st / .68; ph = dist / cyc; F = {}
    for k, o in (("hL", 0.), ("fL", .25), ("hR", .5), ("fR", .75)):
        u = (ph + o) % 1.
        if u < .68: F[k] = (st * (.5 - u / .68), 0, 0)
        else: s = (u - .68) / .32; F[k] = (st * (-.5 + (s * s * (3 - 2 * s))), 1.0 * math.sin(math.pi * s) ** 1.2, 38 * math.sin(math.pi * s) * (1 - s))
    R = euler(0, yaw, 0) @ np.array([0, 0, 1.]); b = math.sin(4 * math.pi * ph); return CowPose((x + R[0] * dist, -.12 + .07 * b, z0 + R[2] * dist), yaw, .8 * b, F, neck=4 + 46 * graze + 2.5 * math.sin(2 * math.pi * ph), head=8 + 26 * graze, turn=6 * math.sin(t * .9 + seed), tail=math.sin(t * 2.3 + seed * 1.7))
def cow_run(dist, x=0., z0=0., yaw=0., t=0., seed=0):
    """A heavy gallop: hind pair, front pair, then all gathered under."""
    cyc = 21.; st = cyc * .34 / .86; ph = dist / cyc + seed * .23; F = {}
    for k, o in (("hL", 0.), ("hR", .10), ("fL", .46), ("fR", .56)):
        u = (ph - o) % 1.; c = .34
        if u < c: F[k] = (st * (.5 - u / c) * .86, 0, 0)
        else: s = (u - c) / (1 - c); F[k] = (st * (-.5 + s * s * (3 - 2 * s)) * .86, 2.7 * math.sin(math.pi * min(1, s * 1.05)) ** 1.1, 70 * math.sin(math.pi * s) * (1 - s * .9))
    R = euler(0, yaw, 0) @ np.array([0, 0, 1.]); a = 2 * math.pi * (ph - .12); return CowPose((x + R[0] * dist, -.35 + .55 * math.sin(a * 1 + 2.4), z0 + R[2] * dist), yaw, 6.5 * math.sin(a), F, neck=4 - 11 * math.sin(a), head=4 + 8 * math.sin(a - .4), tail=1.4 * math.sin(a), turn=4 * math.sin(seed + t))
