"""Things: Sango's double axe and his charm, thrones, drums, and drawn effects: lightning, storm clouds, fire and rain."""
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
def axe(h, d, f, k=1.):
    """A small axe: a bent wooden handle with an iron blade set in its head. d: along the handle, f: the way the edge looks."""
    h = np.asarray(h, float); d = nrm(np.asarray(d, float)); f = nrm(np.asarray(f, float) - d * float(np.dot(f, d))); e = h + d * 2.0 * k
    return [tube([h - d * .8 * k, h + d * .6 * k, e], [.12 * k, .11 * k, .15 * k], "stock_l", "spear", 10), loft([e - f * .55 * k, e, e + f * .55 * k], .24 * k, .24 * k, "stock", 12, up=d), loft([e + f * .4 * k, e + f * .9 * k, e + f * 1.5 * k, e + f * 1.62 * k], np.array([.10, .10, .06, .02]) * k, np.array([.22, .34, .66, .70]) * k, "iron_l", 14, up=d)]
def clods(im, cam, at, t, n=20, seed=1, v=12., k=1., up=1., cols=("#6a4430", "#93654a", "#3f2620")):
    """Lumps of earth thrown up, t seconds ago."""
    if t < 0 or t > 1.6: return im
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        a = r.uniform(0, 6.28); s = r.uniform(.3, 1.); p = np.asarray(at, float) + V3(math.cos(a) * v * .45 * s * t, v * up * r.uniform(.6, 1.2) * t - 24 * t * t, math.sin(a) * v * .3 * s * t); q = cam.proj(p[None])[0]
        if q[2] < 2 or p[1] < G - .2: continue
        w = r.uniform(.14, .42) * k * cam.f / q[2]; b = blob(q[:2], w, i, 11, .3); P = np.round(b * 16).astype(np.int32); cv2.polylines(im, [P], True, (.06, .05, .07), max(3, int(w * .30)), cv2.LINE_AA, 4); cv2.fillPoly(im, [P], tuple(float(z) / 255 for z in bgr(cols[i % 3])), cv2.LINE_AA, 4)
    return im
def stool(x, z, h=4.4, r=2.3, yaw=0., col="stock", trim="ochrey"):
    """A round carved seat on a ring of legs."""
    at = V3(x, G, z); s = lathe([(0, h - .9), (r * .8, h - .9), (r, h - .55), (r * 1.02, h - .1), (r * .9, h), (0, h - .18)], col, at, n=44); s.paint = lambda a: np.where((a[:, 2] < .93) & (np.abs(((np.arctan2(a[:, 0], a[:, 1]) / math.pi * 9) % 1) - .5) < .26), ID[trim], ID[col]); s.edges = [ID[trim]]
    return [lathe([(0, 0), (r * .86, 0), (r * .88, .45), (r * .7, .6), (0, .6)], col, at, n=40), s] + [tube([at + V3(math.sin(q) * r * .72, .5, math.cos(q) * r * .72), at + V3(math.sin(q) * r * .50, h * .5, math.cos(q) * r * .50), at + V3(math.sin(q) * r * .74, h - .7, math.cos(q) * r * .74)], [.30, .24, .30], col + "_d", n=9) for q in np.linspace(math.radians(yaw), math.radians(yaw) + 2 * math.pi, 7)[:-1]]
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
def birds(im, cam, t, n=7, seed=2, at=(0, 60, -400), col=(.16, .20, .24)):
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n): u = r.random(4); p = np.asarray(at, float) + V3((u[0] - .5) * 130 + 26 * t, (u[1] - .5) * 46 + 3 * math.sin(t + i), 60 * u[2]); q = cam.proj(p[None])[0]; s = 7. * (.7 + .6 * u[3]) * cam.f / q[2]; f = .55 * math.sin(t * 11 + i * 2); P = catmull(np.array([(-1, -f), (-.45, -.32 - .3 * f), (0, 0), (.45, -.32 - .3 * f), (1, -f)]), 5) * s + q[:2]; cv2.polylines(im, [np.round(P * 16).astype(np.int32)], False, col, 5, cv2.LINE_AA, 4)
    return im
def glint(im, cam, at, amt, r=1.2, col="#fff4d0", rot_=0.):
    """A four-pointed flash of light."""
    if amt <= .02: return im
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(at, float)[None])[0]; p = cam.f / q[2] * r * amt; th = np.arange(8) * math.pi / 4 + rot_; R_ = np.where(np.arange(8) % 2 == 0, 1., .13); P = q[:2] + np.c_[np.cos(th), np.sin(th)] * (R_ * p)[:, None]; m = np.zeros((H // 4, W // 4), np.float32); cv2.circle(m, (int(q[0] / 4), int(q[1] / 4)), max(1, int(p * .30 / 4)), 1., -1); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), max(1, p * .16 / 4)), (W, H))[..., None]; im = np.clip(im + m * .8, 0, 1); cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], tuple(float(v) / 255 for v in bgr(col)), cv2.LINE_AA, 4); return im

# ---------------------------------------------------------------- bows and arrows
def bow(c, R, pull=0., L=17., arrow=True, tail=0., head=True):
    """A long bow. c: the grip. R: columns are (side, along the limbs, where it points). pull: how far the string is drawn. Returns the meshes and the nock."""
    c, R = np.asarray(c, float), np.asarray(R, float); f = lambda p: c + R @ np.asarray(p, float); h = L / 2; bend = 1.0 + .16 * pull; y1 = h * (1 - .018 * pull); tipz = -1.5 * bend; P = [f((0, sg * y1 * u, -1.5 * bend * u ** 2.0 + (.35 * math.exp(-((u - 1) / .07) ** 2)))) for sg, us in ((-1, np.linspace(1, 0, 14)), (1, np.linspace(0, 1, 14)[1:])) for u in us]; n = len(P); u = np.abs(np.linspace(-1, 1, n))
    b = tube(P, .27 - .15 * u ** 1.5, "stock", "spear", 12); b.A = np.c_[np.repeat(u, 12)[:len(b.V)] if len(b.V) == 12 * n else np.r_[np.repeat(u, 12), np.ones(len(b.V) - 12 * n)], np.zeros((len(b.V), 2))]; b.paint = lambda a: np.where(a[:, 0] < .085, ID["red_"], np.where((np.abs(a[:, 0] - .52) < .02) | (np.abs(a[:, 0] - .60) < .02) | (a[:, 0] > .965), ID["stock_l"], ID["stock"])); b.edges = [ID["red_"], ID["stock_l"]]
    nk = f((0, 0, tipz - .25 - pull)); t0, t1 = f((0, -y1, tipz + .3)), f((0, y1, tipz + .3)); s = tube([t0, lerp(t0, nk, .5), nk, lerp(nk, t1, .5), t1], .045, "string", "spear", 6); o = [b, s]
    if arrow: o += arrow_(nk, R[:, 2], 9.6)
    return o, nk
def arrow_(nk, d, L=9.6):
    """nk: the notch. A cane shaft, three feathers and an iron head."""
    d = nrm(np.asarray(d, float)); a = nrm(np.cross(d, Y if abs(d[1]) < .9 else X)); u = np.cross(a, d); sh = tube([nk, nk + d * L * .5, nk + d * L], .085, "rope", "spear", 8); o = [sh]; e = nk + d * L
    hd = loft([e - d * .15, e + d * .10, e + d * .45, e + d * 1.25], [.09, .16, .34, .01], [.07, .08, .07, .01], "iron_l", 10, up=u); o.append(hd)
    for an in (90, 210, 330): w = a * math.cos(math.radians(an)) + u * math.sin(math.radians(an)); o.append(loft([nk + d * .30 + w * .08, nk + d * .55 + w * .17, nk + d * 1.15 + w * .14, nk + d * 1.4 + w * .06], [.02, .025, .025, .01], [.03, .13, .10, .02], "birdw", 8, up=w))
    return o

# ---------------------------------------------------------------- the white rooster (the hen of Kintu and Nambi, in new feathers)
def plump(P, rx, ry, col, n=30, k=6, up=None, **kw):
    """A loft whose outline is rounded off between the points given."""
    M = catmull(np.c_[np.asarray(P, float), np.broadcast_to(rx, (len(P),)), np.broadcast_to(ry, (len(P),))], k); return loft(M[:, :3], np.maximum(M[:, 3], .008), np.maximum(M[:, 4], .008), col, n, **(dict(up=up) if up is not None else {}), **kw)
def scales(across, h, light, dark, w=.075):
    """Paint: feathers as rows of small scallops."""
    def f(a):
        r = np.floor(a[:, 1] / h); fy = a[:, 1] / h - r; fx = (a[:, 0] * across + .5 * (r % 2)) % 1; y = .22 + .62 * (1 - (2 * fx - 1) ** 2); return np.where(np.abs(fy - y) < w, ID[dark], ID[light])
    return f
class Rooster(Obj):
    """A hen (or, with chick=True, a chick) at a point on the ground, looking along yaw (0 = +z). Units: 10 cm.
    stride: distance walked, moves legs and head. peck: 0..1 thrusts the head forward and down. flap: 0..1 spreads the wings; beat: their phase. lift: height off the ground. tilt: nose up."""
    def __init__(s, x=0., z=0., yaw=0., t=0., stride=0., peck=0., flap=0., beat=0., lift=0., tilt=0., k=1., chick=False, look=0., gape=0., puff=0., reach=(0, 0, 0), seed=0, spur=1., **kw):
        R0 = rot(Y, yaw); at = V3(x, G + lift, z); hip = V3(0, 1.75, -.1); Rb = rot(X, -tilt); w0 = lambda p: at + (np.atleast_2d(np.asarray(p, float)) * k) @ R0.T; body_ = lambda p: (np.atleast_2d(np.asarray(p, float)) - hip) @ Rb.T + hip; w = lambda p: w0(body_(p)); one = lambda f, p: f(p)[0]
        ph = stride * 2.1 / k; bob = .10 * abs(math.sin(ph)); ms = []; c = dict(body="chick", dark="chick_d", tail="chick_d", breast="chick") if chick else dict(body="henc", dark="henc_d", tail="hent", breast="hencl"); s.eyes = []
        def add(m, f=w): m.V = f(m.V); ms.append(m)
        if chick: add(loft([(0, 1.5 + bob, -1.35), (0, 1.55 + bob, -1.0), (0, 1.6 + bob, -.2), (0, 1.75 + bob, .6), (0, 1.9 + bob, 1.05)], [.15, .75, 1.05, .85, .2], [.12, .70, .95, .85, .2], "chick", 26))
        else:
            b = plump([(0, 3.1 + bob, -2.3), (0, 2.95 + bob, -1.7), (0, 2.6 + bob, -.6), (0, 2.5 + bob, .5), (0, 2.8 + bob, 1.35), (0, 3.2 + bob, 1.75)], np.array([.25, .85, 1.30, 1.34, .95, .35]) * (1 + .22 * puff), np.array([.22, .75, 1.20, 1.28, 1.05, .35]) * (1 + .18 * puff), "henc", 40)
            b.paint = scales(13, .62, "henc", "henc_d"); b.edges = []; add(b)
            for i, (el, ln, sx, cl) in enumerate(((4, 2.3, .28, "hent"), (18, 2.9, -.24, "hent"), (33, 3.5, .22, "henc"), (48, 4.2, -.18, "hent"), (62, 4.8, .14, "henc"), (76, 5.0, -.08, "hent"), (90, 4.6, .04, "henc"))):       # the tail: sickles rising and curling over
                e_ = math.radians(el + 10 * flap + 3 * math.sin(t * 2.2 + i)); d = V3(sx, math.sin(e_), -math.cos(e_)); dn = V3(0, -math.cos(e_) * .5 - .5, -math.sin(e_) * .9); q = V3(sx * .6, 3.05 + bob + .10 * i, -1.55 + .05 * i); T_ = [q, q + d * ln * .34, q + d * ln * .66 + dn * ln * .07, q + d * ln * .88 + dn * ln * .24, q + d * ln * .95 + dn * ln * .50]; f_ = plump(T_, [.08, .11, .12, .10, .03], [.20, .40, .44, .34, .04], cl, 12, 6, up=X); f_.name = "hat%d" % i; add(f_)
            for sg in (-1, 1):                                    # wings: folded flat, or beating
                fa = flap * (52 + 46 * math.sin(beat)); P = [(0, .05, 1.05), (.02, .02, .75), (.03, .02, .1), (.03, .0, -.75), (.0, .10, -1.6 - .5 * flap), (0, .22, -2.15 - .8 * flap)]; g = plump(P, np.array([.05, .15, .19, .16, .09, .015]), np.array([.12, .55, .80, .74, .42, .05]) * (1 + .7 * flap), "henc", 26); g.paint = lambda a, sc=scales(9, .52, "hencl", "henc_d", .10): np.where(a[:, 1] > 1.75, np.where(((a[:, 0] * 11) % 1) < .16, ID["henc_d"], ID["hent"]), sc(a)); g.edges = [ID["hent"]]
                V = g.V + [0, -.30 - .5 * flap, 0]; g.V = V @ rot(Z, sg * fa).T + [sg * (1.24 + .1 * puff), 3.05 + bob + .25 * flap, .1]; add(g)
        nod = .16 * math.sin(ph * 2); nb = V3(0, 3.15 + bob, 1.35) if not chick else V3(0, 2.0 + bob, .7); hd0 = V3(0, 4.75 + bob, 2.15 + nod) if not chick else V3(0, 2.75 + bob, 1.0 + nod * .6); hdp = V3(0, 2.6, 4.3) if not chick else V3(0, 1.0, 2.0); hd = lerp(hd0, hdp, peck) + np.asarray(reach, float); dirh = nrm(lerp((math.sin(math.radians(look)), 0, math.cos(math.radians(look))), (0, -.75, 1), peck)); mid = lerp(nb, hd, .5) + V3(0, .0, -.12) + V3(0, .25, .1) * peck
        if not chick:
            nk = loft(catmull(np.array([nb - V3(0, .3, .35), nb, mid, hd - dirh * .15]), 4), np.interp(np.linspace(0, 1, 13), [0, .3, .7, 1], [.92, .78, .50, .44]) * (1 + .5 * puff), np.interp(np.linspace(0, 1, 13), [0, .3, .7, 1], [.92, .80, .52, .46]) * (1 + .5 * puff), "hencl", 26, up=Z); nk.paint = lambda a: np.where(np.abs(((a[:, 0] * 13 + .5 * (np.floor(a[:, 1] / .55) % 2)) % 1) - .5) < .055 * ((a[:, 1] / .55) % 1 > .25), ID["henc_d"], ID["hencl"]); nk.edges = []; add(nk)
        r = .50 if not chick else .66; Rh = frame_of(dirh); H_ = lambda p: hd + Rh @ np.asarray(p, float); add(plump([H_((0, -.02, -r * 1.02)), H_((0, .02, -r * .7)), H_((0, .04, 0)), H_((0, 0, r * .72)), H_((0, -.05, r * 1.02))], np.array([.1, .68, 1., .66, .12]) * r, np.array([.1, .72, 1., .70, .12]) * r, "hencl" if not chick else "chick", 24, up=Rh[:, 1]))
        bl = .62 if not chick else .34
        for sg, op in ((1, gape * .30), (-1, -gape * .42)): e = V3(0, op * .5, 1) ; add(loft([H_((0, .04 * sg - .04, r * .70)), H_((0, .03 * sg - .04 + op * .3, r * .70 + bl * .55)), H_((0, -.08 + op * .62 - (.06 if sg > 0 else 0), r * .70 + bl))], [.20 * r / .5, .13 * r / .5, .015], [.12 * r / .5, .08 * r / .5, .012], "beak", 12, up=Rh[:, 1]))
        if not chick:
            for j_, (z0, h_) in enumerate(((.42, .62), (.20, .95), (-.04, 1.12), (-.28, 1.0), (-.50, .72))): cb = plump([H_((0, r * .55, z0)), H_((0, r * (.80 + h_ * .35), z0 + .02)), H_((0, r * (.80 + h_ * .80), z0 - .06)), H_((0, r * (.80 + h_ * 1.1), z0 - .16))], [.09, .10, .08, .02], [.19, .20, .13, .02], "comb", 12, up=X); cb.name = "comb"; add(cb)
            for sg in (-1, 1): add(plump([H_((sg * .10, -r * .50, .34)), H_((sg * .13, -r * .95, .38)), H_((sg * .13, -r * 1.45, .40)), H_((sg * .12, -r * 1.85, .38))], [.07, .14, .15, .03], [.10, .20, .22, .04], "comb", 14, up=X))
        s.eyes = [(one(w, H_((sg * r * .93, .12 * r, r * .30))), R0 @ Rb @ Rh @ V3(sg, .1, .25), .17 if not chick else .15) for sg in (-1, 1)]
        for sg in (-1, 1):                                       # legs: stride keeps the feet moving under the body
            q = math.sin(ph + (0 if sg > 0 else math.pi)); up = max(0, math.cos(ph + (0 if sg > 0 else math.pi))); L = 1.75 if not chick else .95; f = V3(sg * (.55 if not chick else .42), .10 + .55 * up * (stride != 0) + (.5 * lift if lift > .3 else 0) * 0, .75 * q * (stride != 0) + .15); hipj = one(body_, V3(sg * (.55 if not chick else .42), 1.9 if not chick else 1.0, -.05)); kn = lerp(hipj, f, .5) + V3(0, .05, -.30)
            add(tube([hipj, kn, f], np.array([.16, .11, .10]) * (1 if not chick else .8), "beak", n=8), w0); sp0 = lerp(kn, f, .55); add(loft([sp0, sp0 + V3(sg * .03, .04, -.34) * spur, sp0 + V3(sg * .05, .22, -.66) * spur, sp0 + V3(sg * .05, .48, -.86) * spur], [.13, .11, .07, .01], [.13, .11, .07, .01], "bone", 12), w0); s.spur = one(w0, sp0 + V3(sg * .05, .40, -.80) * spur)
            for a_ in (-32, 0, 32, 180): d = V3(math.sin(math.radians(a_)), -.05, math.cos(math.radians(a_))) * (.70 if a_ != 180 else .35) * (1 if not chick else .6); add(tube([f, f + d * .6 + V3(0, .06, 0), f + d], np.array([.09, .07, .03]) * (1 if not chick else .8), "beak", n=7), w0)
        s.k_ = k; super().__init__(ms, at=at + V3(0, 2.5 * k, 0), marks=s.mk, **kw)
    def mk(s, cv, cam, W0, ppu):
        for p, n, r in s.eyes:
            v = nrm(cam.pos - p); f = float(np.dot(nrm(n), v))
            if f < .12: continue
            q = cam.proj(p[None])[0]; R = r * s.k_ * cam.f / q[2]; th = np.linspace(0, 2 * math.pi, 18, endpoint=False); e = lambda a, b=0, c=0: q[:2] + np.c_[np.cos(th) * a * R * max(.45, f), np.sin(th) * a * R] + [b * R, c * R]
            cv.poly(e(1.25), INKC); cv.poly(e(1.), C["gild"] if s.k_ > .6 else INKC); cv.poly(e(.62), INKC); cv.poly(e(.20, -.18, -.22), C["white"])

# ---------------------------------------------------------------- the iron rod
def rodpath(p0, d, L=14., bend=0., side=(1, 0, 0), n=17):
    """Points along the rod: from p0, starting along d, curving towards `side`. bend: how many degrees it turns from end to end."""
    d = nrm(np.asarray(d, float)); sd = np.asarray(side, float); sd = nrm(sd - d * float(sd @ d)); P = [np.asarray(p0, float)]; ds = L / (n - 1)
    for i in range(n - 1): a = math.radians(bend) * (i + .5) / (n - 1); P.append(P[-1] + (d * math.cos(a) + sd * math.sin(a)) * ds)
    return np.array(P)
def rod(P, r=.34):
    """A smith's bar: dark iron with the hammer marks showing."""
    n = 14; k = len(P); m = tube(P, r, "iron_", "spear", n); m.A = np.c_[np.tile(np.arange(n) / n, k + 2)[:len(m.V)], np.repeat(np.arange(k + 2), n)[:len(m.V)], np.zeros(len(m.V))]
    def pt(a): u, v = a[:, 0] * 7, a[:, 1] * 1.7; f = np.floor(u); g = (v + .37 * f) % 1; w = np.sin(f * 12.9 + np.floor(v + .37 * f) * 78.2); return np.where((np.abs((u % 1) - .5) < .30) & (g < .26) & (w > .55), ID["iron_ll"], np.where((np.abs((u % 1) - .5) < .26) & (g > .5) & (g < .7) & (w < -.60), ID["iron_dd"], ID["iron_"]))
    m.paint = pt; m.edges = []; return [m]

# ---------------------------------------------------------------- the baobab, whole
def bough(c, r, R=np.eye(3), sd=0.):
    """A clump of leaves: lumpy at the edge, lit on top, with leaf marks."""
    n = 20; p = np.linspace(-math.pi / 2, math.pi / 2, 12); m = lathe([(max(1e-3, math.cos(a)), math.sin(a)) for a in p], "leaf", n=n); V = m.V.copy(); an = np.arctan2(V[:, 0], V[:, 2]); el = np.arcsin(np.clip(V[:, 1], -1, 1)); V = V * (1 + .13 * np.sin(5 * an + sd) * np.cos(3 * el + sd) + .07 * np.sin(9 * an + 5 * el + 2 * sd))[:, None]; m.A = V.copy(); m.V = (V * r * [1.35, .72, 1.2]) @ np.asarray(R).T + np.asarray(c, float)
    def pt(a): u, v = np.arctan2(a[:, 0], a[:, 2]) * 3.2 + sd, a[:, 1] * 4.2; f = np.floor(v); g = ((u + .5 * (f % 2) + .8 * np.sin(f * 7 + sd)) % 1) - .5; q = (v % 1) - .5; w = np.sin(np.floor(u + .5 * (f % 2)) * 12.9 + f * 78.2 + sd); mk = (np.abs(q + 1.3 * np.abs(g) - .1) < .13) & (np.abs(g) < .24) & (w > -.1); return np.where(mk, np.where(a[:, 1] > -.05, ID["leaf_l"], ID["leaf_d"]), np.where(a[:, 1] < -.38, ID["leaf_d"], ID["leaf"]))
    m.paint = pt; m.edges = [ID["leaf_d"]]; return m
def baobab(at=(0, G, 0), R=np.eye(3), k=1., seed=1, roots=0., shake=0., t=0.):
    """A young baobab that can be pulled out of the ground. About 26 high at k=1. roots: drawn when it is out."""
    r = np.random.default_rng(seed); at = np.asarray(at, float); w = lambda p: at + R @ (np.asarray(p, float) * k); o = []; ys = np.array([0, 1.2, 3.5, 7, 10.5, 13, 14.6]); rr = np.array([3.9, 3.3, 3.0, 3.1, 2.75, 2.2, 1.5]); tr = loft([w((.25 * math.sin(y * .5), y, 0)) for y in ys], rr * k, rr * k * .94, "bark", 40, up=R @ X); tr.paint = lambda a: np.where(np.abs(((a[:, 0] * 9 + .10 * np.sin(a[:, 1] / k * .7 + a[:, 0] * 20)) % 1) - .5) < .055, ID["bark_d"], np.where(np.abs(((a[:, 0] * 9 + .28 + .10 * np.sin(a[:, 1] / k * .7 + a[:, 0] * 20)) % 1) - .5) < .05, ID["bark_l"], ID["bark"])); tr.edges = [ID["bark_d"]]; o.append(tr); tips = []
    for i in range(7):
        an = 2 * math.pi * i / 7 + r.uniform(-.2, .2); el = r.uniform(.5, 1.0); d = V3(math.cos(an) * math.cos(el), math.sin(el), math.sin(an) * math.cos(el)); p0 = V3(0, 13.0, 0) + d * .8; L = r.uniform(6., 8.5); p1 = p0 + d * L * .5 + V3(0, .3, 0); p2 = p0 + d * L + V3(0, 1.0, 0); o.append(tube([w(p0), w(p1), w(p2)], np.array([.95, .60, .32]) * k, "bark", n=12))
        for sg in (-1, 1): e = p2 + nrm(d + V3(-d[2], .55, d[0]) * sg * .6) * r.uniform(2.6, 3.8); q = p1 + (p2 - p1) * .8; o.append(tube([w(q), w(lerp(q, e, .5) + V3(0, .25, 0)), w(e)], np.array([.34, .24, .12]) * k, "bark", n=9)); tips.append(e)
    for i, e in enumerate(tips):
        for j in range(5): c = e + V3(r.normal(0, 1.25), r.normal(.3, .55), r.normal(0, 1.25)) + V3(0, .25 * shake * math.sin(t * 31 + i + j), 0); q = r.uniform(.85, 1.4); o.append(bough(w(c), q * k, R, r.uniform(0, 9)))
    if roots:
        for i in range(11): an = 2 * math.pi * i / 11 + r.uniform(-.2, .2); L = r.uniform(4, 7.5) * float(roots); d = V3(math.cos(an), 0, math.sin(an)); p0 = d * 2.6 + V3(0, .7, 0); o.append(tube([w(p0), w(p0 + d * L * .32 + V3(0, (-1.0 - .6 * r.random()) * roots, 0)), w(p0 + d * L * .62 + V3(r.normal(0, .8), (-2.6 - r.random()) * roots, r.normal(0, .8))), w(p0 + d * L * .80 + V3(r.normal(0, 1.4), (-4.4 - 1.6 * r.random()) * roots, r.normal(0, 1.4)))], np.array([1.0, .62, .34, .06]) * k, "rootc", n=10))
        o.append(ball(w((0, .1, 0)), 3.5 * k, "soil", (.72, .30, .72), R, dark="soil_d", f=5.))
    return o
def leaf_(p, d, n, L=1.1, w=.34, col="leaf"): """One leaflet."""; d, n = nrm(np.asarray(d, float)), nrm(np.asarray(n, float)); p = np.asarray(p, float); return loft([p, p + d * L * .35, p + d * L * .7, p + d * L], [.02, w, w * .8, .01], [.02, .035, .03, .01], col, 10, up=n)
def sprig(p, d, up=Y, k=1., n=5, seed=0):
    """A baobab leaf: five leaflets like the fingers of a hand, on a stalk."""
    d = nrm(np.asarray(d, float)); s = nrm(np.cross(d, up)); u = np.cross(s, d); p = np.asarray(p, float); e = p + d * 1.0 * k; return [tube([p, e], .06 * k, "leaf_d", "spear", 6)] + [leaf_(e, d * math.cos(a) + s * math.sin(a), u, 1.25 * k, .30 * k, "leaf_l" if i % 2 else "leaf") for i, a in enumerate(np.radians(np.linspace(-78, 78, n)))]
def leafbasket(x, z, y=0., at=None, r=2.2, seed=0):
    """A basket heaped with leaves."""
    c = V3(x, G + y, z) if at is None else np.asarray(at, float); g = np.random.default_rng(seed); o = [basket(x, z, r, 2.0, y, c)]
    for i in range(22): a = g.uniform(0, 6.28); q = r * .80 * math.sqrt(g.random()); d = V3(math.cos(a) * .9, g.uniform(.25, 1.0), math.sin(a) * .9); o += sprig(c + V3(math.cos(a) * q * .6, 1.55 + .35 * g.random(), math.sin(a) * q * .6), d, Y, .82, 5, i)
    return o
def falling(im, cam, t, n=16, at=(0, 6, 0), spread=(16, 14, 10), seed=3, col="#6f9a3f", dark="#37592c", v=2.6, k=1.):
    """Loose leaves drifting down."""
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(6); y = (u[1] - t * v / spread[1] * (.7 + .6 * u[3])) % 1; p = np.asarray(at, float) + V3((u[0] - .5) * spread[0] + .8 * math.sin(t * 2.2 + 6 * u[4]), (y - .5) * spread[1], (u[2] - .5) * spread[2]); q = cam.proj(p[None])[0]
        if q[2] < 3: continue
        s = .55 * k * cam.f / q[2]; an = t * (1.5 + 2 * u[5]) + 6 * u[4]; w_ = .30 + .22 * math.sin(t * 5 + 9 * u[0]); th = np.linspace(0, 2 * math.pi, 15)[:-1]; L = np.c_[np.cos(th) * s, np.sin(th) * s * w_ * np.abs(np.sin(th / 2 + .3)) ** .3]; R_ = np.array([[math.cos(an), -math.sin(an)], [math.sin(an), math.cos(an)]]); P = np.round((q[:2] + L @ R_.T) * 16).astype(np.int32); cv2.polylines(im, [P], True, (.07, .06, .07), max(2, int(s * .16)), cv2.LINE_AA, 4); cv2.fillPoly(im, [P], tuple(float(z) / 255 for z in bgr(col if i % 3 else dark)), cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- the spur of a white rooster
def spurhead(e, d, u, k=1.): """The spur, bound to the end of an arrow."""; return [loft([e - d * .1, e + d * .5 * k, e + (d * 1.05 + u * .10) * k, e + (d * 1.55 + u * .34) * k], np.array([.17, .19, .13, .01]) * k, np.array([.17, .19, .13, .01]) * k, "bone", 14, up=u), lathe([(.13 * k, 0), (.20 * k, .06 * k), (.20 * k, .42 * k), (.13 * k, .48 * k)], "red_", e - d * .42 * k, n=14, R=_up(d))]
def spurarrow(nk, d, L=9.6, up=Y):
    o = arrow_(nk, d, L); d = nrm(np.asarray(d, float)); u = nrm(np.asarray(up, float) - d * float(np.asarray(up, float) @ d)); del o[1]; return o[:1] + spurhead(np.asarray(nk, float) + d * L, d, u, 1.15) + o[1:]
def quiver(p, k=1., t=0.):
    """A leather case of arrows on his back."""
    F = p.Rg["spine01"] if "spine01" in p.Rg else p.Rg["root"]; nk = p.P["neck01"]; c = nk + F @ V3(-.9, -3.4, -1.75) * k; d = nrm(F @ V3(.42, 1, -.06)); q = lathe([(0, 0), (.62 * k, 0), (.72 * k, 4.4 * k), (.80 * k, 4.6 * k), (.62 * k, 4.6 * k), (.5 * k, 3.6 * k)], "lea", c, n=26, R=_up(d)); q.paint = lambda a: np.where((np.abs(a[:, 2] - .30) < .03) | (np.abs(a[:, 2] - .80) < .03), ID["shell"], ID["lea"]); q.edges = [ID["shell"]]; o = [q]
    for i in range(5): a = i * 1.26; e = c + d * 4.2 * k + F @ V3(math.cos(a) * .32, 0, math.sin(a) * .32) * k; g = e + d * (1.7 + .3 * (i % 2)) * k; o += [tube([e, g], .07 * k, "rope", "spear", 6), loft([g - d * 1.0 * k, g - d * .6 * k, g], [.03, .05, .02], [.05, .26 * k, .05], "birdw" if i % 2 else "comb", 8, up=nrm(np.cross(d, Z)))]
    return o

# ---------------------------------------------------------------- the king's seat
def dais(x, z, w=17., d=10., steps=3, h=1.0):
    """Three broad steps of clay with a woven cloth on top."""
    o = []
    for i in range(steps): s = steps - 1 - i; b = box((x, G + h * (i + .5), z), (w + 3.4 * s, h, d + 3.0 * s), "clayc"); keepf = np.repeat(np.arange(6), 2); b.T = b.T[(keepf == 0) | (keepf == 4)]; b.mat = b.mat[:len(b.T)]; b.paint = lambda a: np.where((a[:, 2] < 1) & (np.abs(a[:, 1] - .82) < .06), ID["clayc_d"], ID["clayc"]); b.edges = [ID["clayc_d"]]; o.append(b)
    c = box((x, G + h * steps + .08, z), (w * .82, .16, d * .92), "red_"); c.paint = lambda a: np.where((np.abs(a[:, 0] - .5) > .45) | (np.abs(np.abs(a[:, 0] - .5) - .36) < .012), ID["gold"], ID["red_"]); c.edges = [ID["gold"]]; f = box((x, G + h * steps - .42, z + d * .47), (w * .82, 1.0, .12), "red_"); f.paint = lambda a: np.where((np.abs(a[:, 0] - .5) > .45) | (a[:, 1] < .22) | (np.abs(((a[:, 0] * 11) % 1) - .5) + np.abs(a[:, 1] - .6) < .20), ID["gold"], ID["red_"]); f.edges = [ID["gold"]]; return o + [c, f]
def seat(x, z, y=0., h=4.0, w=6.0, d=4.6):
    """A wide carved stool with a cushion."""
    c = V3(x, G + y, z); t = box(c + V3(0, h - .9, 0), (w, .8, d), "stock"); t.paint = lambda a: np.where((np.abs(a[:, 1] - .5) < .28) & (np.abs(((a[:, 0] * 9) % 1) - .5) < .26), ID["gold"], ID["stock"]); t.edges = [ID["gold"]]; q = loft([c + V3(-w * .47, h - .05, 0), c + V3(-w * .42, h + .05, 0), c + V3(0, h + .10, 0), c + V3(w * .42, h + .05, 0), c + V3(w * .47, h - .05, 0)], [d * .30, d * .46, d * .48, d * .46, d * .30], [.20, .52, .60, .52, .20], "ind", 24, sq=.6); q.paint = lambda a: np.where(np.abs(((a[:, 1] * .9) % 1) - .5) < .10, ID["gold"], ID["ind"]); q.edges = [ID["gold"]]; return [t, q] + [tube([c + V3(sx * w * .42, 0, sz * d * .36), c + V3(sx * w * .34, (h - 1.2) * .5, sz * d * .30), c + V3(sx * w * .42, h - 1.2, sz * d * .36)], [.42, .32, .42], "stock_d", n=10) for sx in (-1, 1) for sz in (-1, 1)]
def umbrella(x, z, h=26., r=9., t=0.):
    """The king's great silk umbrella with a golden bird on its top."""
    c = V3(x, G, z); sw = rot(Z, 1.5 * math.sin(t * 1.3)); f = lambda p: c + sw @ np.asarray(p, float); n = 48; prof = [(r, h - 4.2), (r * 1.02, h - 3.4), (r * .82, h - 1.5), (r * .5, h - .35), (.3, h)]; d = lathe(prof, "red_", (0, 0, 0), n=n); d.paint = lambda a: np.where(a[:, 2] < (h - 3.45 - 0) / h, ID["gold"], np.where((np.arctan2(a[:, 0], a[:, 1]) / math.pi * 4) % 1 < .5, ID["red_"], ID["cot"])); d.edges = [ID["gold"], ID["cot"]]; d.V = np.array([f(v) for v in d.V]); u = lathe([(r * .99, h - 4.1), (.3, h - .9)], "red_d", (0, 0, 0), n=n); u.V = np.array([f(v) for v in u.V]); u.T = u.T[:, ::-1]; b = f((0, h + .9, 0)); return [tube([f((0, 0, 0)), f((0, h, 0))], .24, "stock_l", "spear", 10), u, d, ball(b, .95, "gold", (.8, .8, 1.35), sw), ball(b + V3(0, .75, .95), .5, "gold", n=14), loft([b + V3(0, .75, 1.35), b + V3(0, .70, 1.9)], [.18, .01], [.18, .01], "gold_d", 10), loft([b + V3(0, .1, -.9), b + V3(0, .5, -2.0), b + V3(0, .9, -2.7)], [.5, .8, .1], [.2, .12, .03], "gold", 12)]

def bundle(c, k=1., col="qred", tie="qgold", yaw=0., seed=0):
    """Folded cloth tied with a cord."""
    R = rot(Y, yaw); c = np.asarray(c, float); o = []; cols = [col, "qcream", col + "_d" if col + "_d" in ID else col]
    for i in range(4): o.append(loft([c + R @ V3(-1.7 * k, (.30 + .52 * i) * k, 0), c + R @ V3(-1.55 * k, (.30 + .52 * i) * k, 0), c + R @ V3(1.55 * k, (.30 + .52 * i) * k, 0), c + R @ V3(1.7 * k, (.30 + .52 * i) * k, 0)], np.array([.8, 1.2, 1.2, .8]) * k, np.array([.12, .27, .27, .12]) * k, cols[(i + seed) % 2] if i % 2 else col, 18, sq=.6))
    o.append(tube([c + R @ (V3(math.cos(a) * 0, 1.05 + 1.12 * math.sin(a), 1.30 * math.cos(a)) * k) for a in np.linspace(0, 2 * math.pi, 18)], .10 * k, tie, n=7, cap=False)); return o
def sack(c, k=1., yaw=0., lean=0., col="sack", band="qred", peep=None):
    """A stuffed bag tied at the neck; peep: the colour of cloth that shows at its mouth."""
    R = rot(Y, yaw) @ rot(Z, lean); c = np.asarray(c, float); f = lambda *v: c + R @ (V3(*v) * k); b = plump([f(0, .05, 0), f(0, .35, 0), f(0, 1.6, 0), f(.05, 3.0, 0), f(0, 3.7, 0), f(0, 3.95, 0)], np.array([1.1, 1.75, 2.0, 1.45, .55, .42]) * k, np.array([.9, 1.4, 1.6, 1.2, .5, .4]) * k, col, 26, 5, up=R @ Z); b.paint = lambda a: np.where(np.abs((a[:, 1] / k) - 1.45) < .16, ID[band], ID[col]); b.edges = [ID[band]]; o = [b, tube([f(math.sin(a) * .52, 3.78, math.cos(a) * .48) for a in np.linspace(0, 6.283, 14)], .13 * k, "strap", n=7, cap=False), plump([f(0, 3.85, 0), f(0, 4.25, 0), f(0, 4.7, 0)], np.array([.42, .85, .75]) * k, np.array([.38, .6, .45]) * k, peep or col, 18, 4, up=R @ Z)]; return o
def nuts(P, r=.42, seed=1):
    """Kola nuts at the points P: rounded, two-lobed, red and cream."""
    g = np.random.default_rng(seed); o = []
    for i, p in enumerate(P): R = euler(*g.uniform(0, 360, 3)); b = ball(p, r * g.uniform(.85, 1.15), "kola" if g.random() < .68 else "kola_l", (1.15, .9, .95), R, n=12); b.quiet = None; o.append(b)
    return o
def heap(c, r, h, n, seed=1, size=.42): g = np.random.default_rng(seed); P = []; [P.append(np.asarray(c, float) + V3((q := r * math.sqrt(g.random())) * math.sin(a := g.uniform(0, 6.283)), h * (1 - (q / r) ** 1.6) + g.uniform(-.12, .12), q * math.cos(a))) for _ in range(n)]; return nuts(P, size, seed)
def brick(c, k=1., R=np.eye(3)): """A cone of sun-dried clay, as Hausa builders use them."""; f = lambda *v: np.asarray(c, float) + R @ (V3(*v) * k); return plump([f(0, 0, 0), f(0, .10, 0), f(0, .9, 0), f(0, 1.6, 0), f(0, 1.85, 0)], np.array([.70, .86, .66, .34, .05]) * k, np.array([.70, .86, .66, .34, .05]) * k, "clayb", 20, 4, up=R @ Z)
def rug(x, z, w=5., d=6., y=.06, col=("qred", "qgold", "qred_d")):
    """A woven mat lying on the ground."""
    b = box((x, G + y, z), (w, .10, d), col[0]); b.paint = lambda a: np.where(a[:, 2] != 4, ID[col[2]], np.where((np.abs(a[:, 0] - .5) > .44) | (np.abs(a[:, 1] - .5) > .45), ID[col[1]], np.where(np.abs(np.abs(a[:, 0] - .5) - .36) + 0 * a[:, 1] < .02, ID[col[1]], np.where((np.abs(((a[:, 1] * 5) % 1) - .5) + np.abs(a[:, 0] - .5) * 2.2 < .42), ID[col[2]], ID[col[0]])))); b.edges = [ID[c] for c in col[1:]]; return b

def campfire(x, z, k=1.): """Three logs and a ring of stones. The flame is drawn by flame()."""; c = V3(x, G, z); g = np.random.default_rng(5); return [tube([c + V3(math.cos(a) * 2.1, .25, math.sin(a) * 2.1) * k, c + V3(math.cos(a + 3.0) * .7, .95, math.sin(a + 3.0) * .7) * k], .34 * k, "bark_d", n=10) for a in (.3, 2.4, 4.5)] + [ball(c + V3(math.sin(q) * 2.7, .2, math.cos(q) * 2.7) * k, g.uniform(.5, .75) * k, "granite", (1.2, .75, 1.), n=12) for q in np.linspace(0, 6.28, 11)[:-1]]
def flame(im, cam, at, t, k=1., n=5, cup=0.):
    """Drawn tongues of flame with an ink edge."""
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(at, float)[None])[0]
    if q[2] < 2: return im
    s = cam.f / q[2] * k
    for col, z_, ln in (("#e2471f", 1., 1), ("#ff9a2e", .70, 0), ("#ffe07a", .38, 0)):
        for i in range(n):
            ph = i * 1.9; h = (2.6 + 1.1 * math.sin(t * 9 + ph) + .7 * math.sin(t * 15.7 + ph * 2)) * z_ * (1.25 - .22 * abs(i - (n - 1) / 2)); x0 = (i - (n - 1) / 2) * .62 * z_; wv = .34 * math.sin(t * 11 + ph); w = .58 * z_; P = catmull(np.array([(x0 - w, 0), (x0 - w * .9, h * .32), (x0 - w * .28 + wv * .5, h * .70), (x0 + wv, h), (x0 + w * .42 + wv * .4, h * .62), (x0 + w, h * .26), (x0 + w * .8, 0), (x0, 0)]), 5); X_ = (n - 1) * .31 + .6; P[:, 1] -= cup * np.sqrt(np.maximum(0, 1 - (P[:, 0] / X_) ** 2)) * np.exp(-1.3 * np.maximum(0, P[:, 1])); P = np.round((q[:2] + P * [s, -s]) * 16).astype(np.int32); ln and cv2.polylines(im, [P], True, (.05, .05, .10), max(4, int(s * .14)), cv2.LINE_AA, 4); cv2.fillPoly(im, [P], tuple(float(v) / 255 for v in bgr(col)), cv2.LINE_AA, 4)
    return im
def rays(im, cam, at, t, amt=.5, n=14, col="#fff0b8", r0=.10):
    """Broad beams turning slowly behind somebody."""
    if amt <= .01: return im
    q = cam.proj(np.asarray(at, float)[None])[0]; m = np.zeros((H // 4, W // 4), np.float32); c = q[:2] / 4
    for i in range(n): a = 2 * math.pi * i / n + t * .22; w = math.pi / n * (.55 + .25 * math.sin(i * 2.3)); cv2.fillPoly(m, [np.round(np.array([c, c + 700 * np.array([math.cos(a - w), math.sin(a - w)]), c + 700 * np.array([math.cos(a + w), math.sin(a + w)])]) * 8).astype(np.int32)], 1., cv2.LINE_AA, 3)
    yy, xx = np.mgrid[0:H // 4, 0:W // 4]; d = np.hypot(xx - c[0], yy - c[1]) / (W / 4); m = cv2.GaussianBlur(m, (0, 0), 2.) * np.clip(1.25 - d * .75, 0, 1) + .8 * np.exp(-(d / .42) ** 2); m = cv2.resize(m.astype(np.float32), (W, H))[..., None] * amt; return np.clip(im * (1 - .55 * m) + np.array(bgr(col), np.float32) / 255 * m * .75, 0, 1)
def feathers(im, cam, at, t, n=5, seed=2, v=2.4, k=1.):
    """White feathers coming down."""
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); p = np.asarray(at, float) + V3((u[0] - .5) * 11 + 1.5 * math.sin(t * 1.7 + 5 * u[1]), 5 * (u[2] - .3) - v * t * (.6 + .6 * u[3]), (u[4] - .5) * 5); q = cam.proj(p[None])[0]
        if q[2] < 3 or p[1] < G: continue
        s = .62 * k * cam.f / q[2]; an = .6 * math.sin(t * 2 + i) + i; d = np.array([math.cos(an), math.sin(an)]); e = np.array([-d[1], d[0]]); L = np.linspace(-1, 1, 11); wd = .30 * np.clip(1 - L ** 2, 0, 1) ** .6 * (1 - .25 * L); bend = .22 * L ** 2; Q = q[:2] + s * (np.r_[L, L[::-1]][:, None] * d + np.r_[bend + wd, (bend - wd)[::-1]][:, None] * e); Q = np.round(Q * 16).astype(np.int32); cv2.polylines(im, [Q], True, (.07, .06, .07), max(3, int(s * .09)), cv2.LINE_AA, 4); cv2.fillPoly(im, [Q], (.93, .96, .98), cv2.LINE_AA, 4); a_, b_ = q[:2] - d * s * 1.3 + e * s * .30, q[:2] + d * s * .8 + e * s * .12; cv2.line(im, tuple(int(z * 16) for z in a_), tuple(int(z * 16) for z in b_), (.45, .5, .55), max(2, int(s * .06)), cv2.LINE_AA, 4)
    return im
def sparks(im, cam, at, t, n=12, seed=1, col="#ffe08a", r=3.4):
    """Bright chips flying off where iron strikes and does nothing."""
    if not 0 <= t < .32: return im
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(at, float)[None])[0]; k = cam.f / q[2]; g = np.random.default_rng(seed); u = t / .32
    for i in range(n): a = g.uniform(0, 6.28); d = np.array([math.cos(a), math.sin(a)]); s = r * k * g.uniform(.5, 1.); p0 = q[:2] + d * s * u ** .6; p1 = q[:2] + d * s * max(0, u - .25) ** .6 * .9; [cv2.line(im, tuple(int(z * 16) for z in p1), tuple(int(z * 16) for z in p0), c, max(2, int(w * k * (1 - u))), cv2.LINE_AA, 4) for w, c in ((.26, (.05, .05, .08)), (.14, tuple(float(v) / 255 for v in bgr(col))))]
    return im

# ================================================================ small props
for k, v in dict(paper="#f3e6c6", paper_d="#c9b083", inkb="#3a2418", kola="#b5423c", kola_d="#6e1f28", kola_l="#f0c9a0", clayb="#c4683c", clayb_d="#753420", reed="#b98a4a", reed_d="#6f4a22", sack="#d8c09a", sack_d="#94764e").items(): colour(k, v)
ROW, TOP_, PW, PH = 262, 150, 1200, 2020                             # the page: seven rows, written from right to left

# ---------------------------------------------------------------- Sango's things
def oshe(h, d, f, k=1., low=3.2, high=4.4):
    """The double axe: two iron blades back to back on a carved staff with red and white rings. h: the hand, d: up the staff, f: the way the blades look."""
    h = np.asarray(h, float); d = nrm(np.asarray(d, float)); f = nrm(np.asarray(f, float) - d * float(np.dot(f, d))); s = np.cross(d, f); a, b = h - d * low * k, h + d * high * k; L = (low + high) * k; o = [tube([a, lerp(a, b, .5), b + d * .5 * k], [.15 * k, .16 * k, .17 * k], "stock_l", "spear", 12), ball(b + d * .75 * k, .27 * k, "bras", n=12), ball(a, .24 * k, "bras", n=12)]
    for u, col, w in ((.70, "wht", .20), (.74, "alari", .22), (.78, "wht", .20), (.36, "alari", .19), (.32, "wht", .18)): p = lerp(a, b, u); o.append(tube([p - d * .13 * k, p + d * .13 * k], w * k, col, "spear", 12))
    for sg in (-1, 1): g = f * sg; o.append(loft([b - d * .15 * k + g * q * k for q in (.08, .5, 1.0, 1.6, 1.95, 2.05)], np.array([.16, .13, .10, .08, .05, .015]) * k, np.array([.44, .46, .66, 1.12, 1.42, 1.46]) * k, "iron_l", 20, up=d)); m = o[-1]; m.paint = lambda a_, s0=0: np.where(a_[:, 2] > 3.8, ID["wht"], np.where(np.abs(a_[:, 2] - 2.2) < .16, ID["iron_"], ID["iron_l"])); m.edges = [ID["wht"], ID["iron_"]]
    o.append(box(b - d * .15 * k, (.55 * k, 1.0 * k, .42 * k), "iron_", np.stack([f, d, s], 1))); return o
def charm(h, d, f, k=1.):
    """The charm: a curved horn bound in red leather, with cowries and two small brass bells. d: towards the tip, f: the way it curves."""
    h = np.asarray(h, float); d = nrm(np.asarray(d, float)); f = nrm(np.asarray(f, float) - d * float(np.dot(f, d))); s = np.cross(d, f); P = [h + (d * u + f * .16 * u * u) * k for u in (-1.0, -.4, .3, 1.0, 1.7, 2.3, 2.7)]; o = [plump(P, np.array([.42, .44, .40, .32, .22, .12, .02]) * k, np.array([.42, .44, .40, .32, .22, .12, .02]) * k, "night_", 20, 5, up=f)]
    o.append(tube([P[0] - d * .12 * k, P[1], lerp(P[1], P[2], .7)], [.47 * k, .50 * k, .46 * k], "alari", "prop", 18)); o.append(tube([P[0] - d * .16 * k, P[0] + d * .06 * k], [.50 * k, .50 * k], "bras", "prop", 18)); q = P[3]; o.append(tube([q - d * .10 * k, q + d * .10 * k], .36 * k, "wht", "prop", 16))
    for i in range(4): an = i * math.pi / 2 + .4; r = f * math.cos(an) + s * math.sin(an); o.append(ball(P[1] + r * .50 * k + d * .15 * k, .17 * k, "shell", (1, 1.35, .8), np.stack([np.cross(d, r), d, r], 1), 10))
    for sg in (-1, 1): p = P[0] - d * .2 * k + s * sg * .30 * k; o += [tube([p, p - Y * .55 * k], .04 * k, "rope", "spear", 7), ball(p - Y * .72 * k, .19 * k, "bras", (1, 1.15, 1), n=10)]
    return o
def crownprop(c, R=np.eye(3), k=1.):
    """The crown on its own, set down."""
    m = 48; th = np.linspace(0, 2 * math.pi, m, endpoint=False); f = lambda *v: np.asarray(c, float) + R @ (V3(*v) * k); V, A = [], []
    prof = [(1.02, 0), (1.09, .02), (1.10, .12), (1.07, .32), (1.11, .40), (1.10, .46), (.98, .46), (.98, 0.), (1.02, 0)]
    for j, (r, y) in enumerate(prof):
        for a in th: V.append(f(r * math.sin(a), y, r * math.cos(a))); A.append((a / (2 * math.pi), j, y))
    T = tris([[j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i] for j in range(len(prof) - 1) for i in range(m)]); b = Mesh(np.array(V), T, np.full(len(T), ID["bras"]), "hat"); b.A = np.array(A, float); b.paint = lambda a: np.where((a[:, 1] > 2.2) & (a[:, 1] < 2.8) & (np.abs(((a[:, 0] * 22) % 1) - .5) < .30), np.where(np.floor(a[:, 0] * 22) % 2 > 0, ID["wht"], ID["alari"]), np.where((np.abs(a[:, 1] - 2.) < .12) | (np.abs(a[:, 1] - 3.) < .10), ID["bras_d"], ID["bras"])); b.edges = [ID["wht"], ID["alari"], ID["bras_d"]]; o = [b]
    for i in range(7): a = (i - 3) * math.radians(33); u = V3(math.sin(a) * .18, 1, math.cos(a) * .18); q = V3(math.sin(a) * 1.05, .44, math.cos(a) * 1.05); L = .5 * (1.35 - .16 * abs(i - 3)); P = [f(*(q + u * L * v)) for v in (0, .25, .55, .82, 1.)]; bl = loft(P, np.array([.13, .17, .19, .12, .01]) * k, np.array([.035, .04, .04, .035, .01]) * k, "bras", 12, up=np.cross(P[-1] - P[0], R @ V3(math.cos(a), 0, -math.sin(a)))); o += [bl, ball(P[-1], .075 * k, "alari", n=10)]
    return o
def batadrum(c, d, k=1., red=True):
    """A bata: a drum like an hourglass with one big and one small skin, carried across the body. c: its middle, d: towards the big skin."""
    d = nrm(np.asarray(d, float)); c = np.asarray(c, float); P = [c + d * u * k for u in (-2.6, -2.45, -1.4, -.5, .8, 2.3, 2.5)]; r = np.array([1.0, 1.08, .82, .72, 1.12, 1.62, 1.55]) * k; b = plump(P, r, r, "stock_l", 28, 5, up=_up(d)[:, 0]); L = 5.1 * k; b.paint = lambda a: np.where((np.abs(((a[:, 0] * 9 + a[:, 1] / L * 1.5) % 1) - .5) > .46) | (np.abs(((a[:, 0] * 9 - a[:, 1] / L * 1.5) % 1) - .5) > .46), ID["wht"], ID["alari" if red else "stock_l"]); b.edges = [ID["wht"]]; o = [b]
    for p, q, s_ in ((P[-1], 1.62, 1), (P[0], 1.06, -1)): o += [tube([p - d * s_ * .15 * k, p + d * s_ * .10 * k], q * k * 1.02, "stock_d", "prop", 26), tube([p + d * s_ * .09 * k, p + d * s_ * .14 * k], q * k * .95, "drumskin", "prop", 26)]
    return o

# ---------------------------------------------------------------- weather and fire
def flicker(t, T_): return max([0.] + [max(math.exp(-max(0, t - q) * 9) * (t >= q), .7 * math.exp(-max(0, t - q - .11) * 14) * (t >= q + .11)) for q in T_])
def lightup(im, f, k=.55): return np.clip(im * (1 + .55 * f) + f * k * np.array([.34, .28, .26]), 0, 1) if f > .01 else im
def white(im, a): return im * (1 - a) + np.array([1., .98, .95], np.float32) * a if a > .01 else im
def anvil(im, cam, t, f=0., seed=1, n=26, y=(120, 250), z=(-420, -300), w=330, k=1., x0=0., col="#6a4a56", dark="#1c1524", speed=1.):
    """A heap of storm cloud: far ones first, lit from inside when the lightning goes (f)."""
    r = np.random.default_rng(seed); P = []
    for i in range(n): u = r.random(5); P.append((V3(x0 + w * (u[0] - .5) + 9 * speed * t * (.5 + u[4]) * (1 if seed % 2 else -1), lerp(y[0], y[1], u[1]) + 3 * math.sin(t * .8 + i), lerp(z[0], z[1], u[2])), k * (24 + 26 * u[3]) * (1 + .03 * math.sin(t * 2 + i)), i * 7 + seed, .10 + .75 * (1 - u[1]) * .6 + .15 * u[4]))
    a, b = (np.array(bgr(q), float) for q in (dark, col)); hot = np.array(bgr("#ffe9d2"), float); mixc = lambda c, q: "#%02x%02x%02x" % tuple(int(v) for v in (c * (1 - q) + hot * q)[::-1]); return smoke(im, cam, P, mixc(b, .75 * f), mixc(a, .45 * f))
def rain(im, t, amt=1., slant=.13, seed=1, near=True, col=(.98, .92, .84)):
    """Falling streaks in three depths, over the finished picture."""
    lay_ = np.zeros((H, W), np.float32)
    for n, ln, sp, th, al, sd in ((230, 70, 2300, 1, .34, 1), (90, 150, 3300, 2, .42, 2), (16 * near, 330, 4600, 5, .30, 3)):
        for u in np.random.default_rng(seed * 10 + sd).random((int(n * amt), 6)): y = (u[0] * (H + 500) + t * sp * (.85 + .3 * u[1])) % (H + 500) - 250; x = u[2] * (W + 400) - 200 - (y - H / 2) * slant; l = ln * (.6 + .8 * u[3]); cv2.line(lay_, (int((x + slant * l / 2) * 8), int((y - l / 2) * 8)), (int((x - slant * l / 2) * 8), int((y + l / 2) * 8)), float(al * (.5 + .5 * u[4])), th, cv2.LINE_AA, 3)
    a = cv2.GaussianBlur(lay_, (0, 0), .8)[..., None]; return im * (1 - a) + np.array(col, np.float32) * a
def blaze(im, cam, P, t, k=1., smokey=1., glow=.8, col="#5a3a40", dark="#1e1420", rise=60., embs=60, seed=0):
    """Fire along a roof: rolling smoke behind, drawn flames, sparks, light on the air. P: (point, how strong 0..1)."""
    P = [(np.asarray(p, float), a) for p, a in P if a > .02]
    if not P: return im
    r = np.random.default_rng(seed + 3); S = []; m = np.mean([p for p, a in P], 0); mx = max(a for p, a in P); 
    if smokey:
        for i in range(int(16 * smokey)): u = r.random(4); v = (t * (.16 + .10 * u[0]) + u[1]) % 1; p, a = P[int(u[2] * len(P)) % len(P)]; S.append((p + V3((u[3] - .5) * 10 * k + 14 * k * v * v, 3 * k + rise * k * v, -4), k * (3.5 + 15 * v) * min(1, a * 1.3) * min(1, v * 6), i * 5 + seed, .05 + .75 * max(0, .55 - v)))
        im = smoke(im, cam, S, col, dark, True, .96)
    im = lampglow(im, cam, [m + V3(0, 3 * k, 0)], 26 * k, glow * mx * (1 + .06 * math.sin(t * 21)), "#ff7a2a", 2.6)
    for i, (p, a) in enumerate(sorted(P, key=lambda q: -float(np.dot(q[0] - cam.pos, cam.R[2])))): im = flame(im, cam, p, t + i * .37, k * 3.2 * a * (.8 + .4 * math.sin(i * 2.7) ** 2), 3 + i % 3, .35)
    return embers(im, cam, m, t, embs, 46 * k, 46 * k, seed + 1, .32 * k, mx, .12)
def curtain(im, cam, A, B, t, h=14., amt=1., seed=0, tw=6., wind=.25, a0=0., a1=1.):
    """Fire standing along a line from A to B, drawn as one sheet with many tongues; only its upper edge is inked. amt: how much of the line has caught (it spreads from the middle)."""
    if amt <= .03: return im
    A, B = np.asarray(A, float), np.asarray(B, float); L = np.linalg.norm(B - A); n = max(3, int(L / tw)); im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, (n + 1, 3)); D = (B - A) / L; mid = .5 * (a0 + a1)
    for k, (col, z_, ln) in enumerate((("#d93a1c", 1., 1), ("#ff8f2a", .70, 0), ("#ffdf74", .38, 0))):
        T_ = []; F_ = []
        def ht(u): return np.clip((amt * 1.25 - abs(u - mid) * 2 * (1 - .15 * k)) / .25, 0, 1)
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n; um = (i + .5) / n; e = ht(um)
            if e <= 0: continue
            q = .5 + .30 * math.sin(t * 8.3 + ph[i, 0]) + .20 * math.sin(t * 14.1 + ph[i, 1]); H_ = h * z_ * e * (.55 + .75 * q) * (.75 + .5 * abs(math.sin(i * 2.3 + seed))); w = tw * .5; lean = wind * H_ + .16 * H_ * math.sin(t * 9 + ph[i, 2]); v0 = h * z_ * .20 * e; c = lerp(A, B, um)
            T_ += [c - D * w + Y * v0, c - D * w * .62 + Y * (v0 + .25 * H_) + D * lean * .05, c - D * w * .20 + Y * .66 * H_ + D * lean * .45, c + D * lean + Y * H_, c + D * w * .30 + Y * .58 * H_ + D * lean * .40, c + D * w * .72 + Y * (v0 + .20 * H_) + D * lean * .06]
        if len(T_) < 6: continue
        T_.append(T_[-1] * 1. - Y * 0 + D * tw * .14); q = cam.proj(np.array(T_))
        if q[:, 2].min() < 3: return im
        s0 = np.dot(T_[0] - A, D); s1 = np.dot(T_[-1] - A, D); b0, b1 = A + D * max(0, s0), A + D * min(L, s1); nb = max(3, int(np.linalg.norm(b1 - b0) / tw * 1.6)); base = cam.proj(np.array([lerp(b1, b0, i / nb) - Y * h * z_ * (.06 + .16 * abs(math.sin(i * 1.9 + seed + k))) * (.7 + .3 * math.sin(t * 7 + i * 2)) for i in range(nb + 1)])); O = q[:, :2]; m = len(O); S_ = []
        for i in range(m - 1): S_.append(O[i]); (i % 6 not in (2, 3)) and S_.append(O[i] * .5 + O[i + 1] * .5)
        S_.append(O[-1]); S_ = np.array(S_); P = np.round(np.r_[S_, base[:, :2]] * 16).astype(np.int32); cv2.fillPoly(im, [P], tuple(float(v) / 255 for v in bgr(col)), cv2.LINE_AA, 4)
        if ln: cv2.polylines(im, [np.round(S_ * 16).astype(np.int32)], False, (.05, .05, .10), max(3, int(cam.f / q[:, 2].mean() * h * .022)), cv2.LINE_AA, 4)
    return im
def burning(im, cam, lines, t, h=14., amt=1., smokey=1., glow=.8, k=1., rise=60., seed=0, tw=6., col="#5a3a40", dark="#1e1420"):
    """A building on fire: smoke behind, sheets of flame along the lines (far ones first), sparks and light. lines: (A, B, size, delay 0..1)."""
    if amt <= .02: return im
    L = [(np.asarray(a, float), np.asarray(b, float), s_, d) for a, b, s_, d in lines]; r = np.random.default_rng(seed + 3); S = []; m = np.mean([(a + b) / 2 for a, b, *_ in L], 0)
    for i in range(int(18 * smokey)): u = r.random(4); v = (t * (.16 + .10 * u[0]) + u[1]) % 1; a, b, s_, d = L[int(u[2] * len(L)) % len(L)]; p = lerp(a, b, .5 + (u[3] - .5) * min(1, amt * 1.2)); S.append((p + V3(14 * k * v * v, 3 * k + rise * k * v, -4), k * (4 + 16 * v) * min(1, amt * 1.3) * min(1, v * 6), i * 5 + seed, .05 + .75 * max(0, .55 - v)))
    im = smoke(im, cam, S, col, dark, True, .96); im = lampglow(im, cam, [m + V3(0, 3 * k, 0)], 26 * k, glow * min(1, amt) * (1 + .06 * math.sin(t * 21)), "#ff7a2a", 2.6)
    for i, (a, b, s_, d) in enumerate(sorted(L, key=lambda q: -float(np.dot((q[0] + q[1]) / 2 - cam.pos, cam.R[2])))): im = curtain(im, cam, a, b, t + i * .37, h * s_, np.clip((amt - d) / max(.05, 1 - d), 0, 1), seed + i, tw)
    return embers(im, cam, m, t, int(60 * min(1, amt)), 46 * k, 46 * k, seed + 1, .32 * k, 1., .12)
def stormring(im, cam, t, f=0., seed=1, n=70, y=(110, 260), rad=(330, 460), k=1., col="#6a4a56", dark="#1c1524", speed=1.):
    """Storm cloud all the way round, for a camera that circles. Lit from inside when the lightning goes (f)."""
    r = np.random.default_rng(seed); P = []; fw = nrm(cam.R[2] * [1, 0, 1])
    for i in range(n):
        u = r.random(5); an = 2 * math.pi * (i + .8 * u[0]) / n + .022 * speed * t * (.5 + u[4]); d = V3(math.sin(an), 0, math.cos(an))
        if np.dot(d, fw) < .45: continue
        P.append((d * lerp(rad[0], rad[1], u[2]) + V3(0, lerp(y[0], y[1], u[1]) + 3 * math.sin(t * .8 + i), 0), k * (24 + 26 * u[3]) * (1 + .03 * math.sin(t * 2 + i)), i * 7 + seed, .10 + .45 * (1 - u[1]) + .15 * u[4]))
    a, b = (np.array(bgr(q), float) for q in (dark, col)); hot = np.array(bgr("#ffe9d2"), float); mixc = lambda c, q: "#%02x%02x%02x" % tuple(int(v) for v in (c * (1 - q) + hot * q)[::-1]); return smoke(im, cam, P, mixc(b, .75 * f), mixc(a, .45 * f))

# ---------------------------------------------------------------- hide shields, hoes, stalks of grain
def hideshield(c, R, h=7.6, w=2.7, coat=0, seed=0):
    """A tall oval shield of ox hide on a stick. R: columns are right, up and the way it faces."""
    n = 40; th = np.linspace(0, 2 * np.pi, n, endpoint=False); V, T, A = [], [], []; R = np.asarray(R, float); c = np.asarray(c, float); r_ = np.random.default_rng(seed + 9); K, ph = r_.normal(0, .7, (4, 2)), r_.uniform(0, 6.3, 4)
    for q, dz in ((1., .0), (1., .16), (.80, .42), (.45, .62), (0.02, .70)):
        for t in th: V.append(c + R @ V3(math.sin(t) * w * q, math.cos(t) * h * q, dz)); A.append((math.sin(t) * w * q, math.cos(t) * h * q, dz))
    for j in range(4):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; T += [(a, b, b + n), (a, b + n, a + n)]
    T += [(0, i + 1, i) for i in range(1, n - 1)]; m = Mesh(np.array(V), np.array(T), np.full(len(T), ID["coat%da" % coat]), "shield"); m.A = np.array(A); a_, b_ = ID["coat%da" % coat], ID["coat%db" % coat]
    def paint(a): g = sum(np.sin(a[:, :2] @ K[i] + ph[i]) for i in range(4)) / 4; id = np.where(g > .22, b_, a_); x, y = a[:, 0], a[:, 1]; id[(np.abs(x) < .16) & (np.abs(y) < h * .86)] = ID["umb_d"]; id[(np.abs(np.abs(x) - .52) < .10) & (np.abs(((y * .55) % 1) - .5) < .30) & (np.abs(y) < h * .80)] = ID["umb_d"]; id[(x / w) ** 2 + (y / h) ** 2 > .925] = ID["umb_d"]; return id
    m.paint = paint; m.edges = [b_, ID["umb_d"]]; stick = tube([c - R[:, 1] * (h + 1.6) - R[:, 2] * .15, c + R[:, 1] * (h + 1.9) - R[:, 2] * .15], .17, "stock", n=8); return [m, stick]
def hoe(a, b, up=(0, 1, 0)):
    """A long-handled hoe: from the end of the handle to the blade."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = nrm(b - a); s = nrm(np.cross(d, np.asarray(up, float))); u = np.cross(s, d); return [tube([a, b], .20, "stock", n=10), box(b - u * 1.0 + d * .15, (1.7, 2.2, .22), "iron", np.stack([s, u, np.cross(s, u)], 1), taper=.7)]
import functools as _ft
@_ft.lru_cache(None)
def stalk(i, ripe=1, k=26.):
    """A tall plant of sorghum in ink: (picture, foot, dots to a unit)."""
    r = np.random.default_rng(500 + i); h, w = int(20 * k), int(11 * k); im, al = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32); o = np.array([w / 2, h - 6.]); g, gd, ink = (np.array(bgr(c), np.float32) / 255 for c in (("#8ea243", "#58742f", "#1c1a1c") if ripe else ("#9a9468", "#6c6848", "#1c1a1c"))); hd = np.array(bgr("#b8552c" if ripe else "#7c6a50"), np.float32) / 255; hl = np.array(bgr("#e0913c" if ripe else "#a08a68"), np.float32) / 255
    def poly(P, c, lw=2): p = [np.round(np.asarray(P) * 8).astype(np.int32)]; cv2.fillPoly(im, p, tuple(map(float, c)), cv2.LINE_AA, 3); cv2.fillPoly(al, p, 1., cv2.LINE_AA, 3); cv2.polylines(im, p, True, tuple(map(float, ink)), lw, cv2.LINE_AA, 3); cv2.polylines(al, p, True, 1., lw, cv2.LINE_AA, 3)
    ht = r.uniform(12.5, 15.5) * k; bend = r.uniform(-.8, .8) * k; stem = lambda u: o + [bend * u * u, -ht * u]
    for j in range(9):
        u = .12 + .085 * j; p = stem(u); sg = 1 if (j + i) % 2 else -1; L = r.uniform(3.4, 5.0) * k * (1 - .25 * u); q = np.linspace(0, 1, 12); X_ = p[0] + sg * L * q; Y_ = p[1] - L * (.95 * q - 1.25 * q * q); wd = .34 * k * np.sin(np.pi * np.clip(q, .04, 1) ** .6); poly(np.r_[np.c_[X_, Y_ - wd], np.c_[X_, Y_ + wd][::-1]], g if j % 3 else gd); cv2.polylines(im, [np.round(np.c_[X_, Y_] * 8).astype(np.int32)], False, tuple(map(float, gd * .8)), 1, cv2.LINE_AA, 3)
    U = np.linspace(0, 1, 14); S = np.array([stem(u) for u in U]); poly(np.r_[S - [.16 * k, 0], (S + [.16 * k, 0])[::-1]], g); tp = stem(1.)
    for _ in range(80): u = r.random(); a_ = r.uniform(0, 6.28); d = (.95 * math.sin(math.pi * (u * .82 + .14))) * k * math.sqrt(r.random()); c = (int(tp[0] + math.cos(a_) * d), int(tp[1] + .9 * k - u * 4.2 * k)); cv2.circle(im, c, int(.24 * k), tuple(map(float, ink)), -1, cv2.LINE_AA); cv2.circle(al, c, int(.24 * k), 1., -1, cv2.LINE_AA); cv2.circle(im, c, int(.17 * k), tuple(map(float, hd if r.random() < .6 else hl)), -1, cv2.LINE_AA)
    return (np.concatenate([im * al[..., None], al[..., None]], -1) * 255).astype(np.uint8), o, k
def surf(im, cam, f, t, z0, z1, n=170, col="#f6f6ee"):
    """White water where the sea meets the sand. f(z): where the shore is."""
    im = np.ascontiguousarray(im).astype(np.float32); m = np.zeros((H, W), np.float32); z = -np.geomspace(max(4, -z1), -z0, n) if z1 < 0 else np.linspace(z0, z1, n)
    for k in range(4):
        g = (t * .22 + k / 4) % 1; off = 15 * (1 - g) - 1; P = np.stack([f(z) + off + 1.8 * np.sin(z * .055 + k * 2) + .5 * np.sin(z * .13 + t), np.full(n, G + .05), z], 1); q = cam.proj(P); a = math.sin(math.pi * min(1, g * 1.05 + .04))
        for i in range(n - 1):
            if q[i:i + 2, 2].min() < 8: continue
            cv2.line(m, tuple(int(np.clip(v, -9e4, 9e4) * 8) for v in q[i, :2]), tuple(int(np.clip(v, -9e4, 9e4) * 8) for v in q[i + 1, :2]), a * (.95 if (i * 7 + k) % 9 else .35), max(1, int(cam.f / q[i, 2] * (.5 + .9 * a))), cv2.LINE_AA, 3)
    m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None]; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
