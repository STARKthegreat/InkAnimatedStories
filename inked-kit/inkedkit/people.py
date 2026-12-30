"""People as ink-ready 3D guides. A story describes its own cast with person() and look(); nothing here belongs to one film."""
import math, functools
import numpy as np
from . import mh
from .mh import Body, nrm, rot, X, Y, Z
from .ink3d import *

def sstep(x, a=0., b=1.): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- the cast, filled in by the story
PEOPLE, LOOKS = {}, {}
def person(name, shape, prop=None, face=None, size=1., style="man", paint=None, hair=1.02, bands=(), edges=None, ticks=None, lines=None, beard=None, wrinkles=None, art=None, waist=None, skirt=None, top="shoulder", reshape=True, colours=None):
    """A body and a face.
    shape   MakeHuman shape names and amounts, e.g. {"macrodetails/african-male-young": 1}; a * stands for both sides ("arms/*-upperarm-muscle-incr")
    prop    cartoon proportions: hand, foot, head=(x, y, z), legs, neck, torso=(width, depth), sink; scale: the whole body smaller, for a small child (the head keeps the size given by `size`)
    face    where the features sit, see FACE below; only what differs. The mouth is part of the body: shape it with mouth/... shapes
    size    the whole head, face and hair together, bigger or smaller
    style   how the face is drawn: "man", "woman" or "old"
    hair    height of the hairline above the head joint, None for a bald head. bands: painted rings, see draw.bands
    paint   your own painter instead of hair and bands: paint(D, A) -> palette ids; edges: painted colours that get an ink line
    ticks, lines   pen ticks and body lines, see draw.TICKS and draw.both; beard(R, hc) -> which skin is beard
    wrinkles  lines on the forehead (3 for old, else none); art(pen)  extra marks on the face, like a scar or a moustache, see the starter
    waist   height of the waist; skirt  dict for draw.Skirt; top  "shoulder", "halter", "fleece" or None: how the wrap covers the chest
    colours  {"skin": "#7a4226", ...}: this person's own version of palette colours"""
    colours = dict(colours or {})
    for k in ("lip", "lipf"):                                   # the upper lip is a darker version of the lower one
        if k in colours: colours.setdefault(k + "_d", "#" + "".join("%02x" % int(int(colours[k][i:i + 2], 16) * .84) for i in (1, 3, 5)))
    sh = {}
    for k, w in shape.items(): sh.update({k.replace("*", s): w for s in "lr"} if "*" in k else {k: w})
    PEOPLE[name] = dict(shape=sh, prop=dict(PROP, **(prop or {})), face=dict(FACE, **(face or {})), size=size, style=style, paint=paint, hair=hair, bands=list(bands), edges=edges, ticks=ticks, lines=lines, beard=beard, wrinkles=wrinkles, art=art, waist=waist, skirt=skirt, top=top, reshape=reshape, colours=colours); return name
def look(name, person, **costume):
    """What somebody wears. wrap: colour of a wrapped cloth. clothes: list of draw.shirt(), trousers(), cap(), shoes(), grown().
    Also: plumes, cowries, mane, beads, hoops, rings, cap, tufts (white brows and goatee), stripe, skirt=False for no hanging cloth, colours."""
    LOOKS[name] = dict(dict(wrap="cloth", kind=person), **costume); return name

def lr(n, w): return {f"{n.replace('*', s)}": w for s in "lr"}   # "arms/*-upperarm-..." for both sides

def smooth_region(V, quads, w, it):
    """Laplacian smoothing with per-vertex weight w (0..1)."""
    import scipy.sparse as sp
    Q = np.asarray(quads); a = np.concatenate([Q[:, i] for i in range(4)]); b = np.concatenate([Q[:, (i + 1) % 4] for i in range(4)])
    n = len(V); A = sp.csr_matrix((np.ones(2 * len(a)), (np.r_[a, b], np.r_[b, a])), shape=(n, n)); A.data[:] = 1
    d = np.asarray(A.sum(1)).ravel(); d[d == 0] = 1; A = sp.diags(1 / d) @ A
    for _ in range(it): V = V + w[:, None] * .7 * (A @ V - V)
    return V

PROP = dict(hand=1.32, foot=1.22, head=(1.16, 1.16, 1.12))
# face layout, relative to the head joint: eye x, y, w, h, iris, how far the outer corner lifts (cant) and where the upper lid peaks (-1 nose side .. 1); nostrils y and half-width; brow gap and weight
# Also: paint  painted marks on the skin, (points, colour) pairs, mirrored to both sides; nside  which side the nose line is on, 1 or -1; top  a height the brows never pass, under a headband
FACE = dict(x=.335, y=.480, w=.40, h=.135, iris=.102, cant=.03, peak=-.1, ny=-.150, nw=.215, bg=.095, bt=.068)
HEADBONES = ("head", "jaw", "special", "ocul", "orbic", "oris", "levator", "temporalis", "risorius", "tongue", "eye")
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
    W = tmp.W; ix = {k: i for i, k in enumerate(tmp.order)}; pr = PEOPLE[kind]["prop"]
    def grp(pred): return W[:, [i for k, i in ix.items() if pred(k)]].sum(1)
    def sc(V, w, c, s): return V + w[:, None] * ((V - c) * (np.asarray(s, float) - 1))
    V = tmp.V0.copy()
    head = W[:, ix["head"]] + grp(lambda k: k.startswith(HEADBONES[1:]))
    for S in "LR":
        hand = grp(lambda k: k.endswith("." + S) and (k.startswith(("finger", "metacarpal", "wrist"))))
        foot = grp(lambda k: k.endswith("." + S) and (k.startswith(("toe", "foot"))))
        V = sc(V, hand, tmp.head["wrist." + S], pr["hand"]); V = sc(V, foot, tmp.head["foot." + S], pr["foot"])
    hc = tmp.head["head"]; pr = dict(pr, head=tuple(np.array(pr["head"]) * PEOPLE[kind]["size"] / pr.get("scale", 1))); V = sc(V, head, hc, pr["head"])
    # bridge the eye sockets and lips so drawn eyes and mouths sit on a clean surface
    s = np.array(pr["head"]); used = np.zeros(len(V), bool); used[np.unique(tmp.quads0)] = True
    for e in (tmp.head["eye.L"], tmp.head["eye.R"]):
        c = hc + (e - hc) * s; u_ = 1 / pr.get("scale", 1); dx, dy = (V[:, 0] - c[0]) / u_, (V[:, 1] - c[1]) / u_; d = np.hypot(dx / 1.35, dy); near = used & (V[:, 2] > c[2] - .45 * u_) & (d < .62); rim = near & (d > .30) & (d < .46)
        F = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], 1); k = np.linalg.lstsq(F(dx[rim], dy[rim]), V[rim, 2], rcond=None)[0]; w = np.clip((.40 - d) / .12, 0, 1) * near
        V[:, 2] += w * (F(dx, dy) @ k - V[:, 2])
    if PEOPLE[kind]["reshape"]: V = _shape(V, pr, tmp.head) * pr.get("scale", 1); V[:, 1] += SOLE - V[np.unique(tmp.quads0), 1].min()
    return V

@functools.lru_cache(None)
def body(kind):
    M = PEOPLE[kind]["shape"]; t = Body(M); b = Body(M, edit=lambda V: _edit(kind, t)); b.kind = kind
    b.T = tris(b.quads); return b

# ---------------------------------------------------------------- palette (the film's own, cleaner and without cel shadow)
C = {k: bgr(v) for k, v in dict(skin="#b4552f", skin_d="#7c3029", skin_l="#d97b4e", palm="#d08a63", hair="#1c1016", beard="#1f1219", red="#c22a24", red_d="#7a1620", cream="#f3e7cd", cream_d="#cdb99a",
     hide="#c98a35", hide_d="#8a5a22", belt="#b0261f", white="#f7f0e2", eye="#f6efe0", eye_d="#cbb9a6", lip_d="#843823", lipf_d="#7f2d2c", iris="#3a1c12", ink="#100b10", gold="#e9ab35", gold_d="#b3741c", steel="#6f86ad", steel_d="#465a84", wood="#8a5327", lip="#98452f", mouth="#2a0d10", tooth="#f3ead6", tongue="#a8413c", black="#120c12", blue="#2f56a6", blue_d="#1d3566", ochre="#c27a2c", ochre_d="#80471c", cloth="#ebe1cd", patch="#8f3322", stone="#8d8fa3", stone_d="#5d5f7a", lichen="#a9a886", reed="#5f7a4a", hornc="#e6d8b8", luo="#7a4a28", luo_l="#e9dcc0", lipf="#9a3a34", drop="#bfd9ec", ember="#ff9a3c", glow="#ffd27a", clay="#7a3a2a", clay_d="#4c2026").items()}
ID = {k: i for i, k in enumerate(C)}; LUT = np.zeros((512, 3), np.uint8); LUT[:len(C)] = list(C.values())
def colour(name, hexcode):
    """Add a colour to the palette (or change one) and return its name."""
    C[name] = bgr(hexcode); ID.setdefault(name, len(ID)); LUT[ID[name]] = C[name]; return name

def bonew(b, pred):
    i = [j for j, k in enumerate(b.order) if pred(k)]; return b.S @ b.W[:, i].sum(1)

@functools.lru_cache(None)
def prep(kind):
    """Rest-pose data the drawing needs: positions, part weights, anchors, ticks."""
    b = body(kind); R = b.S @ b.V0; h = b.head
    parts = dict(head=bonew(b, lambda k: k.startswith(HEADBONES)), neck=bonew(b, lambda k: k.startswith("neck")),
                 armL=bonew(b, lambda k: k.endswith(".L") and k.startswith(("upperarm", "lowerarm", "wrist", "finger", "metac"))), armR=bonew(b, lambda k: k.endswith(".R") and k.startswith(("upperarm", "lowerarm", "wrist", "finger", "metac"))),
                 legL=bonew(b, lambda k: k.endswith(".L") and k.startswith(("upperleg", "lowerleg", "foot", "toe"))), legR=bonew(b, lambda k: k.endswith(".R") and k.startswith(("upperleg", "lowerleg", "foot", "toe"))),
                 handL=bonew(b, lambda k: k.endswith(".L") and k.startswith(("wrist", "finger", "metac"))), handR=bonew(b, lambda k: k.endswith(".R") and k.startswith(("wrist", "finger", "metac"))))
    used = np.zeros(len(R), bool); used[np.unique(b.quads)] = True; an = Anchors(R, b.T); hc = h["head"]; hs = PEOPLE[kind]["size"]
    headtri = parts["head"][b.T].min(1) > .5
    # quiet zones: no traced contour around the eyes and mouth, those are drawn
    from . import faces; q = np.zeros(len(R), bool); r = (R - hc) / hs; F = PEOPLE[kind]["face"]; _, dep, up = faces.lips(); dep, up = b.S @ dep, b.S @ up; v = lambda i: (b.V0[i] - hc) / hs
    for s in (-1, 1): q |= (np.abs(r[:, 0] - s * F["x"]) < .36) & (np.abs(r[:, 1] - F["y"]) < .30) & (r[:, 2] > .3)
    my, mw, lw = v(468)[1], v(faces.ring(6, "up")[-1])[0], v(468)[1] - v(5337)[1]; q |= (np.abs(r[:, 0]) < mw + .10) & (r[:, 1] < my + .22) & (r[:, 1] > my - lw - .10) & (r[:, 2] > .3) & (parts["head"] > .5); q |= dep > .5
    corner = {}
    for t, (i, j, k) in enumerate(b.T): corner.setdefault(i, (t, 0)); corner.setdefault(j, (t, 1)); corner.setdefault(k, (t, 2))
    def vert(vs): c = [corner[i] for i in vs]; return np.array([t for t, _ in c]), np.eye(3)[[j for _, j in c]]
    f = 1 + (hs - 1) * np.clip(parts["head"], 0, 1); R0 = hc + (R - hc) / f[:, None]                     # the same head before the overall enlargement: what the paint is laid out on
    return dict(b=b, R=R, R0=R0, hs=hs, parts=parts, an=an, hc=hc, headtri=headtri, quiet=q, T=b.T, N=vnormals(R, b.T), dep=dep, up=up, mouth=my, mouthw=mw, lipw=lw, vert=vert)

@functools.lru_cache(None)
def ticks(kind, seed, n, pred_name, ang, ln):
    """Short pen ticks scattered over part of the surface: list of 3-point anchored strokes."""
    D = prep(kind); R, T = D["R"], D["T"]; rng = np.random.default_rng(seed); sel = np.where(PRED[pred_name](dict(D, R=D["R0"]))[T].min(1))[0]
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
def _beard(D): f = PEOPLE[D["b"].kind]["beard"]; return f(D["R"], D["hc"]) if f else D["R"][:, 1] > 1e9
def _up(D, k, t=.5): return D["parts"][k] > t
PRED = {
    "torso": lambda D: (D["parts"]["head"] + D["parts"]["neck"] + D["parts"]["armL"] + D["parts"]["armR"] + D["parts"]["legL"] + D["parts"]["legR"] < .3) & (D["R"][:, 1] > D["b"].head["root"][1] + .8),
    "arms": lambda D: _up(D, "armL") & ~_up(D, "handL") | _up(D, "armR") & ~_up(D, "handR"),
    "hands": lambda D: _up(D, "handL") | _up(D, "handR"),
    "legs": lambda D: _up(D, "legL") | _up(D, "legR"),
    "head": lambda D: _up(D, "head"),
    "beard": lambda D: _up(D, "head") & _beard(D),
    "hair": lambda D: _up(D, "head") & (D["R"][:, 1] > D["hc"][1] + .95),
    "face": lambda D: _up(D, "head") & (D["R"][:, 2] > D["hc"][2]) & ~_beard(D) & (D["R"][:, 1] < D["hc"][1] + .8),
}
