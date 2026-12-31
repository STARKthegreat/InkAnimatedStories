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


# ---------------------------------------------------------------- red and white
for k, v in dict(alari="#b4231f", alari_d="#6d1218", alari_l="#d8483a", wht="#f7efe0", wht_d="#cbb6a4", etu="#26345f", etu_d="#141d3c", etu_l="#4a62a0", etu_l_d="#2c3e70", sany="#cda06c", sany_d="#8c6238", olive="#7f8640", olive_d="#4a4f28", mar="#7d2440", mar_d="#4a1428", sun_="#e8b23c", sun__d="#a4701c", sea="#2f7f78", sea_d="#195150", lace="#fdf8ee", lace_d="#d3c8c8", bras="#e2a93c", bras_d="#94601c", bras_l="#ffe08a", plait_l="#5b4650").items(): colour(k, v)
def squares(a, *q):
    """Sango's cloth: woven red strips with rows of white squares and small white dots."""
    x, y = a[:, 0] + .35 * a[:, 2], a[:, 1]; i = strips("alari", "alari_d", .74, .07)(np.c_[x, y, a[:, 2]]); u, v = x / .74, y / 2.3; f, r = np.abs((u % 1) - .5), v % 1; k = (np.floor(u) % 2 == 0); i[(r < .17) & k & (f < .40)] = ID["wht"]; i[(r > .20) & (r < .37) & ~k & (f < .40)] = ID["wht"]; i[(np.hypot(((u % 1) - .5) * .74, (r - .70) * 2.3) < .11) & k] = ID["wht"]; return i
def legsquares(a, *q):
    an = np.arctan2(a[:, 0] - np.sign(a[:, 0]) * .95, a[:, 2]); return squares(np.c_[an / math.pi * 8 * .74, a[:, 1], 0 * an])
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
# ---------------------------------------------------------------- Sango: square and heavy in the jaw, long eyes that turn up, thick straight brows, plaited hair drawn up high
SK = skin("#532a1c", "#8a4f36", "#7a332c")
SF = {**MOUTH, "mouth/mouth-scale-horiz-incr": .45, M_ + "young": 1, UM + "young-maxmuscle-averageweight": .9, "head/head-square": .55, "head/head-rectangular": .25, "chin/chin-width-incr": .65, "chin/chin-prominent-incr": .55, **lr("cheek/*-cheek-bones-incr", .65), "nose/nose-scale-horiz-incr": .55, "nose/nose-scale-vert-incr": .15, "torso/torso-vshape-incr": .7, "neck/neck-scale-horiz-incr": .3}
def plaits(extra=None):
    p = cornrows()
    def pt(D, A): id = p(D, A); R, n, hd, hy, zz, x = _head(D, A); extra and extra(D, A, id, n, hd, hy, zz, x); return id
    return pt
man("sango", SF, SK, "alari", ("wht", "alari_d"), prop=dict(hand=1.36, foot=1.24, head=(1.17, 1.15, 1.14), legs=1.05, torso=(1.08, 1.03), neck=.06), face=dict(x=.345, y=.468, w=.47, h=.142, iris=.112, cant=.075, bg=.095, bt=.118, ny=-.10, nw=.225), paint=plaits(moust))
KILT = lambda: tucked("alari", "alari_d", ("wht", "alari_d"), .55, belt=("wht", "wht_d"), bw=.60, painter=legsquares, off=.34)
CLOTH = lambda: knotted("alari", "wht", 1, slope=1.15, low=.2, painter=squares, tick="#5a0e14", off=.34)
def suku(col="hair", band="alari", high=.34, r0=.98):
    """Fine plaits that run up from the brow and the nape and are bound together on the crown."""
    keep = {}
    def area(r): keep["c"] = prep(r.b.kind)["hc"]; return (r.head > .5) & (r.hy > .62 - .30 * np.clip(-r.hz, 0, 1) + .26 * np.clip(r.hz, 0, 1)) & ~((np.abs(r.x) > .82) & (r.hy < .7))
    def amount(r): u = np.clip((r.hy - r0) / .30, 0, 1); return .11 + .14 * u
    def pt(a): q = a - keep["c"]; an = np.arctan2(q[:, 0], q[:, 2] + .12); i = np.full(len(a), ID[col]); i[np.abs(((an * 3.6) % 1) - .5) > .44] = ID["plait_l"]; h = q[:, 1]; i[(h > 1.48) & (h < 1.66)] = ID[band]; i[np.abs(h - 1.57) < .030] = ID["wht"]; return i
    return grown(area, col, off=amount, smooth=True, paint=pt, edges=["plait_l", band, "wht"], folds=0, drape=2, name="cloth", pull=lambda r: np.stack([-.62 * r.x * np.clip((r.hy - 1.0) / .25, 0, 1) ** 1.2, high * np.clip((r.hy - 1.0) / .22, 0, 1), -.62 * (r.hz + .1) * np.clip((r.hy - 1.0) / .25, 0, 1) ** 1.2], 1))
KNOT = lambda: suku()
BEADS = lambda: collar(["alari", "wht", "alari", "wht", "alari"], 1.72, off=.40)
look("sango", "sango", wrap="alari", skirt=False, top=None, clothes=[KILT(), CLOTH(), sash("wht", "wht_d", .62, .10), BEADS(), KNOT(), bangles()])
look("sangoseat", "sango", wrap="alari", skirt=False, top=None, clothes=[tucked("alari", "alari_d", ("wht", "alari_d"), .86, belt=("wht", "wht_d"), bw=.60, painter=legsquares, off=.30), CLOTH(), sash("wht", "wht_d", .62, .10), BEADS(), KNOT(), bangles()])
look("sangobare", "sango", wrap="alari", skirt=False, top=None, clothes=[KILT(), CLOTH(), sash("wht", "wht_d", .62, .10), KNOT()])

# ---------------------------------------------------------------- his three friends
man("elder", {M_ + "old": 1., UM + "old-averagemuscle-minweight": .9, "head/head-oval": .5, "head/head-scale-vert-incr": .45, "chin/chin-height-incr": .3, **lr("cheek/*-cheek-bones-incr", .9), **lr("cheek/*-cheek-inner-decr", .7), "nose/nose-scale-vert-incr": .4, "nose/nose-hump-incr": .3}, skin("#70412b", "#a56b4a", "#803d31"), "etu", ("wht", "etu_d"), prop=dict(legs=1.10, neck=.14, hand=1.34), paint=cropped(1.16, "woolw", 1.0, extra=greycurls), face=dict(x=.336, w=.42, h=.120, nw=.20, bt=.085, top=.74), wrinkles=2)
gown("elder", "elder", "etu", "wht", "etu", [("wht", .16), ("etu_d", .12), ("wht", .08)], strips("etu", "etu_d", .62, .07, "etu_l", 2.6), [beard("woolw", .70, .24, "#a79f92")], sleeve=.62, low=-1.3)
man("stout", {UM + "young-averagemuscle-maxweight": .95, M_ + "young": 1, "head/head-round": .65, "head/head-fat-incr": .65, **lr("cheek/*-cheek-volume-incr", .7), "nose/nose-scale-horiz-incr": .75, "chin/chin-width-incr": .4}, skin("#86492d", "#b87450", "#96463a"), "olive", ("sany", "olive_d"), prop=dict(legs=.93, torso=(1.14, 1.08)), paint=cropped(1.02), face=dict(x=.358, w=.42, h=.150, nw=.25, bt=.060, bg=.125))
gown("stout", "stout", "olive", "sany", "olive", [("sany", .24), ("olive_d", .12)], strips("olive", "olive_d", .70, .07, "sany", 3.2), [], sleeve=.56, low=-.2)
man("lad", {UM + "young-averagemuscle-minweight": .85, M_ + "young": 1, "head/head-triangular": .4, "head/head-diamond": .3, **lr("ears/*-ear-wing-incr", .8), **lr("cheek/*-cheek-bones-incr", .5), "nose/nose-scale-horiz-incr": .35, "chin/chin-prominent-incr": .2}, skin("#5e3323", "#93593d", "#7c372e"), "sany", ("mar", "sany_d"), prop=dict(legs=1.04, neck=.18, hand=1.28), paint=cropped(1.02), face=dict(x=.340, w=.48, h=.172, iris=.122, nw=.185, bt=.052))
look("lad", "lad", wrap="sany", skirt=False, top=None, clothes=[shortskirt("sany", "sany_d", ("mar", "mar_d"), .62, belt=("mar", "mar_d")), robe("sany", "mar", trim=("mar", "mar"), sleeve=.40, painter=strips("sany", "sany_d", .62, .08, "mar", 3.4))])

look("eldersit", "elder", wrap="etu", skirt=False, top=None, clothes=[shortskirt("etu", "etu_d", ("wht", "etu_d"), .86, belt=("wht", "wht_d")), robe("etu", "wht", trim=("wht", "wht"), sleeve=.62, low=-.2, painter=strips("etu", "etu_d", .62, .07, "etu_l", 2.6)), beard("woolw", .70, .24, "#a79f92")])
look("stoutsit", "stout", wrap="olive", skirt=False, top=None, clothes=[shortskirt("olive", "olive_d", ("sany", "olive_d"), .86, belt=("sany", "sany_d")), robe("olive", "sany", trim=("sany", "sany"), sleeve=.56, low=-.2, painter=strips("olive", "olive_d", .70, .07, "sany", 3.2))])

# ---------------------------------------------------------------- the family
GELE = lambda col, edge, puff=.52, line=.60: headwrap(col, edge, line, puff)
wife("wife1", {UF + "young-averagemuscle-averageweight": .8, "head/head-oval": .5, **lr("cheek/*-cheek-bones-incr", .6), "nose/nose-scale-horiz-incr": .45, "chin/chin-prominent-incr": .2}, skin("#4e281c", "#82492f", "#80342f"), "mar", "wht", 1, prop=dict(legs=1.03, neck=.12), face=dict(w=.46, h=.154, cant=.07, bt=.055, nw=.20), extra=[GELE("mar", "wht")])
wife("wife2", {UF + "young-averagemuscle-maxweight": .5, "head/head-round": .55, **lr("cheek/*-cheek-volume-incr", .6), "nose/nose-scale-horiz-incr": .35, "hip/hip-scale-horiz-incr": .4}, skin("#8a4d30", "#bd7a55", "#9c473c"), "sun_", "sea", 1, face=dict(w=.48, h=.166, iris=.120, cant=.03, nw=.185), extra=[GELE("sun_", "sea", .44)])
wife("wife3", {F + "young": .5, F + "old": .5, UF + "young-averagemuscle-averageweight": .6, "head/head-square": .4, "head/head-scale-vert-incr": .2, "nose/nose-scale-horiz-incr": .7, "chin/chin-width-incr": .3}, skin("#673722", "#9c6143", "#863d33"), "etu", "sun_", 1, face=dict(w=.42, h=.140, nw=.225, bt=.062), extra=[GELE("etu", "sun_", .48)], wrinkles=1)
def child(nm, col, ed, sk_, girl_, ex_, scale=.94, paint=None, face=None):
    dk = col + ("d" if col.endswith("_") else "_d") if col + "_d" not in ID else col + "_d"
    person(nm, {**MOUTH, (F if girl_ else M_) + "child": 1., "head/head-round": .6, **lr("cheek/*-cheek-volume-incr", .6), "chin/chin-triangle": .2}, size=1.0, prop=dict(hand=1.18, foot=1.16, head=(1.32, 1.25, 1.28), neck=.06, legs=1.0, scale=scale), paint=paint or cropped(1.05), edges=["hair"], waist=None, face=dict(dict(x=.345, y=.425, w=.50, h=.190, iris=.144, cant=.03, bg=.120, bt=.050, ny=-.02, nw=.168), **(face or {})), colours=sk_, ticks=T_(14, 12, 2, 8), **(dict(style="woman", top="halter") if girl_ else {}))
    look(nm, nm, wrap=col, skirt=False, top=None, clothes=[shortskirt(col, dk, (ed, dk), .42, belt=(ed, dk), bw=.4)] + ([bodice(col, ed, .95, painter=strips(col, dk, .62, .07))] if girl_ else []) + ex_)
child("boy", "alari", "wht", skin("#532a1c", "#8a4f36", "#7a332c"), False, [], .92, face=dict(cant=.075, bt=.075))
child("girl", "sun_", "alari", skin("#7a4229", "#ab6b49", "#8f3f36"), True, [cloudhair(puff=.10, line=.98, top=1.2)], .84, cornrows())

# ---------------------------------------------------------------- people of Oyo
person("ma", {**MOUTH, "mouth/mouth-scale-horiz-incr": .4, F + "old": 1., UF + "old-averagemuscle-maxweight": .4, "head/head-round": .4, "head/head-oval": .3, **lr("cheek/*-cheek-bones-incr", .7), "nose/nose-scale-horiz-incr": .75, "chin/chin-prominent-incr": .3}, size=.98, prop=dict(hand=1.28, foot=1.16, head=(1.20, 1.16, 1.17), neck=-.06, legs=.92), style="woman", wrinkles=2, paint=cropped(1.08, "greyh"), edges=["hair"], waist=2.7, top="halter", face=dict(x=.348, y=.452, w=.43, h=.140, iris=.108, cant=-.01, bg=.120, bt=.055, ny=-.05, nw=.232, top=.72), colours=skin("#4a261b", "#7c4830", "#6c2e29"), ticks=T_(60, 30, 14, 20), skirt=dict(clear=.8, folds=9, rows=30, nth=192, hem=.05, style="cotb"))
look("ma", "ma", wrap="sea", top=None, hoops=[dict(at=(.94, -.30, .02), r=.15, col="bras", fat=1.3)], apron=hem([("wht", .18), ("sea_d", .22)]), clothes=[bodice("sea", "wht", painter=strips("sea", "sea_d", .62, .09, "wht", 2.8)), shawl("wht", "wht_d", 1, strips("wht", "wht_d", .62, .06)), GELE("wht", "wht_d", .42, .60)])
wife("tw1", {UF + "young-averagemuscle-minweight": .8, "head/head-triangular": .35, "head/head-scale-vert-incr": .3, **lr("cheek/*-cheek-bones-incr", .8), "neck/neck-scale-vert-incr": .4}, skin("#7f452c", "#af6c4a", "#91413a"), "etu_l", "sun_", 1, prop=dict(neck=.14, legs=1.06), face=dict(w=.45, cant=.05, nw=.172), extra=[GELE("sany", "alari", .50)]) if "etu_l_d" in ID else None
man("tm1", {UM + "young-maxmuscle-averageweight": .75, M_ + "young": 1, "head/head-diamond": .5, "chin/chin-width-incr": .3, "nose/nose-scale-horiz-incr": .6, **lr("cheek/*-cheek-bones-incr", .5)}, skin("#40221a", "#724732", "#5e2a26"), "sany", ("etu", "sany_d"), belt=("etu", "etu_d"), prop=dict(legs=1.02), paint=cropped(1.02), extra=[], face=dict(w=.43, h=.138, nw=.23, bt=.088))
man("tm2", {UM + "young-maxmuscle-maxweight": .7, M_ + "young": .7, M_ + "old": .3, "head/head-square": .5, "head/head-fat-incr": .3, "chin/chin-width-incr": .6, "nose/nose-scale-horiz-incr": .8}, skin("#77402a", "#a9694a", "#833c32"), "mar", ("sany", "mar_d"), belt=("sany", "sany_d"), prop=dict(torso=(1.06, 1.02)), paint=cropped(1.02, extra=chinb), face=dict(w=.40, h=.130, nw=.245, bt=.10))
man("tm3", {UM + "young-averagemuscle-averageweight": .7, M_ + "young": 1, "head/head-oval": .7, "head/head-scale-vert-incr": .3, "nose/nose-scale-vert-incr": .4}, skin("#5d3222", "#92593e", "#79362d"), "wht", ("sea", "wht_d"), prop=dict(legs=1.05, neck=.10), face=dict(w=.44, h=.146, nw=.195, bt=.066))
gown("tm3", "tm3", "wht", "sea", "wht", [("sea", .22), ("wht_d", .12)], strips("wht", "wht_d", .62, .06, "sea", 3.0), [], sleeve=.52, low=-.2)

# ---------------------------------------------------------------- people who still call his name: Nigeria and Brazil, today
STR = lambda r=2.1: collar(["alari", "wht", "alari", "wht", "alari", "wht"], r, off=.42)
wife("priest", {UF + "young-averagemuscle-averageweight": .8, "head/head-diamond": .4, **lr("cheek/*-cheek-bones-incr", .85), "chin/chin-prominent-incr": .3, "nose/nose-scale-horiz-incr": .5}, skin("#5a2f20", "#935840", "#8a3632"), "alari", "wht", 1, prop=dict(neck=.10, legs=1.04), face=dict(w=.47, h=.150, cant=.08, nw=.21, bt=.062), paint=cornrows(), extra=[suku("hair", "wht", .30), STR(1.9)])
look("priest", "priest", wrap="alari", top=None, apron=hem([("wht", .22), ("alari_d", .16), ("wht", .10)]), clothes=[bodice("alari", "wht", painter=squares), sash("wht", "wht_d", .6, .1), suku("hair", "wht", .30), STR(1.9), bangles("wht", "alari")])
man("dr1", {UM + "young-averagemuscle-averageweight": .8, M_ + "young": 1, "head/head-round": .4, "nose/nose-scale-horiz-incr": .65, **lr("cheek/*-cheek-volume-incr", .3)}, skin("#47261b", "#7a4834", "#6c2f29"), "lace", ("alari", "lace_d"), prop=dict(legs=1.0), face=dict(w=.45, h=.146, nw=.23, bt=.075), paint=cropped(1.02, extra=chinb))
look("dr1", "dr1", wrap="lace", skirt=False, top=None, clothes=[trousers("lace", .93, off=.16, folds=30, tick="#a8a0a4"), robe("lace", "alari", trim=("alari", "alari"), sleeve=.50, low=-.4, painter=strips("lace", "lace_d", .62, .05)), kofia("alari", "wht")])
man("dr2", {UM + "young-averagemuscle-minweight": .8, M_ + "young": 1, "head/head-oval": .6, "nose/nose-scale-vert-incr": .3, "chin/chin-prominent-incr": .4}, skin("#7a432b", "#ad6d4d", "#8a4036"), "alari", ("wht", "alari_d"), prop=dict(legs=1.06, neck=.12), face=dict(w=.46, h=.154, nw=.19, bt=.058), paint=cropped(1.02))
look("dr2", "dr2", wrap="alari", skirt=False, top=None, clothes=[trousers("wht", .93, off=.16, folds=30, tick="#a8a0a4"), robe("alari", "wht", trim=("wht", "wht"), sleeve=.42, low=-.4, painter=strips("alari", "alari_d", .62, .06)), kofia("wht", "alari")])
def baiana(nm, shape, sk_, face, **k):
    wife(nm, shape, sk_, "lace", "lace_d", 1, face=face, skirt=dict(clear=3.6, folds=13, rows=28, nth=216, hem=.06, style="cotb"), **k); look(nm, nm, wrap="lace", top=None, apron=hem([("lace_d", .10), ("lace", .30), ("lace_d", .08), ("lace", .3), ("lace_d", .08)]), hoops=[dict(at=(.94, -.32, .02), r=.18, col="gold_l", fat=1.4)], clothes=[robe("lace", "lace_d", trim=("lace_d", "lace"), sleeve=.34, painter=strips("lace", "lace_d", .5, .05)), STR(2.2), headwrap("lace", "lace_d", .56, .50), bangles("bras", "bras_d")])
baiana("br1", {UF + "young-averagemuscle-maxweight": .5, "head/head-round": .4, **lr("cheek/*-cheek-volume-incr", .5), "nose/nose-scale-horiz-incr": .4}, skin("#7e452c", "#b2704e", "#a0453c"), dict(w=.48, h=.158, nw=.195, bt=.058))
baiana("br2", {F + "young": .4, F + "old": .6, UF + "young-averagemuscle-maxweight": .7, "head/head-square": .3, "head/head-fat-incr": .3, "nose/nose-scale-horiz-incr": .7}, skin("#4d291d", "#804d36", "#7a342e"), dict(w=.42, h=.140, nw=.23, bt=.065), wrinkles=1)
baiana("br3", {UF + "young-averagemuscle-minweight": .7, "head/head-oval": .5, **lr("cheek/*-cheek-bones-incr", .6)}, skin("#a2664a", "#cf9470", "#a8503f"), dict(w=.47, h=.156, cant=.05, nw=.175, bt=.055))

# ---------------------------------------------------------------- what is worn but is not part of the body
import headgear as hg
def crowned(p, t): return hg.crown(p)
def flop(cols, side=1): return lambda p, t: [hg.gobi(p, cols, side)]
def ears_(cols): return lambda p, t: hg.abeti(p, cols)
WEAR = dict(sango=crowned, sangoseat=crowned, elder=flop(("etu", "etu_d")), eldersit=flop(("etu", "etu_d")), stout=ears_(("olive", "sany")), stoutsit=ears_(("olive", "sany")), lad=flop(("mar", "mar_d"), -1), tm3=flop(("sea", "sea_d")))
