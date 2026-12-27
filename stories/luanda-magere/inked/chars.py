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

BRIDE_M = {"macrodetails/african-female-young": 1, "macrodetails/universal-female-young-averagemuscle-minweight": .9, "head/head-oval": .7, "head/head-diamond": .15, "forehead/forehead-nubian-incr": .3, "chin/chin-triangle": .3, "chin/chin-width-decr": .2, "chin/chin-height-decr": .3,
    **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", .5), "nose/nose-hump-incr": .25, "neck/neck-scale-horiz-decr": .25, "hip/hip-scale-horiz-incr": .4, "buttocks/buttocks-volume-incr": .5, "torso/torso-scale-horiz-decr": .2}
ELDER_M = {"macrodetails/african-male-old": 1, "macrodetails/universal-male-old-averagemuscle-averageweight": 1, "head/head-round": .3, "head/head-square": .5, "head/head-age-incr": .6, "chin/chin-width-incr": .6, "chin/chin-height-incr": .5, "chin/chin-prominent-incr": .7,
    **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", 1), "nose/nose-hump-incr": .6, "nose/nose-scale-depth-incr": 1, "nose/nose-scale-horiz-incr": .8, "nose/nose-point-down": .7, "nose/nose-volume-incr": .8, **lr("ears/*-ear-scale-incr", 1), **lr("ears/*-ear-wing-incr", .8), "stomach/stomach-tone-decr": .5}
MAN_M = {"macrodetails/african-male-young": 1, "macrodetails/universal-male-young-averagemuscle-averageweight": 1, "head/head-round": .4, "head/head-scale-vert-incr": .15, "chin/chin-width-incr": .3, **lr("cheek/*-cheek-bones-incr", .6), "nose/nose-scale-horiz-incr": .5, **lr("ears/*-ear-wing-incr", .6)}
MORPHS = {"luanda": LUANDA_M, "warrior": WARRIOR_M, "bride": BRIDE_M, "elder": ELDER_M, "man": MAN_M}
# cartoon proportions: hands, feet, head (x, y, z), leg length, neck length, torso width and depth
PROP = {"luanda": dict(hand=1.38, foot=1.25, head=(.98, 1.06, .98)), "warrior": dict(hand=1.32, foot=1.22, head=(1.12, 1.17, 1.10)),
        "bride": dict(hand=1.16, foot=1.05, head=(1.16, 1.10, 1.14), neck=.80, legs=1.0), "elder": dict(hand=1.50, foot=1.42, head=(1.34, 1.30, 1.26), legs=.66, torso=(1.16, 1.18), sink=.35), "man": dict(hand=1.32, foot=1.22, head=(1.16, 1.16, 1.12), legs=.94)}
SOLE = -8.33

def _shape(V, p, h):
    """Longer necks, shorter legs, wider trunks: smooth changes of the rest shape, joints included."""
    V = V.copy(); y0 = h['upperleg01.L'][1] - .3; n0 = h['neck01'][1] - .25; n1 = h['head'][1] - .05; sh = h['upperarm01.L'][1]
    if p.get("neck") or p.get("sink"): t = np.clip((V[:, 1] - n0) / (n1 - n0), 0, 1) * (np.abs(V[:, 0]) < 2); V[:, 1] += (p.get("neck", 0) - p.get("sink", 0)) * t * t * (3 - 2 * t)
    if p.get("torso"):
        t = np.clip((V[:, 1] - .2) / 1.6, 0, 1) * np.clip((sh + 1.25 - V[:, 1]) / 1.4, 0, 1); a = np.clip((np.abs(V[:, 0]) - 2.2) / 1.0, 0, 1); kx, kz = p["torso"]
        V[:, 0] = np.where(a >= 1, V[:, 0] + np.sign(V[:, 0]) * 2.3 * (kx - 1), V[:, 0] * (1 + (kx - 1) * np.clip((V[:, 1] - .2) / 1.6, 0, 1) * (V[:, 1] < sh + .95)))
        V[:, 2] = np.where(a >= 1, V[:, 2], (V[:, 2] - .1) * (1 + (kz - 1) * t) + .1)
    if p.get("legs", 1) != 1: m = (V[:, 1] < y0) & (np.abs(V[:, 0]) < 3.6); V[m, 1] = y0 + (V[m, 1] - y0) * p["legs"]
    return V

def _edit(kind, tmp):
    W = tmp.W; ix = {k: i for i, k in enumerate(tmp.order)}; pr = PROP[kind]
    def grp(pred): return W[:, [i for k, i in ix.items() if pred(k)]].sum(1)
    def sc(V, w, c, s): return V + w[:, None] * ((V - c) * (np.asarray(s, float) - 1))
    V = tmp.V0.copy()
    head = W[:, ix["head"]] + grp(lambda k: any(k.startswith(p) for p in ("jaw", "special", "ocul", "orbic", "oris", "levator", "temporalis", "risorius", "tongue", "eye")))
    for S in "LR":
        hand = grp(lambda k: k.endswith("." + S) and (k.startswith(("finger", "metacarpal", "wrist"))))
        foot = grp(lambda k: k.endswith("." + S) and (k.startswith(("toe", "foot"))))
        V = sc(V, hand, tmp.head["wrist." + S], pr["hand"]); V = sc(V, foot, tmp.head["foot." + S], pr["foot"])
    hc = tmp.head["head"]; V = sc(V, head, hc, pr["head"])
    # bridge the eye sockets and lips so drawn eyes and mouths sit on a clean surface
    s = np.array(pr["head"]); used = np.zeros(len(V), bool); used[np.unique(tmp.quads0)] = True
    for e in (tmp.head["eye.L"], tmp.head["eye.R"]):
        c = hc + (e - hc) * s; dx, dy = V[:, 0] - c[0], V[:, 1] - c[1]; d = np.hypot(dx / 1.35, dy); near = used & (V[:, 2] > c[2] - .45) & (d < .62); rim = near & (d > .30) & (d < .46)
        F = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], 1); k = np.linalg.lstsq(F(dx[rim], dy[rim]), V[rim, 2], rcond=None)[0]; w = np.clip((.40 - d) / .12, 0, 1) * near
        V[:, 2] += w * (F(dx, dy) @ k - V[:, 2])
    if kind not in ("luanda", "warrior"): V = _shape(V, pr, tmp.head); V[:, 1] += SOLE - V[np.unique(tmp.quads0), 1].min()
    return V

@functools.lru_cache(None)
def body(kind):
    M = MORPHS[kind]; t = Body(M); b = Body(M, edit=lambda V: _edit(kind, t)); b.kind = kind
    b.T = tris(b.quads); return b

# ---------------------------------------------------------------- palette (the film's own, cleaner and without cel shadow)
C = {k: bgr(v) for k, v in dict(skin="#b4552f", skin_d="#7c3029", skin_l="#d97b4e", palm="#d08a63", hair="#1c1016", beard="#1f1219", red="#c22a24", red_d="#7a1620", cream="#f3e7cd", cream_d="#cdb99a",
     hide="#c98a35", hide_d="#8a5a22", belt="#b0261f", white="#f7f0e2", eye="#f6efe0", iris="#3a1c12", ink="#100b10", gold="#e9ab35", gold_d="#b3741c", steel="#6f86ad", steel_d="#465a84", wood="#8a5327", lip="#7d3029", mouth="#2a0d10", tooth="#f3ead6", tongue="#a8413c", black="#120c12", blue="#2f56a6", blue_d="#1d3566", ochre="#c27a2c", ochre_d="#80471c", cloth="#ebe1cd", patch="#8f3322", stone="#8d8fa3", stone_d="#5d5f7a", lichen="#a9a886", reed="#5f7a4a", hornc="#e6d8b8", luo="#7a4a28", luo_l="#e9dcc0", lipf="#9a3a34", drop="#bfd9ec", ember="#ff9a3c", glow="#ffd27a", clay="#7a3a2a", clay_d="#4c2026").items()}
ID = {k: i for i, k in enumerate(C)}; LUT = np.array(list(C.values()), np.uint8)

# ---------------------------------------------------------------- who wears what. kind = body; the rest is costume
LOOKS = {
    "luanda": dict(kind="luanda", plumes=1, cowries=1, wrap="fleece"), "luanda_home": dict(kind="luanda", cowries=1, wrap="fleece"),
    "warrior": dict(kind="warrior", mane=1, wrap="red"), "warrior_o": dict(kind="warrior", mane=1, wrap="ochre"),
    "bride": dict(kind="bride", wrap="ochre", beads=1, rings=1, hoops=1), "woman_w": dict(kind="bride", wrap="cloth", rings=.4, hoops=1), "woman_o": dict(kind="bride", wrap="ochre", rings=.4), "woman_b": dict(kind="bride", wrap="blue", hoops=1),
    "elder": dict(kind="elder", wrap="blue", cap=1, tufts=1, stripe=1), "nelder": dict(kind="elder", wrap="red", cap=1, tufts=1, stripe=1), "nelder_o": dict(kind="elder", wrap="ochre", cap=1, tufts=1, stripe=1),
    "man_b": dict(kind="man", wrap="blue"), "man_o": dict(kind="man", wrap="ochre"), "man_w": dict(kind="man", wrap="cloth")}
# face layout, relative to the head joint: eye x, y, w, h, iris; nose y and width; mouth y and width; brow gap and weight
FACE = {"luanda": dict(x=.30, y=.385, w=.36, h=.115, iris=.078, ny=-.17, nw=.215, my=-.46, mw=.25, bg=.055, bt=.085),
        "warrior": dict(x=.335, y=.575, w=.40, h=.155, iris=.082, ny=-.16, nw=.215, my=-.53, mw=.25, bg=.085, bt=.06),
        "bride": dict(x=.325, y=.52, w=.44, h=.15, iris=.105, ny=.0, nw=.17, my=-.30, mw=.225, bg=.13, bt=.036),
        "elder": dict(x=.385, y=.50, w=.42, h=.15, iris=.075, ny=-.22, nw=.30, my=-.43, mw=.32, bg=.10, bt=.10),
        "man": dict(x=.335, y=.46, w=.38, h=.135, iris=.085, ny=-.15, nw=.24, my=-.48, mw=.27, bg=.075, bt=.07)}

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
    for e in ("eye.L", "eye.R"): q |= np.linalg.norm((R - h[e]) / [1.5, 1, 1.5], axis=1) < .36 * PROP[kind]["head"][1] / 1.06
    m = hc + np.array([0, FACE[kind]["my"] + .01, 1.0]); q |= (np.abs(R[:, 0]) < FACE[kind]["mw"] + .17) & (np.abs(R[:, 1] - m[1]) < .17 + .06 * (kind == "elder")) & (R[:, 2] > hc[2] + .2) & (parts["head"] > .5)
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
    "torso": lambda D: (D["parts"]["head"] + D["parts"]["neck"] + D["parts"]["armL"] + D["parts"]["armR"] + D["parts"]["legL"] + D["parts"]["legR"] < .3) & (D["R"][:, 1] > D["b"].head["root"][1] + .8),
    "arms": lambda D: _up(D, "armL") & ~_up(D, "handL") | _up(D, "armR") & ~_up(D, "handR"),
    "hands": lambda D: _up(D, "handL") | _up(D, "handR"),
    "legs": lambda D: _up(D, "legL") | _up(D, "legR"),
    "head": lambda D: _up(D, "head"),
    "beard": lambda D: _up(D, "head") & beard(D["R"], D["hc"]) if D["b"].kind == "luanda" else D["R"][:, 1] > 1e9,
    "hair": lambda D: _up(D, "head") & (D["R"][:, 1] > D["hc"][1] + .95),
    "face": lambda D: _up(D, "head") & (D["R"][:, 2] > D["hc"][2]) & (~beard(D["R"], D["hc"]) | (D["b"].kind != "luanda")) & (D["R"][:, 1] < D["hc"][1] + .8),
}
def beard(R, hc):
    """Luanda's boxed beard: jaw, chin and moustache, up to a line in front of the ears."""
    x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .012 * np.sin(R[:, 0] * 31 + R[:, 2] * 17) + .01 * np.sin(R[:, 1] * 47)
    u = np.clip((z - .12) / .62, 0, 1); cheek = np.maximum(.33 - .68 * u * u * (3 - 2 * u), -.33) + j      # sideburn, then one soft curve down to the moustache
    back = -.05 + .03 * np.sin(y * 9); jaw = -1.12 - .25 * (z - .6) + .62 * np.clip((.42 - z) / .5, 0, 1) ** 1.8 + 1.5 * j   # rounds up at the jaw's corner
    lipgap = ((x / .33) ** 4 + ((y + .52) / .17) ** 4 < 1); mous = (x < .40) & (y < -.265 - .10 * x + .3 * j) & (y > -.335 - .30 * x)
    return (((y < cheek) & ~lipgap) | mous) & (z > back) & (y > jaw)
