"""Who is in the story: 1904 runners, trainers and officials, drawn as caricatures. No face is copied from a photograph."""
from garb import *
from garb import _skull, _eye3

for n, c in dict(vest_c="#f3e7cf", vest_cd="#d3c1a0", sash="#eab52e", sash_d="#b87a1c", hickhair="#7d2f16", hickhair_d="#4e1a10", cobalt="#2450a8", cobalt_d="#16306e", mustard="#e9b53a", mustard_d="#a8731f", stripe="#2c5fb5", plaid="#c4302b", plaid_b="#2c58a6", plaid_c="#f2e2c2", slacks="#5b4636", slacks_d="#33251f", shorts="#33405f", shorts_w="#ece2cc", bandr="#c9302a", mint="#3f9a6b", orange="#dd7a2c", plum="#7a3d72", sky_s="#5fa9d2",
                 coat_c="#efe4cb", coat_cd="#c9b793", duster="#c2a172", duster_d="#8b6d44", shoe="#5a2f1e", shoe_d="#2f1914", sock="#ece2cc", beretb="#2a4fa0", beretd="#182f68", sickskin="#9aa79a").items(): colour(n, c)
DARK.update(cobalt="cobalt_d", coat_c="coat_cd", duster="duster_d"); TICKC.update(cobalt="#0f2454", coat_c="#a08c68", duster="#6a5130", slacks="#22160f")
LIPS = THIN
YOUNG, OLD = CAU + "young", CAU + "old"

# ---------------------------------------------------------------- the runners
def big_tache(pen):
    """Hicks's moustache: dark, bushy, hanging past the corners of his mouth."""
    y, w = pen.mouth + .12, pen.mouthw
    for s in (-1, 1): P = [(0, y + .13), (.5 * w * s, y + .19), (1.1 * w * s, y + .10), (1.62 * w * s, y - .12), (1.85 * w * s, y - .42), (1.60 * w * s, y - .36), (1.45 * w * s, y - .52), (1.24 * w * s, y - .28), (1.0 * w * s, y - .20), (.72 * w * s, y - .06), (.35 * w * s, y - .06), (0, y - .02)]; pen.fill(P, "tache"); pen.line(P[1:-1], .6, t=4); [pen.line([(a * w * s, y + .10 - .05 * a), ((a + .20) * w * s, y - .05 - .16 * a)], .45, col=bgr("#7d5a4a"), t=4) for a in (.25, .55, .85, 1.15)]
colour("tache", "#2e1614")
HICKS = dict(size=1.20, shape={**LIPS, YOUNG: .65, OLD: .35, UNI + "young-averagemuscle-minweight": 1., "head/head-oval": .5, "head/head-scale-vert-incr": .9, "head/head-fat-decr": .7, "chin/chin-width-decr": .4, "chin/chin-height-incr": .3, "nose/nose-scale-vert-incr": .8, "nose/nose-scale-horiz-decr": .5, "nose/nose-hump-incr": .4, **lr("cheek/*-cheek-inner-decr", 1.), **lr("cheek/*-cheek-bones-incr", .9), "neck/neck-scale-horiz-decr": .5},
              prop=dict(hand=1.36, foot=1.26, head=(1.10, 1.26, 1.12), legs=1.06, neck=.40), art=big_tache, hair=1.10, wrinkles=2, waist=2.6, colours=dict(skin("#e0a07c", "#f3c3a0", "#a4584a"), hair="#7d2f16"), ticks=T_(12), face=dict(x=.330, y=.480, w=.44, h=.180, iris=.098, bg=.120, bt=.070, ny=-.18, nw=.175))
person("hicks", **HICKS)
person("hicks_grey", **dict(HICKS, colours=dict(skin("#a7b09a", "#c9cfb8", "#6f7468"), skin_d="#5b6459", hair="#7d2f16")))                        # after the second dose
person("lorz", size=1.20, shape={**LIPS, YOUNG: 1., UNI + "young-maxmuscle-averageweight": 1., "head/head-square": 1., "chin/chin-width-incr": 1., "chin/chin-bones-incr": .9, "chin/chin-height-incr": .4, "nose/nose-volume-incr": .8, "nose/nose-scale-horiz-incr": .7, "nose/nose-point-up": .3, "neck/neck-scale-horiz-incr": .8, **lr("ears/*-ear-wing-incr", .6)},
       prop=dict(hand=1.46, foot=1.28, head=(1.28, 1.10, 1.18), legs=.96, torso=(1.08, 1.04)), beard=stubble, hair=.98, edges=["hair"], waist=2.6, colours=dict(skin("#dd9468", "#f2b890", "#a65240"), hair="#4a2416", beard="#b57858"), ticks=T_(8), face=dict(x=.350, y=.450, w=.40, h=.140, iris=.100, bg=.085, bt=.100, ny=-.10, nw=.25))
person("carvajal", size=1.20, shape={**LIPS, YOUNG: .8, "macrodetails/african-male-young": .2, UNI + "young-averagemuscle-minweight": 1., "head/head-diamond": .7, "head/head-round": .3, "nose/nose-hump-incr": .7, "nose/nose-volume-incr": .5, "nose/nose-point-down": .4, "chin/chin-prominent-incr": .7, "chin/chin-triangle": .4, **lr("cheek/*-cheek-bones-incr", 1.), **lr("ears/*-ear-wing-incr", 1.)},
       prop=dict(hand=1.36, foot=1.26, head=(1.18, 1.14, 1.14), legs=.92, neck=.05), beard=stubble, hair=1.0, edges=["hair"], waist=2.6, colours=dict(skin("#bf7a4c", "#dc9f6e", "#8a4434"), hair="#1d1418", beard="#94573a"), ticks=T_(10), face=dict(x=.335, y=.465, w=.44, h=.160, iris=.108, cant=.03, bg=.110, bt=.080, ny=-.15, nw=.215))
person("lentau", size=1.16, shape={**LIPS, "macrodetails/african-male-young": 1., UNI + "young-averagemuscle-minweight": 1., "head/head-oval": .8, **lr("cheek/*-cheek-bones-incr", .7), "chin/chin-triangle": .3}, prop=dict(hand=1.34, foot=1.24, head=(1.12, 1.18, 1.12), legs=1.06, neck=.25), hair=1.02, waist=2.65, colours=skin("#7a4530", "#9c6242", "#5f2c26"), ticks=T_(6), face=dict(x=.335, y=.470, w=.44, h=.165, iris=.108, bg=.110, bt=.065))
person("run1", size=1.16, shape={**LIPS, YOUNG: 1., UNI + "young-averagemuscle-averageweight": 1., "head/head-round": .5, "nose/nose-point-up": .5, **lr("cheek/*-cheek-volume-incr", .5)}, prop=dict(hand=1.34, foot=1.26, head=(1.18, 1.14, 1.14), legs=.98), art=moustache("bushy", "sandy"), hair=1.0, waist=2.6, colours=dict(skin("#e3a27a", "#f7c6a0", "#ae5e4a"), hair="#c79a55"), ticks=T_(6), face=dict(x=.340, y=.460, w=.42, h=.155, iris=.104, bg=.105, bt=.075))
person("run2", size=1.14, shape={**LIPS, YOUNG: 1., UNI + "young-minmuscle-minweight": 1., "head/head-rectangular": .6, "head/head-scale-vert-incr": .6, "nose/nose-scale-vert-incr": .7, "neck/neck-scale-vert-incr": .8, **lr("ears/*-ear-wing-incr", 1.)}, prop=dict(hand=1.36, foot=1.30, head=(1.10, 1.24, 1.12), legs=1.10, neck=.4), hair=1.0, waist=2.65, colours=dict(skin("#ecb48e", "#fad2b0", "#b5684f"), hair="#b1552a"), ticks=T_(6), face=dict(x=.325, y=.475, w=.42, h=.165, iris=.100, bg=.120, bt=.055))
person("run3", size=1.18, shape={**LIPS, YOUNG: .5, OLD: .5, UNI + "young-averagemuscle-maxweight": 1., "head/head-square": .5, "head/head-round": .5, "nose/nose-volume-incr": .8, "chin/chin-width-incr": .6, "neck/neck-double-incr": .4}, prop=dict(hand=1.40, foot=1.26, head=(1.26, 1.14, 1.20), legs=.86), art=moustache("waxed"), hair=1.0, waist=2.5, colours=dict(skin("#cf7f5c", "#e9a27c", "#97483a"), hair="#2b1c1a"), ticks=T_(8), face=dict(x=.345, y=.455, w=.38, h=.130, iris=.096, bg=.090, bt=.100))

# ---------------------------------------------------------------- the men in charge
person("lucas", size=1.16, shape={**LIPS, YOUNG: .55, OLD: .45, UNI + "young-averagemuscle-minweight": 1., "head/head-rectangular": .8, "head/head-scale-vert-incr": 1., "nose/nose-scale-depth-incr": .9, "nose/nose-scale-vert-incr": .8, "nose/nose-point-down": .7, "chin/chin-height-incr": .7, "chin/chin-triangle": .7, **lr("cheek/*-cheek-inner-decr", .7), "neck/neck-scale-vert-incr": .5},
       prop=dict(hand=1.36, foot=1.22, head=(1.06, 1.30, 1.14), legs=1.10, neck=.25), hair=1.0, wrinkles=1, waist=2.7, colours=dict(skin("#dfa27c", "#f3c4a0", "#a45a48"), hair="#5b3a26"), ticks=T_(8), face=dict(x=.315, y=.480, w=.39, h=.125, iris=.094, cant=.04, bg=.090, bt=.070, ny=-.20, nw=.18))
person("train2", size=1.18, shape={**LIPS, YOUNG: .4, OLD: .6, UNI + "young-averagemuscle-maxweight": 1., "head/head-round": .9, "head/head-fat-incr": .5, "nose/nose-volume-incr": 1., "nose/nose-scale-horiz-incr": .6, "chin/chin-width-incr": .6, **lr("cheek/*-cheek-volume-incr", .8)},
       prop=dict(hand=1.46, foot=1.24, head=(1.30, 1.10, 1.20), legs=.84, torso=(1.06, 1.08)), art=moustache("bushy"), hair=1.0, waist=2.55, colours=dict(skin("#cf7a58", "#eba27c", "#96463a"), hair="#211820"), ticks=T_(8), face=dict(x=.345, y=.455, w=.37, h=.120, iris=.096, bg=.085, bt=.110, ny=-.10, nw=.24))
def chops(R, hc): x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .03 * np.sin(R[:, 1] * 37 + R[:, 2] * 21); return (y < .42) & (z > -.12) & (y > -1.3) & (x > .50 + j) & (z < .80 + j)
person("judge", size=1.18, shape={**LIPS, OLD: .9, YOUNG: .1, UNI + "old-averagemuscle-averageweight": .8, "head/head-square": .7, "nose/nose-hump-incr": .7, "nose/nose-volume-incr": .6, "chin/chin-width-incr": .8, **lr("cheek/*-cheek-volume-incr", .5)},
       prop=dict(hand=1.36, foot=1.22, head=(1.22, 1.20, 1.18), legs=.94, torso=(1.10, 1.08)), style="old", art=moustache("walrus", "greyhair"), beard=chops, hair=1.0, wrinkles=2, edges=["hair", "beard"], waist=2.6, colours=dict(skin("#d6886a", "#eeab8a", "#9b4c3e"), hair="#a7a2a5", beard="#a7a2a5"), ticks=T_(8), face=dict(x=.33, y=.455, w=.38, h=.120, iris=.094, cant=-.02, bg=.090, bt=.115, ny=-.17, nw=.215))
person("starter", size=1.16, shape={**LIPS, YOUNG: .8, OLD: .2, UNI + "young-averagemuscle-averageweight": 1., "head/head-oval": .5, "nose/nose-scale-horiz-incr": .4, "nose/nose-point-up": .6, "chin/chin-prominent-decr": .6, **lr("ears/*-ear-wing-incr", 1.)}, prop=dict(hand=1.36, foot=1.24, head=(1.16, 1.18, 1.14), legs=1.0), art=moustache("waxed", "ginger"), hair=1.0, waist=2.6, colours=dict(skin("#e5a681", "#f8cba8", "#b0604c"), hair="#b1552a"), ticks=T_(6), face=dict(x=.335, y=.465, w=.42, h=.150, iris=.100, bg=.110, bt=.065))
def tufty(R, hc): x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .06 * np.sin(R[:, 1] * 31 + R[:, 2] * 23); return (z < np.where(y > .25, .82 - .55 * np.clip(y - .5, 0, 1), -.15) + j) & (y > -.9) & (y < 1.28 + j) & (x + np.clip(-z, 0, 2) * .9 > .86)
person("doctor", size=1.18, shape={**LIPS, OLD: 1., UNI + "old-minmuscle-minweight": 1., "head/head-oval": .7, "nose/nose-scale-depth-incr": .7, "nose/nose-volume-incr": .4, "chin/chin-triangle": .6, **lr("cheek/*-cheek-inner-decr", .7), **lr("ears/*-ear-scale-incr", .8)}, prop=dict(hand=1.38, foot=1.20, head=(1.18, 1.20, 1.18), legs=.94, neck=.1), style="old", hair=None, beard=tufty, edges=["beard"], waist=2.6, wrinkles=2, colours=dict(skin("#e2a783", "#f5caa8", "#a85e4c"), beard="#c9c4c4"), ticks=T_(10), face=dict(x=.325, y=.465, w=.42, h=.150, iris=.096, bg=.10, bt=.08, ny=-.18, nw=.20))
person("driver", size=1.16, shape={**LIPS, YOUNG: 1., UNI + "young-averagemuscle-averageweight": 1., "head/head-square": .6, "chin/chin-width-incr": .6, "nose/nose-hump-incr": .4}, prop=dict(hand=1.36, foot=1.24, head=(1.16, 1.14, 1.14), legs=1.0), art=moustache("tooth"), hair=1.0, waist=2.6, colours=skin("#d38a62", "#eab088", "#9b4f3e"), ticks=T_(6), face=dict(x=.335, y=.455, w=.39, h=.125, iris=.098, bg=.085, bt=.09))

# ---------------------------------------------------------------- what they wear
def singlet(kind, base, trim=None, how="plain", sleeve=.0):
    def paint(a):
        x, y, z = a[:, 0], a[:, 1], a[:, 2]; h = body(kind).head; top, hip = h["neck01"][1], h["root"][1]; id = np.full(len(a), ID[base])
        if how == "sashes":                                                        # Hicks: two gold sashes meeting in a V
            u = (y - hip - .3) / (top - hip); id[np.abs(np.abs(x) - 1.5 * np.clip(u, 0, 2)) < .24] = ID[trim]; id[(np.abs(np.abs(x) - 1.5 * np.clip(u, 0, 2) - .20) < .05)] = ID["sash_d"]
        elif how == "stripes": id[((y - hip) / .95) % 1 < .48] = ID[trim]
        elif how == "band": id[np.abs(y - (hip + 3.0)) < .50] = ID[trim]
        elif how == "sash1": id[np.abs((y - hip - 3.0) - .95 * x) < .55] = ID[trim]
        elif how == "trim": id[(y > top - .35) | (np.abs(x) > 1.75) & (y > hip + 3.6) | (y < hip - .05)] = ID[trim]
        elif how == "half": id[x > 0] = ID[trim]
        return id
    return shirt(base, sleeve=sleeve, hem=-.30, neck=.62, paint=paint, edges=[e for e in (trim, "sash_d" if how == "sashes" else None) if e], tick="#8a7350", off=.20)
def runner(name, kind, top, legs="shorts_w", leg=.42, boot="shoe", sock="sock"): look(name, kind, skirt=False, top=None, clothes=[trousers(legs, leg=leg, off=.26, tick="#8a7a5c" if legs == "shorts_w" else "#161d30"), grown(lambda r: (r.leg > .5) & (r.along("upperleg01", "foot") > .86), sock, off=.05, folds=0), shoes(boot, top=.93, off=.12), top]); SHOE[name] = boot
SHOE = {}
for k in ("hicks", "hicks_grey"): runner(k, k, singlet(k, "vest_c", "sash", "sashes"), "shorts")
runner("lorz", "lorz", singlet("lorz", "vest_c", "stripe", "stripes", .34), "shorts")
runner("lentau", "lentau", singlet("lentau", "vest_c", "bandr", "trim"), "shorts_w", boot="shoe_d")
runner("run1a", "run1", singlet("run1", "bandr", "vest_c", "band"), "shorts_w"); runner("run1b", "run1", singlet("run1", "sky_s", "vest_c", "trim", .3), "shorts")
runner("run2a", "run2", singlet("run2", "mint", "mustard", "sash1"), "shorts_w"); runner("run2b", "run2", singlet("run2", "vest_c", "plum", "half"), "shorts")
runner("run3a", "run3", singlet("run3", "orange", "cobalt_d", "band", .3), "shorts"); runner("run3b", "run3", singlet("run3", "vest_c", "bandr", "stripes", .3), "shorts_w")
def plaid(a):
    x, y, z = a[:, 0], a[:, 1], a[:, 2]; s = np.where(np.abs(x) > 2.0, x * .75 + z * .3, x + z * .35); id = np.full(len(a), ID["plaid"]); id[np.abs((s / 1.35) % 1 - .5) < .15] = ID["plaid_b"]; id[np.abs((y / 1.35) % 1 - .5) < .15] = ID["plaid_b"]; id[np.abs((y / 1.35 + .5) % 1 - .5) < .055] = ID["plaid_c"]; id[np.abs((s / 1.35 + .5) % 1 - .5) < .045] = ID["plaid_c"]; return id
def street(name, leg):
    fray = lambda r: (r.arm < .3) & (r.y < r.b.head["root"][1] + .5) & ((r.leg < .5) | (r.along("upperleg01", "foot") < leg + (.012 if leg < .9 else .01) * r.noise))
    look(name, "carvajal", skirt=False, top=None, clothes=[grown(fray, "slacks", off=.24, tick="#22160f", folds=50), grown(lambda r: (r.leg > .5) & (r.along("upperleg01", "foot") > .86), "sock", off=.05, folds=0), shoes("shoe_d", top=.92, off=.12), shirt("plaid", sleeve=.94, hem=-.25, neck=.40, paint=plaid, edges=["plaid_b", "plaid_c"], tick="#5d1216", off=.24)]); SHOE[name] = "shoe_d"
street("carvajal", .955); street("carvajal_cut", .47)
look("thrower", "run3", skirt=False, top=None, clothes=[trousers("linen", leg=.955, off=.24, tick="#8a7a5c"), shoes("shoe_d", top=.92, off=.12), singlet("run3", "cobalt", "vest_c", "band", .42)]); SHOE["thrower"] = "shoe_d"      # a field athlete, not one of the marathon men
def outfit(name, kind, col, *extra, legs=None, boot="ink_b", neckwear=True, **k):
    look(name, kind, skirt=False, wrap=col, top=None, clothes=[pants(legs or col), shoes(boot, top=.90, off=.12), suit(kind, col, **k)] + ([collar()] if neckwear else []) + list(extra)); SHOE[name] = boot
outfit("lucas", "lucas", "cobalt", vest="mustard", tie="wine", lapel="cobalt_d", legs="camel")
outfit("train2", "train2", "teal", vest="wine", tie="ink_b", lapel="teal_d", legs="coal")
outfit("judge", "judge", "coal", vest="linen", tie="wine", square="linen", lapel="coal_d")
outfit("starter", "starter", "linen", vest=None, tie="scarlet", stripe="stripe", lapel="linen_d", legs="linen")
outfit("host", "run1", "brown", vest="camel", tie="moss", lapel="brown_d")
outfit("doctor", "doctor", "coat_c", vest="pearl", tie="navy", lapel="coat_cd", legs="coal")
outfit("driver", "driver", "duster", plain=True, buttons="ink_b", neckwear=False, legs="brown")
outfit("clerk", "run2", "navy", vest="camel", tie="scarlet", lapel="navy_d")

# ---------------------------------------------------------------- what is always on their heads
HATS = dict(lucas=("bowler", "mustard", "mustard_d"), train2=("bowler", "ink_b", "scarlet"), judge=("top", "felt", "scarlet"), starter=("boater", "straw", "scarlet"), host=("boater", "straw", "navy"), driver=("cap", "duster", "duster_d"), clerk=("bowler", "brown_d", "brown"))
def spikes(p, t=0., wind=0.):
    """Hicks's wild tufts of hair."""
    hs = prep(p.b.kind)["hs"]; o = []; h0 = _skull(p.b.kind)[1] / hs + .92
    for i, (a, l, z, w) in enumerate(((-102, .75, .00, .26), (-76, .95, -.10, .28), (-54, 1.15, .12, .29), (-31, 1.30, -.02, .29), (-9, 1.10, .20, .28), (12, 1.42, -.05, .29), (34, 1.12, .14, .29), (57, 1.24, -.06, .29), (80, .92, .08, .28), (104, .70, .00, .25), (-24, 1.1, -.62, .30), (24, 1.15, -.66, .30), (1, .55, .50, .24), (-40, .5, .46, .22), (40, .52, .46, .22))):
        r = math.radians(a + 5 * math.sin(t * 9 + i * 1.7) * (.35 + wind)); d = np.array([math.sin(r), math.cos(r), 0]); b = np.array([.92 * d[0], .62 + (h0 - .80) * d[1], z]); n = np.array([d[1], -d[0], 0]) * (.20 if i % 2 else -.20); L = l * .80
        P = [b - d * .25, b + d * .15, b + d * (L * .5 + .1) + n * .6, b + d * (L + .1) + n * 1.6 + [0, 0, -.30 * L * (1 + wind)]]; P = catmull(np.array(P), 5); u = np.linspace(0, 1, len(P)); o.append(tube([p.at("head", q * hs) for q in P], hs * w * (1 - u ** 1.7) + .015, "hickhair", "horn", 10))
    return o
def quiff(p):
    """Lorz's thick slicked-back hair, piled up at the front."""
    hs = prep(p.b.kind)["hs"]; sx, need, sz, zo, y0 = _skull(p.b.kind); n = 30; th = np.linspace(0, 2 * np.pi, n, endpoint=False); V, Q = [], []
    for r, h in ((.84, .0), (.93, .14), (.97, .36), (.93, .62), (.78, .84), (.50, .97), (.02, 1.02)): f = h; V.append(np.c_[np.sin(th) * r, h * (need / 1.0 + .55 + .30 * np.cos(th) * (r / .97)), np.cos(th) * r * 1.02 + .22 * f])
    for j in range(6): Q += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    V = np.vstack(V) * [sx * .90, 1, sz * .98] + [0, y0 + .98, zo]; m = Mesh(np.array([p.at("head", v) for v in V]), tris(Q), np.full(2 * len(Q), ID["hairlorz"]), "hat"); m.A = V; m.paint = lambda a: np.where(np.abs(((np.abs(a[:, 0]) * 1.9 + .18 * a[:, 2]) % 1) - .5) < .06, ID["hairlorz_l"], ID["hairlorz"]); return [m]
colour("hairlorz", "#4a2416"); colour("hairlorz_l", "#7a4630")
def beret(p=None, at=(0, 0, 0), R=np.eye(3), k=1.2, slip=0., up=0., tilt=0.):
    """A soft blue beret pulled over to one side."""
    n = 44; th = np.linspace(0, 2 * np.pi, n, endpoint=False); prof = [(.86, .00), (.92, .06), (1.18, .16), (1.34, .32), (1.26, .50), (.92, .62), (.45, .67), (.01, .68)]; V, Q = [], []
    for r, h in prof: f = np.clip(h / .4, 0, 1); V.append(np.c_[np.sin(th) * .97 * r + .30 * f, h - .20 * f * np.sin(th) * r + .02 * np.sin(3 * th), np.cos(th) * 1.08 * r - .06 * f])
    for j in range(len(prof) - 1): Q += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    V = np.vstack(V); stem = np.array([(.30, .66, -.06), (.32, .80, -.05), (.38, .92, -.02)])
    if p is not None: sx, need, sz, zo, y0 = _skull(p.b.kind); Rh = p.Rg["head"] @ euler(-7 + tilt, 0, 5 + slip); f = lambda q: (np.asarray(q) * [sx * .87, 1.15, sz * .87] + [0, y0 + 1.0 + up, zo]) @ Rh.T + p.P["head"]
    else: f = lambda q: k * np.asarray(q) @ np.asarray(R).T + np.asarray(at, float)
    m = Mesh(f(V), tris(Q), np.full(2 * len(Q), ID["beretb"]), "hat"); m.A = V; m.paint = lambda a: np.where(a[:, 1] < .075, ID["beretd"], ID["beretb"]); m.edges = [ID["beretd"]]; return [m, tube(f(stem), .07, "beretd", "ring", 8)]
def headband(p, col="bandr"):
    hs = prep(p.b.kind)["hs"]; sx, need, sz, zo, y0 = _skull(p.b.kind); th = np.linspace(0, 2 * np.pi, 49); P = [p.at("head", (math.sin(t) * sx * .87, y0 + 1.06 + .05 * math.cos(t), math.cos(t) * sz * .95 + zo)) for t in th]; return [tube(P, .15 * hs, col, "ring", 8, cap=False)]
def goggles(p, up=True):
    k = p.b.kind; hs = prep(k)["hs"]; o = []; e = [_eye3(k, s) for s in (-1, 1)]; dy = .52 * hs if up else 0
    for s, c in zip((-1, 1), e):
        c = np.array([c[0], c[1] + dy, c[2] + (.20 if up else .16) * hs]); th = np.linspace(0, 2 * np.pi, 25); o.append(tube([p.at("head", c + [.26 * hs * math.cos(t), .20 * hs * math.sin(t), 0]) for t in th], .06 * hs, "brass", "ring", 7, cap=False))
    return o

class Who(Fig):
    """A Fig that dresses itself: hat, hair, glasses, shoes. Lit mostly from the front, so a brim shades the brow and not the face."""
    def __init__(s, look, a, ex=None, t=0., hatted=True, tip=(0, 0, 0), extra=(), shod=True, wind=0., **k):
        a.done(); p = a.p; kind = LOOKS[look]["kind"]; e = list(extra)
        if hatted and look in HATS: e += hat(p, *HATS[look], tip=tuple(np.add(tip, (-4, 0, 0))))
        if hatted and look.startswith("carvajal"): e += beret(p)
        if kind.startswith("hicks"): e += spikes(p, t, wind)
        if kind == "lorz": e += quiff(p)
        if look == "run1a": e += headband(p)
        if look == "doctor": e += glasses(p)
        if look == "driver": e += goggles(p)
        if shod: e += shoes3(p, SHOE[look])
        super().__init__(look, a, dict(dict(st=t), **(ex or {})), extra=e, **k)
    def draw(s, cam, *a, **k):
        old = s.sdir
        if old is None: s.sdir = nrm(nrm(cam.pos - s.p.P["head"]) * [1, 0, 1]) * 1.0 + np.array([0, .22, 0]) - .60 * cam.R[0]
        r = Fig.draw(s, cam, *a, **k); s.sdir = old; return r
