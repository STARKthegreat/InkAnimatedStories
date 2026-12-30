"""Things: the drums, the grave, spears, the whisk, water, and drawn effects."""
import copy, functools
from inkedkit import *
from inkedkit import mh
from inkedkit.mh import euler
from inkedkit.ink3d import Mesh, tris
from inkedkit.bg import *
G = GROUND

def V3(*a): return np.array(a, float)

# ---------------------------------------------------------------- building blocks
def loft(P, rx, ry, col, n=28, up=Y, sq=1., name="prop", cap=True):
    """A skin over ellipses strung along a path. A = (angle 0..1 from the top, distance along, step). sq < 1 makes the section boxier."""
    P = np.asarray(P, float); m = len(P); rx, ry = (np.broadcast_to(np.asarray(r, float), (m,)) for r in (rx, ry)); d = nrm(np.gradient(P, axis=0)); th = np.linspace(0, 2 * math.pi, n, endpoint=False); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, A = [], []
    for i in range(m): u = nrm(up - d[i] * np.dot(up, d[i])); r = np.cross(u, d[i]); c, w = np.sin(th), np.cos(th); c, w = np.sign(c) * np.abs(c) ** sq, np.sign(w) * np.abs(w) ** sq; V.append(P[i] + c[:, None] * r * rx[i] + w[:, None] * u * ry[i]); A.append(np.c_[th / (2 * math.pi), np.full(n, s[i]), np.full(n, i)])
    T = tris([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]); V, A = np.concatenate(V), np.concatenate(A)
    if cap:
        for i, sg in ((0, 1), (m - 1, -1)): V = np.vstack([V, P[i]]); A = np.vstack([A, [0, s[i], i]]); c = len(V) - 1; T = np.vstack([T, [[c, i * n + (j + 1) % n, i * n + j][::sg] for j in range(n)]])
    ms = Mesh(V, T, np.full(len(T), ID[col]), name); ms.A = A; return ms
def box(c, size, col, R=np.eye(3), name="prop", taper=1.):
    x, y, z = np.asarray(size, float) / 2; V = np.array([(a * x * (taper if b > 0 else 1), b * y, d * z * (taper if b > 0 else 1)) for d in (1, -1) for b in (-1, 1) for a in (-1, 1)]) @ np.asarray(R).T + c; F = [(0, 1, 3, 2), (5, 4, 6, 7), (4, 0, 2, 6), (1, 5, 7, 3), (2, 3, 7, 6), (4, 5, 1, 0)]; W_, T = [], []
    for f in F: i = len(W_); W_ += [V[j] for j in f]; T += [(i, i + 1, i + 2), (i, i + 2, i + 3)]                # every face on its own, so edges stay hard
    m = Mesh(np.array(W_), np.array(T), np.full(len(T), ID[col]), name); m.A = np.array([(a, b, k) for k in range(6) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], float); return m
def moved(m, R=np.eye(3), at=(0, 0, 0), k=1.): q = copy.copy(m); q.V = m.V @ (np.asarray(R).T * k) + at; return q
def frame_of(d, up=Y): """A turn that takes +z to d, keeping +y near `up`."""; f = nrm(np.asarray(d, float)); r = nrm(np.cross(np.asarray(up, float), f)); return np.stack([r, np.cross(f, r), f], 1)
def join(ms, name="prop"):
    V, T, M, o = [], [], [], 0
    for m in ms: V.append(m.V); T.append(m.T + o); M.append(m.mat); o += len(m.V)
    return Mesh(np.concatenate(V), np.concatenate(T), np.concatenate(M), name)
def _up(d): d = nrm(np.asarray(d, float)); a = nrm(np.cross(d, X if abs(d[0]) < .9 else Z)); return np.stack([a, d, np.cross(a, d)], 1)

# ---------------------------------------------------------------- drawn effects
def smoke(im, cam, puffs, col="#8d8794", dark="#4a4453", line=True, alpha=1.):
    """Solid cartoon smoke: (point, size, seed, light 0..1), far ones first."""
    im = np.ascontiguousarray(im).astype(np.float32); a0, b0 = np.array(bgr(dark), np.float32) / 255, np.array(bgr(col), np.float32) / 255
    for p, size, sd, li in sorted(puffs, key=lambda q: -np.dot(np.asarray(q[0]) - cam.pos, cam.R[2])):
        q = cam.proj(np.asarray(p, float)[None])[0]
        if q[2] < 2 or size <= .02: continue
        k = cam.f / q[2] * size
        if not (-1.6 * k < q[0] < W + 1.6 * k and -1.6 * k < q[1] < H + 1.6 * k): continue
        r = np.random.default_rng(abs(int(sd)) + 11); x0, y0, x1, y1 = [int(v) for v in (max(-40, q[0] - 1.7 * k - 4), max(-40, q[1] - 1.7 * k - 4), min(W + 40, q[0] + 1.7 * k + 4), min(H + 40, q[1] + 1.7 * k + 4))]
        if x1 - x0 < 3 or y1 - y0 < 3: continue
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        for i in range(9): an = i * 2.4 + r.uniform(-.3, .3); d = 0 if i == 0 else r.uniform(.45, .85); R = .72 if i == 0 else r.uniform(.34, .58); cv2.circle(m, (int((q[0] - x0 + math.cos(an) * d * k) * 8), int((q[1] - y0 - math.sin(an) * d * k * .85) * 8)), max(1, int(R * k * 8)), 255, -1, cv2.LINE_AA, 3)
        sh = cv2.warpAffine(m, np.array([[1., 0, int(k * .20)], [0, 1., -int(k * .30)]]), (m.shape[1], m.shape[0]), borderMode=cv2.BORDER_REPLICATE); X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if X1 <= X0 or Y1 <= Y0: continue
        cut = lambda a: a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)[..., None] / 255; al = cut(m) * alpha; c = a0 * (1 - li) + b0 * li; R_ = im[Y0:Y1, X0:X1]; R_[:] = R_ * (1 - al) + (c * (.72 + .28 * cut(sh))) * al
        if line:
            for ct in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
                if len(ct) > 20: ct = ct + np.array([x0, y0]); cv2.polylines(im, [ct], True, (.07, .05, .08), max(2, int(min(7, k * .03))), cv2.LINE_AA)
    return im
def slashes(im, cam, at, t, n=9, seed=1, r0=1.2, r1=3.6, col=(.08, .06, .07)):
    """Short radiating strokes round a knock."""
    if not 0 <= t < .22: return im
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(at, float)[None])[0]; k = cam.f / q[2]; r = np.random.default_rng(seed); u = t / .22
    for i in range(n): a = 2 * np.pi * (i + r.uniform(-.2, .2)) / n; l0, l1 = (r0 + (r1 - r0) * u ** .6) * k, (r0 + (r1 - r0) * min(1, u + .45) ** .6) * k * r.uniform(.8, 1.1); d = np.array([math.cos(a), math.sin(a)]); n_ = np.array([-d[1], d[0]]) * k * .07 * (1 - u); P = np.array([q[:2] + d * l0 + n_, q[:2] + d * l1, q[:2] + d * l0 - n_]); cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], col, cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- grass
class Tufts:
    """Grass, drawn as inked blades. spec: (x, z, height, seed)."""
    def __init__(s, spec, t=0., blur=0., n=11, grade=None, cols=("grass_c", "grass_d"), part=None, z=None):
        s.blur, s.shadow, s.group, s.z, s.grade = blur, False, None, z, grade; s.L = []
        for x, zz, h, sd in spec:
            r = np.random.default_rng(int(sd) + 3)
            for i in range(n):
                b = np.array([x + r.normal(0, .6), G - .05, zz + r.normal(0, .4)]); l = h * r.uniform(.6, 1.2); q = r.normal(0, .30) + .10 * math.sin(t * 2.4 + i + x)
                if part: q += part(b, h)
                s.L.append(dict(pts=np.array([b, b + [q * .3 * l, l * .55, 0], b + [q * l, l * (1 - .25 * min(1, abs(q))), .1]]), w=.03 * h ** .5 + .035, col=cols[i % len(cols)], seed=i, inner=0))
        s.at = np.array([np.mean([p[0] for p in spec]), G, np.mean([p[1] for p in spec])]); P = np.concatenate([q["pts"] for q in s.L]); s.ms = [Mesh(P, np.zeros((1, 3), int), np.zeros(1, int), "prop", contour=False, border=False)]
    def prep(s, skirts): return s
    def pos(s): return s.at
    def head(s): return s.ms[0].V[:1]
    def draw(s, cam, boil, k, sc=None, others=()):
        def mk(cv, cam_, W0, ppu): [lock(cv, cam_, W0, cam_.f / max(1., float(np.dot(q["pts"][0] - cam_.pos, cam_.R[2]))), boil, **q) for q in sorted(s.L, key=lambda q: -float(np.dot(q["pts"][0] - cam_.pos, cam_.R[2]))) if float(np.dot(q["pts"][0] - cam_.pos, cam_.R[2])) > 2.5]
        return render_obj(s.ms, cam, s.at, .8, boil, mk, scale=k, shade_k=0, pad=30, grade=s.grade)

def embers(im, cam, base, t, n=40, spread=3., h=16., seed=1, size=.05, amt=1., wind=0.):
    """Sparks rising from a fire."""
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(6); a = (t * (.25 + .30 * u[0]) + u[1]) % 1; p = np.asarray(base, float) + [spread * (u[2] - .5) * (1 + a) + .9 * math.sin(a * 9 + u[3] * 6) * a + wind * a * h, h * a, spread * (u[4] - .5)]; q = cam.proj(p[None])[0]
        if q[2] < 1.5: continue
        R = max(1.2, size * (.6 + .9 * u[5]) * cam.f / q[2]); al = amt * min(1, a * 8) * (1 - a) ** .6 * (.65 + .35 * math.sin(t * 22 + i)); c = (int(q[0] * 8), int(q[1] * 8))
        if not (-50 < q[0] < W + 50 and -50 < q[1] < H + 50): continue
        for k, col, b in ((2.6, "#ff7a1e", .22), (1., "#ffb347", .95), (.5, "#fff0c0", 1.)): x0, x1, y0, y1 = int(max(0, q[0] - R * k - 3)), int(min(W, q[0] + R * k + 3)), int(max(0, q[1] - R * k - 3)), int(min(H, q[1] + R * k + 3)); m = np.zeros((max(0, y1 - y0), max(0, x1 - x0)), np.float32); m.size and cv2.circle(m, (int((q[0] - x0) * 8), int((q[1] - y0) * 8)), int(R * k * 8), 1., -1, cv2.LINE_AA, 3); im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - m[..., None] * b * al) + np.array(bgr(col), np.float32) / 255 * m[..., None] * b * al if m.size else im[y0:y1, x0:x1]
    return im
def lampglow(im, cam, pts, r=4.2, k=.75, col="#ffd27a", reach=3.2):
    """Light round a lamp, added to the finished picture."""
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; g = np.zeros((H // 8, W // 8), np.float32)
    for p in pts:
        q = cam.proj(np.asarray(p, float)[None])[0]
        if q[2] < 1: continue
        R = cam.f / q[2] * r; d2 = ((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (R * R); g += k * (np.exp(-d2) + .16 * np.exp(-d2 / reach ** 2))
    g = cv2.resize(g, (W, H))[..., None]; return np.clip(im + (1 - im * .6) * g * np.array(bgr(col), np.float32) / 255, 0, 1)

def drum(x, z, h=8.6, r=2.3, lean=0., yaw=0.):
    """A tall goblet drum with a laced skin."""
    R = rot(Y, yaw) @ rot(X, lean); at = V3(x, G, z); b = lathe([(0, 0), (r * .72, 0), (r * .66, h * .08), (r * .50, h * .34), (r * .62, h * .55), (r * .98, h * .84), (r, h * .97)], "stock", at, n=40, R=R); b.paint = lambda a: np.where((a[:, 2] > .80) & (np.abs(((np.arctan2(a[:, 0], a[:, 1]) / math.pi * 8 + a[:, 2] * 9) % 1) - .5) < .09), ID["shell"], np.where((np.abs(a[:, 2] - .46) < .05), ID["madder"], ID["stock"])); b.edges = [ID["shell"], ID["madder"]]
    s = lathe([(r * 1.05, h * .93), (r * 1.06, h * .985), (r * .96, h), (0, h * 1.004)], "drumskin", at, n=40, R=R); return [b, s]
def pot(x, z, k=1., y=0., R=np.eye(3), fill=None, at=None):
    """A round clay water pot with a short neck. fill: how high the water stands, 0..1."""
    c = V3(x, G + y, z) if at is None else np.asarray(at, float); prof = [(0, 0), (.9, 0), (1.9, .55), (2.55, 1.6), (2.6, 2.4), (2.1, 3.4), (1.35, 4.0), (1.20, 4.45), (1.55, 4.95), (1.62, 5.1), (1.42, 5.1), (1.08, 4.5), (1.20, 4.0), (1.9, 3.2)]; m = lathe([(a * k, b * k) for a, b in prof], "clayp", c, n=54, R=R)
    m.paint = lambda a: np.where((np.abs(a[:, 2] - .40) < .035) & (((np.arctan2(a[:, 0], a[:, 1]) / math.pi * 13) % 1) < .55), ID["clayp_l"], np.where((np.abs(a[:, 2] - .46) < .010) | (np.abs(a[:, 2] - .335) < .010), ID["clayp_d"], ID["clayp"])); m.edges = [ID["clayp_l"], ID["clayp_d"]]; o = [m]
    if fill is not None: h = 3.2 + 1.65 * fill; rr = float(np.interp(h, [3.2, 4.0, 4.5, 5.1], [1.9, 1.22, 1.10, 1.44])); o.append(lathe([(0, (h) * k), (rr * k, h * k)], "water", c, n=40, R=R))
    return o
def basket(x, z, r=2.4, h=2.2, y=0., at=None):
    c = V3(x, G + y, z) if at is None else np.asarray(at, float); m = lathe([(0, 0), (r * .62, 0), (r * .84, h * .45), (r, h), (r * 1.05, h * 1.02), (r * .93, h * 1.0), (r * .78, h * .55), (0, h * .5)], "basket", c, n=48)
    m.paint = lambda a: np.where((np.floor(a[:, 2] * 9) + np.floor(np.arctan2(a[:, 0], a[:, 1]) / math.pi * 12)).astype(int) % 2 == 0, ID["basket"], np.where(((a[:, 2] * 9) % 1) < .5, ID["basket_d"], ID["basket"])); m.edges = [ID["basket_d"]]; return m
def ball(c, r, col, k=(1, 1, 1), R=np.eye(3), n=18, dark=None, f=5.):
    p = np.linspace(-math.pi / 2, math.pi / 2, 11); m = lathe([(max(1e-3, math.cos(a)), math.sin(a)) for a in p], col, n=n); m.V = (m.V * r * np.asarray(k)) @ np.asarray(R).T + np.asarray(c, float)
    if dark: m.A = m.V - np.asarray(c, float); m.paint = lambda a: np.where(np.sin(a[:, 0] * f / r + 2 * np.sin(a[:, 1] * f / r)) > .82, ID[dark], ID[col]); m.edges = [ID[dark]]
    return m
def rope(P, r=.16):
    """A twisted rope along a path."""
    m = tube(catmull(np.asarray(P, float), 5), r, "rope", "spear", 9); m.A = np.c_[np.tile(np.arange(9) / 9., len(m.V) // 9 + 1)[:len(m.V)], np.arange(len(m.V)) // 9, np.zeros(len(m.V))]; m.paint = lambda a: np.where(((a[:, 1] * .45 + a[:, 0]) % 1) < .22, ID["rope_d"], ID["rope"]); m.edges = [ID["rope_d"]]; return m
def rope_to(a, b, sag=1.2, n=7): return rope([lerp(a, b, u) - [0, sag * 4 * u * (1 - u), 0] for u in np.linspace(0, 1, n)])

def spear(a, b, blade=2.4):
    """A guard's spear from butt a to tip b."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = nrm(b - a); e = b - d * blade; u = nrm(np.cross(d, Z if abs(d[2]) < .9 else X)); s = tube([a, lerp(a, e, .5), e + d * .2], .13, "stock", "spear", 10); return [s, loft([e, e + d * .25, e + d * blade * .45, b], [.13, .24, .42, .01], [.12, .10, .09, .01], "iron_l", 12, up=u), lathe([(.17, 0), (.20, .1), (.20, .5), (.17, .6)], "madder", e - d * .4, n=12, R=_up(d))]

# ---------------------------------------------------------------- what Mwindo was born holding: a fly whisk, a small axe and a bag
def whisk(h, d, t=0., k=1., sway=0.):
    """The fly whisk: a carved handle and an animal's tail. h: the hand; d: where the tail end points."""
    h = np.asarray(h, float); d = nrm(np.asarray(d, float)); e = h + d * 1.25 * k; s = nrm(np.cross(d, Z) if abs(d[2]) < .9 else X); w = .55 * math.sin(t * 5) + sway; g = V3(0, -1, 0)
    P = [e, e + d * .7 * k + s * .10 * w * k, e + (d * 1.25 + g * .35) * k + s * .45 * w * k, e + (d * 1.55 + g * 1.1) * k + s * .9 * w * k, e + (d * 1.65 + g * 1.9) * k + s * 1.2 * w * k]
    tl = loft(catmull(np.array(P), 4), np.interp(np.linspace(0, 1, 17), [0, .2, .55, .85, 1], [.12, .30, .44, .34, .03]) * k, np.interp(np.linspace(0, 1, 17), [0, .2, .55, .85, 1], [.12, .28, .38, .28, .03]) * k, "tail", 20); tl.paint = lambda a: np.where(np.abs(((a[:, 0] * 7 + .16 * np.sin(a[:, 1] * 4 / k)) % 1) - .5) < .13, ID["tail_l"], ID["tail"]); tl.edges = [ID["tail_l"]]
    return [tube([h - d * .75 * k, h, e], [.13 * k, .11 * k, .14 * k], "stock_l", "spear", 10), lathe([(.20 * k, 0), (.24 * k, .12 * k), (.20 * k, .30 * k)], "bead", e - d * .12 * k, n=16, R=_up(d)), tl]
def axe(h, d, f, k=1.):
    """A small axe: a bent wooden handle with an iron blade set in its head. d: along the handle, f: the way the edge looks."""
    h = np.asarray(h, float); d = nrm(np.asarray(d, float)); f = nrm(np.asarray(f, float) - d * float(np.dot(f, d))); e = h + d * 2.0 * k
    return [tube([h - d * .8 * k, h + d * .6 * k, e], [.12 * k, .11 * k, .15 * k], "stock_l", "spear", 10), loft([e - f * .55 * k, e, e + f * .55 * k], .24 * k, .24 * k, "stock", 12, up=d), loft([e + f * .4 * k, e + f * .9 * k, e + f * 1.5 * k, e + f * 1.62 * k], np.array([.10, .10, .06, .02]) * k, np.array([.22, .34, .66, .70]) * k, "iron_l", 14, up=d)]
def pouch(p, k=1.):
    """The little bag on its long cord, at his left hip. p: his pose."""
    r = p.P["root"]; F = p.Rg["root"]; c = r + F @ V3(1.55, -.35, .35) * k; sh = p.P["upperarm01.R"] + F @ V3(.25, .50, .05); m = ball(c, .62 * k, "raffia", (.9, 1.1, .6), F, dark="raffia_d", f=2.4); return [m, tube(catmull(np.array([c + F @ V3(-.1, .6, .1) * k, r + F @ V3(.75, 1.3, 1.02) * k, r + F @ V3(-.1, 2.4, 1.12) * k, sh]), 5), .07 * k, "rope", "spear", 7)]

# ---------------------------------------------------------------- drums
def skindrum(c, R=np.eye(3), h=9., r=4.1, gap=0., cut=0., body="stock", thump=0.):
    """A big closed drum: a hollowed trunk with a hide at each end, laced to each other. c: middle of its foot; R: its axes (columns, y along the drum).
    gap: how far the top hide is still open, 0 shut .. 1; cut: how far a cut has gone across it; thump: the hide pushed up from inside."""
    R = np.asarray(R, float); c = np.asarray(c, float); n = 56; o = []
    b = lathe([(r * .80, 0), (r * .88, h * .10), (r * .97, h * .35), (r, h * .60), (r * .97, h * .90), (r * .95, h)], body, c, n=n, R=R)
    def pt(a):
        th = np.arctan2(a[:, 0], a[:, 1]) / (2 * math.pi) * 11; v = a[:, 2]; u = (v - .10) / .80; z = np.abs(((th + u * .5) % 1) - .5), np.abs(((th - u * .5) % 1) - .5); i = np.where(np.abs(((v * 5.3 + .22 * np.sin(th * 2.2)) % 1) - .5) < .035, ID["stock_d"], ID[body]); m = (np.abs(v - .50) < .055); i[m] = np.where(np.abs(((th * 1.5) % 1) - .5) * .20 < .055 - np.abs(v - .5), ID["ochrey"], ID["stock_d"])[m]; i[(np.minimum(*z) < .055) & (v > .09) & (v < .91)] = ID["shell"]; return i
    b.paint = pt; b.edges = [ID["shell"], ID["stock_d"], ID["ochrey"]]; o.append(b)
    def lid(y, sg, g=0., cu=0., th_=0.):
        q = [(r * 1.00, y - sg * h * .115), (r * 1.03, y - sg * h * .06), (r * 1.02, y), (r * .985, y + sg * h * .012), (r * .7, y + sg * (h * .014 + th_ * .55)), (r * .35, y + sg * (h * .016 + th_ * .9)), (.01, y + sg * (h * .018 + th_))]; m = lathe(q[::sg], "drumskin", c, n=n, R=R)
        L = (m.V - c) @ R; m.A = np.c_[L[:, 0], L[:, 2], L[:, 1]]
        def ps(a): x, z = a[:, 0] / r * 4.1, a[:, 1] / r * 4.1; return np.where(np.sin(x * 1.3 + 2.0 * np.sin(z * .9) + 1.3) * np.sin(z * 1.2 + 1.7 * np.sin(x * .8)) > .70, ID["drumskin_d"], ID["drumskin"])
        m.paint = ps; m.edges = [ID["drumskin_d"]]; return m
    o.append(lid(0., -1)); o.append(lid(h, 1, th_=thump * .9)); return o
def talldrum(x, z, h=9., r=2.4, yaw=0.):
    """One of the three funnel-shaped drums: wide above, narrow below, hide on top held by pegs."""
    at = V3(x, G, z); R = rot(Y, yaw); b = lathe([(r * .40, 0), (r * .46, h * .10), (r * .56, h * .40), (r * .78, h * .72), (r, h * .97)], "stock", at, n=40, R=R); b.paint = lambda a: np.where((np.abs(a[:, 2] - .40) < .05) | (np.abs(a[:, 2] - .10) < .03), ID["raffia"], np.where((a[:, 2] > .62) & (a[:, 2] < .95) & (np.abs(((np.arctan2(a[:, 0], a[:, 1]) / math.pi * 7) % 1) - .5) < .08), ID["shell"], ID["stock"])); b.edges = [ID["shell"], ID["raffia"]]
    s = lathe([(r * 1.05, h * .88), (r * 1.06, h * .98), (r * .96, h), (0, h * 1.004)], "drumskin", at, n=40, R=R); return [b, s] + [tube([at + R @ V3(math.sin(q) * r * .98, h * .84, math.cos(q) * r * .98), at + R @ V3(math.sin(q) * r * 1.28, h * .88, math.cos(q) * r * 1.28)], .11, "stock_l", n=7) for q in np.linspace(0, 2 * math.pi, 9)[:-1]]

# ---------------------------------------------------------------- the grave
def mound(x, z, rx=5.2, rz=3.2, h=2.2, seed=1, lift=0., hole=0.):
    """Fresh earth heaped up. lift: the top pushed up by a knock from below; hole: burst open, 0..1."""
    r = np.random.default_rng(seed); nr, na = 12, 48; V, A = [], []; ph = r.uniform(0, 6.28, 6)
    for i in range(nr + 1):
        u = i / nr
        for j in range(na):
            an = 2 * math.pi * j / na; w = 1 + .07 * math.sin(3 * an + ph[0]) + .05 * math.sin(5 * an + ph[1]) + .03 * math.sin(9 * an + ph[2]); y = h * math.cos(u * math.pi / 2) ** .8 * (1 + .10 * math.sin(4 * an + ph[3] + u * 6) * u) + lift * math.exp(-(u / .34) ** 2)
            if hole: y = y * (1 - hole * .95 * math.exp(-(u / .40) ** 4)) + hole * .7 * math.exp(-((u - .52) / .12) ** 2) - hole * .8 * math.exp(-(u / .36) ** 4)
            V.append((x + rx * w * u * math.sin(an), G + max(-.9, y) - .12, z + rz * w * u * math.cos(an))); A.append((rx * w * u * math.sin(an), rz * w * u * math.cos(an), u))
    T = [[i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na] for i in range(nr) for j in range(na)]; T = tris(T); m = Mesh(np.array(V), T, np.full(len(T), ID["soil"]), "prop"); m.A = np.array(A)
    def pt(a): x_, z_ = a[:, 0], a[:, 1]; q = np.sin(x_ * 5.7 + 1.9 * np.sin(z_ * 3.1)) * np.sin(z_ * 7.3 + 1.5 * np.sin(x_ * 2.7)); i = np.where(q > .74, ID["soil_l"], np.where(q < -.80, ID["soil_d"], ID["soil"])); return np.where((hole > .3) & (a[:, 2] < .36), ID["soil_d"], i)
    m.paint = pt; m.edges = []; o = [m]
    for i in range(11): an = r.uniform(0, 6.28); u = r.uniform(.86, 1.25); s = r.uniform(.16, .36); o.append(ball(V3(x + rx * u * math.sin(an), G + s * .4, z + rz * u * math.cos(an)), s, "soil" if i % 3 else "soil_l", (1.2, .75, 1.), rot(Y, r.uniform(0, 180)), n=9))
    return o
def hoe(a, d, f, L=11., k=1.):
    """A long-handled hoe. a: the butt, d: along the handle, f: the way the blade looks."""
    a = np.asarray(a, float); d = nrm(np.asarray(d, float)); f = nrm(np.asarray(f, float) - d * float(np.dot(f, d))); e = a + d * L; return [tube([a, a + d * L * .5, e], [.16, .15, .22], "stock", "spear", 10), loft([e - f * .3, e + f * .5 - d * .1, e + f * 1.6 - d * .5, e + f * 2.5 - d * 1.0], np.array([.24, .60, 1.15, 1.0]) * k, np.array([.24, .20, .16, .06]) * k, "iron_l", 14, up=d)]
def footprints(im, cam, P, k=1., col="#4a2c22", amt=.85):
    """Small bare footprints pressed into the ground. P: (x, z, yaw, side)."""
    m = np.zeros((H, W), np.float32); th = np.linspace(0, 2 * math.pi, 22)
    for x, z, yw, sg in P:
        F = rot(Y, yw); f = lambda L: cam.proj(np.array([V3(x, G + .02, z) + F @ V3(a * k, 0, b * k) for a, b in L]))
        S = [[(.30 * math.cos(t) * (1 + .25 * math.sin(t)) + .05 * sg * math.sin(t), .62 * math.sin(t)) for t in th]] + [[(sg * (.26 - .13 * i) + .075 * (1.25 - .1 * i) * math.cos(t), .80 - .035 * i * i + .09 * (1.2 - .1 * i) * math.sin(t)) for t in th] for i in range(5)]
        for s in S:
            q = f(s)
            if q[:, 2].min() > 3: cv2.fillPoly(m, [np.round(q[:, :2] * 16).astype(np.int32)], 1., cv2.LINE_AA, 4)
    e = np.clip(np.roll(m, 3, 0) - m, 0, 1)[..., None]; m = m[..., None] * amt; c = np.array(bgr(col), np.float32) / 255; return np.clip(im * (1 - m) + c * m + e * .10, 0, 1)
def clods(im, cam, at, t, n=20, seed=1, v=12., k=1., up=1., cols=("#6a4430", "#93654a", "#3f2620")):
    """Lumps of earth thrown up, t seconds ago."""
    if t < 0 or t > 1.6: return im
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        a = r.uniform(0, 6.28); s = r.uniform(.3, 1.); p = np.asarray(at, float) + V3(math.cos(a) * v * .45 * s * t, v * up * r.uniform(.6, 1.2) * t - 24 * t * t, math.sin(a) * v * .3 * s * t); q = cam.proj(p[None])[0]
        if q[2] < 2 or p[1] < G - .2: continue
        w = r.uniform(.14, .42) * k * cam.f / q[2]; b = blob(q[:2], w, i, 11, .3); P = np.round(b * 16).astype(np.int32); cv2.polylines(im, [P], True, (.06, .05, .07), max(3, int(w * .30)), cv2.LINE_AA, 4); cv2.fillPoly(im, [P], tuple(float(z) / 255 for z in bgr(cols[i % 3])), cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- seats
def stool(x, z, h=4.4, r=2.3, yaw=0., col="stock", trim="ochrey"):
    """A round carved seat on a ring of legs."""
    at = V3(x, G, z); s = lathe([(0, h - .9), (r * .8, h - .9), (r, h - .55), (r * 1.02, h - .1), (r * .9, h), (0, h - .18)], col, at, n=44); s.paint = lambda a: np.where((a[:, 2] < .93) & (np.abs(((np.arctan2(a[:, 0], a[:, 1]) / math.pi * 9) % 1) - .5) < .26), ID[trim], ID[col]); s.edges = [ID[trim]]
    return [lathe([(0, 0), (r * .86, 0), (r * .88, .45), (r * .7, .6), (0, .6)], col, at, n=40), s] + [tube([at + V3(math.sin(q) * r * .72, .5, math.cos(q) * r * .72), at + V3(math.sin(q) * r * .50, h * .5, math.cos(q) * r * .50), at + V3(math.sin(q) * r * .74, h - .7, math.cos(q) * r * .74)], [.30, .24, .30], col + "_d", n=9) for q in np.linspace(math.radians(yaw), math.radians(yaw) + 2 * math.pi, 7)[:-1]]
def platform(x, z, w=15., h=4.6, d=5., yaw=0.):
    """The chief's seat: a long carved bench, wide enough for two, with a spotted hide thrown over it."""
    from cast import spots
    R = rot(Y, yaw); f = lambda m: moved(m, R, (x, G, z)); t = box((0, h - .45, 0), (w, .9, d), "stock"); t.paint = lambda a: np.where((np.abs(((a[:, 0] * w / 1.5) % 1) - .5) < .28 - .5 * np.abs(a[:, 1] - .5)) & (np.abs(a[:, 1] - .5) < .3), ID["ochrey"], ID["stock"]); t.edges = [ID["ochrey"]]; hd = box((0, h + .09, 0), (w * .86, .20, d * 1.04), "spot"); hd.paint = lambda a, w=w, d=d: spots(np.c_[a[:, 0] * w * .8, a[:, 2] * .01 + a[:, 1] * .3 + np.arange(len(a)) * 0, a[:, 2]]) if False else np.full(len(a), ID["spot"]); fl = box((0, h - .55, d * .53), (w * .80, 1.3, .16), "spot"); fl.A0 = fl.A
    def ps(a): return spots(np.c_[a[:, 0] * w * .80, a[:, 1] * 1.3, 0 * a[:, 0] + 1.])
    fl.paint = ps; fl.edges = [ID["spot_k"], ID["spot_d"]]
    return [f(m) for m in [t, hd, fl]] + [f(loft([V3(sx * (w / 2 - 1.3), 0, sz * (d / 2 - .9)), V3(sx * (w / 2 - 1.5), h * .45, sz * (d / 2 - .9)), V3(sx * (w / 2 - 1.2), h - .8, sz * (d / 2 - .9))], [.62, .40, .60], [.62, .40, .60], "stock_d", 14)) for sx in (-1, 1) for sz in (-1, 1)] + [f(box((0, h * .45, -d / 2 + .5), (w - 3, h * .8, .3), "stock_d"))]

# ---------------------------------------------------------------- water, song and lightning
def water_drop(im, q, r, col): cv2.circle(im, (int(q[0] * 8), int(q[1] * 8)), max(8, int(r * 8)), (.10, .07, .06), -1, cv2.LINE_AA, 3); cv2.circle(im, (int(q[0] * 8), int(q[1] * 8)), max(4, int(r * 8 * .72)), col, -1, cv2.LINE_AA, 3)
def splash(im, cam, at, t, k=1., n=30, seed=1, col="#e6d6b0", col2="#b58a58"):
    """A crown of water thrown up t seconds ago, in tongues and drops."""
    if t < 0 or t > 1.5: return im
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed); at = np.asarray(at, float); c, c2 = (tuple(float(v) / 255 for v in bgr(z)) for z in (col, col2)); up = math.sin(math.pi * min(1, t / .62)) ** .8
    for lay in (1, 0):
        for i in range(11):
            a = 2 * math.pi * (i + .5 * lay) / 11 + r.uniform(-.1, .1); L = k * (4.6 if lay else 3.4) * r.uniform(.7, 1.25) * up; ro = k * (2.6 + 3.0 * min(1, t * 1.6)); b = at + V3(math.sin(a) * ro * .8, 0, math.cos(a) * ro * .5); e = b + V3(math.sin(a) * L * .55, L, math.cos(a) * L * .3); s = V3(math.cos(a), 0, -math.sin(a)) * k * .75
            if L < .1: continue
            P = cam.proj(np.vstack([catmull(np.array([b - s, lerp(b, e, .5) - s * .45, e]), 5), catmull(np.array([e, lerp(b, e, .55) + s * .3, b + s]), 5)]))
            if P[:, 2].min() < 3: continue
            Q = np.round(P[:, :2] * 16).astype(np.int32); cv2.polylines(im, [Q], True, (.12, .08, .07), max(4, int(cam.f / P[0, 2] * .16)), cv2.LINE_AA, 4); cv2.fillPoly(im, [Q], c2 if lay else c, cv2.LINE_AA, 4)
    for i in range(n):
        a = r.uniform(0, 6.28); v = r.uniform(7, 19) * k ** .5; p = at + V3(math.cos(a) * r.uniform(2, 9) * k * t, v * t - 20 * t * t, math.sin(a) * 5 * k * t); q = cam.proj(p[None])[0]
        if q[2] > 3 and p[1] > G - .1: water_drop(im, q, r.uniform(.12, .34) * k * cam.f / q[2], c)
    return im
def rings(im, cam, at, t, k=1., n=4, v=7., col="#f0e2c0", sq=.75):
    """Rings running out over water."""
    im = np.ascontiguousarray(im).astype(np.float32); th = np.linspace(0, 2 * math.pi, 64); c = tuple(float(z) / 255 for z in bgr(col))
    for i in range(n):
        u = t - i * .22
        if u <= 0: continue
        r = k * (2.2 + v * u); al = max(0., 1 - u / 1.5); q = cam.proj(np.c_[at[0] + r * np.cos(th), np.full(64, G + .03), at[2] + sq * r * np.sin(th)])
        if al < .03 or q[:, 2].min() < 3: continue
        o = im.copy(); cv2.polylines(o, [np.round(q[:, :2] * 16).astype(np.int32)], True, c, max(2, int(cam.f / q[:, 2].mean() * .14 * (.4 + .6 * al))), cv2.LINE_AA, 4); im = im * (1 - .8 * al) + o * .8 * al
    return im
def wake(im, cam, at, d, t, k=1., n=7, col="#f2e6c8", L=26., amt=.85):
    """Foam folding back on both sides of something that cuts through water. d: +1 when it goes to the right."""
    im = np.ascontiguousarray(im).astype(np.float32); o = im.copy(); c = tuple(float(z) / 255 for z in bgr(col))
    for sg in (-1, 1):
        for i in range(n):
            u = ((i + t * 2.6) % n) / n; x = at[0] - d * (u * L - 3.6) * k; z = at[2] + sg * (1.8 + 7.5 * u) * k; w = (2.6 + 2.2 * u) * k; P = catmull(np.array([(x - w * .9, z + sg * .5 * k), (x - w * .3, z - sg * .15 * k), (x + w * .35, z - sg * .5 * k), (x + w, z - sg * 1.3 * k)]), 6); q = cam.proj(np.c_[P[:, 0], np.full(len(P), G + .05), P[:, 1]])
            if q[:, 2].min() > 3: cv2.polylines(o, [np.round(q[:, :2] * 16).astype(np.int32)], False, c, max(2, int(cam.f / q[:, 2].mean() * .30 * (1 - u))), cv2.LINE_AA, 4)
    return im * (1 - amt) + o * amt
def bowwave(im, cam, at, d, t, k=1., col="#f4e8ca", col2="#c79a62"):
    """The heap of water in front of something driven upstream."""
    im = np.ascontiguousarray(im).astype(np.float32); c, c2 = (tuple(float(v) / 255 for v in bgr(z)) for z in (col, col2))
    for j, (cc, s) in enumerate(((c2, 1.25), (c, .85))):
        P = [at + V3(d * (4.6 - 9.5 * u) * k * s, (1.9 * math.sin(math.pi * min(1, u * 1.15 + .08)) ** .7 * (1 + .16 * math.sin(t * 17 + u * 13 + j)) - .1) * k * s, 3.6 * k) for u in np.linspace(0, 1, 16)]; q = cam.proj(np.array(P + [at + V3(-d * 4.8 * k, -.4, 3.8 * k), at + V3(d * 4.8 * k * s, -.4, 3.8 * k)])); Q = np.round(q[:, :2] * 16).astype(np.int32); cv2.polylines(im, [Q[:16]], False, (.12, .08, .07), max(4, int(cam.f / q[0, 2] * .14)), cv2.LINE_AA, 4) if j == 0 else None; cv2.fillPoly(im, [Q], cc, cv2.LINE_AA, 4)
    g = np.random.default_rng(5); wt = (.44, .57, .66)
    for i in range(34): x = -5.6 + 11.6 * ((g.random() - t * .9) % 1); z = g.uniform(3.4, 5.2); w = g.uniform(.6, 1.9); q = cam.proj(np.array([at + V3(d * (x - w / 2) * k, -.05 - .28 * g.random(), z * k), at + V3(d * (x + w / 2) * k, -.05 - .28 * g.random(), z * k)])); cv2.line(im, tuple(int(v) for v in q[0, :2]), tuple(int(v) for v in q[1, :2]), wt if i % 5 < 3 else c, max(3, int(cam.f / q[0, 2] * g.uniform(.16, .34) * k)), cv2.LINE_AA)
    r = np.random.default_rng(3)
    for i in range(22):
        u = (r.random() + t * 1.7) % 1; a = r.uniform(-.6, 1.); p = at + V3(d * (3.6 + 3.4 * u * (1 + a)) * k, (1.2 + r.uniform(4, 9) * u - 9 * u * u) * k, (3 + r.uniform(-2, 2)) * k); q = cam.proj(p[None])[0]; p[1] > G and water_drop(im, q, r.uniform(.10, .26) * k * cam.f / q[2], c)
    return im
def ribbon(im, cam, P, t, u=1., col="#ffe9b0", w=.34, tw=17.):
    """A song you can see: two strands of light that wind round each other along a path."""
    P = catmull(np.asarray(P, float), 16); n = len(P); q = cam.proj(P); m = np.zeros((H // 2, W // 2), np.float32); s = np.linspace(0, 1, n); e = max(2, int(n * np.clip(u, 0, 1))); im = np.ascontiguousarray(im).astype(np.float32); d = np.gradient(q[:, :2], axis=0); nn = np.c_[-d[:, 1], d[:, 0]] / (np.linalg.norm(d, axis=1)[:, None] + 1e-6); c = np.array(bgr(col), np.float32) / 255
    for sg in (-1, 1):
        k = cam.f / np.maximum(q[:, 2], 1); L = q[:, :2] + nn * (sg * np.sin(s * tw - t * 5) * .62 * np.sin(np.pi * np.clip(s * 1.04, 0, 1)) ** .6)[:, None] * k[:, None]; wd = w * k * (.25 + .75 * np.abs(np.cos(s * tw - t * 5 + .5))) * np.clip(s * 9, .15, 1) * np.clip((e / n - s) * 9 + .15, .1, 1) * .5; A = np.r_[L[:e] + nn[:e] * wd[:e, None], (L[:e] - nn[:e] * wd[:e, None])[::-1]]
        cv2.fillPoly(m, [np.round(A / 2 * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); cv2.fillPoly(im, [np.round(A * 16).astype(np.int32)], tuple(map(float, c)), cv2.LINE_AA, 4); cv2.polylines(im, [np.round(A * 16).astype(np.int32)], True, tuple(map(float, c * [.35, .5, .75])), 3, cv2.LINE_AA, 4)
    g = cv2.resize(cv2.GaussianBlur(m, (0, 0), 16), (W, H))[..., None]; return np.clip(im + g * .55 * c * [.5, .8, 1.], 0, 1)
def bolt(im, x, y0, y1, seed=1, al=1., w=9., x1=None):
    """A drawn fork of lightning with its glow, from (x, y0) down to y1 (at x1, if given)."""
    if al <= .02: return im
    r = np.random.default_rng(seed); lay = np.zeros((H, W), np.float32)
    def go(x, y, ye, w, dep, xe=None):
        P = [(x, y)]
        while y < ye: s = r.uniform(45, 105); x += r.normal(0, 40) + (0 if xe is None else (xe - x) * min(1, s / max(40., ye - y)) * .8); y += s; P.append((x, y)); (dep < 2 and y < ye - 40 and r.random() < .33) and go(x, y, y + r.uniform(120, 330), w * .5, dep + 1)
        if xe is not None: P[-1] = (xe, ye)
        n = len(P); q = np.array(P, float); ww = w * np.linspace(1, .35, n); d = np.gradient(q, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1); nn /= np.hypot(*nn.T)[:, None] + 1e-9; [cv2.line(lay, tuple(int(v * 8) for v in q[i]), tuple(int(v * 8) for v in q[i + 1]), 1., max(1, int(round(2 * ww[i]))), cv2.LINE_AA, 3) for i in range(n - 1)]
    go(x, y0, y1, w, 0, x1); g = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 6, H // 6), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H)); a = np.clip(lay + g * 1.6, 0, 1)[..., None] * al; return im * (1 - a) + np.array([1., .95, .88], np.float32) * a
def fish(c, d, k=1., bend=0., up=Y):
    """A river fish. c: its middle, d: the way it swims."""
    c = np.asarray(c, float); F = frame_of(d, up); f = lambda a, b, z: c + F @ V3(a, b, z) * k; q = [(bend * .5, 0, -1.5), (bend * .15, 0, -.9), (0, 0, 0), (0, 0, .8), (bend * .1, -.05, 1.45)]; b = loft(catmull(np.array([f(*p) for p in q]), 4), np.interp(np.linspace(0, 1, 17), [0, .3, .6, .9, 1], [.05, .22, .30, .20, .05]) * k, np.interp(np.linspace(0, 1, 17), [0, .3, .6, .9, 1], [.12, .42, .58, .34, .08]) * k, "granite", 20, up=F @ Y); b.paint = lambda a: np.where(np.abs(a[:, 1] - 2.62 * k) < .05 * k, ID["ink"], np.where(np.sin(a[:, 1] * 11 / k) * np.sin(a[:, 0] * 44) > .5, ID["granite_d"], ID["dewc"])) ; b.edges = [ID["granite_d"]]
    return [b, loft([f(bend * .5, 0, -1.45), f(bend * .9, 0, -2.0), f(bend * 1.3, 0, -2.5)], np.array([.05, .05, .02]) * k, np.array([.14, .55, .85]) * k, "granite_d", 12, up=F @ Y), loft([f(0, .45, .3), f(0, .85, -.1), f(0, .95, -.5)], np.array([.04, .03, .01]) * k, np.array([.3, .3, .1]) * k, "granite_d", 8, up=F @ Z)]
def birds(im, cam, t, n=7, seed=2, at=(0, 60, -400), col=(.16, .20, .24)):
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n): u = r.random(4); p = np.asarray(at, float) + V3((u[0] - .5) * 130 + 26 * t, (u[1] - .5) * 46 + 3 * math.sin(t + i), 60 * u[2]); q = cam.proj(p[None])[0]; s = 7. * (.7 + .6 * u[3]) * cam.f / q[2]; f = .55 * math.sin(t * 11 + i * 2); P = catmull(np.array([(-1, -f), (-.45, -.32 - .3 * f), (0, 0), (.45, -.32 - .3 * f), (1, -f)]), 5) * s + q[:2]; cv2.polylines(im, [np.round(P * 16).astype(np.int32)], False, col, 5, cv2.LINE_AA, 4)
    return im
def glint(im, cam, at, amt, r=1.2, col="#fff4d0", rot_=0.):
    """A four-pointed flash of light."""
    if amt <= .02: return im
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(at, float)[None])[0]; p = cam.f / q[2] * r * amt; th = np.arange(8) * math.pi / 4 + rot_; R_ = np.where(np.arange(8) % 2 == 0, 1., .13); P = q[:2] + np.c_[np.cos(th), np.sin(th)] * (R_ * p)[:, None]; m = np.zeros((H // 4, W // 4), np.float32); cv2.circle(m, (int(q[0] / 4), int(q[1] / 4)), max(1, int(p * .30 / 4)), 1., -1); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), max(1, p * .16 / 4)), (W, H))[..., None]; im = np.clip(im + m * .8, 0, 1); cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], tuple(float(v) / 255 for v in bgr(col)), cv2.LINE_AA, 4); return im
