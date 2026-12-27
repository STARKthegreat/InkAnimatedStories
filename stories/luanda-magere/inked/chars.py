"""The cast as ink-ready 3D guides: body shape, clothes, drawn marks."""
import math, functools
import numpy as np
import mh
from mh import Body, nrm, rot, X, Y, Z
from ink3d import *

def lr(n, w): return {f"{n.replace('*', s)}": w for s in "lr"}   # "arms/*-upperarm-..." for both sides

def smooth_region(V, quads, w, it):
    """Laplacian smoothing with per-vertex weight w (0..1)."""
    import scipy.sparse as sp
    Q = np.asarray(quads); a = np.concatenate([Q[:, i] for i in range(4)]); b = np.concatenate([Q[:, (i + 1) % 4] for i in range(4)])
    n = len(V); A = sp.csr_matrix((np.ones(2 * len(a)), (np.r_[a, b], np.r_[b, a])), shape=(n, n)); A.data[:] = 1
    d = np.asarray(A.sum(1)).ravel(); d[d == 0] = 1; A = sp.diags(1 / d) @ A
    for _ in range(it): V = V + w[:, None] * .7 * (A @ V - V)
    return V

LUANDA_M = {"macrodetails/african-male-young": 1, "macrodetails/universal-male-young-maxmuscle-averageweight": 1,
    "torso/torso-vshape-incr": 1, "torso/torso-muscle-pectoral-incr": 1, "torso/torso-muscle-dorsi-incr": 1, "torso/torso-scale-horiz-incr": .6,
    "head/head-square": .8, "head/head-rectangular": .5, "chin/chin-width-incr": 1, "chin/chin-bones-incr": 1, "chin/chin-height-incr": 1, "chin/chin-prominent-incr": .6,
    "neck/neck-scale-horiz-incr": .7, "neck/neck-scale-depth-incr": .6,
    **lr("arms/*-upperarm-shoulder-muscle-incr", 1), **lr("arms/*-upperarm-muscle-incr", .8), **lr("arms/*-lowerarm-muscle-incr", 1),
    **lr("legs/*-lowerleg-muscle-incr", .8), **lr("cheek/*-cheek-bones-incr", 1), "nose/nose-scale-vert-incr": .3, "nose/nose-hump-incr": .4}
WARRIOR_M = {"macrodetails/african-male-young": 1, "macrodetails/universal-male-young-averagemuscle-minweight": .9,
    "torso/torso-vshape-incr": .4, "head/head-triangular": .25, "head/head-square": .3, "head/head-scale-vert-incr": .3, "chin/chin-prominent-incr": .7, "chin/chin-height-incr": .6,
    **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", .8), "nose/nose-hump-incr": 1, "nose/nose-scale-depth-incr": .8, "neck/neck-scale-vert-incr": .8}

def _edit(kind, tmp):
    W = tmp.W; ix = {k: i for i, k in enumerate(tmp.order)}
    def grp(pred): return W[:, [i for k, i in ix.items() if pred(k)]].sum(1)
    def sc(V, w, c, s): return V + w[:, None] * ((V - c) * (np.asarray(s, float) - 1))
    V = tmp.V0.copy()
    head = W[:, ix["head"]] + grp(lambda k: any(k.startswith(p) for p in ("jaw", "special", "ocul", "orbic", "oris", "levator", "temporalis", "risorius", "tongue", "eye")))
    for S in "LR":
        hand = grp(lambda k: k.endswith("." + S) and (k.startswith(("finger", "metacarpal", "wrist"))))
        foot = grp(lambda k: k.endswith("." + S) and (k.startswith(("toe", "foot"))))
        hs, fs = {"luanda": (1.38, 1.25), "warrior": (1.32, 1.22)}[kind]
        V = sc(V, hand, tmp.head["wrist." + S], hs); V = sc(V, foot, tmp.head["foot." + S], fs)
    hc = tmp.head["head"]
    V = sc(V, head, hc, {"luanda": (.98, 1.06, .98), "warrior": (1.12, 1.17, 1.10)}[kind])
    # bridge the eye sockets and lips so drawn eyes and mouths sit on a clean surface
    s = np.array({"luanda": (.98, 1.06, .98), "warrior": (1.12, 1.17, 1.10)}[kind]); used = np.zeros(len(V), bool); used[np.unique(tmp.quads0)] = True
    for e in (tmp.head["eye.L"], tmp.head["eye.R"]):
        c = hc + (e - hc) * s; dx, dy = V[:, 0] - c[0], V[:, 1] - c[1]; d = np.hypot(dx / 1.35, dy); near = used & (V[:, 2] > c[2] - .45) & (d < .62); rim = near & (d > .30) & (d < .46)
        F = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], 1); k = np.linalg.lstsq(F(dx[rim], dy[rim]), V[rim, 2], rcond=None)[0]; w = np.clip((.40 - d) / .12, 0, 1) * near
        V[:, 2] += w * (F(dx, dy) @ k - V[:, 2])
    return V

@functools.lru_cache(None)
def body(kind):
    M = {"luanda": LUANDA_M, "warrior": WARRIOR_M}[kind]; t = Body(M); b = Body(M, edit=lambda V: _edit(kind, t)); b.kind = kind
    b.T = tris(b.quads); return b

# ---------------------------------------------------------------- palette (the film's own, cleaner and without cel shadow)
C = {k: bgr(v) for k, v in dict(skin="#b4552f", skin_d="#7c3029", skin_l="#d97b4e", palm="#d08a63", hair="#1c1016", beard="#1f1219", red="#c22a24", red_d="#7a1620", cream="#f3e7cd", cream_d="#cdb99a",
     hide="#c98a35", hide_d="#8a5a22", belt="#b0261f", white="#f7f0e2", eye="#f6efe0", iris="#3a1c12", ink="#100b10", gold="#e9ab35", gold_d="#b3741c", steel="#6f86ad", steel_d="#465a84", wood="#8a5327", lip="#7d3029", mouth="#2a0d10", tooth="#f3ead6", tongue="#a8413c", black="#120c12").items()}
ID = {k: i for i, k in enumerate(C)}; LUT = np.array(list(C.values()), np.uint8)

def bonew(b, pred):
    i = [j for j, k in enumerate(b.order) if pred(k)]; return b.S @ b.W[:, i].sum(1)

@functools.lru_cache(None)
def prep(kind):
    """Rest-pose data the drawing needs: positions, part weights, anchors, ticks."""
    b = body(kind); R = b.S @ b.V0; h = b.head
    parts = dict(head=bonew(b, lambda k: k.startswith(("head", "jaw", "special", "ocul", "orbic", "oris", "levator", "temporalis", "risorius", "tongue", "eye"))), neck=bonew(b, lambda k: k.startswith("neck")),
                 armL=bonew(b, lambda k: k.endswith(".L") and k.startswith(("upperarm", "lowerarm", "wrist", "finger", "metac"))), armR=bonew(b, lambda k: k.endswith(".R") and k.startswith(("upperarm", "lowerarm", "wrist", "finger", "metac"))),
                 legL=bonew(b, lambda k: k.endswith(".L") and k.startswith(("upperleg", "lowerleg", "foot", "toe"))), legR=bonew(b, lambda k: k.endswith(".R") and k.startswith(("upperleg", "lowerleg", "foot", "toe"))),
                 handL=bonew(b, lambda k: k.endswith(".L") and k.startswith(("wrist", "finger", "metac"))), handR=bonew(b, lambda k: k.endswith(".R") and k.startswith(("wrist", "finger", "metac"))))
    used = np.zeros(len(R), bool); used[np.unique(b.quads)] = True; an = Anchors(R, b.T); hc = h["head"]
    headtri = parts["head"][b.T].min(1) > .5
    # quiet zones: no traced contour around the eyes and mouth, those are drawn
    q = np.zeros(len(R), bool)
    for e in ("eye.L", "eye.R"): q |= np.linalg.norm((R - h[e]) / [1.5, 1, 1.5], axis=1) < .36
    m = hc + np.array([0, -.45, 1.0]); q |= (np.abs(R[:, 0]) < .42) & (np.abs(R[:, 1] - m[1]) < .17) & (R[:, 2] > hc[2] + .2) & (parts["head"] > .5)
    return dict(b=b, R=R, parts=parts, an=an, hc=hc, headtri=headtri, quiet=q, T=b.T, N=vnormals(R, b.T))

@functools.lru_cache(None)
def ticks(kind, seed, n, pred_name, ang, ln):
    """Short pen ticks scattered over part of the surface: list of 3-point anchored strokes."""
    D = prep(kind); R, T = D["R"], D["T"]; rng = np.random.default_rng(seed); sel = np.where(PRED[pred_name](D)[T].min(1))[0]
    ar = np.linalg.norm(np.cross(R[T[sel, 1]] - R[T[sel, 0]], R[T[sel, 2]] - R[T[sel, 0]]), axis=1); t = sel[rng.choice(len(sel), n, p=ar / ar.sum())]; out = []
    from scipy.spatial import cKDTree
    cen = R[T].mean(1); kd = cKDTree(cen[sel])
    for i in t:
        nn = nrm(np.cross(R[T[i, 1]] - R[T[i, 0]], R[T[i, 2]] - R[T[i, 0]])); a = math.radians(ang + rng.uniform(-28, 28)); up = nrm(Y - nn * nn[1]); sd = np.cross(nn, up); d = up * math.sin(a) + sd * math.cos(a); L = ln * rng.uniform(.5, 1.4)
        pts = [cen[i] + d * L * s + nn * 0 for s in (-.5, 0, .5)]; tri, bar = [], []
        for p in pts:
            j = sel[kd.query(p)[1]]; A, B, Cc = R[T[j]]; M = np.stack([B - A, Cc - A], 1); uv = np.linalg.lstsq(M, p - A, rcond=None)[0]; uv = np.clip(uv, -.6, 1.6); tri.append(j); bar.append((1 - uv.sum(), uv[0], uv[1]))
        out.append((np.array(tri), np.array(bar), rng.uniform(.6, 1.2)))
    return out
def _up(D, k, t=.5): return D["parts"][k] > t
PRED = {
    "torso": lambda D: (D["parts"]["head"] + D["parts"]["neck"] + D["parts"]["armL"] + D["parts"]["armR"] + D["parts"]["legL"] + D["parts"]["legR"] < .3) & (D["R"][:, 1] > 2.2),
    "arms": lambda D: _up(D, "armL") & ~_up(D, "handL") | _up(D, "armR") & ~_up(D, "handR"),
    "hands": lambda D: _up(D, "handL") | _up(D, "handR"),
    "legs": lambda D: _up(D, "legL") | _up(D, "legR"),
    "head": lambda D: _up(D, "head"),
    "beard": lambda D: _up(D, "head") & beard(D["R"], D["hc"]),
    "hair": lambda D: _up(D, "head") & (D["R"][:, 1] > D["hc"][1] + .95),
    "face": lambda D: _up(D, "head") & (D["R"][:, 2] > D["hc"][2]) & ~beard(D["R"], D["hc"]) & (D["R"][:, 1] < D["hc"][1] + .8),
}
def beard(R, hc):
    """Luanda's boxed beard: jaw, chin and moustache, up to a line in front of the ears."""
    x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .012 * np.sin(R[:, 0] * 31 + R[:, 2] * 17) + .01 * np.sin(R[:, 1] * 47)
    side = (z < .62) & (z > .02) & (y < .45) & (y > -1.4) & (x > .42)
    top = np.where(z > .5, -.33 - .55 * np.clip((.5 - x) / .5, 0, 1) ** .8 + .0 * z, -.05); low = (y < -.33 + .5 * np.clip((x - .42) / .3, 0, 1) + j) & (z > -.05)
    lipgap = ((x / .33) ** 4 + ((y + .52) / .17) ** 4 < 1); mous = (x < .40) & (y < -.265 - .10 * x + .3 * j) & (y > -.335 - .30 * x)
    return ((low & ~lipgap) | mous | (side & (y < .3 + j) & (z < .45))) & (z > -.1) & (y > -1.12 - .25 * (z - .6))
