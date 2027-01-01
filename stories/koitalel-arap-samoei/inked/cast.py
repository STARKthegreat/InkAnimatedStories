"""Who is in the story. Bodies, faces and dress. What has a source and what is a design choice is in ../README.md."""
import functools
from inkedkit import *
from inkedkit.draw import BELTS
from inkedkit.people import lr
from inkedkit.mh import euler
from inkedkit.ink3d import Mesh, tris

for k, v in dict(fur="#2a2430", fur_l="#574c5c", furw="#efe6d2", darkhide="#7c3b26", darkhide_s="#5e2b20", redhide="#9c4327", redhide_s="#6f2c20", tanhide="#a8713e", tanhide_s="#70452a", ashhide="#8b7c6c", ashhide_s="#5f5248", twist="#5a2a1c", twist_l="#8a4527", brass="#dfae3c", brass_d="#a4742a",
                 khaki="#b59a63", khaki_d="#7b6740", khaki_l="#d2ba84", helm="#d8c498", helm_d="#a68f62", leather="#6f3a22", leather_d="#3d2019", navy="#2c3a63", navy_d="#1b2442", navy_l="#475a8c", shorts="#b8a06c", fez="#c0a56c", fez_d="#8f7748",
                 gun="#4a4652", gun_d="#26232c", stock="#7a4527", stock_d="#4c2a1c", iron="#59606f", iron_d="#2d3140", iron_l="#8a93a3", rust="#a4552f", tarw="#5a4334", grass_c="#5f8a3f", grass_d="#386038", paper="#efe5c9", canvas="#cdb98c", canvas_d="#8f7a55", smoke="#8d8794").items(): colour(k, v)
BELTS["warrior_n"] = (.7, "leather_d", "fringe"); BELTS["hide_n"] = (.55, "leather", "fringe")

MOUTH = {"mouth/mouth-lowerlip-height-decr": .6, "mouth/mouth-lowerlip-volume-decr": .45, "mouth/mouth-upperlip-volume-decr": .35}
def _head(D, A): R = A[:, :3]; hc = D["hc"]; x, y, z = R.T; return R, ring_noise(R), (A[:, 3] + A[:, 4]) > .5, y - hc[1], z - hc[2], x
def cropped(id, hd, hy, zz, x, n, top, col="hair", ear=.86, back=.85): e = (np.abs(x) > ear) & (hy < .75) & (zz > -.24); id[hd & ~e & (hy > top - back * sstep(-zz, -.7, .2) + .02 * n - .7 * sstep(-zz, .3, .8))] = ID[col]

# ---------------------------------------------------------------- Koitalel
def k_beard(R, hc):
    """A short full beard on the chin and under the jaw, no moustache."""
    x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .014 * np.sin(R[:, 0] * 29 + R[:, 2] * 17); u = np.clip((z - .05) / .70, 0, 1); cheek = .02 - .80 * u ** 1.6 + j
    return (y < np.where(x < .24, -.74 + j, np.minimum(cheek, -.30))) & (z > .16) & (y > -1.12 - .06 * z)
def paint_koitalel(D, A):
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); cropped(id, hd, hy, zz, x, n, 1.16, back=.90); i = np.where(hd)[0]; id[i[k_beard(R[i], D["hc"])]] = ID["beard"]
    bands(D, A, id, n, [(5, "lowerarm01", "wrist", .66, .72, "brass"), (5, "lowerarm01", "wrist", .74, .80, "brass_d"), (5, "lowerarm01", "wrist", .82, .88, "brass"), (5, "upperarm01", "lowerarm01", .55, .62, "furw"), (7, "lowerleg01", "foot", .84, .90, "leather")]); return id
def koitalel_marks(pen):
    """Tired, watchful eyes: a fold under each, and two lines between the brows."""
    F = pen.F; x, y, w = F["x"], F["y"], F["w"]
    for s in (-1, 1): pen.line([((x - .34 * w) * s, y - .120), ((x + .02 * w) * s, y - .165), ((x + .42 * w) * s, y - .120)], .7, t=8); pen.line([((pen.mouthw + .10) * s, pen.mouth + .20), ((pen.mouthw + .17) * s, pen.mouth + .04), ((pen.mouthw + .14) * s, pen.mouth - .10)], .7, t=8); pen.line([((x + .60 * w) * s, y + .03), ((x + .84 * w) * s, y + .07)], .5, t=6)
person("koitalel", {**MOUTH, "mouth/mouth-scale-horiz-incr": .35, "mouth/mouth-lowerlip-volume-decr": .9, "mouth/mouth-lowerlip-height-decr": .9, "mouth/mouth-upperlip-volume-decr": .8, "macrodetails/african-male-young": .72, "macrodetails/african-male-old": .28, "macrodetails/universal-male-young-averagemuscle-averageweight": .8, "torso/torso-vshape-incr": .7, "torso/torso-scale-horiz-incr": .3, "head/head-oval": .45, "head/head-rectangular": .55, "forehead/forehead-scale-vert-incr": .15, "forehead/forehead-nubian-incr": .3,
        "chin/chin-triangle": .35, "chin/chin-height-incr": .35, "chin/chin-prominent-incr": .35, **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", .7), "nose/nose-hump-incr": .55, "nose/nose-scale-vert-incr": .45, "nose/nose-scale-horiz-incr": .15, "nose/nose-point-down": .2, **lr("ears/*-ear-scale-incr", .4), "neck/neck-scale-vert-incr": .7, **lr("arms/*-lowerarm-muscle-incr", .5), **lr("arms/*-upperarm-shoulder-muscle-incr", .4)},
       size=1.10, prop=dict(hand=1.32, foot=1.22, head=(1.12, 1.17, 1.12), neck=.12, legs=1.03), paint=paint_koitalel, edges=["hair", "beard", "brass", "furw", "leather"], beard=k_beard, art=koitalel_marks, waist=2.5, wrinkles=2,
       face=dict(x=.330, y=.445, w=.43, h=.128, iris=.104, cant=.075, peak=.25, ny=-.185, nw=.185, bg=.105, bt=.074), colours=dict(skin="#6b3824", skin_l="#9a5c3c", lip="#5f2d23", hair="#19121a", beard="#241a20"),
       ticks=[("torso", 60, 75, .2, "#2c100d"), ("arms", 110, 20, .18, "#2c100d"), ("hands", 44, 60, .12, "#2c100d"), ("legs", 110, 70, .2, "#2c100d"), ("face", 20, 80, .05, "#451a13"), ("hair", 130, 80, .09, "#4a3a40"), ("beard", 90, 84, .10, "#5a464a")], skirt=dict(clear=3.0, folds=9, rows=24, hem=.06, style="hide_n"))

# ---------------------------------------------------------------- his father Kimnyole, and the elders
def o_beard(R, hc):
    x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .02 * np.sin(R[:, 0] * 27 + R[:, 2] * 15); u = np.clip((z - .0) / .75, 0, 1); return (y < np.where(x < .27, -.72 + j, .10 - .85 * u ** 1.4 + j)) & (z > .36) & (y > -1.02 - .10 * z)
def paint_old(D, A):
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); cropped(id, hd, hy, zz, x, n, 1.30, "cream_d", back=1.2); i = np.where(hd)[0]; id[i[o_beard(R[i], D["hc"])]] = ID["cream_d"]
    bands(D, A, id, n, [(5, "lowerarm01", "wrist", .76, .82, "iron"), (5, "lowerarm01", "wrist", .84, .90, "iron_d")]); return id
OLD = dict(style="old", paint=paint_old, edges=["cream_d", "iron"], beard=o_beard, ticks=[("arms", 120, 20, .18, "#2c100d"), ("hands", 60, 60, .12, "#2c100d"), ("legs", 60, 70, .2, "#2c100d"), ("face", 40, 80, .06, "#451a13"), ("torso", 44, 75, .2, "#2c100d")], skirt=dict(clear=1.5, folds=7, rows=22, hem=.06, style="hide_n"))
person("kimnyole", {**MOUTH, "mouth/mouth-scale-horiz-incr": .35, "macrodetails/african-male-old": 1, "macrodetails/universal-male-old-averagemuscle-minweight": .9, "head/head-oval": .7, "head/head-scale-vert-incr": .2, "head/head-age-incr": .5, "chin/chin-triangle": .4, **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", 1), "nose/nose-hump-incr": .6, "nose/nose-scale-vert-incr": .5, "nose/nose-scale-horiz-incr": .2, **lr("ears/*-ear-scale-incr", .8), "neck/neck-scale-vert-incr": .5},
       prop=dict(hand=1.40, foot=1.28, head=(1.14, 1.22, 1.14), legs=.92, sink=.15), **{**OLD, "face": dict(x=.335, y=.455, w=.40, h=.118, iris=.092, cant=.04, peak=.2, ny=-.205, nw=.195, bg=.105, bt=.085), "colours": dict(skin="#5e3324", skin_l="#8d583f", lip="#5e2b25", cream_d="#d9d2c6")})
person("elder_a", {**MOUTH, "mouth/mouth-scale-horiz-incr": .5, "macrodetails/african-male-old": 1, "macrodetails/universal-male-old-averagemuscle-averageweight": .9, "head/head-round": .7, "head/head-square": .2, "chin/chin-width-incr": .5, "nose/nose-scale-horiz-incr": .9, "nose/nose-volume-incr": .5, **lr("cheek/*-cheek-volume-incr", .4), **lr("ears/*-ear-wing-incr", .4)},
       prop=dict(hand=1.42, foot=1.32, head=(1.24, 1.14, 1.18), legs=.88), **{**OLD, "beard": None, "edges": ["cream_d", "iron"], "paint": lambda D, A: _elder_a(D, A), "face": dict(x=.365, y=.470, w=.40, h=.130, iris=.096, cant=-.03, peak=-.1, ny=-.185, nw=.265, bg=.100, bt=.095), "colours": dict(skin="#7d4830", skin_l="#aa6e4b", lip="#74372b", cream_d="#b9b0a6")})
def _elder_a(D, A): R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); cropped(id, hd, hy, zz, x, n, 1.12, "cream_d"); bands(D, A, id, n, [(5, "lowerarm01", "wrist", .80, .88, "brass")]); return id
person("elder_b", {**MOUTH, "macrodetails/african-male-old": .7, "macrodetails/african-male-young": .3, "macrodetails/universal-male-young-averagemuscle-minweight": .8, "head/head-rectangular": .8, "head/head-scale-vert-incr": .5, "chin/chin-height-incr": .7, "chin/chin-prominent-incr": .4, **lr("cheek/*-cheek-bones-incr", .8), "nose/nose-scale-vert-incr": .5, "nose/nose-hump-incr": .2, "neck/neck-scale-vert-incr": .8},
       prop=dict(hand=1.34, foot=1.24, head=(1.12, 1.20, 1.12), legs=1.0), **{**OLD, "face": dict(x=.325, y=.480, w=.39, h=.125, iris=.095, cant=.02, peak=0., ny=-.175, nw=.205, bg=.110, bt=.075), "colours": dict(skin="#824c33", skin_l="#b0724f", lip="#7a3b2f", cream_d="#7f746f")})

# ---------------------------------------------------------------- warriors: hair in small tags over the brow, the rest drawn back into a pigtail
def paint_young(D, A):
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); cropped(id, hd, hy, zz, x, n, 1.0, "twist", back=.75)
    bands(D, A, id, n, [(5, "upperarm01", "lowerarm01", .50, .60, "leather"), (5, "lowerarm01", "wrist", .84, .90, "brass"), (7, "lowerleg01", "foot", .22, .30, "leather"), (7, "lowerleg01", "foot", .86, .90, "brass")]); return id
def young(name, extra, col, **k):
    person(name, {**MOUTH, "macrodetails/african-male-young": 1, "torso/torso-vshape-incr": .6, "torso/torso-muscle-pectoral-incr": .3, **lr("arms/*-lowerarm-muscle-incr", .4), **lr("legs/*-lowerleg-muscle-incr", .4), **extra}, **dict(dict(paint=paint_young, edges=["twist", "leather", "brass"], colours=col, waist=2.5, skirt=dict(clear=4.6, style="warrior_n", folds=9, rows=20, hem=.07),
        ticks=[("torso", 70, 75, .2, "#2c100d"), ("arms", 120, 20, .18, "#2c100d"), ("hands", 36, 60, .12, "#2c100d"), ("legs", 130, 70, .2, "#2c100d"), ("face", 10, 80, .05, "#451a13"), ("hair", 130, 82, .12, "#2e130f")], lines=both([(.12, 4.95), (.5, 4.78), (1.1, 4.92)], .7) + both([(.15, 6.7), (.7, 6.75), (1.3, 6.9)], .6) + [("z", -1, [(0, 6.6), (.03, 5), (0, 2.6)], .6, "torso")]), **k))
young("nandi1", {"macrodetails/universal-male-young-averagemuscle-minweight": .9, "head/head-oval": .5, "head/head-diamond": .4, "chin/chin-height-incr": .2, **lr("cheek/*-cheek-bones-incr", 1), "nose/nose-scale-vert-incr": .4, "nose/nose-scale-horiz-decr": .2, "neck/neck-scale-vert-incr": .9}, dict(skin="#7a4229", skin_l="#aa6843", lip="#7a372c", hair="#5a2a1c"), prop=dict(hand=1.30, foot=1.22, head=(1.12, 1.14, 1.12), legs=1.05), face=dict(x=.330, y=.460, w=.42, h=.150, iris=.108, cant=.08, peak=.1, ny=-.160, nw=.175, bg=.110, bt=.058))
young("nandi2", {"macrodetails/universal-male-young-averagemuscle-averageweight": .9, "head/head-square": .5, "head/head-round": .3, "chin/chin-width-incr": .5, "nose/nose-scale-horiz-incr": .5, "mouth/mouth-scale-horiz-incr": .4, "neck/neck-scale-vert-incr": .5}, dict(skin="#643423", skin_l="#93583b", lip="#642c25", hair="#4a2219"), prop=dict(hand=1.34, foot=1.24, head=(1.18, 1.10, 1.14), legs=1.0), face=dict(x=.350, y=.450, w=.40, h=.135, iris=.102, cant=.03, peak=-.1, ny=-.150, nw=.220, bg=.090, bt=.080))
young("nandi3", {"macrodetails/universal-male-young-averagemuscle-minweight": .7, "head/head-round": .6, "chin/chin-height-decr": .4, "chin/chin-triangle": .3, "nose/nose-point-up": .4, **lr("cheek/*-cheek-volume-incr", .4), "neck/neck-scale-vert-incr": .7}, dict(skin="#8a5034", skin_l="#b97a53", lip="#844033", hair="#6a3320"), prop=dict(hand=1.28, foot=1.20, head=(1.20, 1.14, 1.18), legs=1.0), face=dict(x=.345, y=.450, w=.44, h=.170, iris=.120, cant=.04, peak=0., ny=-.150, nw=.180, bg=.120, bt=.052))

# ---------------------------------------------------------------- the captain and his askari
def thin_moustache(pen):
    y, w = pen.mouth + .150, pen.mouthw
    for s in (-1, 1): pen.fill([(.02 * s, y + .055), (.45 * w * s, y + .060), (1.00 * w * s, y - .035), (1.10 * w * s, y - .085), (.60 * w * s, y - .040), (.02 * s, y - .015)], "hair")
def paint_captain(D, A):
    """Short back and sides, parted on his left: the top swept over from the part, a skin-thin line where it parts."""
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); ax = np.abs(x); line = .90 + .14 * np.exp(-((x - .42) / .16) ** 2) - .16 * np.clip((ax - .45) / .3, 0, 1) + .02 * np.sin(x * 31); front = zz > -.05
    h = hd & np.where(front, hy > line, hy > -.55 - .5 * np.clip(-zz, 0, 1)); h |= hd & (np.abs(zz - .02) < .16) & (hy > -.02) & (ax > .5); h &= ~((ax > .84) & (hy < .75) & (zz > -.24)); h &= ~(hd & (np.abs(x - .42 - .05 * (hy - 1)) < .022) & (hy > .8) & (zz > -.25)); id[h] = ID["hair"]; return id
person("captain", {"mouth/mouth-lowerlip-height-decr": .8, "mouth/mouth-lowerlip-volume-decr": .8, "mouth/mouth-upperlip-volume-decr": .8, "macrodetails/caucasian-male-young": 1, "macrodetails/universal-male-young-averagemuscle-averageweight": .9, "torso/torso-vshape-incr": .6, "head/head-rectangular": .8, "head/head-oval": .2, "head/head-scale-vert-incr": .4, "chin/chin-height-incr": .5, "chin/chin-prominent-incr": .5, "chin/chin-width-decr": .2, "nose/nose-scale-vert-incr": .7, "nose/nose-hump-incr": .6, "nose/nose-scale-horiz-decr": .4, **lr("cheek/*-cheek-bones-incr", .8), **lr("cheek/*-cheek-inner-decr", .5), "neck/neck-scale-vert-incr": .4},
       prop=dict(hand=1.30, foot=1.22, head=(1.12, 1.17, 1.14), neck=.2, legs=1.05), paint=paint_captain, edges=["hair"], art=thin_moustache, face=dict(x=.320, y=.470, w=.38, h=.108, iris=.092, cant=.02, peak=-.2, ny=-.185, nw=.150, bg=.080, bt=.070), colours=dict(skin="#d99a74", skin_l="#f0bd98", lip="#a65f4a", hair="#3b2620", iris="#4a6a7c"))
def askari(name, extra, col, **k): person(name, {**MOUTH, "macrodetails/african-male-young": 1, **extra}, **dict(dict(colours=col, edges=["hair"]), **k))
askari("askari1", {"macrodetails/universal-male-young-averagemuscle-averageweight": 1, "head/head-square": .6, "chin/chin-width-incr": .5, "nose/nose-scale-horiz-incr": .6, **lr("cheek/*-cheek-bones-incr", .5)}, dict(skin="#5c3121", skin_l="#8b5339", lip="#5e2a23"), prop=dict(hand=1.32, foot=1.24, head=(1.18, 1.12, 1.14)), face=dict(x=.350, y=.455, w=.39, h=.125, iris=.100, cant=0., bg=.088, bt=.085, nw=.225))
askari("askari2", {"macrodetails/universal-male-young-averagemuscle-minweight": .9, "head/head-oval": .7, "chin/chin-height-incr": .3, "nose/nose-scale-vert-incr": .4, "neck/neck-scale-vert-incr": .6, **lr("ears/*-ear-wing-incr", .6)}, dict(skin="#74422d", skin_l="#a2674a", lip="#6f3329"), prop=dict(hand=1.30, foot=1.24, head=(1.12, 1.18, 1.12)), face=dict(x=.330, y=.470, w=.41, h=.145, iris=.104, bg=.108, bt=.062, nw=.190))

# ---------------------------------------------------------------- dress
def hidewrap(name, wrap, spot, amt, seed, **k): return dict(dict(wrap=wrap, coat=(spot, amt, seed)), **k)
EARS = [dict(at=(1.0, -.36, .02), r=.20, col="brass", fat=1.3), dict(at=(1.0, -.44, .02), r=.30, col="brass_d", fat=1.0)]
RING = [dict(at=(1.0, -.36, .03), r=.17, col="iron_l", fat=1.2)]
def furcape():
    """Monkey skin over both shoulders, open at the throat."""
    def sel(r): h = r.b.head; y0 = h["neck01"][1]; d = np.sqrt((r.x / 3.0) ** 2 + ((r.y - y0 + .15) / 2.5) ** 2 + ((r.z + .15) / 2.6) ** 2); return (r.head + r.neck < .42) & (d < 1 + .05 * r.noise) & ~((np.abs(r.x) < .55 + .34 * (y0 - r.y)) & (r.z > .3)) & (r.along("upperarm01", "lowerarm01") < .62)
    return grown(sel, "fur", off=lambda r: .30 + .05 * r.noise, folds=190, tick="#6e6276", drape=5, name="fleece", smooth=True)
look("koitalel", "koitalel", wrap="darkhide", top="shoulder", hoops=EARS, clothes=[furcape()])
look("kimnyole", "kimnyole", wrap="ashhide", coat=("ashhide_s", .16, 5), hoops=RING, clothes=[furcape()])
look("elder_a", "elder_a", wrap="tanhide", coat=("tanhide_s", .15, 8), hoops=RING); look("elder_b", "elder_b", wrap="redhide", coat=("redhide_s", .12, 3), hoops=EARS[:1])
look("nandi1", "nandi1", wrap="redhide", coat=("redhide_s", .10, 2), hoops=EARS[:1]); look("nandi2", "nandi2", wrap="tanhide", coat=("tanhide_s", .12, 6), hoops=RING); look("nandi3", "nandi3", wrap="redhide", coat=("tanhide_s", .16, 9), hoops=EARS[:1])
def tunic(a):
    x, y, z = a[:, 0], a[:, 1], a[:, 2]; h = body("captain").head; top, hip = h["neck01"][1], h["root"][1]; f = z > .25; id = np.full(len(a), ID["khaki"]); c = top - 2.0; b = hip + 1.15; id[y > top - .20 - .25 * f * np.clip(1 - np.abs(x), 0, 1)] = ID["khaki_d"]
    for y1 in (c, b - .75): px = np.abs(np.abs(x) - 1.14); pk = f & (px < .56); id[pk & (y < y1 + .12) & (y > y1 - .92)] = ID["khaki_l"]; id[pk & (y < y1 + .30) & (y > y1 - .10 - .10 * np.cos(px * 5))] = ID["khaki_d"]
    for i in range(5): id[f & (np.hypot(x, y - (top - 1.0 - i * .98)) < .12)] = ID["brass"]
    id[(np.abs((y - (top - .55)) + 1.02 * (x + 1.15) * np.where(z > 0, 1, .9)) < .27) & (y > b)] = ID["leather"]; id[np.abs(y - b) < .33] = ID["leather"]; id[f & (np.abs(x) < .38) & (np.abs(y - b) < .38)] = ID["brass"]; return id
def putty(kind, col, dk):
    """Puttees: a strip of cloth wound round the shin."""
    def pt(a): h = body(kind).head; t = np.where(a[:, 0] > 0, seg_t(a, h["lowerleg01.L"], h["foot.L"]), seg_t(a, h["lowerleg01.R"], h["foot.R"])); return np.where(((t * 9 + .5 * a[:, 0] * np.sign(a[:, 0])) % 1) < .16, ID[dk], ID[col])
    return grown(lambda r: (r.leg > .5) & (r.along("lowerleg01", "foot") > .06) & (r.along("lowerleg01", "foot") < .97), col, off=.13, paint=pt, edges=(dk,), folds=0, drape=4)
look("captain", "captain", skirt=False, top=None, clothes=[trousers("khaki_d", leg=.66, tick="#3a2c18"), putty("captain", "khaki_l", "khaki_d"), shirt("khaki", sleeve=.96, hem=-.75, neck=.10, paint=tunic, edges=["khaki_d", "khaki_l", "leather", "brass"], tick="#5a4522")])
def jersey(kind):
    def pt(a): x, y, z = a.T; h = body(kind).head; b = h["root"][1] + 1.1; id = np.where(((y * 3.2) % 1) < .10, ID["navy_d"], ID["navy"]); id[np.abs(y - b) < .36] = ID["leather"]; id[(z > .2) & (np.abs(x) < .34) & (np.abs(y - b) < .36)] = ID["brass"]; id[(z > .2) & (np.abs(np.abs(x) - 1.2) < .46) & (np.abs(y - b + .12) < .56)] = ID["leather"]; id[(z > .2) & (np.abs(np.abs(x) - 1.2) < .46) & (np.abs(y - b - .10) < .045)] = ID["leather_d"]; return id
    return pt
def trooper(n): look(n, n, skirt=False, top=None, clothes=[trousers("shorts", leg=.44, tick="#5a4522"), putty(n, "navy", "navy_d"), shirt("navy", sleeve=.95, hem=-.35, neck=.15, paint=jersey(n), edges=["leather", "leather_d", "brass"], tick="#0f1530")])
trooper("askari1"); trooper("askari2")
