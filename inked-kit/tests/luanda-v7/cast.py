"""The cast of Luanda Magere v7, written the way a story describes its cast to the kit. Numbers are the film's own."""
import numpy as np
from inkedkit import *
from inkedkit.people import lr

LUANDA_M = {"macrodetails/african-male-young": 1, "macrodetails/universal-male-young-maxmuscle-averageweight": 1,
    "torso/torso-vshape-incr": 1, "torso/torso-muscle-pectoral-incr": 1, "torso/torso-muscle-dorsi-incr": 1, "torso/torso-scale-horiz-incr": .6,
    "head/head-square": .8, "head/head-rectangular": .5, "chin/chin-width-incr": 1, "chin/chin-bones-incr": 1, "chin/chin-height-incr": 1, "chin/chin-prominent-incr": .6,
    "neck/neck-scale-horiz-incr": .7, "neck/neck-scale-depth-incr": .6,
    **lr("arms/*-upperarm-shoulder-muscle-incr", 1), **lr("arms/*-upperarm-muscle-incr", .8), **lr("arms/*-lowerarm-muscle-incr", 1),
    **lr("legs/*-lowerleg-muscle-incr", .8), **lr("cheek/*-cheek-bones-incr", 1), "nose/nose-scale-vert-incr": .3, "nose/nose-hump-incr": .4}
WARRIOR_M = {"macrodetails/african-male-young": 1, "macrodetails/universal-male-young-averagemuscle-minweight": .9,
    "torso/torso-vshape-incr": .4, "head/head-triangular": .25, "head/head-square": .3, "head/head-scale-vert-incr": .3, "chin/chin-prominent-incr": .7, "chin/chin-height-incr": .6,
    **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", .8), "nose/nose-hump-incr": 1, "nose/nose-scale-depth-incr": .8, "neck/neck-scale-vert-incr": .8}

BRIDE_M = {"macrodetails/african-female-young": 1, "macrodetails/universal-female-young-averagemuscle-minweight": .9, "head/head-oval": .7, "head/head-diamond": .15, "forehead/forehead-nubian-incr": .3, "chin/chin-triangle": .3, "chin/chin-width-decr": .2, "chin/chin-height-decr": .3,
    **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", .5), "nose/nose-hump-incr": .25, "neck/neck-scale-horiz-decr": .25, "hip/hip-scale-horiz-incr": .4, "buttocks/buttocks-volume-incr": .5, "torso/torso-scale-horiz-decr": .2}
ELDER_M = {"macrodetails/african-male-old": 1, "macrodetails/universal-male-old-averagemuscle-averageweight": 1, "head/head-round": .3, "head/head-square": .5, "head/head-age-incr": .6, "chin/chin-width-incr": .6, "chin/chin-height-incr": .5, "chin/chin-prominent-incr": .7,
    **lr("cheek/*-cheek-bones-incr", 1), **lr("cheek/*-cheek-inner-decr", 1), "nose/nose-hump-incr": .6, "nose/nose-scale-depth-incr": 1, "nose/nose-scale-horiz-incr": .8, "nose/nose-point-down": .7, "nose/nose-volume-incr": .8, **lr("ears/*-ear-scale-incr", 1), **lr("ears/*-ear-wing-incr", .8), "stomach/stomach-tone-decr": .5}
MAN_M = {"macrodetails/african-male-young": 1, "macrodetails/universal-male-young-averagemuscle-averageweight": 1, "head/head-round": .4, "head/head-scale-vert-incr": .15, "chin/chin-width-incr": .3, **lr("cheek/*-cheek-bones-incr", .6), "nose/nose-scale-horiz-incr": .5, **lr("ears/*-ear-wing-incr", .6)}
MORPHS = {"luanda": LUANDA_M, "warrior": WARRIOR_M, "bride": BRIDE_M, "elder": ELDER_M, "man": MAN_M}
# cartoon proportions: hands, feet, head (x, y, z), leg length, neck length, torso width and depth
PROP = {"luanda": dict(hand=1.38, foot=1.25, head=(.98, 1.06, .98)), "warrior": dict(hand=1.32, foot=1.22, head=(1.12, 1.17, 1.10)),
        "bride": dict(hand=1.16, foot=1.05, head=(1.16, 1.10, 1.14), neck=.80, legs=1.0), "elder": dict(hand=1.50, foot=1.42, head=(1.34, 1.30, 1.26), legs=.66, torso=(1.16, 1.18), sink=.35), "man": dict(hand=1.32, foot=1.22, head=(1.16, 1.16, 1.12), legs=.94)}
FACE = {"luanda": dict(x=.30, y=.385, w=.36, h=.115, iris=.078, ny=-.17, nw=.215, my=-.46, mw=.25, bg=.055, bt=.085),
        "warrior": dict(x=.335, y=.575, w=.40, h=.155, iris=.082, ny=-.16, nw=.215, my=-.53, mw=.25, bg=.085, bt=.06),
        "bride": dict(x=.325, y=.52, w=.44, h=.15, iris=.105, ny=.0, nw=.17, my=-.30, mw=.225, bg=.13, bt=.036),
        "elder": dict(x=.385, y=.50, w=.42, h=.15, iris=.075, ny=-.22, nw=.30, my=-.43, mw=.32, bg=.10, bt=.10),
        "man": dict(x=.335, y=.46, w=.38, h=.135, iris=.085, ny=-.15, nw=.24, my=-.48, mw=.27, bg=.075, bt=.07)}

def beard(R, hc):
    """Luanda's boxed beard: jaw, chin and moustache, up to a line in front of the ears."""
    x, y, z = np.abs(R[:, 0]), R[:, 1] - hc[1], R[:, 2] - hc[2]; j = .012 * np.sin(R[:, 0] * 31 + R[:, 2] * 17) + .01 * np.sin(R[:, 1] * 47)
    u = np.clip((z - .12) / .62, 0, 1); cheek = np.maximum(.33 - .68 * u * u * (3 - 2 * u), -.33) + j      # sideburn, then one soft curve down to the moustache
    back = -.05 + .03 * np.sin(y * 9); jaw = -1.12 - .25 * (z - .6) + .62 * np.clip((.42 - z) / .5, 0, 1) ** 1.8 + 1.5 * j   # rounds up at the jaw's corner
    lipgap = ((x / .33) ** 4 + ((y + .52) / .17) ** 4 < 1); mous = (x < .40) & (y < -.265 - .10 * x + .3 * j) & (y > -.335 - .30 * x)
    return (((y < cheek) & ~lipgap) | mous) & (z > back) & (y > jaw)
def paint_luanda(D, A):
    """A columns: rest xyz, head, neck, armL, armR, legL, legR, handL, handR."""
    R = A[:, :3]; hc = D["hc"]; h = D["b"].head; n = ring_noise(R); id = np.full(len(R), ID["skin"]); x, y, z = R.T
    hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]; limb = A[:, 5:9].max(1) > .5
    hair = hd & ((hy > .92) | ((z < hc[2] + .02) & (hy > .15 + .1 * n) & (np.abs(x) < .66)) ); id[hair] = ID["hair"]
    hi = np.where(hd)[0]; id[hi[beard(R[hi], hc)]] = ID["beard"]
    t = hy - .10 * (z - hc[2]); id[hd & (t > .74 + .012 * n) & (t < 1.02 + .012 * n)] = ID["red"]
    tor = ~hd & ~limb & (y > 1.2)
    s = (x + 1.75) * .80 + (y - 6.6) * .60; id[(tor | (A[:, 6] < .75) & ~hd & (y > 5.8)) & (np.abs(s + .06 * n) < .42) & (y > 2.2)] = ID["red"]
    for S, c in (("L", 5), ("R", 6)):
        m = A[:, c] > .5; t = seg_t(R, h["lowerarm01." + S], h["wrist." + S]); u = seg_t(R, h["upperarm01." + S], h["lowerarm01." + S])
        for lo, hi in ((.62, .72), (.78, .88)): id[m & (t > lo + .008 * n) & (t < hi + .008 * n)] = ID["white"]
        for lo, hi in ((.50, .57), (.61, .68)): id[m & (t < 0) & (u > lo + .01 * n) & (u < hi + .01 * n)] = ID["white"]
    for S, c in (("L", 7), ("R", 8)):
        m = A[:, c] > .5; t = seg_t(R, h["lowerleg01." + S], h["foot." + S])
        for lo, hi in ((.80, .85), (.88, .93)): id[m & (t > lo + .006 * n) & (t < hi + .006 * n)] = ID["white"]
    return id

def paint_warrior(D, A):
    R = A[:, :3]; hc = D["hc"]; h = D["b"].head; n = ring_noise(R); id = np.full(len(R), ID["skin"]); x, y, z = R.T
    hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]
    id[hd & ((hy - .25 * (z - hc[2]) > 1.12 + .03 * n) | ((z < hc[2] + .1) & (hy > .1 + .08 * n) & (np.abs(x) < .74)))] = ID["hair"]
    for k in (0, 1): yy = .02 - .13 * k; id[hd & (np.abs(x) > .36) & (np.abs(x) < .70) & (z > hc[2] + .25) & (np.abs(hy - yy - .12 * (np.abs(x) - .5) - .01 * n) < .042)] = ID["red"]
    for S, c in (("L", 5), ("R", 6)):
        m = A[:, c] > .5; t = seg_t(R, h["lowerarm01." + S], h["wrist." + S]); id[m & (t > .84) & (t < .93)] = ID["white"]; id[m & (t > .74) & (t < .83)] = ID["red"]
    for S, c in (("L", 7), ("R", 8)):
        m = A[:, c] > .5; t = seg_t(R, h["lowerleg01." + S], h["foot." + S]); id[m & (t > .86) & (t < .92)] = ID["white"]
    return id

def paint_bride(D, A):
    R = A[:, :3]; hc = D["hc"]; n = ring_noise(R); id = np.full(len(R), ID["skin"]); x, y, z = R.T; hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]; zz = z - hc[2]; ear = (np.abs(x) > .80) & (hy < .75) & (hy > -.25) & (zz > -.24)
    id[hd & ~ear & (hy > 1.10 - .95 * sstep(-zz, -.75, .25) + .015 * n - .9 * sstep(-zz, .25, .8))] = ID["hair"]
    bands(D, A, id, n, [(5, "lowerarm01", "wrist", .70, .75, "blue"), (5, "lowerarm01", "wrist", .78, .83, "white"), (5, "lowerarm01", "wrist", .86, .91, "red"), (7, "lowerleg01", "foot", .84, .88, "white"), (7, "lowerleg01", "foot", .90, .94, "blue")]); return id
def paint_elder(D, A):
    R = A[:, :3]; hc = D["hc"]; n = ring_noise(R); id = np.full(len(R), ID["skin"]); x, y, z = R.T; hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]; ear = np.abs(x) > .98
    id[hd & ~ear & (z < hc[2] + .15) & (hy > -.05 + .08 * n)] = ID["cream_d"]; bands(D, A, id, n, [(7, "lowerleg01", "foot", .80, .90, "white")]); return id
def paint_man(D, A):
    R = A[:, :3]; hc = D["hc"]; n = ring_noise(R); id = np.full(len(R), ID["skin"]); x, y, z = R.T; hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]; zz = z - hc[2]; ear = (np.abs(x) > .86) & (hy < .75) & (zz > -.24)
    id[hd & ~ear & (hy > 1.02 - .85 * sstep(-zz, -.7, .2) + .02 * n - .7 * sstep(-zz, .3, .8))] = ID["hair"]; bands(D, A, id, n, [(5, "lowerarm01", "wrist", .84, .92, "white"), (7, "lowerleg01", "foot", .84, .92, "white")]); return id
TICKS = {"bride": [("arms", 60, 20, .14, "#5a2416"), ("legs", 50, 70, .15, "#5a2416"), ("torso", 14, 75, .14, "#5a2416"), ("hair", 170, 84, .11, "#4a2f35"), ("face", 9, 80, .04, "#6a2c1a")],
         "elder": [("arms", 130, 20, .18, "#3a1210"), ("hands", 60, 60, .12, "#3a1210"), ("legs", 70, 70, .2, "#3a1210"), ("face", 110, 80, .07, "#3a1210"), ("torso", 40, 75, .2, "#3a1210")],
         "man": [("torso", 60, 75, .2, "#3a1210"), ("arms", 110, 20, .18, "#3a1210"), ("hands", 40, 60, .12, "#3a1210"), ("legs", 110, 70, .2, "#3a1210"), ("face", 24, 80, .06, "#3a1210"), ("hair", 150, 80, .10, "#4a2f35")], "luanda": [("torso", 130, 75, .22, "#3a1210"), ("arms", 150, 20, .18, "#3a1210"), ("hands", 40, 60, .12, "#3a1210"), ("legs", 150, 70, .2, "#3a1210"), ("face", 26, 80, .07, "#3a1210"), ("beard", 170, 82, .12, "#5a3a3c"), ("hair", 60, 80, .10, "#4a2f35")],
         "warrior": [("torso", 70, 75, .2, "#3a1210"), ("arms", 130, 20, .18, "#3a1210"), ("hands", 40, 60, .12, "#3a1210"), ("legs", 130, 70, .2, "#3a1210"), ("face", 40, 80, .07, "#3a1210"), ("hair", 120, 80, .10, "#4a2f35")]}
LINES = {"luanda": both([(.12, 5.0), (.5, 4.72), (1.1, 4.72), (1.65, 5.0), (1.9, 5.35)], .85) + both([(.15, 6.55), (.7, 6.62), (1.3, 6.72)], .6) + both([(.75, 4.3), (.6, 3.9), (.62, 3.3), (.45, 2.7)], .5) + both([(1.75, 4.5), (1.5, 4.35)], .5) + both([(1.72, 4.1), (1.45, 3.98)], .5)
           + [("z", 1, [(0, 5.9), (.02, 5.3), (0, 4.8)], .55, "torso"), ("z", 1, [(0, 4.3), (.03, 3.6), (0, 3.0)], .5, "torso"), ("z", 1, [(-.42, 4.0), (0, 4.06), (.42, 4.0)], .4, "torso"), ("z", 1, [(-.42, 3.45), (0, 3.5), (.42, 3.45)], .4, "torso")]
           + both([(.25, 6.3), (.35, 5.4), (.9, 4.9), (1.5, 5.1)], .6, ax="z", sg=-1) + [("z", -1, [(0, 6.6), (.03, 5), (0, 2.6)], .6, "torso")],
         "warrior": both([(.12, 4.95), (.5, 4.8), (1.1, 4.95)], .6) + both([(.15, 6.75), (.7, 6.8), (1.3, 6.95)], .6) + [("z", -1, [(0, 6.6), (.03, 5), (0, 2.6)], .6, "torso")] + both([(.3, 6.2), (.4, 5.4), (.9, 5.0)], .6, ax="z", sg=-1)}

def scar(where, side, pen):
    """Through his right brow."""
    if where != "brow": return
    ey, pops, line = pen.F["y"], pen.pops, pen.line
    g0 = .10 * max(0, pops[0]) * 1.4; line([(-.36, ey + .40 + g0), (-.335, ey + .27 + g0), (-.335, ey + .15 + g0)], 1.5, col=C["skin_l"], t=4); line([(-.375, ey + .40 + g0), (-.352, ey + .22 + g0)], .6); line([(-.33, ey - .22 - g0), (-.31, ey - .36 - g0)], .9)
def hollow(where, s, pen):
    if where == "cheek": pen.line([(.50 * s, -.22), (.42 * s, -.40), (.40 * s, -.58)], .65); pen.line([(.56 * s, -.28), (.50 * s, -.42)], .45)
MORE = {
    "luanda": dict(paint=paint_luanda, edges=["red", "white", "beard", "hair"], lines=LINES["luanda"], beard=beard, wrinkles=2, art=scar, waist=2.7, reshape=False, top="fleece", skirt=dict(top=2.7, length=4.3, col="hide", style=None)),
    "warrior": dict(paint=paint_warrior, edges=["red", "white", "hair"], lines=LINES["warrior"], art=hollow, waist=2.4, reshape=False, skirt=dict(top=2.4, length=3.85, folds=11, style="red")),
    "bride": dict(style="woman", paint=paint_bride, edges=["red", "white", "blue", "hair"], wrinkles=1, top="halter", skirt=dict(clear=1.15, folds=8, rows=26, hem=.04, style="dress")),
    "elder": dict(style="old", paint=paint_elder, edges=["white", "cream_d"], wrinkles=5, skirt=dict(clear=1.35, folds=7, rows=22, hem=.04, style="robe", stripe=True)),
    "man": dict(bands=[(5, "lowerarm01", "wrist", .84, .92, "white"), (7, "lowerleg01", "foot", .84, .92, "white")])}
for k in MORPHS: person(k, MORPHS[k], PROP[k], FACE[k], ticks=TICKS[k], **MORE[k])
WEAR = {
    "luanda": dict(kind="luanda", plumes=1, cowries=1, wrap="fleece"), "luanda_home": dict(kind="luanda", cowries=1, wrap="fleece"),
    "warrior": dict(kind="warrior", mane=1, wrap="red"), "warrior_o": dict(kind="warrior", mane=1, wrap="ochre"),
    "bride": dict(kind="bride", wrap="ochre", beads=1, rings=1, hoops=1), "woman_w": dict(kind="bride", wrap="cloth", rings=.4, hoops=1), "woman_o": dict(kind="bride", wrap="ochre", rings=.4), "woman_b": dict(kind="bride", wrap="blue", hoops=1),
    "elder": dict(kind="elder", wrap="blue", cap=1, tufts=1, stripe=1), "nelder": dict(kind="elder", wrap="red", cap=1, tufts=1, stripe=1), "nelder_o": dict(kind="elder", wrap="ochre", cap=1, tufts=1, stripe=1),
    "man_b": dict(kind="man", wrap="blue"), "man_o": dict(kind="man", wrap="ochre"), "man_w": dict(kind="man", wrap="cloth")}
for k, v in WEAR.items(): v = dict(v); look(k, v.pop("kind"), **v)
