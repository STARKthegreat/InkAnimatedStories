"""Things: the tower and everything on the tables, under the tables and in people's hands."""
import functools, copy, os, glob
from inkedkit import *
from inkedkit.draw import liner
from inkedkit.ink3d import catmull, Mesh, tris
from inkedkit import mh
from PIL import Image, ImageDraw, ImageFont
from cast import *
G = GROUND
def V3(*a): return np.array(a, float)
def rnd(a): return np.abs(np.sin(np.asarray(a) * 127.1 + 3.7) * 43758.5453) % 1

for k, v in dict(iron="#a9763f", iron_l="#c8944f", iron_d="#6f4a35", iron_dd="#4d3436", rust="#a8472a", rust_d="#7c2f22", masonry="#cbb89c", masonry_d="#a08d7c", paper="#f3e7cb", paper_d="#d9c6a0", paper_l="#fbf3de", inkk="#2a2230", inkb="#2b3a72", rule="#b7a489", stamp="#b32a30", seal="#a8202c", seal_d="#741322", seal_l="#cf4348", env="#ecd9b2", env_d="#cfb688",
                 franc="#7f9fc4", franc_d="#41608f", franc_l="#e9dfd2", rose="#d3968f", buck="#7fa37a", buck_d="#3d6146", buck_l="#dfe3c6", wood_t="#8f4b2c", wood_dk="#5d2c20", blot="#2f5d4c", blot_d="#1f4338", coinl="#f3c65a", steel_b="#59637a", steel_bd="#343b50", steel_bl="#8b96ad", sheetw="#e9e6df", sheetd="#bdb9bd", blanket="#6f7a94", blanketd="#4c5570", chalk="#f6f1e6", smoke="#d9d4d6", ember2="#ff9d45", glassy="#ffe3a1").items(): colour(k, v)

def loft(P, rx, ry, col, n=24, up=Y, name="prop", cap=True):
    P = np.asarray(P, float); m = len(P); rx, ry = (np.broadcast_to(np.asarray(r, float), (m,)) for r in (rx, ry)); d = nrm(np.gradient(P, axis=0)); th = np.linspace(0, 2 * math.pi, n, endpoint=False); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, A = [], []
    for i in range(m): u = nrm(up - d[i] * np.dot(up, d[i])); r = np.cross(u, d[i]); V.append(P[i] + np.sin(th)[:, None] * r * rx[i] + np.cos(th)[:, None] * u * ry[i]); A.append(np.c_[th / (2 * math.pi), np.full(n, s[i]), np.full(n, i)])
    T = tris([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]); V, A = np.concatenate(V), np.concatenate(A)
    if cap:
        for i, sg in ((0, 1), (m - 1, -1)): V = np.vstack([V, P[i]]); A = np.vstack([A, [0, s[i], i]]); c = len(V) - 1; T = np.vstack([T, [[c, i * n + (j + 1) % n, i * n + j][::sg] for j in range(n)]])
    q = Mesh(V, T, np.full(len(T), ID[col]), name); q.A = A; return q
F6 = [((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, -1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0))]
def box(c, size, col, R=np.eye(3), name="prop", taper=1., n=1, paint=None, edges=()):
    """A box round c. A = (u, v, face) with u, v in 0..1; faces: right, left, top, bottom, front, back."""
    s = np.asarray(size, float) / 2; V, T, A = [], [], []; g = np.linspace(-1, 1, n + 1)
    for i, (w, u, v) in enumerate(F6):
        w, u, v = map(np.array, (w, u, v)); b = len(V)
        for e in g:
            for a in g: q = (w + u * a + v * e).astype(float); q = q * [taper if q[1] > 0 else 1, 1, taper if q[1] > 0 else 1]; V.append(q * s); A.append(((a + 1) / 2, (e + 1) / 2, i))
        T += [t for r in range(n) for q in range(n) for t in ((b + r * (n + 1) + q, b + r * (n + 1) + q + 1, b + (r + 1) * (n + 1) + q + 1), (b + r * (n + 1) + q, b + (r + 1) * (n + 1) + q + 1, b + (r + 1) * (n + 1) + q))]
    m = Mesh(np.array(V) @ np.asarray(R).T + c, np.array(T), np.full(len(T), ID[col]), name); m.A = np.array(A, float)
    if paint: m.paint = paint; m.edges = [ID[e] for e in edges]
    return m
def join(ms, name="prop"):
    V, T, M, o = [], [], [], 0
    for m in ms: V.append(m.V); T.append(m.T + o); M.append(m.mat); o += len(m.V)
    return Mesh(np.concatenate(V), np.concatenate(T), np.concatenate(M), name)
def moved(m, R=np.eye(3), at=(0, 0, 0), k=1.): q = copy.copy(m); q.V = (m.V @ np.asarray(R).T) * k + np.asarray(at, float); return q
def placed(ms, R=np.eye(3), at=(0, 0, 0), k=1.): return [moved(m, R, at, k) for m in ms]
def frame_of(n, up): n = nrm(np.asarray(n, float)); u = nrm(np.asarray(up, float) - n * np.dot(up, n)); return np.stack([np.cross(u, n), u, n], 1)
FLAT = rot(X, -90)                                               # lays something made facing us (+z) down on a table, its top away from us

# ---------------------------------------------------------------- the tower, by its own measurements, in metres
HW = ([0, 20, 40, 57.6, 80, 100, 115.7, 140, 170, 200, 235, 276, 300], [62.4, 51., 41.5, 34.2, 26.6, 21.4, 18.2, 13.8, 10.4, 8.0, 6.2, 5.0, 3.])      # half the width at each height
PW = ([0, 57.6, 115.7, 150, 185, 400], [25., 16.2, 10.6, 9.6, 9.2, 9.2])                                                              # width of one leg
def hw(h): return float(np.interp(h, *HW))
def leg(h): return min(float(np.interp(h, *PW)), hw(h))
def beams(P, w, col, d=None):
    """Many straight square bars as one mesh. P: (n, 2, 3); w: thickness for each. No ink of their own: they are too fine."""
    P = np.asarray(P, float); n = len(P); w = np.broadcast_to(np.asarray(w, float), (n,)); d = nrm(P[:, 1] - P[:, 0]); ref = np.where(np.abs(d[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); a = nrm(np.cross(d, ref)) * w[:, None] / 2; b = nrm(np.cross(a, d)) * w[:, None] / 2
    V = np.stack([P[:, e] + sa * a + sb * b for e in (0, 1) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3); q = np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]); Q = (np.arange(n)[:, None, None] * 8 + q[None]).reshape(-1, 4); T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); m = Mesh(V, T, np.full(len(T), ID[col]), "lattice", contour=False); m.border = False; return m
@functools.lru_cache(None)
def tower_parts(detail=2):
    """The tower of 1925: yellow-brown, four lattice legs, the great arches, the arcaded gallery round the first floor, and the wireless mast on top."""
    o = {}; L1 = [0, 11, 22, 33.5, 45, 54.]; L2 = [62, 73, 84, 94.5, 104.5, 113.]; L3 = [119, 128.5, 138, 147.5, 157, 166.5, 176, 185.5, 195, 204.5, 214, 223, 232, 241, 250, 259, 268, 274]; main, diag, thin = [], [], []; mw, dw, tw = [], [], []
    def corner(h, sx, sz, i, j): w, p = hw(h), leg(h); return np.array([sx * (w - i * p), h, sz * (w - j * p)])
    for sx in (-1, 1):
        for sz in (-1, 1):
            for L, k in ((L1, 1.), (L2, .70), (L3, .42)):
                for a, b in zip(L, L[1:]):
                    for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)): (i and j and a >= 180) or (main.append((corner(a, sx, sz, i, j), corner(b, sx, sz, i, j))), mw.append(2.3 * k if i + j < 2 else 1.6 * k))
                    faces = (((0, 0), (1, 0)), ((0, 0), (0, 1))) + ((((1, 1), (1, 0)), ((1, 1), (0, 1))) if a < 180 else ())
                    for c, d in faces:
                        A, B, C_, D = corner(a, sx, sz, *c), corner(a, sx, sz, *d), corner(b, sx, sz, *c), corner(b, sx, sz, *d); far = c == (1, 1)
                        for p, q in ((A, D), (B, C_)): diag.append((p, q)); dw.append((1.05 if not far else .8) * k)
                        thin.append((A, B)); tw.append(1.0 * k)
                        if detail > 1 and not far and L is not L3:                 # each panel has a lighter lattice between the big crosses
                            n = 4 if L is not L3 else 2
                            for u in np.linspace(0, 1, n + 1)[:-1]:
                                e = u + 1 / n; P = lambda s, r: (A + (B - A) * s) * (1 - r) + (C_ + (D - C_) * s) * r; thin += [(P(0, u), P(1, e)), (P(1, u), P(0, e))]; tw += [.36 * k, .36 * k]
    # the four great arches, a curved lattice band under the first floor
    arch, aw, web, ww = [], [], [], []
    for R in [rot(Y, 90 * i) for i in range(4)]:
        th = np.linspace(math.radians(8), math.radians(172), 27); zf = lambda h: hw(h) + .3; Ai = [np.array([37. * math.cos(t), 2. + 37. * math.sin(t), 0]) for t in th]; Ao = [np.array([41.5 * math.cos(t), 2. + 43.5 * math.sin(t), 0]) for t in th]
        for q in Ai + Ao: q[2] = zf(q[1])
        Ai, Ao = ([R @ q for q in S] for S in (Ai, Ao))
        for S, w in ((Ai, 1.7), (Ao, 1.4)): arch += list(zip(S, S[1:])); aw += [w] * 26
        for i in range(26): web += [(Ai[i], Ao[i + 1]), (Ao[i], Ai[i + 1]), (Ai[i], Ao[i])]; ww += [.55, .55, .7]
        for x in np.linspace(-33, 33, 15): y = 2 + 43.5 * math.sqrt(max(0, 1 - (x / 41.5) ** 2)); y < 50 and (web.append((R @ np.array([x, y, zf(y)]), R @ np.array([x, 52.5, zf(52.5)]))), ww.append(.6))
    o["main"], o["diag"], o["thin"], o["arch"], o["web"] = beams(main, mw, "iron"), beams(diag, dw, "iron"), beams(thin, tw, "iron"), beams(arch, aw, "iron_l"), beams(web, ww, "iron")
    for nm, m in list(o.items()):                                # what faces the middle of the tower is in its own shade
        nb = len(m.V) // 8; c = np.tile(np.repeat(m.V.reshape(nb, 8, 3).mean(1), 4, 0), (2, 1)); r = np.maximum(np.abs(c[:, 0]), np.abs(c[:, 2])) / np.array([hw(h) for h in np.clip(c[:, 1], 0, 300)]); base = ID["iron_l"] if nm in ("arch",) else ID["iron"]; m.mat = np.where(r > .985, base, np.where(r > .72, ID["iron_d"], ID["iron_dd"])); m.side = np.where(np.abs(c[:, 0]) > np.abs(c[:, 2]), 0, 1)
    def gallery(a):                                               # the open arcade of the first floor: arches with gilded fans
        u, v = a[:, 0], a[:, 1]; id = np.full(len(a), ID["iron_l"]); side = a[:, 2] != 2; x = ((u * 22) % 1 - .5) * 2; low = v < .42; id[side & low] = ID["iron"]; id[side & low & (np.abs(v - .20) < .05)] = ID["coinl"]; op = side & (v > .42) & (v < .52 + .40 * np.sqrt(np.clip(1 - (x / .82) ** 2, 0, 1))) & (np.abs(x) < .82); id[op] = ID["iron_dd"]; fan = op & (v > .74); an = np.arctan2(v[fan] - .60, x[fan]); id[np.where(fan)[0][np.abs((an / math.pi * 9) % 1 - .5) < .22]] = ID["coinl"]; return id
    o["g1"] = box((0, 58.2, 0), (73, 11.5, 73), "iron_l", n=10, paint=gallery, edges=["iron_dd"]); o["g1b"] = box((0, 64.6, 0), (76, 1.4, 76), "iron_l", n=10)
    def deck(a): v = a[:, 1]; id = np.full(len(a), ID["iron_l"]); s = a[:, 2] != 2; id[s & (v > .45) & (np.abs((a[:, 0] * 26) % 1 - .5) < .34)] = ID["iron_dd"]; id[s & (v > .90)] = ID["iron_l"]; return id
    o["g2"] = box((0, 116.4, 0), (42, 6., 42), "iron_l", n=8, paint=deck, edges=["iron_dd"]); o["g2b"] = box((0, 120.5, 0), (32, 3.6, 32), "iron", n=8, paint=deck)
    o["g3"] = box((0, 277.2, 0), (17.5, 4.2, 17.5), "iron_l", n=5, paint=deck, edges=["iron_dd"]); o["cab"] = box((0, 282.4, 0), (11, 6.4, 11), "iron", n=4, taper=.86); o["dome"] = lathe([(4.6, 285.5), (4.4, 288), (3.2, 291), (1.5, 293.5), (1.5, 296.5), (1.9, 297), (.6, 299), (.45, 306), (.05, 318)], "iron_l", n=16)
    ft = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            for i in (0, 1):
                for j in (0, 1): c = corner(0, sx, sz, i, j); ft.append(box(c + [sx * 1., -.6, sz * 1.], (9.5, 5.6, 9.5), "masonry", n=3, taper=.72))
    o["feet"] = join(ft); return o
class Tower:
    """at: (x, z) of its middle on the ground; k: units to a metre (10 would be life size beside a person); lit: which side the sun is on."""
    def __init__(s, at=(0, -420), k=1., yaw=18., base=0., detail=2, tilt=np.eye(3), lit=-1, parts=None): s.at = np.array([at[0], G + base, at[1]], float); s.k = k; s.R = np.asarray(tilt) @ rot(Y, yaw); s.d = detail; s.yaw, s.lit, s.parts = yaw, lit, parts
    def w(s, p): return s.at + (np.asarray(p, float) @ s.R.T) * s.k
    def meshes(s):
        o = []
        for nm, m in tower_parts(s.d).items():
            if s.parts and nm not in s.parts: continue
            q = copy.copy(m); q.V = s.w(m.V)
            if hasattr(m, "side") and nm != "web": q.mat = np.where((m.side == 0) & (m.mat == ID["iron"]), ID["iron_d"], np.where((m.side == 1) & (m.mat == ID["iron"]), ID["iron_l"], m.mat))
            o.append(q)
        return o
    def marks(s, cv, cam, W0, ppu):
        """Ink on the long lines only: the edges of the legs, the arches and the floors."""
        c = s.w((0, 150, 0)); z = float(np.dot(c - cam.pos, cam.R[2])); px = cam.f * s.k / max(z, 1.); lw = float(np.clip(px * .62, 1.1, 5.0)); f = liner(cv, cam); e = 1.6 * s.k
        for sx in (-1, 1):
            for sz in (-1, 1):
                for i, j in ((0, 0), (1, 0), (0, 1)):
                    for a, b in ((0, 53), (62, 114), (119, 274)):
                        if (i or j) and a > 100: b = 176
                        P = [];
                        for h in np.linspace(a, b, 22): w, p = hw(h) + 1.0 * (1.2 - h / 280) * (0 if i or j else 1), leg(h); P.append(s.w((sx * (w - i * p), h, sz * (w - j * p))))
                        f(P, lw * (1.15 if not (i or j) else .75), eps=e, t=10, mask=False, seed=i + 2 * j)
    def obj(s, **k): return Obj(s.meshes(), at=s.w((0, 120, 0)), marks=s.marks, extra=s.w([(0, 330, 0), (0, 0, 0)]), **dict(dict(shadow=False, shade=.0, lw=1.), **k))

# ---------------------------------------------------------------- lettering and paper
def _font(*names):
    for n in names:
        for d in ("/usr/share/fonts", os.path.expanduser("~/.fonts"), "/Library/Fonts"):
            q = glob.glob(f"{d}/**/{n}", recursive=True)
            if q: return q[0]
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "fredoka700.woff")
SERIF, SERIFB, ITAL, SLAB = _font("FreeSerif.ttf", "Caladea-Regular.ttf"), _font("FreeSerifBold.ttf", "Caladea-Bold.ttf"), _font("FreeSerifBoldItalic.ttf", "Caladea-BoldItalic.ttf"), _font("DejaVuSerif-Bold.ttf", "Caladea-Bold.ttf")
class Leaf:
    """A sheet of paper to draw on, in palette colours. Sizes in dots."""
    def __init__(s, w, h, col="paper"): s.w, s.h = w, h; s.im = Image.new("I", (w, h), int(ID[col])); s.d = ImageDraw.Draw(s.im)
    def _mask(s, f): m = Image.new("L", (s.w, s.h), 0); f(ImageDraw.Draw(m)); a = np.array(s.im); return m, a
    def text(s, xy, t, size, col="inkk", font=SERIFB, anchor="mm", sp=0):
        f = ImageFont.truetype(font, size); m = Image.new("L", (s.w, s.h), 0); d = ImageDraw.Draw(m)
        if sp:
            W_ = sum(f.getlength(c) + sp for c in t) - sp; x = xy[0] - (W_ / 2 if anchor[0] == "m" else 0)
            for c in t: d.text((x, xy[1]), c, font=f, fill=255, anchor="l" + anchor[1]); x += f.getlength(c) + sp
        else: d.text(xy, t, font=f, fill=255, anchor=anchor)
        s.paste(m, col); return s
    def paste(s, m, col): s.im.paste(int(ID[col]), (0, 0, s.w, s.h), m.point(lambda v: 255 if v > 110 else 0).convert("1")); s.d = ImageDraw.Draw(s.im)
    def line(s, P, col="inkk", w=3): s.d.line([tuple(map(float, p)) for p in P], fill=int(ID[col]), width=int(w), joint="curve"); return s
    def rect(s, b, col=None, line=None, w=3): s.d.rectangle(b, fill=None if col is None else int(ID[col]), outline=None if line is None else int(ID[line]), width=int(w)); return s
    def oval(s, b, col=None, line=None, w=3): s.d.ellipse(b, fill=None if col is None else int(ID[col]), outline=None if line is None else int(ID[line]), width=int(w)); return s
    def poly(s, P, col): s.d.polygon([tuple(map(float, p)) for p in P], fill=int(ID[col])); return s
    def column(s, x0, x1, y0, y1, step=16, col="rule", w=5, seed=0):
        """Lines of small print."""
        r = np.random.default_rng(seed); y = y0
        while y < y1:
            x = x0 + (12 if r.random() < .12 else 0); e = x1 if r.random() > .16 else x0 + (x1 - x0) * r.uniform(.3, .8)
            while x < e: q = min(e, x + r.uniform(14, 52)); s.d.line([(x, y), (q, y)], fill=int(ID[col]), width=w); x = q + 8
            y += step
        return s
    def done(s): return np.array(s.im).astype(np.int64)
def sheet(tex, c, R=np.eye(3), w=8., h=None, curl=0., bend=0., back="paper_d", n=16, wave=0., name="sheet", lift=None):
    """A sheet of paper facing R's third axis. curl lifts its foot, bend bows it across. tex: ids from Leaf.done()."""
    th, tw = tex.shape; h = h or w * th / tw; u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); x, y = (u - .5) * w, (.5 - v) * h; z = curl * np.clip((v - .55) / .45, 0, 1) ** 2 + bend * (np.abs(u - .5) * 2) ** 2 + wave * np.sin(v * 5 + u * 2)
    if lift is not None: z = z + lift(u, v)
    V = np.stack([x, y, z], -1).reshape(-1, 3) @ np.asarray(R).T + c; m1 = n + 1; Q = [[i * m1 + j, (i + 1) * m1 + j, (i + 1) * m1 + j + 1, i * m1 + j + 1] for i in range(n) for j in range(n)]; T = tris(Q); N = np.asarray(R)[:, 2]; t = .012 * w / 8
    f = Mesh(V, T, np.full(len(T), ID["paper"]), name); f.A = np.c_[u.ravel(), v.ravel()]; f.paint = lambda a: tex[np.clip((a[:, 1] * th).astype(int), 0, th - 1), np.clip((a[:, 0] * tw).astype(int), 0, tw - 1)]; f.edges = []; b = Mesh(V - N * t, T[:, ::-1], np.full(len(T), ID[back]), name, contour=False); return [f, b]
def slab(tex, c, R=np.eye(3), w=6., h=None, d=.5, side="paper_d", lines=True):
    """Something flat and thick with a picture on its front: a card, a stack, a book."""
    th, tw = tex.shape; h = h or w * th / tw
    def pt(a): id = np.full(len(a), ID[side]); f = np.round(a[:, 2]) == 4; id[f] = tex[np.clip(((1 - a[f, 1]) * th).astype(int), 0, th - 1), np.clip((a[f, 0] * tw).astype(int), 0, tw - 1)]; return id
    return box(np.asarray(c, float) + np.asarray(R)[:, 2] * 0, (w, h, d), side, R, paint=pt)

# ---------------------------------------------------------------- handwriting: strokes a pen can follow
GLYPH = dict(A=[(0, .0), (.30, .5), (.55, 1.05), (.62, .5), (.70, .02), (None, 0), (.20, .42), (.70, .45)], a=[(.42, .42), (.22, .46), (.06, .24), (.14, .02), (.34, .10), (.43, .42), (.42, .10), (.55, .02), (.68, .14)], p=[(0, .10), (.14, .44), (.12, .0), (.08, -.44), (None, 0), (.12, .30), (.32, .46), (.44, .24), (.30, .02), (.14, .08), (None, 0), (.36, .03), (.60, .12)], r=[(0, .10), (.16, .46), (.22, .40), (.36, .42), (.34, .10), (.44, .02), (.56, .14)], e=[(0, .14), (.24, .24), (.30, .42), (.16, .46), (.08, .20), (.20, .01), (.44, .14)], n=[(0, .12), (.10, .44), (.12, .02), (.20, .32), (.36, .45), (.40, .12), (.48, .02), (.62, .14)],
             t=[(0, .12), (.18, .60), (.20, .82), (.16, .16), (.28, .01), (.44, .14), (None, 0), (.02, .56), (.36, .58)], i=[(0, .12), (.12, .44), (.12, .10), (.22, .01), (.36, .14), (None, 0), (.13, .64), (.15, .66)], c=[(.36, .38), (.22, .46), (.06, .24), (.16, .01), (.44, .14)], s=[(0, .10), (.22, .48), (.26, .20), (.14, .0), (.04, .08), (None, 0), (.20, .02), (.44, .14)], l=[(0, .12), (.26, .70), (.24, .98), (.12, .80), (.12, .14), (.24, .01), (.38, .14)], m=[(0, .12), (.08, .44), (.10, .02), (.18, .32), (.30, .44), (.32, .02), (.40, .32), (.54, .44), (.56, .10), (.66, .01), (.78, .14)])
ADV = dict(A=.80, a=.66, p=.60, r=.54, e=.42, n=.60, t=.42, i=.36, c=.42, s=.44, l=.38, m=.76); ADV[" "] = .42
def written(text, size=1.):
    """Joined-up writing as strokes (list of point lists), starting at the origin, letters about .46 high."""
    o, x = [], 0.
    for ch in text:
        if ch in GLYPH:
            cur = []
            for a, b in GLYPH[ch]:
                if a is None: o.append(cur); cur = []
                else: cur.append((x + a + .22 * b, b))
            o.append(cur)
        x += ADV.get(ch, .5)
    return [catmull(np.array(s), 6) * size if len(s) > 2 else np.array(s) * size for s in o if len(s) > 1], x * size
def scrawl(size=1.):
    """A proud, illegible signature."""
    P = np.array([(0, .15), (.35, 1.0), (.62, 1.15), (.52, .5), (.18, -.05), (.40, -.12), (.95, .55), (1.0, .15), (1.25, .5), (1.30, .1), (1.55, .52), (1.62, .12), (1.9, .55), (1.85, .1), (2.2, .42), (2.6, .30), (3.5, .62), (3.1, .02), (1.6, -.28), (.3, -.22)]); return [catmull(P * [1.25, 1.], 8) * size]
def along(strokes, u):
    """The first u (0..1) of some strokes, and where the pen is."""
    L = [np.r_[0, np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))] for s in strokes]; tot = sum(l[-1] for l in L); d = u * tot; o = []; p = strokes[0][0]
    for s, l in zip(strokes, L):
        if d <= 0: break
        if d >= l[-1]: o.append(s); p = s[-1]
        else: q = np.array([np.interp(d, l, s[:, i]) for i in (0, 1)]); o.append(np.vstack([s[l < d], q])); p = q
        d -= l[-1]
    return [s for s in o if len(s) > 1], p
def nib_ink(strokes, o, R, lift=.03, w=.055, col="inkb"):
    """Handwriting from a broad nib: overlapping dabs along each stroke, thick going down and thin going up, so doubled-back letters stay solid."""
    R = np.asarray(R)
    def f(cv, cam, W0, ppu):
        for s in strokes:
            q = cam.proj(o + s[:, :1] * R[:, 0] + s[:, 1:2] * R[:, 1] + R[:, 2] * lift); z = q[:, 2].mean() - .4; k = cam.f / q[:, 2].mean(); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; m = max(2, int(l[-1] / 2.0)); d = np.linspace(0, l[-1], m); p = np.stack([np.interp(d, l, q[:, i]) for i in (0, 1)], 1); g = np.gradient(p, axis=0); down = np.convolve(np.pad(np.clip(g[:, 1] / (np.hypot(*g.T) + 1e-6), 0, 1), 4, "edge"), np.ones(9) / 9, "valid"); r = .5 * w * k * (.62 + .55 * down); c = np.linspace(0, 2 * np.pi, 14, endpoint=False); c = np.stack([np.cos(c), np.sin(c)], 1)
            for a, b in zip(p, r): cv.poly(a + c * b, C[col], z=z)
    return f
def ink_on(strokes, o, R, lift=.03, w=.07, col="inkb"):
    """Those strokes as wet ink on a sheet: returns a marks function. o: where the origin lies; R: the sheet's axes."""
    R = np.asarray(R)
    def f(cv, cam, W0, ppu):
        for s in strokes:
            if len(s) > 1: q = cam.proj(o + s[:, :1] * R[:, 0] + s[:, 1:2] * R[:, 1] + R[:, 2] * lift); cv.line(q, w * cam.f / q[:, 2].mean(), C[col], sm=0, z=q[:, 2].mean() - .4, taper=3, wob=.2)
    return f

# ---------------------------------------------------------------- pens, papers, money
def pen_mesh(nib, d, k=1., roll=None):
    """A fountain pen touching nib and leaning back along d."""
    d = nrm(np.asarray(d, float)); a = nrm(np.cross(d, X if abs(d[0]) < .8 else Z)); R = np.stack([a, d, np.cross(a, d)], 1); P = lambda prof, col: lathe([(r * k, h * k) for r, h in prof], col, nib, n=18, R=R); return [P([(.015, 0), (.07, .25), (.16, .62), (.13, .80)], "brass"), P([(.17, .72), (.20, .80), (.24, 1.5), (.25, 1.6)], "ink_b"), P([(.27, 1.6), (.27, 1.78)], "brass"), P([(.255, 1.78), (.29, 2.6), (.30, 4.6), (.28, 5.6), (.18, 6.1), (.02, 6.2)], "ink_b"), P([(.31, 4.4), (.31, 4.55)], "brass")]
@functools.lru_cache(None)
def note_tex(kind="franc"):
    """A made-up banknote: a face in an oval, a frame and scrolls. Not a copy of any real one."""
    a, d, l, x = dict(franc=("franc", "franc_d", "franc_l", "rose"), buck=("buck", "buck_d", "buck_l", "buck_d"))[kind]; f = Leaf(560, 320 if kind == "franc" else 240, l); H_ = f.h; f.rect((10, 10, 550, H_ - 10), a, d, 5).rect((38, 34, 522, H_ - 34), l, d, 4)
    for q in ((86, H_ / 2), (474, H_ / 2)): f.oval((q[0] - 46, q[1] - 62, q[0] + 46, q[1] + 62), x if kind == "franc" else a, d, 5); f.oval((q[0] - 20, q[1] - 32, q[0] + 20, q[1] + 6), l, d, 3); f.oval((q[0] - 30, q[1] + 8, q[0] + 30, q[1] + 50), l, d, 3)
    f.text((280, H_ / 2 - 26), "1000" if kind == "franc" else "100", 104 if kind == "franc" else 90, d, SERIFB); f.text((280, H_ / 2 + 48), "FRANCS" if kind == "franc" else "DOLLARS", 40, d, SERIFB, sp=4)
    for y in (52, H_ - 52): f.line([(150, y), (410, y)], a, 5)
    return f.done()
def bundle(c, R=np.eye(3), k=1., kind="franc", band=True, d=.62, n=0):
    """A banded stack of notes lying in R's plane, its picture along R's third axis."""
    R = np.asarray(R); w, h = 4.2 * k, (2.4 if kind == "franc" else 1.8) * k; tex = note_tex(kind); side = "franc_l" if kind == "franc" else "buck_l"; dk = "franc_d" if kind == "franc" else "buck_d"
    def pt(a, th=tex.shape[0], tw=tex.shape[1]): id = np.full(len(a), ID[side]); f = np.round(a[:, 2]) == 4; id[~f & (np.abs((np.where(np.isin(np.round(a[:, 2]), (0, 1)), a[:, 0], a[:, 1]) * 7) % 1 - .5) < .14)] = ID[dk]; id[f] = tex[np.clip(((1 - a[f, 1]) * th).astype(int), 0, th - 1), np.clip((a[f, 0] * tw).astype(int), 0, tw - 1)]; return id
    o = [box(np.asarray(c, float), (w, h, d * k), side, R, n=3, paint=pt)]
    if band: o.append(box(np.asarray(c, float), (.80 * k, h * 1.03, d * k * 1.08), "paper_l", R, n=3))
    return o
def loose(c, R, k=1., kind="franc", curl=.35, seed=0): return sheet(note_tex(kind), c, R, 4.2 * k, curl=curl * k, wave=.06 * k, back="franc_l" if kind == "franc" else "buck_l", n=8)
def envelope(c, R=np.eye(3), w=7.2, h=4.6, front=False, open_=0., text=None, wax=True):
    """An envelope; the flap side faces R's third axis unless front."""
    @functools.lru_cache(None)
    def tex_(f_): return _env(f_, text)
    R = np.asarray(R); o = [slab(_env(front, text), c, R, w, h, .16, "env_d")]
    if wax and not front: o += seal(np.asarray(c, float) + R @ V3(0, -.15 * h, .10), R, .62)
    return o
@functools.lru_cache(None)
def _env(front, text=None):
    f = Leaf(720, 460, "env")
    if front:
        f.rect((560, 40, 676, 186), "stamp", "paper_l", 8).oval((588, 66, 648, 140), "paper_l"); f.oval((470, 60, 610, 200), None, "inkk", 5); [f.line([(400 - 20 * i, 90 + 28 * i), (500, 84 + 28 * i)], "inkk", 4) for i in range(4)]
        for i, t in enumerate((text or "Monsieur\nle Ferrailleur\nParis").split("\n")): f.text((330, 230 + i * 68), t, 62, "inkb", ITAL)
    else:
        f.poly([(0, 0), (720, 0), (360, 270)], "paper_l"); f.line([(0, 0), (360, 270), (720, 0)], "inkk", 5); f.line([(0, 460), (300, 226)], "env_d", 5); f.line([(720, 460), (420, 226)], "env_d", 5)
    return f.done()
def seal(c, R=np.eye(3), r=.7, tower_=False):
    """Red wax with a stamped star. Its face looks along R's third axis."""
    R = np.asarray(R); Rl = R @ rot(X, 90); n = 40; m = lathe([(r * 1.0, 0), (r * 1.06, .10 * r), (r * .98, .22 * r), (r * .74, .24 * r), (r * .70, .16 * r), (0, .16 * r)], "seal", c, n=n, R=Rl); th = np.arctan2(m.A[:, 0], m.A[:, 1]); rr = np.repeat([1, 1, .9, .1, 0, 0], n); m.V = m.V + ((np.sin(th * 5 + .7) * .055 + np.sin(th * 3) * .05) * r * rr)[:, None] * (np.sin(th)[:, None] * Rl[:, 0] + np.cos(th)[:, None] * Rl[:, 2])
    P = [np.zeros(3)] + [np.array([math.sin(i * math.pi / 5), math.cos(i * math.pi / 5), 0]) * (.56 if i % 2 == 0 else .24) * r for i in range(10)]; st = Mesh(np.array([c + R @ (p + [0, 0, .20 * r]) for p in P]), np.array([[0, 1 + (i + 1) % 10, 1 + i] for i in range(10)]), np.full(10, ID["seal_l"]), "ring"); return [m, st]
def sealer(c, R=np.eye(3), k=1.):
    """The brass hand stamp: a die, a neck and a turned wooden handle. c: middle of the die's face; it stands along R's third axis."""
    Rl = np.asarray(R) @ rot(X, 90); return [lathe([(0, 0), (.62 * k, 0), (.66 * k, .10 * k), (.66 * k, .55 * k), (.44 * k, .75 * k), (.24 * k, .95 * k), (.24 * k, 1.35 * k)], "brass", c, n=32, R=Rl), lathe([(.26 * k, 1.3 * k), (.34 * k, 1.4 * k), (.30 * k, 1.8 * k), (.46 * k, 2.6 * k), (.52 * k, 3.2 * k), (.40 * k, 3.8 * k), (.10 * k, 4.05 * k), (0, 4.06 * k)], "wood_dk", c, n=28, R=Rl)]
@functools.lru_cache(None)
def cheque_tex():
    f = Leaf(1200, 560, "paper_l"); f.rect((16, 16, 1184, 544), None, "teal", 6).rect((30, 30, 1170, 530), None, "teal_l", 3); f.text((70, 86), "BANQUE DE PARIS", 58, "teal", SERIFB, "lm"); f.text((1130, 86), "B.P.F.  1925", 48, "teal", SERIFB, "rm"); f.text((70, 180), "Payez contre ce chèque", 46, "inkk", ITAL, "lm"); f.line([(520, 200), (1130, 200)], "teal_l", 4); f.text((70, 262), "la somme de", 46, "inkk", ITAL, "lm"); f.line([(330, 282), (1130, 282)], "teal_l", 4); f.text((70, 345), "à l'ordre de", 46, "inkk", ITAL, "lm"); f.line([(330, 365), (1130, 365)], "teal_l", 4); f.line([(560, 492), (1130, 492)], "inkk", 4); f.text((70, 480), "Signature", 46, "inkk", ITAL, "lm")
    for s, x, y, k in ((written("mille", 1.)[0], 560, 270, 74),): [f.line(np.c_[q[:, 0] * k + x, y - q[:, 1] * k], "inkb", 6) for q in s]
    for q in scrawl(1.): f.line(np.c_[q[:, 0] * 60 + 590, 190 - q[:, 1] * 46], "inkb", 5); f.line(np.c_[q[:, 0] * 90 + 400, 352 - q[:, 1] * 50], "inkb", 5)
    return f.done()
def tower_glyph(f, cx, y0, h, col="inkk", w=None):
    """A small printed picture of the tower."""
    k = h / 318.; Y_ = lambda m: y0 - m * k
    for s in (-1, 1):
        f.poly([(cx + s * hw(m) * k, Y_(m)) for m in (0, 20, 40, 57)] + [(cx + s * (hw(m) - leg(m)) * k, Y_(m)) for m in (57, 40, 20, 0)], col); f.poly([(cx + s * hw(m) * k, Y_(m)) for m in (57, 80, 115)] + [(cx + s * (hw(m) - leg(m)) * k, Y_(m)) for m in (115, 80, 57)], col)
    f.poly([(cx + hw(m) * k, Y_(m)) for m in (115, 140, 170, 200, 276)] + [(cx - hw(m) * k, Y_(m)) for m in (276, 200, 170, 140, 115)], col); [f.rect((cx - a * k, Y_(m + b), cx + a * k, Y_(m)), col) for a, m, b in ((38, 53, 11), (21, 113, 7), (9, 274, 8))]; f.line([(cx, Y_(282)), (cx, Y_(318))], col, max(2, 3 * k)); P = [(cx + 39 * math.cos(t) * k, Y_(2 + 40 * math.sin(t))) for t in np.linspace(.15, math.pi - .15, 24)]; f.line(P, col, max(2, 4.5 * k)); return f
@functools.lru_cache(None)
def paper_tex(name="Le Matin", head="LA TOUR EIFFEL\nROUILLE", place="PARIS, MAI 1925", pic=True, seed=1):
    f = Leaf(1300, 1800, "paper"); f.text((650, 130), name, 190 if len(name) < 10 else 138, "inkk", SERIFB); f.line([(60, 236), (1240, 236)], "inkk", 6); f.text((650, 268), place, 40, "inkk", SERIFB, sp=5); f.line([(60, 300), (1240, 300)], "inkk", 4)
    y = 330
    for t in head.split("\n") if head else []: f.text((650, y + 62), t, 120 if len(t) < 13 else 96, "inkk", SLAB); y += 128
    if pic: f.rect((420, y + 20, 880, y + 720), "paper_d", "inkk", 5); tower_glyph(f, 650, y + 700, 640); f.line([(424, y + 700), (876, y + 700)], "inkk", 5); cols = ((70, 390, y + 30), (910, 1230, y + 30))
    else: cols = ((70, 440, y + 30), (465, 835, y + 30), (860, 1230, y + 30))
    for i, (a, b, q) in enumerate(cols): f.text(((a + b) / 2, q + 16), ("SPORTS", "THÉÂTRES", "MÉTÉO")[i % 3] if not pic else ("LA VILLE", "LE COÛT")[i], 40, "inkk", SERIFB); f.column(a, b, q + 60, 1740, 19, seed=seed * 7 + i)
    if pic: f.column(420, 880, y + 760, 1740, 19, seed=seed * 7 + 5)
    return f.done()
@functools.lru_cache(None)
def letterhead(kind=0):
    f = Leaf(1000, 1400, "paper_l"); f.oval((430, 60, 570, 200), None, "inkk", 5); f.text((500, 128), "RF", 74, "inkk", SERIFB)
    f.text((500, 262), "RÉPUBLIQUE FRANÇAISE", 60, "inkk", SERIFB, sp=2); f.line([(300, 312), (700, 312)], "inkk", 4); f.text((500, 368), "MINISTÈRE DES POSTES", 58, "inkk", SERIFB); f.text((500, 436), "ET TÉLÉGRAPHES", 58, "inkk", SERIFB)
    if kind == 2: f.text((90, 560), "Monsieur,", 56, "inkk", ITAL, "lm"); f.column(90, 910, 630, 930, 34, "rule", 7, 3); f.line([(q[0] * 90 + 560, 1080 - q[1] * 60) for q in scrawl(1.)[0]], "inkb", 6)
    if kind == 3: f.rect((70, 520, 930, 700), None, "stamp", 12); f.text((500, 614), "CONFIDENTIEL", 92, "stamp", SLAB); f.text((90, 800), "Monsieur,", 56, "inkk", ITAL, "lm"); f.column(90, 910, 870, 1300, 34, "rule", 7, 4)
    if kind == 1: f.text((90, 560), "Monsieur,", 56, "inkk", ITAL, "lm"); f.column(90, 910, 630, 980, 34, "rule", 7, 3); f.rect((230, 1040, 770, 1150), None, "stamp", 8); f.text((500, 1096), "CONFIDENTIEL", 58, "stamp", SLAB)
    return f.done()
@functools.lru_cache(None)
def card_tex(top="COMTE", name="Victor Lustig", foot="PARIS", col="paper_l"):
    f = Leaf(1000, 600, col); f.rect((26, 26, 974, 574), None, "brass", 6); f.text((500, 150), top, 62, "wine", SERIFB, sp=14); size = 150
    while ImageFont.truetype(ITAL, size).getlength(name) > 860: size -= 4
    f.text((500, 300), name, size, "inkk", ITAL); f.line([(360, 400), (640, 400)], "brass", 5); f.text((500, 468), foot, 48, "inkk", SERIFB, sp=10); return f.done()
@functools.lru_cache(None)
def ministry_tex():
    f = Leaf(1000, 640, "paper_l"); f.rect((0, 0, 330, 640), "franc_d"); f.rect((330, 0, 1000, 640), "paper_l"); [f.poly([(0, 0), (70, 0), (0, 70)], "stamp")]; f.oval((60, 160, 270, 420), "paper", "paper_l", 8); f.text((165, 290), "RF", 110, "franc_d", SERIFB); f.text((665, 130), "MINISTÈRE", 88, "inkk", SERIFB, sp=4); f.text((665, 222), "DES POSTES", 76, "inkk", SERIFB, sp=2); f.line([(400, 290), (930, 290)], "stamp", 7); f.text((665, 362), "Directeur général", 66, "inkk", ITAL); f.text((665, 434), "adjoint", 66, "inkk", ITAL); f.oval((790, 470, 940, 610), None, "stamp", 9); f.text((865, 540), "1925", 44, "stamp", SERIFB); return f.done()
@functools.lru_cache(None)
def deed_tex(n=1):
    f = Leaf(1000, 1300, "paper_l"); f.rect((30, 30, 970, 1270), None, "inkk", 6).rect((48, 48, 952, 1252), None, "brass", 4); f.text((500, 150), "ACTE DE VENTE", 88, "inkk", SERIFB, sp=2); tower_glyph(f, 500, 620, 400, "iron_d"); f.text((500, 700), "LA TOUR EIFFEL", 80, "inkk", SERIFB); f.text((500, 800), f"Nº {n}", 96, "stamp", SERIFB); f.column(110, 890, 880, 1040, 30, "rule", 7, 5); return f.done()
@functools.lru_cache(None)
def death_tex(filled=True):
    """The certificate. An illustrated prop: the lines the voice speaks, not a copy of the real form."""
    f = Leaf(1500, 1900, "paper"); f.rect((40, 40, 1460, 1860), None, "inkk", 7); f.text((750, 150), "CERTIFICATE OF DEATH", 100, "inkk", SERIFB, sp=2); f.text((750, 240), "MISSOURI  1947", 62, "inkk", SERIFB, sp=6); f.line([(40, 300), (1460, 300)], "inkk", 6)
    rows = [("FULL NAME", "Robert V. Miller"), ("DATE OF DEATH", "March 11, 1947"), ("PLACE", "Springfield"), ("OCCUPATION", ""), ("CAUSE", "Pneumonia")]; y = 300
    for i, (a, b) in enumerate(rows): f.text((80, y + 48), a, 46, "inkk", SERIFB, "lm"); f.text((330, y + 170), b, 118, "inkb", ITAL, "lm"); y += 250; f.line([(40, y), (1460, y)], "inkk", 5)
    f.column(80, 1420, 1610, 1820, 34, "rule", 7, 8); return f.done()
OCC = (330 / 1500, (300 + 3 * 250 + 185) / 1900)                 # where the answer to "occupation" starts on that sheet

# ---------------------------------------------------------------- bits and pieces
def coin(c, n=Z, r=.55, col="coinl"): R = frame_of(n, Y if abs(nrm(np.asarray(n, float))[1]) < .9 else Z) @ rot(X, 90); return [lathe([(0, -.05 * r / .55), (r, -.05 * r / .55), (r, .05 * r / .55), (0, .05 * r / .55)], col, c, n=28, R=R), lathe([(r * .74, .055 * r / .55), (r * .80, .075 * r / .55), (r * .86, .055 * r / .55)], "brass_d", c, n=28, R=R)]
def cane(hand, foot, k=1.):
    """A black cane with a silver knob; hand: middle of the knob, foot: its tip."""
    hand, foot = np.asarray(hand, float), np.asarray(foot, float); d = nrm(foot - hand); R = frame_of(d, X if abs(d[0]) < .8 else Z) @ rot(X, 90); return [tube([hand, foot], .13 * k, "ink_b", "prop", 10), lathe([(0, -.42 * k), (.24 * k, -.34 * k), (.36 * k, -.10 * k), (.34 * k, .12 * k), (.20 * k, .32 * k), (.17 * k, .75 * k)], "silver", hand, n=20, R=R), tube([foot - d * .5, foot], .16 * k, "silver", "prop", 10)]
def scales(at, ang=0., k=1., t=0.):
    """A brass balance. Returns its meshes and the middle of each pan. ang > 0 drops the right pan."""
    at = np.asarray(at, float); top = at + V3(0, 9.0, 0) * k; o = [lathe([(0, 0), (2.4, 0), (2.4, .35), (1.7, .6), (.9, .9), (.42, 1.5), (.30, 4), (.42, 5.4), (.28, 6.2), (.24, 8.8), (.52, 9.0), (.24, 9.4), (.36, 9.9), (0, 10.3)], "brass", at, n=36)]; o[0].V = at + (o[0].V - at) * k; R = rot(Z, -ang); u = np.linspace(-1, 1, 21); B = np.array([top + (R @ V3(5.2 * x, .45 * math.cos(x * math.pi) * (1 - abs(x)) + .2 - .35 * abs(x), 0)) * k for x in u]); o.append(tube(B, (.30 - .14 * np.abs(u)) * k, "brass", "prop", 10)); pans = []
    for s in (-1, 1):
        e = top + (R @ V3(5.2 * s, -.12, 0)) * k; c = e + V3(.12 * math.sin(t * 5 + s), -5.2, 0) * k; pans.append(c); o += [tube([e, c + V3(2.0 * math.sin(a), .15, 2.0 * math.cos(a)) * k], .045 * k, "brass_d", "spear", 5) for a in (.5, 2.6, 4.7)]; m = lathe([(0, -.32), (1.2, -.26), (2.05, .02), (2.15, .16), (2.0, .16), (1.15, -.14), (0, -.20)], "brass", (0, 0, 0), n=36); m.V = m.V * k + c; o.append(m)
    return o, pans
def phone(c, R=np.eye(3), k=1., off=0.):
    """A desk telephone of the 1920s with no dial: Paris had none before 1928. Returns the body; the handset is separate."""
    R = np.asarray(R); W_ = lambda p: np.asarray(c, float) + R @ (np.asarray(p, float) * k); o = [lathe([(0, 0), (2.1, 0), (2.15, .25), (1.8, .5), (.75, .95), (.48, 1.6), (.42, 3.0), (.60, 3.3), (0, 3.4)], "ink_b", (0, 0, 0), n=36), lathe([(2.0, .30), (2.1, .38), (1.95, .46)], "brass", (0, 0, 0), n=36), box((0, 3.4, 0), (2.5, .30, .5), "brass")] + [tube([(s * 1.15, 3.4, 0), (s * 1.45, 3.75, 0), (s * 1.45, 4.25, 0)], .13, "brass", n=8) for s in (-1, 1)] + [lathe([(0, 0), (.62, 0), (.62, .10), (0, .12)], "brass", (0, 1.05, 1.25), n=24, R=rot(X, 62))]
    for m in o: m.V = np.asarray(c, float) + (m.V * k) @ R.T
    return o
def handset(a, b, k=1., up=None):
    """From the ear a to the mouth b, cups facing up's side."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = nrm(b - a); u = nrm(np.asarray(up if up is not None else Y, float) - d * np.dot(up if up is not None else Y, d)); L = np.linalg.norm(b - a); P = catmull(np.array([a + u * .0, a - u * .55 * k, a * .6 + b * .4 - u * .95 * k, a * .3 + b * .7 - u * .85 * k, b - u * .45 * k, b]), 5); o = [tube(P, .24 * k, "ink_b", "prop", 12)]
    for c, r in ((a, .72), (b, .66)): R = frame_of(u, d) @ rot(X, 90); o.append(lathe([(0, -.30 * k), (.5 * r * k, -.30 * k), (r * k, .10 * k), (r * k, .26 * k), (.80 * r * k, .30 * k), (0, .22 * k)], "ink_b", c, n=24, R=R)); o.append(lathe([(r * k * 1.02, .08 * k), (r * k * 1.06, .14 * k), (r * k * 1.02, .20 * k)], "brass", c, n=24, R=R))
    return o
def cord(a, b, sag=2., col="ink_b", r=.09): return tube([lerp(a, b, u) - V3(0, sag * 4 * u * (1 - u), 0) for u in np.linspace(0, 1, 14)], r, col, "spear", 6)
def table(z=0., y=-1., w=26., d=9., col="wood_t", cloth=None, x=0.):
    """A table top seen by people standing at it; y is the height of its surface."""
    def pt(a): f = np.round(a[:, 2]); id = np.full(len(a), ID[cloth or col]); t = f == 2; s = f == 4; (id.__setitem__(t & (np.abs((a[:, 1] * 6) % 1 - .5) > .485), ID["wood_dk"]) if not cloth else id.__setitem__(s & (a[:, 1] < .10), ID["brass"])); return id
    return [box((x, y - .35, z), (w, .7, d), cloth or col, paint=pt, edges=["wood_dk" if not cloth else "brass"])] + ([box((x, y - 1.6, z), (w - .6, 1.9, d - .6), "wood_dk")] if not cloth else [box((x, y - 4.4, z), (w - .3, 7.4, d - .3), cloth)])
def lamp_desk(c, k=1.):
    """A brass lamp with a green glass shade."""
    c = np.asarray(c, float); q = [lathe([(0, 0), (1.3, 0), (1.35, .25), (.5, .5), (.18, .9), (.16, 4.6), (0, 4.7)], "brass", (0, 0, 0), n=28)]; s = loft([(-2.4, 5.2, 0), (-1.8, 5.2, 0), (1.8, 5.2, 0), (2.4, 5.2, 0)], [.3, 1.15, 1.15, .3], [.25, .85, .85, .25], "visor", 24); q += [s, box((0, 4.45, .2), (3.6, .18, 1.2), "glassy")]
    for m in q: m.V = m.V * k + c
    return q
def bars(x0, x1, y0, y1, z, n=6, r=.42, col="steel_bd", dy=0.): return [tube([(x, y0 + dy, z), (x, y1 + dy, z)], r, col, "prop", 12) for x in np.linspace(x0, x1, n)] + [box(((x0 + x1) / 2, y + dy, z), (x1 - x0 + 2, .8, .5), col) for y in (y0 + 1.5, y1 - 1.5)]
def cuffs(a, b, k=1.):
    """Handcuffs round two wrists: a, b = (point, axis)."""
    o = []
    for c, d in (a, b): R = frame_of(d, Y if abs(nrm(np.asarray(d, float))[1]) < .9 else Z) @ rot(X, 90); th = np.linspace(0, 2 * np.pi, 33); o.append(tube([np.asarray(c, float) + R @ V3(.80 * math.cos(q), 0, .72 * math.sin(q)) * k for q in th], .15 * k, "silver", "prop", 10, cap=False)); o.append(box(np.asarray(c, float) + R @ V3(.86, 0, 0) * k, np.array([.55, .55, .5]) * k, "silver_d", R))
    p, q = (np.asarray(w[0], float) for w in (a, b)); n = 7
    for i in range(n): u = (i + .5) / n; c = lerp(p, q, u) - V3(0, 1.2 * u * (1 - u) * k, 0); d = nrm(q - p); e = Y if i % 2 else np.cross(d, Y); L = np.linalg.norm(q - p) / n * .72; th = np.linspace(0, 2 * np.pi, 15); o.append(tube([c + d * L * math.cos(w) + e * .16 * k * math.sin(w) for w in th], .055 * k, "silver", "ring", 6, cap=False))
    return o
def glyph_marks(*f):
    def g(cv, cam, W0, ppu): [q(cv, cam, W0, ppu) for q in f if q]
    return g
