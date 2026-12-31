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

def greycurls(D, A, id, n, hd, hy, zz, x):
    """White hair has curls in it, or the back of his head looks like a blank face."""
    w = id == ID["woolw"]; u, v = np.arctan2(x, -zz) * 11, hy * 15; id[w & (zz < .25) & (np.sin(u + 1.7 * np.sin(v * .9)) * np.sin(v + 1.5 * np.sin(u * .7)) > .30)] = ID["greyh"]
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

# ---------------------------------------------------------------- woven and dyed cotton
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

def sash(col, dark, h=.95, up=.25):
    """A broad cloth tied round the waist."""
    keep = {}
    def sel(r): keep["b"] = r.b; w = waist_of(r.b.kind) + up; return (r.arm < .35) & (r.y < w + h * .5) & (r.y > w - h * .5)
    def pt(a): w = waist_of(keep["b"].kind) + up; u = (a[:, 1] - w) / h + .5 + .10 * np.sin(a[:, 0] * 1.5 + a[:, 2]); return np.where(np.abs(((u * 3.2) % 1) - .5) > .43, ID[dark], ID[col])
    return grown(sel, col, off=.52, paint=pt, edges=[dark], folds=20, tick="#3a0e14", drape=9, name="cloth")


# ---------------------------------------------------------------- hide, ochre and beads
for k, v in dict(och="#b94a2a", och_d="#6c2417", och_l="#dd7a4e", umb="#7a4a34", umb_d="#432620", umb_l="#a3694a", taw="#b98a56", taw_d="#74502f", taw_l="#d9b17c", smoke_="#6a5f68", smoke__d="#3b343f", smoke__l="#90838c", cream="#ead9b8", cream_d="#ad9070", cream_l="#f8ecd2", char_="#453a44", char__d="#231c28", char__l="#6b5c66", honey="#cf9a4c", honey_d="#8a5c26", honey_l="#ecc27c", clay_="#9a5f45", clay__d="#5a3227", clay__l="#c08464",
                 blk="#231d2a", wht="#f7efe0", wht_d="#cbb6a4", bblue="#2f62a8", bblue_d="#1b3a68", bras="#d8a13c", bras_d="#8a5a1e", bras_l="#ffdf8a", tusk="#f3e8cc", tusk_d="#bfa981", frock="#26304c", frock_d="#131a2e", frock_l="#46557c", sackc="#cdb68e", sackc_d="#8a7350", qred="#7a4a34", qcream="#d9c49c", qblue="#4a4458", qred_d="#4a2a20", qgold="#4a2c1e", strap="#6a4a34", linen="#f3ece0", linen_d="#bcb0b0", greyt="#7d7a86", greyt_d="#4c4a58", mist="#dfeaf4", mist_d="#9db4cc", mist_l="#ffffff").items(): colour(k, v)
for c_ in "umb taw smoke_ cream char_ honey clay_ mist och".split(): BELTS[c_] = (0, None, "stitch")
BELTS["hide"] = (.55, "umb_d", "stitch"); BELTS["blk"] = (.5, "blk", "stitch"); BELTS["beadw"] = (.8, ["bblue", "wht", "bblue"], "beads")
def bangles(col="bras", dark="bras_d", a0=.70, a1=.93, k=3, sides="LR", off=.13):
    """Rings of brass on the forearms."""
    keep = {}
    def sel(r): keep["b"] = r.b; t = r.along("lowerarm01", "wrist"); return (r.arm > .5) & (t > a0) & (t < a1) & ((r.x > 0) if sides == "L" else (r.x < 0) if sides == "R" else True)
    def pt(a):
        h = keep["b"].head; i = np.full(len(a), ID[col])
        for S in "LR": t = seg_t(a, h["lowerarm01." + S], h["wrist." + S]); m = a[:, 0] * (1 if S == "L" else -1) > 0; u = (t - a0) / (a1 - a0) * k; i[m & (np.abs((u % 1) - .5) > .40)] = ID[dark]; i[m & (np.abs((u % 1) - .32) < .09)] = ID["bras_l" if col == "bras" else col]
        return i
    return grown(sel, col, off=off, paint=pt, edges=[dark] + (["bras_l"] if col == "bras" else []), folds=0, drape=3, name="band")
def moust(D, A, id, n, hd, hy, zz, x):
    """A close beard along the jaw, coming to the chin, and a moustache."""
    u = np.clip(zz / .75, 0, 1); j = .02 * np.sin(x * 27 + zz * 15); ax = np.abs(x); my, mw = D["mouth"], D["mouthw"]; id[hd & (hy < np.where(ax < .25, -.62 + j, .06 - .62 * u ** 1.4 + j)) & (zz > .10) & (hy > -1.10 - .1 * zz)] = ID["hair"]; id[hd & (zz > .5) & (np.abs(hy - my - .125 + .30 * np.maximum(0, ax - .16)) < .045) & (ax < mw + .10) & (ax > .02)] = ID["hair"]

def hide(col, dark, light, patch=.0, seed=0):
    """Softened ox hide or blanket rubbed with fat and ochre: fine long creases, a little lighter where they catch the light."""
    def pt(a, *q): u = a[:, 0] * 2.1 + a[:, 2] * 1.3 + .5 * np.sin(a[:, 1] * .9 + seed); v = a[:, 1] / 2.3 + np.floor(u) * .37 + seed; k = np.abs((u % 1) - .5); m = np.sin(np.floor(u) * 7.3 + np.floor(v) * 3.1 + seed); return np.where((k < .035) & (m > .1) & ((v % 1) < .55), ID[dark], np.where((k < .035) & (m < -.55) & ((v % 1) < .35), ID[light], ID[col]))
    return pt
def braid(rows, base):
    """The hem of a skirt: rows of dark braid with a line of white beads between them."""
    return hem(rows)
def cloak(col, dark, light, side=1, low=-.6, slope=.80, seed=0, tick="#3a1a14", off=.34, patch=0.): return knotted(col, dark, side, slope=slope, low=low, painter=hide(col, dark, light, patch, seed), tick=tick, off=off)
def beads(rows=("bblue", "wht", "bblue", "wht"), r=1.55): return collar(list(rows), r, off=.42)
def browband(cols=("bblue", "wht", "bblue"), at=.80): return headband(list(cols), at=at, h=.20, tilt=.10, off=.075)
def lady(nm, shape, sk_, col, face=None, cl=None, wrapc=None, edge="blk", rows=None, extra=(), **k):
    """A long hide skirt with rows of braid at the hem, a breast cloth, and whatever else she wears."""
    wife(nm, shape, sk_, col, edge, 1, face=face, **k); look(nm, nm, wrap=col, top=None, apron=hem(rows or [("blk", .16), (col, .16), ("blk", .16), (col, .16), ("blk", .10)]), clothes=[bodice(col, edge, painter=hide(col, col + "_d", col + "_l", 0, len(nm)))] + ([cl] if cl else []) + list(extra) + ([headwrap(wrapc, wrapc + "_d", .60, .20)] if wrapc else []))
def herdsman(nm, shape, sk_, col, face=None, side=1, prop=None, paint=None, extra=(), low=-.2, slope=.80, seed=0, clear=3.4, **k):
    """A hide kilt and a cloak of hide knotted on one shoulder."""
    man(nm, shape, sk_, col, (col + "_l", col + "_d"), belt=(col + "_d", col), prop=prop, face=face, paint=paint, skirt=dict(clear=clear, folds=9, rows=26, nth=176, hem=.05, style=col), **k)
    look(nm, nm, wrap=col, top=None, apron=hem([(col + "_d", .10)]), clothes=[cloak(col, col + "_d", col + "_l", side, low, slope, seed)] + list(extra))
def child(name, col, dk, sk_, girl, extra, scale, paint, face=None, clear=2.6):
    person(name, {F + "child" if girl else M_ + "child": 1., "macrodetails/universal-%s-child-averagemuscle-averageweight" % ("female" if girl else "male"): 1.}, size=1.02, prop=dict(hand=1.05, foot=1.0, head=(1.16, 1.12, 1.14), legs=.98, scale=scale), style="woman" if girl else "man", paint=paint, edges=["hair"], waist=None, face=dict(dict(x=.350, y=.440, w=.50, h=.180, iris=.132, cant=.0, bg=.125, bt=.048, ny=-.02, nw=.180), **(face or {})), colours=sk_, ticks=T_(16, 12, 2, 8), skirt=dict(clear=clear, folds=7, rows=20, nth=140, hem=.05, style=col))
    look(name, name, wrap=col, top=None, apron=hem([(dk, .16)]), clothes=list(extra))

# ---------------------------------------------------------------- Nongqawuse: about fifteen, round cheeks, wide level eyes, short hair. The only true red in the film is hers.
NQ = {**MOUTH, F + "child": .30, F + "young": .70, UF + "young-averagemuscle-minweight": .55, "head/head-round": .45, "head/head-oval": .25, **lr("cheek/*-cheek-volume-incr", .45), **lr("cheek/*-cheek-bones-incr", .25), "chin/chin-triangle": .25, "nose/nose-scale-horiz-incr": .35, "nose/nose-scale-vert-decr": .25, "breast/breast-volume-vert-up": .0}
person("nong", NQ, size=1.04, prop=dict(hand=1.16, foot=1.10, head=(1.22, 1.17, 1.19), neck=.10, legs=1.0), style="woman", paint=cropped(1.02, back=.95), edges=["hair"], waist=2.75, top="halter", face=dict(x=.344, y=.452, w=.485, h=.176, iris=.128, cant=.03, bg=.120, bt=.050, ny=-.01, nw=.186), colours=skin("#643420", "#9c5f40", "#8b3d35"), ticks=T_(20, 14, 3, 8), skirt=dict(clear=1.0, folds=9, rows=28, nth=192, hem=.10, style="blk"))
look("nong", "nong", wrap="och", top=None, apron=hem([("blk", .14), ("och", .14), ("blk", .14), ("och", .20), ("wht", .07)]), clothes=[bodice("och", "blk", painter=hide("och", "och_d", "och_l", 0, 1)), cloak("och", "blk", "och_l", 1, .1, .92, 2, tick="#4a120c"), beads(("bblue", "wht", "bblue", "wht", "wht"), 1.62), browband(), bangles("wht", "bblue", .78, .95, 3, "LR")])
look("nongbare", "nong", wrap="och", top=None, apron=hem([("blk", .14), ("och", .14), ("blk", .14), ("och", .20), ("wht", .07)]), clothes=[bodice("och", "blk", painter=hide("och", "och_d", "och_l", 0, 1)), beads(("bblue", "wht", "bblue", "wht", "wht"), 1.62), browband(), bangles("wht", "bblue", .78, .95, 3, "LR")])

# ---------------------------------------------------------------- the girl who was with her, and a herd boy
child("nomb", "honey", "blk", skin("#80472d", "#b47250", "#96463a"), True, [bodice("honey", "blk", painter=hide("honey", "honey_d", "honey_l")), beads(("wht", "honey_d", "wht"), 1.35)], .84, cropped(1.04), face=dict(cant=.02))
child("boy", "umb", "umb_l", skin("#4d281c", "#82492f", "#74302b"), False, [cloak("umb", "umb_d", "umb_l", -1, .3, .9, 4)], .92, cropped(1.0), face=dict(cant=.04, bt=.06))

# ---------------------------------------------------------------- the two strangers: nobody ever sees their faces clearly
herdsman("str1", {UM + "young-averagemuscle-averageweight": .8, M_ + "young": .6, M_ + "old": .4, "head/head-oval": .5}, skin("#4b3a44", "#7a6a78", "#5a4450"), "mist", side=1, prop=dict(legs=1.12, neck=.16), low=-1.0, seed=3, clear=1.6)
herdsman("str2", {UM + "young-averagemuscle-minweight": .8, M_ + "young": 1, "head/head-round": .3}, skin("#4b3a44", "#7a6a78", "#5a4450"), "mist", side=-1, prop=dict(legs=1.06, neck=.10), low=-1.0, seed=8, clear=1.6)

# ---------------------------------------------------------------- a chief: heavy, grey in the beard, a leopard hide on one shoulder, an ivory ring
def salt(D, A, id, n, hd, hy, zz, x): w = id == ID["hair"]; id[w & (np.abs(x) > .62) & (hy < .8)] = ID["greyh"]
man("chief", {UM + "old-averagemuscle-maxweight": .7, M_ + "old": .6, M_ + "young": .4, "head/head-square": .5, "head/head-fat-incr": .4, "chin/chin-width-incr": .5, "nose/nose-scale-horiz-incr": .8, **lr("cheek/*-cheek-bones-incr", .4)}, skin("#43241a", "#764632", "#682d28"), "clay_", ("clay__l", "clay__d"), belt=("clay__d", "clay_"), prop=dict(torso=(1.10, 1.06), legs=1.0, hand=1.36), skirt=dict(clear=2.0, folds=9, rows=26, nth=176, hem=.05, style="clay_"), paint=cropped(1.06, extra=salt), face=dict(x=.350, w=.41, h=.128, nw=.25, bt=.10), wrinkles=1)
look("chief", "chief", wrap="clay_", top=None, apron=hem([("clay__d", .12)]), clothes=[cape(1, -.35), beads(("tusk", "blk", "tusk"), 1.40), beard("greyh", .34, .20, "#6a6066"), bangles("tusk", "tusk_d", .08, .30, 1, "R", .22)])

# ---------------------------------------------------------------- the father: thin, long in the face, deep lines; it is his herd that dies
herdsman("father", {UM + "young-averagemuscle-minweight": .8, M_ + "young": .55, M_ + "old": .45, "head/head-rectangular": .45, "head/head-scale-vert-incr": .3, **lr("cheek/*-cheek-bones-incr", .8), **lr("cheek/*-cheek-inner-decr", .5), "nose/nose-scale-vert-incr": .3, "nose/nose-scale-horiz-incr": .4, "chin/chin-prominent-incr": .3}, skin("#6a3a26", "#a0654a", "#7e382f"), "taw", face=dict(x=.338, w=.43, h=.138, nw=.205, bt=.082), prop=dict(legs=1.06, neck=.12), paint=cropped(1.04, extra=chinb), seed=2, wrinkles=1)

# ---------------------------------------------------------------- three generations of one house
herdsman("gran", {M_ + "old": 1., UM + "old-averagemuscle-minweight": .8, "head/head-oval": .4, **lr("cheek/*-cheek-bones-incr", .8), "nose/nose-scale-horiz-incr": .55, "chin/chin-height-incr": .2}, skin("#4d2a1e", "#83503a", "#6c312b"), "smoke_", face=dict(w=.41, h=.120, nw=.23, bt=.085, top=.74), paint=cropped(1.12, "woolw", 1.0, extra=greycurls), extra=[beard("woolw", .40, .20, "#a79f92")], side=-1, clear=2.2, seed=5, wrinkles=2)
herdsman("war", {UM + "young-maxmuscle-averageweight": .8, M_ + "young": .8, M_ + "old": .2, "head/head-diamond": .4, "chin/chin-width-incr": .4, "nose/nose-scale-horiz-incr": .7, **lr("cheek/*-cheek-bones-incr", .5)}, skin("#552e20", "#8b553d", "#73352d"), "umb", face=dict(w=.42, h=.134, nw=.235, bt=.094), prop=dict(torso=(1.06, 1.02)), paint=cropped(1.02, extra=moust), seed=7, clear=4.6)
herdsman("youth", {UM + "young-averagemuscle-averageweight": .7, M_ + "young": 1, "head/head-round": .3, "head/head-oval": .3, "nose/nose-scale-horiz-incr": .5}, skin("#6d3b27", "#a4684c", "#83392f"), "honey", face=dict(w=.47, h=.162, iris=.118, nw=.20, bt=.060), prop=dict(legs=1.05, neck=.12), paint=cropped(1.02), extra=[browband(("wht", "blk", "wht"))], side=-1, seed=9)

# ---------------------------------------------------------------- the people
lady("w1", {UF + "young-averagemuscle-averageweight": .8, "head/head-oval": .5, **lr("cheek/*-cheek-bones-incr", .6), "nose/nose-scale-horiz-incr": .45}, skin("#532b1e", "#884e36", "#80342f"), "umb", face=dict(w=.45, h=.152, cant=.05, bt=.055, nw=.20), cl=cloak("umb", "umb_d", "umb_l", 1, .1, .9, 1), wrapc="char_", extra=[beads(("wht", "umb_d", "wht"), 1.45)])
lady("w2", {F + "young": .4, F + "old": .6, UF + "young-averagemuscle-maxweight": .6, "head/head-round": .45, **lr("cheek/*-cheek-volume-incr", .5), "nose/nose-scale-horiz-incr": .65}, skin("#7d452c", "#b06c4b", "#8f4037"), "cream", face=dict(w=.43, h=.144, nw=.222, bt=.060), cl=cloak("taw", "taw_d", "taw_l", -1, .1, .9, 6), wrapc="taw", wrinkles=1)
lady("w3", {F + "old": .45, F + "young": .55, UF + "young-averagemuscle-averageweight": .5, "head/head-oval": .4, **lr("cheek/*-cheek-bones-incr", .8), "nose/nose-scale-horiz-incr": .75, "chin/chin-prominent-incr": .3}, skin("#42231a", "#744430", "#642a26"), "char_", face=dict(w=.40, h=.128, nw=.232, bt=.055, top=.74), cl=cloak("smoke_", "smoke__d", "smoke__l", 1, .0, .9, 3), wrapc="cream", wrinkles=2, prop=dict(legs=.93), edge="cream")
lady("w4", {UF + "young-averagemuscle-minweight": .8, "head/head-triangular": .3, "head/head-scale-vert-incr": .3, "neck/neck-scale-vert-incr": .4}, skin("#8a4e33", "#bd7a57", "#99483c"), "clay_", face=dict(w=.47, h=.162, nw=.176, bt=.050), cl=None, wrapc="honey", prop=dict(neck=.14, legs=1.05), extra=[beads(("wht", "bblue", "wht", "blk"), 1.55)])
herdsman("m1", {UM + "young-averagemuscle-averageweight": .8, M_ + "young": .6, M_ + "old": .4, "head/head-round": .4, "nose/nose-scale-horiz-incr": .7, "head/head-fat-incr": .3}, skin("#5b3121", "#90573e", "#78362d"), "char_", face=dict(w=.40, h=.132, nw=.24, bt=.080), paint=cropped(1.02, extra=chinb), side=-1, seed=1)
herdsman("m2", {UM + "young-maxmuscle-minweight": .8, M_ + "young": 1, "head/head-diamond": .4, **lr("cheek/*-cheek-bones-incr", .7)}, skin("#3f2119", "#70432f", "#5f2925"), "cream", face=dict(w=.45, h=.146, nw=.21, bt=.070), paint=cropped(1.0), side=1, seed=4, prop=dict(legs=1.06))
herdsman("m3", {M_ + "old": .8, M_ + "young": .2, UM + "old-averagemuscle-averageweight": .7, "head/head-rectangular": .4, "nose/nose-scale-vert-incr": .3}, skin("#754029", "#aa6a4b", "#83392f"), "clay_", face=dict(w=.41, h=.126, nw=.22, bt=.078), paint=cropped(1.08, "greyh"), side=1, seed=6, wrinkles=1)

# ---------------------------------------------------------------- the governor, in a dark frock coat
def frockcoat(a):
    x, y, z = a.T; h = body("gov").head; top, hip = h["neck01"][1], h["root"][1]; f = z > .15; i = np.full(len(a), ID["frock"]); v = np.abs(x) + .30 * (y - (top - 2.6)); i[f & (np.abs(x) < .46 * np.clip((y - top + 2.5) / 1.6, 0, 1))] = ID["linen"]; i[f & (np.abs(np.abs(x) - .46 * np.clip((y - top + 2.5) / 1.6, 0, 1) - .30) < .30) & (y > top - 2.5)] = ID["frock_l"]; i[f & (np.abs(x) < .16) & (y > top - 1.0)] = ID["frock_d"]; i[f & (np.abs(x) < .05) & (y < top - 2.5)] = ID["frock_d"]
    for k in range(4): i[f & (np.hypot(np.abs(x) - .34, y - (top - 2.8 - k * .72)) < .10)] = ID["bras"]
    i[y > top - .10] = ID["linen"]; return i
def govpaint(D, A):
    R, n, hd, hy, zz, x = _head(D, A); id = np.full(len(R), ID["skin"]); e = (np.abs(x) > .86) & (hy < .55) & (zz > -.3); id[hd & ~e & (hy > 1.10 - 1.05 * sstep(-zz, -.45, .25) + .03 * n + .05 * np.sin(x * 9))] = ID["hair"]; id[hd & ~e & (np.abs(x) > .70) & (hy > .05) & (zz < .45) & (zz > -.2)] = ID["hair"]; return id
person("gov", {"mouth/mouth-lowerlip-volume-decr": .6, "mouth/mouth-upperlip-volume-decr": .7, "macrodetails/caucasian-male-young": .45, "macrodetails/caucasian-male-old": .55, "macrodetails/universal-male-young-averagemuscle-minweight": .7, "head/head-rectangular": .5, "head/head-scale-vert-incr": .3, "chin/chin-prominent-incr": .3, "nose/nose-scale-vert-incr": .4, "nose/nose-hump-incr": .3, **lr("cheek/*-cheek-bones-incr", .4)}, prop=dict(hand=1.24, foot=1.20, head=(1.15, 1.15, 1.14), neck=.08, legs=1.04), paint=govpaint, edges=["hair"], art=moustache("hair"), face=dict(x=.328, y=.470, w=.36, h=.108, iris=.090, cant=-.03, bg=.090, bt=.064, ny=-.14, nw=.165), colours=dict(skin="#d9987a", skin_l="#f0c0a0", lip="#a8604e", hair="#5a4640", iris="#5b6f86"), wrinkles=1)
look("gov", "gov", skirt=False, top=None, clothes=[trousers("greyt", leg=1., tick="#3a3844"), shoes("char__d", .70), shirt("frock", sleeve=.96, hem=-1.7, neck=.02, paint=frockcoat, edges=["linen", "frock_l", "frock_d", "bras"], tick="#0f1428", off=.30)])
WEAR = {}
