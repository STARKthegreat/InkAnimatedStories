"""Who is in the story. Bodies, faces and dress. What has a source and what is a design choice is in README.md."""
from inkedkit import *
from inkedkit.draw import BELTS
from inkedkit.people import lr

# goat and calf skins, beads, earth
for k, v in dict(kid="#eadbbd", kid_s="#c49a63", ochred="#a8482c", ochred_s="#7f2f22", umber="#6b4634", umber_s="#8c6546", tan="#c08a4e", tan_s="#8f5a32", ash="#8b8178", ash_s="#5f5751", rust="#cf8a66", rust_s="#a05a3e", sand="#cfa873", sand_s="#a07745",
                 pinkb="#d98a86", bead="#2f4f9e", stubble="#3b211a", soil="#a8683c", soil_d="#6d3c2a", soil_l="#c98d56", mud="#5b4147", mud_d="#33242e", mud_l="#8a6a6c", grasscut="#5d8a3e", bone="#e9dfca", bone_d="#b9a88c", gourd="#c98f45", gourd_d="#8a5a2a", cord="#d8c39a", seam="#2b2136", leather="#4f2520").items(): colour(k, v)
BELTS["girl"] = (.55, "bead", "beads"); BELTS["maiden"] = (1.5, ["white", "bead", "white"], "fringe"); BELTS["hidecut"] = (.42, "ochred_s", "fringe"); BELTS["kilt"] = (.6, "bead", "stitch")

MOUTH = {"mouth/mouth-lowerlip-height-decr": .7, "mouth/mouth-lowerlip-volume-decr": .5, "mouth/mouth-upperlip-volume-decr": .3}
def skin(h, l): return dict(skin=h, skin_l=l)

# ---------------------------------------------------------------- paint shared by the cast
def _head(D, A):
    R = A[:, :3]; hc = D["hc"]; x, y, z = R.T; hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]; zz = z - hc[2]; return R, ring_noise(R), hd, hy, zz, x
def brow_band(id, hd, hy, zz, lo, hi, n, slope=.10):
    """A strip of beadwork round the brow: white edges, rows of blue."""
    t = hy - slope * zz; m = hd & (t > lo + .008 * n) & (t < hi + .008 * n); u = (t - lo) / (hi - lo); id[m] = np.where((u[m] < .24) | (u[m] > .78), ID["white"], ID["bead"])
def cropped(id, hd, hy, zz, x, n, top=1.02, col="hair", ear=.86):
    e = (np.abs(x) > ear) & (hy < .75) & (zz > -.24); id[hd & ~e & (hy > top - .85 * sstep(-zz, -.7, .2) + .02 * n - .7 * sstep(-zz, .3, .8))] = ID[col]
COILS = [(5, "lowerarm01", "wrist", a, a + .035, c) for a, c in ((.74, "gold"), (.79, "gold_d"), (.84, "gold"), (.89, "gold_d"))]
ANKLE = [(7, "lowerleg01", "foot", a, a + .03, c) for a, c in ((.80, "gold"), (.85, "gold_d"), (.90, "gold"))]
def paint_girl(D, A):
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); brow_band(id, hd, hy, zz, .80, 1.06, n); bands(D, A, id, n, COILS + ANKLE); return id
def paint_wife(D, A):
    """Married women shaved their heads; a leather band over the crown carried the ear rings."""
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); m = hd & (np.abs(zz + .02) < .10 + .006 * n) & (hy > .28); id[m] = ID["bead"]; id[m & (np.abs(zz + .02) > .062)] = ID["white"]; bands(D, A, id, n, COILS + ANKLE); return id
def paint_child(D, A):
    """A small child: shaved head, no band."""
    R, n, *_ = _head(D, A); id = np.full(len(R), ID["skin"]); bands(D, A, id, n, COILS + ANKLE); return id
def paint_warrior(D, A):
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); cropped(id, hd, hy, zz, x, n, 1.02); t = hy - .10 * zz; m = hd & (t > .80 + .008 * n) & (t < 1.0 + .008 * n); id[m] = ID["ochred"]
    bands(D, A, id, n, [(5, "upperarm01", "lowerarm01", a, a + .04, c) for a, c in ((.50, "steel"), (.56, "steel_d"), (.62, "steel"), (.68, "steel_d"))] + [(5, "lowerarm01", "wrist", .84, .90, "white"), (7, "lowerleg01", "foot", .30, .36, "ochred"), (7, "lowerleg01", "foot", .38, .42, "white")]); return id
def paint_elder(D, A):
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); id[hd & (np.abs(x) < .98) & (zz < .15) & (hy > -.05 + .08 * n) & (hy < .95 + .1 * n)] = ID["cream_d"]; bands(D, A, id, n, [(5, "lowerarm01", "wrist", .84, .90, "steel")]); return id

# ---------------------------------------------------------------- beadwork that lies on the body
def collar(rows, r=1.75, inner=.78, off=.30):
    """A round collar of bead rows lying over the collarbones. rows: colours from the neck outwards."""
    keep = {}
    def d_(b, x, y, z): c = b.head["neck01"]; return np.sqrt((x / 1.04) ** 2 + (z - c[2] - .12) ** 2 + (1.15 * np.minimum(0, y - c[1] - .10)) ** 2)
    def sel(q): keep["b"] = q.b; y0 = q.b.head["neck01"][1]; d = d_(q.b, q.x, q.y, q.z); return (q.head < .3) & (d > inner - .10) & (d < r) & (q.y > y0 - 1.6) & (q.y < y0 + .45)
    def pt(a): u = np.clip((d_(keep["b"], *a.T) - inner) / (r - inner), 0, .999); return np.array([ID[c] for c in rows])[(u * len(rows)).astype(int)]
    return grown(sel, rows[-1], off=off, paint=pt, edges=tuple(dict.fromkeys(rows)), folds=0, drape=6, name="collar")
def crown(size=.70, puff=.72):
    """An unmarried girl's hair: the head shaved but for a large round patch at the crown, grown out into a puff."""
    d0 = nrm(np.array([0, .95, -.31])); c = lambda q: ((q.x * d0[0] + (q.hy - .30) * d0[1] + (q.hz + .10) * d0[2]) / np.sqrt(q.x ** 2 + (q.hy - .30) ** 2 + (q.hz + .10) ** 2 + 1e-6))
    return grown(lambda q: (q.head > .5) & (c(q) > size + .012 * q.noise), "hair", off=lambda q: .06 + puff * np.clip((c(q) - size) / (1 - size), 0, 1) ** .46, smooth=True, folds=230, tick="#6a4c50", drape=2, name="fleece")
def mwengu(half=.52):
    """The leather apron over the skirt, edged with rows of blue and white beads."""
    def pt(th, y, ln):
        e = half * (.80 + .20 * y / ln) - np.abs(th); low = ln * .90 - y; i = np.where((e > 0) & (low > 0) & (y > .2), ID["leather"], -1); r = np.minimum(e * 2.2, low); on = (i >= 0)
        for a, b, c in ((0, .11, "white"), (.11, .22, "bead"), (.22, .33, "white")): i[on & (r >= a) & (r < b)] = ID[c]
        for a, b, c in ((.62, .73, "white"), (.73, .84, "bead"), (.95, 1.06, "white")): i[on & (low >= a) & (low < b) & (e * 2.2 > .33)] = ID[c]
        return i
    return dict(paint=pt, edges=["white", "bead", "leather"])
def sash(width=.34, col="ochred_s", side=-1):
    """A shoulder belt sewn with cowries, over one shoulder and under the other arm."""
    n = np.array([.80, .60]); s_ = lambda x, y: (x * side + 1.75) * n[0] + (y - 6.6) * n[1]
    def sel(q): return (q.head + q.neck < .5) & (q.arm < .55) & (np.abs(s_(q.x, q.y)) < width) & (q.y > 2.3)
    def pt(a): u = ((a[:, 0] * side * n[1] - a[:, 1] * n[0]) / .46) % 1 - .5; v = s_(a[:, 0], a[:, 1]); return np.where((u * .46 / .15) ** 2 + (v / .20) ** 2 < 1, ID["cream"], ID[col])
    return grown(sel, col, off=.18, paint=pt, edges=("cream",), folds=0, drape=4, name="sash")

# ---------------------------------------------------------------- the four who carry the story
def wanjiru_marks(pen):
    """A small mole under her left eye, so she is herself in any close-up."""
    F = pen.F; th = np.linspace(0, 6.28, 9); pen.fill([(F["x"] + .60 * F["w"] + .026 * math.cos(q), F["y"] - F["h"] - .115 + .026 * math.sin(q)) for q in th], "hair") if hasattr(pen, "fill") else None
person("wanjiru", {"mouth/mouth-lowerlip-height-decr": .35, "macrodetails/african-female-young": .80, "macrodetails/african-female-child": .20, "macrodetails/universal-female-young-averagemuscle-averageweight": .9, "head/head-round": .75, "forehead/forehead-scale-vert-incr": .3, "chin/chin-triangle": .30, "chin/chin-height-decr": .55, **lr("cheek/*-cheek-volume-incr", .75), **lr("cheek/*-cheek-bones-incr", .45),
        "nose/nose-scale-horiz-incr": .55, "nose/nose-scale-vert-decr": .4, "nose/nose-point-up": .3, "hip/hip-scale-horiz-incr": .3},
       prop=dict(hand=1.20, foot=1.12, head=(1.28, 1.16, 1.22), neck=.15, legs=.95), style="woman", paint=paint_girl, edges=["white", "bead", "gold"], art=wanjiru_marks, top="shoulder", face=dict(x=.375, y=.405, w=.51, h=.200, iris=.150, cant=.05, peak=.05, ny=.015, nw=.195, bg=.125, bt=.052, top=.80), colours=dict(skin="#7c452e", skin_l="#aa6d4b", lipf="#a14a45"),
       ticks=[("arms", 40, 20, .14, "#36150f"), ("legs", 30, 70, .15, "#36150f"), ("torso", 12, 75, .14, "#36150f"), ("hair", 90, 84, .07, "#36150f"), ("face", 6, 80, .04, "#44190f")], skirt=dict(clear=3.5, folds=8, rows=22, hem=.05, style="maiden"))
def mother_marks(pen):
    """Years of sun and worry: soft lines beside the mouth, under the eyes and across the brow."""
    F = pen.F; x, y, w = F["x"], F["y"], F["w"]
    for s in (-1, 1): pen.line([((x - .30 * w) * s, y - .135), ((x + .05 * w) * s, y - .165), ((x + .40 * w) * s, y - .115)], .5, t=8); pen.line([((x + .62 * w) * s, y + .02), ((x + .86 * w) * s, y + .05)], .45, t=6); pen.line([((x + .62 * w) * s, y - .03), ((x + .84 * w) * s, y - .06)], .45, t=6); pen.line([((pen.mouthw + .10) * s, pen.mouth + .16), ((pen.mouthw + .15) * s, pen.mouth + .02), ((pen.mouthw + .11) * s, pen.mouth - .10)], .55, t=8)
    pen.line([(-.24, y + .40 + pen.e["brow"]), (0, y + .425 + pen.e["brow"]), (.24, y + .40 + pen.e["brow"])], .45, t=9)
person("mother", {**MOUTH, "mouth/mouth-scale-horiz-incr": .35, "macrodetails/african-female-young": .55, "macrodetails/african-female-old": .45, "macrodetails/universal-female-young-averagemuscle-maxweight": .55, "head/head-round": .6, "head/head-fat-incr": .4, **lr("cheek/*-cheek-volume-incr", .5), **lr("cheek/*-cheek-bones-incr", .6), "nose/nose-scale-horiz-incr": .7, "nose/nose-volume-incr": .3, "chin/chin-width-incr": .3, "hip/hip-scale-horiz-incr": .6},
       prop=dict(hand=1.26, foot=1.18, head=(1.24, 1.16, 1.18), legs=.90, torso=(1.06, 1.10)), style="woman", paint=paint_wife, edges=["white", "bead", "gold"], art=mother_marks, face=dict(x=.345, y=.470, w=.42, h=.140, iris=.112, cant=-.02, peak=-.1, ny=.0, nw=.205, bg=.120, bt=.050), colours=dict(skin="#7d4128", skin_l="#a96540", lipf="#8a3c34"),
       ticks=[("arms", 60, 20, .15, "#3a1610"), ("legs", 30, 70, .15, "#3a1610"), ("torso", 14, 75, .14, "#3a1610"), ("face", 16, 80, .045, "#4a2016")], skirt=dict(clear=1.7, folds=8, rows=24, hem=.05, style="hidecut"))
person("warrior", {**MOUTH, "mouth/mouth-scale-horiz-incr": .35, "macrodetails/african-male-young": 1, "macrodetails/universal-male-young-maxmuscle-averageweight": .65, "torso/torso-vshape-incr": .9, "torso/torso-muscle-pectoral-incr": .5, "head/head-rectangular": .4, "head/head-square": .35, "chin/chin-width-incr": .4, "chin/chin-bones-incr": .5, "chin/chin-height-incr": .3, "chin/chin-prominent-incr": .3, **lr("cheek/*-cheek-bones-incr", .9), "nose/nose-scale-horiz-incr": .3, "neck/neck-scale-vert-incr": .4,
        **lr("arms/*-upperarm-shoulder-muscle-incr", .6), **lr("arms/*-upperarm-muscle-incr", .4), **lr("arms/*-lowerarm-muscle-incr", .5), **lr("legs/*-lowerleg-muscle-incr", .5)},
       prop=dict(hand=1.30, foot=1.20, head=(1.10, 1.10, 1.08)), paint=paint_warrior, edges=["ochred", "white", "hair", "steel"], waist=2.6, top="shoulder", face=dict(x=.325, y=.430, w=.415, h=.140, iris=.106, cant=.05, peak=.0, ny=-.150, nw=.200, bg=.092, bt=.076, top=.775), colours=dict(skin="#6e3823", skin_l="#9c5a39", lip="#6d2f28"),
       ticks=[("torso", 60, 75, .2, "#2f110d"), ("arms", 100, 20, .18, "#2f110d"), ("hands", 30, 60, .12, "#2f110d"), ("legs", 110, 70, .2, "#2f110d"), ("face", 9, 80, .05, "#4a1c14"), ("hair", 120, 80, .10, "#4a2f35")], lines=both([(.12, 4.95), (.5, 4.75), (1.1, 4.85)], .7) + both([(.15, 6.65), (.7, 6.7), (1.3, 6.85)], .6) + [("z", -1, [(0, 6.6), (.03, 5), (0, 2.6)], .6, "torso")] + both([(.3, 6.2), (.4, 5.4), (.9, 5.0)], .6, ax="z", sg=-1),
       skirt=dict(top=2.6, length=4.4, folds=10, style="kilt"))
person("elder", {**MOUTH, "mouth/mouth-scale-horiz-incr": .3, "macrodetails/african-male-old": 1, "macrodetails/universal-male-old-averagemuscle-minweight": .55, "head/head-oval": .5, "head/head-age-incr": .7, "head/head-scale-vert-incr": .4, "chin/chin-height-incr": .5, "chin/chin-prominent-incr": .5, **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", 1), "nose/nose-hump-incr": .5, "nose/nose-scale-vert-incr": .5, "nose/nose-scale-horiz-incr": .5, "nose/nose-point-down": .3, **lr("ears/*-ear-scale-incr", 1), **lr("ears/*-ear-wing-incr", .6)},
       prop=dict(hand=1.42, foot=1.34, head=(1.24, 1.28, 1.20), legs=.84, sink=.25), style="old", paint=paint_elder, edges=["cream_d", "steel"], face=dict(x=.355, y=.500, w=.40, h=.125, iris=.088, cant=-.05, peak=-.2, ny=-.215, nw=.245, bg=.105, bt=.09), colours=dict(skin="#74402b", skin_l="#a06444", lip="#6b3329"),
       ticks=[("arms", 110, 20, .18, "#2f110d"), ("hands", 60, 60, .12, "#2f110d"), ("legs", 60, 70, .2, "#2f110d"), ("face", 34, 80, .06, "#4a1c14"), ("torso", 40, 75, .2, "#2f110d")], skirt=dict(clear=1.7, folds=7, rows=22, hem=.05, style="hidecut"))

# ---------------------------------------------------------------- the village
def short_beard(R, hc):
    """A close beard along the jaw and chin."""
    x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .012 * np.sin(R[:, 0] * 31 + R[:, 2] * 17); u = np.clip((z - .12) / .62, 0, 1); cheek = np.maximum(.10 - .75 * u * u * (3 - 2 * u), -.62) + j
    return (y < np.where(x < .30, -.70 + j, cheek)) & (z > -.02) & (y > -1.10 - .25 * (z - .6) + .62 * np.clip((.42 - z) / .5, 0, 1) ** 1.8)
def man(name, extra, col, **k): person(name, {**MOUTH, "macrodetails/african-male-young": 1, **extra}, **dict(dict(colours=col, bands=[(5, "lowerarm01", "wrist", .84, .90, "steel")], waist=2.5, skirt=dict(clear=3.0, style="hidecut", folds=8, rows=20)), **k))
man("father", {"macrodetails/african-male-young": .45, "macrodetails/african-male-old": .55, "macrodetails/universal-male-young-averagemuscle-averageweight": 1, "head/head-square": .5, "head/head-rectangular": .3, "chin/chin-width-incr": .6, "nose/nose-scale-horiz-incr": .7, "nose/nose-volume-incr": .3, **lr("cheek/*-cheek-bones-incr", .6)}, skin("#6a3622", "#95553a"), prop=dict(hand=1.36, foot=1.25, head=(1.18, 1.14, 1.14)), face=dict(x=.345, y=.46, w=.39, h=.125, iris=.100, cant=-.03, bg=.09, bt=.085, nw=.235), wrinkles=2, beard=short_beard)
man("uncle", {"macrodetails/universal-male-young-averagemuscle-minweight": .9, "head/head-rectangular": .7, "head/head-scale-vert-incr": .4, "chin/chin-height-incr": .5, "nose/nose-hump-incr": .4, "nose/nose-scale-vert-incr": .4, **lr("ears/*-ear-wing-incr", .8), "neck/neck-scale-vert-incr": .7}, skin("#8a4b2e", "#b47449"), prop=dict(hand=1.32, foot=1.22, head=(1.16, 1.22, 1.14)), face=dict(x=.325, y=.47, w=.38, h=.13, bg=.11, bt=.06, nw=.2))
man("youth", {"macrodetails/universal-male-young-averagemuscle-averageweight": .8, "head/head-round": .8, "chin/chin-height-decr": .4, "nose/nose-scale-horiz-incr": .5, "nose/nose-scale-vert-decr": .3, **lr("cheek/*-cheek-volume-incr", .5)}, skin("#75412a", "#a5623f"), prop=dict(hand=1.30, foot=1.2, head=(1.22, 1.12, 1.16)), face=dict(x=.35, y=.455, w=.42, h=.155, iris=.115, bg=.115, bt=.055))
def woman(name, extra, col, **k): person(name, {**MOUTH, "macrodetails/african-female-young": 1, **extra}, **dict(dict(style="woman", colours=col, paint=paint_wife, edges=["white", "bead", "gold"], prop=dict(hand=1.2, foot=1.1, head=(1.18, 1.12, 1.16), neck=.3), skirt=dict(clear=1.9, folds=8, rows=20, style="hidecut")), **k))
woman("aunt", {"macrodetails/universal-female-young-averagemuscle-minweight": .7, "head/head-diamond": .6, "head/head-oval": .3, **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", .5), "nose/nose-hump-incr": .3, "chin/chin-height-incr": .2}, skin("#74402b", "#a66444"), face=dict(x=.33, y=.50, w=.43, h=.14, iris=.112, cant=.08, bg=.125, bt=.045, ny=.02, nw=.17))
woman("neighbour", {"macrodetails/universal-female-young-averagemuscle-averageweight": 1., "head/head-square": .7, "head/head-round": .3, "nose/nose-scale-horiz-incr": .6, "mouth/mouth-scale-horiz-incr": .5, "chin/chin-width-incr": .3, "hip/hip-scale-horiz-incr": .4}, skin("#9a5a38", "#c4855a"), face=dict(x=.345, y=.475, w=.42, h=.145, iris=.112, cant=.03, bg=.115, bt=.05, ny=.01, nw=.20))
woman("girl", {"macrodetails/african-female-young": 0, "macrodetails/african-female-child": 1., "head/head-round": .8, **lr("cheek/*-cheek-volume-incr", .8)}, skin("#84472c", "#b06f48"), paint=paint_child, edges=["white", "gold"], prop=dict(hand=1.15, foot=1.15, head=(1.36, 1.28, 1.32), neck=.12, legs=.92), face=dict(x=.335, y=.43, w=.50, h=.195, iris=.150, cant=.03, bg=.115, bt=.042, ny=.02, nw=.15, top=.80), skirt=dict(clear=3.0, folds=7, rows=18, style="hidecut"))

# ---------------------------------------------------------------- what they wear
HANGI = [dict(at=(1.0, -.02, .0), r=.17, col="pinkb", fat=.8), dict(at=(1.04, -.08, .02), r=.21, col="pinkb", fat=.8), dict(at=(1.08, -.15, .04), r=.25, col="pinkb", fat=.8), dict(at=(1.02, -.34, .05), r=.20, col="gold", fat=1.)]      # stacks of fine bead rings, and a copper ring in the lobe
LOOP = [dict(at=(1.0, -.33, .02), r=.27, col="white", fat=1.5), dict(at=(1.0, -.33, .02), r=.17, col="bead", fat=1.1)]
SHELLS = dict(y=1.015, n=5, step=.27, r=.066, cols=("cream",))
GIRL_COLLAR = ["white", "bead", "white", "bead", "white"]
look("wanjiru", "wanjiru", wrap="kid", coat=("kid_s", .20, 4), beads=SHELLS, hoops=LOOP, apron=mwengu(), clothes=[collar(GIRL_COLLAR, 1.55), crown()])
look("wanjiru_mud", "wanjiru", wrap="kid", coat=("mud_l", .44, 21), beads=SHELLS, hoops=None, apron=mwengu(), clothes=[collar(GIRL_COLLAR, 1.55), crown()])
look("mother", "mother", wrap="umber", coat=("umber_s", .12, 7), hoops=HANGI, clothes=[collar(["red", "white", "bead"], 1.45)])
FEATHERS = [(-48, 1.45, "black", .30), (-28, 2.0, "black", .34), (28, 2.0, "black", .34), (48, 1.45, "black", .30), (-11, 2.9, "cream", .36), (10, 3.15, "cream", .36)]
look("warrior", "warrior", wrap="ochred", coat=("ochred_s", .10, 3), plumes=FEATHERS, clothes=[sash(), collar(["black", "steel", "black"], 1.15)])
look("elder", "elder", wrap="ash", coat=("ash_s", .18, 5), tufts=1, hoops=[dict(at=(1.02, -.38, .03), r=.17, col="gourd", fat=1.3)])
look("elder2", "elder", wrap="tan", coat=("tan_s", .16, 9), tufts=1, colours=dict(skin="#5f3222", skin_l="#8d5338", lip="#5c2a22"))
look("father", "father", wrap="rust", coat=("rust_s", .12, 2)); look("uncle", "uncle", wrap="sand", coat=("sand_s", .16, 6)); look("youth", "youth", wrap="tan", coat=("tan_s", .14, 8))
look("aunt", "aunt", wrap="rust", coat=("rust_s", .10, 11), hoops=HANGI, clothes=[collar(["white", "bead", "red"], 1.45)]); look("neighbour", "neighbour", wrap="ash", coat=("ash_s", .14, 12), hoops=HANGI, clothes=[collar(["red", "bead", "red"], 1.4)])
look("girl", "girl", wrap="sand", coat=("umber", .16, 13), clothes=[collar(["white"], 1.0)])
