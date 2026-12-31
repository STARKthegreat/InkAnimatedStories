"""Who is in the story, drawn as caricatures. No face is copied from a photograph. The real Doctor Cyr is only ever seen from behind."""
from garb import *
from garb import _skull, _eye3
from inkedkit import faces

for n, c in dict(gown="#f4f1e6", gown_d="#c9cbc4", aqua="#8fcabd", aqua_d="#5c9a90", blues="#4f86b8", blues_d="#2d5681", khaki="#a98f5a", khaki_d="#77623a", bandage="#f6eedd", bandage_d="#d4c3a4", gold_b="#efb42f", whites="#f7f4ea", whites_d="#cfd0cc", seablue="#2f7fc4").items(): colour(n, c)
DARK.update(gown="gown_d", blues="blues_d", khaki="khaki_d", whites="whites_d"); TICKC.update(scarlet="#6e1420", gown="#8f9a98", blues="#1d3a5a", khaki="#574522", whites="#8f9a98")
LIPS = {k: .9 for k in THIN}
YOUNG, OLD = CAU + "young", CAU + "old"

# ---------------------------------------------------------------- the impostor
DEMARA = dict(size=1.20, shape={**LIPS, YOUNG: .75, OLD: .25, UNI + "young-averagemuscle-maxweight": 1., "head/head-round": .9, "head/head-fat-incr": .7, "nose/nose-volume-incr": .5, "nose/nose-point-up": .4, "nose/nose-scale-vert-decr": .3, "chin/chin-width-incr": .7, "neck/neck-double-incr": .8, "stomach/stomach-pregnant-incr": .85, "torso/measure-waist-circ-incr": .9, "torso/measure-hips-circ-incr": .3, "head/head-square": .4, **lr("cheek/*-cheek-volume-incr", .9)},
              prop=dict(hand=1.50, foot=1.24, head=(1.32, 1.14, 1.22), legs=.88, torso=(1.24, 1.26), sink=.15), hair=1.10, waist=2.5, wrinkles=1, colours=dict(skin("#e3a07a", "#f8c8a4", "#c07a60"), hair="#5a3522"), ticks=T_(6), face=dict(x=.345, y=.440, w=.42, h=.165, iris=.104, bg=.125, bt=.085, ny=-.10, nw=.23))
person("demara", **DEMARA)

# ---------------------------------------------------------------- the ship's company
CAPTAIN = dict(size=1.16, shape={**LIPS, YOUNG: .45, OLD: .55, UNI + "young-averagemuscle-minweight": 1., "head/head-rectangular": 1., "head/head-scale-vert-incr": .9, "nose/nose-scale-depth-incr": .9, "nose/nose-hump-incr": .7, "nose/nose-scale-vert-incr": .5, "chin/chin-height-incr": 1., "chin/chin-width-incr": .7, "chin/chin-prominent-incr": .9, "chin/chin-cleft-incr": .8, **lr("cheek/*-cheek-inner-decr", .8), **lr("cheek/*-cheek-bones-incr", .8), "neck/neck-scale-vert-incr": .6},
               prop=dict(hand=1.36, foot=1.22, head=(1.08, 1.30, 1.14), legs=1.12, neck=.35, torso=(1.06, .96)), hair=1.0, wrinkles=2, waist=2.75, colours=dict(skin("#d58c66", "#f0b792", "#ac6349"), hair="#a7a2a5", iris="#2f7fc4"), ticks=T_(9), face=dict(x=.320, y=.475, w=.42, h=.140, iris=.108, bg=.095, bt=.115, ny=-.20, nw=.19))
person("captain", **CAPTAIN)
def flush(R, hc):
    """The sore patch over the bad tooth (painted the way stubble is, so it gets no ink line)."""
    q = (R - hc) / 1.16; d = np.stack([(q[:, 0] - .62) / .27, (q[:, 1] + .60) / .25, (q[:, 2] - .42) / .36], 1); return ((d ** 2).sum(1) < 1 + .10 * ring_noise(R)) & (q[:, 2] > 0)
person("captain_sore", **dict(CAPTAIN, beard=flush, edges=["hair"], colours=dict(CAPTAIN["colours"], beard="#d97d66"), shape={**CAPTAIN["shape"], "cheek/l-cheek-inner-decr": 0., "cheek/l-cheek-volume-incr": 1., "cheek/r-cheek-volume-incr": .3}))      # the bad tooth: one cheek softly swollen
person("aide", size=1.24, shape={**LIPS, YOUNG: 1., UNI + "young-minmuscle-minweight": 1., "head/head-oval": .6, "nose/nose-point-up": 1., "nose/nose-scale-vert-decr": .5, "nose/nose-volume-incr": .3, "chin/chin-prominent-decr": .8, "chin/chin-triangle": .6, "neck/neck-scale-horiz-decr": .7, **lr("ears/*-ear-wing-incr", 1.), **lr("ears/*-ear-scale-incr", 1.4)},
       prop=dict(hand=1.38, foot=1.34, head=(1.20, 1.20, 1.16), legs=.80, torso=(.90, .92), neck=.35), hair=1.0, waist=2.5, colours=dict(skin("#eeb48e", "#fdd6b4", "#cc8468"), hair="#c06a2a"), ticks=T_(12), face=dict(x=.335, y=.470, w=.46, h=.185, iris=.112, bg=.130, bt=.055, ny=-.12, nw=.18))
person("tar1", size=1.16, shape={**LIPS, YOUNG: 1., UNI + "young-maxmuscle-averageweight": 1., "head/head-square": .9, "chin/chin-width-incr": 1., "nose/nose-volume-incr": .8, "nose/nose-hump-incr": .4}, prop=dict(hand=1.44, foot=1.26, head=(1.22, 1.12, 1.16), legs=.96, torso=(1.08, 1.04)), beard=stubble, hair=1.0, edges=["hair"], waist=2.6, colours=dict(skin("#cf8659", "#eaae82", "#96493a"), hair="#2a1a18", beard="#a86d4c"), ticks=T_(6), face=dict(x=.340, y=.455, w=.40, h=.140, iris=.100, bg=.090, bt=.095))
person("tar2", size=1.18, shape={**LIPS, "macrodetails/african-male-young": .9, YOUNG: .1, UNI + "young-averagemuscle-averageweight": 1., "head/head-round": .6, "chin/chin-width-incr": .3}, prop=dict(hand=1.36, foot=1.24, head=(1.16, 1.16, 1.14), legs=1.02), hair=1.02, waist=2.6, colours=dict(skin("#7a4530", "#a0664a", "#5f2c26"), hair="#1b1216"), ticks=T_(5), face=dict(x=.335, y=.465, w=.44, h=.165, iris=.108, bg=.110, bt=.070))
person("tar3", size=1.18, shape={**LIPS, YOUNG: .5, OLD: .5, UNI + "young-averagemuscle-averageweight": 1., "head/head-oval": .7, "head/head-scale-vert-incr": .5, "nose/nose-scale-vert-incr": .8, "nose/nose-volume-incr": .6, **lr("ears/*-ear-wing-incr", .8)}, prop=dict(hand=1.38, foot=1.26, head=(1.12, 1.22, 1.14), legs=1.05, neck=.25), art=moustache("bushy"), hair=1.0, waist=2.65, colours=dict(skin("#df9c76", "#f5c29c", "#b8705a"), hair="#8a4422"), ticks=T_(8), face=dict(x=.325, y=.470, w=.41, h=.150, iris=.100, bg=.105, bt=.080))
person("cyr", size=1.16, shape={**LIPS, YOUNG: 1., UNI + "young-averagemuscle-averageweight": 1., "head/head-oval": .5}, prop=dict(hand=1.36, foot=1.24, head=(1.14, 1.16, 1.12), legs=1.0), hair=1.0, waist=2.6, colours=dict(skin("#dc9a74", "#f2c09c", "#b8705a"), hair="#2b1c1a"), face=dict(x=.335, y=.465, w=.41, h=.145))

person("boy", size=.96, shape={**LIPS, YOUNG: 1., UNI + "young-minmuscle-averageweight": 1., "head/head-round": .9, "chin/chin-prominent-decr": .6, "nose/nose-scale-vert-decr": .7, "nose/nose-point-up": .8, **lr("ears/*-ear-wing-incr", .8), **lr("cheek/*-cheek-volume-incr", .6)}, prop=dict(hand=1.30, foot=1.30, head=(1.42, 1.36, 1.36), legs=.74, torso=(.86, .80)), hair=1.12, waist=2.3, colours=dict(skin("#f0b890", "#ffdcba", "#cc8468"), hair="#d99a3a"), ticks=T_(9), face=dict(x=.345, y=.440, w=.44, h=.190, iris=.118, bg=.080, bt=.060, ny=-.10, nw=.17))

_shape0 = faces.face_shape
def _toothache(D, ex):
    """The kit's face, plus the captain's bad tooth: a soft swelling low on the jaw. `throb` in the expression makes it pulse."""
    V = _shape0(D, ex)
    if D["b"].kind != "captain_sore": return V
    hs = D["hs"]; q = (D["b"].V0 - D["hc"]) / hs; c = np.array([.55, D["mouth"] - .10, .34]); g = np.exp(-(((q - c) / [.60, .50, .62]) ** 2).sum(1)) * np.clip(q[:, 0] / .30, 0, 1) * faces.head_weight("captain_sore"); k = 1 + .22 * (ex or {}).get("throb", 0.)
    return V + (g * k * hs)[:, None] * [.25, -.02, .18]
faces.face_shape = _toothache

# ---------------------------------------------------------------- what they wear
def gown(kind, under="navy_d", gap=1., tie="gown_d"):
    """A surgeon's gown that never quite closes: a wedge of uniform shows down the middle, held by two straining ties."""
    def paint(a):
        x, y, z = a[:, 0], a[:, 1], a[:, 2]; h = body(kind).head; ny, ry = h["neck01"][1], h["root"][1]; arm = np.abs(x) > np.abs(h["upperarm01.L"][0]) + .15; f = (z > .1) & ~arm; id = np.full(len(a), ID["gown"]); u = (y - ry) / (ny - ry)
        w = gap * (.30 + .75 * np.sin(np.pi * np.clip(u * .92, 0, 1)) ** 1.3); id[f & (np.abs(x) < w + .16)] = ID["gown_d"]; id[f & (np.abs(x) < w)] = ID[under]
        for i in range(4): id[f & (np.hypot(x, y - (ny - .75 - i * 1.15)) < .15)] = ID["gold_b"]
        for v in (.20, .80): id[f & (np.abs(x) < w + .30) & (np.abs(y - (ry + v * (ny - ry)) - .10 * np.sin(x * 2)) < .085)] = ID["gown"]
        id[(y > ny + .28) & ~arm] = ID[under]
        for S, m in (("L", x > 0), ("R", x < 0)): A, B = h["upperarm01." + S], h["wrist." + S]; d = B - A; t = ((a - A) @ d) / (d @ d); id[m & arm & (t > .885)] = ID["gown_d"]
        return id
    return grown(jacket(-1.75, .955, .70), "gown", off=.30, paint=paint, edges=["gown_d", under, "gold_b"], folds=56, tick=TICKC["gown"], name="jacket")
@functools.lru_cache(None)
def _mask(kind):
    """The shell of a cloth mask: a hull round the nose, mouth and chin, so no lips show through."""
    from scipy.spatial import ConvexHull
    D = prep(kind); hs = D["hs"]; u = np.unique(D["T"][D["headtri"]]); q = (D["R"][u] - D["hc"]) / hs; x, y, z = q.T; m = (y < .15 - .14 * np.abs(x)) & (y > D["mouth"] - .62) & (z > .10); P = q[m]; h = ConvexHull(P)
    c = P.mean(0); g = 46; th = np.linspace(-1.62, 1.62, g); y1, y0 = .15, P[:, 1].min() + .02; V, A, T = [], [], []; E = h.equations
    for i, a in enumerate(np.linspace(0, 1, 26)):
        for t in th:
            top = y1 - .14 * abs(math.sin(t)); o = np.array([0, top + (y0 - top) * a, c[2] - .35]); d = np.array([math.sin(t), 0, math.cos(t)]); den = E[:, :3] @ d; k = -(E[:, :3] @ o + E[:, 3]); r = np.min(np.where(den > 1e-6, k / np.where(den > 1e-6, den, 1), 9)); V.append(o + d * (max(r, .25) + .10)); A.append((t, a, 0))
    T = [q_ for i in range(25) for j in range(g - 1) for q_ in ((i * g + j, (i + 1) * g + j, (i + 1) * g + j + 1), (i * g + j, (i + 1) * g + j + 1, i * g + j + 1))]
    return np.array(V) * hs, np.array(A), np.array(T)
def mask3(p, down=0.):
    """A pleated cloth mask with loops round the ears, up over the nose or pulled down and bunched under the chin."""
    V, A, T = _mask(p.b.kind); hs = prep(p.b.kind)["hs"]
    if down: lo = V[:, 1].min(); d = float(down); V = V * (1 - d) + (V * [1.0, .34, 1.0] + [0, lo - lo * .34 - .13 * hs, .02 * hs]) * d + [0, 0, .10 * hs * math.sin(math.pi * d)]
    W_ = np.array([p.at("head", v) for v in V]); m = Mesh(W_, T, np.full(len(T), ID["aqua"]), "hat"); m.A = A
    m.paint = lambda a: np.where((np.abs(a[:, 1] - .30) < .016) | (np.abs(a[:, 1] - .50) < .016) | (np.abs(a[:, 1] - .70) < .016) | (a[:, 1] < .045), ID["aqua_d"], ID["aqua"]); o = [m]; g = 46
    for j, s in ((0, -1), (g - 1, 1)):
        for i, y in ((3, .30), (21, .02)): e = np.array([s * 1.0 * hs * PEOPLE[p.b.kind]["prop"]["head"][0] / 1.32 * .98, y * hs, .0]); o.append(tube([W_[i * g + j], p.at("head", (V[i * g + j] + e) / 2 + [s * .04, 0, 0]), p.at("head", e)], .022 * hs, "aqua_d", "ring", 6))
    return o
def dress(name, kind, col, *over, legs=None, boot="ink_b", hatt=None, neckwear=True, **k):
    look(name, kind, skirt=False, wrap=col, top=None, clothes=[pants(legs or col), shoes(boot, top=.90, off=.12), suit(kind, col, **k)] + ([collar(top=.30 if kind.startswith("captain") else .52)] if neckwear else []) + list(over)); SHOE[name] = boot
    if hatt: HATS[name] = hatt
def scrubs(name, kind, *over, hatt=None):
    look(name, kind, skirt=False, wrap="navy", top=None, clothes=[pants("navy"), shoes("ink_b", top=.90, off=.12), gown(kind)] + list(over)); SHOE[name] = "ink_b"
    if hatt: HATS[name] = hatt
def rating(name, kind, col="blues", hatt=("sailor", "whites", "navy_d"), legs="navy", trim=None):
    """A sailor: open-necked blue shirt, rolled sleeves, dark trousers."""
    def paint(a): x, y, z = a.T; ny = body(kind).head["neck01"][1]; id = np.full(len(a), ID[col]); v = (z > .1) & (y > ny - 1.3) & (np.abs(x) < (y - ny + 1.3) * .50); id[v] = ID["whites"]; id[(z > .1) & (y > ny - 1.5) & (np.abs(np.abs(x) - (y - ny + 1.3) * .50 - .16) < .17) & (np.abs(x) < 1.3)] = ID[trim or DARK[col]]; return id
    look(name, kind, skirt=False, wrap=legs, top=None, clothes=[pants(legs), shoes("ink_b", top=.90, off=.12), shirt(col, sleeve=.52, hem=-.35, neck=.45, paint=paint, edges=["whites", trim or DARK[col]], tick=TICKC[col], off=.24)]); SHOE[name] = "ink_b"
    if hatt: HATS[name] = hatt
SHOE, HATS = {}, {}
CAPW = ("officer", "whites", "gold_b"); SCRUB = ("pill", "aqua", "aqua_d")
scrubs("demara", "demara"); scrubs("demara_mask", "demara", hatt=SCRUB); scrubs("demara_chin", "demara", hatt=SCRUB)
scrubs("demara_shut", "demara"); LOOKS["demara_shut"]["clothes"][2] = gown("demara", gap=.30)
rating("boy", "boy", "scarlet", legs="camel", trim="ochre_d", hatt=None)
dress("demara_navy", "demara", "navy", tie="ink_b", double=True, buttons="gold_b", cuff="gold_b", hatt=CAPW)
dress("demara_civ", "demara", "brown", tie="scarlet", lapel="brown_d", legs="camel")
for k in ("captain", "captain_sore"): dress(k, k, "navy", tie="ink_b", double=True, buttons="gold_b", cuff="gold_b", hatt=CAPW)
rating("aide", "aide", "whites", legs="whites", trim="navy"); rating("tar1", "tar1"); rating("tar2", "tar2"); rating("tar3", "tar3")
dress("clerk", "tar3", "navy", tie="ink_b", double=True, buttons="gold_b", cuff="gold_b", hatt=CAPW)
dress("guard1", "tar1", "khaki", tie="brown_d", plain=True, neckwear=False, hatt=("officer", "khaki", "khaki_d")); dress("guard2", "tar3", "khaki", tie="brown_d", plain=True, neckwear=False, hatt=("officer", "khaki", "khaki_d"))
for i, k in enumerate(("tar1", "tar2", "tar3")): rating("hurt%d" % (i + 1), k, "khaki", hatt=None, legs="khaki")
dress("cyr", "cyr", "whites", tie="wine", vest="moss", lapel="whites_d", legs="brown", buttons="whites_d", cuff="whites")

# ---------------------------------------------------------------- what is always on their heads
def bandage(p, side=1):
    """Turns of white bandage round the head."""
    hs = prep(p.b.kind)["hs"]; sx, need, sz, zo, y0 = _skull(p.b.kind); th = np.linspace(math.pi, 3 * math.pi, 49); o = []
    for i, (dy, tl) in enumerate(((.96, .07), (1.10, -.09), (1.24, .10), (1.38, -.04), (1.50, .03))):
        r = (.90, .92, .84, .66, .38)[i]; P = [p.at("head", (math.sin(t) * sx * r, y0 + dy + tl * side * math.sin(t) + .04 * math.cos(t), math.cos(t) * sz * r * 1.07 + zo)) for t in th]; o.append(tube(P, .135 * hs, "bandage", "ring", 8, cap=False))
    return o
class Who(Fig):
    """A Fig that dresses itself: hat, glasses, bandage, shoes. Lit mostly from the front, so a brim shades the brow and not the face."""
    def __init__(s, look, a, ex=None, t=0., hatted=True, tip=(0, 0, 0), extra=(), shod=True, specs=True, slip=0., mask=None, **k):
        """mask: how far the surgeon's mask is pulled down, 0 up over the nose to 1 under the chin."""
        a.done(); p = a.p; kind = LOOKS[look]["kind"]; e = list(extra)
        if hatted and look in HATS: h = HATS[look]; e += hat(p, *(("pill", h[1], h[1]) if h[0] == "sailor" else h), tip=tuple(np.add(tip, (-4, 0, 5 if h[0] == "sailor" else 0))), y=(.04 if kind == "tar1" else -.05) if h[0] == "sailor" else 0.)
        if look.startswith("hurt") and look != "hurt2": e += bandage(p, 1 if look == "hurt1" else -1)
        if kind == "demara" and specs: e += glasses(p, "ink_b", r=.31, w=.023, slip=slip)
        if look in ("demara_mask", "demara_chin"): e += mask3(p, float(look == "demara_chin") if mask is None else mask)
        if shod: e += shoes3(p, SHOE[look])
        super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=e, **k)
    def draw(s, cam, *a, **k):
        old = s.sdir
        if old is None: s.sdir = nrm(nrm(cam.pos - s.p.P["head"]) * [1, 0, 1]) * 1.0 + np.array([0, .22, 0]) - .60 * cam.R[0]
        r = Fig.draw(s, cam, *a, **k); s.sdir = old; return r
