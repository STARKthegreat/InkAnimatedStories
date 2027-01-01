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
def robe(col, dark, off=.36, sleeve=.42, trim=None, tick="#8d7a62", low=.3, painter=None):
    """A wide robe over both shoulders with loose sleeves and a coloured band down the front."""
    keep = {}
    def sel(r): keep["b"] = r.b; h = r.b.head; return (r.head + r.neck < .45) & (r.y > h["root"][1] + low) & (r.y < h["neck01"][1] + .20 - .55 * np.clip(1 - np.abs(r.x) / .8, 0, 1) * (r.z > h["neck01"][2])) & ((r.arm < .5) | (r.along("upperarm01", "wrist") < sleeve + .01 * r.noise))
    def pt(a):
        h = keep["b"].head; id = painter(a, h) if painter else np.full(len(a), ID[col]); x, y, z = a.T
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

# ---------------------------------------------------------------- Mali
for k, v in dict(clayc="#c98a55", clayc_d="#8a5236", henc="#efe8dc", henc_d="#b9aeb0", hencl="#fbf6ea", hent="#d9cfca", comb="#d3302a", beak="#e8a23a", birdw="#f4efe4", string="#e9dcc0", chick="#f2c84a", chick_d="#c9922c", gild="#e6ac38", gild_d="#9c6419", night__d="#191427", red__d="#6f1417").items(): colour(k, v)
for k, v in dict(mud="#a8522a", mud_d="#6b2d17", mud_l="#c8703c", cot="#f0e5cd", cot_d="#c2a985", cot_m="#d9c6a2", ind="#2d4583", ind_d="#1b2950", ind_l="#5673b4", gold="#e6ac38", gold_d="#9c6419", gold_l="#ffd978", red_="#b3271f", red_d="#6f1417", lea="#7c3a22", lea_d="#43201a", night_="#2e2640", night_d="#191427", night_l="#574a70", bone="#ecdfc4", bone_d="#b39c78", blood="#8c1f24", blood_d="#4d1118", oli="#7d8143", oli_d="#474c27", rose="#c65a4a", rose_d="#7e2c28",
                 iron_="#5e6472", iron_dd="#353a48", iron_ll="#9aa3b4", bark="#8d6a58", bark_d="#58403b", bark_l="#b99478", rootc="#6e4a38", rootc_d="#432a24").items(): colour(k, v)
BELTS["lea"] = (.75, ["lea_d", "lea", "lea", "lea_d"], "stitch"); BELTS["goldb"] = (.8, ["gold_d", "gold", "gold_d"], "beads"); BELTS["indb"] = (.7, ["ind_d", "cot", "ind_d"], "stitch"); BELTS["bon"] = (.9, ["blood_d", "bone", "blood", "bone", "blood_d"], "beads"); BELTS["cotb"] = (.55, "cot_d", "stitch")
def plain(col): return lambda a, *q: np.full(len(a), ID[col])
def strips(col, line, pitch=.62, w=.09, bars=None, every=3.1):
    """Cotton woven in narrow strips and sewn side by side: fine upright seams, with a few dyed bars across."""
    def pt(a, *q):
        u = a[:, 0] / pitch + .04 * np.sin(a[:, 1] * 2); i = np.where(np.abs((u % 1) - .5) > .5 - w / 2, ID[line], ID[col])
        if bars: v = (a[:, 1] + .55 * (np.floor(u) % 2)) / every; i[((v % 1) < .07) | (((v - .13) % 1) < .035)] = ID[bars]
        return i
    return pt
def royal(a, h=None):
    """Red cloth with a gold panel worked down the chest."""
    i = strips("red_", "red_d", .78, .07)(a); x, y = np.abs(a[:, 0]), a[:, 1]; f = a[:, 2] > .2; b = f & (x < .62); i[b] = ID["red_d"]; i[b & (np.abs(x - .55) < .07)] = ID["gold"]; g = np.abs(((y / 1.05) % 1) - .5); i[b & (g + x * .75 < .36) & (g + x * .75 > .20)] = ID["gold"]; i[b & (g + x * .75 < .08)] = ID["gold_l"]; return i
def legstrips(col, line, k=7.):
    """The same cloth on short trousers: the seams run down round each leg."""
    def pt(a, *q): u = np.arctan2(a[:, 0] - np.sign(a[:, 0]) * .95, a[:, 2]) / math.pi * k; return np.where(np.abs((u % 1) - .5) > .455, ID[line], ID[col])
    return pt
def charms(a, h=None):
    """A hunter's shirt: mud-dyed cotton with small leather packets sewn on."""
    i = strips("mud", "mud_d", .62, .07)(a); q = a[:, :2] / [1.02, 1.15]; c = np.floor(q + .5 * (np.floor(q[:, 1:2]) % 2) * [1, 0]); u = q + .5 * (np.floor(q[:, 1:2]) % 2) * [1, 0] - c - .5; on = np.sin(c[:, 0] * 12.9 + c[:, 1] * 78.2 + np.sign(a[:, 2]) * 2) > -.35; d = np.maximum(np.abs(u[:, 0]) * 1.02, np.abs(u[:, 1]) * 1.15); i[on & (d < .27)] = ID["lea_d"]; i[on & (d < .20)] = ID["lea"]; i[on & (d < .055)] = ID["shell"]; return i
def wife(name, shape, col, edge, wrap2, top, prop=None, face=None, paint=None, extra=(), looks=(), **k):
    person(name, {**MOUTH, F + "young": 1, **shape}, **dict(dict(size=1.0, prop=dict(dict(hand=1.18, foot=1.10, head=(1.18, 1.14, 1.16), neck=.12), **(prop or {})), style="woman", paint=paint or cropped(1.04, back=.95), edges=["hair"], waist=2.75, top="halter", face=dict(dict(x=.338, y=.470, w=.45, h=.156, iris=.114, cant=.05, bg=.120, bt=.050, ny=.0, nw=.195), **(face or {})), colours=col, ticks=T_(30, 20, 4, 10), skirt=dict(clear=1.1, folds=9, rows=28, nth=192, hem=.05, style="cotb")), **k))
    for nm, w, e in ((name, wrap2, edge),) + tuple(looks): look(nm, name, wrap=w, top=None, apron=hem([(e, .22), (w + "_d", .14)], None if w != "bark" else "bark_m"), clothes=[bodice(w, e, painter=lambda a, w=w: strips(w, w + "_d", .62, .07)(a))] + list(extra))
def man(name, shape, col, w, trim, belt=("raffia", "raffia_d"), extra=(), prop=None, face=None, paint=None, old=False, **k):
    person(name, {**MOUTH, "mouth/mouth-scale-horiz-incr": .4, M_ + "young": 1, **shape}, **dict(dict(size=1.0, prop=dict(dict(hand=1.32, foot=1.22, head=(1.18, 1.16, 1.15)), **(prop or {})), paint=paint or cropped(1.04), edges=["hair"], waist=2.55, face=dict(dict(x=.340, y=.465, w=.42, h=.146, iris=.108, cant=.02, bg=.105, bt=.078, ny=-.15, nw=.22), **(face or {})), colours=col, ticks=T_(100, 70, 6, 40), lines=both([(.12, 4.95), (.5, 4.78), (1.1, 4.92)], .7), skirt=dict(clear=2.6, folds=8, rows=24, nth=160, hem=.05, style="cotb")), **k)); look(name, name, wrap=w, skirt=False, top=None, clothes=[tucked(w, w + "_d", trim, .37, belt=belt, painter=lambda a, c, d: legstrips(c, d)(a))] + list(extra))
def chinb(D, A, id, n, hd, hy, zz, x): u = np.clip(zz / .75, 0, 1); j = .02 * np.sin(x * 27 + zz * 15); ax = np.abs(x); id[hd & (hy < np.where(ax < .25, -.60 + j, .02 - .62 * u ** 1.5 + j)) & (zz > .22) & (hy > -1.05 - .1 * zz)] = ID["hair"]

def gown(name, kind, top_, edge, wrap, rows, painter=None, extra=(), sleeve=.5, low=.3, hoops=None, skirt=None):
    look(name, kind, wrap=wrap, top=None, apron=hem(rows), **({"skirt": skirt} if skirt is not None else {}), **({"hoops": hoops} if hoops else {}), clothes=[robe(top_, edge, trim=(edge, edge), sleeve=sleeve, low=low, painter=painter)] + list(extra))
def shortskirt(col, dark, trim, leg=.45, painter=None, belt=("lea", "lea_d"), bw=.62): return tucked(col, dark, trim, leg, belt=belt, bw=bw, painter=painter or (lambda a, c, d: legstrips(c, d)(a)))
def ridge(D, A):
    """The scalp under the ridge of hair."""
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); id[hd & (np.abs(x) < .20) & (hy > np.where(zz > 0, .88, .32))] = ID["hair"]; return id
def crest(col="hair"):
    """A shaved head with one ridge of hair from the brow to the nape."""
    def k(r): return np.clip(1 - (np.abs(r.x) / .30) ** 2, 0, 1)
    def area(r): return (r.head > .5) & (np.abs(r.x) < .36) & (r.hy > np.where(r.hz > 0, .86, .30))
    return grown(area, col, off=lambda r: -.05 + .37 * k(r) ** .5, smooth=True, folds=120, tick="#5a4852", drape=2, name="fleece", pull=lambda r: np.stack([0 * r.x, .10 * k(r), -.05 * k(r)], 1))
def coil(col="hair", band="gold", line=.60, high=.66, r0=.98):
    """Hair drawn up and wound with a band at its foot."""
    keep = {}
    def area(r): keep["c"] = prep(r.b.kind)["hc"]; return (r.head > .5) & (r.hy > line - .30 * np.clip(-r.hz, 0, 1) + .22 * np.clip(r.hz, 0, 1)) & ~((np.abs(r.x) > .82) & (r.hy < .7))
    def amount(r): u = np.clip((r.hy - r0) / .30, 0, 1); return .08 + .40 * u + .02 * r.noise
    def pt(a): q = a - keep["c"]; s_ = q[:, 1] - (line - .30 * np.clip(-q[:, 2], 0, 1) + .22 * np.clip(q[:, 2], 0, 1)); g = np.abs(((np.arctan2(q[:, 0], q[:, 2] + .12) * 5) % 1) - .5); i = np.where(s_ < .20, np.where(g < .40, ID[band], ID["gold_d"]), ID[col]); i[(s_ > .42) & (s_ < .50)] = ID[band]; i[(s_ > .62) & (s_ < .68)] = ID[band]; return i
    return grown(area, col, off=amount, smooth=True, paint=pt, edges=[band, "gold_d"], folds=150, tick="#5a4852", drape=2, name="fleece", pull=lambda r: np.stack([-.16 * r.x * np.clip((r.hy - .9) / .3, 0, 1), high * np.clip((r.hy - 1.02) / .22, 0, 1), -.10 + 0 * r.x], 1))

# ---------------------------------------------------------------- Sundiata at seven: a big, serious head, thick straight brows, one ridge of hair, thin legs
SK = skin("#7a4229", "#ad6c49", "#8d4033")
person("boy", {**MOUTH, "mouth/mouth-scale-horiz-incr": .3, M_ + "child": 1., "head/head-square": .5, "head/head-round": .3, "chin/chin-width-incr": .3, "forehead/forehead-temple-incr": .5, **lr("cheek/*-cheek-volume-incr", .4), **lr("ears/*-ear-wing-incr", .4), **lr("arms/*-upperarm-muscle-incr", .6), "nose/nose-scale-horiz-incr": .3},
       size=1.04, prop=dict(hand=1.26, foot=1.18, head=(1.40, 1.27, 1.32), neck=-.02, legs=.84, scale=.92), paint=ridge, face=dict(x=.350, y=.395, w=.50, h=.188, iris=.142, cant=.02, peak=.08, bg=.120, bt=.088, ny=-.08, nw=.175), colours=SK, ticks=T_(20, 16, 2, 10))
look("boy", "boy", wrap="cot", skirt=False, top=None, clothes=[tucked("cot", "cot_d", ("ind", "cot_d"), .27, belt=("ind", "ind_d"), bw=.42, painter=lambda a, c, d: legstrips(c, d)(a), off=.12), crest()])

# ---------------------------------------------------------------- Sundiata grown: the same brows and skin, very broad, short beard, a hunter's mud-dyed shirt sewn with charms
HERO = {**MOUTH, "mouth/mouth-scale-horiz-incr": .4, M_ + "young": 1., UM + "young-maxmuscle-averageweight": .9, UM + "young-maxmuscle-maxweight": .35, "torso/torso-vshape-incr": 1., "neck/neck-scale-horiz-incr": .8, "head/head-square": .6, "head/head-rectangular": .25, "chin/chin-width-incr": .6, "chin/chin-prominent-incr": .3, "nose/nose-scale-horiz-incr": .55, **lr("cheek/*-cheek-bones-incr", .5), **lr("arms/*-lowerarm-muscle-incr", .8), **lr("arms/*-upperarm-muscle-incr", .7)}
person("man", HERO, size=1.02, prop=dict(hand=1.42, foot=1.30, head=(1.20, 1.14, 1.17), neck=.05, legs=1.16, torso=(1.20, 1.16)), paint=cropped(1.02, extra=chinb), edges=["hair"], art=moustache("hair"), waist=4.3, face=dict(x=.348, y=.455, w=.42, h=.140, iris=.106, cant=.025, peak=.08, bg=.088, bt=.112, ny=-.15, nw=.235), colours=SK, ticks=T_(100, 60, 6, 40, "#30120c"), lines=both([(.12, 7.35), (.5, 7.18), (1.1, 7.32)], .8), skirt=dict(clear=3.9, folds=9, rows=24, nth=176, hem=.05, style="lea"))
LEGS = trousers("cot_d", .90, off=.10, folds=30, tick="#8d7a62")
look("man", "man", wrap="mud", top=None, apron=hem([("mud_d", .30), ("shell", .10), ("mud_d", .14)]), clothes=[LEGS, robe("mud", "mud_d", trim=("mud_d", "shell"), sleeve=.44, painter=charms, tick="#5a2412"), kofia("mud_l", "lea_d")])
look("manrun", "man", wrap="mud", skirt=False, top=None, clothes=[LEGS, shortskirt("mud", "mud_d", ("mud_d", "shell"), .42), robe("mud", "mud_d", trim=("mud_d", "shell"), sleeve=.44, painter=charms, tick="#5a2412"), kofia("mud_l", "lea_d")])
look("king", "man", wrap="red_", top=None, skirt=dict(clear=2.0), apron=hem([("gold", .34), ("red_d", .16), ("gold", .12)]), clothes=[LEGS, robe("red_", "red_d", trim=("gold", "gold_d"), sleeve=.52, tick="#5a0e12", off=.40, painter=royal), collar(["gold_d", "gold", "gold_d", "gold", "gold_d"], 1.85, off=.48), kofia("gold", "gold_d")])

# the same young man on the road, seventeen or so, before the beard
person("youth", {**HERO, M_ + "young": .75, M_ + "child": .25, UM + "young-maxmuscle-averageweight": .45, UM + "young-maxmuscle-maxweight": 0., "neck/neck-scale-horiz-incr": .3}, size=1.02, prop=dict(hand=1.36, foot=1.26, head=(1.22, 1.17, 1.19), neck=.08, legs=1.04), paint=ridge, edges=["hair"], waist=2.7, face=dict(x=.346, y=.440, w=.45, h=.158, iris=.118, cant=.02, peak=.08, bg=.100, bt=.098, ny=-.13, nw=.210), colours=SK, ticks=T_(60, 40, 3, 20), skirt=dict(clear=3.0, folds=8, rows=22, nth=160, hem=.05, style="cotb"))
look("youth", "youth", wrap="cot", skirt=False, top=None, clothes=[shortskirt("cot", "cot_d", ("ind", "cot_d"), .44, belt=("ind", "ind_d")), shawl("mud", "mud_d", 1, strips("mud", "mud_d")), crest()])

# ---------------------------------------------------------------- Sogolon, his mother: short, broad and strong, stooped, dyed cloth and a big headwrap
person("mother", {**MOUTH, "mouth/mouth-scale-horiz-incr": .55, F + "young": .5, F + "old": .5, UF + "young-maxmuscle-maxweight": .7, UF + "young-averagemuscle-maxweight": .3, "head/head-square": .6, "head/head-round": .3, "nose/nose-scale-horiz-incr": 1., "nose/nose-volume-incr": .5, "chin/chin-width-incr": .7, "neck/neck-scale-horiz-incr": .6, "hip/hip-scale-horiz-incr": .5, **lr("cheek/*-cheek-bones-incr", .6)},
       size=1.03, prop=dict(hand=1.32, foot=1.22, head=(1.24, 1.13, 1.18), neck=-.12, legs=.88, torso=(1.14, 1.04)), style="woman", wrinkles=1, paint=cropped(1.06), edges=["hair"], waist=2.8, top="halter", face=dict(x=.360, y=.445, w=.42, h=.150, iris=.114, cant=-.04, bg=.110, bt=.070, ny=-.04, nw=.255, top=.70), colours=skin("#68371f", "#9a5e3f", "#84392f"), ticks=T_(40, 24, 5, 14), skirt=dict(clear=.9, folds=9, rows=30, nth=192, hem=.05, style="indb"))
MUP = [bodice("ind", "cot", painter=strips("ind", "ind_l", .62, .10)), shawl("ind", "ind_d", -1, strips("ind", "ind_l", .62, .10)), collar(["lea_d", "shell", "lea_d"], 1.2), headwrap("cot", "ind", .60, .42)]
look("mother", "mother", wrap="ind", top=None, apron=hem([("cot", .22), ("ind_d", .30), ("cot", .12)]), clothes=MUP)
look("motherrun", "mother", wrap="ind", skirt=False, top=None, clothes=[shortskirt("ind", "ind_l", ("cot", "ind_d"), .60, belt=("cot", "ind_d"))] + MUP)

# ---------------------------------------------------------------- Sassouma, the king's first wife: tall and narrow, gold at the ears, neck and hair
QF = {**MOUTH, "mouth/mouth-lowerlip-volume-decr": .15, "mouth/mouth-scale-horiz-incr": .35, F + "young": .75, F + "old": .25, UF + "young-averagemuscle-minweight": .7, "head/head-diamond": .5, "head/head-scale-vert-incr": .4, **lr("cheek/*-cheek-bones-incr", 1.), "chin/chin-triangle": .4, "nose/nose-scale-horiz-incr": .15, "nose/nose-scale-vert-incr": .3, "neck/neck-scale-vert-incr": .9}
QS = skin("#5a2f22", "#90573d", "#9a3a34")
person("queen", QF, size=.98, prop=dict(hand=1.24, foot=1.10, head=(1.12, 1.22, 1.14), neck=.34, legs=1.10), style="woman", paint=cropped(1.02, back=.95), edges=["hair"], waist=2.8, top="halter", face=dict(x=.330, y=.475, w=.45, h=.122, iris=.104, cant=.11, peak=.12, bg=.125, bt=.046, ny=.02, nw=.175, top=.72), colours=QS, ticks=T_(20, 10, 4, 8), skirt=dict(clear=.6, folds=10, rows=34, nth=192, hem=.05, style="goldb"))
GC = ["gold_d", "gold", "gold_d", "gold", "gold_d", "gold", "gold_l"]
look("queen", "queen", wrap="gold", top=None, hoops=[dict(at=(1.0, -.44, .02), r=.34, col="gold_l", fat=1.7)], apron=hem([("red_", .30), ("cot", .12), ("red_d", .20), ("cot", .10)]), clothes=[bodice("gold", "red_", painter=strips("gold", "gold_d", .62, .10, "red_d", 2.1)), collar(GC, 1.95), coil(high=.80)])

# ---------------------------------------------------------------- her daughter Nana Triban: her mother's face, a traveller's dark wrap over her head
person("nana", {**QF, F + "young": 1., F + "old": 0., "head/head-scale-vert-incr": .15, "head/head-oval": .3}, size=1.0, prop=dict(hand=1.20, foot=1.10, head=(1.16, 1.17, 1.15), neck=.24, legs=1.04), style="woman", paint=cropped(1.02, back=.95), edges=["hair"], waist=2.8, top="halter", face=dict(x=.334, y=.475, w=.47, h=.150, iris=.118, cant=.085, peak=.03, bg=.125, bt=.050, ny=.01, nw=.178), colours=QS, ticks=T_(16, 10, 3, 6), skirt=dict(clear=.7, folds=9, rows=32, nth=192, hem=.05, style="goldb"))
look("nana", "nana", wrap="oli", top=None, hoops=[dict(at=(1.0, -.40, .02), r=.18, col="gold_l", fat=1.4)], apron=hem([("cot", .16), ("oli_d", .30)]), clothes=[robe("oli", "oli_d", trim=("oli_d", "oli_d"), sleeve=.62, painter=strips("oli", "oli_d", .62, .08)), headwrap("rose", "rose_d", .50, .30)])

# ---------------------------------------------------------------- Dankaran Touman, the half-brother: soft and well fed. At eleven, then on the throne
DF = {**MOUTH, "mouth/mouth-scale-horiz-incr": .1, "head/head-round": .8, "head/head-fat-incr": .6, **lr("cheek/*-cheek-volume-incr", .9), "nose/nose-scale-horiz-incr": .4, "chin/chin-width-incr": .2, "chin/chin-prominent-decr": .4}
DS = skin("#8f5133", "#c1805a", "#9c463c")
person("dankb", {**DF, M_ + "child": .75, M_ + "young": .25, "macrodetails/universal-male-child-averagemuscle-maxweight": .7}, size=1.02, prop=dict(hand=1.18, foot=1.16, head=(1.32, 1.20, 1.26), neck=-.02, legs=.98), paint=cropped(1.06), edges=["hair"], waist=2.4, face=dict(x=.350, y=.430, w=.45, h=.150, iris=.118, cant=.03, bg=.130, bt=.046, ny=-.10, nw=.185), colours=DS, ticks=T_(12, 10, 2, 6), skirt=dict(clear=2.6, folds=8, rows=24, nth=160, hem=.05, style="goldb"))
gown("dankb", "dankb", "cot", "gold", "cot", [("gold", .22), ("red_", .12)], strips("cot", "cot_d", .62, .06, "red_", 2.6), [collar(["gold", "gold_d", "gold"], 1.5, off=.44)], hoops=[dict(at=(1.0, -.38, .02), r=.15, col="gold", fat=1.3)])
person("dank", {**DF, M_ + "young": 1., UM + "young-averagemuscle-maxweight": .9, "head/head-fat-incr": .9}, size=1.0, prop=dict(hand=1.24, foot=1.18, head=(1.24, 1.10, 1.18), neck=-.12, legs=.96, torso=(1.10, 1.06)), paint=cropped(1.04), edges=["hair"], waist=2.6, face=dict(x=.352, y=.450, w=.40, h=.124, iris=.100, cant=-.01, bg=.130, bt=.052, ny=-.16, nw=.225, top=.74), colours=DS, ticks=T_(20, 14, 3, 8), skirt=dict(clear=1.0, folds=9, rows=30, nth=176, hem=.05, style="goldb"))
gown("dank", "dank", "cot", "gold", "cot", [("gold", .30), ("red_", .16), ("gold", .10)], strips("cot", "cot_d", .62, .06, "red_", 2.6), [collar(["gold_d", "gold", "red_", "gold", "gold_d"], 1.8, off=.48), kofia("gold", "red_d")], sleeve=.66)
look("dankseat", "dank", wrap="cot", skirt=False, top=None, clothes=[shortskirt("cot", "cot_d", ("gold", "red_"), .80, belt=("gold", "red_d"), painter=legstrips("cot", "cot_d")), robe("cot", "gold", trim=("gold", "gold"), sleeve=.66, painter=strips("cot", "cot_d", .62, .06, "red_", 2.6)), collar(["gold_d", "gold", "red_", "gold", "gold_d"], 1.8, off=.48), kofia("gold", "red_d")])

# ---------------------------------------------------------------- Soumaoro, the sorcerer king: huge and gaunt, a long plaited beard, horns on a dark cap, bone and dark red
person("sorc", {**MOUTH, "mouth/mouth-scale-horiz-incr": .7, "mouth/mouth-lowerlip-volume-decr": .7, M_ + "young": .4, M_ + "old": .6, UM + "young-maxmuscle-averageweight": .75, "torso/torso-vshape-incr": .8, "head/head-rectangular": .6, "head/head-scale-vert-incr": .5, **lr("cheek/*-cheek-bones-incr", 1.), **lr("cheek/*-cheek-inner-decr", 1.), "nose/nose-hump-incr": .7, "nose/nose-scale-vert-incr": .5, "nose/nose-scale-horiz-incr": .4, "chin/chin-height-incr": .5, "chin/chin-prominent-incr": .5, "neck/neck-scale-vert-incr": .3, **lr("arms/*-lowerarm-muscle-incr", .6)},
       size=1.03, prop=dict(hand=1.50, foot=1.28, head=(1.12, 1.24, 1.15), neck=.10, legs=1.30, torso=(1.14, 1.18)), style="old", wrinkles=2, paint=cropped(1.02), edges=["hair"], waist=4.9, face=dict(x=.334, y=.480, w=.43, h=.116, iris=.080, cant=.10, peak=.18, bg=.070, bt=.100, ny=-.17, nw=.215, top=.76), colours=skin("#3f2622", "#6f473c", "#54262a"), ticks=T_(120, 50, 16, 50, "#1c0a10"), lines=both([(.12, 7.95), (.5, 7.78), (1.1, 7.92)], .8), skirt=dict(clear=.7, folds=11, rows=38, nth=192, hem=.06, style="bon"))
SUP = [robe("night_", "night_d", trim=("blood", "bone"), sleeve=.60, off=.42, tick="#0e0a18", painter=strips("night_", "night_l", .62, .06)), cape(1), collar(["bone", "blood_d", "bone", "blood_d", "bone_d"], 1.95, off=.60), beard("hair", 1.2, .16, "#6a5a6a", top=-.02, cheek=.06)]
look("sorc", "sorc", wrap="night_", top=None, apron=hem([("blood", .34), ("bone", .12), ("blood_d", .22), ("night_l", .08), ("night_d", .30), ("bone_d", .10)]), clothes=SUP)
look("sorcseat", "sorc", wrap="night_", skirt=False, top=None, clothes=[shortskirt("night_", "night_l", ("blood", "bone"), .84, belt=("blood", "bone"))] + SUP)
look("sorcrun", "sorc", wrap="night_", skirt=False, top=None, clothes=[shortskirt("night_", "night_l", ("blood", "bone"), .56, belt=("blood", "bone"))] + SUP)

# ---------------------------------------------------------------- the people of the court
wife("ct1", {UF + "young-averagemuscle-averageweight": .7, "head/head-round": .5, **lr("cheek/*-cheek-volume-incr", .5), "nose/nose-scale-horiz-incr": .4}, skin("#83472d", "#b2704d", "#94433a"), "red_", "cot", 1, face=dict(w=.47, h=.166, iris=.120), paint=cornrows(), extra=[collar(["cot", "red_d", "cot"], 1.2)])
wife("ct2", {F + "young": .4, F + "old": .6, UF + "young-averagemuscle-maxweight": .7, "head/head-round": .7, "head/head-fat-incr": .4, "nose/nose-scale-horiz-incr": .8, "chin/chin-width-incr": .4, "hip/hip-scale-horiz-incr": .6}, skin("#6b3a27", "#9d6043", "#83392f"), "oli", "cot", 1, face=dict(w=.41, h=.146, iris=.110, bt=.058, nw=.235), extra=[headwrap("gold", "gold_d", .64, .36)], wrinkles=1)
wife("ct3", {UF + "young-averagemuscle-minweight": .8, "head/head-diamond": .5, "head/head-scale-vert-incr": .3, **lr("cheek/*-cheek-bones-incr", .8), "neck/neck-scale-vert-incr": .3}, skin("#4a261b", "#79462f", "#6e2d29"), "rose", "ind", 1, prop=dict(neck=.10, legs=1.05), face=dict(w=.43, cant=.08, nw=.175), extra=[cloudhair(puff=.34, line=.94, top=1.25)])
def courtier(name, kind, col, dark, edge, rows, extra=(), pat=None): gown(name, kind, col, edge, col, rows, pat or strips(col, dark, .62, .07), extra, sleeve=.56)
man("ct4", {UM + "young-averagemuscle-minweight": .8, "head/head-oval": .5, "head/head-scale-vert-incr": .3, "nose/nose-scale-vert-incr": .4, **lr("cheek/*-cheek-bones-incr", .7)}, skin("#4b271b", "#7a4730", "#6a2d27"), "ind", ("cot", "ind_d"), prop=dict(legs=1.04, neck=.15), face=dict(w=.40, nw=.19))
courtier("ct4", "ct4", "cot_m", "cot_d", "ind", [("ind", .26), ("cot", .10), ("ind_d", .12)], [kofia("ind", "cot")])
man("ct5", {UM + "young-averagemuscle-maxweight": .7, "head/head-round": .7, "head/head-fat-incr": .5, "nose/nose-scale-horiz-incr": .8}, skin("#85492e", "#b4724f", "#7f3c31"), "rose", ("cot", "rose_d"), paint=cropped(1.02, extra=chinb), prop=dict(legs=.93), face=dict(x=.355, w=.43, nw=.24, bt=.09))
courtier("ct5", "ct5", "rose", "rose_d", "cot", [("cot", .24), ("rose_d", .20)])
person("elder", {**MOUTH, "mouth/mouth-scale-horiz-incr": .3, M_ + "old": 1, UM + "old-averagemuscle-minweight": .9, "head/head-oval": .6, "chin/chin-height-incr": .3, **lr("cheek/*-cheek-bones-incr", .9), **lr("cheek/*-cheek-inner-decr", .8), "nose/nose-scale-horiz-incr": .5, **lr("ears/*-ear-scale-incr", .7)}, size=.98, prop=dict(hand=1.36, foot=1.24, head=(1.14, 1.20, 1.14), legs=.92, sink=.1), style="old", wrinkles=3, paint=cropped(1.15, "woolw", 1.05), edges=["woolw"], waist=2.6, face=dict(x=.335, y=.465, w=.40, h=.124, iris=.096, cant=-.02, bg=.105, bt=.090, ny=-.19, nw=.225, top=.74), colours=skin("#65361f", "#965c3e", "#642e26"), ticks=T_(120, 60, 36, 44, "#2c100d"), skirt=dict(clear=1.2, folds=8, rows=26, nth=160, hem=.05, style="cotb"))
courtier("elder", "elder", "cot", "cot_d", "gold_d", [("gold_d", .20), ("mud", .14)], [beard("woolw", .55, .24, "#a79f92")])
# two smiths, bare armed, in leather aprons
man("smith1", {UM + "young-maxmuscle-maxweight": .7, "head/head-square": .6, "chin/chin-width-incr": .6, "nose/nose-scale-horiz-incr": .7, "torso/torso-vshape-incr": .7, **lr("arms/*-upperarm-muscle-incr", .7)}, skin("#4c2a20", "#7c4b36", "#632c28"), "mud", ("lea_d", "lea"), belt=("lea", "lea_d"), paint=cropped(1.02, extra=chinb), extra=[bib := grown(lambda r: (r.arm < .4) & (r.head + r.neck < .3) & (np.abs(r.x) < .95) & (r.z > r.b.head["root"][2]) & (r.y > waist_of(r.b.kind) - .1) & (r.y < r.b.head["neck01"][1] - .85), "lea", off=.24, folds=30, tick="#2c100d", drape=8, name="cloth"), headband(["lea_d", "lea", "lea_d"], .84)])
man("smith2", {UM + "young-maxmuscle-averageweight": .8, "head/head-rectangular": .5, "head/head-oval": .3, "nose/nose-scale-horiz-incr": .4}, skin("#6f3b26", "#a26446", "#7a382e"), "mud", ("lea_d", "lea"), belt=("lea", "lea_d"), prop=dict(legs=1.04), extra=[bib])
# Soumaoro's spearmen
man("war1", {UM + "young-maxmuscle-averageweight": .8, "head/head-square": .5, "chin/chin-width-incr": .5, "nose/nose-scale-horiz-incr": .6, "torso/torso-vshape-incr": .7}, skin("#54301f", "#865238", "#6c3028"), "night_", ("blood", "bone"), belt=("blood", "bone"), extra=[knotted("night_", "night_d", 1, painter=strips("night_", "night_l", .62, .07)), headband(["blood_d", "bone", "blood_d"], .84, .26)])
man("war2", {UM + "young-averagemuscle-minweight": .8, "head/head-oval": .5, "head/head-scale-vert-incr": .3, "nose/nose-scale-vert-incr": .4, **lr("cheek/*-cheek-bones-incr", .7)}, skin("#7d4429", "#b0704c", "#7f3c31"), "night_", ("blood", "bone"), belt=("blood", "bone"), prop=dict(legs=1.05, neck=.12), extra=[knotted("night_", "night_d", 1, painter=strips("night_", "night_l", .62, .07)), kofia("blood", "bone")])
# children of the court, who can all run
for nm, col, ed, sk_, girl, ex_ in (("kid1", "rose", "cot", skin("#83472d", "#b2704d", "#94433a"), True, [cloudhair(puff=.30, line=.96, top=1.25)]), ("kid2", "ind", "cot", skin("#5d3222", "#8f573c", "#7a352d"), False, []), ("kid3", "oli", "gold", skin("#6b3a27", "#9d6043", "#83392f"), False, [])):
    person(nm, {**MOUTH, (F if girl else M_) + "child": 1., "head/head-round": .6, **lr("cheek/*-cheek-volume-incr", .6), "chin/chin-triangle": .2}, size=1.0, prop=dict(hand=1.18, foot=1.16, head=(1.32, 1.25, 1.28), neck=.06, legs=1.0, scale=.94), paint=cornrows() if nm == "kid3" else cropped(1.05), edges=["hair"], waist=None, face=dict(x=.345, y=.425, w=.50, h=.190, iris=.144, cant=.03, bg=.120, bt=.050, ny=-.02, nw=.168), colours=sk_, ticks=T_(14, 12, 2, 8), **(dict(style="woman", top="halter") if girl else {}))
    look(nm, nm, wrap=col, skirt=False, top=None, clothes=[shortskirt(col, col + "_d", (ed, col + "_d"), .40, belt=(ed, col + "_d"), bw=.4)] + ([bodice(col, ed, .95, painter=strips(col, col + "_d", .62, .07))] if girl else []) + ex_)

# ---------------------------------------------------------------- what is worn but is not part of the body
import headgear
WEAR = dict(boy=lambda p, t: headgear.amulet(p, .9), youth=lambda p, t: headgear.amulet(p, 1., .34), man=lambda p, t: headgear.amulet(p, 1.1, .62), manrun=lambda p, t: headgear.amulet(p, 1.1, .62), king=lambda p, t: headgear.amulet(p, 1.1, .92), sorc=lambda p, t: headgear.horns(p), sorcrun=lambda p, t: headgear.horns(p), sorcseat=lambda p, t: headgear.horns(p))
