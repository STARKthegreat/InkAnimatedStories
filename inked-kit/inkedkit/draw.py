"""Draws a posed cast member: flat paint, traced ink, drawn marks, costume."""
import math
import numpy as np, cv2
from . import mh
from .mh import nrm, rot, euler, X, Y, Z, Pose
from .ink3d import *
from .people import *
from . import faces
from .faces import EX0, expr, two
GROUND = SOLE

def seg_t(R, a, b): d = b - a; return ((R - a) @ d) / (d @ d)
def ring_noise(R, s=1.0): return .5 * np.sin(R[:, 0] * 9 * s + R[:, 2] * 7 * s) + .5 * np.sin(R[:, 1] * 11 * s + R[:, 0] * 5 * s)

def bands(D, A, id, n, spec):
    """Painted rings on the limbs: (columns, from bone, to bone, low, high, colour)."""
    R = A[:, :3]; h = D["b"].head
    for cL, a, b, lo, hi, col in spec:
        for k, S in enumerate("LR"): m = A[:, cL + k] > .5; t = seg_t(R, h[a + "." + S], h[b + "." + S]); id[m & (t > lo + .006 * n) & (t < hi + .006 * n)] = ID[col]
def paint_person(D, A):
    """Skin, short hair and painted bands. A: rest xyz, head, neck, armL, armR, legL, legR, handL, handR."""
    P = PEOPLE[D["b"].kind]; R = A[:, :3]; hc = D["hc"]; n = ring_noise(R); id = np.full(len(R), ID["skin"]); x, y, z = R.T; hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]; zz = z - hc[2]; ear = (np.abs(x) > .86) & (hy < .75) & (zz > -.24)
    if P["hair"] is not None: id[hd & ~ear & (hy > P["hair"] - .85 * sstep(-zz, -.7, .2) + .02 * n - .7 * sstep(-zz, .3, .8))] = ID["hair"]
    if P["beard"]: i = np.where(hd)[0]; id[i[P["beard"](R[i], hc)]] = ID["beard"]
    bands(D, A, id, n, P["bands"]); return id
def edge_ids(kind):
    P = PEOPLE[kind]; return [ID[e] for e in (P["edges"] if P["edges"] is not None else list(dict.fromkeys([b[-1] for b in P["bands"]] + ["hair"] + (["beard"] if P["beard"] else []))))]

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
def waist(kind): w = PEOPLE[kind]["waist"]; return w if w is not None else body(kind).head["root"][1] + .95
def garment(look, seed=0):
    """The hanging part of a costume, or None. skirt: top, length (or clear: how far the hem stays off the ground), col, folds, rows, hem, style, stripe."""
    L = LOOKS[look]; k = L["kind"]; q = dict(dict(length=4.6, style="plain"), **(PEOPLE[k]["skirt"] or {}))
    if L.get("skirt") is False: return None
    if isinstance(L.get("skirt"), dict): q.update(L["skirt"])
    b = body(k); w = q.pop("top", waist(k)); ln = q.pop("length"); c = q.pop("clear", None); return Skirt(b, w, ln if c is None else w - GROUND - c, q.pop("col", L["wrap"]), seed=seed, **q)

# ---------------------------------------------------------------- clothes grown out of the body
def grown(select, colour, off=.12, paint=None, edges=(), smooth=False, folds=60, tick="#4a2412", drape=8, name="cloth", pull=None, bone="head", tl=.28):
    """A garment that is the body's own surface pushed out by `off`. select(r) says which part, in rest-pose terms:
    r.x, r.y, r.z, r.hy (height above the head joint), r.hz, r.noise, r.arm, r.leg, r.head, r.neck (0..1), r.along(boneA, boneB) and r.b (the body).
    paint(a) -> palette ids from rest positions a; edges: colours in the paint that get an ink line.
    folds, tick, tl: how many pen ticks, their colour and length. drape: how far the cloth smooths over the body's small shapes, 0 for a tight fit.
    pull(r) -> (n, 3): an extra push in rest-pose directions that turns with `bone`, for a long beard or hair down the back."""
    return dict(select=select, col=colour, off=off, paint=paint, edges=list(edges), smooth=smooth, folds=folds, tick=tick, drape=drape, name=name, pull=pull, bone=bone, tl=tl)
class Rest:
    def __init__(s, D):
        P = D["parts"]; s.b, s.R = D["b"], D["R0"]; s.x, s.y, s.z = s.R.T; s.hy, s.hz = s.y - D["hc"][1], s.z - D["hc"][2]; s.noise = ring_noise(s.R, .6); s.arm, s.leg, s.head, s.neck = np.maximum(P["armL"], P["armR"]), np.maximum(P["legL"], P["legR"]), P["head"], P["neck"]
    def along(s, a, b): """0 at bone a, 1 at bone b, on either side of the body."""; h = s.b.head; return np.where(s.x > 0, seg_t(s.R, h[a + ".L"], h[b + ".L"]), seg_t(s.R, h[a + ".R"], h[b + ".R"]))
def shirt(colour, sleeve=.45, hem=-.2, neck=.75, **k):
    """Worn outside the trousers. sleeve: 0 none, 1 to the wrist. hem: height above the hip joint. neck: how far below the neck joint it opens at the front."""
    def sel(r): h = r.b.head; t = r.along("upperarm01", "wrist"); return (r.head + r.neck < .45) & (r.y > h["root"][1] + hem + .04 * r.noise) & (r.y < h["neck01"][1] - neck * np.clip(1 - np.abs(r.x) / .75, 0, 1) * (r.z > h["neck01"][2]) + .35) & ((r.arm < .5) | (t < sleeve + .01 * r.noise))
    return grown(sel, colour, **dict(dict(off=.27), **k))
def trousers(colour, leg=1., rise=.9, **k):
    """leg: 0 hip, 1 ankle. rise: height of the waistband above the hip joint."""
    def sel(r): return (r.arm < .3) & (r.y < r.b.head["root"][1] + rise) & ((r.leg < .5) | (r.along("upperleg01", "foot") < leg + .01 * r.noise))
    return grown(sel, colour, **dict(dict(off=.12), **k))
def shoes(colour, top=.93, **k): return grown(lambda r: (r.leg > .5) & (r.along("upperleg01", "foot") > top), colour, **dict(dict(off=.07, folds=0), **k))
def cap(colour, line=.98, slope=.10, **k):
    """line: height of the brim above the head joint."""
    return grown(lambda r: (r.head > .5) & (r.hy > line + .02 * r.noise - slope * r.hz), colour, **dict(dict(off=lambda r: .13 + .10 * np.clip((r.hy - line) / .25, 0, 1), smooth=True, folds=26, tick="#5d4436"), **k))

class Actor:
    def __init__(s, look): s.look, s.L = look, LOOKS[look]; s.kind = s.L["kind"]; s.D = prep(s.kind)
    def meshes(s, p, skirt=None, extra=(), ex=None):
        D = s.D
        p.v0 = p.b.skin(p.Rg, p.P, faces.face_shape(D, ex))
        V = p.verts(); s.V = V; m = Mesh(V, D["T"], np.full(len(D["T"]), ID["skin"]), "body", quiet=D["quiet"]); P = D["parts"]
        m.A = np.column_stack([D["R0"], P["head"], P["neck"], P["armL"], P["armR"], P["legL"], P["legR"], P["handL"], P["handR"], D["dep"], D["up"]]); fm = faces.face_map(s.kind, ex, not (PEOPLE[s.kind]["style"] == "old" and s.L.get("tufts"))); m.paint = lambda a: faces.paint_face(D, a, (PEOPLE[s.kind]["paint"] or paint_person)(D, a), ex, fm); out = [m] + faces.mouth_meshes(D, p, ex)
        if skirt is not None:
            skirt.V = V; sm = Mesh(skirt.step(p), skirt.T, np.full(len(skirt.T), ID[skirt.col]), "skirt"); out.append(sm)
            if s.L.get("coat"):                                 # goat or calf skin: patches of a second colour, see hide()
                f = np.repeat(np.linspace(0, 1, skirt.rows), skirt.nth); th = np.tile(skirt.th, skirt.rows); sm.A = np.c_[np.sin(th) * 2.2, skirt.top - f * skirt.len, np.cos(th) * 2.2]; sm.paint = hide(ID[skirt.col], s.L["coat"]); sm.spots = [ID[s.L["coat"][0]]]
            if s.L.get("apron"):                                # a painted panel: apron = dict(paint=fn(angle, metres below the belt, skirt length) -> ids or -1, edges=[...])
                f = np.repeat(np.linspace(0, 1, skirt.rows), skirt.nth); th = np.tile(skirt.th, skirt.rows); sm.A = np.c_[np.sin(th) * 2.2, skirt.top - f * skirt.len, np.cos(th) * 2.2]; under = getattr(sm, "paint", None) or (lambda a, b=ID[skirt.col]: np.full(len(a), b)); ap = s.L["apron"]
                def pt(a): i = ap["paint"](np.arctan2(a[:, 0], a[:, 2]), skirt.top - a[:, 1], skirt.len); return np.where(i >= 0, i, under(a))
                sm.paint = pt; sm.spots = list(getattr(sm, "spots", [])) + [ID[c] for c in ap["edges"]]
            if skirt.stripe:
                f = np.repeat(np.linspace(0, 1, skirt.rows), skirt.nth); sm.A = np.c_[np.sin(skirt.th)[np.arange(len(f)) % skirt.nth], np.cos(skirt.th)[np.arange(len(f)) % skirt.nth], f]; base = ID[skirt.col]
                def pt(a, base=base): th = np.arctan2(a[:, 0], a[:, 1]) + .62 - .10 * a[:, 2] + .012 * np.sin(a[:, 2] * 40); return stripe_id(th * 2.1, base)
                sm.paint = pt
        out += cloth(s, p); [out.extend(e if isinstance(e, list) else [e]) for e in extra]; return out

def hide(base, coat):
    """Paint for an animal skin. coat = (colour of the patches, how much of them 0..1, seed)."""
    col, amt, seed = coat; r = np.random.default_rng(seed); K = r.normal(0, .85, (6, 3)); ph = r.uniform(0, 6.3, 6)
    def pt(a): n = sum(np.sin(a @ K[i] + ph[i]) for i in range(6)) / 6 + .05 * np.sin(a[:, 0] * 6 + a[:, 2] * 5) * np.sin(a[:, 1] * 7); return np.where(n > .62 - amt, ID[col], base)
    return pt
def stripe_id(d, base):
    id = np.full(len(d), base); r, w = (ID["red"], ID["white"]) if base != ID["red"] else (ID["blue_d"], ID["white"]); a = np.abs(d); id[a < .34] = r; id[a < .15] = w; return id

_cl = {}
def _avg(t, n):
    """Matrix that replaces every vertex by the average of its neighbours."""
    import scipy.sparse as sp
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); a = sp.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)); a.data[:] = 1; return sp.diags(1 / np.maximum(np.asarray(a.sum(1)).ravel(), 1)) @ a
def _rim(t):
    """The open edge of some triangles: its vertices, and the two neighbours of each along the edge."""
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); e, n = np.unique(e, axis=0, return_counts=True); nb = {}
    for a, b in e[n == 1].tolist(): nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    q = [(i, v[0], v[1]) for i, v in nb.items() if len(v) == 2]; return tuple(np.array(q).T) if q else None
def cloth(act, p):
    """Garments grown out of the body surface: fleece, wraps, caps; and the bride's neck rings."""
    D = act.D; R, T = D["R"], D["T"]; hc = D["hc"]; h = D["b"].head; kind = act.kind; key = act.look; L = act.L; out = []
    if key not in _cl:
        n = ring_noise(R, .6); P = D["parts"]; x, y, z = R.T; bad = (P["head"] + P["neck"]) > .45; sets = []; w0 = waist(kind); ny = h["neck01"][1]; uy = h["upperarm01.L"][1]; top = L.get("top", PEOPLE[kind]["top"])
        if top == "fleece":                                      # a sheepskin over one shoulder
            c = h["upperarm01.L"] + np.array([-.25, .3, 0]); d = np.linalg.norm((R - c) / [1.75, 1.75, 2.2], axis=1); sets.append(((d < 1 + .08 * n) & (x > .55) & ~bad, .30 * np.clip((1.05 - d) / .35, .25, 1), "cream", "fleece", None))
        elif top:
            arm = np.maximum(P["armL"], P["armR"]); torso = ~bad & (arm < .5) & (y > w0 - 1.3)
            if top == "halter": sel = torso & (y < uy + .62 + .02 * n) & (np.abs(x) > (y - (ny - 1.75)) * .42 + .01 * n) & (np.abs(x) < 1.9)
            else: sel = torso & (y - (ny - .75 + .75 * x) < .05 * n) & (y < uy + .75)
            sets.append((sel, np.full(len(R), .10), L["wrap"], "wrap", None))
        if L.get("cap"): hy = y - hc[1]; sel = (P["head"] > .5) & (hy > 1.02 + .02 * n - .10 * (z - hc[2])) ; sets.append((sel, .13 + .10 * np.clip((hy - 1.0) / .25, 0, 1), "cream", "cap", None))
        for g in L.get("clothes", ()): r = Rest(D); o = g["off"](r) if callable(g["off"]) else g["off"]; sets.append((g["select"](r), np.broadcast_to(np.asarray(o, float), (len(R),)), g["col"], g["name"], dict(g, pulled=np.asarray(g["pull"](r), float)) if g.get("pull") else g))
        _cl[key] = []
        for sel, off, mat, name, g in sets: ts = T[sel[T].all(1)]; used, inv = np.unique(ts, return_inverse=True); _cl[key].append((used, inv.reshape(-1, 3), off[used], mat, name, dict(g, rim=_rim(inv.reshape(-1, 3)), avg=_avg(inv.reshape(-1, 3), len(used))) if g else None))
    N0 = vnormals(act.V, T)
    for used, t, off, mat, name, g in _cl[key]:
        N = N0[used]; m = Mesh(act.V[used] + N * off[:, None], t, np.full(len(t), ID[mat]), name, quiet=np.ones(len(used), bool) if name in ("fleece", "cap") or g and g["smooth"] else None); m.rest = R[used]; out.append(m)
        if g:
            if g.get("pull"): m.V = m.V + g["pulled"][used] @ p.Rg[g["bone"]].T
            for _ in range(g["drape"]): m.V = .5 * m.V + .5 * (g["avg"] @ m.V)
            if g["rim"] is not None:                              # smooth hems: the cut follows the mesh, so let its edge relax
                i, a, b = g["rim"]
                for _ in range(14): m.V[i] = .5 * m.V[i] + .25 * (m.V[a] + m.V[b])
            m.spec = g; m.key = (key, len(out))
            if g["paint"]: m.A = D["R0"][used]; m.paint = g["paint"]; m.edges = [ID[c] for c in g["edges"]]
            continue
        if name == "wrap" and L.get("stripe"):
            m.A = R[used]; sh = h["upperarm01.L"]; m.paint = lambda a, sh=sh, base=ID[mat]: stripe_id((a[:, 0] - sh[0] * .52) * .86 - (a[:, 1] - sh[1]) * .50 * np.where(a[:, 2] > -.2, 1, -9), base)
        if name == "wrap" and L.get("coat"): m.A = R[used]; m.paint = hide(ID[mat], L["coat"]); m.spots = [ID[L["coat"][0]]]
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

def render(actor, pose, cam, expr=None, skirt=None, extra=(), boil=0., lw=1.0, shadow_dir=None, sprites=True, scale=SS, sway=None, tone=None, grade=None, sc=None, ms=None, others=(), cracks=None, shade_k=1., after=None, locks=(), fleece=1.2):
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
    set_tone(cv, tone, grade, actor.L.get("colours") or PEOPLE[actor.kind]["colours"])
    if sprites: crown(actor, pose, cam, cv, W0, ppu, facing, boil, True, ex)
    idm = paint_scene(sc, cv)
    shade(sc, cv, idm, list(ms) + list(others), cam, shadow_dir if shadow_dir is not None else nrm(nrm(cam.pos - headp) * [1, 0, 1]) * .75 + np.array([0, 1., 0]) - .35 * cam.R[0], shade_k, D["headtri"])
    cloth_marks(actor, pose, cam, cv, W0, ppu, boil, skirt, ms)
    L = sc.contours(eps=.10, minlen=9); bodymask = (sc.ib >= 0) & (sc.ib < sc.off[1])
    for i, q in region_lines(idm, edge_ids(actor.kind), bodymask, k): cv.line(q, W0 * .62, seed=i, sm=3, boil=boil, taper=14)
    for j, m in enumerate(ms):
        if j and getattr(m, "paint", None) is not None:
            mk = (sc.ib >= sc.off[j]) & (sc.ib < sc.off[j + 1])
            for i, q in region_lines(idm, m.edges if hasattr(m, "spec") else m.spots if hasattr(m, "spots") else [ID["white"], ID["patch"]] + ([ID["red"]] if m.mat[0] != ID["red"] else [ID["blue_d"]]), mk, k): cv.line(q, W0 * .45, seed=i, sm=3, boil=boil, taper=8)
    marks(actor, pose, cam, cv, W0, ppu, boil, ex, facing)
    ink_contours(cv, L, W0, ppu, boil, fleece)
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

def set_tone(cv, tone=None, grade=None, colours=None):
    """Colour change for a whole figure: `tone` maps colours (skin to stone), `grade` multiplies them (night, firelight), `colours` swaps palette colours for one person's own."""
    if tone is None and grade is None and not colours: cv.tone = None; cv.lut = LUT; return
    base, swap = LUT, {}
    if colours:
        base = LUT.copy()
        for k, v in colours.items(): base[ID[k]] = bgr(v); swap[tuple(C[k])] = bgr(v)
    g = np.array(grade if grade is not None else (1, 1, 1), np.float32)[::-1]; f = lambda c: np.clip((tone(c) if tone else c) * g, 0, 255); cv.lut = f(base.astype(np.float32)).astype(np.uint8); memo = {}
    def t(c):
        c = tuple(int(v) for v in c); c = swap.get(c, c)
        if c not in memo: memo[c] = tuple(float(v) for v in f(np.array([c], np.float32))[0])
        return memo[c]
    cv.tone = t

def _outward(q):
    """Whether the left of a path, the side tufts(..., -1) uses, points away from its middle."""
    q = np.asarray(q)[:, :2]; d = np.gradient(q, axis=0); n = np.c_[-d[:, 1], d[:, 0]]; return float((n * (q - q.mean(0))).sum()) * -1 > 0
def ink_contours(cv, L, W0, ppu, boil, fleece=1.2):
    for l in L:
        nm = l["mesh"].name; w = W0 * ORDER.get(nm, 1) * l["mesh"].lw * (.72 if l["kind"] == "mat" else 1); q = l["p"]
        if nm == "skirt" and l["kind"] == "border" and getattr(l["mesh"], "noseam", 0): continue
        if nm == "fleece":
            if l["len"] < fleece * ppu: continue            # in a close-up a chin or an arm can leave only a short piece of the edge
            own = hasattr(l["mesh"], "spec"); w3 = tufts(q, (.07 if own else .13) * ppu, (.17 if own else .24) * ppu, np.random.default_rng(5), -1 if not own or _outward(q) else 1); cv.poly(np.vstack([w3, np.asarray(q)[::-1, :2]]), C[next(n for n, i in ID.items() if i == l["mesh"].mat[0])]); cv.line(w3, w * .8, sm=1, seed=1, boil=boil, taper=8); continue
        cv.line(q, w, sm=3, seed=int(l["len"]) % 7, boil=boil, taper=min(26, .3 * ppu))

def shade(sc, cv, idm, ms, cam, L, amt=1., soft=None):
    """One flat drop shadow, cast by the figure on itself (under the chin, arms and hems). No modelling."""
    L = nrm(np.asarray(L, float)); q2 = 2; zb2, ok2 = sc.zb[::q2, ::q2], (sc.ib >= 0)[::q2, ::q2]; ys, xs = np.where(ok2)
    if not len(ys): return
    z = zb2[ys, xs]; ys0, xs0 = ys * q2, xs * q2; px = ((xs0 + .5) / sc.k - W / 2 - cam.shift[0]) / cam.f * z; py = -((ys0 + .5) / sc.k - H / 2 - cam.shift[1]) / cam.f * z; P = cam.pos + px[:, None] * cam.R[0] + py[:, None] * cam.R[1] + z[:, None] * cam.R[2]
    a = nrm(np.cross(L, Y)); b = np.cross(a, L); M = np.stack([a, b, -L]); q = P @ M.T; lo, hi = q.min(0) - .3, q.max(0) + .3; n = 1200; s = n / max(hi[0] - lo[0], hi[1] - lo[1]); w, h = int((hi[0] - lo[0]) * s) + 2, int((hi[1] - lo[1]) * s) + 2; zb = np.full((h, w), 1e9); ib = np.full((h, w), -1, np.int64)
    f = lambda q: np.column_stack([(q[:, 0] - lo[0]) * s, (q[:, 1] - lo[1]) * s, q[:, 2] + 500.])
    for m in ms: raster(f(m.V @ M.T), m.T, .5, zb, ib, 0)
    e = f(q); u = np.clip(e[:, 0].astype(int), 0, w - 1); v = np.clip(e[:, 1].astype(int), 0, h - 1); S = np.zeros(zb2.shape, np.uint8); bias = np.full(len(ys), .30)
    if soft is not None: t = sc.ib[ys0, xs0]; k_ = t < len(soft); bias[k_] += soft[t[k_]] * .80               # nose and lips throw no shadow over the face; the chin still shades the neck
    S[ys, xs] = 255 * (e[:, 2] > zb[v, u] + bias)
    r = 2 * q2; S = cv2.resize(S, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); S = cv2.medianBlur(S, 7)
    n_, lab, st, _ = cv2.connectedComponentsWithStats((S > 100).astype(np.uint8)); a0 = .0022 * len(ys) / 4 + 1; S = (S * np.clip(st[:, 4] / a0 - 1, 0, 1)[lab]).astype(np.uint8)       # specks fade out instead of blinking
    fig = cv2.resize(((idm >= 0) * 255).astype(np.uint8), (S.shape[1], S.shape[0]), interpolation=cv2.INTER_AREA) > 100; n_, lab, st, _ = cv2.connectedComponentsWithStats((fig & (S <= 100)).astype(np.uint8)); keep = np.clip(st[:, 4] / a0 - 1, 0, 1); keep[0] = 1; S = (255 - (255 - S) * keep[lab]).astype(np.uint8)       # so do lit specks inside a shadow
    S = cv2.GaussianBlur(S, (0, 0), 3.2); S = np.clip((cv2.resize(S, (sc.w, sc.h), interpolation=cv2.INTER_CUBIC).astype(np.float32) - 112) / 32, 0, 1) * (idm >= 0)
    S = (S * .60 * amt)[..., None]; cv.c[:] = (cv.c * (1 - S) + (cv.c * .40 + np.array(bgr("#2a1230"), np.float32) * .25) * S).astype(np.uint8)


FOLDS = {}
def _area(m): V, T = m.rest, getattr(m, 'T0', m.T); a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); return a / a.sum()      # on the resting body, so the marks don't depend on which frame came first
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
        for i, c in enumerate(bc if isinstance(bc, list) else [bc] if bc else []): n = len(bc) if isinstance(bc, list) else 1; band(bw * i / n, bw * (i + 1) / n, c)      # a list is a girdle of several strings
        if sk.style == "hide":
            for t in range(0, sk.nth, 6):
                c = (g(0, t) * .2 + g(1, t) * .8); q = cam.proj(np.array([c, g(0, t), g(1, t + 1)])); n = nrm(c - (pose.P["root"] + pose.Rg["root"] @ np.array([0, 1.0, .5]))); vs = np.dot(n * [1, 0, 1], nrm(cam.pos - c))
                if vs > .15 and sc.visible(q[:1], .12)[0]: th = np.linspace(0, 6.28, 14); P = np.c_[.075 * ppu * max(vs, .4) * np.cos(th), .115 * ppu * np.sin(th)] + q[0, :2]; cv.poly(P, C["cream"], z=q[0, 2], bias=.2); cv.line(P, W0 * .55, sm=0, t0=0, t1=0, seed=t); cv.line(np.array([[0, -.07 * ppu], [.01 * ppu, 0], [0, .07 * ppu]]) + q[0, :2], W0 * .5, taper=4, sm=0)
    for i, (m, P) in enumerate(sc.meshes):
        g = getattr(m, "spec", None)
        if m.name not in ("fleece", "wrap", "cap") and not g: continue
        key = m.key if g else (actor.kind, m.name)
        if key not in FOLDS: rng = np.random.default_rng(9); FOLDS[key] = [(int(t), rng.uniform(0, 6.28)) for t in rng.choice(len(m.T), g["folds"] if g else {"fleece": 90, "cap": 26}.get(m.name, 60), p=_area(m))]
        for t, a in FOLDS[key]:
            if m.T[t, 0] == m.T[t, 1]: continue              # a part that a story has cut away
            A, B, Cc = m.V[m.T[t]]; c = (A + B + Cc) / 3; n = nrm(np.cross(B - A, Cc - A))
            if np.dot(n, cam.pos - c) < 0: continue
            e1 = nrm(Y - n * n[1]); e2 = np.cross(n, e1)
            if m.name == "fleece": th = np.linspace(a, a + 3.9, 8); sline(c + n * .02 + (np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2) * .095, W0 * .5, col=bgr(g["tick"] if g else "#5d4436"), t=5, sm=0)
            else: sline(np.array([c, c + e1 * (g["tl"] / 2 if g else .14) + e2 * .03, c + e1 * (g["tl"] if g else .28)]) + n * .02, W0 * .5, col=bgr(g["tick"] if g else {"red": "#4c0d14", "blue": "#14244c", "cloth": "#7a6a58"}.get(actor.L["wrap"], "#4a2412") if m.name == "wrap" else "#5d4436"), t=6, sm=0, eps=.2 if m.name == "wrap" or g else .03)

# ---------------------------------------------------------------- drawn marks: faces, muscles, ticks
def marks(actor, pose, cam, cv, W0, ppu, boil, ex, facing):
    D = actor.D; an, V, R, hc, sc = D["an"], actor.V, D["R"], D["hc"], cv.sc; bm = (sc.ib >= 0) & (sc.ib < sc.off[1]); N = vnormals(V, D["T"])
    hR = pose.Rg["head"]; hN = lambda r: nrm((r - hc) / D["hs"] * [1.1, .25, 0] + [0, 0, .62]) @ hR.T
    def drawn(a, w, col=INKC, t=16, eps=.12, head=False, **kw):
        p3 = an.at(V, a); q = cam.proj(p3); v = sc.visible(q, eps); r = an.at(R, a); n = hN(r) if head else an.at(N, a); v &= (np.einsum("ij,ij->i", n, nrm(cam.pos - p3)) > .02) | (head is None); i = np.where(v)[0]
        if len(i) < 2: return
        for g in np.split(i, np.where(np.diff(i) > 1)[0] + 1):
            if len(g) > 1: cv.line(q[g], w, col, rest=r[g], boil=boil, taper=t, wob=.5, mask=bm, **kw)
    # ticks: enough to texture the skin, never a pattern
    for nm, n, ang, l, col in PEOPLE[actor.kind]["ticks"] or TICKS:
        for tri, bar, ww in ticks(actor.kind, hash_(nm), n, nm, ang, l): drawn((tri, bar), W0 * .5 * ww, bgr(col), 5, sm=0)
    for ax, sg, pts, w, part in body_lines(actor.kind):
        a = _cast(actor.kind, ax, sg, tuple(map(tuple, pts)), part); drawn(a, W0 * w, t=18)
    for q3, w, fillc in hand_art(actor.kind):
        if fillc:
            p3 = an.at(V, q3); nn = an.at(N, q3)
            if np.mean(np.einsum('ij,ij->i', nn, nrm(cam.pos - p3))) > .12: q = cam.proj(p3); cv.poly(q, C[fillc], z=q[:, 2].mean(), bias=.12, mask=bm); drawn((np.r_[q3[0], q3[0][:1]], np.r_[q3[1], q3[1][:1]]), W0 * w, t=3, sm=0)
        else: drawn(q3, W0 * w, t=6, sm=0)
    if facing > -.6: faces.face_lines(actor, cam, cv, W0 * float(np.clip((ppu / 95) ** .35, .72, 1)), ppu, ex, drawn, bm)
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
# where the pen ticks go: part of the body, how many, angle, length, colour
TICKS = [("torso", 60, 75, .2, "#3a1210"), ("arms", 110, 20, .18, "#3a1210"), ("hands", 40, 60, .12, "#3a1210"), ("legs", 110, 70, .2, "#3a1210"), ("face", 12, 80, .05, "#6a2c1a"), ("hair", 150, 80, .10, "#4a2f35")]
def both(pts, w, part="torso", ax="z", sg=1): return [(ax, sg, pts, w, part), (ax, sg, [(-x, y) for x, y in pts], w, part)]
def _rel(k, dy=0):
    u = body(k).head["upperarm01.L"][1]; r = body(k).head["root"][1]; return both([(.15, u + .30 + dy), (.6, u + .36 + dy), (1.15, u + .46 + dy)], .55) + [("z", -1, [(0, u + .3), (.03, u - 1.4), (0, r + 1.2)], .5, "torso")]
_ln = {}
def body_lines(kind):
    if kind not in _ln: l = PEOPLE[kind]["lines"]; _ln[kind] = _rel(kind) if l is None else l
    return _ln[kind]
_cc = {}
def _cast(kind, ax, sg, pts, part):
    k = (kind, ax, sg, pts, part)
    if k not in _cc:
        D = prep(kind); P = catmull(pts, 7) if len(pts) > 2 else np.linspace(pts[0], pts[-1], 6); arm = D["parts"]["armL"] + D["parts"]["armR"]; sel = {"head": D["headtri"], "torso": arm[D["T"]].max(1) < .6}[part]; _cc[k] = D["an"].cast(P, ax, sg, sel)
        if len(_cc) > 4000: _cc.pop(next(iter(_cc)))
    return _cc[k]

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
                    tr, ba = an.pin(np.array(P), sel); u0, w_ = rng.uniform(0, .6), rng.uniform(.7, 1.3)
                    if nm == "head": q_ = (an.at(R, (tr, ba)) - D["hc"]) / D["hs"]; hit = (np.abs(q_[:, 0]) < D["mouthw"] + .10) & (q_[:, 1] < D["mouth"] + .12) & (q_[:, 1] > D["mouth"] - D["lipw"] - .08) & (q_[:, 2] > .2); e_ = int(np.argmax(hit)) if hit.any() else len(tr); tr, ba = tr[:e_], ba[:e_]      # stop short of the lips
                    if len(tr) > 1: L.append(((tr, ba), u0, w_))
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
        D = actor.D; u_ = np.unique(D["T"]); u_ = u_[D["parts"]["head"][u_] > .5]; q = D["R0"][u_] - D["hc"]; q = q[np.abs(q[:, 1] - d[1]) < .05]; u = np.array([d[0], d[2]]) / math.hypot(d[0], d[2]); v = q[:, [0, 2]] - [0, .05]; c = v @ u; o = np.abs(v @ [-u[1], u[0]]) < .14; r = c[o].max() - .03; _hp[k] = (u[0] * r, d[1], u[1] * r + .05)
    return _hp[k]
def plumes(spec):
    """1 for the usual fan of seven, or your own list: (angle, length, 0 white / 1 black / a colour name[, width])."""
    q = spec if isinstance(spec, (list, tuple)) else [(-52, 1.7, 0), (-34, 2.15, 1), (-17, 2.45, 0), (0, 2.65, 0), (17, 2.45, 1), (34, 2.15, 0), (52, 1.7, 1)]; return [(p + (.30,))[:4] for p in map(tuple, q)]
def crown(actor, pose, cam, cv, W0, ppu, facing, boil, behind, ex=None):
    """Plumes, cowries and the mane: drawn flat at 3D anchor points, in front of or behind the head by depth."""
    D = actor.D; hc = D["hc"]; hz = cam.proj(pose.at("head", (0, .6, 0))[None])[0, 2]; hs = D["hs"]; L = lambda x, y, z: pose.at("head", (x * hs, y * hs, z * hs)); it = []
    LK = actor.L; h = D["b"].head
    if LK.get("plumes"):
        rng = np.random.default_rng(3)
        for i, (a, l, dark, wide) in enumerate(plumes(LK["plumes"])):
            r = math.radians(a); base = (math.sin(r) * .50, .98, -.18 - .14 * math.cos(r)); pts = []
            for t in np.linspace(0, 1, 9): bend = t * t; pts.append(L(base[0] + math.sin(r) * l * t * (.55 + .25 * t) + SWAY[0] * bend, base[1] + l * t * math.cos(r * .8) - .16 * bend * l * .4, base[2] - .10 * bend * l + SWAY[1] * bend))
            it.append(("plume", np.array(pts), dark, wide, i))
    if LK.get("cowries"):
        for i in range(-5, 6):
            a = i * .30; it.append(("cowrie", np.array([L(math.sin(a) * .735, .885 + .05 * math.cos(a), math.cos(a) * .93 - .0 + .02)]), a, .075, i))
    if LK.get("mane"):
        rng = np.random.default_rng(8)
        for layer, (r0, l0, zz, n) in enumerate([(.72, .95, -.30, 34), (.70, .66, -.08, 30)]):
            for i in range(n):
                a = math.radians(-138 + 276 * i / (n - 1) + rng.uniform(-3, 3)); l = l0 * rng.uniform(.8, 1.15); b = np.array([math.sin(a) * r0, .52 + math.cos(a) * (r0 + .32), zz - .1]); d = np.array([math.sin(a), math.cos(a) * 1.05, -.12 - .1 * layer]); g = np.array([0, -.16, 0])
                pts = [L(*(b + d * l * t + (g + [SWAY[0], 0, SWAY[1]]) * t * t)) for t in np.linspace(0, 1, 6)]; it.append(("tuft", np.array(pts), layer, .13 * rng.uniform(.8, 1.2), layer * 100 + i))
    if LK.get("beads"):                                         # 1, or a dict: y height, n beads to each side, step between them (radians), r size, cols
        B_ = dict(dict(y=1.20, n=6, step=.225, r=.062, cols=("gold", "red", "white")), **(LK["beads"] if isinstance(LK["beads"], dict) else {}))
        for i in range(-B_["n"], B_["n"] + 1): a = i * B_["step"]; b = _headpt(actor, (math.sin(a), B_["y"] - .10 * (1 - math.cos(a)), math.cos(a)), i); it.append(("bead", np.array([L(*b)]), a, B_["r"], i))
    if LK.get("hoops"):
        H_ = LK["hoops"] if isinstance(LK["hoops"], (list, tuple)) else [{}]      # 1, or a list of rings: at (out, up, forward) on the head, r size, col, lean outwards, fat
        for j, q_ in enumerate(H_):
            q_ = dict(dict(at=(1.0, -.30, .02), r=.24, col="gold", lean=.05, fat=1.), **q_); r_ = q_["r"]
            for sd in (-1, 1): c = np.array(q_["at"]) * [sd, 1, 1]; it.append(("hoop", np.array([L(*(c + [q_["lean"] * sd * math.sin(t), r_ * math.cos(t), r_ * math.sin(t)])) for t in np.linspace(0, 2 * np.pi, 20)]), sd, (q_["col"], q_["fat"]), sd + 5 + 10 * j))
    if LK.get("tufts"):                                         # an old man's white brows and goatee, rooted in the skin
        rng = np.random.default_rng(4); F = PEOPLE[actor.kind]["face"]; e = expr(ex); an, V, hs = D["an"], actor.V, D["hs"]; hR = pose.Rg["head"]
        root = lambda P: an.at(V, an.cast(np.array(P, float) * hs + hc[:2], "z", 1, D["headtri"]))
        xs = [(-4 + j) * .050 for j in range(9)]; B = root([(x, D["mouth"] - D["lipw"] - .16 - .10 * (1 - (x / .22) ** 2)) for x in xs])
        for j, x in enumerate(xs): l = rng.uniform(.55, .80) * (1 - abs(j - 4) * .10); it.append(("goat", np.array([B[j] + hR @ np.array([x * .5 * t + SWAY[0] * t * t, -l * t, .10 * t - .10 * t * t + SWAY[1] * t * t]) for t in np.linspace(0, 1, 5)]), 0, .070, 300 + j))
        for sd in (-1, 1):
            c = faces.brow(F, e, 0 if sd < 0 else 1)[1]; c = c[np.linspace(0, len(c) - 1, 8).astype(int)]; B = root(c * [sd, 1])
            for j in range(8): f = j / 7; l = rng.uniform(.20, .30) * (1 - .25 * f); d_ = np.array([(.38 + .22 * f) * sd, .66 - .46 * f, .28 - .85 * f]); it.append(("browt", np.array([B[j] + hR @ (d_ * l * t + np.array([.05 * sd * t * t, -.10 * t * t, -.05 * t * t])) for t in np.linspace(-.12, 1, 5)]), 0, .055, 330 + j + 20 * (sd > 0)))
    out = []; p3s = {i: p for k_, p, _, _, i in it if k_ in ("goat", "browt")}; bead_cols = LK["beads"].get("cols", ("gold", "red", "white")) if isinstance(LK.get("beads"), dict) else ("gold", "red", "white")
    for kind, p3, a, w, i in it:
        q = cam.proj(p3); zc = q[:, 2].mean(); bh = zc > hz + (.0 if kind != "cowrie" else 9)
        if kind == "plume": bh = facing > -.1 if abs(facing) > .25 else True
        if kind == "goat": bh = facing <= -.55
        if kind == "browt": bh = False if facing > -.2 and np.dot(pose.Rg["head"] @ nrm(np.array([.75 * (1 if i >= 350 else -1), 0, .66])), nrm(cam.pos - p3[0])) > -.02 else None
        if kind == "hoop": vis = 1; bh = np.dot(pose.Rg["head"] @ np.array([a, 0, 0]), nrm(cam.pos - p3[0])) < -.45
        if kind in ("cowrie", "bead"): nn = pose.Rg["head"] @ np.array([math.sin(a), 0, math.cos(a)]); vis = np.dot(nn, nrm(cam.pos - p3[0])); bh = None if vis < .12 else False
        if bh is None or bh != behind: continue
        out.append((zc, kind, q, a, w, i, vis if kind in ("cowrie", "bead") else 0))
    for zc, kind, q, a, w, i, vis in sorted(out, key=lambda t: -t[0]):
        zt = None if behind else zc; rng = np.random.default_rng(i + 40)
        if kind == "bead":
            th = np.linspace(0, 2 * np.pi, 14); P = np.c_[w * ppu * max(vis, .4) * np.cos(th), w * ppu * np.sin(th)] + q[0, :2]; cv.poly(P, C[bead_cols[i % len(bead_cols)]], z=zc, bias=.35); cv.line(P, W0 * .5, z=zc, bias=.35, sm=0, t0=0, t1=0, seed=i); continue
        if kind == "hoop":
            hz_ = None if behind else zc; hc_, hf = w; cv.line(q, max(W0 * 1.9, .07 * ppu) * hf, z=hz_, bias=.5, sm=0, t0=0, t1=0, press=.1); cv.line(q, max(W0 * .9, .035 * ppu) * (hf * 1.5 - .5), col=C[hc_], z=hz_, bias=.5, sm=0, t0=0, t1=0, press=.1); continue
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
        wd = w * ppu * (.55 + .75 * t) * np.clip((1 - t) / .16, 0, 1) ** .5 * np.clip(t / .06 + .3, 0, 1); col, lc = (C[a], bgr("#8d7c82") if sum(C[a]) < 240 else INKC) if isinstance(a, str) else (C["black"], bgr("#8d7c82")) if a else (C["cream"], INKC); L_, R_ = [], []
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

def _nandi(a): x, v, e = a.T; id = np.where(x < -.02, ID["red"], ID["cream"]); id[np.abs(x + .02) < .07] = ID["black"]; z = np.abs(((v * 4.5) % 1) - .5 - .35 * np.abs(x)); id[(x > .05) & (z < .07)] = ID["black"]; id[np.abs(e) > .90] = ID["black"]; return id
def _luo(a):
    x, v, e = a.T; id = np.full(len(x), ID["luo"]); id[np.abs(x) < .055] = ID["luo_l"]; z = np.abs(((v * 3 - .9 * np.abs(x) + .5) % 1) - .5); id[z < .055] = ID["luo_l"]
    dot = np.hypot(np.abs(x) - .52, (((v * 3 - .9 * np.abs(x)) % 1) - .5) * .55); id[dot < .075] = ID["luo_l"]; id[np.abs(e) > .93] = ID["hide_d"]; return id
# pattern(a) -> palette ids, where a = (across, along, edge) in -1..1; colours that get an ink line; how pointed (.8) or round (.5) it is
SHIELDS = {"nandi": (_nandi, ["black"], .8), "luo": (_luo, ["luo_l"], .55)}
def shield(c, face, up, kind="nandi", h=6.2, w=2.1, bulge=.7):
    """Leaf-shaped hide shield, gently domed, painted per pixel. `face` points out of its front. kind: a pattern in SHIELDS."""
    paint, edges, round_ = SHIELDS[kind]; f = nrm(face); u = nrm(np.asarray(up, float) - f * np.dot(up, f)); r = np.cross(u, f); nu, nv = 25, 41; V, A = [], []
    for v in np.linspace(-1, 1, nv):
        ww = w * (1 - abs(v) ** 2.3) ** round_ + .02
        for x in np.linspace(-1, 1, nu): V.append(c + r * x * ww + u * v * h / 2 + f * bulge * (1 - x * x) * (1 - v * v) ** .5); A.append((x * ww / w, v, x))
    T = tris([[i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j] for i in range(nv - 1) for j in range(nu - 1)]); m = Mesh(np.array(V), T, np.full(len(T), ID["red"]), "prop"); m.A = np.array(A)
    m.paint = paint; m.edges = [ID[e] for e in edges]; return m
