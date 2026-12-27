"""Draws a posed cast member: flat paint, traced ink, drawn marks, costume."""
import math
import numpy as np, cv2
import mh
from mh import nrm, rot, euler, X, Y, Z, Pose
from ink3d import *
from chars import *

def seg_t(R, a, b): d = b - a; return ((R - a) @ d) / (d @ d)
def ring_noise(R, s=1.0): return .5 * np.sin(R[:, 0] * 9 * s + R[:, 2] * 7 * s) + .5 * np.sin(R[:, 1] * 11 * s + R[:, 0] * 5 * s)

def paint_luanda(D, A):
    """A columns: rest xyz, head, neck, armL, armR, legL, legR, handL, handR."""
    R = A[:, :3]; hc = D["hc"]; h = D["b"].head; n = ring_noise(R); id = np.full(len(R), ID["skin"]); x, y, z = R.T
    hd = (A[:, 3] + A[:, 4]) > .5; hy = y - hc[1]; limb = A[:, 5:9].max(1) > .5
    hair = hd & ((hy > .92) | ((z < hc[2] + .02) & (hy > .15 + .1 * n) & (np.abs(x) < .66)) ); id[hair] = ID["hair"]
    id[hd & beard(R, hc)] = ID["beard"]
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
PAINT = {"luanda": paint_luanda, "warrior": paint_warrior}
EDGES = {"luanda": ["red", "white", "beard", "hair"], "warrior": ["red", "white", "hair"]}

# ---------------------------------------------------------------- cloth
class Skirt:
    """A hanging wrap: rings that rest on the hips and are pushed out by the legs, with folds that lag behind."""
    def __init__(s, b, top, length, col, flare=.10, folds=9, seed=0, nth=96, rows=16, waist=None, hem=.05):
        s.b, s.top, s.len, s.col, s.fl, s.k, s.nth, s.rows, s.hem = b, top, length, col, flare, folds, nth, rows, hem; s.prev = None; rng = np.random.default_rng(seed)
        th = np.linspace(0, 2 * np.pi, nth, endpoint=False); s.th = th; s.fold = sum(a * np.sin(f * th + p) for a, f, p in zip((.55, .35, .3), (folds, folds * 1.7 // 1, folds // 2), rng.uniform(0, 6, 3)))
        s.jag = rng.uniform(-1, 1, nth); q = []
        for r in range(rows - 1):
            for t in range(nth): q.append([r * nth + t, r * nth + (t + 1) % nth, (r + 1) * nth + (t + 1) % nth, (r + 1) * nth + t])
        s.T = tris(q); V = b.V0[np.unique(b.quads0)]; s.wst = V[np.abs(V[:, 1] - top) < .35]; s.wst = s.wst[np.abs(s.wst[:, 0]) < 2.6]
    def step(s, p, lag=.45):
        hR, hp = p.Rg["root"], p.P["root"]; h0 = s.b.head["root"]; D = prep(s.b.kind)
        if not hasattr(s, "ids"):
            P = D["parts"]; arm = P["armL"] + P["armR"]; s.ids = np.where((arm < .3) & (D["R"][:, 1] < s.top + .6) & (D["R"][:, 1] > -7))[0]; s.ids = s.ids[np.isin(s.ids, np.unique(D["T"]))][::3]
        V = (s.V[s.ids] - hp) @ hR; off = np.array([0, s.top, h0[2] + .5]) - h0; rad = np.zeros((s.rows, s.nth)); cen = np.zeros((s.rows, 3)); th = np.arctan2(V[:, 0] - off[0], V[:, 2] - off[2]) % (2 * np.pi); rr = np.hypot(V[:, 0] - off[0], V[:, 2] - off[2]); bi = (th / (2 * np.pi) * s.nth).astype(int) % s.nth
        k = np.hanning(13); k /= k.sum(); cur = None; drop = s.len / (s.rows - 1)
        for r in range(s.rows):
            f = r / (s.rows - 1); y = off[1] - f * s.len; cen[r] = off + [0, -f * s.len, 0]; m = np.abs(V[:, 1] - y) < .42; tgt = np.zeros(s.nth); np.maximum.at(tgt, bi[m], rr[m])
            # stretch across gaps like cloth: convex hull of the ring
            tgt = np.maximum(tgt, .9); an = s.th[tgt > 0]; pt = np.c_[np.sin(an), np.cos(an)] * tgt[tgt > 0][:, None]; dirs = np.c_[np.sin(s.th), np.cos(s.th)]; sup = (dirs @ pt.T).max(1); hull = np.array([np.min(sup / np.maximum(dirs @ q, 1e-2)) for q in dirs]) if len(pt) else tgt
            t = hull + .14 + .04 * f; t = np.convolve(np.r_[t[-6:], t, t[:6]], k, "valid"); t = np.maximum(t, hull + .10)
            if cur is not None: t = np.maximum(t, cur - .16 * drop) if f > .15 else t       # cloth falls, it doesn't tuck in
            if cur is not None and f <= .4: t = np.minimum(t, cur + 2.2 * drop)
            cur = t; rad[r] = t
        if s.prev is not None: w = np.linspace(0, lag, s.rows)[:, None]; rad = np.maximum(rad * (1 - w) + s.prev * w, rad - .02)
        s.prev = rad.copy(); f = np.linspace(0, 1, s.rows)[:, None]; u = np.stack([np.sin(s.th), 0 * s.th, np.cos(s.th)], 1); R = rad + (s.fold[None] + .3) * .12 * f ** 1.1; L = cen[:, None, :] + R[..., None] * u[None]; L[-1, :, 1] += s.hem * s.jag
        s.P3 = L.reshape(-1, 3) @ hR.T + hp; return s.P3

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
class Actor:
    def __init__(s, kind): s.kind, s.D = kind, prep(kind)
    def meshes(s, p, skirt=None, extra=()):
        D = s.D; V = p.verts(); s.V = V; out = [Mesh(V, D["T"], np.full(len(D["T"]), ID["skin"]), "body", quiet=D["quiet"])]
        if skirt is not None: skirt.V = V; out.append(Mesh(skirt.step(p), skirt.T, np.full(len(skirt.T), ID[skirt.col]), "skirt"))
        out += list(cloth(s, p)); [out.extend(e if isinstance(e, list) else [e]) for e in extra]; return out

_cl = {}
def cloth(act, p):
    """Garments grown out of the body surface: Luanda's fleece, the warrior's red wrap."""
    D = act.D; R, T = D["R"], D["T"]; hc = D["hc"]; h = D["b"].head; key = act.kind
    if key not in _cl:
        n = ring_noise(R, .6); P = D["parts"]; x, y, z = R.T; bad = (P["head"] + P["neck"]) > .45
        if key == "luanda":
            c = h["upperarm01.L"] + np.array([-.25, .3, 0]); d = np.linalg.norm((R - c) / [1.75, 1.75, 2.2], axis=1); sel = (d < 1 + .08 * n) & (x > .55) & ~bad; off = .30 * np.clip((1.05 - d) / .35, .25, 1); mat = "cream"
        else:
            arm = np.maximum(P["armL"], P["armR"]); low = np.maximum(P["legL"], P["legR"]); neckline = (y - (h["neck01"][1] - .75 + .75 * x)) ; sel = ~bad & (arm < .5) & (y > 2.42) & (neckline < 0 + .05 * n) & (y < h["upperarm01.L"][1] + .75); off = np.full(len(R), .10); mat = "red"
        ts = T[sel[T].all(1)]; used, inv = np.unique(ts, return_inverse=True); _cl[key] = (used, inv.reshape(-1, 3), off[used], mat, D["N"][used])
    used, t, off, mat, _ = _cl[key]; N = vnormals(act.V, T)[used]
    yield Mesh(act.V[used] + N * off[:, None], t, np.full(len(t), ID[mat]), "fleece" if mat == "cream" else "wrap", quiet=np.ones(len(used), bool) if mat == "cream" else None)

def tufts(p, amp, step, rng, side=1):
    """Turn an edge into fleecy scallops. Returns the scalloped polyline."""
    q = resample(np.asarray(p, float)[:, :2], step); d = np.gradient(q, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1); n /= np.hypot(*n.T)[:, None] + 1e-9; o = []
    for i in range(len(q) - 1):
        a = amp * rng.uniform(.5, 1.3); o += [q[i], q[i] * .8 + q[i + 1] * .2 + n[i] * side * a, q[i] * .3 + q[i + 1] * .7 + n[i] * side * a * .9]
    return catmull(np.array(o + [q[-1]]), 5)

def render(actor, pose, cam, expr=None, skirt=None, extra=(), boil=0., lw=1.0, shadow_dir=None, sprites=True, scale=SS):
    D = actor.D; sc = Scene(cam, scale); ms = actor.meshes(pose, skirt, extra); [sc.add(m) for m in ms]; cv = Canvas(sc); V = actor.V; R, T, hc = D["R"], D["T"], D["hc"]; k = sc.k
    headp = pose.at("head", (0, .4, 0)); z = cam.proj(headp[None])[0, 2]; ppu = cam.f / max(z, 1); W0 = lw * np.clip(4.6 * (ppu / 120) ** .42, 2.0, 8.5); ln = ppu
    fwd = pose.Rg["head"] @ Z; facing = float(np.dot(nrm(cam.pos - headp), fwd))
    if sprites: crown(actor, pose, cam, cv, W0, ppu, facing, boil, behind=True)
    # paint
    idm = sc.matbuf(); P = D["parts"]; A = np.column_stack([R, P["head"], P["neck"], P["armL"], P["armR"], P["legL"], P["legR"], P["handL"], P["handR"]]); ys, xs, a = attr(sc, 0, A); idm[ys, xs] = PAINT[actor.kind](D, a)
    m = idm >= 0; cv.c[m] = LUT[idm[m]]; cv.a[m] = 255
    shade(sc, cv, idm, ms, cam, shadow_dir if shadow_dir is not None else nrm(nrm(cam.pos - headp) * [1, 0, 1]) * .75 + np.array([0, 1., 0]) - .35 * cam.R[0])
    cloth_marks(actor, pose, cam, cv, W0, ppu, boil, skirt, ms)
    # traced ink
    L = sc.contours(eps=.10, minlen=9)
    order = {"blade": .95, "body": 1, "skirt": 1, "wrap": 1, "fleece": 1, "spear": .8}
    bodymask = np.isin(sc.ib, []) if 0 else (sc.ib >= 0) & (sc.ib < sc.off[1])
    for i, q in region_lines(idm, [ID[e] for e in EDGES[actor.kind]], bodymask, k): cv.line(q, W0 * .62, seed=i, sm=3, boil=boil, taper=14)
    marks(actor, pose, cam, cv, W0, ppu, boil, expr or {}, facing)
    rng = np.random.default_rng(5)
    for l in L:
        w = W0 * order.get(l["mesh"].name, 1) * (.72 if l["kind"] == "mat" else 1); q = l["p"]
        if l["mesh"].name == "fleece":
            if l["len"] < 1.2 * ppu: continue
            w3 = tufts(q, .13 * ppu, .24 * ppu, np.random.default_rng(5), -1); cv.poly(np.vstack([w3, np.asarray(q)[::-1, :2]]), C["cream"]); cv.line(w3, w * .8, sm=1, seed=1, boil=boil, taper=8); continue
        cv.line(q, w, sm=3, seed=int(l["len"]) % 7, boil=boil, taper=min(26, .3 * ppu))
    if sprites: crown(actor, pose, cam, cv, W0, ppu, facing, boil, behind=False)
    return cv

def shade(sc, cv, idm, ms, cam, L):
    """One flat drop shadow, cast by the figure on itself (under the chin, arms and hems). No modelling."""
    L = nrm(np.asarray(L, float)); ys, xs = np.where(sc.zb < 1e8)
    if not len(ys): return
    z = sc.zb[ys, xs]; px = ((xs + .5) / sc.k - W / 2 - cam.shift[0]) / cam.f * z; py = -((ys + .5) / sc.k - H / 2 - cam.shift[1]) / cam.f * z; P = cam.pos + px[:, None] * cam.R[0] + py[:, None] * cam.R[1] + z[:, None] * cam.R[2]
    a = nrm(np.cross(L, Y)); b = np.cross(a, L); M = np.stack([a, b, -L]); q = P @ M.T; lo, hi = q.min(0) - .3, q.max(0) + .3; n = 1500; s = n / max(hi[0] - lo[0], hi[1] - lo[1]); w, h = int((hi[0] - lo[0]) * s) + 2, int((hi[1] - lo[1]) * s) + 2; zb = np.full((h, w), 1e9); ib = np.full((h, w), -1, np.int64)
    f = lambda q: np.column_stack([(q[:, 0] - lo[0]) * s, (q[:, 1] - lo[1]) * s, q[:, 2] + 500.])
    for m in ms: raster(f(m.V @ M.T), m.T, .5, zb, ib, 0)
    e = f(q); u = np.clip(e[:, 0].astype(int), 0, w - 1); v = np.clip(e[:, 1].astype(int), 0, h - 1); S = np.zeros(sc.zb.shape, np.uint8); S[ys, xs] = 255 * (e[:, 2] > zb[v, u] + .30)
    r = 4; S = cv2.resize(S, None, fx=1 / r, fy=1 / r, interpolation=cv2.INTER_AREA); S = cv2.medianBlur(S, 7)
    n_, lab, st, _ = cv2.connectedComponentsWithStats((S > 100).astype(np.uint8)); a0 = .0022 * len(ys) / r ** 2; S = (S * np.clip(st[:, 4] / a0 - 1, 0, 1)[lab]).astype(np.uint8)       # specks fade out instead of blinking
    fig = cv2.resize(((idm >= 0) * 255).astype(np.uint8), (S.shape[1], S.shape[0]), interpolation=cv2.INTER_AREA) > 100; n_, lab, st, _ = cv2.connectedComponentsWithStats((fig & (S <= 100)).astype(np.uint8)); keep = np.clip(st[:, 4] / a0 - 1, 0, 1); keep[0] = 1; S = (255 - (255 - S) * keep[lab]).astype(np.uint8)       # so do lit specks inside a shadow
    S = cv2.GaussianBlur(S, (0, 0), 3.2); S = np.clip((cv2.resize(S, (sc.w, sc.h), interpolation=cv2.INTER_CUBIC).astype(np.float32) - 112) / 32, 0, 1) * (idm >= 0)
    S = (S * .60)[..., None]; cv.c[:] = (cv.c * (1 - S) + (cv.c * .40 + np.array(bgr("#2a1230"), np.float32) * .25) * S).astype(np.uint8)

FOLDS = {}
def _area(m): a = np.linalg.norm(np.cross(m.V[m.T[:, 1]] - m.V[m.T[:, 0]], m.V[m.T[:, 2]] - m.V[m.T[:, 0]]), axis=1); return a / a.sum()
def cloth_marks(actor, pose, cam, cv, W0, ppu, boil, sk, ms):
    """Belt, fold lines, stitched hem and pen ticks on the skirt; curls on the fleece; pulls on the wrap."""
    sc = cv.sc
    def sline(P3, w, col=INKC, t=14, eps=.10, **kw):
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
        for i in range(120):
            t, r = rng.uniform(0, sk.nth), int(rng.integers(2, sk.rows - 2)); a, b = g(r, t), g(r + 1, t); sline(np.array([a, a * .5 + b * .5, a * .1 + b * .9]) if rng.random() < .88 else np.array([a, (a + g(r, t + 1)) / 2, g(r, t + 1)]), W0 * .45, col=bgr("#4a2412"), t=5, sm=0)
        if sk.col == "hide":
            for t in range(0, sk.nth, 1): sline(np.array([g(sk.rows - 1, t), g(sk.rows - 1, t + .0) + [rng.normal(0, .03), -.22 * rng.uniform(.6, 1.3), 0]]), W0 * .8, t=4, eps=.5, sm=0)
        else:
            for t in range(0, sk.nth, 2): sline(np.array([g(sk.rows - 2, t), g(sk.rows - 2, t + 1)]), W0 * .7, col=C["cream"], t=3, sm=0)
        band(0, 1.6 if sk.col == "hide" else 1.1, "red" if sk.col == "hide" else "gold")
        if sk.col == "hide":
            for t in range(0, sk.nth, 6):
                c = (g(0, t) * .2 + g(1, t) * .8); q = cam.proj(np.array([c, g(0, t), g(1, t + 1)])); n = nrm(c - (pose.P["root"] + pose.Rg["root"] @ np.array([0, 1.0, .5]))); vs = np.dot(n * [1, 0, 1], nrm(cam.pos - c))
                if vs > .15 and sc.visible(q[:1], .12)[0]: th = np.linspace(0, 6.28, 14); P = np.c_[.075 * ppu * max(vs, .4) * np.cos(th), .115 * ppu * np.sin(th)] + q[0, :2]; cv.poly(P, C["cream"], z=q[0, 2], bias=.2); cv.line(P, W0 * .55, sm=0, t0=0, t1=0, seed=t); cv.line(np.array([[0, -.07 * ppu], [.01 * ppu, 0], [0, .07 * ppu]]) + q[0, :2], W0 * .5, taper=4, sm=0)
    for i, (m, P) in enumerate(sc.meshes):
        if m.name not in ("fleece", "wrap"): continue
        key = (actor.kind, m.name)
        if key not in FOLDS: rng = np.random.default_rng(9); FOLDS[key] = [(int(t), rng.uniform(0, 6.28)) for t in rng.choice(len(m.T), 90 if m.name == "fleece" else 60, p=_area(m))]
        for t, a in FOLDS[key]:
            A, B, Cc = m.V[m.T[t]]; c = (A + B + Cc) / 3; n = nrm(np.cross(B - A, Cc - A))
            if np.dot(n, cam.pos - c) < 0: continue
            e1 = nrm(Y - n * n[1]); e2 = np.cross(n, e1)
            if m.name == "fleece": th = np.linspace(a, a + 3.9, 8); sline(c + n * .02 + (np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2) * .095, W0 * .5, col=bgr("#5d4436"), t=5, sm=0)
            else: sline(np.array([c, c + e1 * .14 + e2 * .03, c + e1 * .28]) + n * .02, W0 * .5, col=bgr("#4c0d14"), t=6, sm=0, eps=.2)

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
    if facing > -.35: face(actor, cam, cv, W0 * float(np.clip((ppu / 95) ** .35, .72, 1)), ppu, boil, ex, bm, drawn, hN)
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
TICKS = {"luanda": [("torso", 130, 75, .22, "#3a1210"), ("arms", 150, 20, .18, "#3a1210"), ("hands", 40, 60, .12, "#3a1210"), ("legs", 150, 70, .2, "#3a1210"), ("face", 26, 80, .07, "#3a1210"), ("beard", 170, 82, .12, "#5a3a3c"), ("hair", 60, 80, .10, "#4a2f35")],
         "warrior": [("torso", 70, 75, .2, "#3a1210"), ("arms", 130, 20, .18, "#3a1210"), ("hands", 40, 60, .12, "#3a1210"), ("legs", 130, 70, .2, "#3a1210"), ("face", 40, 80, .07, "#3a1210"), ("hair", 120, 80, .10, "#4a2f35")]}
def both(pts, w, part="torso", ax="z", sg=1): return [(ax, sg, pts, w, part), (ax, sg, [(-x, y) for x, y in pts], w, part)]
LINES = {"luanda": both([(.12, 5.0), (.5, 4.72), (1.1, 4.72), (1.65, 5.0), (1.9, 5.35)], .85) + both([(.15, 6.55), (.7, 6.62), (1.3, 6.72)], .6) + both([(.75, 4.3), (.6, 3.9), (.62, 3.3), (.45, 2.7)], .5) + both([(1.75, 4.5), (1.5, 4.35)], .5) + both([(1.72, 4.1), (1.45, 3.98)], .5)
           + [("z", 1, [(0, 5.9), (.02, 5.3), (0, 4.8)], .55, "torso"), ("z", 1, [(0, 4.3), (.03, 3.6), (0, 3.0)], .5, "torso"), ("z", 1, [(-.42, 4.0), (0, 4.06), (.42, 4.0)], .4, "torso"), ("z", 1, [(-.42, 3.45), (0, 3.5), (.42, 3.45)], .4, "torso")]
           + both([(.25, 6.3), (.35, 5.4), (.9, 4.9), (1.5, 5.1)], .6, ax="z", sg=-1) + [("z", -1, [(0, 6.6), (.03, 5), (0, 2.6)], .6, "torso")],
         "warrior": both([(.12, 4.95), (.5, 4.8), (1.1, 4.95)], .6) + both([(.15, 6.75), (.7, 6.8), (1.3, 6.95)], .6) + [("z", -1, [(0, 6.6), (.03, 5), (0, 2.6)], .6, "torso")] + both([(.3, 6.2), (.4, 5.4), (.9, 5.0)], .6, ax="z", sg=-1)}
_cc = {}
def _cast(kind, ax, sg, pts, part):
    k = (kind, ax, sg, pts, part)
    if k not in _cc:
        D = prep(kind); P = catmull(pts, 7) if len(pts) > 2 else np.linspace(pts[0], pts[-1], 6); arm = D["parts"]["armL"] + D["parts"]["armR"]; sel = {"head": D["headtri"], "torso": arm[D["T"]].max(1) < .6}[part]; _cc[k] = D["an"].cast(P, ax, sg, sel)
        if len(_cc) > 4000: _cc.pop(next(iter(_cc)))
    return _cc[k]

EYE = {"luanda": dict(x=.30, y=.385, w=.36, h=.115, iris=.078), "warrior": dict(x=.335, y=.575, w=.40, h=.155, iris=.082)}
EX0 = dict(lid=.25, low=0., look=(0, 0), tilt=.0, brow=0., knit=0., arch=0., open=0., teeth=0., smile=0., wide=1., squint=(0, 0))
def face(actor, cam, cv, W0, ppu, boil, ex, bm, drawn, hN):
    D = actor.D; an, V, hc, kind = D["an"], actor.V, D["hc"], actor.kind; N = vnormals(V, D["T"]); e = dict(EX0); e.update(ex); E = EYE[kind]; hb = hc[:2]
    def fill(pts, col, closed=True, n=6):
        P = catmull(pts, n, closed=True) if closed else np.asarray(pts, float); a = _cast(kind, "z", 1, tuple(map(tuple, np.round(P + hb, 4))), "head") if 0 else an.cast(P + hb, "z", 1, D["headtri"]); p3 = an.at(V, a)
        if np.mean(np.einsum("ij,ij->i", hN(an.at(D["R"], a)), nrm(cam.pos - p3))) < .05: return
        q = cam.proj(p3); cv.poly(q, C[col] if isinstance(col, str) else col, mask=bm, z=q[:, 2].mean(), bias=.6)
    def line(pts, w, t=12, col=INKC, n=7, **kw):
        P = catmull(pts, n) if len(pts) > 2 else np.linspace(pts[0], pts[-1], 6); drawn(an.cast(P + hb, "z", 1, D["headtri"]), W0 * w, col, t, eps=.16, head=True, **kw)
    oy = -.15 * e["open"]                                   # jaw drop moves what sits below the mouth
    for s in (-1, 1):
        lid = e["lid"] + e["squint"][0 if s < 0 else 1]; u = np.linspace(-.5, .5, 25); w, h = E["w"], E["h"] * (1 + .25 * (lid < 0) * -lid)
        top = h * np.interp(u, [-.5, -.3, 0, .28, .5], [0, .72, 1, .74, 0]); bot = -h * np.interp(u, [-.5, -.25, .1, .35, .5], [0, .55, .78, .55, 0]) * (1 - .6 * e["low"])
        cut = h * (1 - 1.75 * max(lid, 0)) + (e["tilt"] * -1 + e["knit"] * .55) * u * w; T = np.maximum(np.minimum(top, cut), bot + .004); X_ = E["x"] * s + u * w * s; y0 = E["y"] + e["tilt"] * .15 * np.abs(u)
        fill(np.r_[np.c_[X_, y0 + T], np.c_[X_, y0 + bot][::-1]], "eye", closed=False)
        ix, iy = E["x"] * s + e["look"][0] * w * .26, E["y"] + e["look"][1] * h * .75 + h * .08; th = np.linspace(0, 2 * np.pi, 26, endpoint=False)
        for r, c in ((E["iris"], "iris"), (E["iris"] * .55, "ink")):
            if lid > .92: break
            px, py = ix + r * np.cos(th), iy + r * 1.02 * np.sin(th); uu = (px / s - E["x"]) / w; lo, hi = np.interp(uu, u, y0 + bot), np.interp(uu, u, y0 + T); fill(np.c_[px, np.clip(py, lo, np.maximum(hi, lo + 1e-3))], c, closed=False)
        if lid < .9: fill(np.c_[ix - .3 * E["iris"] + .017 * np.cos(th), np.minimum(iy + .3 * E["iris"], E["y"] + T[12] - .025) + .017 * np.sin(th)], "white", closed=False)
        line(np.r_[np.c_[X_, y0 + T][::4], [[(E["x"] + .57 * w) * s, y0[-1] - .02]]], 1.35, t=10); line(np.c_[X_, y0 + bot][3:-1:3], .55)
        ty = E["y"] + np.minimum(top, h * 1.0) + .05 + .03 * (1 - lid); line(np.c_[X_, ty][4:22:4], .5)                      # lid fold
        for j in range(2): line([((E["x"] - .34 * w) * s, E["y"] - h * .95 - .045 * j), (E["x"] * s, E["y"] - h * 1.2 - .05 * j), ((E["x"] + .38 * w) * s, E["y"] - h * .85 - .05 * j)], .5 - .1 * j)
        for j, (a, b) in enumerate([(.05, .06), (.01, -.02), (-.05, -.10)]): line([((E["x"] + .62 * w) * s, E["y"] + a), ((E["x"] + .88 * w) * s, E["y"] + b)], .42, t=6)
        # brow
        by = E["y"] + E["h"] + {"luanda": .055, "warrior": .085}[kind] + e["brow"]; k = e["knit"]; th_ = {"luanda": .085, "warrior": .06}[kind]
        c = [(.085 - .02 * k, by - .10 * k), (E["x"] - .08, by + .02 - .03 * k + e["arch"] * .02), (E["x"] + .10, by + .055 + e["arch"] * .06), (E["x"] + .24, by - .01 + e["arch"] * .03)]
        C1 = catmull(c, 6); f = np.linspace(0, 1, len(C1)); thick = th_ * (1 - .72 * f ** 1.6); jag = .012 * np.sin(np.arange(len(C1)) * 2.4)
        fill(np.r_[np.c_[C1[:, 0] * s, C1[:, 1] + thick * .6 + jag], np.c_[C1[:, 0] * s, C1[:, 1] - thick * .4][::-1]], "hair", closed=False)
        for j in range(3, len(C1) - 3, 3): line([(C1[j, 0] * s, C1[j, 1] + thick[j] * .2), ((C1[j, 0] + .035) * s, C1[j, 1] + thick[j] * .6 + .035)], .5, t=4)
        line([(.05 * s, E["y"] + .20 + e["brow"]), (.065 * s, E["y"] + .10), (.035 * s, E["y"] + .02)], .6 + .5 * k)                                        # frown line
    if kind == "luanda":                                      # scar through his right brow
        line([(-.36, E["y"] + .36), (-.325, E["y"] + .17), (-.345, E["y"] + .02)], 1.5, col=C["skin_l"], t=4); line([(-.375, E["y"] + .37), (-.342, E["y"] + .19)], .6); line([(-.33, E["y"] - .16), (-.31, E["y"] - .32)], .9)
    ny, my = {"luanda": (-.17, -.46), "warrior": (-.16, -.53)}[kind]
    for s in (-1, 1):
        line([(.085 * s, ny + .02), (.17 * s, ny - .0), (.215 * s, ny + .055), (.18 * s, ny + .125)], .85); fill([(.05 * s, ny - .015), (.10 * s, ny + .02), (.135 * s, ny - .005), (.09 * s, ny - .03)], "ink")
        fx = .24 + .03 * e["smile"] + .02 * e["open"]; line([(.225 * s, ny + .12), ((fx + .05) * s, ny - .03), ((fx + .11) * s, my + .05), ((fx + .10) * s, my - .06)], .8)
        line([(.56 * s, .22), (.47 * s, .10), (.42 * s, -.06)], .6); line([(.60 * s, .12), (.53 * s, .02)], .45)
        if kind == "warrior": line([(.50 * s, -.22), (.42 * s, -.40), (.40 * s, -.58)], .65); line([(.56 * s, -.28), (.50 * s, -.42)], .45)
    line([(-.055, ny - .02), (0, ny - .045), (.055, ny - .02)], .8); line([(.075, E["y"] - .04), (.095, E["y"] - .22), (.10, ny + .12)], .6)
    fh = E["y"] + E["h"] + .20 + e["brow"]
    for j in range(2 if kind == "luanda" else 3): line([(-.34 + .05 * j, fh + .075 * j), (-.12, fh + .02 + .08 * j + .02 * e["knit"]), (.1, fh + .012 + .08 * j), (.35 - .04 * j, fh + .075 * j)], .55 - .08 * j)
    # mouth
    mw, o, sm = .25 * e["wide"], e["open"], e["smile"] * .06
    if e["teeth"] > 0 or o > .05:
        h1, h2 = .05 + .03 * e["teeth"], .055 + .03 * e["teeth"] + .20 * o; U = [(-mw, my + sm), (-mw * .5, my + h1), (0, my + h1 * .85), (mw * .5, my + h1), (mw, my + sm)]; Lw = [(mw * .62, my - h2 * .85), (0, my - h2), (-mw * .62, my - h2 * .85)]
        fill(U + Lw, "mouth")
        if e["teeth"] > 0:
            tb = my - h2 * .72 if o < .2 else my - .015; TT = [(-mw * .86, my + sm * .8), (-mw * .45, my + h1 * .72), (0, my + h1 * .6), (mw * .45, my + h1 * .72), (mw * .86, my + sm * .8), (mw * .55, tb), (0, tb - .01), (-mw * .55, tb)]; fill(TT, "tooth")
            for j in range(-3, 4): xx = j * mw * .22; line([(xx, my + h1 * .62), (xx * .97, tb)], .42, t=3)
            if o < .2: line([(-mw * .82, my - .004 + sm * .5), (0, my - .02), (mw * .82, my - .004 + sm * .5)], .55, t=4)
        if o > .2: fill([(-mw * .4, my - h2 * .8), (0, my - h2 * .5), (mw * .4, my - h2 * .8), (0, my - h2 * .95)], "tongue")
        line(U, 1.1); line([U[-1]] + Lw + [U[0]], .95); line([(-.09, my - h2 - .045), (0, my - h2 - .06), (.09, my - h2 - .045)], .55)
    else:
        fill([(-mw * .8, my + sm * .8), (-mw * .4, my + .045), (0, my + .03), (mw * .4, my + .045), (mw * .8, my + sm * .8), (mw * .45, my - .055), (0, my - .07), (-mw * .45, my - .055)], "lip")
        line([(-mw, my + sm - .012), (-mw * .5, my + .004), (0, my - .010), (mw * .5, my + .004), (mw, my + sm - .012)], 1.15); line([(-mw * .4, my - .065), (0, my - .08), (mw * .4, my - .065)], .6); line([(-mw * .55, my + .04), (0, my + .028), (mw * .55, my + .04)], .45)
    for s in (-1, 1): line([((mw + .01) * s, my + sm + .03), ((mw + .035) * s, my + sm - .03)], .7, t=5)

SWAY = [0., 0.]                                                # plume lag (sideways, back), set per drawing
def crown(actor, pose, cam, cv, W0, ppu, facing, boil, behind):
    """Plumes, cowries and the mane: drawn flat at 3D anchor points, in front of or behind the head by depth."""
    D = actor.D; hc = D["hc"]; hz = cam.proj(pose.at("head", (0, .6, 0))[None])[0, 2]; L = lambda x, y, z: pose.at("head", (x, y, z)); it = []
    if actor.kind == "luanda":
        rng = np.random.default_rng(3)
        for i, (a, l, dark) in enumerate([(-52, 1.7, 0), (-34, 2.15, 1), (-17, 2.45, 0), (0, 2.65, 0), (17, 2.45, 1), (34, 2.15, 0), (52, 1.7, 1)]):
            r = math.radians(a); base = (math.sin(r) * .50, .98, -.18 - .14 * math.cos(r)); pts = []
            for t in np.linspace(0, 1, 9): bend = t * t; pts.append(L(base[0] + math.sin(r) * l * t * (.55 + .25 * t) + SWAY[0] * bend, base[1] + l * t * math.cos(r * .8) - .16 * bend * l * .4, base[2] - .10 * bend * l + SWAY[1] * bend))
            it.append(("plume", np.array(pts), dark, .30, i))
        for i in range(-5, 6):
            a = i * .30; it.append(("cowrie", np.array([L(math.sin(a) * .735, .885 + .05 * math.cos(a), math.cos(a) * .93 - .0 + .02)]), a, .075, i))
    else:
        rng = np.random.default_rng(8)
        for layer, (r0, l0, zz, n) in enumerate([(.72, .95, -.30, 34), (.70, .66, -.08, 30)]):
            for i in range(n):
                a = math.radians(-138 + 276 * i / (n - 1) + rng.uniform(-3, 3)); l = l0 * rng.uniform(.8, 1.15); b = np.array([math.sin(a) * r0, .52 + math.cos(a) * (r0 + .32), zz - .1]); d = np.array([math.sin(a), math.cos(a) * 1.05, -.12 - .1 * layer]); g = np.array([0, -.16, 0])
                pts = [L(*(b + d * l * t + (g + [SWAY[0], 0, SWAY[1]]) * t * t)) for t in np.linspace(0, 1, 6)]; it.append(("tuft", np.array(pts), layer, .13 * rng.uniform(.8, 1.2), layer * 100 + i))
    out = []
    for kind, p3, a, w, i in it:
        q = cam.proj(p3); zc = q[:, 2].mean(); bh = zc > hz + (.0 if kind != "cowrie" else 9)
        if kind == "plume": bh = facing > -.1 if abs(facing) > .25 else True
        if kind == "cowrie": nn = pose.Rg["head"] @ np.array([math.sin(a), 0, math.cos(a)]); vis = np.dot(nn, nrm(cam.pos - p3[0])); bh = None if vis < .12 else False
        if bh is None or bh != behind: continue
        out.append((zc, kind, q, a, w, i, 0 if kind != "cowrie" else vis))
    for zc, kind, q, a, w, i, vis in sorted(out, key=lambda t: -t[0]):
        zt = None if behind else zc; rng = np.random.default_rng(i + 40)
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
