"""Who is in the story. Bodies, faces and dress. What has a source and what is a design choice is in README.md."""
from inkedkit import *
from inkedkit.draw import BELTS, prep, waist
from inkedkit.people import lr, sstep

for k, v in dict(crimson="#b3261f", crimson_d="#7a1820", azure="#2f62a8", azure_d="#1e3f74", saffron="#e0982f", saffron_d="#a8641f", sea="#2f8a86", sea_d="#1c5a5c", linen="#ece2cd", linen_d="#cdbd9e", bronze="#c98f3f", bronze_d="#8a5a26", bronze_l="#e6bb67",
                 tusk="#efe4c8", leather="#7a4526", leather_d="#4f2a1a", wool="#f1ecdf", wool_d="#c9c1b2", greyhair="#8d8a8c", rust="#8f3d22", rust_l="#b9552d", clay2="#c0673b", moss="#76803f", moss_d="#4c5429", plum="#6b2f57", plum_d="#451c3a", toga="#f3ecdc", laurel="#5f8a3c", laurel_d="#3c6230",
                 pine="#c98a4b", pine_d="#a96c38", pine_l="#dca566", seam="#4b2a1a", tar="#3a2620", snake="#2f8f7f", snake_d="#1d5f60", snake_l="#e3d49a", crest="#c4242c", marble="#e6dfd6", marble_d="#b9aeb0").items(): colour(k, v)
BELTS.update(priest=(.62, ["azure", "wool", "azure"], "stitch"), king=(1.0, ["gold", "crimson_d", "gold"], "beads"), greek=(.8, "leather", "stitch"), trojan=(.8, "bronze", "stitch"), prince=(.7, ["gold", "sea"], "stitch"), toga=(0, None, "stitch"), lady=(.6, "gold", "stitch"))
TICK = "#6b321c"
def skin(h, l, lip): return dict(skin=h, skin_l=l, skin_d="#8a4a34", lip=lip, lipf=lip)
THIN = {"mouth/mouth-lowerlip-volume-decr": .3, "mouth/mouth-lowerlip-height-decr": .3}
def T_(arms=60, legs=60, face=8, col=TICK): return [("arms", arms, 20, .17, col), ("hands", 30, 60, .11, col), ("legs", legs, 70, .19, col), ("torso", 40, 75, .19, col), ("face", face, 80, .05, "#8a4a30")]

# ---------------------------------------------------------------- hair and beards, as pieces that grow out of the head
def _face(r):
    D = prep(r.b.kind); R = r.R; return D, np.abs(r.x), r.hy, r.hz, D["dep"]
def strands(col, dark, n=9., wave=.9, thin=.80):
    """Locks of hair: darker, wavy, tapering streaks that get an ink line."""
    keep = {}
    def pt(a): q = a - keep["c"]; an = np.arctan2(q[:, 0], q[:, 2] + .10); y = q[:, 1]; u = an * n + wave * np.sin(y * 3.1 + 2.2 * np.sin(an * 2.7)) + .5 * np.sin(y * 7 + an * 5); w = np.sin(u); k = thin + .16 * np.sin(y * 5.3 + 3 * np.floor(u / 6.2832 + .25)); return np.where(w > k, ID[dark], ID[col])
    return keep, pt
DARK = dict(wool="wool_d", hair="hair_l", rust="rust_d", rust_l="rust", greyhair="grey_d", linen="linen_d")
colour("hair_l", "#3d2a33"); colour("rust_d", "#64240f"); colour("grey_d", "#67646a")
def _strands(g, col, n=9., wave=.9, thin=.80):
    keep, pt = strands(col, DARK[col], n, wave, thin); sel0 = g["select"]
    def sel(r): keep["c"] = prep(r.b.kind)["hc"]; return sel0(r)
    g.update(select=sel, paint=pt, edges=[DARK[col]]); return g
def beard(col, length=.5, width=.30, tick="#a79f92", top=.02, fork=0., curl=0., name="beard", folds=170, chop=9., cheek=.10):
    """A full beard: from in front of the ears, under the lips, down the chin. length: how far it hangs below the chin."""
    def area(r):
        D, x, y, z, dep = _face(r); my, mw, lw = D["mouth"], D["mouthw"], D["lipw"]; u = np.clip((z - .05) / .75, 0, 1); line = top + .30 - (top + .30 - (my + .10)) * u * u * (3 - 2 * u); lip = (x < mw + .04) & (y > my - lw - .015)
        return (r.head > .5) & (y < line + .012 * r.noise) & (z > -.10 + .25 * np.clip((y - .1) / .5, 0, 1)) & ~lip & (dep < .5) & (y > -1.35)
    def amount(r):
        D, x, y, z, dep = _face(r); my = D["mouth"]; return cheek + width * np.clip((my + .05 - y) / .45, 0, 1) * np.clip(z / .4 + .2, 0, 1)
    def down(r):
        D, x, y, z, dep = _face(r); my = D["mouth"]; q = np.clip((my - D["lipw"] - y) / .40, 0, 1) * np.clip((z + .05) / .55, 0, 1); q = np.minimum(q, chop); f = np.stack([np.sign(r.x) * fork * q * np.clip(x / .25, 0, 1), -length * q ** 1.2 * (1 - .75 * np.clip((x - .10) / .62, 0, 1) ** 1.4) * (1 - fork * 1.2 * np.exp(-(x / .10) ** 2)), .10 * length * q], 1); return f
    g = grown(area, col, off=amount, pull=down, bone="head", folds=folds, tick=tick, tl=.30, drape=2, name=name); return g if name == "fleece" else _strands(g, col, 11.)
def hair(col, back=.20, low=-.55, line=.98, puff=.16, tick="#5a4038", folds=170, name="hairdo", side=.0, sweep=0., part=0.):
    """Hair over the skull. line: hairline above the head joint; low: how far it comes down behind; back: how far it hangs away from the neck."""
    def area(r):
        x, y, z = np.abs(r.x), r.hy, r.hz; ear = (x > .80) & (y < .62 + side) & (y > -.45) & (z > -.30) & (z < .35); front = np.where(z > .05, line + part * np.exp(-(x / .16) ** 2) - .30 * np.clip((x - .45) / .45, 0, 1) - 1.0 * np.clip((.45 - z) / .5, 0, 1) * (x > .5), low); return (r.head + r.neck > .5) & (y > np.maximum(front, low) + .02 * r.noise) & ~ear & ~((z > .42) & (y < line - .32))
    def amount(r): return .05 + puff * np.clip((r.hy - low) / .5, .2, 1) + .035 * np.sin(np.arctan2(r.x, r.hz) * 9 + r.hy * 3)
    def down(r): q = np.clip((.35 - r.hy) / .9, 0, 1) * np.clip((-r.hz + .1) / .5, 0, 1); f = np.clip((r.hz - .2) / .5, 0, 1) * np.clip((r.hy - .6) / .4, 0, 1); return np.stack([.25 * back * q * np.sign(r.x) * np.clip(np.abs(r.x), 0, 1), -.35 * back * q + sweep * f, -back * q], 1)
    g = grown(area, col, off=amount, pull=down, bone="head", folds=folds, tick=tick, tl=.26, smooth=False, drape=2, name=name); return _strands(g, col) if name == "hairdo" else g
def curls(col, line=.92, low=-.30, puff=.22, tick="#5a4038", folds=150, ring=False, cap=9.):
    """Short curly hair with a bumpy edge."""
    def area(r): x, y, z = np.abs(r.x), r.hy, r.hz; ear = (x > .82) & (y < .55) & (y > -.45) & (z > -.28); return (r.head > .5) & (y > np.where(z > .1, line - .22 * np.clip((x - .5) / .4, 0, 1), np.where(z > -.25, .45, low)) + .02 * r.noise) & ~ear & ((y < cap - 0.75 * np.clip((.12 - z) / .5, 0, 1)) if ring is False else (y < 1.02))
    return grown(area, col, off=lambda r: .06 + puff * np.clip((r.hy - low) / .8, .25, 1) + .03 * r.noise, folds=folds, tick=tick, drape=2, name="fleece")
def moustache(col, w=1.15, droop=.18, th=.075):
    def f(pen):
        y, m = pen.mouth + .085, pen.mouthw
        for s in (-1, 1):
            P = [(.02 * s, y + th * .9), (.45 * m * s, y + th), (.95 * m * s, y + .01), (w * m * s, y - droop), (.92 * m * s, y - droop * .55 - .015), (.55 * m * s, y - .012), (.02 * s, y - .006)]; pen.fill(P, col); pen.line(P + [P[0]], .5, t=3)
            for a in (.3, .6): pen.line([(a * m * s, y + th * .7), ((a + .22) * m * s, y + th * .15)], .35, t=4)
    return f

# ---------------------------------------------------------------- cloth
def bordered(base, cols, seam=None):
    """Bands of colour at the end of a short sleeve and round the neck."""
    return base, cols
def tunic(col, sleeve=.36, neck=.55, trim=(), **k):
    """A short-sleeved shirt with woven bands at the sleeve ends."""
    def pt(a):
        id = np.full(len(a), ID[col]); return id
    def make():
        keep = {}
        base = shirt(col, sleeve=sleeve, neck=neck, hem=-1., **dict(dict(off=.15), **k)); sel0 = base["select"]
        def sel(r): keep["r"] = r; return sel0(r) & (r.y > waist(r.b.kind) - .45)
        def paint(a):
            h = keep["r"].b.head; id = np.full(len(a), ID[col]); L = a[:, 0] > 0
            for S, m in (("L", L), ("R", ~L)):
                A, B = h["upperarm01." + S], h["wrist." + S]; d = B - A; t = ((a - A) @ d) / (d @ d); out = np.abs(a[:, 0]) > np.abs(A[0]) - .1; e = (sleeve - t) / .045
                for i, c in enumerate(trim): id[m & out & (e > i) & (e < i + 1)] = ID[c]
            return id
        base.update(select=sel)
        if trim: base.update(paint=paint, edges=list(dict.fromkeys(trim)))
        return base
    return make()
def panel(half, cols, hem=(), base=None):
    """Border down the front of a skirt and round its hem. cols: from the outside of the panel inwards; hem: rows from the bottom up."""
    def pt(th, y, ln):
        id = np.full(len(th), -1); w = .16
        if half:
            e = half - np.abs(th)
            for i, c in enumerate(cols): id[(e > i * w * .5) & (e < (i + 1) * w * .5)] = ID[c]
        for i, (c, hh) in enumerate(hem): lo = sum(q for _, q in hem[:i]); id[(ln - y > lo + .12) & (ln - y < lo + hh + .12)] = ID[c]
        return id
    return dict(paint=pt, edges=list(dict.fromkeys(list(cols) + [c for c, _ in hem])))
def shawl(col, side=1, width=.95, slope=.80, off=.40, trim=None, back=True, low=-.2, tick="#4a2412"):
    """A long cloth over one shoulder (side 1: his left), across the chest and under the other arm, with a woven edge."""
    n = np.array([slope, 1.]) / math.hypot(slope, 1); keep = {}
    def d_(r): h = r.b.head; c = h["upperarm01.L"]; return ((r.x * side + .0) * -n[0] + (r.y - c[1] + .9) * n[1]) * 1.
    def d2(a, b): c = b.head["upperarm01.L"]; return (a[:, 0] * side) * -n[0] + (a[:, 1] - c[1] + .9) * n[1]
    def sel(r): keep["b"] = r.b; d = d2(r.R, r.b); return (r.head + r.neck < .5) & ((r.arm < .55) | ((r.x * side > 0) & (r.along("upperarm01", "wrist") < .10))) & (np.abs(d) < width) & (r.y > r.b.head["root"][1] + low)
    def pt(a): d = d2(a, keep["b"]); return np.where(np.abs(d) > width - .17, ID[trim or col], ID[col])
    return grown(sel, col, off=off, paint=pt if trim else None, edges=[trim] if trim else [], folds=70, tick=tick, drape=8, name="shawl")
def headband(cols, at=.74, h=.20, tilt=.16, off=.10):
    """A band wound round the brow. cols: rows from the bottom up."""
    s = lambda y, z: y - tilt * z
    def sel(r): return (r.head > .5) & (np.abs(s(r.hy, r.hz) - at) < h / 2 + .02) & ~((np.abs(r.x) > .9) & (r.hy < .4))
    keep = {}
    def sel2(r): keep["c"] = prep(r.b.kind)["hc"]; return sel(r)
    def pt(a): q = a - keep["c"]; u = np.clip((s(q[:, 1], q[:, 2]) - at) / h + .5, 0, .999); return np.array([ID[c] for c in cols])[(u * len(cols)).astype(int)]
    return grown(sel2, cols[0], off=off, paint=pt, edges=list(dict.fromkeys(cols)), folds=0, drape=5, smooth=True, name="band")
def helmet(col="bronze", rim="bronze_d", line=.70, slope=-.10, tusks=False, guard=True, off=.17):
    """A bronze cap with a rolled rim and cheek pieces, or rows of boar's tusk sewn on felt."""
    keep = {}
    def sel(r):
        keep["c"] = prep(r.b.kind)["hc"]; x, y, z = np.abs(r.x), r.hy, r.hz; ear = (x > .80) & (y < .30) & (z > -.30); dome = y > line + slope * z - .75 * np.clip((.12 - z) / .5, 0, 1); ck = guard & (z > .02) & (z < .40 + .10 * (y > 0)) & (x > .52) & (y > -.38) & (y < line + .2); return (r.head > .5) & (dome & ~ear | ck)
    def pt(a):
        q = a - keep["c"]; x, y, z = q.T; id = np.full(len(a), ID[col]); d = y - (line + slope * z - .75 * np.clip((.12 - z) / .5, 0, 1))
        if tusks:
            row = np.clip((y - .30) / .24, 0, 9); k = np.floor(row); an = np.arctan2(x, z) * (4.6 - .45 * k) + .5 * (k % 2) + .22 * np.sin((row % 1) * np.pi) * np.where(k % 2, 1, -1); id = np.where((np.abs((an % 1) - .5) > .42) | ((row % 1) < .12), ID["leather_d"], ID["tusk"])
        id[(d < .13) & (y > -.45)] = ID[rim]; return id
    return grown(sel, col, off=off, paint=pt, edges=[rim] + (["leather_d"] if tusks else []), folds=0 if tusks else 14, tick="#6e4420", drape=5, smooth=True, name="helm")
def corselet(col="bronze", dark="bronze_d"):
    """A shirt of overlapping bronze scales."""
    b = shirt(col, sleeve=.10, neck=.45, hem=.55)
    def pt(a): k = np.floor(a[:, 1] / .42); u = (a[:, 0] + a[:, 2] * .8) / .40 + .5 * (k % 2); v = a[:, 1] / .42 - k; c = np.abs((u % 1) - .5) * 2; return np.where(v < .16 + .42 * c ** 3, ID[dark], ID[col])
    b.update(paint=pt, edges=[dark], folds=0, off=.36); return b
def greaves(col="linen"): return grown(lambda r: (r.leg > .5) & (r.along("upperleg01", "foot") > .58) & (r.along("upperleg01", "foot") < .93), col, off=.08, folds=20, tick="#8a7a60", drape=3)
def sandals(col="leather"): return shoes(col, top=.955)

# ---------------------------------------------------------------- the five who carry the story
CAU = "macrodetails/caucasian-male-"
UNI = "macrodetails/universal-male-"
person("laocoon", {**THIN, CAU + "old": .85, CAU + "young": .15, UNI + "old-averagemuscle-minweight": .8, "head/head-rectangular": .5, "head/head-scale-vert-incr": .5, "nose/nose-hump-incr": .9, "nose/nose-scale-vert-incr": .7, "nose/nose-scale-depth-incr": .5, "nose/nose-point-down": .4, "chin/chin-height-incr": .3, **lr("cheek/*-cheek-bones-incr", .9), **lr("cheek/*-cheek-inner-decr", .7), "neck/neck-scale-vert-incr": .4, **lr("ears/*-ear-scale-incr", .4)},
       prop=dict(hand=1.40, foot=1.24, head=(1.16, 1.20, 1.16), legs=1.02, neck=.12), style="old", hair=None, bands=[], edges=[], waist=2.7, wrinkles=2, art=moustache("wool", 1.55, .07, .095), colours=skin("#c2835c", "#dba37a", "#99523f"), ticks=T_(70, 50, 16),
       face=dict(x=.335, y=.470, w=.40, h=.135, iris=.098, cant=-.02, peak=-.1, ny=-.20, nw=.20, bg=.085, bt=.125, top=.74), skirt=dict(clear=1.5, folds=11, rows=24, hem=.03, style="priest"))
person("priam", {**THIN, CAU + "old": .45, CAU + "young": .55, UNI + "young-minmuscle-maxweight": 1., "head/head-round": .7, "head/head-fat-incr": .9, **lr("cheek/*-cheek-volume-incr", .9), "nose/nose-volume-incr": .9, "nose/nose-scale-horiz-incr": .6, "nose/nose-point-width-incr": .6, "neck/neck-double-incr": .8, "stomach/stomach-tone-decr": .8, "stomach/stomach-pregnant-incr": .5, "chin/chin-width-incr": .5, "mouth/mouth-scale-horiz-incr": .4},
       prop=dict(hand=1.26, foot=1.18, head=(1.22, 1.14, 1.18), legs=.86, neck=-.12, torso=(1.10, 1.16)), hair=None, edges=[], waist=2.6, colours=skin("#b9744d", "#d5966c", "#94463a"), ticks=T_(40, 20, 6), art=moustache("hair", 1.25, .16, .085),
       face=dict(x=.315, y=.455, w=.35, h=.125, iris=.094, cant=.04, peak=.05, ny=-.13, nw=.245, bg=.115, bt=.075, top=.80), skirt=dict(clear=1.3, folds=9, rows=24, hem=.03, style="king"))
person("odysseus", {**THIN, CAU + "young": .8, CAU + "old": .2, UNI + "young-maxmuscle-averageweight": .9, "head/head-square": .7, "chin/chin-width-incr": .8, "chin/chin-bones-incr": .5, "nose/nose-width2-incr": .7, "nose/nose-scale-horiz-incr": .4, "nose/nose-point-up": .3, **lr("ears/*-ear-wing-incr", 1), **lr("ears/*-ear-scale-incr", .5), "torso/torso-muscle-pectoral-incr": .6, "neck/neck-scale-horiz-incr": .6},
       prop=dict(hand=1.42, foot=1.32, head=(1.24, 1.10, 1.16), legs=.82, neck=-.10, torso=(1.12, 1.05)), hair=None, edges=[], waist=2.6, colours=skin("#a9633c", "#c98455", "#87402f"), ticks=T_(110, 110, 10, "#4a2012"), art=moustache("rust", 1.2, .10, .085),
       face=dict(x=.345, y=.440, w=.42, h=.150, iris=.108, cant=.05, peak=.1, ny=-.10, nw=.225, bg=.10, bt=.095, top=.80), skirt=dict(length=5.0, folds=10, style="greek", hem=.05))
person("aeneas", {**THIN, CAU + "young": 1., UNI + "young-averagemuscle-averageweight": .6, UNI + "young-maxmuscle-averageweight": .35, "head/head-oval": .7, "head/head-scale-vert-incr": .3, "nose/nose-greek-incr": .9, "nose/nose-scale-vert-incr": .3, "chin/chin-prominent-incr": .5, "chin/chin-width-incr": .6, "chin/chin-bones-incr": .6, "chin/chin-cleft-incr": .8, "head/head-rectangular": .4, "neck/neck-scale-horiz-incr": .5, **lr("cheek/*-cheek-bones-incr", .4), "torso/torso-vshape-incr": .7, "neck/neck-scale-vert-incr": .5},
       prop=dict(hand=1.24, foot=1.16, head=(1.10, 1.14, 1.10), legs=1.06, neck=.14), hair=None, edges=[], waist=2.75, colours=skin("#c98d62", "#e2ae84", "#9a5644"), ticks=T_(40, 50, 6),
       face=dict(x=.325, y=.450, w=.42, h=.160, iris=.112, cant=.06, peak=.0, ny=-.17, nw=.19, bg=.085, bt=.090, top=.80), skirt=dict(length=5.2, folds=9, style="prince", hem=.03))
person("caesar", {**THIN, CAU + "young": .55, CAU + "old": .45, UNI + "young-averagemuscle-minweight": .7, "head/head-triangular": .5, "head/head-invertedtriangular": .4, "forehead/forehead-scale-vert-incr": .7, "nose/nose-hump-incr": .6, "nose/nose-scale-vert-incr": .3, "nose/nose-width1-decr": .5, **lr("cheek/*-cheek-inner-decr", .9), "chin/chin-height-incr": .5, "neck/neck-scale-vert-incr": 1., "neck/neck-scale-horiz-decr": .5, **lr("ears/*-ear-wing-incr", .7)},
       prop=dict(hand=1.2, foot=1.1, head=(1.16, 1.24, 1.14), neck=.28), hair=None, edges=[], waist=2.7, colours=skin("#dba981", "#efc6a2", "#b5695a"), ticks=T_(20, 10, 8), wrinkles=2,
       face=dict(x=.310, y=.435, w=.35, h=.120, iris=.088, cant=.0, peak=-.1, ny=-.19, nw=.17, bg=.115, bt=.046, crease=1), skirt=dict(clear=1.2, folds=12, rows=24, hem=.02, style="toga"))

# ---------------------------------------------------------------- guards, soldiers, townspeople
def man(name, extra, col, face, prop, **k): person(name, {**THIN, CAU + "young": 1., **extra}, **dict(dict(colours=skin(*col), hair=None, edges=[], face=face, prop=prop, waist=2.6, ticks=T_(), skirt=dict(length=4.8, folds=8, style="trojan", hem=.04)), **k))
man("lanky", {UNI + "young-averagemuscle-minweight": 1., "head/head-rectangular": .8, "head/head-scale-vert-incr": .6, "nose/nose-scale-depth-incr": 1., "nose/nose-scale-vert-incr": .9, "nose/nose-point-down": .7, "chin/chin-prominent-decr": .6, "neck/neck-scale-vert-incr": 1.}, ("#b87a52", "#d59a70", "#93513d"), dict(x=.305, y=.47, w=.37, h=.150, iris=.098, bg=.12, bt=.052, ny=-.20, nw=.18, top=.76), dict(hand=1.36, foot=1.30, head=(1.06, 1.24, 1.14), legs=1.08, neck=.35))
man("walrus", {UNI + "young-averagemuscle-maxweight": .8, "head/head-square": .8, "chin/chin-width-incr": 1., "nose/nose-volume-incr": .7, "nose/nose-scale-horiz-incr": .8, **lr("cheek/*-cheek-volume-incr", .6), "neck/neck-scale-horiz-incr": .8}, ("#9c5c3a", "#bd7c52", "#7d3b2c"), dict(x=.33, y=.43, w=.33, h=.110, iris=.092, bg=.10, bt=.10, ny=-.10, nw=.25, top=.70), dict(hand=1.4, foot=1.3, head=(1.24, 1.06, 1.16), legs=.92, neck=-.15, torso=(1.12, 1.12)), art=moustache("greyhair", 1.7, .38, .13), wrinkles=1)
man("boy", {UNI + "young-minmuscle-averageweight": .6, CAU + "young": .6, CAU + "child": .4, "head/head-round": 1., "nose/nose-scale-vert-decr": .7, "nose/nose-point-up": .6, "chin/chin-height-decr": .6, **lr("cheek/*-cheek-volume-incr", .7), **lr("ears/*-ear-wing-incr", 1), **lr("ears/*-ear-scale-incr", .6)}, ("#d39c74", "#e9bb94", "#b0604f"), dict(x=.36, y=.42, w=.47, h=.185, iris=.128, bg=.125, bt=.045, ny=-.06, nw=.17, top=.74), dict(hand=1.24, foot=1.24, head=(1.32, 1.20, 1.26), legs=.94, neck=.10))
man("bald", {UNI + "young-maxmuscle-averageweight": .6, UNI + "young-averagemuscle-maxweight": .4, "head/head-diamond": .5, "head/head-round": .4, "nose/nose-width3-incr": .8, "nose/nose-compression-compress": .6, "chin/chin-bones-incr": .7, "mouth/mouth-scale-horiz-incr": .6}, ("#b26f48", "#cf9068", "#8d4838"), dict(x=.35, y=.45, w=.36, h=.125, iris=.095, bg=.09, bt=.085, ny=-.09, nw=.22), dict(hand=1.4, foot=1.3, head=(1.18, 1.14, 1.16), legs=.95, torso=(1.08, 1.06)), skirt=dict(length=4.6, folds=8, style="greek", hem=.05), wrinkles=1)
man("reed", {UNI + "young-minmuscle-minweight": 1., "head/head-invertedtriangular": .9, "nose/nose-point-up": .8, "nose/nose-scale-vert-incr": .5, "chin/chin-triangle": .7, "neck/neck-scale-vert-incr": .8, **lr("cheek/*-cheek-inner-decr", .8)}, ("#c98b5f", "#e2ab7e", "#a25a47"), dict(x=.34, y=.48, w=.44, h=.165, iris=.108, bg=.12, bt=.05, ny=-.15, nw=.165, top=.80), dict(hand=1.34, foot=1.28, head=(1.14, 1.16, 1.12), legs=1.0, neck=.30), skirt=dict(length=4.8, folds=8, style="greek", hem=.05))
def woman(name, extra, col, face, prop, **k): person(name, {"macrodetails/caucasian-female-young": 1., "mouth/mouth-lowerlip-height-decr": .2, **extra}, **dict(dict(style="woman", colours=skin(*col), hair=None, edges=[], face=face, prop=prop, waist=2.7, ticks=T_(16, 8, 3), skirt=dict(clear=1.4, folds=9, rows=22, style="lady", hem=.03)), **k))
woman("lady", {"macrodetails/universal-female-young-averagemuscle-averageweight": 1., "head/head-oval": .6, "nose/nose-greek-incr": .7, "nose/nose-scale-vert-incr": .3, **lr("cheek/*-cheek-bones-incr", .5)}, ("#cb8f66", "#e4b089", "#a8453f"), dict(x=.335, y=.455, w=.46, h=.165, iris=.122, cant=.08, bg=.12, bt=.048, ny=-.12, nw=.16, top=.84), dict(hand=1.16, foot=1.08, head=(1.16, 1.14, 1.14), neck=.25))
woman("aunty", {"macrodetails/caucasian-female-old": .5, "macrodetails/caucasian-female-young": .5, "macrodetails/universal-female-young-averagemuscle-maxweight": .9, "head/head-square": .5, "head/head-fat-incr": .6, "nose/nose-hump-incr": .7, "nose/nose-scale-vert-incr": .4, "chin/chin-width-incr": .5}, ("#b27850", "#cf9a70", "#93453c"), dict(x=.33, y=.45, w=.37, h=.130, iris=.104, cant=.0, bg=.115, bt=.066, ny=-.13, nw=.19, top=.80), dict(hand=1.24, foot=1.12, head=(1.20, 1.10, 1.16), legs=.9, neck=-.05))

# ---------------------------------------------------------------- what they wear
WAVE = ("azure", "wool", "azure")
look("laocoon", "laocoon", wrap="cloth", top=None, apron=panel(0, (), (("azure", .34), ("wool", .16), ("crimson", .16))), hairdo="wool",
     clothes=[tunic("cloth", .50, .60, ("azure", "wool", "crimson"), tick="#8a7a68"), shawl("crimson", 1, .62, .85, .40, "gold", tick="#4c0d14"), curls("wool", 1.0, -.75, .28, "#a79f92", 230), beard("wool", 1.05, .30, "#a79f92", fork=.16), headband(("azure", "wool", "azure"), .80, .24, off=.35)])
look("priam", "priam", wrap="crimson", top=None, apron=panel(.42, ("gold", "crimson_d", "gold"), (("gold", .30), ("crimson_d", .16), ("gold", .10))), hoops=[dict(at=(1.02, -.36, .03), r=.22, col="gold", fat=1.8)],
     clothes=[tunic("crimson", .62, .35, ("gold", "crimson_d", "gold"), tick="#4c0d14"), shawl("saffron", -1, .55, .75, .42, "gold", tick="#7a4414"), hair("hair", .35, -.60, .98, .16, "#5a4a50", 170), beard("hair", .62, .34, "#6b5a60", chop=.62, folds=210), headband(("gold", "crimson", "gold"), .84, .30, off=.36)])
look("odysseus", "odysseus", wrap="azure", top=None, apron=panel(0, (), (("wool", .20), ("azure_d", .22))),
     clothes=[tunic("azure", .32, .70, ("wool", "azure_d"), tick="#14244c"), curls("rust", .80, -.55, .10, "#5a2414", 110, cap=.80), beard("rust", .34, .30, "#5a2414", name="fleece", folds=130), helmet("tusk", "leather_d", .76, tusks=True, guard=False, off=.24), greaves()])
look("odysseus_bare", "odysseus", wrap="azure", top=None, apron=panel(0, (), (("wool", .20), ("azure_d", .22))),
     clothes=[tunic("azure", .32, .70, ("wool", "azure_d"), tick="#14244c"), curls("rust", .84, -.50, .24, "#5a2414", 170), beard("rust", .34, .30, "#5a2414", name="fleece", folds=130), greaves()])
look("aeneas", "aeneas", wrap="sea", top=None, apron=panel(0, (), (("gold", .22), ("sea_d", .22))),
     clothes=[tunic("sea", .30, .60, ("gold", "sea_d"), tick="#123c40"), hair("hair", .75, -.95, 1.0, .22, "#5a4a50", 120, part=.10), beard("hair", .06, .07, "#5a4a50", top=-.12, cheek=.03, folds=90), headband(("gold",), .84, .12, off=.36)])
look("caesar", "caesar", wrap="toga", top=None, apron=panel(0, (), (("plum", .30),)),
     clothes=[tunic("toga", .40, .50, ("plum",), tick="#9a8c78"), shawl("toga", 1, 1.05, .80, .46, "plum", tick="#9a8c78"), curls("greyhair", 1.02, -.35, .07, "#55525a", 210)])
TROJ = dict(top=None)
look("lanky", "lanky", wrap="clay2", apron=panel(0, (), (("linen", .20), ("crimson_d", .20))), clothes=[tunic("clay2", .34, .5, ("linen", "crimson_d")), corselet(), curls("hair", .80, -.45, .06, cap=.8), helmet(line=.76), greaves("leather"), sandals()], **TROJ)
look("walrus", "walrus", wrap="crimson", apron=panel(0, (), (("linen", .22), ("gold", .14))), clothes=[tunic("crimson", .34, .5, ("linen", "gold"), tick="#4c0d14"), corselet("leather", "leather_d"), helmet("bronze_l", "bronze", .74), greaves("linen"), sandals()], **TROJ)
look("boy", "boy", wrap="saffron", apron=panel(0, (), (("crimson", .20), ("linen", .16))), clothes=[tunic("saffron", .38, .5, ("crimson", "linen")), curls("rust", .78, -.40, .14, "#5a2414", cap=.82), helmet("bronze", "leather_d", .80, guard=False, off=.26), sandals()], **TROJ)
look("bald", "bald", wrap="azure_d", clothes=[tunic("azure_d", .30, .7, ("wool",), tick="#0f1c3a"), beard("hair", .16, .16, "#5a4a50", folds=90), greaves("leather")], **TROJ)
look("reed", "reed", wrap="linen_d", apron=panel(0, (), (("azure", .24),)), clothes=[tunic("linen_d", .34, .6, ("azure",), tick="#7a6a50"), curls("hair", .84, -.35, .14, cap=.82), helmet("bronze", "bronze_d", .80, guard=False, off=.24), greaves()], **TROJ)
look("reed_bare", "reed", wrap="linen_d", apron=panel(0, (), (("azure", .24),)), clothes=[tunic("linen_d", .34, .6, ("azure",), tick="#7a6a50"), curls("hair", .84, -.35, .26)], **TROJ)
look("townsman", "bald", wrap="moss", apron=panel(0, (), (("linen", .24),)), clothes=[tunic("moss", .45, .5, ("linen",), tick="#2f3518"), beard("greyhair", .45, .22, "#5f5c60")], **TROJ)
look("townsboy", "reed", wrap="saffron", apron=panel(0, (), (("crimson", .24),)), clothes=[tunic("saffron", .45, .5, ("crimson",)), curls("rust_l", .84, -.35, .26, "#6b2a14")], **TROJ)
look("lady", "lady", wrap="plum", top=None, apron=panel(.36, ("gold", "linen"), (("gold", .26), ("linen", .16))), hoops=[dict(at=(1.0, -.36, .03), r=.20, col="gold", fat=1.4)], clothes=[tunic("plum", .40, .55, ("gold",), tick="#2a1022"), hair("hair", .95, -1.10, .96, .24, "#5a4a50", 200), headband(("gold", "linen"), .86, .16, off=.42)])
look("aunty", "aunty", wrap="moss", top=None, apron=panel(0, (), (("saffron", .26), ("linen", .16))), hoops=[dict(at=(1.0, -.36, .03), r=.16, col="gold", fat=1.4)], clothes=[tunic("moss", .60, .45, ("saffron",), tick="#2f3518"), hair("linen", .55, -1.0, .90, .20, "#a08f70", 60, name="veil")])
