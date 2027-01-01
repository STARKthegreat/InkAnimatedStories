"""Horses: grown the way the kit grows its cattle, with a longer leg, an arched neck, a mane and a saddle."""
import math, functools
import numpy as np
from inkedkit.draw import *

def _caps():
    c = [("body", (0, 12.0, -4.4), (0, 11.7, 3.0), 2.45, 2.6, .92), ("body", (0, 11.1, -1.4), (0, 10.7, 2.2), 2.45, 2.5, .95), ("body", (0, 12.9, -5.2), (0, 12.9, -3.4), 1.85, 1.75, 1.), ("body", (0, 13.4, 1.6), (0, 13.7, 3.2), .95, 1.15, .6),
         ("body", (-1.0, 12.9, -4.8), (1.0, 12.9, -4.8), .95, .95, 1.), ("body", (0, 11.0, 3.9), (0, 12.0, 4.9), 1.95, 1.7, .86), ("neck", (0, 12.6, 4.3), (0, 17.3, 7.3), 2.35, 1.3, .55), ("neck", (0, 16.6, 6.8), (0, 18.0, 7.7), 1.15, .95, .62),
         ("head", (0, 17.8, 8.2), (0, 16.8, 9.4), 1.28, 1.14, .62), ("head", (0, 17.2, 9.2), (0, 14.9, 11.6), .86, .56, .72), ("head", (0, 14.9, 11.5), (0, 14.5, 11.9), .60, .56, .92), ("head", (0, 16.0, 9.6), (0, 14.4, 11.4), .55, .36, .8)]
    for s in (-1, 1):
        n = "L" if s > 0 else "R"
        c += [("fu" + n, (s * 1.15, 11.7, 3.5), (s * 1.3, 8.2, 3.2), 1.5, .92, .78), ("fu" + n, (s * 1.3, 8.2, 3.2), (s * 1.25, 5.5, 3.6), .82, .54, .95), ("fl" + n, (s * 1.25, 5.5, 3.6), (s * 1.25, 4.9, 3.62), .60, .46, 1.), ("fl" + n, (s * 1.25, 4.9, 3.6), (s * 1.25, 1.6, 3.5), .43, .36, 1.), ("ff" + n, (s * 1.25, 1.6, 3.5), (s * 1.25, 1.0, 3.85), .42, .38, 1.), ("ff" + n, (s * 1.25, .72, 4.0), (s * 1.25, .40, 4.15), .46, .56, 1.),
              ("hu" + n, (s * 1.05, 12.3, -4.9), (s * 1.3, 9.2, -4.0), 1.95, 1.35, .78), ("hu" + n, (s * 1.3, 9.0, -4.2), (s * 1.25, 6.2, -6.3), 1.15, .60, .85), ("hl" + n, (s * 1.25, 6.3, -6.4), (s * 1.25, 5.4, -6.3), .64, .50, .9), ("hl" + n, (s * 1.25, 5.4, -6.3), (s * 1.25, 1.6, -5.9), .47, .37, 1.), ("hf" + n, (s * 1.25, 1.6, -5.9), (s * 1.25, 1.0, -5.55), .42, .38, 1.), ("hf" + n, (s * 1.25, .72, -5.4), (s * 1.25, .40, -5.25), .46, .56, 1.)]
    return c
JOINTS = {"neck": (0, 12.7, 4.1), "head": (0, 17.8, 7.7)}

@functools.lru_cache(None)
def horse():
    from skimage.measure import marching_cubes
    st = .26; lo = np.array([-3.6, -.6, -8.6]); n = (np.array([7.2, 20.6, 22.0]) / st).astype(int); g = np.stack(np.meshgrid(*[lo[i] + st * np.arange(n[i]) for i in range(3)], indexing="ij"), -1); caps = _caps(); f = None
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

LEG = {"f": dict(top=(1.15, 11.7, 3.4), mid=(1.25, 5.5, 3.65), low=(1.25, 1.6, 3.5), bend=1), "h": dict(top=(1.1, 11.8, -4.4), mid=(1.25, 6.2, -6.4), low=(1.25, 1.6, -5.9), bend=-1)}
class HorsePose:
    """root (x, y, z), heading (degrees about y), pitch; feet offsets per leg; neck and head angles."""
    def __init__(s, root=(0, 0, 0), yaw=0., pitch=0., feet=None, neck=0., head=0., turn=0., tail=0., roll=0.):
        D = horse(); s.D = D; R0 = euler(0, yaw, 0); Rb = R0 @ euler(pitch, 0, roll); c = np.array([0, 12., -1.]); base = np.array([root[0], GROUND + root[1], root[2]]); s.R0 = R0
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

COATS = [("#7a3d22", "#2a1a1c"), ("#cfc8bd", "#8d8790"), ("#2d2430", "#1c161f"), ("#efe6d4", "#cdbfa8"), ("#b0642c", "#8a4419")]   # coat, points and mane
for i, (a, b) in enumerate(COATS): colour("hc%da" % i, a); colour("hc%db" % i, b)
MANE = ["#241a1e", "#77727c", "#1c161f", "#d9ccb4", "#7a3a16"]
for i, a in enumerate(MANE): colour("hc%dm" % i, a)

def horse_meshes(p, coat=0, seed=0, blaze=True):
    D = p.D; a_, b_ = ID["hc%da" % coat], ID["hc%db" % coat]; m = Mesh(p.V, D["T"], np.full(len(D["T"]), a_), "cow", quiet=None); m.A = D["V"]
    def paint(a):
        x, y, z = a.T; id = np.full(len(a), a_); w = .35 * np.sin(z * 5 + x * 4)
        id[(y < 5.0 + w) & (y > .2)] = b_; id[(z > 11.0) & (y > 13)] = b_
        if blaze: id[(np.abs(x) < .26 + .06 * np.sin(y * 4)) & (z > 9.2) & (y > 15.2) & (y < 18.) & (z - 9.2 > (17.6 - y) * .62)] = ID["eye"]
        id[y < .78] = ID["ink"]; return id
    m.paint = paint; m.edges = [b_]; out = [m]
    for s in (-1, 1):
        e = np.linspace(0, 1, 12); w = .40 * np.sin(np.pi * np.clip(e, .02, 1) ** .7) ** .9; c = np.c_[s * (.42 + .30 * e), 18.75 + 1.75 * e, 7.75 + .30 * e]; V = []
        for i in range(12): V += [c[i] + [-s * w[i] * .5, 0, w[i] * .8], c[i] + [s * .16 * (1 - e[i]), 0, -.18 * (1 - e[i])], c[i] + [s * w[i] * .9, 0, w[i] * .35]]
        V = np.array([p.at("head", v) for v in V]); Q = [[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(11) for j in range(2)]; T = tris(Q); out.append(Mesh(V, T, np.full(len(T), a_), "ear", contour=False))
    return out

@functools.lru_cache(None)
def _marks():
    D = horse(); an = D["an"]; o = []; hd = D["W"][:, D["names"].index("head")][D["T"]].min(1) > .5
    side = lambda pts, sg, sel=None: an.cast(np.array([(z, y) for z, y in pts]), "x", sg, sel)
    for sg in (-1, 1):
        for q, w, t in [([(2.4, 13.2), (1.9, 11.8), (2.3, 10.2), (2.9, 9.0)], .8, 22), ([(-3.1, 13.2), (-2.6, 11.4), (-2.8, 9.8), (-3.6, 8.8)], .8, 22), ([(4.3, 12.8), (4.9, 11.6), (4.6, 10.4)], .6, 14), ([(-4.6, 11.4), (-5.4, 10.0), (-5.6, 8.6)], .55, 14), ([(5.4, 15.2), (6.0, 14.0), (5.6, 12.9)], .55, 14), ([(-1.6, 9.2), (.2, 8.7), (1.9, 8.7)], .55, 16)]: o.append((side(catmull(q, 6), sg), w, t))
        o.append((side(catmull([(8.0, 17.0), (8.6, 16.2), (9.4, 16.3), (9.7, 17.1)], 6), sg, hd), .8, 14)); o.append((side(catmull([(11.75, 14.62), (11.2, 14.62), (10.8, 14.9)], 6), sg, hd), .95, 8)); o.append((side(catmull([(11.55, 15.32), (11.85, 15.2), (11.8, 14.95)], 5), sg, hd), 1.5, 3)); o.append((side(catmull([(9.9, 16.9), (10.6, 16.0), (11.0, 15.5)], 5), sg, hd), .5, 10))
    r = np.random.default_rng(3); T = D["T"]; c = D["V"][T].mean(1); ok = np.where(c[:, 1] > 2.)[0]; ar = np.linalg.norm(np.cross(D["V"][T[ok, 1]] - D["V"][T[ok, 0]], D["V"][T[ok, 2]] - D["V"][T[ok, 0]]), axis=1)
    for i in ok[r.choice(len(ok), 150, p=ar / ar.sum())]: d = np.array([0, -.32, -.18]) * r.uniform(.6, 1.3); o.append((an.pin([c[i], c[i] + d * .5, c[i] + d]), .4, 5))
    return o

def mane(p, cv, cam_, W0, ppu, boil, coat, seed, flow=0., t=0.):
    """Locks from the forelock down the crest, falling to the side that faces away from the wind."""
    up = lambda u: np.array([0, 18.9 - 5.4 * u ** 1.05, 7.35 - 4.9 * u]); z = cam_.proj(p.at("neck", up(.5))[None])[0, 2]; sd = 1 if np.dot(p.R0 @ X, nrm(cam_.pos - p.at("neck", up(.5)))) > 0 else -1
    for j in range(15):
        u = (j + .3) / 15; b = p.at("neck", up(u) + [0, .15, .05]); R = p.Rg["neck"]; w = math.sin(t * 7 - u * 5 + j) * .35; L = 2.5 - .9 * abs(u - .4)
        P = [b]
        for q in (.25, .5, .75, 1.):                              # from hanging down the neck to streaming back in waves
            hang = R @ np.array([sd * (.55 + .2 * q), -.30 - .60 * q, -.50]) * q; blow = R @ np.array([sd * .35, .30, -.35]) * min(q, .4) + p.R0 @ np.array([sd * .10 * math.sin(t * 6 + j), .30 * math.sin(t * 10 - q * 3.4 - u * 5 + j * .5) * q - .12 * q * q, -(.55 + .45 * abs(math.sin(j * 1.9))) * q]); P.append(b + (hang * (1 - flow) + blow * flow) * L)
        lock(cv, cam_, W0, ppu, boil, np.array(P), .30 + .10 * math.sin(j * 2.3), C["hc%dm" % coat], z=z - .8, seed=seed + j, inner=1)
    for j in range(3): b = p.at("head", (-.22 + .22 * j, 18.95, 7.9)); q = p.Rg["head"]; lock(cv, cam_, W0, ppu, boil, np.array([b, b + q @ np.array([(j - 1) * .15, -.1, .9]), b + q @ np.array([(j - 1) * .3, -1.3, 1.6])]), .24, C["hc%dm" % coat], z=cam_.proj(b[None])[0, 2] - .5, seed=j, inner=0)

def draw_horse(p, cam, coat=0, seed=0, boil=0., lw=.95, eye=1., others=(), flow=0., t=0., ms=None, marks2=None, **kw):
    ms = ms or horse_meshes(p, coat, seed); D = p.D; an = D["an"]; V = p.V
    def tail(cv, cam_, W0, ppu):
        s = p.tail
        for j in range(9):
            k = (j - 4) * .11; q = np.array([[k * .5, 13.1, -6.7], [k + .15 * s, 13.0 - .5 * (1 - flow), -8.0 - 1.0 * flow], [k * 2 + .6 * s, 10.0 + 2.2 * flow, -9.0 - 2.6 * flow + abs(k)], [k * 3 + 1.0 * s, 6.6 + (4.8 + .5 * math.sin(t * 8 + j)) * flow - .4 * abs(j - 4), -8.8 - 4.6 * flow]])
            lock(cv, cam_, W0, ppu, boil, np.array([p.at("body", v) for v in q]), .34, C["hc%dm" % coat], seed=j, inner=1)
    behind = np.dot(p.R0 @ Z, nrm(cam.pos - p.V.mean(0))) > -.05
    def mk(cv, cam_, W0, ppu):
        L = liner(cv, cam_, boil); N = vnormals(V, D["T"])
        for a, w, tt in _marks():
            P3 = an.at(V, a); n = an.at(N, a)
            if np.einsum("ij,ij->i", n, nrm(cam_.pos - P3)).mean() > .05: L(P3, W0 * w, t=tt, eps=.14, col=INKC if coat != 2 else bgr("#6d5c68"))
        for sg in (-1, 1):
            c = np.array([sg * .76, 17.45, 9.05]); a = an.pin([c]); q3 = an.at(V, a)[0]; n = an.at(N, a)[0]; vs = np.dot(nrm(n), nrm(cam_.pos - q3))
            if vs < .08 or not cv.sc.visible(cam_.proj(q3[None]), .3)[0]: continue
            fz, fy = p.Rg["head"] @ nrm([0, -.65, 1.]), p.Rg["head"] @ nrm([0, 1., .65]); th = np.linspace(0, 2 * np.pi, 22); r = .27 * (1 + .25 * (eye > 1)); E = lambda kx, ky, ox=0, oy=0: cam_.proj(q3 + nrm(n) * .03 + (fz[None] * (np.cos(th) * kx + ox)[:, None] + fy[None] * (np.sin(th) * ky + oy)[:, None]) * r)[:, :2]
            zz = cam_.proj(q3[None])[0, 2]; cv.poly(E(1.35, .8 * min(1, eye)), C["eye"], z=zz, bias=.3); cv.poly(E(.8, .72, .1, 0), C["ink"], z=zz, bias=.3); cv.line(E(1.35, .8 * min(1, eye)), W0 * .8, z=zz, bias=.3, sm=0, t0=0, t1=0); cv.line(E(1.6, 1.15, 0, .1)[2:10], W0 * .9, z=zz, bias=.3, sm=0)
        mane(p, cv, cam_, W0, ppu, boil, coat, seed, flow, t)
        if marks2: marks2(cv, cam_, W0, ppu)
        if not behind: tail(cv, cam_, W0, ppu)
    return render_obj(ms, cam, V.mean(0), lw, boil, mk, others=others, back=tail if behind else None, extra=np.array([p.at("body", (s * 2, 5, -9.5 - 5 * flow)) for s in (-1, 1)] + [p.at("head", (0, 21, 8))]), **kw)

# ---------------------------------------------------------------- gaits
def horse_walk(dist, x=0., z0=0., yaw=0., graze=0., t=0., seed=0):
    """Ambling: feet planted while they carry weight. dist runs along the heading."""
    st = 3.6; cyc = st / .68; ph = dist / cyc; F = {}
    for k, o in (("hL", 0.), ("fL", .25), ("hR", .5), ("fR", .75)):
        u = (ph + o) % 1.
        if u < .68: F[k] = (st * (.5 - u / .68), 0, 0)
        else: s = (u - .68) / .32; F[k] = (st * (-.5 + (s * s * (3 - 2 * s))), 1.0 * math.sin(math.pi * s) ** 1.2, 38 * math.sin(math.pi * s) * (1 - s))
    R = euler(0, yaw, 0) @ np.array([0, 0, 1.]); b = math.sin(4 * math.pi * ph); return HorsePose((x + R[0] * dist, -.12 + .07 * b, z0 + R[2] * dist), yaw, .8 * b, F, neck=4 + 46 * graze + 2.5 * math.sin(2 * math.pi * ph), head=8 + 26 * graze, turn=6 * math.sin(t * .9 + seed), tail=math.sin(t * 2.3 + seed * 1.7))
def horse_run(dist, x=0., z0=0., yaw=0., t=0., seed=0):
    """A heavy gallop: hind pair, front pair, then all gathered under."""
    cyc = 21.; st = cyc * .34 / .86; ph = dist / cyc + seed * .23; F = {}
    for k, o in (("hL", 0.), ("hR", .10), ("fL", .46), ("fR", .56)):
        u = (ph - o) % 1.; c = .34
        if u < c: F[k] = (st * (.5 - u / c) * .86, 0, 0)
        else: s = (u - c) / (1 - c); F[k] = (st * (-.5 + s * s * (3 - 2 * s)) * .86, 2.7 * math.sin(math.pi * min(1, s * 1.05)) ** 1.1, 70 * math.sin(math.pi * s) * (1 - s * .9))
    R = euler(0, yaw, 0) @ np.array([0, 0, 1.]); a = 2 * math.pi * (ph - .12); return HorsePose((x + R[0] * dist, -.35 + .55 * math.sin(a * 1 + 2.4), z0 + R[2] * dist), yaw, 6.5 * math.sin(a), F, neck=4 - 11 * math.sin(a), head=4 + 8 * math.sin(a - .4), tail=1.4 * math.sin(a), turn=4 * math.sin(seed + t))
