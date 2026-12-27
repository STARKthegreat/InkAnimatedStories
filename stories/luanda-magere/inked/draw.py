"""Draws a posed cast member: flat paint, traced ink, drawn marks, costume."""
import math
import numpy as np, cv2
import mh
from mh import nrm, rot, euler, X, Y, Z, Pose
from ink3d import *
from chars import *
GROUND = SOLE

def sstep(x, a=0., b=1.): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg_t(R, a, b): d = b - a; return ((R - a) @ d) / (d @ d)
def ring_noise(R, s=1.0): return .5 * np.sin(R[:, 0] * 9 * s + R[:, 2] * 7 * s) + .5 * np.sin(R[:, 1] * 11 * s + R[:, 0] * 5 * s)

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

def _bands(D, A, id, n, spec):
    """Painted rings on the limbs: (columns, from bone, to bone, low, high, colour)."""
    R = A[:, :3]; h = D["b"].head
    for cL, a, b, lo, hi, col in spec:
        for k, S in enumerate("LR"): m = A[:, cL + k] > .5; t = seg_t(R, h[a + "." + S], h[b + "." + S]); id[m & (t > lo + .006 * n) & (t < hi + .006 * n)] = ID[col]
def paint_bride(D, A):
    R = A[:, :3]; hc = D["hc"]; n = ring_noise(R); id = np.full(len(R), ID["skin"]); x, y, z = R.T; hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]; zz = z - hc[2]; ear = (np.abs(x) > .80) & (hy < .75) & (hy > -.25) & (zz > -.24)
    id[hd & ~ear & (hy > 1.10 - .95 * sstep(-zz, -.75, .25) + .015 * n - .9 * sstep(-zz, .25, .8))] = ID["hair"]
    _bands(D, A, id, n, [(5, "lowerarm01", "wrist", .70, .75, "blue"), (5, "lowerarm01", "wrist", .78, .83, "white"), (5, "lowerarm01", "wrist", .86, .91, "red"), (7, "lowerleg01", "foot", .84, .88, "white"), (7, "lowerleg01", "foot", .90, .94, "blue")]); return id
def paint_elder(D, A):
    R = A[:, :3]; hc = D["hc"]; n = ring_noise(R); id = np.full(len(R), ID["skin"]); x, y, z = R.T; hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]; ear = np.abs(x) > .98
    id[hd & ~ear & (z < hc[2] + .15) & (hy > -.05 + .08 * n)] = ID["cream_d"]; _bands(D, A, id, n, [(7, "lowerleg01", "foot", .80, .90, "white")]); return id
def paint_man(D, A):
    R = A[:, :3]; hc = D["hc"]; n = ring_noise(R); id = np.full(len(R), ID["skin"]); x, y, z = R.T; hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]; zz = z - hc[2]; ear = (np.abs(x) > .86) & (hy < .75) & (zz > -.24)
    id[hd & ~ear & (hy > 1.02 - .85 * sstep(-zz, -.7, .2) + .02 * n - .7 * sstep(-zz, .3, .8))] = ID["hair"]; _bands(D, A, id, n, [(5, "lowerarm01", "wrist", .84, .92, "white"), (7, "lowerleg01", "foot", .84, .92, "white")]); return id
PAINT = {"luanda": paint_luanda, "warrior": paint_warrior, "bride": paint_bride, "elder": paint_elder, "man": paint_man}
EDGES = {"luanda": ["red", "white", "beard", "hair"], "warrior": ["red", "white", "hair"], "bride": ["red", "white", "blue", "hair"], "elder": ["white", "cream_d"], "man": ["white", "hair"]}

# ---------------------------------------------------------------- cloth
BELTS = {"hide": (1.6, "red", "fringe"), "red": (1.1, "gold", "stitch"), "warrior_o": (1.1, "gold", "stitch"), "dress": (.62, "blue", "beads"), "robe": (0, None, "beads"), "plain": (.62, "red", "stitch")}
class Skirt:
    """A hanging wrap: rings that rest on the hips and are pushed out by the legs, with folds that lag behind."""
    def __init__(s, b, top, length, col, flare=.10, folds=9, seed=0, nth=96, rows=16, waist=None, hem=.05, style=None, stripe=False):
        s.style = style or col; s.stripe = stripe; s.b, s.top, s.len, s.col, s.fl, s.k, s.nth, s.rows, s.hem = b, top, length, col, flare, folds, nth, rows, hem; s.prev = None; rng = np.random.default_rng(seed)
        th = np.linspace(0, 2 * np.pi, nth, endpoint=False); s.th = th; s.fold = sum(a * np.sin(f * th + p) for a, f, p in zip((.55, .35, .3), (folds, folds * 1.7 // 1, folds // 2), rng.uniform(0, 6, 3)))
        s.jag = rng.uniform(-1, 1, nth); q = []
        for r in range(rows - 1):
            for t in range(nth): q.append([r * nth + t, r * nth + (t + 1) % nth, (r + 1) * nth + (t + 1) % nth, (r + 1) * nth + t])
        s.T = tris(q); V = b.V0[np.unique(b.quads0)]; s.wst = V[np.abs(V[:, 1] - top) < .35]; s.wst = s.wst[np.abs(s.wst[:, 0]) < 2.6]
    def step(s, p, lag=.45):
        hR, hp = p.Rg["root"], p.P["root"]; h0 = s.b.head["root"]; D = prep(s.b.kind)
        if not hasattr(s, "ids"):
            P = D["parts"]; arm = P["armL"] + P["armR"]; s.ids = np.where((arm < .3) & (D["R"][:, 1] < s.top + .6) & (D["R"][:, 1] > GROUND + 1.2))[0]; s.ids = s.ids[np.isin(s.ids, np.unique(D["T"]))][::3]
        V = (s.V[s.ids] - hp) @ hR; off = np.array([0, s.top, h0[2] + .5]) - h0; rad = np.zeros((s.rows, s.nth)); cen = np.zeros((s.rows, 3)); th = np.arctan2(V[:, 0] - off[0], V[:, 2] - off[2]) % (2 * np.pi); rr = np.hypot(V[:, 0] - off[0], V[:, 2] - off[2]); bi = (th / (2 * np.pi) * s.nth).astype(int) % s.nth
        k = np.hanning(13); k /= k.sum(); cur = None; drop = s.len / (s.rows - 1)
        for r in range(s.rows):
            f = r / (s.rows - 1); y = off[1] - f * s.len; cen[r] = off + [0, -f * s.len, 0]; m = np.abs(V[:, 1] - y) < .42; tgt = np.zeros(s.nth); np.maximum.at(tgt, bi[m], rr[m])
            # stretch across gaps like cloth: convex hull of the ring
            tgt = np.maximum(tgt, .9); an = s.th[tgt > 0]; pt = np.c_[np.sin(an), np.cos(an)] * tgt[tgt > 0][:, None]; dirs = np.c_[np.sin(s.th), np.cos(s.th)]; sup = (dirs @ pt.T).max(1); hull = np.array([np.min(sup / np.maximum(dirs @ q, 1e-2)) for q in dirs]) if len(pt) else tgt
            t = hull + .14 + .04 * f; t = np.convolve(np.r_[t[-6:], t, t[:6]], k, "valid"); t = np.maximum(t, hull + .10)
            if cur is not None: t = np.maximum(t, cur - .16 * drop) if f > .15 else t       # cloth falls, it doesn't tuck in
            if cur is not None and f <= .4: t = np.minimum(t, cur + 3.4 * drop)
            cur = t; rad[r] = t
        if s.prev is not None: w = np.linspace(0, lag, s.rows)[:, None]; rad = np.maximum(rad * (1 - w) + s.prev * w, rad - .02)
        s.prev = rad.copy(); f = np.linspace(0, 1, s.rows)[:, None]; u = np.stack([np.sin(s.th), 0 * s.th, np.cos(s.th)], 1); R = rad + (s.fold[None] + .3) * .12 * f ** 1.1; L = cen[:, None, :] + R[..., None] * u[None]; L[-1, :, 1] += s.hem * s.jag
        P = L.reshape(-1, 3) @ hR.T + hp; u2 = np.repeat(u[None], s.rows, 0).reshape(-1, 3) @ hR.T; lo = GROUND + .06 + .05 * np.repeat(np.linspace(1, 0, s.rows), s.nth); dip = np.maximum(lo - P[:, 1], 0)       # cloth that reaches the ground spreads over it
        P[:, 1] += dip; P += u2 * [1, 0, 1] * (dip * .55)[:, None]; s.P3 = P; return s.P3


def spear_mesh(tail, tip, r=.085, blade=2.6, bw=.42):
    """Shaft, crimson binding and a leaf blade with a ridge. Returns V, T, mat."""
    tail, tip = np.asarray(tail, float), np.asarray(tip, float); d = nrm(tip - tail); L = np.linalg.norm(tip - tail); a = nrm(np.cross(d, Y if abs(d[1]) < .9 else X)); b = np.cross(d, a); V, T, M = [], [], []
    def tube(ts, rs, mat, rx=1., rz=1., n=14, cap=True):
        i0 = len(V)
        for t, q in zip(ts, rs):
            for k in range(n): an = 2 * math.pi * k / n; V.append(tail + d * t + a * math.cos(an) * q * rx + b * math.sin(an) * q * rz)
        for i in range(len(ts) - 1):
            for k in range(n): A, B, Cc, E = i0 + i * n + k, i0 + i * n + (k + 1) % n, i0 + (i + 1) * n + (k + 1) % n, i0 + (i + 1) * n + k; T.extend([[A, B, Cc], [A, Cc, E]]); M.extend([mat, mat])
    Ls = L - blade; tube(np.linspace(0, Ls, 40), [r] * 40, ID["wood"]); tube(np.linspace(Ls - .55, Ls + .12, 6), [r * 1.45, r * 1.6, r * 1.5, r * 1.6, r * 1.5, r * 1.2], ID["red"])
    shaft = Mesh(np.array(V), np.array(T), np.array(M), "spear"); V, T, M = [], [], []; ts = np.linspace(0, 1, 40); wd = bw * np.sin(np.pi * ts ** .62) ** .85 * (1 - .15 * ts); wd[-1] = .004; wd[0] = r
    for side, back in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        i0 = len(V)
        for t, w in zip(ts, wd): c = tail + d * (Ls + t * blade); V.extend([c + b * back * (.11 * (1 - t) + .012), c + a * side * w])
        for i in range(len(ts) - 1): A = i0 + 2 * i; T.extend([[A, A + 1, A + 3], [A, A + 3, A + 2]]); m = ID["steel"] if side < 0 else ID["steel_d"]; M.extend([m, m])
    return [shaft, Mesh(np.array(V), np.array(T), np.array(M), "blade", contour=False)]

# ---------------------------------------------------------------- the character
def waist(kind): return {"luanda": 2.7, "warrior": 2.4}.get(kind, body(kind).head["root"][1] + .95)
def garment(look, seed=0):
    """The hanging part of each costume."""
    L = LOOKS[look]; k, col = L["kind"], L["wrap"]; b = body(k); w = waist(k)
    if k == "luanda": return Skirt(b, 2.7, 4.3, "hide", seed=seed)
    if k == "warrior": return Skirt(b, 2.4, 3.85, col, folds=11, seed=seed, style="red")
    if k == "bride": return Skirt(b, w, w - GROUND - 1.15, col, folds=8, seed=seed, rows=26, hem=.04, style="dress")
    if k == "elder": return Skirt(b, w, w - GROUND - 1.35, col, folds=7, seed=seed, rows=22, hem=.04, style="robe", stripe=True)
    return Skirt(b, w, 4.6, col, folds=9, seed=seed, style="plain")

class Actor:
    def __init__(s, look): s.look, s.L = look, LOOKS[look]; s.kind = s.L["kind"]; s.D = prep(s.kind)
    def meshes(s, p, skirt=None, extra=(), ex=None):
        D = s.D
        if ex and any(k in ex for k in GEOM): p.v0 = p.b.skin(p.Rg, p.P, face_shape(D, ex))
        V = p.verts(); s.V = V; m = Mesh(V, D["T"], np.full(len(D["T"]), ID["skin"]), "body", quiet=D["quiet"]); P = D["parts"]
        m.A = np.column_stack([D["R"], P["head"], P["neck"], P["armL"], P["armR"], P["legL"], P["legR"], P["handL"], P["handR"]]); m.paint = lambda a: PAINT[s.kind](D, a); out = [m]
        if skirt is not None:
            skirt.V = V; sm = Mesh(skirt.step(p), skirt.T, np.full(len(skirt.T), ID[skirt.col]), "skirt"); out.append(sm)
            if skirt.stripe:
                f = np.repeat(np.linspace(0, 1, skirt.rows), skirt.nth); sm.A = np.c_[np.sin(skirt.th)[np.arange(len(f)) % skirt.nth], np.cos(skirt.th)[np.arange(len(f)) % skirt.nth], f]; base = ID[skirt.col]
                def pt(a, base=base): th = np.arctan2(a[:, 0], a[:, 1]) + .62 - .10 * a[:, 2] + .012 * np.sin(a[:, 2] * 40); return stripe_id(th * 2.1, base)
                sm.paint = pt
        out += cloth(s, p); [out.extend(e if isinstance(e, list) else [e]) for e in extra]; return out

def stripe_id(d, base):
    id = np.full(len(d), base); r, w = (ID["red"], ID["white"]) if base != ID["red"] else (ID["blue_d"], ID["white"]); a = np.abs(d); id[a < .34] = r; id[a < .15] = w; return id

GEOM = ("open", "jawx", "smile", "stretch", "pop", "sneer", "puff", "smirk")
EX0 = dict(lid=.25, low=0., look=(0, 0), tilt=.0, brow=0., knit=0., arch=0., open=0., teeth=0., smile=0., wide=1., squint=(0, 0), pop=(0, 0), pupil=1., jawx=0., stretch=0., sneer=0., puff=0., smirk=0., sweat=0., tear=0.)
def two(v): return v if hasattr(v, "__len__") else (v, v)
def face_shape(D, ex):
    """The head itself changes shape: the jaw drops, corners pull, the skull stretches and squashes."""
    b = D["b"]; V = b.V0.copy(); e = dict(EX0); e.update(ex); F = FACE[b.kind]; hc = D["hc"]
    if "hw" not in D: D["hw"] = np.clip(b.W[:, [i for i, k in enumerate(b.order) if k.startswith(("head", "jaw", "special", "ocul", "orbic", "oris", "levator", "temporalis", "risorius", "tongue", "eye"))]].sum(1), 0, 1)
    w = D["hw"]; q = V - hc; x, y, z = q.T; my, s = F["my"], F["mw"] / .25; fr = sstep(z, -.25, .55); d = np.zeros_like(q)
    jaw = sstep(my + .02 - y, 0, .10) * fr; d[:, 1] -= jaw * e["open"] * .62 * (.75 + .25 * sstep(z, .4, 1.)); d[:, 2] -= jaw * e["open"] * .12; d[:, 0] += jaw * e["jawx"] - jaw * x * .16 * e["open"]
    for sd in (-1, 1):
        sm = e["smile"] + e["smirk"] * sd; c = np.exp(-(((x - sd * F["mw"] * 1.05) / .26) ** 2 + ((y - my) / .22) ** 2)) * (z > .1); d[:, 0] += c * sd * .11 * abs(sm); d[:, 1] += c * .12 * sm
        ch = np.exp(-(((x - sd * F["x"] * 1.45) / .28) ** 2 + ((y - my - .34) / .22) ** 2)) * (z > .0); up = max(0, sm) * .8 + max(0, e["sneer"] * sd); d[:, 1] += ch * .10 * up; d[:, 2] += ch * (.09 * up + .12 * e["puff"]); d[:, 0] += ch * sd * .10 * e["puff"]
        pp = two(e["pop"])[0 if sd < 0 else 1]; br = np.exp(-(((x - sd * F["x"]) / .30) ** 2 + ((y - F["y"] - .22) / .22) ** 2)) * (z > .1); d[:, 1] += br * .16 * max(0, pp); d[:, 2] += br * .05 * max(0, pp)
    V = V + d * w[:, None]
    if e["stretch"]: st = e["stretch"]; q = V - hc; y0 = my - .75; V[:, 1] += w * np.clip(q[:, 1] - y0, 0, 9) * st; k = 1 / (1 + st) ** .6 - 1; V[:, 0] += w * q[:, 0] * k; V[:, 2] += w * q[:, 2] * k * .5
    return V

_cl = {}
def cloth(act, p):
    """Garments grown out of the body surface: fleece, wraps, caps; and the bride's neck rings."""
    D = act.D; R, T = D["R"], D["T"]; hc = D["hc"]; h = D["b"].head; kind = act.kind; key = act.look; L = act.L; out = []
    if key not in _cl:
        n = ring_noise(R, .6); P = D["parts"]; x, y, z = R.T; bad = (P["head"] + P["neck"]) > .45; sets = []; w0 = waist(kind); ny = h["neck01"][1]; uy = h["upperarm01.L"][1]
        if kind == "luanda":
            c = h["upperarm01.L"] + np.array([-.25, .3, 0]); d = np.linalg.norm((R - c) / [1.75, 1.75, 2.2], axis=1); sets.append(((d < 1 + .08 * n) & (x > .55) & ~bad, .30 * np.clip((1.05 - d) / .35, .25, 1), "cream", "fleece"))
        else:
            arm = np.maximum(P["armL"], P["armR"]); torso = ~bad & (arm < .5) & (y > w0 - 1.3)
            if kind == "bride": sel = torso & (y < uy + .62 + .02 * n) & (np.abs(x) > (y - (ny - 1.75)) * .42 + .01 * n) & (np.abs(x) < 1.9)
            else: sel = torso & (y - (ny - .75 + .75 * x) < .05 * n) & (y < uy + .75)
            sets.append((sel, np.full(len(R), .10), L["wrap"], "wrap"))
        if L.get("cap"): hy = y - hc[1]; sel = (P["head"] > .5) & (hy > 1.02 + .02 * n - .10 * (z - hc[2])) ; sets.append((sel, .13 + .10 * np.clip((hy - 1.0) / .25, 0, 1), "cream", "cap"))
        _cl[key] = []
        for sel, off, mat, name in sets: ts = T[sel[T].all(1)]; used, inv = np.unique(ts, return_inverse=True); _cl[key].append((used, inv.reshape(-1, 3), off[used], mat, name))
    N0 = vnormals(act.V, T)
    for used, t, off, mat, name in _cl[key]:
        N = N0[used]; m = Mesh(act.V[used] + N * off[:, None], t, np.full(len(t), ID[mat]), name, quiet=np.ones(len(used), bool) if name in ("fleece", "cap") else None); out.append(m)
        if name == "wrap" and L.get("stripe"):
            m.A = R[used]; sh = h["upperarm01.L"]; m.paint = lambda a, sh=sh, base=ID[mat]: stripe_id((a[:, 0] - sh[0] * .52) * .86 - (a[:, 1] - sh[1]) * .50 * np.where(a[:, 2] > -.2, 1, -9), base)
        if name == "cap": m.A = R[used]; m.paint = lambda a: np.where(np.sin(a[:, 0] * 3.4 + 1.9) * np.sin(a[:, 2] * 2.4 + a[:, 1] * 3.1 + 1.4) + .22 * np.sin(a[:, 0] * 7 + a[:, 2] * 5) > .42, ID["patch"], ID["cream"])
    if L.get("rings"):
        k = L["rings"]; cols = ["red", "white", "blue", "gold", "white", "red", "blue"][:7 if k == 1 else 3]; nn = len(cols); a0 = h["neck01"] + [0, -.10, .20]; a1 = h["neck01"] + [0, (h["head"][1] - h["neck01"][1]) * (.50 if k == 1 else .1), .34]
        for i, c in enumerate(cols):
            f = i / max(1, nn - 1); c0 = a0 * (1 - f) + a1 * f; r = (.98 - .34 * f) if k == 1 else .86 - .12 * f; tw = .078 if k == 1 else .06; th = np.linspace(0, 2 * np.pi, 40, endpoint=False); ph = np.linspace(0, 2 * np.pi, 8, endpoint=False); bone = "neck01" if f < .7 else "neck02"
            V = np.array([[(r + tw * math.cos(q)) * math.sin(t), tw * 1.05 * math.sin(q) + (.16 - .16 * f) * (-math.cos(t) * .9), (r * .92 + tw * math.cos(q)) * math.cos(t)] for t in th for q in ph]) + c0; V = p.P[bone] + (V - h[bone]) @ p.Rg[bone].T; ch = p.P["spine01"] + (np.array([0, 0, 0]) - 0) * 0
            Q = [[a * 8 + b, ((a + 1) % 40) * 8 + b, ((a + 1) % 40) * 8 + (b + 1) % 8, a * 8 + (b + 1) % 8] for a in range(40) for b in range(8)]; TT = tris(Q); mt = np.full(len(Q), ID[c]); out.append(Mesh(V, TT, np.r_[mt, mt], "ring"))
    return out

def tufts(p, amp, step, rng, side=1):
    """Turn an edge into fleecy scallops. Returns the scalloped polyline."""
    q = resample(np.asarray(p, float)[:, :2], step); d = np.gradient(q, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1); n /= np.hypot(*n.T)[:, None] + 1e-9; o = []
    for i in range(len(q) - 1):
        a = amp * rng.uniform(.5, 1.3); o += [q[i], q[i] * .8 + q[i + 1] * .2 + n[i] * side * a, q[i] * .3 + q[i + 1] * .7 + n[i] * side * a * .9]
    return catmull(np.array(o + [q[-1]]), 5)

def crop_box(cam, ms, pad=0, extra=None):
    """Frame-px box round some meshes, or None if off screen."""
    P = np.concatenate([m.V for m in ms] + ([extra] if extra is not None else [])); q = cam.proj(P); q = q[q[:, 2] > .6]
    if not len(q): return None
    x0, y0 = np.floor(np.maximum(q[:, :2].min(0) - pad, 0)).astype(int); x1, y1 = np.ceil(np.minimum(q[:, :2].max(0) + pad, [W, H])).astype(int)
    return (int(x0), int(y0), int(x1), int(y1)) if x1 - x0 > 4 and y1 - y0 > 4 else None

ORDER = {"blade": .95, "spear": .8, "ring": .6, "prop": .85}
def scene_for(fig, cam, box, scale=SS):
    sc = Scene(cam, scale, box); [sc.add(m) for m in fig.ms]; return sc

def render(actor, pose, cam, expr=None, skirt=None, extra=(), boil=0., lw=1.0, shadow_dir=None, sprites=True, scale=SS, sway=None, tone=None, grade=None, sc=None, ms=None, others=(), cracks=None, shade_k=1., after=None, locks=()):
    """One figure as an ink layer. Returns a Canvas (its .sc.box says where it sits), or None when out of frame."""
    D = actor.D; ex = expr or {}; ms = ms or actor.meshes(pose, skirt, extra, ex)
    if sway is not None: SWAY[:] = sway
    if sc is None:
        hp = pose.at("head", (0, .6, 0)); box = crop_box(cam, ms, 260 if after or locks else 14, hp + np.array([[-2.6, -1, 0], [2.6, -1, 0], [0, 3.9, 0], [0, 1, -3], [0, 1, 3]]) if actor.L.get("plumes") or actor.L.get("mane") else None)
        if box is None: return None
        sc = Scene(cam, scale, box); [sc.add(m) for m in ms]
    cam = sc.cam; cv = Canvas(sc); V = actor.V; R, T, hc = D["R"], D["T"], D["hc"]; k = sc.k
    headp = pose.at("head", (0, .4, 0)); z = cam.proj(headp[None])[0, 2]; ppu = cam.f / max(z, 1); W0 = lw * np.clip(4.6 * (ppu / 120) ** .42, 1.5, 8.5); cv.zref = z
    fwd = pose.Rg["head"] @ Z; facing = float(np.dot(nrm(cam.pos - headp), fwd))
    set_tone(cv, tone, grade)
    if sprites: crown(actor, pose, cam, cv, W0, ppu, facing, boil, True, ex)
    idm = paint_scene(sc, cv)
    shade(sc, cv, idm, list(ms) + list(others), cam, shadow_dir if shadow_dir is not None else nrm(nrm(cam.pos - headp) * [1, 0, 1]) * .75 + np.array([0, 1., 0]) - .35 * cam.R[0], shade_k)
    cloth_marks(actor, pose, cam, cv, W0, ppu, boil, skirt, ms)
    L = sc.contours(eps=.10, minlen=9); bodymask = (sc.ib >= 0) & (sc.ib < sc.off[1])
    for i, q in region_lines(idm, [ID[e] for e in EDGES[actor.kind]], bodymask, k): cv.line(q, W0 * .62, seed=i, sm=3, boil=boil, taper=14)
    for j, m in enumerate(ms):
        if j and getattr(m, "paint", None) is not None:
            mk = (sc.ib >= sc.off[j]) & (sc.ib < sc.off[j + 1])
            for i, q in region_lines(idm, [ID["white"], ID["patch"]] + ([ID["red"]] if m.mat[0] != ID["red"] else [ID["blue_d"]]), mk, k): cv.line(q, W0 * .45, seed=i, sm=3, boil=boil, taper=8)
    marks(actor, pose, cam, cv, W0, ppu, boil, ex, facing)
    ink_contours(cv, L, W0, ppu, boil)
    if cracks: draw_cracks(actor, cam, cv, W0, boil, **cracks)
    if sprites: crown(actor, pose, cam, cv, W0, ppu, facing, boil, False, ex)
    for lk in locks: lock(cv, cam, W0, ppu, boil, **lk)
    if after: after(cv, cam, W0, ppu)
    return cv

def paint_scene(sc, cv):
    """Flat colours: per triangle, or per pixel where a mesh has its own paint function."""
    idm = sc.matbuf()
    for i, (m, _) in enumerate(sc.meshes):
        if getattr(m, "paint", None) is not None:
            ys, xs, a = attr(sc, i, m.A)
            if len(ys): idm[ys, xs] = m.paint(a)
    m = idm >= 0; cv.c[m] = cv.lut[idm[m]]; cv.a[m] = 255; return idm

def set_tone(cv, tone=None, grade=None):
    """Colour change for a whole figure: `tone` maps colours (skin to stone), `grade` multiplies them (night, firelight)."""
    if tone is None and grade is None: cv.tone = None; cv.lut = LUT; return
    g = np.array(grade if grade is not None else (1, 1, 1), np.float32)[::-1]; f = lambda c: np.clip((tone(c) if tone else c) * g, 0, 255); cv.lut = f(LUT.astype(np.float32)).astype(np.uint8); memo = {}
    def t(c):
        c = tuple(int(v) for v in c)
        if c not in memo: memo[c] = tuple(float(v) for v in f(np.array([c], np.float32))[0])
        return memo[c]
    cv.tone = t

def ink_contours(cv, L, W0, ppu, boil):
    for l in L:
        nm = l["mesh"].name; w = W0 * ORDER.get(nm, 1) * l["mesh"].lw * (.72 if l["kind"] == "mat" else 1); q = l["p"]
        if nm == "skirt" and l["kind"] == "border" and getattr(l["mesh"], "noseam", 0): continue
        if nm == "fleece":
            if l["len"] < 1.2 * ppu: continue
            w3 = tufts(q, .13 * ppu, .24 * ppu, np.random.default_rng(5), -1); cv.poly(np.vstack([w3, np.asarray(q)[::-1, :2]]), C["cream"]); cv.line(w3, w * .8, sm=1, seed=1, boil=boil, taper=8); continue
        cv.line(q, w, sm=3, seed=int(l["len"]) % 7, boil=boil, taper=min(26, .3 * ppu))

def shade(sc, cv, idm, ms, cam, L, amt=1.):
    """One flat drop shadow, cast by the figure on itself (under the chin, arms and hems). No modelling."""
    L = nrm(np.asarray(L, float)); q2 = 2; zb2, ok2 = sc.zb[::q2, ::q2], (sc.ib >= 0)[::q2, ::q2]; ys, xs = np.where(ok2)
    if not len(ys): return
    z = zb2[ys, xs]; ys0, xs0 = ys * q2, xs * q2; px = ((xs0 + .5) / sc.k - W / 2 - cam.shift[0]) / cam.f * z; py = -((ys0 + .5) / sc.k - H / 2 - cam.shift[1]) / cam.f * z; P = cam.pos + px[:, None] * cam.R[0] + py[:, None] * cam.R[1] + z[:, None] * cam.R[2]
    a = nrm(np.cross(L, Y)); b = np.cross(a, L); M = np.stack([a, b, -L]); q = P @ M.T; lo, hi = q.min(0) - .3, q.max(0) + .3; n = 1200; s = n / max(hi[0] - lo[0], hi[1] - lo[1]); w, h = int((hi[0] - lo[0]) * s) + 2, int((hi[1] - lo[1]) * s) + 2; zb = np.full((h, w), 1e9); ib = np.full((h, w), -1, np.int64)
    f = lambda q: np.column_stack([(q[:, 0] - lo[0]) * s, (q[:, 1] - lo[1]) * s, q[:, 2] + 500.])
    for m in ms: raster(f(m.V @ M.T), m.T, .5, zb, ib, 0)
    e = f(q); u = np.clip(e[:, 0].astype(int), 0, w - 1); v = np.clip(e[:, 1].astype(int), 0, h - 1); S = np.zeros(zb2.shape, np.uint8); S[ys, xs] = 255 * (e[:, 2] > zb[v, u] + .30)
    r = 2 * q2; S = cv2.resize(S, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); S = cv2.medianBlur(S, 7)
    n_, lab, st, _ = cv2.connectedComponentsWithStats((S > 100).astype(np.uint8)); a0 = .0022 * len(ys) / 4 + 1; S = (S * np.clip(st[:, 4] / a0 - 1, 0, 1)[lab]).astype(np.uint8)       # specks fade out instead of blinking
    fig = cv2.resize(((idm >= 0) * 255).astype(np.uint8), (S.shape[1], S.shape[0]), interpolation=cv2.INTER_AREA) > 100; n_, lab, st, _ = cv2.connectedComponentsWithStats((fig & (S <= 100)).astype(np.uint8)); keep = np.clip(st[:, 4] / a0 - 1, 0, 1); keep[0] = 1; S = (255 - (255 - S) * keep[lab]).astype(np.uint8)       # so do lit specks inside a shadow
    S = cv2.GaussianBlur(S, (0, 0), 3.2); S = np.clip((cv2.resize(S, (sc.w, sc.h), interpolation=cv2.INTER_CUBIC).astype(np.float32) - 112) / 32, 0, 1) * (idm >= 0)
    S = (S * .60 * amt)[..., None]; cv.c[:] = (cv.c * (1 - S) + (cv.c * .40 + np.array(bgr("#2a1230"), np.float32) * .25) * S).astype(np.uint8)


FOLDS = {}
def _area(m): a = np.linalg.norm(np.cross(m.V[m.T[:, 1]] - m.V[m.T[:, 0]], m.V[m.T[:, 2]] - m.V[m.T[:, 0]]), axis=1); return a / a.sum()
def cloth_marks(actor, pose, cam, cv, W0, ppu, boil, sk, ms):
    """Belt, fold lines, stitched hem and pen ticks on the skirt; curls on the fleece; pulls on the wrap."""
    sc = cv.sc
    allm = sc.ib >= 0
    def sline(P3, w, col=INKC, t=14, eps=.10, **kw):
        if eps < .4: kw.setdefault("mask", allm)
        q = cam.proj(P3); v = sc.visible(q, eps); i = np.where(v)[0]
        if len(i) < 2: return
        for g in np.split(i, np.where(np.diff(i) > 1)[0] + 1):
            if len(g) > 1: cv.line(q[g], w, col, seed=int(P3[0, 0] * 0) + 1, boil=boil, taper=t, wob=.5, rest=np.c_[g * .11, g * .07, g * 0], **kw)
    if sk is not None:
        G = sk.P3.reshape(sk.rows, sk.nth, 3); rng = np.random.default_rng(21); g = lambda r, t: G[np.clip(r, 0, sk.rows - 1), int(t) % sk.nth]
        idx = next(i for i, (m, _) in enumerate(sc.meshes) if m.name == "skirt"); mk = (sc.ib >= sc.off[idx]) & (sc.ib < sc.off[idx + 1])
        def band(r0, r1, col, wv=0):                         # painted ring between two heights
            for t in range(sk.nth):
                a, b = G[0, t] * (1 - r0) + G[1, t] * r0, G[0, (t + 1) % sk.nth] * (1 - r0) + G[1, (t + 1) % sk.nth] * r0; f = lambda r, t: G[int(r), t] * (1 - r % 1) + G[min(int(r) + 1, sk.rows - 1), t] * (r % 1); t2 = (t + 1) % sk.nth
                q = cam.proj(np.array([f(r0, t), f(r0, t2), f(r1, t2), f(r1, t)])); n = np.cross(f(r0, t2) - f(r0, t), f(r1, t) - f(r0, t))
                if np.dot(n, cam.pos - f(r0, t)) > 0 or 1: cv.poly(q, C[col], z=q[:, 2].mean(), bias=.12, mask=mk)
            for r in (r0, r1): sline(np.array([f(r, t % sk.nth) for t in range(sk.nth + 1)]), W0 * .7)
        for i in range(15):
            t = int(rng.integers(0, sk.nth)); r0 = int(rng.choice([1, 1, 2, 5, 7])); r1 = min(sk.rows - 1, r0 + int(rng.integers(4, 11))); dr = rng.uniform(-.12, .12); sline(np.array([g(r, t) * (1 - abs(dr) * (r - r0) % 1) + g(r, t + (1 if dr > 0 else -1)) * (abs(dr) * (r - r0) % 1) for r in range(r0, r1)]), W0 * .72, t=24)
        for i in range(120 if sk.style in ("hide", "red") else 150):
            t, r = rng.uniform(0, sk.nth), int(rng.integers(2, sk.rows - 2)); a, b = g(r, t), g(r + 1, t); sline(np.array([a, a * .5 + b * .5, a * .1 + b * .9]) if rng.random() < .88 else np.array([a, (a + g(r, t + 1)) / 2, g(r, t + 1)]), W0 * .45, col=bgr({"red": "#4c0d14", "blue": "#14244c", "cloth": "#7a6a58"}.get(sk.col, "#4a2412")), t=5, sm=0)
        bw, bc, hem = BELTS.get(sk.style if sk.style in BELTS else "red")
        if hem == "fringe":
            for t in range(0, sk.nth, 1): sline(np.array([g(sk.rows - 1, t), g(sk.rows - 1, t + .0) + [rng.normal(0, .03), -.22 * rng.uniform(.6, 1.3), 0]]), W0 * .8, t=4, eps=.5, sm=0)
        elif hem == "stitch":
            for t in range(0, sk.nth, 2): sline(np.array([g(sk.rows - 2, t), g(sk.rows - 2, t + 1)]), W0 * .7, col=C["cream"], t=3, sm=0)
        else:
            for t in range(0, sk.nth, 1): a, b = g(sk.rows - 1, t) * .72 + g(sk.rows - 2, t) * .28, g(sk.rows - 1, t + 1) * .72 + g(sk.rows - 2, t + 1) * .28; sline(np.array([a, a * .35 + b * .65]), W0 * 1.9, col=C["cream"] if t % 2 else C["red"] if sk.col != "red" else C["gold"], t=1, sm=0, t0=0, t1=0, press=.1)
        if bc: band(0, bw, bc)
        if sk.style == "hide":
            for t in range(0, sk.nth, 6):
                c = (g(0, t) * .2 + g(1, t) * .8); q = cam.proj(np.array([c, g(0, t), g(1, t + 1)])); n = nrm(c - (pose.P["root"] + pose.Rg["root"] @ np.array([0, 1.0, .5]))); vs = np.dot(n * [1, 0, 1], nrm(cam.pos - c))
                if vs > .15 and sc.visible(q[:1], .12)[0]: th = np.linspace(0, 6.28, 14); P = np.c_[.075 * ppu * max(vs, .4) * np.cos(th), .115 * ppu * np.sin(th)] + q[0, :2]; cv.poly(P, C["cream"], z=q[0, 2], bias=.2); cv.line(P, W0 * .55, sm=0, t0=0, t1=0, seed=t); cv.line(np.array([[0, -.07 * ppu], [.01 * ppu, 0], [0, .07 * ppu]]) + q[0, :2], W0 * .5, taper=4, sm=0)
    for i, (m, P) in enumerate(sc.meshes):
        if m.name not in ("fleece", "wrap", "cap"): continue
        key = (actor.kind, m.name)
        if key not in FOLDS: rng = np.random.default_rng(9); FOLDS[key] = [(int(t), rng.uniform(0, 6.28)) for t in rng.choice(len(m.T), {"fleece": 90, "cap": 26}.get(m.name, 60), p=_area(m))]
        for t, a in FOLDS[key]:
            A, B, Cc = m.V[m.T[t]]; c = (A + B + Cc) / 3; n = nrm(np.cross(B - A, Cc - A))
            if np.dot(n, cam.pos - c) < 0: continue
            e1 = nrm(Y - n * n[1]); e2 = np.cross(n, e1)
            if m.name == "fleece": th = np.linspace(a, a + 3.9, 8); sline(c + n * .02 + (np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2) * .095, W0 * .5, col=bgr("#5d4436"), t=5, sm=0)
            else: sline(np.array([c, c + e1 * .14 + e2 * .03, c + e1 * .28]) + n * .02, W0 * .5, col=bgr({"red": "#4c0d14", "blue": "#14244c", "cloth": "#7a6a58"}.get(actor.L["wrap"], "#4a2412") if m.name == "wrap" else "#5d4436"), t=6, sm=0, eps=.2 if m.name == "wrap" else .03)

# ---------------------------------------------------------------- drawn marks: faces, muscles, ticks
def marks(actor, pose, cam, cv, W0, ppu, boil, ex, facing):
    D = actor.D; an, V, R, hc, sc = D["an"], actor.V, D["R"], D["hc"], cv.sc; bm = (sc.ib >= 0) & (sc.ib < sc.off[1]); N = vnormals(V, D["T"])
    hR = pose.Rg["head"]; hN = lambda r: nrm((r - hc) * [1.1, .25, 0] + [0, 0, .62]) @ hR.T
    def drawn(a, w, col=INKC, t=16, eps=.12, head=False, **kw):
        p3 = an.at(V, a); q = cam.proj(p3); v = sc.visible(q, eps); r = an.at(R, a); n = hN(r) if head else an.at(N, a); v &= np.einsum("ij,ij->i", n, nrm(cam.pos - p3)) > .02; i = np.where(v)[0]
        if len(i) < 2: return
        for g in np.split(i, np.where(np.diff(i) > 1)[0] + 1):
            if len(g) > 1: cv.line(q[g], w, col, rest=r[g], boil=boil, taper=t, wob=.5, mask=bm, **kw)
    # ticks: enough to texture the skin, never a pattern
    for nm, n, ang, l, col in TICKS[actor.kind]:
        for tri, bar, ww in ticks(actor.kind, hash_(nm), n, nm, ang, l): drawn((tri, bar), W0 * .5 * ww, bgr(col), 5, sm=0)
    for ax, sg, pts, w, part in LINES[actor.kind]:
        a = _cast(actor.kind, ax, sg, tuple(map(tuple, pts)), part); drawn(a, W0 * w, t=18)
    for q3, w, fillc in hand_art(actor.kind):
        if fillc:
            p3 = an.at(V, q3); nn = an.at(N, q3)
            if np.mean(np.einsum('ij,ij->i', nn, nrm(cam.pos - p3))) > .12: q = cam.proj(p3); cv.poly(q, C[fillc], z=q[:, 2].mean(), bias=.12, mask=bm); drawn((np.r_[q3[0], q3[0][:1]], np.r_[q3[1], q3[1][:1]]), W0 * w, t=3, sm=0)
        else: drawn(q3, W0 * w, t=6, sm=0)
    if facing > -.45: face(actor, cam, cv, W0 * float(np.clip((ppu / 95) ** .35, .72, 1)), ppu, boil, ex, bm, drawn, hN)
_ha = {}
def hand_art(kind):
    """Nails and knuckle creases, pinned to the fingers."""
    if kind in _ha: return _ha[kind]
    D = prep(kind); b, an, h, tl = D["b"], D["an"], D["b"].head, D["b"].tail; o = []; p = Pose(b)
    for S in "LR":
        sel = D["parts"]["hand" + S][D["T"]].min(1) > .5; d0, n0 = p.hand_rest(S)
        for f in range(1, 6):
            for j in (2, 3):
                A, B = h["finger%d-%d.%s" % (f, j, S)], tl["finger%d-%d.%s" % (f, j, S)]; d = nrm(B - A); n = nrm(n0 - d * np.dot(n0, d))
                if f == 1: n = nrm(rot(d, 55 if S == "L" else -55) @ n)
                e = np.cross(d, n); w = .15 if f > 1 else .19; L = np.linalg.norm(B - A)
                for k in (0, 1): c = A + d * (.07 * k - .03) + n * w; o.append((an.pin([c - e * w * .75, c + d * .03, c + e * w * .75], sel), .5, None))
                if j == 3: c = A + d * L * .70 + n * w * .95; o.append((an.pin([c + e * w * .58 * math.cos(t) + d * L * .28 * math.sin(t) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)], sel), .6, "palm"))
    _ha[kind] = o; return o
def hash_(s): return sum(ord(c) * (i + 3) for i, c in enumerate(s))
TICKS = {"bride": [("arms", 60, 20, .14, "#5a2416"), ("legs", 50, 70, .15, "#5a2416"), ("torso", 14, 75, .14, "#5a2416"), ("hair", 170, 84, .11, "#4a2f35"), ("face", 9, 80, .04, "#6a2c1a")],
         "elder": [("arms", 130, 20, .18, "#3a1210"), ("hands", 60, 60, .12, "#3a1210"), ("legs", 70, 70, .2, "#3a1210"), ("face", 110, 80, .07, "#3a1210"), ("torso", 40, 75, .2, "#3a1210")],
         "man": [("torso", 60, 75, .2, "#3a1210"), ("arms", 110, 20, .18, "#3a1210"), ("hands", 40, 60, .12, "#3a1210"), ("legs", 110, 70, .2, "#3a1210"), ("face", 24, 80, .06, "#3a1210"), ("hair", 150, 80, .10, "#4a2f35")], "luanda": [("torso", 130, 75, .22, "#3a1210"), ("arms", 150, 20, .18, "#3a1210"), ("hands", 40, 60, .12, "#3a1210"), ("legs", 150, 70, .2, "#3a1210"), ("face", 26, 80, .07, "#3a1210"), ("beard", 170, 82, .12, "#5a3a3c"), ("hair", 60, 80, .10, "#4a2f35")],
         "warrior": [("torso", 70, 75, .2, "#3a1210"), ("arms", 130, 20, .18, "#3a1210"), ("hands", 40, 60, .12, "#3a1210"), ("legs", 130, 70, .2, "#3a1210"), ("face", 40, 80, .07, "#3a1210"), ("hair", 120, 80, .10, "#4a2f35")]}
def both(pts, w, part="torso", ax="z", sg=1): return [(ax, sg, pts, w, part), (ax, sg, [(-x, y) for x, y in pts], w, part)]
LINES = {"luanda": both([(.12, 5.0), (.5, 4.72), (1.1, 4.72), (1.65, 5.0), (1.9, 5.35)], .85) + both([(.15, 6.55), (.7, 6.62), (1.3, 6.72)], .6) + both([(.75, 4.3), (.6, 3.9), (.62, 3.3), (.45, 2.7)], .5) + both([(1.75, 4.5), (1.5, 4.35)], .5) + both([(1.72, 4.1), (1.45, 3.98)], .5)
           + [("z", 1, [(0, 5.9), (.02, 5.3), (0, 4.8)], .55, "torso"), ("z", 1, [(0, 4.3), (.03, 3.6), (0, 3.0)], .5, "torso"), ("z", 1, [(-.42, 4.0), (0, 4.06), (.42, 4.0)], .4, "torso"), ("z", 1, [(-.42, 3.45), (0, 3.5), (.42, 3.45)], .4, "torso")]
           + both([(.25, 6.3), (.35, 5.4), (.9, 4.9), (1.5, 5.1)], .6, ax="z", sg=-1) + [("z", -1, [(0, 6.6), (.03, 5), (0, 2.6)], .6, "torso")],
         "warrior": both([(.12, 4.95), (.5, 4.8), (1.1, 4.95)], .6) + both([(.15, 6.75), (.7, 6.8), (1.3, 6.95)], .6) + [("z", -1, [(0, 6.6), (.03, 5), (0, 2.6)], .6, "torso")] + both([(.3, 6.2), (.4, 5.4), (.9, 5.0)], .6, ax="z", sg=-1)}
def _rel(k, dy=0):
    u = body(k).head["upperarm01.L"][1]; r = body(k).head["root"][1]; return both([(.15, u + .30 + dy), (.6, u + .36 + dy), (1.15, u + .46 + dy)], .55) + [("z", -1, [(0, u + .3), (.03, u - 1.4), (0, r + 1.2)], .5, "torso")]
class _Lines(dict):
    def __missing__(s, k): s[k] = _rel(k); return s[k]
LINES = _Lines(LINES)
_cc = {}
def _cast(kind, ax, sg, pts, part):
    k = (kind, ax, sg, pts, part)
    if k not in _cc:
        D = prep(kind); P = catmull(pts, 7) if len(pts) > 2 else np.linspace(pts[0], pts[-1], 6); arm = D["parts"]["armL"] + D["parts"]["armR"]; sel = {"head": D["headtri"], "torso": arm[D["T"]].max(1) < .6}[part]; _cc[k] = D["an"].cast(P, ax, sg, sel)
        if len(_cc) > 4000: _cc.pop(next(iter(_cc)))
    return _cc[k]

_ec = {}
def face(actor, cam, cv, W0, ppu, boil, ex, bm, drawn, hN):
    """Everything drawn on the face. Points are given on the resting face, so they stretch with the head."""
    D = actor.D; an, V, hc, kind = D["an"], actor.V, D["hc"], actor.kind; e = dict(EX0); e.update(ex); F = FACE[kind]; hb = hc[:2]; old, fem = kind == "elder", kind == "bride"
    def fill(pts, col, closed=True, n=6, bias=.6):
        P = catmull(pts, n, closed=True) if closed else np.asarray(pts, float); a = an.cast(P + hb, "z", 1, D["headtri"]); p3 = an.at(V, a)
        if np.mean(np.einsum("ij,ij->i", hN(an.at(D["R"], a)), nrm(cam.pos - p3))) < .05: return
        q = cam.proj(p3); cv.poly(q, C[col] if isinstance(col, str) else col, mask=bm, z=q[:, 2].mean(), bias=bias)
    def line(pts, w, t=12, col=INKC, n=7, **kw):
        P = catmull(pts, n) if len(pts) > 2 else np.linspace(pts[0], pts[-1], 6); drawn(an.cast(P + hb, "z", 1, D["headtri"]), W0 * w, col, t, eps=.16, head=True, **kw)
    def wave(a, b, sag, w, k=3, amp=.02, ph=0., t=14):
        """A soft, wandering wrinkle from a to b."""
        u = np.linspace(0, 1, 9)[:, None]; a, b = np.array(a, float), np.array(b, float); d = b - a; nn = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6); P = a + d * u + nn * (sag * 4 * u * (1 - u) + amp * np.sin(u * k * 3.1 + ph)); line(P, w, t, n=4)
    pops, sq = two(e["pop"]), e["squint"]; ey, ex_ = F["y"], F["x"]
    for s in (-1, 1):
        i = 0 if s < 0 else 1; pp = pops[i]; lid = e["lid"] + sq[i]; u = .5 * np.sin(np.linspace(-np.pi / 2, np.pi / 2, 25)); w = F["w"] * (1 - .06 * pp); h0 = F["h"] * (1 + .25 * (lid < 0) * -lid); hp = F["h"] * (1.15 + .75 * pp); m = min(1, pp * 1.4); lid = lid * (1 - min(1, pp * 1.5)) if lid < .9 else lid
        el = np.sqrt(np.maximum(0, 1 - (2 * u) ** 2)); top = (1 - m) * h0 * np.interp(u, [-.5, -.3, 0, .28, .5], [0, .72, 1, .74, 0]) + m * hp * el; bot = -(1 - m) * h0 * np.interp(u, [-.5, -.25, .1, .35, .5], [0, .55, .78, .55, 0]) * (1 - .6 * e["low"]) - m * hp * .92 * el * (1 - .5 * e["low"])
        hh = top.max(); cut = hh * (1 - 1.75 * max(lid, 0)) + (e["tilt"] * -1 + e["knit"] * (.55 + .5 * m) * (0 if fem and e["knit"] < .3 else 1)) * u * w; T = np.maximum(np.minimum(top, cut), bot + .004); X_ = ex_ * s + u * w * s; y0 = ey + e["tilt"] * .15 * np.abs(u) + (.03 * u if fem else 0)
        fill(np.r_[np.c_[X_, y0 + T], np.c_[X_, y0 + bot][::-1]], "eye", closed=False)
        ir = F["iris"] * (1 - .38 * min(1, max(0, pp))) * two(e["pupil"])[i]; ix, iy = ex_ * s + e["look"][0] * w * .30, ey + e["look"][1] * hh * .62 + .01; th = np.linspace(0, 2 * np.pi, 26, endpoint=False)
        for r, c in ((ir, "iris"), (ir * .55, "ink")):
            if lid > .92: break
            px, py = ix + r * np.cos(th), iy + r * 1.02 * np.sin(th); uu = (px / s - ex_) / w; lo, hi = np.interp(uu, u, y0 + bot), np.interp(uu, u, y0 + T); fill(np.c_[px, np.clip(py, lo, np.maximum(hi, lo + 1e-3))], c, closed=False)
        if lid < .9: fill(np.c_[ix - .3 * ir + .017 * np.cos(th), np.minimum(iy + .3 * ir, ey + T[12] - .025) + .017 * np.sin(th)], "white", closed=False)
        line(np.r_[np.c_[X_, y0 + T][::4], [[(ex_ + .57 * w) * s, (y0[-1] if hasattr(y0, "__len__") else y0) - .02 + (.07 if fem else 0)]]] if m < .5 else np.c_[X_, y0 + T][::3], 1.9 if fem else 1.35, t=10); line(np.c_[X_, y0 + bot][(0 if m > .4 else 3):(25 if m > .4 else -1):3], .55 + .4 * m)
        if fem:
            for j, (a, l) in enumerate([(.36, .06), (.45, .085), (.53, .10)]): xx = ex_ + a * w; yy = np.interp(a, u, y0 + T) if a < .5 else ey + .01; line([(xx * s, yy), ((xx + l * .8) * s, yy + l * .75)], .9, t=6)
        ty = ey + top + .05 + .03 * (1 - max(lid, 0)); line(np.c_[X_, ty][4:22:4], .5)                      # lid fold
        if not fem:
            bagd = hh * .9 + .02                                                                            # bags
            for j in range(4 if old else 2 + (pp > .5)): wave(((ex_ - .40 * w) * s, ey - bagd - .035 - .055 * j), ((ex_ + (.50 - .05 * j) * w) * s, ey - bagd + .03 - .055 * j), -.075 * s, .58 - .09 * j, amp=.006 + .008 * old, ph=j * 2 + s)
            for j, (a, b) in enumerate([(.05, .06), (.01, -.02), (-.05, -.10)]): line([((ex_ + .62 * w) * s, ey + a), ((ex_ + (.88 + .1 * old) * w) * s, ey + b * (1 + old))], .42, t=6)
        elif e["low"] > .1 or pp > .3: wave(((ex_ - .3 * w) * s, ey - hh - .05), ((ex_ + .4 * w) * s, ey - hh - .02), -.03 * s, .45, amp=.003)
        # brow
        lift = e["brow"] + .15 * pp * .2; by = ey + max(F["h"], hh * .92) + F["bg"] + lift; k = e["knit"]; th_ = F["bt"]; ar = two(e["arch"])[i]
        c = [(.085 - .02 * k + .03 * fem, by - .13 * k), (ex_ - .08, by + .02 - .04 * k + ar * .03), (ex_ + .10, by + .055 + ar * .10), (ex_ + .24 + .02 * fem, by - .01 + ar * .04)]
        C1 = catmull(c, 6); f = np.linspace(0, 1, len(C1)); thick = th_ * (1 - .72 * f ** 1.6); jag = .012 * np.sin(np.arange(len(C1)) * 2.4) * (0 if fem else 1)
        if not old: fill(np.r_[np.c_[C1[:, 0] * s, C1[:, 1] + thick * .6 + jag], np.c_[C1[:, 0] * s, C1[:, 1] - thick * .4][::-1]], "cream" if old else "hair", closed=False)
        if not fem and not old:
            for j in range(3, len(C1) - 3, 3): line([(C1[j, 0] * s, C1[j, 1] + thick[j] * .2), ((C1[j, 0] + .035) * s, C1[j, 1] + thick[j] * .6 + .035)], .5, t=4)
        if old: _ec[(id(actor), s)] = C1 * [s, 1]
        if k > .15 or not fem:
            line([(.05 * s, ey + .20 + e["brow"]), (.065 * s, ey + .10), (.035 * s, ey + .02)], .5 + .7 * k)                                        # frown lines
            if k > .6: line([(.11 * s, ey + .26 + e["brow"]), (.12 * s, ey + .17)], .7, t=6)
    if kind == "luanda":                                      # scar through his right brow
        g0 = .10 * max(0, pops[0]) * 1.4; line([(-.36, ey + .40 + g0), (-.335, ey + .27 + g0), (-.335, ey + .15 + g0)], 1.5, col=C["skin_l"], t=4); line([(-.375, ey + .40 + g0), (-.352, ey + .22 + g0)], .6); line([(-.33, ey - .22 - g0), (-.31, ey - .36 - g0)], .9)
    ny, my, nw = F["ny"], F["my"], F["nw"]; q = nw / .215
    for s in (-1, 1):
        fl = .03 * max(e["teeth"], e["knit"] * .5, e["open"]) + .03 * max(0, e["sneer"] * s); line([(.085 * q * s, ny + .02), (.17 * q * s, ny + fl), ((nw + fl) * s, ny + .055 + fl), (.18 * q * s, ny + .125 + fl)][1 if fem else 0:], .55 if fem else .85); fill([(.05 * q * s, ny - .015), (.10 * q * s, ny + .02), (.135 * q * s, ny - .005), (.09 * q * s, ny - .03)], "ink")
        fx = nw + .025 + .03 * e["smile"] + .02 * e["open"]; mc = F["mw"] * e["wide"]
        if not fem or e["teeth"] + e["open"] + max(0, e["smile"]) > .7:
            line([((nw + .01) * s, ny + .12), (max(fx + .05, mc * .9) * s, ny - .03), (max(fx + .11, mc + .05) * s, my + .05), (max(fx + .10, mc + .05) * s, my - .06)], .45 if fem else .85)
        if not fem: line([(.56 * s, .22), (.47 * s, .10), (.42 * s, -.06)], .6); line([(.60 * s, .12), (.53 * s, .02)], .45)
        if kind == "warrior": line([(.50 * s, -.22), (.42 * s, -.40), (.40 * s, -.58)], .65); line([(.56 * s, -.28), (.50 * s, -.42)], .45)
        if old:
            for j in range(4): wave((.98 * s, .30 - .16 * j), ((.66 - .02 * j) * s, .10 - .17 * j), .05 * s, .62 - .08 * j, amp=.016, ph=j + s)
            for j in range(3): wave(((.42 + .10 * j) * s, my + .10 - .02 * j), ((.34 + .10 * j) * s, my - .27 + .05 * j), .05 * s, .6 - .1 * j, amp=.014, ph=j * 2)
            for j in range(2): wave(((.17 + .06 * j) * s, ey - .10 - .05 * j), ((.24 + .07 * j) * s, ny + .17), .03 * s, .5, amp=.012, ph=j)
        if fem: fill([((.50 + .03 * math.cos(a)) * s, -.02 + .03 * math.sin(a)) for a in np.linspace(0, 5.2, 6)], C["skin_l"])
    line([(-.055, ny - .02), (0, ny - .045), (.055, ny - .02)], .5 if fem else .8); line([(.075, ey - .04), (.095, ey - .22), (.10, ny + .12)], .4 if fem else .6)
    fh = ey + max(F["h"], F["h"] * (1.15 + .75 * max(pops)) * .9 if max(pops) > .2 else 0) + .20 + e["brow"]; nf = 0 if fem and e["brow"] < .05 and max(pops) < .4 else {"luanda": 2, "elder": 5, "bride": 1}.get(kind, 3) + (max(pops) > .5)
    for j in range(nf): wave((-.36 + .04 * j, fh + .085 * j), (.36 - .04 * j, fh + .085 * j), .02 + .05 * max(0, e["brow"] * 5) - .05 * e["knit"], .6 - .06 * j, k=4, amp=.014 + .008 * old, ph=j * 1.7)
    # mouth
    mw, o, sm, tee = F["mw"] * e["wide"], e["open"], e["smile"] * .06, e["teeth"]; sk = e["smirk"] * .05; lip = .05 if fem else .022
    if tee > 0 or o > .05:
        h1, h2 = .035 + .035 * tee + .05 * min(o, 1), .095 + .02 * tee; cy = lambda x: my + sm + sk * np.sign(x) * min(1, abs(x) / mw); U = [(-mw, cy(-mw)), (-mw * .55, my + h1), (0, my + h1 * .85), (mw * .55, my + h1), (mw, cy(mw))]; Lw = [(mw * .66, my - h2 * .88), (0, my - h2), (-mw * .66, my - h2 * .88)]
        g = 1 + lip / h1 * .7; fill([(x * (1.08 if abs(x) > .01 else 1), my + (y - my) * (g if y > my else 1 + lip / h2 * .8)) for x, y in U + Lw], "lipf" if fem else "lip"); fill(U + Lw, "mouth", bias=.61)
        if o > .25: fill([(-mw * .5, my - h2 * .86), (-mw * .2, my - h2 * .66), (mw * .2, my - h2 * .66), (mw * .5, my - h2 * .86), (0, my - h2 * .97)], "tongue", bias=.62)
        if tee > 0:
            if o < .16:
                tb = my - h2 * .80; TT = [(-mw * .88, my + sm * .8), (-mw * .5, my + h1 * .8), (0, my + h1 * .66), (mw * .5, my + h1 * .8), (mw * .88, my + sm * .8), (mw * .6, tb), (0, tb - .008), (-mw * .6, tb)]; fill(TT, "tooth", bias=.62)
                for j in range(-3, 4): xx = j * mw * .23; line([(xx, my + h1 * .72), (xx * .97, tb)], .45, t=3)
                line([(-mw * .84, my - .004 + sm * .5), (0, my - .02), (mw * .84, my - .004 + sm * .5)], .55, t=4)
            else:
                up = [(-mw * .84, my + sm * .8 + .012), (-mw * .5, my + h1 * .85), (0, my + h1 * .7), (mw * .5, my + h1 * .85), (mw * .84, my + sm * .8 + .012), (mw * .55, my - .012), (0, my - .018), (-mw * .55, my - .012)]; fill(up, "tooth", bias=.62)
                for j in range(-3, 4): xx = j * mw * .22; line([(xx, my + h1 * .75), (xx, my - .010)], .45, t=3)
                if tee > .5:
                    fill([(-mw * .56, my - h2 * .80), (0, my - h2 * .74), (mw * .56, my - h2 * .80), (mw * .5, my - h2 * .93), (0, my - h2 * .97), (-mw * .5, my - h2 * .93)], "tooth", bias=.62)
                    for j in range(-2, 3): xx = j * mw * .2; line([(xx, my - h2 * .76), (xx, my - h2 * .94)], .4, t=3)
        line(U, 1.15); line([U[-1]] + Lw + [U[0]], 1.0)
        if not fem: line([(-.10, my - h2 - .05), (0, my - h2 - .065), (.10, my - h2 - .05)], .55)
        if o > .5 and not fem:
            for s in (-1, 1): wave(((mw + .06) * s, my + .10), ((mw + .02) * s, my - .16), .04 * s, .7, amp=.006)
    else:
        lt = 1.6 if fem else 1.; yy = lambda x: my + sm * min(1, abs(x) / mw) + sk * np.sign(x) * min(1, abs(x) / mw)
        fill([(-mw * .85, yy(-mw * .85)), (-mw * .4, my + .045 * lt), (0, my + .03 * lt), (mw * .4, my + .045 * lt), (mw * .85, yy(mw * .85)), (mw * .45, my - .055 * lt), (0, my - .07 * lt), (-mw * .45, my - .055 * lt)], "lipf" if fem else "lip")
        line([(-mw, yy(-mw) - .012), (-mw * .5, my + .004 + sm * .3), (0, my - .010), (mw * .5, my + .004 + sm * .3), (mw, yy(mw) - .012)], 1.15); line([(-mw * .4, my - .065 * lt), (0, my - .08 * lt), (mw * .4, my - .065 * lt)], .6); line([(-mw * .55, my + .045 * lt), (0, my + .030 * lt), (mw * .55, my + .045 * lt)], .45)
    for s in (-1, 1): line([((mw + .01) * s, my + sm + sk * s + .03), ((mw + .035) * s, my + sm + sk * s - .03)], .7, t=5)
    if old: line([(-.16, my - .24), (0, my - .27), (.16, my - .24)], .6)
    # sweat and tears
    if e["sweat"] > 0:
        for j, (sx, sy, sz) in enumerate([(-.52, .75, 1.), (.30, .86, .8), (.60, .45, 1.1), (-.66, .2, .9), (.08, .70, .7), (-.30, -.02, .8)][:int(1 + 5 * e["sweat"])]):
            sl = (e.get("st", 0) * .16 + j * .31) % 1.; r = .042 * sz; yy_ = sy + .05 - .22 * sl; P = [(sx, yy_ + r * 2.2), (sx + r * .8, yy_ + .1 * r), (sx + r * .7, yy_ - r * .8), (sx, yy_ - r * 1.2), (sx - r * .7, yy_ - r * .8), (sx - r * .8, yy_ + .1 * r)]; fill(P, "drop"); line(P + [P[0]], .5, t=2); line([(sx - r * .3, yy_ + r * .3), (sx - r * .35, yy_ - r * .4)], .5, col=C["white"], t=2)
    if e["tear"] > 0:
        for s in (-1, 1):
            y1 = ey - F["h"] * .9; y2 = y1 - .75 * e["tear"]; x = (ex_ + .02) * s; P = [(x - .035, y1), (x + .035, y1), (x + .03 + .01 * s, (y1 + y2) / 2), (x + .055 + .03 * s, y2 + .02), (x + .03 * s, y2 - .05), (x - .05 + .03 * s, y2 + .02), (x - .025 + .01 * s, (y1 + y2) / 2)]; fill(P, "drop"); line(P + [P[0]], .5, t=2)

# ---------------------------------------------------------------- hair, feathers, beads
def lock(cv, cam, W0, ppu, boil, pts=None, w=.1, col="cream", line=INKC, z=None, seed=0, inner=1, taper=.7, fat=.5):
    """One tapered lock of hair, straw or grass along a 3D curve."""
    q = cam.proj(pts); s = catmull(q[:, :2], 5); n = len(s); d = np.gradient(s, axis=0); u = d / (np.hypot(*d.T)[:, None] + 1e-9); nn = np.stack([-u[:, 1], u[:, 0]], 1); t = np.linspace(0, 1, n)
    wd = w * ppu * (1 - t) ** taper * (1 - fat / 2 + fat * t) * np.clip(t / .12 + .25, 0, 1); P = np.r_[s + nn * wd[:, None], (s - nn * wd[:, None])[::-1]]; cv.poly(P, C[col] if isinstance(col, str) else col, z=z); kw = dict(z=z, boil=boil, taper=8)
    cv.line(s + nn * wd[:, None], W0 * .62, col=line, seed=seed, **kw); cv.line(s - nn * wd[:, None], W0 * .62, col=line, seed=seed + 1, **kw)
    if inner: a, b = int(n * .1), int(n * .6); cv.line(s[a:b] + nn[a:b] * wd[a:b, None] * .2, W0 * .4, col=line, seed=seed + 2, **kw)

def draw_cracks(actor, cam, cv, W0, boil, amount=1., glow=0., seed=5, n=26, where=("head", "torso", "arms")):
    """Cracks that run across the skin. glow > 0 lights them from inside."""
    key = (actor.kind, seed, n, where); D = actor.D; an, R, sc = D["an"], D["R"], cv.sc
    if key not in _ck:
        rng = np.random.default_rng(seed); L = []; T = D["T"]
        for nm in where:
            sel = PRED[nm](D)[T].min(1) > 0 if nm != "head" else D["headtri"] & (R[T].mean(1)[:, 2] > D["hc"][2] - .2); ids = np.where(sel)[0]; ar = np.linalg.norm(np.cross(R[T[ids, 1]] - R[T[ids, 0]], R[T[ids, 2]] - R[T[ids, 0]]), axis=1); m = {"head": int(n * .8), "hands": int(n * .3)}.get(nm, n)
            for i in ids[rng.choice(len(ids), m, p=ar / ar.sum())]:
                c = R[T[i]].mean(0); nn = nrm(np.cross(R[T[i, 1]] - R[T[i, 0]], R[T[i, 2]] - R[T[i, 0]])); a = nrm(np.cross(nn, rng.normal(0, 1, 3))); sz = .13 if nm == "head" else .26
                for br in range(3 if rng.random() < .6 else 1):
                    P = [c]; d = rot(nn, 130 * br + rng.uniform(-25, 25)) @ a
                    for j in range(int(rng.integers(4, 8))): d = nrm(rot(nn, rng.normal(0, 42)) @ d); P.append(P[-1] + d * sz * rng.uniform(.6, 1.3))
                    L.append((an.pin(np.array(P), sel), rng.uniform(0, .6), rng.uniform(.7, 1.3)))
        _ck[key] = L
    V = actor.V; N = vnormals(V, D["T"]); bm = (sc.ib >= 0) & (sc.ib < sc.off[1])
    for (a, t0, ww) in _ck[key]:
        g = np.clip((amount - t0) / .4, 0, 1)
        if g <= .05: continue
        p3 = an.at(V, a); q = cam.proj(p3); v = sc.visible(q, .16) & (np.einsum("ij,ij->i", an.at(N, a), nrm(cam.pos - p3)) > .05); m = max(2, int(math.ceil(g * len(q)))); i = np.where(v[:m])[0]
        if len(i) < 2: continue
        q = q[i]
        if glow > 0: cv.line(q, W0 * 1.7 * ww * (.6 + .5 * glow), C["ember"], sm=0, taper=10, mask=bm, wob=.3); cv.line(q, W0 * .65 * ww, C["glow"], sm=0, taper=10, mask=bm, wob=.3)
        else: cv.line(q, W0 * .85 * ww, sm=0, taper=12, mask=bm, wob=.4, boil=boil)
_ck = {}
SWAY = [0., 0.]                                                # plume lag (sideways, back), set per drawing
_hp = {}
def _headpt(actor, d, i):
    """Point on the skull in direction d (x, height, z) from the head's axis."""
    k = (actor.kind, i)
    if k not in _hp:
        D = actor.D; u_ = np.unique(D["T"]); u_ = u_[D["parts"]["head"][u_] > .5]; q = D["R"][u_] - D["hc"]; q = q[np.abs(q[:, 1] - d[1]) < .05]; u = np.array([d[0], d[2]]) / math.hypot(d[0], d[2]); v = q[:, [0, 2]] - [0, .05]; c = v @ u; o = np.abs(v @ [-u[1], u[0]]) < .14; r = c[o].max() - .03; _hp[k] = (u[0] * r, d[1], u[1] * r + .05)
    return _hp[k]
def crown(actor, pose, cam, cv, W0, ppu, facing, boil, behind, ex=None):
    """Plumes, cowries and the mane: drawn flat at 3D anchor points, in front of or behind the head by depth."""
    D = actor.D; hc = D["hc"]; hz = cam.proj(pose.at("head", (0, .6, 0))[None])[0, 2]; L = lambda x, y, z: pose.at("head", (x, y, z)); it = []
    LK = actor.L; h = D["b"].head
    if LK.get("plumes"):
        rng = np.random.default_rng(3)
        for i, (a, l, dark) in enumerate([(-52, 1.7, 0), (-34, 2.15, 1), (-17, 2.45, 0), (0, 2.65, 0), (17, 2.45, 1), (34, 2.15, 0), (52, 1.7, 1)]):
            r = math.radians(a); base = (math.sin(r) * .50, .98, -.18 - .14 * math.cos(r)); pts = []
            for t in np.linspace(0, 1, 9): bend = t * t; pts.append(L(base[0] + math.sin(r) * l * t * (.55 + .25 * t) + SWAY[0] * bend, base[1] + l * t * math.cos(r * .8) - .16 * bend * l * .4, base[2] - .10 * bend * l + SWAY[1] * bend))
            it.append(("plume", np.array(pts), dark, .30, i))
    if LK.get("cowries"):
        for i in range(-5, 6):
            a = i * .30; it.append(("cowrie", np.array([L(math.sin(a) * .735, .885 + .05 * math.cos(a), math.cos(a) * .93 - .0 + .02)]), a, .075, i))
    if LK.get("mane"):
        rng = np.random.default_rng(8)
        for layer, (r0, l0, zz, n) in enumerate([(.72, .95, -.30, 34), (.70, .66, -.08, 30)]):
            for i in range(n):
                a = math.radians(-138 + 276 * i / (n - 1) + rng.uniform(-3, 3)); l = l0 * rng.uniform(.8, 1.15); b = np.array([math.sin(a) * r0, .52 + math.cos(a) * (r0 + .32), zz - .1]); d = np.array([math.sin(a), math.cos(a) * 1.05, -.12 - .1 * layer]); g = np.array([0, -.16, 0])
                pts = [L(*(b + d * l * t + (g + [SWAY[0], 0, SWAY[1]]) * t * t)) for t in np.linspace(0, 1, 6)]; it.append(("tuft", np.array(pts), layer, .13 * rng.uniform(.8, 1.2), layer * 100 + i))
    if LK.get("beads"):
        for i in range(-6, 7): a = i * .225; b = _headpt(actor, (math.sin(a), 1.20 - .10 * (1 - math.cos(a)), math.cos(a)), i); it.append(("bead", np.array([L(*b)]), a, .062, i))
    if LK.get("hoops"):
        for sd in (-1, 1): c = np.array([1.0 * sd, -.30, .02]); it.append(("hoop", np.array([L(*(c + [.05 * sd * math.sin(t), .24 * math.cos(t), .24 * math.sin(t)])) for t in np.linspace(0, 2 * np.pi, 20)]), sd, .02, sd + 5))
    if LK.get("tufts"):                                         # an old man's white brows and goatee
        rng = np.random.default_rng(4); F = FACE[actor.kind]; e = dict(EX0); e.update(ex or {}); jd = e["open"] * .55; jx = e["jawx"]
        for j in range(9): x = (-4 + j) * .052; b = np.array([x + jx, F["my"] - .30 - jd, 1.36 - .5 * abs(x)]); l = rng.uniform(.62, .95) * (1 - abs(j - 4) * .10); it.append(("goat", np.array([L(*(b + [x * .4 * t + SWAY[0] * t * t, -l * t, .10 * t - .12 * t * t + SWAY[1] * t * t])) for t in np.linspace(0, 1, 5)]), 0, .075, 300 + j))
        for sd in (-1, 1):
            pp = two(e["pop"])[0 if sd < 0 else 1]; ar = two(e["arch"])[0 if sd < 0 else 1]
            for j in range(8): f = j / 7; b = np.array([(.13 + .50 * f) * sd, F["y"] + max(F["h"], F["h"] * (1.15 + .75 * pp) * .92) + F["bg"] + e["brow"] + .03 * pp - .13 * e["knit"] * (1 - f) ** 2 + .05 * math.sin(f * 3) + .08 * ar * f + .06 * max(0, pp), 1.44 - .50 * f ** 2]); l = rng.uniform(.26, .44); d = np.array([(.35 + .6 * f) * sd, .55 + .25 * (1 - f) - .3 * f, .35]); it.append(("browt", np.array([L(*(b + d * l * t + [.10 * sd * t * t, -.10 * t * t, 0])) for t in np.linspace(0, 1, 4)]), 0, .05, 330 + j + 20 * (sd > 0)))
    out = []; p3s = {i: p for k_, p, _, _, i in it if k_ in ("goat", "browt")}
    for kind, p3, a, w, i in it:
        q = cam.proj(p3); zc = q[:, 2].mean(); bh = zc > hz + (.0 if kind != "cowrie" else 9)
        if kind == "plume": bh = facing > -.1 if abs(facing) > .25 else True
        if kind in ("goat", "browt"): bh = False if facing > (-.55 if kind == "goat" else -.05) else (True if kind == "goat" else None)
        if kind == "hoop": vis = 1; bh = np.dot(pose.Rg["head"] @ np.array([a, 0, 0]), nrm(cam.pos - p3[0])) < -.45
        if kind in ("cowrie", "bead"): nn = pose.Rg["head"] @ np.array([math.sin(a), 0, math.cos(a)]); vis = np.dot(nn, nrm(cam.pos - p3[0])); bh = None if vis < .12 else False
        if bh is None or bh != behind: continue
        out.append((zc, kind, q, a, w, i, vis if kind in ("cowrie", "bead") else 0))
    for zc, kind, q, a, w, i, vis in sorted(out, key=lambda t: -t[0]):
        zt = None if behind else zc; rng = np.random.default_rng(i + 40)
        if kind == "bead":
            th = np.linspace(0, 2 * np.pi, 14); P = np.c_[w * ppu * max(vis, .4) * np.cos(th), w * ppu * np.sin(th)] + q[0, :2]; cv.poly(P, C[["gold", "red", "white"][i % 3]], z=zc, bias=.35); cv.line(P, W0 * .5, z=zc, bias=.35, sm=0, t0=0, t1=0, seed=i); continue
        if kind == "hoop":
            hz_ = None if behind else zc; cv.line(q, max(W0 * 1.9, .07 * ppu), z=hz_, bias=.5, sm=0, t0=0, t1=0, press=.1); cv.line(q, max(W0 * .9, .035 * ppu), col=C["gold"], z=hz_, bias=.5, sm=0, t0=0, t1=0, press=.1); continue
        if kind in ("goat", "browt"):
            if behind: lock(cv, cam, W0, ppu, boil, p3s[i], w, "cream", seed=i)
            else: lock(cv, cam, W0, ppu, boil, p3s[i], w, "cream", z=zc - .25, seed=i, inner=kind == "goat")
            continue
        if kind == "cowrie":
            R = pose.Rg["head"]; up = cam.R @ (R @ Y); an_ = math.atan2(-up[1], up[0]); th = np.linspace(0, 2 * np.pi, 16); ex, ey = w * ppu * 1.25, w * ppu * .85 * max(vis, .35); P = np.c_[ex * np.cos(th), ey * np.sin(th)]; Rm = np.array([[math.cos(an_), -math.sin(an_)], [math.sin(an_), math.cos(an_)]]); P = P @ Rm.T + q[0, :2]
            cv.poly(P, C["cream"], z=zc, bias=.35); cv.line(P, W0 * .55, z=zc, bias=.35, sm=0, t0=0, t1=0, seed=i); cv.line(np.array([[-.55 * ex, 0], [0, .1 * ey], [.55 * ex, 0]]) @ Rm.T + q[0, :2], W0 * .5, z=zc, bias=.35, seed=i, taper=4); continue
        s = catmull(q[:, :2], 5); n = len(s); d = np.gradient(s, axis=0); u = d / (np.hypot(*d.T)[:, None] + 1e-9); nn = np.stack([-u[:, 1], u[:, 0]], 1); t = np.linspace(0, 1, n)
        if kind == "tuft":
            wd = w * ppu * (1 - t) ** .7 * (.75 + .5 * t); P = np.r_[s + nn * wd[:, None], (s - nn * wd[:, None])[::-1]]; cv.poly(P, C["gold"] if a else C["gold_d"], z=zt); cv.line(s + nn * wd[:, None], W0 * .62, z=zt, seed=i, boil=boil, taper=8); cv.line(s - nn * wd[:, None], W0 * .62, z=zt, seed=i + 1, boil=boil, taper=8); cv.line(s[int(n * .1):int(n * .6)] + nn[int(n * .1):int(n * .6)] * wd[int(n * .1):int(n * .6), None] * .2, W0 * .4, z=zt, seed=i + 2, taper=8); continue
        wd = w * ppu * (.55 + .75 * t) * np.clip((1 - t) / .16, 0, 1) ** .5 * np.clip(t / .06 + .3, 0, 1); col, lc = (C["black"], bgr("#8d7c82")) if a else (C["cream"], INKC); L_, R_ = [], []
        for sd, O in ((1, L_), (-1, R_)):                      # soft barbs: rounded lobes that droop along the quill
            j = 0
            while j < n - 1:
                g = int(rng.integers(3, 6)); m = min(n - 1, j + g); b = rng.uniform(.9, 1.18)
                for f in np.linspace(0, 1, 6)[:-1]: jj = j + (m - j) * f; i0 = int(jj); O.append(s[i0] + nn[i0] * sd * wd[i0] * (.86 + .22 * b * math.sin(math.pi * f) ** .8) + u[i0] * .03 * ppu * f)
                j = m
        P = np.array(L_ + [s[-1] + u[-1] * .06 * ppu] + R_[::-1]); cv.poly(P, col, z=zt); cv.line(np.r_[P, P[:1]], W0 * .75, z=zt, sm=1, seed=i, boil=boil, taper=4, t0=0, t1=0); m = int(n * .82); cv.line(s[:m], W0 * .7, col=lc, z=zt, seed=i, taper=30)
        for j in range(3, n - 1, 2):
            for sd in (-1, 1):
                if rng.random() < .75: r0, r1 = rng.uniform(.38, .55), rng.uniform(.75, .95); cv.line([s[j] + nn[j] * sd * wd[j] * r0, s[j] + nn[j] * sd * wd[j] * (r0 + r1) / 2 + u[j] * .035 * ppu, s[j] + nn[j] * sd * wd[j] * r1 + u[j] * .03 * ppu], W0 * .38, col=lc, z=zt, sm=0, seed=j, taper=5)

# ---------------------------------------------------------------- anything that is not a person
def render_obj(ms, cam, at, lw=1.0, boil=0., marks=None, shadow_dir=None, tone=None, grade=None, scale=SS, sc=None, others=(), pad=14, extra=None, shade_k=1., back=None, minlen=9):
    """Inked object layer. `at`: a 3D point that sets the pen weight. marks(cv, cam, W0, ppu) adds drawing on top, back(...) behind."""
    if sc is None:
        box = crop_box(cam, ms, pad, extra)
        if box is None: return None
        sc = Scene(cam, scale, box); [sc.add(m) for m in ms]
    cam = sc.cam; cv = Canvas(sc); z = cam.proj(np.asarray(at, float)[None])[0, 2]; ppu = cam.f / max(z, 1); W0 = lw * np.clip(4.6 * (ppu / 120) ** .42, 1.5, 8.5); cv.zref = z; set_tone(cv, tone, grade)
    if back: back(cv, cam, W0, ppu)
    idm = paint_scene(sc, cv)
    if shade_k: shade(sc, cv, idm, list(ms) + list(others), cam, shadow_dir if shadow_dir is not None else np.array([.35, 1, .5]), shade_k)
    L = sc.contours(eps=.10, minlen=minlen)
    for j, m in enumerate(ms):
        if getattr(m, "edges", None):
            mk = (sc.ib >= sc.off[j]) & (sc.ib < sc.off[j + 1])
            for i, q in region_lines(idm, m.edges, mk, sc.k): cv.line(q, W0 * .5, seed=i, sm=3, boil=boil, taper=10)
    if marks: marks(cv, cam, W0, ppu)
    ink_contours(cv, L, W0, ppu, boil); return cv

def liner(cv, cam, boil=0.):
    """Returns f(P3, w, ...) that inks a 3D polyline where it is visible."""
    sc = cv.sc; anym = sc.ib >= 0
    def f(P3, w, col=INKC, t=14, eps=.10, mask=True, seed=1, **kw):
        q = cam.proj(np.asarray(P3, float)); v = sc.visible(q, eps); i = np.where(v)[0]
        if len(i) < 2: return
        for g in np.split(i, np.where(np.diff(i) > 1)[0] + 1):
            if len(g) > 1: cv.line(q[g], w, col, seed=seed, boil=boil, taper=t, wob=.5, rest=np.c_[g * .11 + seed, g * .07, g * 0], mask=anym if mask else None, **kw)
    return f

def tube(path, rad, col, name="prop", n=14, cap=True, flat=1.):
    """A tube along a 3D path with a radius per point."""
    P = np.asarray(path, float); r = np.broadcast_to(np.asarray(rad, float), (len(P),)); d = nrm(np.gradient(P, axis=0)); up = Y if abs(d[0][1]) < .9 else X; V = []; T = []
    e = nrm(np.cross(d[0], up))
    for i in range(len(P)):
        e = nrm(e - d[i] * np.dot(e, d[i])); f = np.cross(d[i], e); th = np.linspace(0, 2 * np.pi, n, endpoint=False); V.append(P[i] + (np.cos(th)[:, None] * e + np.sin(th)[:, None] * f * flat) * r[i])
    for i in range(len(P) - 1):
        for k in range(n): a, b, c, g = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k; T += [[a, b, c], [a, c, g]]
    V = np.concatenate(V)
    if cap:
        for i, s in ((0, 1), (len(P) - 1, -1)):
            V = np.vstack([V, P[i]]); c = len(V) - 1
            for k in range(n): T.append([c, i * n + (k + 1) % n, i * n + k][::s])
    return Mesh(V, np.array(T), np.full(len(T), ID[col]), name)

def lathe(prof, col, at=(0, 0, 0), name="prop", n=48, R=np.eye(3)):
    """Turned shape: prof = [(radius, height)...]."""
    p = np.asarray(prof, float); th = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.concatenate([np.c_[r * np.sin(th), np.full(n, h), r * np.cos(th)] for r, h in p]) @ np.asarray(R).T + at; T = []
    for i in range(len(p) - 1):
        for k in range(n): a, b, c, g = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k; T += [[a, b, c], [a, c, g]]
    m = Mesh(V, np.array(T), np.full(len(T), ID[col]), name); m.A = np.c_[np.tile(np.sin(th), len(p)), np.tile(np.cos(th), len(p)), np.repeat(np.linspace(0, 1, len(p)), n)]; return m

def shield(c, face, up, kind="nandi", h=6.2, w=2.1, bulge=.7):
    """Leaf-shaped hide shield, gently domed, painted per pixel. `face` points out of its front."""
    f = nrm(face); u = nrm(np.asarray(up, float) - f * np.dot(up, f)); r = np.cross(u, f); nu, nv = 25, 41; V, A = [], []
    for v in np.linspace(-1, 1, nv):
        ww = w * (1 - abs(v) ** 2.3) ** (.8 if kind == "nandi" else .55) + .02
        for x in np.linspace(-1, 1, nu): V.append(c + r * x * ww + u * v * h / 2 + f * bulge * (1 - x * x) * (1 - v * v) ** .5); A.append((x * ww / w, v, x))
    T = tris([[i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j] for i in range(nv - 1) for j in range(nu - 1)]); m = Mesh(np.array(V), T, np.full(len(T), ID["red"]), "prop"); m.A = np.array(A)
    def nandi(a): x, v, e = a.T; id = np.where(x < -.02, ID["red"], ID["cream"]); id[np.abs(x + .02) < .07] = ID["black"]; z = np.abs(((v * 4.5) % 1) - .5 - .35 * np.abs(x)); id[(x > .05) & (z < .07)] = ID["black"]; id[np.abs(e) > .90] = ID["black"]; return id
    def luo(a):
        x, v, e = a.T; id = np.full(len(x), ID["luo"]); id[np.abs(x) < .055] = ID["luo_l"]; z = np.abs(((v * 3 - .9 * np.abs(x) + .5) % 1) - .5); id[z < .055] = ID["luo_l"]
        dot = np.hypot(np.abs(x) - .52, (((v * 3 - .9 * np.abs(x)) % 1) - .5) * .55); id[dot < .075] = ID["luo_l"]; id[np.abs(e) > .93] = ID["hide_d"]; return id
    m.paint = nandi if kind == "nandi" else luo; m.edges = [ID["black"]] if kind == "nandi" else [ID["luo_l"]]
    return m
