"""3D guide to ink: flat colour regions plus ink contours traced from posed meshes, drawn as uneven pen strokes."""
import math, copy
import numpy as np, cv2
from numba import njit
from . import mh

W, H = 1080, 1920
SS = 2                                  # supersampling

class Cam:
    def __init__(s, pos, look, fov=35, roll=0, shift=(0, 0)):
        s.pos = np.asarray(pos, float); f = mh.nrm(np.asarray(look, float) - s.pos); r = mh.nrm(np.cross(f, [0, 1, 0])); u = np.cross(r, f)
        c, k = math.cos(math.radians(roll)), math.sin(math.radians(roll)); r, u = r * c + u * k, u * c - r * k
        s.R = np.stack([r, u, f]); s.f = (H / 2) / math.tan(math.radians(fov) / 2); s.shift = shift
    def proj(s, P):
        q = (np.asarray(P, float) - s.pos) @ s.R.T; z = np.maximum(q[..., 2], 1e-3)
        return np.stack([W / 2 + s.shift[0] + s.f * q[..., 0] / z, H / 2 + s.shift[1] - s.f * q[..., 1] / z, q[..., 2]], -1)

@njit(cache=True)
def raster(P, T, near, zb, ib, obj):
    h, w = zb.shape
    for t in range(T.shape[0]):
        a, b, c = T[t]
        x0, y0, z0 = P[a]; x1, y1, z1 = P[b]; x2, y2, z2 = P[c]
        if z0 < near or z1 < near or z2 < near: continue
        A = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(A) < 1e-9: continue
        X0 = max(0, int(math.floor(min(x0, x1, x2)))); X1 = min(w - 1, int(math.ceil(max(x0, x1, x2))))
        Y0 = max(0, int(math.floor(min(y0, y1, y2)))); Y1 = min(h - 1, int(math.ceil(max(y0, y1, y2))))
        for y in range(Y0, Y1 + 1):
            for x in range(X0, X1 + 1):
                px, py = x + .5, y + .5
                w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / A
                w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / A
                w2 = 1 - w0 - w1
                if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6: continue
                z = 1 / (w0 / z0 + w1 / z1 + w2 / z2)
                if z < zb[y, x]: zb[y, x] = z; ib[y, x] = obj + t

def tris(Q):
    Q = np.asarray(Q); return np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])

def vnormals(V, T):
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
    for k in range(3): 
        for c in range(3): N[:, c] += np.bincount(T[:, k], n[:, c], len(V))
    return mh.nrm(N)

class Mesh:
    """V (n,3), T (m,3), mat (m,) material ids; closed=False also inks open borders."""
    def __init__(s, V, T, mat, name="", contour=True, border=True, quiet=None, two_sided=False, lw=1.0):
        s.V, s.T, s.mat, s.name, s.contour, s.border, s.quiet, s.two, s.lw = V, np.asarray(T, np.int64), np.asarray(mat), name, contour, border, quiet, two_sided, lw

@njit(cache=True)
def _zero_segments(g, T):
    """Per triangle, where g crosses zero: two (edge a, edge b, t) points."""
    n = 0; E = np.zeros((T.shape[0], 4), np.int64); L = np.zeros((T.shape[0], 2)); F = np.zeros(T.shape[0], np.int64)
    for i in range(T.shape[0]):
        k = 0
        for j in range(3):
            a, b = T[i, j], T[i, (j + 1) % 3]
            if (g[a] > 0) != (g[b] > 0):
                if a > b: a, b = b, a
                if k < 2: E[n, 2 * k] = a; E[n, 2 * k + 1] = b; L[n, k] = g[a] / (g[a] - g[b])
                k += 1
        if k == 2: F[n] = i; n += 1
    return E[:n], L[:n], F[:n]

def chain(segs):
    """segs: list of (keyA, keyB). Returns ordered lists of keys."""
    adj = {}
    for i, (a, b) in enumerate(segs): adj.setdefault(a, []).append((b, i)); adj.setdefault(b, []).append((a, i))
    used = np.zeros(len(segs), bool); out = []
    def walk(s):
        path = [s]; cur = s
        while True:
            for b, i in adj[cur]:
                if not used[i]: used[i] = True; path.append(b); cur = b; break
            else: return path
    for s in [k for k, v in adj.items() if len(v) == 1] + list(adj):
        while any(not used[i] for _, i in adj[s]):
            p = walk(s)
            if len(p) > 1: out.append(p)
    return out

class Scene:
    def __init__(s, cam, scale=SS, box=None):
        """box (x0, y0, x1, y1) in frame px: draw only that part of the frame."""
        x0, y0, x1, y1 = s.box = box or (0, 0, W, H)
        if box: cam = copy.copy(cam); cam.shift = (cam.shift[0] - x0, cam.shift[1] - y0)
        s.cam, s.k = cam, scale; s.fw, s.fh = x1 - x0, y1 - y0; s.w, s.h = int(s.fw * scale), int(s.fh * scale); s.occ = None
        s.zb = np.full((s.h, s.w), 1e9); s.ib = np.full((s.h, s.w), -1, np.int64); s.meshes = []; s.off = [0]; s.lines = []
    def add(s, m, bias=0.0):
        P = s.cam.proj(m.V); P2 = P.copy(); P2[:, :2] *= s.k; P2[:, 2] += bias
        raster(P2, m.T, 0.5, s.zb, s.ib, s.off[-1]); s.meshes.append((m, P)); s.off.append(s.off[-1] + len(m.T))
    def occlude(s, zb, grow):
        """Things in other layers that stand in front of this one."""
        z = cv2.erode(zb.astype(np.float32), np.ones((grow, grow), np.uint8)).astype(np.float64); m = z < s.zb; s.ib[m] = -1; s.zb[m] = z[m]; s.occ = z if s.occ is None else np.minimum(s.occ, z)
    def matbuf(s):
        M = np.concatenate([m.mat for m, _ in s.meshes]); return np.where(s.ib >= 0, M[s.ib], -1)
    def visible(s, p, eps, r=1):
        """Is projected point p (px, py, z) at or in front of the depth buffer nearby?"""
        x = np.round(p[:, 0] * s.k).astype(int); y = np.round(p[:, 1] * s.k).astype(int); ok = (x >= 0) & (x < s.w) & (y >= 0) & (y < s.h) & (p[:, 2] > .5)
        zz = np.zeros(len(p)); d = r * s.k
        for dy in (-d, 0, d):
            for dx in (-d, 0, d):
                zz = np.maximum(zz, s.zb[np.clip(y + dy, 0, s.h - 1), np.clip(x + dx, 0, s.w - 1)])
        return ok & (p[:, 2] <= zz + eps)
    def contours(s, eps=0.12, minlen=14):
        """Returns list of dict(pts px, kind, mesh)."""
        out = []
        for mi, (m, P) in enumerate(s.meshes):
            N = vnormals(m.V, m.T); view = m.V - s.cam.pos; g = np.einsum("ij,ij->i", N, mh.nrm(view))
            sets = []
            if m.contour:
                E, L, F = _zero_segments(g, m.T)
                if len(E):
                    keys = [((a, b), (c, d)) for a, b, c, d in E.tolist()]; tval = {}
                    for (ka, kb), (la, lb) in zip(keys, L): tval[ka] = la; tval[kb] = lb
                    for c in chain(keys):
                        a = np.array(c); t = np.array([tval[k] for k in c])[:, None]
                        sets.append(("contour", m.V[a[:, 0]] * (1 - t) + m.V[a[:, 1]] * t, a[:, 0]))
            e = np.sort(np.concatenate([m.T[:, [0, 1]], m.T[:, [1, 2]], m.T[:, [2, 0]]]), 1); f = np.tile(np.arange(len(m.T)), 3)
            o = np.lexsort((e[:, 1], e[:, 0])); e, f = e[o], f[o]; same = (e[1:] == e[:-1]).all(1)
            inner = np.zeros(len(e), bool); inner[1:] |= same; inner[:-1] |= same
            if m.border:
                for c in chain([tuple(x) for x in e[~inner].tolist()]): sets.append(("border", m.V[c], np.array(c)))
            i = np.where(same)[0]; dm = m.mat[f[i]] != m.mat[f[i + 1]]
            for c in chain([tuple(x) for x in e[i[dm]].tolist()]): sets.append(("mat", m.V[c], np.array(c)))
            for kind, V3, vid in sets:
                p = s.cam.proj(V3); vis = s.visible(p, eps)
                if getattr(m, "strict", 0):                         # only where the piece itself is in the picture (teeth never show through a cheek)
                    xi, yi = np.clip(np.round(p[:, 0] * s.k).astype(int), 1, s.w - 2), np.clip(np.round(p[:, 1] * s.k).astype(int), 1, s.h - 2); near = np.zeros(len(p), bool)
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1): b_ = s.ib[yi + dy, xi + dx]; near |= (b_ >= s.off[mi]) & (b_ < s.off[mi + 1])
                    vis &= near
                if m.quiet is not None and kind == "contour":       # quiet areas keep only their true outline
                    xi, yi = np.clip(np.round(p[:, 0] * s.k).astype(int), 0, s.w - 1), np.clip(np.round(p[:, 1] * s.k).astype(int), 0, s.h - 1); far = np.zeros(len(p)); r = 3 * s.k
                    for dy in (-r, 0, r):
                        for dx in (-r, 0, r): far = np.maximum(far, s.zb[np.clip(yi + dy, 0, s.h - 1), np.clip(xi + dx, 0, s.w - 1)])
                    vis &= ~m.quiet[vid] | (far > p[:, 2] + .55)
                # close one-sample gaps, then split into runs
                v = vis.copy(); v[1:-1] |= vis[:-2] & vis[2:]
                idx = np.where(v)[0]
                if not len(idx): continue
                for run in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1):
                    q = p[run]
                    if len(q) < 2: continue
                    ln = np.hypot(*np.diff(q[:, :2], axis=0).T).sum()
                    if ln >= minlen: out.append(dict(p=q, kind=kind, mesh=m, len=ln))
        return out

# ---------------------------------------------------------------- pen
def resample(p, step):
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]); n = max(3, int(d[-1] / step) + 1)
    t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, p[:, i]) for i in range(p.shape[1])], 1)

def smooth(p, k):
    if k < 1 or len(p) < 5: return p
    w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); q = np.pad(p, ((k, k), (0, 0)), mode="reflect", reflect_type="odd")
    return np.stack([np.convolve(q[:, i], w, "valid") for i in range(p.shape[1])], 1)

def pen(img, p, w, seed=0, color=(12, 9, 14), taper=26, wob=0.7, k=SS, press=0.45, sm=3, t0=1, t1=1):
    """Uneven dip-pen stroke: pressure swell, tapered ends, slight wobble. Draws into a 2x BGR/alpha image."""
    p = smooth(resample(np.asarray(p, float)[:, :2], 3.0), sm); n = len(p)
    if n < 3: return
    rng = np.random.default_rng(seed); d = np.gradient(p, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1); nn /= np.hypot(*nn.T)[:, None] + 1e-9
    s = np.arange(n) * 3.0; L = s[-1]; a, b, c = rng.uniform(0, 6.28, 3)
    p = p + nn * (wob * (np.sin(s / 23 + a) + .6 * np.sin(s / 9.5 + b)))[:, None]
    pr = 1 - press * (.5 + .5 * np.sin(s / 41 + c) * np.sin(s / 17 + a)); tp = min(taper, L * .45)
    e = np.ones(n)
    if t0: e = np.minimum(e, (s / tp) ** .7)
    if t1: e = np.minimum(e, ((L - s) / tp) ** .7)
    hw = .5 * w * pr * np.clip(e, .12, 1)
    poly = np.concatenate([p + nn * hw[:, None], (p - nn * hw[:, None])[::-1]])
    cv2.fillPoly(img, [np.round(poly * k * 16).astype(np.int32)], color, cv2.LINE_AA, 4)

# ---------------------------------------------------------------- surface attributes, anchors, compositing
@njit(cache=True)
def _interp(ib, P, T, A, off, out, ys, xs):
    for i in range(len(ys)):
        t = ib[ys[i], xs[i]] - off; a, b, c = T[t]; px, py = xs[i] + .5, ys[i] + .5
        x0, y0, z0 = P[a]; x1, y1, z1 = P[b]; x2, y2, z2 = P[c]
        D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / D / z0; w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / D / z1
        w2 = (1 - w0 * z0 - w1 * z1) / z2; s = w0 + w1 + w2
        for k in range(A.shape[1]): out[i, k] = (w0 * A[a, k] + w1 * A[b, k] + w2 * A[c, k]) / s

def attr(sc, i, A):
    """Per-pixel attributes of mesh i in scene sc: (ys, xs, values)."""
    m, P = sc.meshes[i]; P2 = P.copy(); P2[:, :2] *= sc.k
    ys, xs = np.where((sc.ib >= sc.off[i]) & (sc.ib < sc.off[i + 1])); out = np.zeros((len(ys), A.shape[1]))
    if len(ys): _interp(sc.ib, P2, m.T, np.ascontiguousarray(A, dtype=np.float64), sc.off[i], out, ys, xs)
    return ys, xs, out

@njit(cache=True)
def _cast_uv(V, T, ids, uv, sign):
    n = len(uv); tri = np.zeros(n, np.int64); bar = np.zeros((n, 3)); bz = np.full(n, -1e18); near = np.full(n, 1e18); nt = np.zeros(n, np.int64)
    for j in range(len(ids)):
        t = ids[j]; a, b, c = T[t]; ax, ay, az = V[a]; bx, by, bz_ = V[b]; cx, cy, cz = V[c]; D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        x0, x1, y0, y1 = min(ax, bx, cx) - 1e-4, max(ax, bx, cx) + 1e-4, min(ay, by, cy) - 1e-4, max(ay, by, cy) + 1e-4; mx, my, mz = (ax + bx + cx) / 3, (ay + by + cy) / 3, (az + bz_ + cz) / 3
        for i in range(n):
            px, py = uv[i]
            if bz[i] < -1e17:
                e = math.hypot(mx - px, my - py) - .05 * sign * mz
                if e < near[i]: near[i] = e; nt[i] = t
            if px < x0 or px > x1 or py < y0 or py > y1 or abs(D) < 1e-12: continue
            w0 = ((bx - px) * (cy - py) - (cx - px) * (by - py)) / D; w1 = ((cx - px) * (ay - py) - (ax - px) * (cy - py)) / D; w2 = 1 - w0 - w1
            if w0 > -1e-4 and w1 > -1e-4 and w2 > -1e-4:
                z = sign * (w0 * az + w1 * bz_ + w2 * cz)
                if z > bz[i]: bz[i] = z; tri[i] = t; bar[i, 0] = w0; bar[i, 1] = w1; bar[i, 2] = w2
    for i in range(n):
        if bz[i] < -1e17: tri[i] = nt[i]; bar[i] = 1 / 3
    return tri, bar

class Anchors:
    """Points pinned to a mesh surface (triangle + weights), so drawing made once on the rest pose follows every pose."""
    def __init__(s, V, T): s.V, s.T = V, T
    def cast(s, uv, axis="z", sign=1, sel=None):
        """uv (n,2) in the plane across `axis` ('z': x,y; 'x': z,y). Hits the surface nearest to a viewer on the `sign` side."""
        ax = {"z": (0, 1, 2), "x": (2, 1, 0), "y": (0, 2, 1)}[axis]; ids = np.arange(len(s.T)) if sel is None else np.where(sel)[0]
        return _cast_uv(s.V[:, ax], s.T, ids, np.asarray(uv, float), float(sign))
    def pin(s, P, sel=None):
        """Nearest surface spot for free 3D points."""
        from scipy.spatial import cKDTree
        ids = np.arange(len(s.T)) if sel is None else np.where(sel)[0]; key = ("kd", None if sel is None else int(ids.sum())); s.__dict__.setdefault("_kd", {})
        if key not in s._kd: s._kd[key] = cKDTree(s.V[s.T[ids]].mean(1))
        tri, bar = [], []
        for p in P: j = ids[s._kd[key].query(p)[1]]; A, B, C = s.V[s.T[j]]; uv = np.linalg.lstsq(np.stack([B - A, C - A], 1), p - A, rcond=None)[0]; tri.append(j); bar.append((1 - uv.sum(), uv[0], uv[1]))
        return np.array(tri), np.array(bar)
    def at(s, V, a):
        t, b = a; return np.einsum("ij,ijk->ik", b, V[s.T[t]])

def catmull(pts, n=8, closed=False):
    P = np.asarray(pts, float)
    Q = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1:i + 3]; t = np.linspace(0, 1, n, endpoint=False)[:, None]
        o.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    if not closed: o.append(Q[-2][None])
    return np.vstack(o)

def bgr(h): return (int(h[5:7], 16), int(h[3:5], 16), int(h[1:3], 16))
INKC = bgr("#100b10")

class Canvas:
    """A character layer: BGR + coverage at supersampled size."""
    def __init__(s, sc): s.sc = sc; s.c = np.zeros((sc.h, sc.w, 3), np.uint8); s.a = np.zeros((sc.h, sc.w), np.uint8); s.zref = 1e8; s.tone = None; s.lut = None
    def poly(s, p, col, z=None, mask=None, bias=.0):
        """Filled polygon in crop px; z: hidden where the depth buffer is nearer; mask: bool image it must stay inside."""
        if s.tone: col = s.tone(col)
        q = np.round(np.asarray(p)[:, :2] * s.sc.k * 16).astype(np.int32); x0, y0 = np.maximum(q.min(0) // 16 - 2, 0); x1 = min(s.sc.w, q[:, 0].max() // 16 + 3); y1 = min(s.sc.h, q[:, 1].max() // 16 + 3)
        if x1 <= x0 or y1 <= y0: return
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [q - np.array([x0, y0]) * 16], 255, cv2.LINE_AA, 4)
        if z is not None: m = np.where(s.sc.zb[y0:y1, x0:x1] < z - bias, 0, m).astype(np.uint8)
        if s.sc.occ is not None: m = np.where(s.sc.occ[y0:y1, x0:x1] < (s.zref if z is None else z - bias), 0, m).astype(np.uint8)
        if mask is not None: m = np.where(mask[y0:y1, x0:x1], m, 0).astype(np.uint8)
        f = m[..., None] / 255.; R = s.c[y0:y1, x0:x1]; R[:] = (R * (1 - f) + np.array(col) * f).astype(np.uint8); s.a[y0:y1, x0:x1] = np.maximum(s.a[y0:y1, x0:x1], m)
    def line(s, p, w, col=INKC, z=None, rest=None, seed=0, boil=0., taper=22, wob=.8, press=.45, sm=2, t0=1, t1=1, bias=.05, mask=None):
        """Pen stroke. Wobble and pressure follow `rest` (surface position) when given, so they stick to the drawing."""
        p = np.asarray(p, float); n0 = len(p)
        if n0 < 2: return
        P = np.concatenate([p[:, :2], np.zeros((n0, 1)) + (0 if rest is None else 0)], 1)[:, :2]
        if rest is not None: P = np.concatenate([P, rest], 1)
        P = smooth(resample(P, 3.0), sm); n = len(P); d = np.gradient(P[:, :2], axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1); nn /= np.hypot(*nn.T)[:, None] + 1e-9
        L = (n - 1) * 3.0
        if L < 3: return
        if rest is not None: r = P[:, 2:5]; q1 = r @ [2.3, 3.1, 2.7]; q2 = r @ [6.9, -5.2, 6.1]; q3 = r @ [1.7, 1.1, -1.9]
        else: rg = np.random.default_rng(abs(int(seed))); a = rg.uniform(0, 6.28, 3); ss = np.arange(n) * 3.; q1, q2, q3 = ss / 26 + a[0], ss / 11 + a[1], ss / 45 + a[2]
        P2 = P[:, :2] + nn * (wob * (np.sin(q1 + boil) + .6 * np.sin(q2 + 2.1 * boil)))[:, None]
        pr = 1 - press * (.5 + .5 * np.sin(q3 * 1.7) * np.sin(q1 * .8 + 1)); e = np.ones(n); st = np.arange(n) * 3.; tp = min(taper, L * .45)
        if t0: e = np.minimum(e, (st / tp) ** .7)
        if t1: e = np.minimum(e, ((L - st) / tp) ** .7)
        hw = .5 * w * pr * np.clip(e, .1, 1); s.poly(np.concatenate([P2 + nn * hw[:, None], (P2 - nn * hw[:, None])[::-1]]), col, z, mask, bias)
    def out(s):
        """Downsampled premultiplied float BGRA at frame size."""
        f = s.a[..., None].astype(np.float32) / 255; im = np.concatenate([s.c.astype(np.float32) * f, f * 255], 2)
        return cv2.resize(im, (s.sc.fw, s.sc.fh), interpolation=cv2.INTER_AREA) / 255

def region_lines(idmap, ids, body_mask, k, minlen=16):
    """Ink along the edge of painted regions, skipping where the region meets the silhouette (already inked)."""
    out = []; inside = cv2.erode(body_mask.astype(np.uint8), np.ones((5, 5), np.uint8))
    for i in ids:
        m = (idmap == i).astype(np.uint8)
        if not m.any(): continue
        m = cv2.medianBlur(m, 5); cs, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for c in cs:
            c = c[:, 0]; ok = inside[c[:, 1], c[:, 0]] > 0
            if ok.all(): runs = [np.r_[np.arange(len(c)), 0]]
            else:
                s0 = np.argmin(ok); o = np.roll(np.arange(len(c)), -s0); v = ok[o]; j = np.where(v)[0]
                if not len(j): continue
                runs = [o[r] for r in np.split(j, np.where(np.diff(j) > 1)[0] + 1)]
            for r in runs:
                q = c[r] / k + .5 / k
                if len(q) > 4 and len(q) / k >= minlen: out.append((i, q.astype(float)))
    return out
