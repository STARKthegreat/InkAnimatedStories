"""Who is in the story. Bodies, faces and dress. What has a source and what is a design choice is in ../README.md."""
from inkedkit import *
from inkedkit.draw import BELTS, prep, waist as waist_of
from inkedkit.people import lr, sstep

for k, v in dict(ivory="#f1e6cd", ivory_d="#c6ae88", indigo="#28477a", indigo_d="#162a52", indigo_l="#5b86bd", rust="#b9502a", rust_d="#7a2e1c", saffron="#e3a13a", saffron_d="#a0641f", plum="#7a3150", plum_d="#4a1a34", plum_l="#c9829a", teal="#2f7f78", teal_d="#195150", teal_l="#86c2b0", leaf_g="#6f8f3f", leaf_gd="#43602c", velvet="#a3202c", velvet_d="#64101e", gild="#e6ab3c", gild_d="#a06c22", rose="#d9677a", rose_d="#97394f", blue="#4774a6", blue_d="#274a78", brownc="#8a5a3a", brownc_d="#573420", sash="#f1e6cd", sash_d="#c6ae88", shell="#f7efdf", woolw="#f4efe4", woolw_d="#c3bab0", greyh="#a9a19c",
                 coral="#e9dcc2", coral_d="#a8946f", door="#7a4527", door_d="#4a281a", door_l="#a86a3c", bowc="#7a3f20", bowc_d="#46200f", bowc_l="#b4703a", string="#f3e7cd", shaftc="#d9b070", iron="#59606f", iron_d="#2d3140", iron_l="#9aa4b4", copper="#d9763a", copper_d="#93431f", copper_l="#ffc58c", rope="#c9a468", rope_d="#8a6638", bread="#c98a45", bread_d="#8a5322", bread_l="#ecc27c", dough="#f0dcb0", dough_d="#cbb07c", clayp="#b4552f", clayp_d="#74301f", clayp_l="#d98a55", mat="#d8b36a", mat_d="#9a7436", mat_r="#a8432c", horn="#e8dcc0", horn_d="#a58a62", drumskin="#ecd9b0", stock="#7a4527", stock_d="#4c2a1c", madder="#a8302a", grassc="#7f9a48", grassc_d="#4b6a38", basket="#cfa157", basket_d="#7f5628", water="#5fa6b0", glow="#ffd27a", birdk="#2a2630", birdk_l="#5a5566", birdw="#e9e4da", beak="#3a3038").items(): colour(k, v)
BELTS["plain"] = (.55, "ivory_d", "stitch"); BELTS["sash"] = (.95, ["rust_d", "rust", "rust", "rust_d"], "stitch"); BELTS["gold"] = (.9, ["gild_d", "gild", "gild_d"], "beads"); BELTS["gown"] = (0, None, "stitch"); BELTS["blue"] = (.7, ["blue_d", "ivory", "blue_d"], "stitch")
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
def ribs(a, col, dark): """Plain woven cotton or silk."""; return np.full(len(a), ID[col])
def stripes(col, line, pitch=1.5, w=.10, slope=.6):
    """Woven stripes that run with the drape of the cloth."""
    def pt(a): u = (a[:, 1] * .9 + slope * a[:, 0]) / pitch; return np.where(np.abs((u % 1) - .5) < w / 2, ID[line], ID[col])
    return pt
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

def headwrap(col, edge, line=.62, puff=.34, knot=True, painter=None):
    """A cloth wound over the hair, fuller at the back."""
    keep = {}; s = lambda y, z: y + .42 * np.clip(-z, 0, 1.2) - .30 * np.clip(z, 0, 1)
    def area(r): keep["c"] = prep(r.b.kind)["hc"]; x = np.abs(r.x); ear = (x > .84) & (r.hy < .50) & (r.hy > -.5) & (r.hz > -.30); return (r.head > .5) & (s(r.hy, r.hz) > line - .55 * np.clip(-r.hz, 0, .8)) & ~ear
    def amount(r): return .10 + puff * np.clip((r.hy - .5) / .8, 0, 1) * (.55 + .45 * np.clip(.4 - r.hz, 0, 1)) + .03 * r.noise
    def pt(a): q = a - keep["c"]; h = s(q[:, 1], q[:, 2]); i = painter(a) if painter else np.full(len(a), ID[col]); w = (h * 2.1 + .55 * q[:, 0] + .2 * np.sin(q[:, 0] * 3)); return np.where((np.abs((w % 1) - .5) > .465) | (h < line + .07), ID[edge], i)
    return grown(area, col, off=amount, paint=pt, edges=[edge], smooth=True, folds=40, tick="#3a2030", drape=4, name="cloth")
def kofia(col="ivory", mark="gild_d"):
    """A round embroidered cap."""
    keep = {}
    def area(r): keep["c"] = prep(r.b.kind)["hc"]; return (r.head > .5) & (r.hy > .93 - .12 * r.hz)
    def pt(a): q = a - keep["c"]; h = q[:, 1] + .12 * q[:, 2]; th = np.arctan2(q[:, 0], q[:, 2]); return np.where((np.abs(h - 1.02) < .028) | ((np.abs(h - 1.17) < .055) & (np.abs(((th * 4.5) % 1) - .5) < .22)), ID[mark], ID[col])
    return grown(area, col, off=lambda r: .10 + .20 * np.clip((r.hy - .95) / .25, 0, 1) - .10 * np.clip((r.hy - 1.35) / .2, 0, 1), paint=pt, edges=[mark], smooth=True, folds=0, drape=4, name="cloth")
def shawl(col, edge, side=1, painter=None):
    """The second cloth: over one shoulder and across the chest."""
    n = np.array([.74, .67])
    def sel(q): h = q.b.head; t = h["neck01"][1] - .55; return (q.head + q.neck < .45) & ((q.arm < .5) | (q.x * side > 0) & (q.along("upperarm01", "lowerarm01") < .40)) & ((q.y - t) * n[1] < (q.x * side + .55) * n[0] + .02 * q.noise) & (q.y > waist_of(q.b.kind) - .14)
    return grown(sel, col, off=.24, folds=60, paint=(lambda a: painter(a)) if painter else None, edges=[edge], tick="#241c30", drape=9, name="cloth")

def point(col="hair", length=.85, tick="#5a4852"):
    """A narrow beard that comes to a point below the chin."""
    def area(r): D = prep(r.b.kind); my = D["mouth"] - D["lipw"]; return (r.head > .5) & (np.abs(r.x) < .36 + .02 * r.noise) & (r.hy < my - .10) & (r.hz > .30) & (r.hy > -1.25)
    def down_(r): q = np.clip(1 - np.abs(r.x) / .36, 0, 1) ** .8 * np.clip((-.55 - r.hy) / .30, 0, 1); return np.stack([-.45 * r.x * np.clip((-.6 - r.hy) / .3, 0, 1), -length * q, .22 * q], 1)
    return grown(area, col, off=.10, pull=down_, folds=110, tick=tick, tl=.30, drape=2, name="fleece")

# ---------------------------------------------------------------- Fumo Liyongo: a head taller than anyone, a poet's calm face, full beard, indigo over ivory
FATHER = {**MOUTH, "mouth/mouth-scale-horiz-incr": .35, "head/head-oval": .35, "head/head-rectangular": .45, "nose/nose-scale-horiz-incr": .45, "nose/nose-scale-vert-incr": .25, "nose/nose-hump-incr": .25, **lr("cheek/*-cheek-bones-incr", .7), "chin/chin-width-incr": .3, "chin/chin-height-incr": .25}
def beardline(hang=-.86, lo=-1.25):
    def o(R, hc): x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; u = np.clip(z / .75, 0, 1); j = .02 * np.sin(R[:, 0] * 27 + z * 15); return (y < np.where(x < .27, -.62 + j, .22 - .78 * u ** 1.6 + j)) & (z > .02) & (y > lo - .1 * z)
    return o
def moustache(col="hair", w=2.6):
    def art(pen):
        m, mw = pen.mouth, pen.mouthw
        for s in (-1, 1): pen.fill([(.03 * s, m + .150), (.18 * s, m + .165), ((mw + .02) * s, m + .06), ((mw + .10) * s, m - .10), ((mw + .02) * s, m - .02), (.16 * s, m + .085), (.03 * s, m + .095)], col)
    return art
person("liyongo", {**FATHER, M_ + "young": .75, M_ + "old": .25, UM + "young-maxmuscle-averageweight": .85, "torso/torso-vshape-incr": 1., "neck/neck-scale-horiz-incr": .5, **lr("arms/*-lowerarm-muscle-incr", .7), **lr("arms/*-upperarm-muscle-incr", .5)},
       size=1.0, prop=dict(hand=1.30, foot=1.22, head=(1.18, 1.19, 1.17), neck=.20, legs=1.24, torso=(1.16, 1.12)), paint=cropped(1.02, back=.95), beard=beardline(), edges=["hair"], art=moustache(), waist=5.35, face=dict(x=.338, y=.470, w=.41, h=.138, iris=.102, cant=.045, peak=.08, bg=.100, bt=.090, ny=-.15, nw=.215), colours=skin("#5b2f20", "#8d5237", "#6f322a"), ticks=T_(110, 80, 6, 50, "#28100c"), lines=both([(.12, 7.95), (.5, 7.78), (1.1, 7.92)], .8) + [("z", 1, [(-.11, 5.62), (0, 5.54), (.11, 5.62)], 1.3, "torso"), ("z", 1, [(-.07, 5.80), (0, 5.84), (.07, 5.80)], .8, "torso")], skirt=dict(clear=.9, folds=9, rows=30, nth=192, hem=.05, style="sash"))
look("liyongo", "liyongo", wrap="ivory", top=None, apron=hem([("indigo", .30), ("rust", .16), ("indigo", .12)]), clothes=[shawl("indigo", "indigo_l", 1, stripes("indigo", "indigo_l", 2.1, .07)), cloudhair(puff=.26, line=.96, top=1.3), beard("hair", .22, .16, "#5a4852", top=-.10, cheek=.05)])
def tucked(col, dark, trim, leg=.47):
    """The lower cloth pulled up between the legs and tucked in at the waist, for running, kneeling and fighting."""
    keep = {}
    def sel(r): keep["b"] = r.b; return (r.arm < .3) & (r.y < waist_of(r.b.kind) + .05) & ((r.leg < .5) | (r.along("upperleg01", "foot") < leg + .012 * r.noise))
    def pt(a):
        h = keep["b"].head; w = waist_of(keep["b"].kind); id = np.full(len(a), ID[col])
        for S in "LR": t = seg_t(a, h["upperleg01." + S], h["foot." + S]); m = (a[:, 0] * (1 if S == "L" else -1) > 0) & (t > leg - .055); id[m] = ID[trim[0]]; id[m & (t > leg - .035) & (t < leg - .02)] = ID[trim[1]]
        id[a[:, 1] > w - .62] = ID["rust"]; id[(np.abs(a[:, 1] - w + .16) < .05) | (np.abs(a[:, 1] - w + .46) < .05)] = ID["rust_d"]; return id
    return grown(sel, col, off=lambda r: .16 + .30 * np.clip(r.along("upperleg01", "foot") / leg, 0, 1) * (r.leg > .5), paint=pt, edges=[*trim, "rust", "rust_d"], folds=80, tick="#8d7a62", drape=12, name="cloth")
UPPER = [shawl("indigo", "indigo_l", 1, stripes("indigo", "indigo_l", 2.1, .07)), cloudhair(puff=.26, line=.96, top=1.3), beard("hair", .22, .16, "#5a4852", top=-.10, cheek=.05)]
look("archer", "liyongo", wrap="ivory", skirt=False, top=None, clothes=[tucked("ivory", "ivory_d", ("indigo", "rust"))] + UPPER)
look("seated", "liyongo", wrap="ivory", top=None, skirt=dict(clear=3.3), apron=hem([("indigo", .30), ("rust", .16), ("indigo", .12)]), clothes=UPPER)
look("prisoner", "liyongo", wrap="ivory", top=None, apron=hem([("indigo", .30), ("rust", .16), ("indigo", .12)]), clothes=[cloudhair(puff=.26, line=.96, top=1.3), beard("hair", .22, .16, "#5a4852", top=-.10, cheek=.05)])

# ---------------------------------------------------------------- his son: the same face, twenty years younger, in saffron
person("son", {**FATHER, M_ + "young": .85, M_ + "child": .15, UM + "young-averagemuscle-averageweight": .7, UM + "young-averagemuscle-minweight": .3, "neck/neck-scale-vert-incr": .4, "torso/torso-vshape-incr": .3},
       size=1.0, prop=dict(hand=1.26, foot=1.18, head=(1.18, 1.17, 1.15), neck=.12, legs=.98), paint=cropped(1.02), edges=["hair"], waist=2.5, face=dict(x=.340, y=.468, w=.44, h=.160, iris=.114, cant=.045, peak=.08, bg=.115, bt=.068, ny=-.14, nw=.205), colours=skin("#6a3825", "#9c5e40", "#7a362d"), ticks=T_(60, 50, 4, 24), lines=both([(.12, 4.95), (.5, 4.78), (1.1, 4.92)], .6), skirt=dict(clear=1.5, folds=8, rows=26, nth=160, hem=.05, style="plain"))
look("son", "son", wrap="ivory", top=None, apron=hem([("saffron", .34), ("saffron_d", .12)]), clothes=[shawl("saffron", "saffron_d", -1, stripes("saffron", "saffron_d", 1.9, .07))])
look("sonseat", "son", wrap="ivory", skirt=False, top=None, clothes=[tucked("ivory", "ivory_d", ("saffron", "saffron_d")), shawl("saffron", "saffron_d", -1, stripes("saffron", "saffron_d", 1.9, .07))])

# ---------------------------------------------------------------- his mother: small, straight-backed, plum cloth and a wound headcloth
def age_lines(k=1.):
    def art(pen):
        F_ = pen.F; x, y, w = F_["x"], F_["y"], F_["w"]
        for s in (-1, 1): pen.line([((x - .34 * w) * s, y - .150), ((x + .04 * w) * s, y - .200), ((x + .46 * w) * s, y - .140)], .7 * k, t=8); pen.line([((x + .66 * w) * s, y + .02), ((x + .92 * w) * s, y + .070)], .55 * k, t=6); pen.line([((pen.mouthw + .08) * s, pen.mouth + .22), ((pen.mouthw + .16) * s, pen.mouth + .04), ((pen.mouthw + .12) * s, pen.mouth - .12)], .8 * k, t=8)
    return art
person("mother", {**MOUTH, "mouth/mouth-scale-horiz-incr": .3, F + "old": .7, F + "young": .3, UF + "young-averagemuscle-averageweight": .9, "head/head-oval": .5, "head/head-round": .3, "head/head-age-incr": .25, **lr("cheek/*-cheek-bones-incr", .9), **lr("cheek/*-cheek-inner-decr", .4), "nose/nose-scale-horiz-incr": .5, "nose/nose-hump-incr": .2, "chin/chin-prominent-incr": .3, "hip/hip-scale-horiz-incr": .3},
       size=1.02, prop=dict(hand=1.24, foot=1.12, head=(1.18, 1.16, 1.15), neck=.12, legs=.90), style="woman", paint=cropped(1.08, "greyh", back=.95), edges=["greyh"], art=age_lines(), wrinkles=2, waist=2.75, top="halter", face=dict(x=.342, y=.440, w=.43, h=.140, iris=.110, cant=.02, peak=.0, bg=.105, bt=.052, ny=-.04, nw=.200, top=.62), colours=skin("#6b3a27", "#9d6043", "#83392f"), ticks=T_(80, 30, 16, 20, "#28100c"), skirt=dict(clear=.8, folds=9, rows=30, nth=192, hem=.05, style="plum_b"))
BELTS["plum_b"] = (.9, ["plum_d", "ivory", "plum_d"], "stitch")
look("mother", "mother", wrap="plum", top=None, hoops=[dict(at=(1.0, -.34, .02), r=.20, col="gild", fat=1.3)], apron=hem([("ivory", .22), ("plum_d", .24), ("ivory", .12)]), clothes=[bodice("plum", "ivory", painter=stripes("plum", "plum_l", 1.6, .06, .2)), headwrap("plum", "plum_d", .62)])

# ---------------------------------------------------------------- the Sultan of Pate: lean, watchful, pointed beard; white robe, red velvet over it, silk turban
def goatee(D, A, id, n, hd, hy, zz, x): j = .02 * np.sin(x * 27 + zz * 15); ax = np.abs(x); id[hd & (hy < -.76 + j) & (zz > .30) & (hy > -1.1 - .1 * zz) & (ax < .36 + .5 * j)] = ID["hair"]
person("sultan", {**MOUTH, "mouth/mouth-lowerlip-volume-decr": .6, M_ + "young": .45, M_ + "old": .55, UM + "young-averagemuscle-minweight": .7, "head/head-triangular": .35, "head/head-diamond": .5, "head/head-scale-vert-incr": .2, **lr("cheek/*-cheek-bones-incr", 1.), **lr("cheek/*-cheek-inner-decr", .7), "nose/nose-scale-vert-incr": .45, "nose/nose-hump-incr": .5, "nose/nose-scale-horiz-incr": .15, "chin/chin-triangle": .5, "chin/chin-prominent-incr": .4},
       size=1.0, prop=dict(hand=1.30, foot=1.18, head=(1.12, 1.18, 1.14), neck=.18, legs=.99), style="old", wrinkles=2, paint=cropped(1.02, extra=goatee), edges=["hair"], art=moustache("hair"), waist=5.4, face=dict(x=.330, y=.470, w=.42, h=.112, iris=.092, cant=.075, peak=.15, bg=.085, bt=.072, ny=-.19, nw=.185, top=.70), colours=skin("#8a5436", "#b98058", "#7f4234"), ticks=T_(50, 20, 14, 10), skirt=dict(clear=.5, folds=11, rows=40, nth=192, hem=.03, style="gown", flare=.06))
look("sultan", "sultan", wrap="ivory", top=None, apron=hem([("gild_d", .10), ("gild", .24)]), clothes=[robe("velvet", "velvet_d", trim=("gild", "gild_d"), sleeve=.72, low=1.6, off=.44, tick="#4a0c18"), collar(["gild_d", "gild", "velvet", "velvet", "velvet", "gild"], 2.1, off=.62), point()])

# ---------------------------------------------------------------- a princess of Pate
person("princess", {**MOUTH, "mouth/mouth-lowerlip-volume-decr": .1, F + "young": 1, UF + "young-averagemuscle-averageweight": .8, "head/head-oval": .7, "head/head-invertedtriangular": .2, "nose/nose-scale-horiz-incr": .1, "chin/chin-triangle": .35, "neck/neck-scale-vert-incr": .7, "hip/hip-scale-horiz-incr": .4},
       size=.99, prop=dict(hand=1.14, foot=1.05, head=(1.16, 1.14, 1.14), neck=.30, legs=.98), style="woman", paint=cropped(1.0, back=.95), edges=["hair"], waist=2.8, top="halter", face=dict(x=.338, y=.475, w=.47, h=.158, iris=.120, cant=.075, peak=.15, bg=.120, bt=.046, ny=.0, nw=.165), colours=skin("#8b5236", "#bd8259", "#a04545"), ticks=T_(20, 16, 3, 8), skirt=dict(clear=.6, folds=10, rows=32, nth=192, hem=.05, style="gold"))
look("princess", "princess", wrap="rose", top=None, hoops=[dict(at=(1.0, -.34, .02), r=.30, col="gild", fat=1.3)], apron=hem([("gild", .30), ("rose_d", .20), ("gild", .12)]), clothes=[bodice("rose", "gild", painter=stripes("rose", "gild", 1.2, .05, .0)), collar(["gild", "gild_d", "gild", "rose_d", "gild"], 1.5)])

# ---------------------------------------------------------------- the town
person("fundi", {**MOUTH, "mouth/mouth-scale-horiz-incr": .5, M_ + "young": .6, M_ + "old": .4, UM + "young-averagemuscle-maxweight": .6, "head/head-round": .7, "head/head-fat-incr": .3, **lr("cheek/*-cheek-volume-incr", .5), "nose/nose-scale-horiz-incr": .8, "chin/chin-width-incr": .4}, size=1.02, prop=dict(hand=1.32, foot=1.22, head=(1.22, 1.14, 1.17), legs=.92), paint=cropped(1.04, extra=lambda D, A, id, n, hd, hy, zz, x: goatee(D, A, id, n, hd, hy, zz, x)), edges=["hair"], waist=2.55, face=dict(x=.355, y=.470, w=.42, h=.150, iris=.108, cant=-.01, bg=.115, bt=.080, ny=-.16, nw=.245), colours=skin("#7b442c", "#ab6c49", "#7d3a2f"), ticks=T_(80, 40, 6, 30), skirt=dict(clear=1.4, folds=8, rows=26, nth=160, hem=.05, style="plain"))
look("fundi", "fundi", wrap="ivory", skirt=False, top=None, clothes=[tucked("ivory", "ivory_d", ("leaf_g", "leaf_gd")), shawl("leaf_g", "leaf_gd", 1), kofia("ivory", "rust")])
person("mzee", {**MOUTH, "mouth/mouth-scale-horiz-incr": .3, M_ + "old": 1, UM + "old-averagemuscle-minweight": .9, "head/head-rectangular": .5, "head/head-oval": .3, "chin/chin-height-incr": .3, **lr("cheek/*-cheek-bones-incr", .9), **lr("cheek/*-cheek-inner-decr", .8), "nose/nose-scale-horiz-incr": .5, "nose/nose-scale-vert-incr": .4, **lr("ears/*-ear-scale-incr", .7)}, size=.98, prop=dict(hand=1.36, foot=1.24, head=(1.14, 1.20, 1.14), legs=.90, sink=.1), style="old", wrinkles=3, paint=cropped(1.15, "woolw", 1.05), edges=["woolw"], waist=2.6, face=dict(x=.335, y=.465, w=.40, h=.124, iris=.096, cant=-.02, bg=.105, bt=.090, ny=-.19, nw=.225, top=.74), colours=skin("#65361f", "#965c3e", "#642e26"), ticks=T_(120, 60, 36, 44, "#2c100d"), skirt=dict(clear=1.2, folds=8, rows=26, nth=160, hem=.05, style="plain"))
look("mzee", "mzee", wrap="ivory", top=None, tufts=False, apron=hem([("brownc", .30)]), clothes=[shawl("brownc", "brownc_d", -1), beard("woolw", .75, .28, "#a79f92")])
person("bibi", {**MOUTH, "mouth/mouth-scale-horiz-incr": .5, F + "young": .4, F + "old": .6, UF + "young-averagemuscle-maxweight": .7, "head/head-round": .7, "head/head-fat-incr": .4, **lr("cheek/*-cheek-volume-incr", .6), "nose/nose-scale-horiz-incr": .8, "chin/chin-width-incr": .4, "hip/hip-scale-horiz-incr": .6}, size=1.02, prop=dict(hand=1.24, foot=1.14, head=(1.22, 1.13, 1.17), neck=.05, legs=.92), style="woman", wrinkles=1, paint=cropped(1.08), edges=["hair"], waist=2.8, top="halter", face=dict(x=.352, y=.450, w=.42, h=.148, iris=.112, cant=-.02, bg=.115, bt=.056, ny=-.02, nw=.230, top=.64), colours=skin("#7e462d", "#af704b", "#92443a"), ticks=T_(30, 20, 5, 12), skirt=dict(clear=.8, folds=9, rows=30, nth=192, hem=.05, style="teal_b"))
BELTS["teal_b"] = (.9, ["teal_d", "saffron", "teal_d"], "stitch")
look("bibi", "bibi", wrap="teal", top=None, hoops=[dict(at=(1.0, -.34, .02), r=.18, col="gild", fat=1.3)], apron=hem([("saffron", .24), ("teal_d", .30)]), clothes=[bodice("teal", "saffron", painter=stripes("teal", "teal_l", 1.5, .06, .3)), headwrap("saffron", "saffron_d", .64, .42)])
person("binti", {**MOUTH, F + "young": 1, UF + "young-averagemuscle-averageweight": .5, UF + "young-averagemuscle-minweight": .5, "head/head-diamond": .5, "head/head-oval": .3, **lr("cheek/*-cheek-bones-incr", .8), "nose/nose-scale-horiz-incr": .4, "chin/chin-triangle": .2, "neck/neck-scale-vert-incr": .5}, size=1.0, prop=dict(hand=1.18, foot=1.10, head=(1.18, 1.14, 1.16), neck=.25), style="woman", paint=cropped(1.04, back=.95), edges=["hair"], waist=2.75, top="halter", face=dict(x=.336, y=.480, w=.46, h=.160, iris=.118, cant=.06, bg=.125, bt=.050, ny=.0, nw=.190), colours=skin("#4f281c", "#7e4a33", "#6e2d29"), ticks=T_(30, 20, 4, 10), skirt=dict(clear=1.2, folds=9, rows=28, nth=192, hem=.05, style="rust_b"))
BELTS["rust_b"] = (.9, ["rust_d", "ivory", "rust_d"], "stitch")
look("binti", "binti", wrap="rust", top=None, hoops=[dict(at=(1.0, -.34, .02), r=.18, col="gild", fat=1.3)], apron=hem([("ivory", .24), ("rust_d", .24)]), clothes=[bodice("rust", "ivory", painter=stripes("rust", "saffron", 1.4, .08, .0)), collar(["shell", "rust_d", "shell"], 1.25)])
person("mtoto", {**MOUTH, M_ + "child": 1., "head/head-round": .7, **lr("cheek/*-cheek-volume-incr", .6), **lr("ears/*-ear-wing-incr", .6)}, size=1.0, prop=dict(hand=1.20, foot=1.18, head=(1.30, 1.24, 1.26), neck=.02, legs=.95), paint=cropped(1.06), edges=["hair"], face=dict(x=.345, y=.425, w=.50, h=.195, iris=.146, cant=.02, bg=.125, bt=.050, ny=-.10, nw=.175), colours=skin("#74402a", "#a5694a", "#83392f"), ticks=T_(16, 14, 2, 8), skirt=dict(clear=2.4, folds=7, rows=20, nth=128, hem=.05, style="plain"))
look("mtoto", "mtoto", wrap="blue", top=None, apron=hem([("ivory", .22)]))
def guard(name, extra, col, **k):
    person(name, {**MOUTH, M_ + "young": 1, "torso/torso-vshape-incr": .6, **lr("arms/*-lowerarm-muscle-incr", .4), **extra}, **dict(dict(paint=cropped(1.02), edges=["hair"], colours=col, waist=2.5, ticks=T_(100, 100, 7, 50), lines=both([(.12, 4.95), (.5, 4.78), (1.1, 4.92)], .8), skirt=dict(clear=3.7, folds=8, rows=20, hem=.05, style="blue")), **k)); look(name, name, wrap="blue", top=None, apron=hem([("ivory", .20), ("blue_d", .20)]), clothes=[headband(["velvet_d", "velvet", "velvet_d"], .84, .26)])
guard("guard1", {UM + "young-averagemuscle-averageweight": .8, UM + "young-maxmuscle-averageweight": .2, "head/head-square": .6, "chin/chin-width-incr": .5, "nose/nose-scale-horiz-incr": .6}, skin("#5f3221", "#905638", "#6c3028"), prop=dict(hand=1.34, foot=1.24, head=(1.18, 1.12, 1.15)), face=dict(x=.348, y=.455, w=.41, h=.140, iris=.106, cant=.03, bg=.095, bt=.084, nw=.225, top=.70))
guard("guard2", {UM + "young-averagemuscle-minweight": .9, "head/head-oval": .5, "head/head-scale-vert-incr": .3, "chin/chin-height-incr": .3, "nose/nose-scale-vert-incr": .4, "neck/neck-scale-vert-incr": .5, **lr("ears/*-ear-wing-incr", .4)}, skin("#874b30", "#b8794f", "#7f3c31"), prop=dict(hand=1.30, foot=1.22, head=(1.14, 1.20, 1.14), legs=1.02), face=dict(x=.334, y=.465, w=.42, h=.150, iris=.106, cant=.04, bg=.115, bt=.060, nw=.195, top=.72))
