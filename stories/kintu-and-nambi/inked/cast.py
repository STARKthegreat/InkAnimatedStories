"""Who is in the story. Bodies, faces and dress. What has a source and what is a design choice is in ../README.md."""
from inkedkit import *
from inkedkit.draw import BELTS, prep, waist as waist_of
from inkedkit.people import lr, sstep

for k, v in dict(bark="#b4602f", bark_m="#9f4f25", bark_d="#743417", bark_l="#cf7f47", cloud="#f3ead6", cloud_d="#cdbb9c", sash="#f0e2c2", sash_d="#c4a878", sky="#4f8fb0", sky_d="#2c5f80", gild="#e0a63a", gild_d="#a06c22", shell="#f7efdf", night="#3a3f63", night_d="#23263f", night_l="#5a618c", ash="#c9cbdc", woolw="#f4efe4", woolw_d="#c3bab0", hair_g="#5a4852",
                 clayp="#b4552f", clayp_d="#74301f", clayp_l="#d98a55", gourdc="#d9a24a", gourdc_d="#93642a", millet="#c98a3a", millet_d="#8a5322", millet_l="#edc173", basket="#cfa157", basket_d="#7f5628", plant="#86a83c", plant_d="#4d6f2c", plant_l="#c6d468", mash="#efc457", mash_d="#c98f2c", meat="#8f4428", meat_d="#5a2618", leaf="#4f8a3f", leaf_d="#2c5a34", leaf_l="#8dbf52", fishc="#a9a49a", fishc_d="#66626a",
                 grassc="#6f9a40", grassc_d="#3c6a38", dewc="#cfeaf2", beey="#f0b52a", beek="#2a1c1e", wingc="#e6eef0", hornl="#e8dcc0", hornl_d="#8d7a66", stoolc="#7a4527", stoolc_d="#4c2a1c", thatch="#c79a52", thatch_d="#7d5a34", reed="#d8bd7c", reed_d="#9a7a42", bead="#2f55a8",
                 henc="#8f3f22", henc_d="#5a2417", hencl="#c9702f", hent="#23303a", comb="#d3302a", beak="#e8a23a", chick="#f2c84a", chick_d="#c9922c", granite="#8a7f86", granite_d="#5a525e", stock="#7a4527", stock_d="#4c2a1c", leather_d="#3d2019", madder="#a8302a", iron="#59606f", iron_d="#2d3140", iron_l="#8a93a3").items(): colour(k, v)
BELTS["bark_m"] = (.55, "bark_d", "stitch"); BELTS["bark_w"] = (1.15, ["sash_d", "sash", "sash", "sash_d"], "stitch"); BELTS["court"] = (.8, ["gild_d", "gild", "gild_d"], "beads"); BELTS["gown"] = (0, None, "stitch"); BELTS["dark"] = (.8, ["night_d", "night_l", "night_d"], "stitch")
MOUTH = {"mouth/mouth-lowerlip-height-decr": .6, "mouth/mouth-lowerlip-volume-decr": .45, "mouth/mouth-upperlip-volume-decr": .35}
F, M_ = "macrodetails/african-female-", "macrodetails/african-male-"; UF, UM = "macrodetails/universal-female-", "macrodetails/universal-male-"
def skin(h, l, lip): return dict(skin=h, skin_l=l, lip=lip, lipf=lip)
def T_(arms=90, legs=70, face=6, torso=20, col="#36150f"): return [("arms", arms, 20, .15, col), ("hands", 36, 60, .12, col), ("legs", legs, 70, .17, col), ("torso", torso, 75, .16, col), ("face", face, 80, .05, "#44190f"), ("hair", 120, 84, .08, "#5a4852")]
def _head(D, A): R = A[:, :3]; hc = D["hc"]; x, y, z = R.T; return R, ring_noise(R), (A[:, 3] + A[:, 4]) > .5, y - hc[1], z - hc[2], x
def cropped(top=1.04, col="hair", back=.90, ear=.86, extra=None):
    """Close-cut hair painted on the head."""
    def pt(D, A): R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); e = (np.abs(x) > ear) & (hy < .75) & (zz > -.24); id[hd & ~e & (hy > top - back * sstep(-zz, -.7, .2) + .02 * n - .7 * sstep(-zz, .3, .8))] = ID[col]; extra and extra(D, A, id, n, hd, hy, zz, x); return id
    return pt

# ---------------------------------------------------------------- cloth
def ribs(a, col, dark, pitch=.40, w=.24):
    """Barkcloth: beaten bark with fine ribs running across it, and a seam here and there."""
    u = a[:, 1] / pitch + .10 * np.sin(a[:, 0] * 1.7 + a[:, 2]) + .05 * np.sin(a[:, 0] * 7); return np.where(((u % 1) < w) & (np.sin(np.floor(u) * 5.1 + a[:, 0] * 2.2 + a[:, 2] * 1.3) > -.25), ID["bark_m"], ID[col])
def knotted(col, dark, side=1, slope=.72, low=.35, off=.24, painter=None, tick="#4a1f10"):
    """A long cloth knotted on one shoulder (side 1: the left) that covers the chest and leaves the other arm free."""
    n = nrm(np.array([slope, 1.])); keep = {}
    def d_(R, b): return (R[:, 0] * side + .35) * n[0] - (R[:, 1] - (b.head["neck01"][1] - .55)) * n[1]
    def sel(r): keep["b"] = r.b; return (r.head + r.neck < .45) & ((r.arm < .5) | ((r.x * side > 0) & (r.along("upperarm01", "lowerarm01") < .42))) & (d_(r.R, r.b) > .02 * r.noise) & (r.y > r.b.head["root"][1] + low)
    def pt(a): d = d_(a, keep["b"]); i = painter(a) if painter else ribs(a, col, dark); return np.where(d < .20, ID[dark], i)
    return grown(sel, col, off=off, paint=pt, edges=[dark], folds=70, tick=tick, drape=9, name="cloth")
def bodice(col, edge, drop=1.05, painter=None, tick="#4a1f10"):
    """A cloth wound round the chest under the arms, with a turned-over top edge."""
    keep = {}
    def sel(q): keep["b"] = q.b; y0 = q.b.head["neck01"][1]; return (q.head + q.neck < .4) & (q.arm < .42) & (q.y < y0 - drop + .03 * q.noise + .10 * np.abs(q.x)) & (q.y > waist_of(q.b.kind) - .12)
    def pt(a): t = keep["b"].head["neck01"][1] - drop - a[:, 1]; i = painter(a) if painter else ribs(a, col, edge); return np.where(t < .30, ID[edge], i)
    return grown(sel, col, off=.25, paint=pt, edges=[edge], folds=60, tick=tick, drape=9, name="cloth")
def hem(rows, body_=None):
    """Skirt painter: ribs all over and coloured rows at the hem. rows: (colour, height) from the bottom up."""
    def pt(th, y, ln):
        i = np.full(len(th), -1)
        if body_: u = y / .40 + .12 * np.sin(th * 3) + .05 * np.sin(th * 11); i[((u % 1) < .24) & (np.sin(np.floor(u) * 5.1 + th * 4) > -.2)] = ID[body_]
        lo = .10
        for c, h in rows: i[(ln - y > lo) & (ln - y < lo + h)] = ID[c]; lo += h
        return i
    return dict(paint=pt, edges=list(dict.fromkeys([c for c, _ in rows])))
def robe(col, dark, off=.36, sleeve=.42, trim=None, tick="#8d7a62", low=.3):
    """A wide robe over both shoulders with loose sleeves and a coloured band down the front."""
    keep = {}
    def sel(r): keep["b"] = r.b; h = r.b.head; return (r.head + r.neck < .45) & (r.y > h["root"][1] + low) & (r.y < h["neck01"][1] + .20 - .55 * np.clip(1 - np.abs(r.x) / .8, 0, 1) * (r.z > h["neck01"][2])) & ((r.arm < .5) | (r.along("upperarm01", "wrist") < sleeve + .01 * r.noise))
    def pt(a):
        h = keep["b"].head; id = np.full(len(a), ID[col]); x, y, z = a.T
        for S in "LR": A, B = h["upperarm01." + S], h["wrist." + S]; t = seg_t(a, A, B); m = (a[:, 0] * (1 if S == "L" else -1) > abs(A[0]) - .1) & (t > sleeve - .09); id[m] = ID[trim[1]]; id[m & (t > sleeve - .05)] = ID[trim[0]]
        return id
    return grown(sel, col, off=lambda r: off + .55 * np.clip(r.along("upperarm01", "wrist") / sleeve, 0, 1) * (r.arm > .5), paint=pt, edges=list(trim) + [dark], folds=90, tick=tick, drape=10, name="cloth")
def collar(rows, r=1.75, inner=.78, off=.32):
    keep = {}
    def d_(b, x, y, z): c = b.head["neck01"]; return np.sqrt((x / 1.04) ** 2 + (z - c[2] - .12) ** 2 + (1.15 * np.minimum(0, y - c[1] - .10)) ** 2)
    def sel(q): keep["b"] = q.b; y0 = q.b.head["neck01"][1]; d = d_(q.b, q.x, q.y, q.z); return (q.head < .3) & (d > inner - .10) & (d < r) & (q.y > y0 - 1.9) & (q.y < y0 + .45)
    def pt(a): u = np.clip((d_(keep["b"], *a.T) - inner) / (r - inner), 0, .999); return np.array([ID[c] for c in rows])[(u * len(rows)).astype(int)]
    return grown(sel, rows[-1], off=off, paint=pt, edges=tuple(dict.fromkeys(rows)), folds=0, drape=6, name="collar")
def headband(cols, at=.86, h=.22, tilt=.16, off=.10):
    keep = {}; s = lambda y, z: y - tilt * z
    def sel(r): keep["c"] = prep(r.b.kind)["hc"]; return (r.head > .5) & (np.abs(s(r.hy, r.hz) - at) < h / 2 + .02) & ~((np.abs(r.x) > .9) & (r.hy < .4))
    def pt(a): q = a - keep["c"]; u = np.clip((s(q[:, 1], q[:, 2]) - at) / h + .5, 0, .999); i = np.array([ID[c] for c in cols])[(u * len(cols)).astype(int)]; return i
    return grown(sel, cols[0], off=off, paint=pt, edges=list(dict.fromkeys(cols)), folds=0, drape=5, smooth=True, name="band")

# ---------------------------------------------------------------- hair and beards that grow out of the head
def cloudhair(col="hair", line=.92, low=-.10, puff=.62, top=1.2, tick="#6a4c50", folds=230, back=.5):
    """A round, springy crown of hair, fullest above and behind."""
    def area(r): x, y, z = np.abs(r.x), r.hy, r.hz; ear = (x > .80) & (y < .60) & (y > -.45) & (z > -.34); front = np.where(z > .1, line - .20 * np.clip((x - .5) / .4, 0, 1), np.where(z > -.25, .60, low)); return (r.head > .5) & (y > front + .02 * r.noise) & ~ear
    def amount(r): u = np.clip((r.hy - low) / (top - low), 0, 1); f = np.clip((line + .25 - r.hy) / .4, 0, 1) * np.clip((r.hz - .1) / .4, 0, 1); return .08 + puff * (.35 + .65 * u) * (1 - .75 * f) + .035 * r.noise
    return grown(area, col, off=amount, smooth=True, folds=folds, tick=tick, drape=2, name="fleece", pull=lambda r: np.stack([0 * r.x, .10 * np.clip(r.hy, 0, 1), -back * np.clip(-r.hz + .1, 0, 1) * .6], 1))
def beard(col, length=.5, width=.30, tick="#a79f92", top=.02, folds=170, cheek=.10, name="fleece", neat=0.):
    """From in front of the ears, under the lips, down the chin. length: how far it hangs below the chin."""
    def face(r): D = prep(r.b.kind); return D, np.abs(r.x), r.hy, r.hz, D["dep"]
    def area(r): D, x, y, z, dep = face(r); my, mw, lw = D["mouth"], D["mouthw"], D["lipw"]; u = np.clip((z - .05) / .75, 0, 1); line = top + .30 - (top + .30 - (my + .10 - neat)) * u * u * (3 - 2 * u); lip = (x < mw + .04) & (y > my - lw - .015); return (r.head > .5) & (y < line + .012 * r.noise) & (z > -.10 + .25 * np.clip((y - .1) / .5, 0, 1)) & ~lip & (dep < .5) & (y > -1.35)
    def amount(r): D, x, y, z, dep = face(r); return cheek + width * np.clip((D["mouth"] + .05 - y) / .45, 0, 1) * np.clip(z / .4 + .2, 0, 1)
    def down(r): D, x, y, z, dep = face(r); q = np.clip((D["mouth"] - D["lipw"] - y) / .40, 0, 1) * np.clip((z + .05) / .55, 0, 1); return np.stack([0 * x, -length * q ** 1.2 * (1 - .75 * np.clip((x - .10) / .62, 0, 1) ** 1.4), .10 * length * q], 1)
    return grown(area, col, off=amount, pull=down, bone="head", folds=folds, tick=tick, tl=.30, drape=2, name=name)

# ---------------------------------------------------------------- Kintu: the first man. Broad, open face, short beard, one cloth
def chin_beard(D, A, id, n, hd, hy, zz, x): u = np.clip(zz / .75, 0, 1); j = .02 * np.sin(x * 27 + zz * 15); ax = np.abs(x); id[hd & (hy < np.where(ax < .25, -.60 + j, .02 - .62 * u ** 1.5 + j)) & (zz > .22) & (hy > -1.05 - .1 * zz)] = ID["hair"]
def o_beard(R, hc): x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; u = np.clip(z / .75, 0, 1); j = .02 * np.sin(R[:, 0] * 27 + z * 15); return (y < np.where(x < .25, -.60 + j, .02 - .62 * u ** 1.5 + j)) & (z > .22) & (y > -1.05 - .1 * z)
person("kintu", {**MOUTH, M_ + "young": 1, UM + "young-averagemuscle-averageweight": .8, UM + "young-maxmuscle-averageweight": .2, "head/head-round": .35, "head/head-square": .35, "chin/chin-width-incr": .4, "nose/nose-scale-horiz-incr": .65, "nose/nose-volume-incr": .3, "mouth/mouth-scale-horiz-incr": .5, **lr("ears/*-ear-wing-incr", .35), "torso/torso-vshape-incr": .5, **lr("arms/*-lowerarm-muscle-incr", .4)},
       size=1.06, prop=dict(hand=1.32, foot=1.24, head=(1.20, 1.14, 1.16), neck=.02, legs=.98), paint=cropped(1.02, extra=chin_beard), beard=o_beard, edges=["hair"], waist=2.5, face=dict(x=.350, y=.455, w=.44, h=.160, iris=.114, cant=.02, peak=.05, bg=.112, bt=.076, ny=-.13, nw=.225), colours=skin("#74402a", "#a5694a", "#7c3a30"), ticks=T_(), lines=both([(.12, 4.95), (.5, 4.78), (1.1, 4.92)], .7), skirt=dict(clear=3.1, folds=8, rows=22, hem=.06, style="bark_m"))
look("kintu", "kintu", wrap="bark", top=None, apron=hem([("bark_d", .22)], "bark_m"), clothes=[knotted("bark", "bark_d", 1)])

# ---------------------------------------------------------------- Nambi: daughter of the sky. Tall, a cloud of hair, a cream sash and shell headband over brown barkcloth
def nambi_marks(pen):
    x, y, w = pen.F["x"], pen.F["y"], pen.F["w"]
    for s in (-1, 1): [pen.dot(((x + .10 * w + .085 * (i - 1)) * s, y - .245 - .028 * abs(i - 1)), .017, "shell") if hasattr(pen, "dot") else pen.fill([((x + .10 * w + .085 * (i - 1) + a) * s, y - .245 - .028 * abs(i - 1) + b) for a, b in ((-.018, 0), (0, .018), (.018, 0), (0, -.018))], "shell") for i in range(3)]
person("nambi", {**MOUTH, "mouth/mouth-lowerlip-volume-decr": .15, "mouth/mouth-scale-horiz-incr": .25, F + "young": 1, UF + "young-averagemuscle-averageweight": .75, UF + "young-averagemuscle-minweight": .25, "head/head-oval": .55, "head/head-diamond": .25, **lr("cheek/*-cheek-bones-incr", .7), "nose/nose-scale-horiz-incr": .35, "chin/chin-triangle": .25, "neck/neck-scale-vert-incr": .6, "hip/hip-scale-horiz-incr": .4},
       size=1.03, prop=dict(hand=1.20, foot=1.10, head=(1.16, 1.14, 1.15), neck=.34, legs=1.03), style="woman", paint=cropped(1.0, back=.95), edges=["hair"], art=nambi_marks, waist=2.80, top="halter", face=dict(x=.338, y=.475, w=.47, h=.166, iris=.120, cant=.085, peak=.12, bg=.125, bt=.050, ny=.0, nw=.185), colours=skin("#643423", "#96573b", "#8e3a37"), ticks=T_(40, 30, 5, 12), skirt=dict(clear=.95, folds=9, rows=30, nth=192, hem=.05, style="bark_w"))
SHELLBAND = ["sash_d", "shell", "shell", "sash_d"]
look("nambi", "nambi", wrap="bark", top=None, hoops=[dict(at=(1.0, -.34, .02), r=.20, col="shell", fat=1.3)], apron=hem([("bark_d", .30), ("sash", .20), ("bark_d", .12)], "bark_m"), clothes=[bodice("bark", "bark_d"), collar(["shell", "bark_d", "shell"], 1.22), cloudhair(), headband(SHELLBAND, .84)])

# ---------------------------------------------------------------- Ggulu, king of the sky: huge, white-bearded, robed in cream and sky blue
person("ggulu", {**MOUTH, M_ + "old": .75, M_ + "young": .25, UM + "old-averagemuscle-maxweight": .55, UM + "old-averagemuscle-averageweight": .4, "head/head-square": .5, "head/head-fat-incr": .3, "chin/chin-width-incr": .5, "nose/nose-scale-horiz-incr": .9, "nose/nose-volume-incr": .6, "forehead/forehead-scale-vert-incr": .3, **lr("cheek/*-cheek-bones-incr", .6), **lr("ears/*-ear-scale-incr", .6)},
       size=1.12, prop=dict(hand=1.46, foot=1.30, head=(1.20, 1.18, 1.18), legs=1.0, neck=-.05, torso=(1.16, 1.16)), style="old", wrinkles=3, paint=cropped(1.10, "woolw", 1.0), edges=["woolw"], waist=5.4, face=dict(x=.345, y=.470, w=.40, h=.130, iris=.100, cant=-.02, peak=-.1, bg=.10, bt=.135, ny=-.17, nw=.250, top=.72), colours=skin("#54291c", "#87503a", "#6a2f29"), ticks=T_(120, 40, 26, 30, "#2c100d"), skirt=dict(clear=.7, folds=11, rows=40, nth=192, hem=.03, style="gown", flare=.10))
look("ggulu", "ggulu", wrap="cloud", top=None, tufts=True, apron=hem([("gild_d", .10), ("sky", .46), ("gild", .16)]), clothes=[robe("cloud", "cloud_d", trim=("sky", "gild"), sleeve=.60, low=2.6), collar(["sky", "gild", "cloud", "cloud", "cloud", "cloud", "cloud", "cloud", "gild", "sky"], 2.9, off=.62), cloudhair("woolw", puff=.55, tick="#a79f92", back=.4), beard("woolw", 1.45, .46, "#a79f92"), headband(["gild_d", "gild", "sky", "gild", "gild_d"], .84, .34)])

# ---------------------------------------------------------------- Walumbe: Death. Nambi's brother: her eyes and headband, no colour, too tall
def ash_marks(pen):
    x, y, w = pen.F["x"], pen.F["y"], pen.F["w"]
    for s in (-1, 1): pen.line([((x + .05 * w) * s, y - .16), ((x + .03 * w) * s, y - .34), ((x - .04 * w) * s, y - .56)], 1.1, col=bgr("#aab0cc"), t=9)
person("walumbe", {**MOUTH, "mouth/mouth-scale-horiz-incr": .35, "mouth/mouth-upperlip-volume-decr": .7, "mouth/mouth-lowerlip-volume-decr": .7, M_ + "young": 1, UM + "young-averagemuscle-minweight": .9, "head/head-oval": .5, "head/head-diamond": .4, "head/head-scale-vert-incr": .4, **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", .9), "nose/nose-scale-horiz-incr": .3, "nose/nose-scale-vert-incr": .3, "chin/chin-height-incr": .3, "neck/neck-scale-vert-incr": 1.},
       size=.98, prop=dict(hand=1.46, foot=1.2, head=(1.08, 1.24, 1.12), neck=.55, legs=1.14, torso=(.98, .92)), paint=cropped(1.10, "night_d"), edges=["night_d"], art=ash_marks, waist=5.5, face=dict(x=.338, y=.475, w=.47, h=.150, iris=.085, cant=.085, peak=.12, bg=.110, bt=.050, ny=-.13, nw=.180), colours=dict(skin="#4d5172", skin_l="#7f86ac", lip="#444766", lipf="#444766", iris="#c8d4f2"), ticks=[("arms", 70, 20, .15, "#1c1d33"), ("hands", 40, 60, .12, "#1c1d33"), ("face", 5, 80, .05, "#1c1d33")], skirt=dict(clear=.15, folds=12, rows=40, nth=192, hem=.12, style="gown"))
look("walumbe", "walumbe", wrap="night_d", top=None, apron=hem([("night", .5), ("night_l", .10)]), clothes=[robe("night_d", "night_d", trim=("night", "night_l"), sleeve=.80, off=.40, tick="#5a618c", low=2.6), collar(["night_l", "night_d", "night_d", "night_d", "night_d", "night_d", "night_d", "night"], 2.7, off=.60), cloudhair("night_d", puff=.42, tick="#5a618c"), headband(["night_l", "ash", "ash", "night_l"], .84)])

# ---------------------------------------------------------------- two from the sky court
person("usher", {**MOUTH, M_ + "young": 1, UM + "young-averagemuscle-minweight": .8, "head/head-rectangular": .5, "chin/chin-height-incr": .3, "nose/nose-scale-vert-incr": .4}, prop=dict(hand=1.28, foot=1.2, head=(1.14, 1.18, 1.14), neck=.12), paint=cropped(1.02), edges=["hair"], waist=2.6, face=dict(x=.335, y=.465, w=.40, h=.138, iris=.102, bg=.11, bt=.062, ny=-.15, nw=.20), colours=skin("#83472e", "#b2704e", "#7f3c31"), ticks=T_(60, 40), skirt=dict(clear=1.4, folds=9, rows=26, hem=.04, style="court"))
look("usher", "usher", wrap="cloud", top=None, apron=hem([("sky", .3)]), clothes=[knotted("cloud", "cloud_d", -1, painter=lambda a: np.full(len(a), ID["cloud"]), tick="#a08c70"), headband(["gild", "sky", "gild"], .84, .2)])
person("maid", {**MOUTH, F + "young": 1, UF + "young-averagemuscle-averageweight": 1, "head/head-round": .6, "nose/nose-scale-horiz-incr": .5, "chin/chin-width-incr": .3}, style="woman", prop=dict(hand=1.2, foot=1.1, head=(1.18, 1.13, 1.16), neck=.28), paint=cropped(1.04, back=.95), edges=["hair"], waist=2.75, top="halter", face=dict(x=.345, y=.47, w=.43, h=.150, iris=.112, cant=.03, bg=.12, bt=.050, ny=.0, nw=.20), colours=skin("#8a4c31", "#ba7750", "#93443a"), ticks=T_(30, 20, 5, 10), skirt=dict(clear=1.1, folds=9, rows=28, nth=192, hem=.05, style="court"))
look("maid", "maid", wrap="cloud", top=None, apron=hem([("sky", .3)]), clothes=[bodice("cloud", "sky", painter=lambda a: np.full(len(a), ID["cloud"]), tick="#a08c70"), headband(["gild", "sky", "gild"], .84, .2)])
