"""Records what the kit draws instead of painting it: flat shapes and pen lines, small enough to send to a browser."""
import struct, zlib, gzip
import numpy as np, cv2
from inkedkit import draw, ink3d, film
from inkedkit.draw import *

M = (110, 110, 110, 150)                                          # extra drawing round the frame, so the site's camera can move: left, top, right, bottom
Q = 4                                                            # steps to the pixel
NAMES = {}
def name_of(col):
    """Palette name for a colour the kit used, so the site can change it."""
    if not NAMES:
        for k, v in C.items(): NAMES.setdefault(tuple(v), k)
        NAMES[bgr("#4a2412")] = "dress_t"; NAMES[bgr("#2a1230")] = "ink"
    c = tuple(int(v) for v in col); k = NAMES.get(c)
    if k is None: k = NAMES[c] = "#%02x%02x%02x" % c[::-1]
    return k

def crop_box(cam, ms, pad=0, extra=None):
    P = np.concatenate([m.V for m in ms] + ([extra] if extra is not None else [])); q = cam.proj(P); q = q[q[:, 2] > .6]
    if not len(q): return None
    x0, y0 = np.floor(np.maximum(q[:, :2].min(0) - pad, [-M[0], -M[1]])).astype(int); x1, y1 = np.ceil(np.minimum(q[:, :2].max(0) + pad, [W + M[2], H + M[3]])).astype(int)
    return (int(x0), int(y0), int(x1), int(y1)) if x1 - x0 > 4 and y1 - y0 > 4 else None
draw.crop_box = film.crop_box = crop_box

def rdp(P, eps):
    """Fewest points that keep a line within eps."""
    n = len(P)
    if n < 3: return P
    keep = np.zeros(n, bool); keep[0] = keep[-1] = True; st = [(0, n - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; L = np.linalg.norm(d); R = P[a + 1:b] - P[a]
        if L < 1e-6: e = np.linalg.norm(R, axis=1)
        else: u = d / L; e = np.linalg.norm(R - np.outer(R @ u, u), axis=1)
        i = int(np.argmax(e))
        if e[i] > eps: i += a + 1; keep[i] = True; st += [(a, i), (i, b)]
    return P[keep]

def varint(o, v):
    v = (v << 1) ^ (v >> 63)
    while v > 127: o.append(v & 127 | 128); v >>= 7
    o.append(v)

class Rec(ink3d.Canvas):
    def __init__(s, sc): super().__init__(sc); s.shapes = []; s.ox, s.oy = sc.box[0], sc.box[1]
    def add(s, kind, col, paths):
        if paths: s.shapes.append((kind, col, paths))
    def poly(s, p, col, z=None, mask=None, bias=.0):
        P = np.asarray(p, float)[:, :2]; k = s.sc.k; q = np.round(P * k * 16).astype(np.int32); x0, y0 = np.maximum(q.min(0) // 16 - 2, 0); x1 = min(s.sc.w, q[:, 0].max() // 16 + 3); y1 = min(s.sc.h, q[:, 1].max() // 16 + 3)
        if x1 <= x0 or y1 <= y0: return
        full = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(full, [q - np.array([x0, y0]) * 16], 255, cv2.LINE_AA, 4); m = full
        if z is not None: m = np.where(s.sc.zb[y0:y1, x0:x1] < z - bias, 0, m).astype(np.uint8)
        if s.sc.occ is not None: m = np.where(s.sc.occ[y0:y1, x0:x1] < (s.zref if z is None else z - bias), 0, m).astype(np.uint8)
        if mask is not None: m = np.where(mask[y0:y1, x0:x1], m, 0).astype(np.uint8)
        a, b = int(m.sum()), int(full.sum())
        if a < 400: return
        if a > .985 * b: paths = [rdp(np.vstack([P, P[:1]]), .22)[:-1]]
        else: paths = [c + np.array([x0, y0]) / k for c in outline(m > 127, k, 3)]
        s.add("f", name_of(col), paths)
    def line(s, p, w, col=INKC, z=None, rest=None, seed=0, boil=0., taper=22, wob=.8, press=.45, sm=2, t0=1, t1=1, bias=.05, mask=None):
        p = np.asarray(p, float); n0 = len(p)
        if n0 < 2: return
        P = p[:, :2] if rest is None else np.concatenate([p[:, :2], rest], 1); P = smooth(resample(P, 3.0), sm); n = len(P); d = np.gradient(P[:, :2], axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1); nn /= np.hypot(*nn.T)[:, None] + 1e-9; L = (n - 1) * 3.0
        if L < 3: return
        if rest is not None: r = P[:, 2:5]; q1 = r @ [2.3, 3.1, 2.7]; q2 = r @ [6.9, -5.2, 6.1]; q3 = r @ [1.7, 1.1, -1.9]
        else: rg = np.random.default_rng(abs(int(seed))); a = rg.uniform(0, 6.28, 3); ss = np.arange(n) * 3.; q1, q2, q3 = ss / 26 + a[0], ss / 11 + a[1], ss / 45 + a[2]
        P2 = P[:, :2] + nn * (wob * (np.sin(q1 + boil) + .6 * np.sin(q2 + 2.1 * boil)))[:, None]; pr = 1 - press * (.5 + .5 * np.sin(q3 * 1.7) * np.sin(q1 * .8 + 1)); e = np.ones(n); st = np.arange(n) * 3.; tp = min(taper, L * .45)
        if t0: e = np.minimum(e, (st / tp) ** .7)
        if t1: e = np.minimum(e, ((L - st) / tp) ** .7)
        hw = .5 * w * pr * np.clip(e, .1, 1); k = s.sc.k; xi, yi = np.floor(P2[:, 0] * k).astype(int), np.floor(P2[:, 1] * k).astype(int); ok = (xi >= -4) & (yi >= -4) & (xi < s.sc.w + 4) & (yi < s.sc.h + 4); xi, yi = np.clip(xi, 0, s.sc.w - 1), np.clip(yi, 0, s.sc.h - 1)
        if z is not None: ok &= s.sc.zb[yi, xi] >= z - bias
        if s.sc.occ is not None: ok &= s.sc.occ[yi, xi] >= (s.zref if z is None else z - bias)
        if mask is not None:
            v = mask[yi, xi]
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)): v = v | mask[np.clip(yi + dy, 0, s.sc.h - 1), np.clip(xi + dx, 0, s.sc.w - 1)]      # a line along the very edge stays whole
            ok &= v
        i = np.where(ok)[0]
        if len(i) < 2: return
        for g in np.split(i, np.where(np.diff(i) > 2)[0] + 1):
            if len(g) < 2: continue
            r3 = rdp(np.c_[P2[g], hw[g] * 1.6], .42); s.add("s", name_of(col), [np.c_[r3[:, :2], r3[:, 2] / 1.6]])
    def out(s): return None

def outline(m, k, least=8, eps=.6, later=None):
    """Edges of a mask as polygons in frame pixels, holes included. later: pixels that get painted over anyway, so holes full of them are left out."""
    cs, hr = cv2.findContours(np.pad(m.astype(np.uint8), 1), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); o = []
    for ci, c in enumerate(cs):
        if len(c) < 4 or cv2.contourArea(c) < least: continue
        if later is not None and hr[0, ci, 3] >= 0:
            x, y, w_, h_ = cv2.boundingRect(c); f = np.zeros((h_, w_), np.uint8); cv2.fillPoly(f, [c - [x, y]], 1); X0, Y0 = max(x - 1, 0), max(y - 1, 0); a = later[Y0:y - 1 + h_, X0:x - 1 + w_]; f = f[Y0 - y + 1:, X0 - x + 1:][:a.shape[0], :a.shape[1]] > 0; b = m[Y0:y - 1 + h_, X0:x - 1 + w_] > 0
            if (a | b)[f].all(): continue
        c = c[:, 0].astype(float) - 1
        if len(c) > 14: w = np.array([1, 2, 1]) / 4; q = np.vstack([c[-1:], c, c[:1]]); c = np.stack([np.convolve(q[:, i], w, "valid") for i in (0, 1)], 1)
        j = int(np.argmax(((c - c[0]) ** 2).sum(1))); a, b = rdp(c[:j + 1], eps), rdp(np.vstack([c[j:], c[:1]]), eps); c = np.vstack([a[:-1], b[:-1]])
        if len(c) > 2: o.append((c + .5) / k)
    return o

_paint, _shade = draw.paint_scene, draw.shade
FINE = {"eye", "eye_d", "iris", "white", "lip", "lip_d", "lipf", "lipf_d", "mouth", "tooth", "tongue"}
def paint_scene(sc, cv):
    idm = _paint(sc, cv); ids, n = np.unique(idm[idm >= 0], return_counts=True); inv = {v: k for k, v in ID.items()}; ids = ids[np.argsort(-n)]; left = idm >= 0
    for i in ids: m = idm == i; left &= ~m; nm = inv[int(i)]; cv.add("f", nm, outline(m, sc.k, 8, .7 if nm in FINE else 1.2, left))
    return idm
def shade(sc, cv, idm, ms, cam, L, amt=1., soft=None):
    keep = cv.c; cv.c = np.full((sc.h, sc.w, 3), 255, np.uint8); _shade(sc, cv, idm, ms, cam, L, amt, soft); lo = 255 * (1 - .6) + (255 * .40 + bgr("#2a1230")[1] * .25) * .6
    cv.add("d", "ink", outline(cv.c[..., 1] < (255 + lo) / 2, sc.k, 30, .8)); cv.c = keep
draw.Canvas = Rec; draw.paint_scene = paint_scene; draw.shade = shade

def ground_shadow(cam, ms, light):
    """Where her shadow falls, as outlines."""
    k = .5; w, h = int((W + M[0] + M[2]) * k), int((H + M[1] + M[3]) * k); zb = np.full((h, w), 1e9); ib = np.full((h, w), -1, np.int64); L = np.asarray(light, float)
    for m in ms: V = m.V; q = cam.proj(V - L * ((V[:, 1] - GROUND - .02) / L[1])[:, None]); q[:, 0] = (q[:, 0] + M[0]) * k; q[:, 1] = (q[:, 1] + M[1]) * k; raster(q, m.T, .8, zb, ib, 0)
    return [c - np.array([M[0], M[1]]) for c in outline(ib >= 0, k, 20, .8)]

class Clip:
    """Shapes used in a clip, each kept once, and which of them every frame draws, in order."""
    def __init__(s): s.cols = []; s.ix = {}; s.data = []; s.lists = []
    def shape(s, kind, col, paths, off):
        if col not in s.cols: s.cols.append(col)
        o = bytearray(); o.append("fsdc".index(kind)); o.append(s.cols.index(col)); varint(o, len(paths))
        for P in paths:
            q = np.round((P[:, :2] + off) * Q).astype(int); varint(o, len(q)); x = y = w = 0
            hw = np.round(P[:, 2] * 16).astype(int) if kind == "s" else None
            for i, (a, b) in enumerate(q.tolist()):
                varint(o, a - x); varint(o, b - y); x, y = a, b
                if hw is not None: varint(o, int(hw[i]) - w); w = int(hw[i])
        b = bytes(o)
        if b not in s.ix: s.ix[b] = len(s.data); s.data.append(b)
        return s.ix[b]
    def frame(s, cv, cast=None): s.lists.append(([s.shape("c", "ink", cast, 0)] if cast else []) + [s.shape(k, c, p, np.array([cv.ox, cv.oy])) for k, c, p in cv.shapes]); return len(s.lists) - 1
    def pack(s):
        """All shapes one after another, then all lists: numbers are differences, which squeeze well."""
        o = bytearray(); varint(o, len(s.data)); [o.extend(b) for b in s.data]; varint(o, len(s.lists))
        for l in s.lists:
            varint(o, len(l)); p = -1
            for i in l: varint(o, i - p - 1); p = i
        return bytes(o)
