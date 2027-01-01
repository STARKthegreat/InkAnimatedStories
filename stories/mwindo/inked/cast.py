"""Who is in the story. Bodies, faces and dress. What has a source and what is a design choice is in ../README.md."""
from inkedkit import *
from inkedkit.draw import BELTS, prep, waist as waist_of
from inkedkit.people import lr, sstep

for k, v in dict(bark="#b4602f", bark_m="#9f4f25", bark_d="#743417", bark_l="#d08a4c", raffia="#d9b566", raffia_d="#9a7434", earth="#6f3a22", earth_d="#46210f", moss="#7f8f3a", moss_d="#4f5f26", clayr="#a83a26", clayr_d="#6c1f18", ochrey="#dc9a35", ochrey_d="#9a631c", teal="#2f7f78", teal_d="#195150", ash="#c9cbd6", ash_d="#8c8fa6", ash_m="#b2b5c6", night="#3a3f63", night_d="#23263f",
                 spot="#d79a4a", spot_d="#7c4c1e", spot_k="#2c1a14", shell="#f7efdf", bead="#c22f2a", beadb="#2f66a0", woolw="#f4efe4", woolw_d="#c3bab0", greyh="#a9a19c", ivory="#f1e6cd", ivory_d="#c6ae88", rope="#c9a468", rope_d="#8a6638", stock="#7a4527", stock_d="#4c2a1c", stock_l="#a86a3c", madder="#a8302a", drumskin="#ecd9b0", drumskin_d="#c4a676", iron="#59606f", iron_d="#2d3140", iron_l="#9aa4b4", tail="#2a1a18", tail_l="#5a4038",
                 soil="#6a4430", soil_d="#3f2620", soil_l="#93654a", plant="#86a83c", plant_d="#4d6f2c", plant_l="#c6d468", leaf="#4f8a3f", leaf_d="#2c5a34", leaf_l="#8dbf52", clayp="#b4552f", clayp_d="#74301f", clayp_l="#d98a55", dewc="#cfeaf2", basket="#cfa157", basket_d="#7f5628", granite="#8a7f86", granite_d="#5a525e", grassc="#6f9a40", grassc_d="#3c6a38", sand="#c9a468", sand_d="#8a6638", mat="#d8b36a", mat_d="#9a7436", glow="#ffd27a").items(): colour(k, v)
BELTS["bark_m"] = (.55, "bark_d", "stitch"); BELTS["raf"] = (.8, ["raffia_d", "raffia", "raffia_d"], "stitch"); BELTS["cowry"] = (1.0, ["bark_d", "shell", "shell", "bark_d"], "beads"); BELTS["gown"] = (0, None, "stitch"); BELTS["beadb"] = (.9, ["beadb", "shell", "beadb"], "beads")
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
def ribs(a, col, dark, pitch=.40, w=.24, ln="bark_m"):
    """Barkcloth: beaten bark with fine ribs running across it, and a seam here and there."""
    u = a[:, 1] / pitch + .10 * np.sin(a[:, 0] * 1.7 + a[:, 2]) + .05 * np.sin(a[:, 0] * 7); return np.where(((u % 1) < w) & (np.sin(np.floor(u) * 5.1 + a[:, 0] * 2.2 + a[:, 2] * 1.3) > -.25), ID[ln], ID[col])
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


def tucked(col, dark, trim, leg=.47, belt=("raffia", "raffia_d"), bw=.62, painter=ribs, off=.16):
    """The lower cloth pulled up between the legs and tucked in at the waist, for walking, running and fighting."""
    keep = {}
    def sel(r): keep["b"] = r.b; return (r.arm < .3) & (r.y < waist_of(r.b.kind) + .05) & ((r.leg < .5) | (r.along("upperleg01", "foot") < leg + .012 * r.noise))
    def pt(a):
        h = keep["b"].head; w = waist_of(keep["b"].kind); id = painter(a, col, dark)
        for S in "LR": t = seg_t(a, h["upperleg01." + S], h["foot." + S]); m = (a[:, 0] * (1 if S == "L" else -1) > 0) & (t > leg - .055); id[m] = ID[trim[0]]; id[m & (t > leg - .035) & (t < leg - .02)] = ID[trim[1]]
        id[a[:, 1] > w - bw] = ID[belt[0]]; id[(np.abs(a[:, 1] - w + bw * .26) < bw * .08) | (np.abs(a[:, 1] - w + bw * .74) < bw * .08)] = ID[belt[1]]; return id
    return grown(sel, col, off=lambda r: off + 2 * off * np.clip(r.along("upperleg01", "foot") / leg, 0, 1) * (r.leg > .5), paint=pt, edges=[*trim, *belt], folds=80, tick="#4a1f10", drape=12, name="cloth")
def spots(a):
    """Rosettes: dark broken rings with a warm middle."""
    q = a * 1.55; c = np.floor(q[:, :2] + .5 * (np.floor(q[:, 1:2]) % 2) * [1, 0]); u = q[:, :2] + .5 * (np.floor(q[:, 1:2]) % 2) * [1, 0] - c - .5; j = np.sin(c[:, 0] * 12.9 + c[:, 1] * 78.2 + np.sign(a[:, 2]) * 3); d = np.hypot(u[:, 0] - .10 * j, (u[:, 1] + .08 * j) * 1.15); an = np.arctan2(u[:, 1], u[:, 0]); r = .30 + .05 * j; id = np.full(len(a), ID["spot"]); id[d < r] = ID["spot_k"]; id[d < r * .52] = ID["spot_d"]; id[(d < r) & (d > r * .5) & (np.abs(np.sin(an * 1.5 + j * 3)) < .22)] = ID["spot"]; return id
def cape(side=1, low=.25):
    """A spotted hide worn over one shoulder."""
    n = np.array([.74, .67])
    def sel(q): h = q.b.head; t = h["neck01"][1] - .35; return (q.head + q.neck < .45) & ((q.arm < .5) | (q.x * side > 0) & (q.along("upperarm01", "lowerarm01") < .55)) & ((q.y - t) * n[1] < (q.x * side + .55) * n[0] + .05 * q.noise) & (q.y > waist_of(q.b.kind) + low + .12 * np.sin(q.x * 5))
    return grown(sel, "spot", off=.34, folds=0, paint=spots, edges=["spot_k", "spot_d"], tick="#241c30", drape=8, name="cloth")
def hidecap():
    """A round cap of the same hide."""
    keep = {}
    def area(r): keep["c"] = prep(r.b.kind)["hc"]; return (r.head > .5) & (r.hy > .98 - .10 * r.hz) & ~((np.abs(r.x) > .84) & (r.hy < .72))
    def pt(a): q = a - keep["c"]; h = q[:, 1] + .10 * q[:, 2]; k = 1 / PEOPLE["chief"]["size"]; return np.where(h * k < 1.10, np.where(np.abs(((np.arctan2(q[:, 0], q[:, 2]) * 7) % 1) - .5) < .34, ID["shell"], ID["bark_d"]), spots(a * 1.2))
    return grown(area, "spot", off=lambda r: .14 + .36 * np.clip((r.hy - 1.0) / .25, 0, 1), paint=pt, edges=["shell", "bark_d", "spot_k", "spot_d"], smooth=True, folds=0, drape=4, name="cloth")
def beardline(hang=-.86, lo=-1.25, top=.22):
    def o(R, hc): x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; u = np.clip(z / .75, 0, 1); j = .02 * np.sin(R[:, 0] * 27 + z * 15); return (y < np.where(x < .27, -.62 + j, top - (.56 + top) * u ** 1.6 + j)) & (z > .02) & (y > lo - .1 * z)
    return o
def moustache(col="hair"):
    def art(pen):
        m, mw = pen.mouth, pen.mouthw
        for s in (-1, 1): pen.fill([(.03 * s, m + .150), (.18 * s, m + .175), ((mw + .04) * s, m + .06), ((mw + .16) * s, m - .16), ((mw + .04) * s, m - .04), (.16 * s, m + .080), (.03 * s, m + .090)], col)
    return art
def tuft(col="hair"):
    """One springy tuft left on the crown of a shaved head."""
    def area(r): return (r.head > .5) & (r.hy > .5) & (r.x ** 2 + (r.hz + .05) ** 2 < .72 ** 2)
    def k(r): return np.clip(1 - (r.x ** 2 + (r.hz + .05) ** 2) / .50 ** 2, 0, 1)
    return grown(area, col, off=lambda r: -.06 + .50 * k(r) ** .5, smooth=True, folds=90, tick="#5a4852", drape=2, name="fleece", pull=lambda r: np.stack([0 * r.x, .26 * k(r), .06 * k(r)], 1))
def topknot(col="hair", band="shell"):
    """Hair drawn up high and bound at the foot with shells."""
    keep = {}
    def area(r): keep["c"] = prep(r.b.kind)["hc"]; return (r.head > .5) & (r.hy > .62 - .30 * np.clip(-r.hz, 0, 1) + .22 * np.clip(r.hz, 0, 1)) & ~((np.abs(r.x) > .82) & (r.hy < .7))
    def amount(r): u = np.clip((r.hy - .98) / .30, 0, 1); return .08 + .46 * u + .02 * r.noise
    def pt(a): q = a - keep["c"]; s_ = q[:, 1] - (.62 - .30 * np.clip(-q[:, 2], 0, 1) + .22 * np.clip(q[:, 2], 0, 1)); return np.where(s_ < .17, np.where(np.abs(((np.arctan2(q[:, 0], q[:, 2] + .12) * 5) % 1) - .5) < .36, ID[band], ID["bark_d"]), ID[col])
    return grown(area, col, off=amount, smooth=True, paint=pt, edges=[band, "bark_d"], folds=150, tick="#5a4852", drape=2, name="fleece", pull=lambda r: np.stack([-.18 * r.x * np.clip((r.hy - .9) / .3, 0, 1), .62 * np.clip((r.hy - 1.02) / .22, 0, 1), -.05 + 0 * r.x], 1))
def cornrows(col="hair"):
    """Hair plaited close to the head in rows that run from front to back."""
    def pt(D, A):
        R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); e = (np.abs(x) > .86) & (hy < .75) & (zz > -.24); m = hd & ~e & (hy > 1.04 - .95 * sstep(-zz, -.7, .2) + .02 * n - .7 * sstep(-zz, .3, .8)); id[m] = ID[col]; id[m & (np.abs(((x * 3.4) % 1) - .5) > .43) & (hy > .1)] = ID["skin_l"]; return id
    return pt

# ---------------------------------------------------------------- Mwindo: one day old. Enormous eyes, one tuft of hair, a scrap of red barkcloth
person("mwindo", {**MOUTH, "mouth/mouth-scale-horiz-incr": .35, M_ + "child": 1., "macrodetails/universal-male-child-averagemuscle-maxweight": .9, "head/head-round": .6, "head/head-invertedtriangular": .9, "head/head-age-decr": .6, "forehead/forehead-temple-incr": 1., "chin/chin-width-decr": .5, "chin/chin-jaw-drop-decr": .6, "chin/chin-prognathism-decr": .6, "chin/chin-prominent-decr": .3, "nose/nose-scale-depth-decr": .8, "nose/nose-scale-vert-decr": .6, "nose/nose-point-up": .6, "nose/nose-curve-concave": .6, "forehead/forehead-nubian-incr": .5, "head/head-back-scale-depth-incr": .3, **lr("cheek/*-cheek-volume-incr", .7), **lr("ears/*-ear-wing-incr", .7)},
       size=1.04, prop=dict(hand=1.42, foot=1.34, head=(1.34, 1.22, 1.26), neck=-.20, legs=.64, torso=(1.22, 1.34), scale=.53), paint=lambda D, A: np.full(len(A), ID["skin"]), face=dict(x=.385, y=.330, w=.54, h=.250, iris=.176, cant=-.03, peak=.1, bg=.200, bt=.034, ny=-.12, nw=.130), colours=dict(skin("#8f5133", "#c28056", "#a4523f"), lip_d="#8a4434"), ticks=[("arms", 10, 20, .10, "#4a1f16"), ("legs", 10, 70, .10, "#4a1f16"), ("face", 2, 80, .04, "#4a1f16")])
look("mwindo", "mwindo", wrap="clayr", skirt=False, top=None, clothes=[tucked("clayr", "clayr_d", ("raffia", "raffia_d"), .24, bw=.28, off=.11), tuft()], beads=None)

# ---------------------------------------------------------------- Shemwindo, his father, chief of Tubondo: a big, heavy man, thick beard, spotted hide and shells
CH = {**MOUTH, "mouth/mouth-scale-horiz-incr": .55, "mouth/mouth-lowerlip-volume-decr": .2, M_ + "young": .5, M_ + "old": .5, UM + "young-maxmuscle-maxweight": .55, UM + "young-averagemuscle-maxweight": .4, "head/head-square": .7, "head/head-fat-incr": .4, "chin/chin-width-incr": .7, "nose/nose-scale-horiz-incr": 1., "nose/nose-volume-incr": .5, "neck/neck-scale-horiz-incr": .8, **lr("cheek/*-cheek-bones-incr", .4), **lr("arms/*-upperarm-muscle-incr", .5)}
person("chief", CH, size=1.06, prop=dict(hand=1.44, foot=1.30, head=(1.22, 1.12, 1.17), legs=1.04, neck=-.10, torso=(1.18, 1.18)), paint=cropped(1.06), beard=beardline(), edges=["hair"], art=moustache(), wrinkles=2, waist=2.7, face=dict(x=.350, y=.455, w=.41, h=.136, iris=.102, cant=.01, peak=.05, bg=.085, bt=.115, ny=-.17, nw=.265), colours=skin("#5a2f21", "#8d5439", "#6d2f28"), ticks=T_(120, 60, 12, 60, "#28100c"), lines=both([(.12, 7.95), (.5, 7.78), (1.1, 7.92)], .8), skirt=dict(clear=1.0, folds=10, rows=30, nth=192, hem=.05, style="cowry"))
CHUP = [cape(1), beard("hair", .42, .26, "#6a5a5a", top=-.02, cheek=.10), collar(["shell", "bead", "shell", "bead"], 1.65), hidecap()]
look("chief", "chief", wrap="earth", top=None, apron=hem([("ochrey", .26), ("earth_d", .20), ("ochrey", .12)]), clothes=CHUP)
look("chiefrun", "chief", wrap="earth", skirt=False, top=None, clothes=[tucked("earth", "earth_d", ("ochrey", "earth_d"), belt=("shell", "bark_d"))] + CHUP)
look("chieflow", "chief", wrap="earth", skirt=False, top=None, clothes=[tucked("earth", "earth_d", ("ochrey", "earth_d"), belt=("shell", "bark_d"))] + CHUP[:3])

# ---------------------------------------------------------------- Iyangura, his aunt, who married into the river: tall, broad, hair bound up with shells, blue beads
person("aunt", {**MOUTH, "mouth/mouth-lowerlip-volume-decr": .1, "mouth/mouth-scale-horiz-incr": .45, F + "young": .8, F + "old": .2, UF + "young-averagemuscle-averageweight": .6, UF + "young-maxmuscle-averageweight": .4, "head/head-square": .35, "head/head-oval": .35, **lr("cheek/*-cheek-bones-incr", 1.), "nose/nose-scale-horiz-incr": .6, "chin/chin-width-incr": .35, "chin/chin-prominent-incr": .3, "neck/neck-scale-vert-incr": .6, "hip/hip-scale-horiz-incr": .4},
       size=1.0, prop=dict(hand=1.24, foot=1.12, head=(1.17, 1.15, 1.15), neck=.28, legs=1.06), style="woman", paint=cropped(1.02, back=.95), edges=["hair"], waist=2.8, top="halter", face=dict(x=.345, y=.465, w=.44, h=.146, iris=.110, cant=.05, peak=.0, bg=.110, bt=.072, ny=-.02, nw=.215), colours=skin("#4d281c", "#7f4a33", "#7a332c"), ticks=T_(50, 30, 4, 14, "#28100c"), skirt=dict(clear=.95, folds=9, rows=30, nth=192, hem=.05, style="beadb"))
look("aunt", "aunt", wrap="teal", top=None, hoops=[dict(at=(1.0, -.34, .02), r=.17, col="shell", fat=1.5)], apron=hem([("shell", .16), ("teal_d", .26), ("shell", .10)]), clothes=[bodice("teal", "shell", painter=lambda a: ribs(a, "teal", "teal_d", ln="teal_d")), collar(["beadb", "shell", "beadb", "shell", "beadb"], 1.75), topknot()])
look("auntlow", "aunt", wrap="teal", skirt=False, top=None, hoops=[dict(at=(1.0, -.34, .02), r=.17, col="shell", fat=1.5)], clothes=[tucked("teal", "teal_d", ("shell", "teal_d"), .62, belt=("beadb", "shell"), painter=lambda a, c, d: ribs(a, c, d, ln="teal_d")), bodice("teal", "shell", painter=lambda a: ribs(a, "teal", "teal_d", ln="teal_d")), collar(["beadb", "shell", "beadb", "shell", "beadb"], 1.75), topknot()])

# ---------------------------------------------------------------- the seven wives: four faces in seven cloths
def wife(name, shape, col, edge, wrap2, top, prop=None, face=None, paint=None, extra=(), looks=(), **k):
    person(name, {**MOUTH, F + "young": 1, **shape}, **dict(dict(size=1.0, prop=dict(dict(hand=1.18, foot=1.10, head=(1.18, 1.14, 1.16), neck=.12), **(prop or {})), style="woman", paint=paint or cropped(1.04, back=.95), edges=["hair"], waist=2.75, top="halter", face=dict(dict(x=.338, y=.470, w=.45, h=.156, iris=.114, cant=.05, bg=.120, bt=.050, ny=.0, nw=.195), **(face or {})), colours=col, ticks=T_(30, 20, 4, 10), skirt=dict(clear=1.1, folds=9, rows=28, nth=192, hem=.05, style="raf")), **k))
    for nm, w, e in ((name, wrap2, edge),) + tuple(looks): look(nm, name, wrap=w, top=None, apron=hem([(e, .22), (w + "_d", .14)], None if w != "bark" else "bark_m"), clothes=[bodice(w, e, painter=lambda a, w=w: ribs(a, w, w + "_d", ln=w + "_d" if w != "bark" else "bark_m"))] + list(extra))
wife("nyamwindo", {UF + "young-averagemuscle-averageweight": .7, UF + "young-averagemuscle-minweight": .3, "head/head-round": .5, "head/head-oval": .4, **lr("cheek/*-cheek-volume-incr", .5), "nose/nose-scale-horiz-incr": .3}, skin("#83472d", "#b2704d", "#94433a"), "raffia", "clayr", 1, face=dict(w=.47, h=.170, iris=.122), paint=cornrows(), extra=[collar(["shell", "clayr_d"], 1.15)], looks=(("wife2", "moss", "raffia"),))
wife("wife3", {F + "young": .5, F + "old": .5, UF + "young-averagemuscle-maxweight": .7, "head/head-round": .7, "head/head-fat-incr": .4, "nose/nose-scale-horiz-incr": .8, "chin/chin-width-incr": .4, "hip/hip-scale-horiz-incr": .6}, skin("#6b3a27", "#9d6043", "#83392f"), "shell", "bark", 1, face=dict(w=.41, h=.146, iris=.110, bt=.058, nw=.235), looks=(("wife4", "earth", "ochrey"),))
wife("wife5", {UF + "young-averagemuscle-minweight": .8, "head/head-diamond": .5, "head/head-scale-vert-incr": .3, **lr("cheek/*-cheek-bones-incr", .8), "neck/neck-scale-vert-incr": .3}, skin("#4a261b", "#79462f", "#6e2d29"), "clayr", "ochrey", 1, prop=dict(neck=.08, legs=1.05), face=dict(w=.43, cant=.08, nw=.175), extra=[cloudhair(puff=.34, line=.94, top=1.25)], looks=(("wife6", "clayr", "shell"),))
wife("wife7", {UF + "young-averagemuscle-averageweight": .8, "head/head-rectangular": .5, "head/head-oval": .2, "nose/nose-scale-horiz-incr": .5, "chin/chin-triangle": .3}, skin("#94532f", "#c07f55", "#994a3c"), "bark", "raffia", 1, prop=dict(legs=.93), face=dict(w=.44, x=.345), extra=[headband(["bark_d", "shell", "bark_d"], .84)], looks=())
WIVES = ["nyamwindo", "wife3", "wife5", "wife2", "wife7", "wife4", "wife6"]

# ---------------------------------------------------------------- daughters
for i, (nm, w, e, sk_, pt_, ex_) in enumerate((("girl1", "ochrey", "clayr", skin("#83472d", "#b2704d", "#94433a"), cornrows(), []), ("girl2", "teal", "shell", skin("#5d3222", "#8f573c", "#7a352d"), cropped(1.05), [cloudhair(puff=.30, line=.96, top=1.25)]), ("girl3", "clayr", "raffia", skin("#6b3a27", "#9d6043", "#83392f"), cropped(1.05), []))):
    person(nm, {**MOUTH, F + "child": 1., "head/head-round": .5 + .2 * i, **lr("cheek/*-cheek-volume-incr", .7), "chin/chin-triangle": .2}, size=1.0, prop=dict(hand=1.18, foot=1.16, head=(1.32, 1.25, 1.28), neck=.10, legs=.95), style="woman", paint=pt_, edges=["hair"], waist=None, top="halter", face=dict(x=.345, y=.425, w=.50, h=.190, iris=.144, cant=.04, bg=.115, bt=.044, ny=.02, nw=.165, top=.80), colours=sk_, ticks=T_(14, 12, 2, 8), skirt=dict(clear=3.0, folds=7, rows=22, nth=160, hem=.05, style="raf"))
    look(nm, nm, wrap=w, top=None, apron=hem([(e, .2)]), clothes=[bodice(w, e, .95, painter=lambda a, w=w: ribs(a, w, w + "_d", ln=w + "_d"))] + ex_)

# ---------------------------------------------------------------- the men of Tubondo, who carry the spears
def man(name, shape, col, w, trim, belt=("raffia", "raffia_d"), extra=(), prop=None, face=None, paint=None, old=False, **k):
    person(name, {**MOUTH, "mouth/mouth-scale-horiz-incr": .4, M_ + "young": 1, **shape}, **dict(dict(size=1.0, prop=dict(dict(hand=1.32, foot=1.22, head=(1.18, 1.16, 1.15)), **(prop or {})), paint=paint or cropped(1.04), edges=["hair"], waist=2.55, face=dict(dict(x=.340, y=.465, w=.42, h=.146, iris=.108, cant=.02, bg=.105, bt=.078, ny=-.15, nw=.22), **(face or {})), colours=col, ticks=T_(100, 70, 6, 40), lines=both([(.12, 4.95), (.5, 4.78), (1.1, 4.92)], .7), skirt=dict(clear=2.6, folds=8, rows=24, nth=160, hem=.05, style="raf")), **k)); look(name, name, wrap=w, skirt=False, top=None, clothes=[tucked(w, w + "_d", trim, .37, belt=belt, painter=lambda a, c, d: ribs(a, c, d, ln="bark_m" if c == "bark" else d))] + list(extra))
def chinb(D, A, id, n, hd, hy, zz, x): u = np.clip(zz / .75, 0, 1); j = .02 * np.sin(x * 27 + zz * 15); ax = np.abs(x); id[hd & (hy < np.where(ax < .25, -.60 + j, .02 - .62 * u ** 1.5 + j)) & (zz > .22) & (hy > -1.05 - .1 * zz)] = ID["hair"]
man("spear1", {UM + "young-maxmuscle-averageweight": .7, "head/head-rectangular": .5, "chin/chin-width-incr": .4, "torso/torso-vshape-incr": .7}, skin("#6f3b26", "#a26446", "#7a382e"), "bark", ("raffia", "raffia_d"), extra=[collar(["raffia", "raffia_d"], 1.1)])
man("spear2", {UM + "young-averagemuscle-minweight": .7, "head/head-oval": .5, "head/head-scale-vert-incr": .3, "nose/nose-scale-vert-incr": .4, **lr("cheek/*-cheek-bones-incr", .7)}, skin("#4b271b", "#7a4730", "#6a2d27"), "moss", ("bark", "bark_d"), belt=("bark", "bark_d"), prop=dict(legs=1.05, neck=.15), face=dict(w=.40, nw=.19), extra=[headband(["raffia_d", "raffia", "raffia_d"], .84)])
man("spear3", {UM + "young-averagemuscle-maxweight": .6, "head/head-round": .7, "head/head-fat-incr": .4, "nose/nose-scale-horiz-incr": .8}, skin("#85492e", "#b4724f", "#7f3c31"), "clayr", ("shell", "clayr_d"), paint=cropped(1.02, extra=chinb), prop=dict(legs=.92), face=dict(x=.355, w=.43, nw=.24, bt=.09))
person("elder", {**MOUTH, "mouth/mouth-scale-horiz-incr": .3, M_ + "old": 1, UM + "old-averagemuscle-minweight": .9, "head/head-oval": .6, "chin/chin-height-incr": .3, **lr("cheek/*-cheek-bones-incr", .9), **lr("cheek/*-cheek-inner-decr", .8), "nose/nose-scale-horiz-incr": .5, **lr("ears/*-ear-scale-incr", .7)}, size=.98, prop=dict(hand=1.36, foot=1.24, head=(1.14, 1.20, 1.14), legs=.90, sink=.1), style="old", wrinkles=3, paint=cropped(1.15, "woolw", 1.05), edges=["woolw"], waist=2.6, face=dict(x=.335, y=.465, w=.40, h=.124, iris=.096, cant=-.02, bg=.105, bt=.090, ny=-.19, nw=.225, top=.74), colours=skin("#65361f", "#965c3e", "#642e26"), ticks=T_(120, 60, 36, 44, "#2c100d"), skirt=dict(clear=1.2, folds=8, rows=26, nth=160, hem=.05, style="raf"))
look("elder", "elder", wrap="bark", top=None, tufts=False, apron=hem([("raffia", .30)], "bark_m"), clothes=[knotted("bark", "bark_d", 1), beard("woolw", .55, .24, "#a79f92")])

# ---------------------------------------------------------------- the land of the dead: the same people with the colour gone
for nm, src in (("shade1", "spear2"), ("shade2", "wife5"), ("shade3", "elder"), ("shade4", "wife3")):
    P_ = PEOPLE[src]; PEOPLE[nm] = dict(P_, colours=dict(skin="#5c6480", skin_l="#8d96b4", skin_d="#3a4060", lip="#4f5674", lip_d="#434a66", lipf="#4f5674", lipf_d="#434a66", iris="#aab6d8", hair="#2f3350"), paint=cropped(1.05), edges=["hair"], ticks=T_(60, 40, 5, 20, "#262b48")); f_ = src in ("wife5", "wife3")
    look(nm, nm, wrap="ash", top=None, apron=hem([("ash_d", .3)], "ash_d"), clothes=[bodice("ash", "ash_d", painter=lambda a: ribs(a, "ash", "ash_d", ln="ash_m")) if f_ else knotted("ash", "ash_d", 1, painter=lambda a: ribs(a, "ash", "ash_d", ln="ash_m"))])
