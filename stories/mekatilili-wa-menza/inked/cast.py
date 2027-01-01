"""Who is in the story. Bodies, faces and dress. What has a source and what is a design choice is in ../README.md."""
import functools
from inkedkit import *
from inkedkit.draw import BELTS, Skirt
from inkedkit.people import lr
from inkedkit.mh import euler
from inkedkit.ink3d import Mesh, tris

for k, v in dict(madder="#a8302a", madder_d="#741d22", madder_l="#cf5a3e", hando="#efe4cb", hando_d="#c9b793", indigo="#33457f", indigo_d="#212c57", indigo_l="#5b72ad", teal="#2f6f73", teal_d="#1d474f", marigold="#d9962f", marigold_d="#9a6320", plum="#6b3a5e", plum_d="#472742", sand="#cdae7c", sand_d="#95774c", kaniki="#3a3850", kaniki_d="#25243a", alu="#b9c3cc", alu_d="#7a8693", bead="#2f55a8", shell="#f4ead4",
                 brass="#dfae3c", brass_d="#a4742a", khaki="#b59a63", khaki_d="#7b6740", khaki_l="#d2ba84", drill="#e6dcc2", drill_d="#b3a582", helm="#efe6cf", helm_d="#b9ab88", leather="#6f3a22", leather_d="#3d2019", navy="#2c3a63", navy_d="#1b2442", navy_l="#475a8c", shorts="#b8a06c", fez="#c0a56c", fez_d="#8f7748", greyh="#d7d2cc", greyh_d="#a39c98",
                 gun="#4a4652", gun_d="#26232c", stock="#7a4527", stock_d="#4c2a1c", iron="#59606f", iron_d="#2d3140", iron_l="#8a93a3", rust="#a4552f", grass_c="#5f8a3f", grass_d="#386038", paper="#efe5c9", coir="#8a6a4a", coir_d="#5a4232", bark="#6b5546", bark_d="#40332f", bark_l="#93796a", thatch="#c79a52", thatch_d="#7d5a34", daub="#a8633c", daub_d="#6a3a2c", drumskin="#e8d3a6", henc="#8f3f22", henc_d="#5a2417", hencl="#c9702f", hent="#23303a", comb="#d3302a", beak="#e8a23a", chick="#f2c84a", chick_d="#c9922c", reedc="#d8bd7c", reedc_d="#9a7a42", tin="#8d98a3", tin_d="#596470", fur="#2a2430", furw="#efe6d2", redhide="#9c4327", tarw="#5a4334").items(): colour(k, v)
BELTS["hando_b"] = (.62, ["madder", "hando", "madder"], "stitch"); BELTS["wife_b"] = (.55, "indigo", "stitch"); BELTS["man_b"] = (.5, "sand_d", "fringe")

MOUTH = {"mouth/mouth-lowerlip-height-decr": .6, "mouth/mouth-lowerlip-volume-decr": .45, "mouth/mouth-upperlip-volume-decr": .35}
def _head(D, A): R = A[:, :3]; hc = D["hc"]; x, y, z = R.T; return R, ring_noise(R), (A[:, 3] + A[:, 4]) > .5, y - hc[1], z - hc[2], x
def cropped(id, hd, hy, zz, x, n, top, col="hair", ear=.86, back=.85): e = (np.abs(x) > ear) & (hy < .75) & (zz > -.24); id[hd & ~e & (hy > top - back * sstep(-zz, -.7, .2) + .02 * n - .7 * sstep(-zz, .3, .8))] = ID[col]
def bangles(arm=((.74, "alu"), (.79, "alu_d"), (.84, "alu"), (.89, "alu_d")), up=((.60, "alu"), (.66, "alu_d"), (.72, "alu"))): return [(5, "lowerarm01", "wrist", a, a + .040, c) for a, c in arm] + [(5, "upperarm01", "lowerarm01", a, a + .055, c) for a, c in up]
SHIN = [(7, "lowerleg01", "foot", a, a + .03, c) for a, c in ((.82, "alu"), (.87, "alu_d"))]

# ---------------------------------------------------------------- the hando: a short, full, pleated cotton skirt that stands out from the hips
class Hando(Skirt):
    bulk, pleats, tiers = .85, 34, 3
    def step(s, p, lag=.45):
        P = super().step(p, lag).reshape(s.rows, s.nth, 3); hR = p.Rg["root"]; f = np.linspace(0, 1, s.rows)[:, None]; u = np.stack([np.sin(s.th), 0 * s.th, np.cos(s.th)], 1) @ hR.T
        out = s.bulk * np.clip(f / .16, 0, 1) ** .7 * (1 - .10 * f) + .34 * ((f * s.tiers) % 1) * (f > .02); pl = .10 * np.sin(s.pleats * s.th)[None] * np.clip(f / .12, 0, 1)
        P = P + (out + pl)[..., None] * u[None]; s.P3 = P.reshape(-1, 3); return s.P3
def hando_paint(trim, tiers=3, second=None):
    """Tiers of pleated cloth, each with a coloured edge. Used as the skirt's painted panel, all the way round."""
    def pt(th, y, ln):
        f = np.clip(y / ln, 0, .9999) * tiers; v = f % 1; i = np.full(len(th), -1); i[v > .90] = ID[trim]; i[v < .07] = ID["hando_d"] if second is None else ID[second]; return i
    return dict(paint=pt, edges=[trim, "hando_d"] + ([second] if second else []))
HANDO = set()
def hando(look_, **k): HANDO.add(look_); return k
def dressed(name, seed):
    """The hanging cloth of a look; the women's becomes a hando."""
    g = garment(name, seed)
    if name in HANDO and g is not None: g.__class__ = Hando
    return g

# ---------------------------------------------------------------- Mekatilili: old, strong, white-haired
def paint_mek(D, A):
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); cropped(id, hd, hy, zz, x, n, 1.10, "greyh", back=.95); bands(D, A, id, n, bangles() + SHIN); return id
def mek_marks(pen):
    """The lines of a long life: under the eyes, beside the mouth, across the brow, and three small scars on each temple."""
    F = pen.F; x, y, w = F["x"], F["y"], F["w"]
    for s in (-1, 1):
        pen.line([((x - .36 * w) * s, y - .135), ((x + .02 * w) * s, y - .185), ((x + .44 * w) * s, y - .130)], .7, t=8); pen.line([((x + .62 * w) * s, y + .03), ((x + .90 * w) * s, y + .085)], .55, t=6); pen.line([((x + .62 * w) * s, y - .03), ((x + .88 * w) * s, y - .055)], .55, t=6)
        pen.line([((pen.mouthw + .09) * s, pen.mouth + .22), ((pen.mouthw + .17) * s, pen.mouth + .05), ((pen.mouthw + .13) * s, pen.mouth - .12)], .8, t=8)
    pen.line([(-.30, y + .40), (-.1, y + .425), (.1, y + .425), (.30, y + .40)], .55, t=9)
person("mekatilili", {**MOUTH, "mouth/mouth-scale-horiz-incr": .55, "mouth/mouth-lowerlip-volume-decr": .2, "macrodetails/african-female-old": .62, "macrodetails/african-female-young": .38, "macrodetails/universal-female-young-averagemuscle-averageweight": .9, "head/head-square": .45, "head/head-oval": .35, "head/head-age-incr": .25, "forehead/forehead-scale-vert-incr": .2, "chin/chin-width-incr": .45, "chin/chin-prominent-incr": .4, "chin/chin-height-incr": .25,
        **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", .55), "nose/nose-scale-horiz-incr": .75, "nose/nose-volume-incr": .35, "nose/nose-hump-incr": .25, "nose/nose-scale-vert-incr": .2, **lr("ears/*-ear-scale-incr", .5), "neck/neck-scale-vert-incr": .5, "hip/hip-scale-horiz-incr": .4, **lr("arms/*-lowerarm-muscle-incr", .4)},
       size=1.08, prop=dict(hand=1.32, foot=1.22, head=(1.15, 1.16, 1.14), neck=.15, legs=.96, torso=(1.05, 1.04)), style="woman", paint=paint_mek, edges=["greyh", "alu"], art=mek_marks, wrinkles=2, waist=2.75, top="halter",
       face=dict(x=.345, y=.455, w=.42, h=.132, iris=.106, cant=.045, peak=.1, ny=-.05, nw=.225, bg=.112, bt=.066), colours=dict(skin="#5d3122", skin_l="#8c5238", lipf="#7c342e", hair="#d7d2cc"),
       ticks=[("arms", 100, 20, .16, "#28100c"), ("hands", 50, 60, .12, "#28100c"), ("legs", 60, 70, .17, "#28100c"), ("torso", 20, 75, .16, "#28100c"), ("face", 22, 80, .05, "#3c1711"), ("hair", 170, 84, .08, "#a39c98")], skirt=dict(clear=4.0, folds=9, rows=26, nth=192, hem=.05, style="hando_b"))

# ---------------------------------------------------------------- beadwork and cloth that lie on the body
def collar(rows, r=1.75, inner=.78, off=.32):
    """Strings of beads lying over the collarbones. rows: colours from the neck outwards."""
    keep = {}
    def d_(b, x, y, z): c = b.head["neck01"]; return np.sqrt((x / 1.04) ** 2 + (z - c[2] - .12) ** 2 + (1.15 * np.minimum(0, y - c[1] - .10)) ** 2)
    def sel(q): keep["b"] = q.b; y0 = q.b.head["neck01"][1]; d = d_(q.b, q.x, q.y, q.z); return (q.head < .3) & (d > inner - .10) & (d < r) & (q.y > y0 - 1.9) & (q.y < y0 + .45)
    def pt(a): u = np.clip((d_(keep["b"], *a.T) - inner) / (r - inner), 0, .999); return np.array([ID[c] for c in rows])[(u * len(rows)).astype(int)]
    return grown(sel, rows[-1], off=off, paint=pt, edges=tuple(dict.fromkeys(rows)), folds=0, drape=6, name="collar")
from inkedkit.draw import waist as waist_of
def bodice(col, edge, drop=1.15, trim=None):
    """A cloth wound round the chest under the arms, with a twisted top edge."""
    def sel(q): h = q.b.head; y0 = h["neck01"][1]; return (q.head + q.neck < .4) & (q.arm < .42) & (q.y < y0 - drop + .03 * q.noise + .10 * np.abs(q.x)) & (q.y > waist_of(q.b.kind) - .12)
    keep = {}
    def pt(a): y0 = keep.setdefault("y", body(keep["k"]).head["neck01"][1]) if "k" in keep else a[:, 1].max() + drop; t = y0 - drop - a[:, 1]; id = np.full(len(a), ID[col]); id[t < .26] = ID[edge]; w = a[:, 1] * .92 + .55 * a[:, 0]; id[(np.abs(((w / 1.5) % 1) - .5) < .055) & (t > .4)] = ID[trim or edge]; return id
    return grown(sel, col, off=.24, paint=pt, edges=(edge,) + ((trim,) if trim else ()), folds=60, tick="#3a0f12", drape=9, name="cloth")
def charm(side=1):
    """A string of cowries and red, white and blue beads over one shoulder and under the other arm."""
    n = np.array([.80, .60]); s_ = lambda x, y: (x * side + 1.75) * n[0] + (y - 6.6) * n[1]
    def sel(q): return (q.head + q.neck < .5) & (q.arm < .55) & (np.abs(s_(q.x, q.y)) < .17) & (q.y > 3.0)
    def pt(a): u = ((a[:, 0] * side * n[1] - a[:, 1] * n[0]) / .20); k = np.floor(u).astype(int) % 6; return np.array([ID[c] for c in ("shell", "madder", "shell", "bead", "shell", "leather_d")])[k]
    return grown(sel, "leather_d", off=.46, paint=pt, edges=("shell", "madder", "bead"), folds=0, drape=4, name="sash")
def shawl(col, edge, side=1):
    """A cloth knotted over one shoulder: how the old men wear theirs."""
    n = np.array([.74, .67]); s_ = lambda x, y, t: (x * side - .2) * n[0] + (y - t) * n[1]
    def sel(q): h = q.b.head; t = h["neck01"][1] - .55; return (q.head + q.neck < .45) & ((q.arm < .5) | (q.x * side > 0) & (q.along("upperarm01", "lowerarm01") < .35)) & ((q.y - t) * n[1] < (q.x * side + .55) * n[0] + .02 * q.noise) & (q.y > h["root"][1] + .4)
    return grown(sel, col, off=.22, folds=60, tick="#3a2c28", drape=9, name="cloth")
EARS = [dict(at=(1.0, -.34, .02), r=.24, col="alu", fat=1.3)]
STUD = [dict(at=(1.0, -.34, .02), r=.16, col="brass", fat=1.3)]
look("mekatilili", "mekatilili", wrap="hando", top=None, hoops=EARS, apron=hando_paint("madder"), clothes=[bodice("madder", "madder_d"), collar(["shell", "bead", "shell", "madder", "shell", "bead"], 1.62), charm()])
HANDO.add("mekatilili")
look("on_the_road", "mekatilili", wrap="hando", top=None, hoops=EARS, apron=hando_paint("madder"), clothes=[bodice("madder", "madder_d"), collar(["shell", "bead", "shell", "madder", "shell", "bead"], 1.62)]); HANDO.add("on_the_road")   # her string of beads stays behind in the cell

# ---------------------------------------------------------------- the women who dance with her
def paint_w(top=None, col="hair", band=None):
    def pt(D, A):
        R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); cropped(id, hd, hy, zz, x, n, top or 1.08, col, back=.95)
        if band: t = hy - .10 * zz; m = hd & (t > .80 + .008 * n) & (t < 1.02 + .008 * n); id[m] = ID[band]; id[m & (np.abs(t - .91) < .035)] = ID["shell"]
        bands(D, A, id, n, bangles(((.80, "alu"), (.85, "alu_d"), (.90, "alu")), ()) + SHIN); return id
    return pt
def woman(name, extra, col, cloth_, trim, sk="hando", band=None, haircol="hair", rows=("shell", "bead", "madder"), drop=1.15, **k):
    person(name, {**MOUTH, "macrodetails/african-female-young": 1, **extra}, **dict(dict(style="woman", colours=col, paint=paint_w(None, haircol, band), edges=[haircol, "alu"] + ([band, "shell"] if band else []), prop=dict(hand=1.22, foot=1.12, head=(1.18, 1.13, 1.16), neck=.3), waist=2.75, ticks=[("arms", 40, 20, .14, "#36150f"), ("legs", 30, 70, .15, "#36150f"), ("torso", 12, 75, .14, "#36150f"), ("hair", 110, 84, .08, "#4a3a40"), ("face", 6, 80, .04, "#44190f")], skirt=dict(clear=4.2, folds=8, rows=26, nth=192, hem=.05, style="wife_b")), **k))
    look(name, name, wrap=sk, top=None, hoops=STUD, apron=hando_paint(trim), clothes=[bodice(cloth_, cloth_ + "_d", drop), collar(list(rows), 1.35)]); HANDO.add(name)
woman("kadii", {"macrodetails/universal-female-young-averagemuscle-averageweight": 1., "head/head-round": .6, "head/head-square": .3, "nose/nose-scale-horiz-incr": .6, "mouth/mouth-scale-horiz-incr": .5, "chin/chin-width-incr": .3, "hip/hip-scale-horiz-incr": .4}, dict(skin="#7a4129", skin_l="#a96844", lipf="#8a3c34"), "indigo", "indigo", face=dict(x=.345, y=.470, w=.42, h=.150, iris=.114, cant=.03, bg=.115, bt=.052, ny=.0, nw=.205))
woman("sidi", {"macrodetails/universal-female-young-averagemuscle-minweight": .8, "head/head-diamond": .5, "head/head-oval": .4, **lr("cheek/*-cheek-bones-incr", 1), "nose/nose-hump-incr": .25, "chin/chin-height-incr": .25, "neck/neck-scale-vert-incr": .6}, dict(skin="#54291d", skin_l="#824a33", lipf="#6e2d29"), "marigold", "marigold", band="teal", rows=("marigold", "shell", "teal"), face=dict(x=.330, y=.490, w=.43, h=.142, iris=.112, cant=.08, bg=.125, bt=.045, ny=.02, nw=.18))
woman("mbeyu", {"macrodetails/african-female-young": .5, "macrodetails/african-female-old": .5, "macrodetails/universal-female-young-averagemuscle-maxweight": .5, "head/head-round": .7, "head/head-fat-incr": .3, **lr("cheek/*-cheek-volume-incr", .5), "nose/nose-scale-horiz-incr": .8, "chin/chin-width-incr": .4, "hip/hip-scale-horiz-incr": .6}, dict(skin="#8c4f33", skin_l="#b9764f", lipf="#92443a"), "teal", "teal", haircol="greyh_d", rows=("shell", "madder", "shell"), wrinkles=1, face=dict(x=.350, y=.470, w=.40, h=.130, iris=.106, cant=-.03, peak=-.1, bg=.115, bt=.055, ny=-.02, nw=.225))
woman("dama", {"macrodetails/african-female-young": 0, "macrodetails/african-female-child": 1., "head/head-round": .7, **lr("cheek/*-cheek-volume-incr", .7), "chin/chin-triangle": .2}, dict(skin="#6d3723", skin_l="#9b5a3b", lipf="#83392f"), "madder", "madder", drop=.95, rows=("shell", "madder"), prop=dict(hand=1.18, foot=1.16, head=(1.34, 1.26, 1.30), neck=.12, legs=.95), waist=None, skirt=dict(clear=3.2, folds=7, rows=22, nth=160, hem=.05, style="wife_b"), face=dict(x=.345, y=.425, w=.50, h=.190, iris=.146, cant=.05, bg=.115, bt=.044, ny=.02, nw=.165, top=.80))
Hando_small = {"dama": .55}

# ---------------------------------------------------------------- the men
def paint_m(top=1.0, col="hair", ring="alu"):
    def pt(D, A):
        R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); cropped(id, hd, hy, zz, x, n, top, col, back=.8); bands(D, A, id, n, [(5, "lowerarm01", "wrist", .84, .90, ring)]); return id
    return pt
def o_beard(R, hc):
    x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .02 * np.sin(R[:, 0] * 27 + R[:, 2] * 15); u = np.clip((z - .0) / .75, 0, 1); return (y < np.where(x < .27, -.72 + j, .10 - .85 * u ** 1.4 + j)) & (z > .36) & (y > -1.02 - .10 * z)
OLD = dict(style="old", ticks=[("arms", 120, 20, .18, "#2c100d"), ("hands", 60, 60, .12, "#2c100d"), ("legs", 60, 70, .2, "#2c100d"), ("face", 40, 80, .06, "#451a13"), ("torso", 44, 75, .2, "#2c100d")], skirt=dict(clear=1.6, folds=8, rows=22, hem=.05, style="man_b"))
person("katana", {**MOUTH, "mouth/mouth-scale-horiz-incr": .35, "macrodetails/african-male-old": 1, "macrodetails/universal-male-old-averagemuscle-minweight": .9, "head/head-rectangular": .7, "head/head-scale-vert-incr": .3, "chin/chin-height-incr": .5, **lr("cheek/*-cheek-bones-incr", .9), **lr("cheek/*-cheek-inner-decr", .8), "nose/nose-scale-horiz-incr": .5, "nose/nose-scale-vert-incr": .4, **lr("ears/*-ear-scale-incr", .7), "neck/neck-scale-vert-incr": .4}, prop=dict(hand=1.38, foot=1.28, head=(1.14, 1.22, 1.14), legs=.94, sink=.1), beard=o_beard, paint=lambda D, A: _oldpaint(D, A), edges=["greyh", "alu"], face=dict(x=.335, y=.465, w=.40, h=.120, iris=.094, cant=0., peak=.1, ny=-.195, nw=.225, bg=.105, bt=.085), colours=dict(skin="#6a3825", skin_l="#985d41", lip="#642e26"), **OLD)
def _oldpaint(D, A): R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); cropped(id, hd, hy, zz, x, n, 1.25, "greyh", back=1.1); i = np.where(hd)[0]; id[i[o_beard(R[i], D["hc"])]] = ID["greyh"]; bands(D, A, id, n, [(5, "lowerarm01", "wrist", .82, .90, "alu")]); return id
person("ngala", {**MOUTH, "mouth/mouth-scale-horiz-incr": .5, "macrodetails/african-male-old": 1, "macrodetails/universal-male-old-averagemuscle-averageweight": .9, "head/head-round": .7, "head/head-square": .2, "chin/chin-width-incr": .5, "nose/nose-scale-horiz-incr": .9, "nose/nose-volume-incr": .5, **lr("cheek/*-cheek-volume-incr", .4), **lr("ears/*-ear-wing-incr", .4)}, prop=dict(hand=1.40, foot=1.30, head=(1.24, 1.14, 1.18), legs=.90), paint=paint_m(1.18, "greyh_d"), edges=["greyh_d", "alu"], face=dict(x=.365, y=.470, w=.40, h=.130, iris=.096, cant=-.03, peak=-.1, ny=-.185, nw=.265, bg=.100, bt=.095), colours=dict(skin="#84492f", skin_l="#b1714c", lip="#78392d"), **OLD)
def man(name, extra, col, **k): person(name, {**MOUTH, "macrodetails/african-male-young": 1, "torso/torso-vshape-incr": .5, **lr("arms/*-lowerarm-muscle-incr", .3), **extra}, **dict(dict(paint=paint_m(1.02), edges=["hair", "alu"], colours=col, waist=2.5, ticks=[("torso", 60, 75, .2, "#2c100d"), ("arms", 110, 20, .18, "#2c100d"), ("hands", 36, 60, .12, "#2c100d"), ("legs", 110, 70, .2, "#2c100d"), ("face", 9, 80, .05, "#451a13"), ("hair", 130, 82, .09, "#4a3a40")], lines=both([(.12, 4.95), (.5, 4.78), (1.1, 4.92)], .7), skirt=dict(clear=3.6, folds=8, rows=20, hem=.05, style="man_b")), **k))
man("charo", {"macrodetails/universal-male-young-averagemuscle-averageweight": .9, "head/head-square": .5, "chin/chin-width-incr": .4, "nose/nose-scale-horiz-incr": .5, "mouth/mouth-scale-horiz-incr": .3}, dict(skin="#6b3825", skin_l="#9b5b3e", lip="#6c3028"), prop=dict(hand=1.32, foot=1.22, head=(1.16, 1.12, 1.14)), face=dict(x=.345, y=.455, w=.41, h=.140, iris=.106, cant=.03, bg=.095, bt=.074, nw=.215))
man("kazungu", {"macrodetails/african-male-young": .8, "macrodetails/african-male-child": .2, "macrodetails/universal-male-young-averagemuscle-minweight": .9, "head/head-oval": .6, "chin/chin-height-incr": .2, "nose/nose-scale-vert-incr": .3, "neck/neck-scale-vert-incr": .7, **lr("ears/*-ear-wing-incr", .5)}, dict(skin="#7f462c", skin_l="#ad6e49", lip="#7d3a2f"), prop=dict(hand=1.28, foot=1.2, head=(1.20, 1.18, 1.16)), face=dict(x=.340, y=.455, w=.44, h=.165, iris=.118, cant=.04, bg=.118, bt=.056, nw=.185))
look("katana", "katana", wrap="hando", top=None, clothes=[shawl("hando", "madder")]); look("ngala", "ngala", wrap="kaniki", top=None, clothes=[shawl("kaniki", "sand", -1)])
look("charo", "charo", wrap="sand", coat=("sand_d", .06, 4), top=None); look("kazungu", "kazungu", wrap="indigo", top=None)

# ---------------------------------------------------------------- the British officer and his askari
def paint_officer(D, A):
    """Sandy hair, short at the sides, thin on top, and a full moustache drawn by broad_moustache()."""
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); ax = np.abs(x); h = hd & (hy > 1.04 - .45 * np.clip((ax - .35) / .4, 0, 1) - 1.35 * sstep(-zz, .0, .7) + .02 * n); h |= hd & (np.abs(zz - .02) < .16) & (hy > -.10) & (ax > .5); h &= ~((ax > .84) & (hy < .75) & (zz > -.24)); id[h] = ID["hair"]; return id
def broad_moustache(pen):
    y, w = pen.mouth + .150, pen.mouthw
    for s in (-1, 1): pen.fill([(.01 * s, y + .085), (.40 * w * s, y + .100), (.95 * w * s, y + .010), (1.32 * w * s, y - .02), (1.42 * w * s, y + .03), (1.36 * w * s, y - .085), (1.02 * w * s, y - .125), (.45 * w * s, y - .070), (.01 * s, y - .045)], "hair")
person("officer", {"mouth/mouth-lowerlip-height-decr": .6, "mouth/mouth-lowerlip-volume-decr": .6, "mouth/mouth-upperlip-volume-decr": .7, "macrodetails/caucasian-male-young": .7, "macrodetails/caucasian-male-old": .3, "macrodetails/universal-male-young-averagemuscle-averageweight": 1, "head/head-round": .45, "head/head-rectangular": .35, "head/head-fat-incr": .35, "chin/chin-width-incr": .3, "chin/chin-height-decr": .2, "nose/nose-scale-vert-incr": .3, "nose/nose-volume-incr": .4, "nose/nose-point-up": .15, **lr("cheek/*-cheek-volume-incr", .45), **lr("ears/*-ear-wing-incr", .4)},
       prop=dict(hand=1.30, foot=1.22, head=(1.18, 1.13, 1.16), neck=.05, legs=1.0, torso=(1.04, 1.08)), paint=paint_officer, edges=["hair"], art=broad_moustache, face=dict(x=.330, y=.470, w=.37, h=.120, iris=.094, cant=-.04, peak=-.1, ny=-.170, nw=.180, bg=.095, bt=.066), colours=dict(skin="#e09a78", skin_l="#f6c3a0", lip="#b0614c", hair="#a8683a", iris="#5d7f8f"))
def askari(name, extra, col, **k): person(name, {**MOUTH, "macrodetails/african-male-young": 1, **extra}, **dict(dict(colours=col, edges=["hair"]), **k))
askari("askari1", {"macrodetails/universal-male-young-averagemuscle-averageweight": 1, "head/head-square": .6, "chin/chin-width-incr": .5, "nose/nose-scale-horiz-incr": .6, **lr("cheek/*-cheek-bones-incr", .5)}, dict(skin="#5c3121", skin_l="#8b5339", lip="#5e2a23"), prop=dict(hand=1.32, foot=1.24, head=(1.18, 1.12, 1.14)), face=dict(x=.350, y=.455, w=.39, h=.125, iris=.100, cant=0., bg=.088, bt=.085, nw=.225))
askari("askari2", {"macrodetails/universal-male-young-averagemuscle-minweight": .9, "head/head-oval": .7, "chin/chin-height-incr": .3, "nose/nose-scale-vert-incr": .4, "neck/neck-scale-vert-incr": .6, **lr("ears/*-ear-wing-incr", .6)}, dict(skin="#74422d", skin_l="#a2674a", lip="#6f3329"), prop=dict(hand=1.30, foot=1.24, head=(1.12, 1.18, 1.12)), face=dict(x=.330, y=.470, w=.41, h=.145, iris=.104, bg=.108, bt=.062, nw=.190))


# ---------------------------------------------------------------- uniforms
def jacket(a):
    """A white drill jacket: standing collar, five buttons, four pockets, a leather belt."""
    x, y, z = a[:, 0], a[:, 1], a[:, 2]; h = body("officer").head; top, hip = h["neck01"][1], h["root"][1]; f = z > .25; id = np.full(len(a), ID["drill"]); c = top - 2.0; b = hip + 1.15; id[y > top - .16 - .20 * f * np.clip(1 - np.abs(x), 0, 1)] = ID["drill_d"]
    for y1 in (c, b - .75): px = np.abs(np.abs(x) - 1.14); pk = f & (px < .56); id[pk & (y < y1 + .30) & (y > y1 - .10 - .10 * np.cos(px * 5))] = ID["drill_d"]
    for i in range(5): id[f & (np.hypot(x, y - (top - 1.0 - i * .98)) < .11)] = ID["brass"]
    id[np.abs(y - b) < .30] = ID["leather"]; id[f & (np.abs(x) < .34) & (np.abs(y - b) < .34)] = ID["brass"]; return id
def putty(kind, col, dk):
    """Puttees: a strip of cloth wound round the shin."""
    def pt(a): h = body(kind).head; t = np.where(a[:, 0] > 0, seg_t(a, h["lowerleg01.L"], h["foot.L"]), seg_t(a, h["lowerleg01.R"], h["foot.R"])); return np.where(((t * 9 + .5 * a[:, 0] * np.sign(a[:, 0])) % 1) < .16, ID[dk], ID[col])
    return grown(lambda r: (r.leg > .5) & (r.along("lowerleg01", "foot") > .06) & (r.along("lowerleg01", "foot") < .97), col, off=.13, paint=pt, edges=(dk,), folds=0, drape=4)
look("officer", "officer", skirt=False, top=None, clothes=[trousers("khaki_d", leg=.66, tick="#3a2c18"), putty("officer", "khaki_l", "khaki_d"), shirt("drill", sleeve=.96, hem=-.75, neck=.10, paint=jacket, edges=["drill_d", "leather", "brass"], tick="#7a6a4a")])
def jersey(kind):
    def pt(a): x, y, z = a.T; h = body(kind).head; b = h["root"][1] + 1.1; id = np.where(((y * 3.2) % 1) < .10, ID["navy_d"], ID["navy"]); id[np.abs(y - b) < .36] = ID["leather"]; id[(z > .2) & (np.abs(x) < .34) & (np.abs(y - b) < .36)] = ID["brass"]; id[(z > .2) & (np.abs(np.abs(x) - 1.2) < .46) & (np.abs(y - b + .12) < .56)] = ID["leather"]; id[(z > .2) & (np.abs(np.abs(x) - 1.2) < .46) & (np.abs(y - b - .10) < .045)] = ID["leather_d"]; return id
    return pt
def trooper(n): look(n, n, skirt=False, top=None, clothes=[trousers("shorts", leg=.44, tick="#5a4522"), putty(n, "navy", "navy_d"), shirt("navy", sleeve=.95, hem=-.35, neck=.15, paint=jersey(n), edges=["leather", "leather_d", "brass"], tick="#0f1530")])
trooper("askari1"); trooper("askari2")
