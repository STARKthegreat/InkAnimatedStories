"""Things in the story: the bow, the chain and the file, bread, a copper needle, drums and a great horn, the well, a crow; and drawn effects like smoke, sparks and lamplight."""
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


# ---------------------------------------------------------------- weapons
def bow(c, R, pull=0., L=17., arrow=True, tail=0., head=True):
    """A long bow. c: the grip. R: columns are (side, along the limbs, where it points). pull: how far the string is drawn. Returns the meshes and the nock."""
    c, R = np.asarray(c, float), np.asarray(R, float); f = lambda p: c + R @ np.asarray(p, float); h = L / 2; bend = 1.0 + .16 * pull; y1 = h * (1 - .018 * pull); tipz = -1.5 * bend; P = [f((0, sg * y1 * u, -1.5 * bend * u ** 2.0 + (.35 * math.exp(-((u - 1) / .07) ** 2)))) for sg, us in ((-1, np.linspace(1, 0, 14)), (1, np.linspace(0, 1, 14)[1:])) for u in us]; n = len(P); u = np.abs(np.linspace(-1, 1, n))
    b = tube(P, .27 - .15 * u ** 1.5, "bowc", "spear", 12); b.A = np.c_[np.repeat(u, 12)[:len(b.V)] if len(b.V) == 12 * n else np.r_[np.repeat(u, 12), np.ones(len(b.V) - 12 * n)], np.zeros((len(b.V), 2))]; b.paint = lambda a: np.where(a[:, 0] < .085, ID["velvet"], np.where((np.abs(a[:, 0] - .52) < .02) | (np.abs(a[:, 0] - .60) < .02) | (a[:, 0] > .965), ID["bowc_l"], ID["bowc"])); b.edges = [ID["velvet"], ID["bowc_l"]]
    nk = f((0, 0, tipz - .25 - pull)); t0, t1 = f((0, -y1, tipz + .3)), f((0, y1, tipz + .3)); s = tube([t0, lerp(t0, nk, .5), nk, lerp(nk, t1, .5), t1], .045, "string", "spear", 6); o = [b, s]
    if arrow: o += arrow_(nk, R[:, 2], 9.6)
    return o, nk
def arrow_(nk, d, L=9.6):
    """nk: the notch. A cane shaft, three feathers and an iron head."""
    d = nrm(np.asarray(d, float)); a = nrm(np.cross(d, Y if abs(d[1]) < .9 else X)); u = np.cross(a, d); sh = tube([nk, nk + d * L * .5, nk + d * L], .085, "shaftc", "spear", 8); o = [sh]; e = nk + d * L
    hd = loft([e - d * .15, e + d * .10, e + d * .45, e + d * 1.25], [.09, .16, .34, .01], [.07, .08, .07, .01], "iron_l", 10, up=u); o.append(hd)
    for an in (90, 210, 330): w = a * math.cos(math.radians(an)) + u * math.sin(math.radians(an)); o.append(loft([nk + d * .30 + w * .08, nk + d * .55 + w * .17, nk + d * 1.15 + w * .14, nk + d * 1.4 + w * .06], [.02, .025, .025, .01], [.03, .13, .10, .02], "birdw", 8, up=w))
    return o
def spear(a, b, blade=2.4):
    """A guard's spear from butt a to tip b."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = nrm(b - a); e = b - d * blade; u = nrm(np.cross(d, Z if abs(d[2]) < .9 else X)); s = tube([a, lerp(a, e, .5), e + d * .2], .13, "stock", "spear", 10); return [s, loft([e, e + d * .25, e + d * blade * .45, b], [.13, .24, .42, .01], [.12, .10, .09, .01], "iron_l", 12, up=u), lathe([(.17, 0), (.20, .1), (.20, .5), (.17, .6)], "velvet", e - d * .4, n=12, R=_up(d))]
def fil(c, d, L=4.4, k=1., up=Y):
    """An iron file: a flat bar cut with fine teeth, a wooden grip. c: where the bar meets the grip; d: which way the bar points."""
    d = nrm(np.asarray(d, float)); R = frame_of(d, up); b = box(np.asarray(c, float) + d * L * k / 2, (.62 * k, .22 * k, L * k), "iron", R, taper=1.); b.paint = lambda a: np.where(np.abs((((a[:, 1] if False else a[:, 0]) * 9 + a[:, 1] * 9) % 1) - .5) < .16, ID["iron_l"], ID["iron"]); b.edges = [ID["iron_l"]]
    g = loft([c - d * 2.3 * k, c - d * 2.0 * k, c - d * 1.0 * k, c - d * .15 * k, c + d * .05 * k], np.array([.12, .34, .28, .32, .22]) * k, np.array([.12, .34, .28, .32, .22]) * k, "stock", 14, up=R[:, 1]); return [b, g]
def needle(p, d, L=2.6, r=.11):
    """A copper needle. p: its point, d: the way it points."""
    d = nrm(np.asarray(d, float)); p = np.asarray(p, float); m = tube([p - d * L, p - d * L * .93, p - d * L * .5, p - d * L * .15, p], [r * .9, r * 1.25, r, r * .8, .005], "copper", "spear", 14); m.A = np.c_[np.tile(np.arange(14) / 14., len(m.V) // 14 + 1)[:len(m.V)], np.arange(len(m.V)) // 14, np.zeros(len(m.V))]; m.paint = lambda a: np.where(np.abs(a[:, 0] - .30) < .10, ID["copper_l"], np.where(np.abs(a[:, 0] - .75) < .16, ID["copper_d"], ID["copper"])); m.edges = []; return m
def chain(P, r=.36, w=.10, col="iron"):
    """Iron links along a path."""
    P = catmull(np.asarray(P, float), 10); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(s[-1] / (r * 1.62))); o = []
    for i in range(n):
        u = (i + .5) / n * s[-1]; c = np.array([np.interp(u, s, P[:, k]) for k in range(3)]); d = nrm(np.array([np.interp(min(s[-1], u + .2), s, P[:, k]) - np.interp(max(0, u - .2), s, P[:, k]) for k in range(3)])); a = nrm(np.cross(d, Y if abs(d[1]) < .9 else X)); b = np.cross(d, a); a = a if i % 2 else b; th = np.linspace(0, 2 * math.pi, 15); o.append(tube([c + d * math.cos(q) * r * 1.18 + a * math.sin(q) * r * .74 for q in th], w, col, "spear", 7))
    return o
def cuff(p, S, bone="wrist", r=.70, h=.75):
    """An iron ring round a wrist or an ankle."""
    A, B = (p.P["lowerarm01." + S], p.P["wrist." + S]) if bone == "wrist" else (p.P["lowerleg01." + S], p.P["foot." + S]); d = nrm(B - A); c = B - d * (.55 if bone == "wrist" else .9); return lathe([(r * .86, -h / 2), (r, -h / 2), (r * 1.06, 0), (r, h / 2), (r * .86, h / 2)], "iron", c, "ring", 24, _up(d)), c, d

# ---------------------------------------------------------------- household
def loaf(c, k=1., seed=0, col="bread", dark="bread_d", light="bread_l"):
    """A round, coarse loaf with a cross cut in the top."""
    m = lathe([(0, 0), (1.7, .02), (2.15, .45), (2.1, .95), (1.6, 1.45), (.8, 1.72), (0, 1.78)], col, (0, 0, 0), n=40); q = m.V.copy(); th = np.arctan2(q[:, 0], q[:, 2]); m.V = q * (1 + .035 * np.sin(th * 5 + seed) + .02 * np.sin(th * 11 + seed * 2))[:, None] * k + np.asarray(c, float); A = q; m.A = A
    m.paint = lambda a: np.where((a[:, 1] > 1.05) & (np.minimum(np.abs(a[:, 0] * .8 + a[:, 2] * .6), np.abs(a[:, 0] * .6 - a[:, 2] * .8)) < .10), ID[light], np.where((a[:, 1] < .30) | (np.sin(a[:, 0] * 5 + 2 * np.sin(a[:, 2] * 4 + seed)) * np.sin(a[:, 2] * 6 + a[:, 1] * 4) > .80), ID[dark], ID[col])); m.edges = [ID[light], ID[dark]]; return m
def tray(x, y, z, r=5.5):
    """A flat woven tray."""
    m = lathe([(0, 0), (r, 0), (r * 1.06, .35), (r * .98, .35), (r * .92, .12), (0, .12)], "basket", V3(x, y, z), n=60); m.paint = lambda a: np.where((np.hypot(a[:, 0], a[:, 1]) * 1.4 + np.floor(np.arctan2(a[:, 0], a[:, 1]) / math.pi * 14) * .5) % 1 < .30, ID["basket_d"], ID["basket"]); m.edges = [ID["basket_d"]]; return m
def lamp(at, k=1.):
    """A little clay oil lamp."""
    c = np.asarray(at, float); return [lathe([(0, 0), (.6 * k, 0), (1.05 * k, .30 * k), (1.0 * k, .62 * k), (.5 * k, .74 * k), (0, .66 * k)], "clayp", c, n=28), loft([c + V3(.6, .42, 0) * k, c + V3(1.25, .55, 0) * k, c + V3(1.55, .66, 0) * k], np.array([.34, .22, .16]) * k, np.array([.24, .18, .14]) * k, "clayp", 12)]
def wick(im, cam, at, t, k=1.):
    """Its flame."""
    q = cam.proj(np.asarray(at, float)[None])[0]
    if q[2] < 1: return im
    im = np.ascontiguousarray(im).astype(np.float32); p = cam.f / q[2] * k; sw = .10 * math.sin(t * 9) + .06 * math.sin(t * 23)
    for col, s in (("#ff9a2c", 1.), ("#ffe48a", .58)): u = np.linspace(0, 1, 12); w = .30 * np.sin(np.pi * u ** .7) * (1 - .35 * u); P = np.r_[np.c_[-w + sw * u, -1.5 * u], np.c_[w + sw * u, -1.5 * u][::-1]] * p * s; cv2.fillPoly(im, [np.round((q[:2] + P) * 16).astype(np.int32)], tuple(float(v) / 255 for v in bgr(col)), cv2.LINE_AA, 4)
    return im
def siwa(c, d, up=Y, L=11.):
    """The great side-blown horn: ivory bands on a long curve. c: the mouthpiece."""
    R = frame_of(d, up); P = [np.asarray(c, float) + R @ V3(0, 2.6 * u ** 2.2, L * (u - .10)) for u in np.linspace(0, 1, 16)]; r = np.interp(np.linspace(0, 1, 16), [0, .1, .6, 1], [.16, .26, .52, 1.05]); m = loft(P, r, r, "horn", 20, up=R[:, 1]); m.paint = lambda a: np.where(((a[:, 1] * .62) % 1 < .16) | (a[:, 2] > 14.2), ID["gild_d"], ID["horn"]); m.edges = [ID["gild_d"]]; return m
def well(x=0., z=0., r=4.6, h=3.6):
    """A round well with a coral-stone kerb."""
    m = lathe([(r, 0), (r * .97, h * .5), (r * .96, h - .7), (r * 1.10, h - .7), (r * 1.10, h), (r * .74, h), (r * .74, 0)], "coral", V3(x, G, z), n=72)
    def pt(a): u = np.arctan2(a[:, 0], a[:, 1]) / (2 * math.pi) * 14; v = a[:, 2] * 5.2; row = np.floor(v); uu = u + .5 * (row % 2); return np.where((a[:, 2] < .80) & ((np.abs((uu % 1) - .5) > .455) | (np.abs((v % 1) - .5) > .43)), ID["coral_d"], ID["coral"])
    m.paint = pt; m.edges = [ID["coral_d"]]; w = lathe([(0, h * .30), (r * .74, h * .30)], "ink", V3(x, G, z), n=40); return [m, w]
def bucket(x, z, y=0., k=1., R=np.eye(3)):
    """A leather bucket."""
    m = lathe([(0, 0), (.9, 0), (1.15, .9), (1.3, 1.9), (1.16, 1.9), (1.0, .9), (0, .3)], "brownc", (0, 0, 0), n=26); hp = tube([(1.25 * math.cos(q), 1.85 + 1.0 * math.sin(q), 0) for q in np.linspace(0, math.pi, 13)], .10, "rope", "spear", 7)
    for q in (m, hp): q.V = (q.V * k) @ np.asarray(R).T + V3(x, G + y, z)
    return [m, hp]
def throne(x, z, yaw=0., k=1.):
    """A high-backed ebony chair with ivory inlay: a seat of honour on the coast."""
    R = rot(Y, yaw); o = []; f = lambda c, s, col: box(V3(x, G, z) + R @ (np.asarray(c, float) * k), np.asarray(s, float) * k, col, R); o.append(f((0, 4.4, 0), (6.6, .7, 5.6), "door")); bk = f((0, 10.4, -2.9), (6.6, 12.4, .6), "door"); bk.paint = lambda a: np.where((np.abs(a[:, 0] - .5) > .43) | (np.abs(a[:, 1] - .5) > .455) | (np.abs(((a[:, 1] * 6) % 1) - .5) + np.abs(((a[:, 0] * 3) % 1) - .5) < .22), ID["ivory"], ID["door"]); bk.edges = [ID["ivory"]]; o.append(bk)
    for sx in (-1, 1): o += [f((sx * 3.0, 2.0, 2.4), (.7, 4.2, .7), "door"), f((sx * 3.0, 2.0, -2.6), (.7, 4.2, .7), "door"), f((sx * 3.1, 7.2, 0), (.7, .6, 5.6), "door"), f((sx * 3.1, 5.8, 2.4), (.6, 2.6, .6), "door")]
    return o
def bed(x, z, yaw=0., L=21., w=9., h=3.6):
    """A low rope bed with a mat on it."""
    R = rot(Y, yaw); f = lambda c, s, col: box(V3(x, G, z) + R @ np.asarray(c, float), s, col, R); o = []
    for sx in (-1, 1): o.append(f((sx * w / 2, h - .3, 0), (.7, .8, L), "door"))
    for sz in (-1, 1): o.append(f((0, h - .3, sz * L / 2), (w, .8, .7), "door"))
    for sx in (-1, 1):
        for sz in (-1, 1): o.append(f((sx * w / 2, h / 2 + .3, sz * L / 2), (1.0, h + .8, 1.0), "door_d"))
    m = f((0, h, 0), (w * 1.0, .35, L * .985), "mat"); m.paint = lambda a: np.where((np.abs(a[:, 0] - .5) > .40) & (np.abs(a[:, 0] - .5) < .46), ID["mat_r"], np.where(((np.floor(a[:, 0] * 18) + np.floor((a[:, 1] + a[:, 0] * 0) * 40)) % 2 == 0) & (np.abs(((a[:, 0] * 18) % 1) - .5) < .28), ID["mat_d"], ID["mat"])); m.edges = [ID["mat_r"]]; o.append(m); return o
def tether(a, b, r=.09): return tube([a, lerp(a, b, .5), b], r, "rope", "spear", 7)

# ---------------------------------------------------------------- the crow
class Crow(Obj):
    """A pied crow of the coast: black, with a white collar and breast. Units: 10 cm. flap opens the wings."""
    def __init__(s, at, yaw=0., look=0., nod=0., flap=0., beat=0., k=.62, **kw):
        at = np.asarray(at, float); R0 = rot(Y, yaw); f = lambda p: at + (np.atleast_2d(np.asarray(p, float)) * k) @ R0.T; ms = []; s.k_ = k
        def add(m): m.V = f(m.V); ms.append(m); return m
        b = add(loft([(0, 1.05, -2.1), (0, 1.25, -1.5), (0, 1.55, -.6), (0, 1.95, .35), (0, 2.45, .95), (0, 2.75, 1.15)], [.20, .55, .92, .98, .66, .42], [.18, .55, .95, 1.05, .70, .42], "birdk", 26)); b.paint = lambda a: np.where((a[:, 1] > 1.75) & ((np.abs(a[:, 0] - .5) < .26) | (a[:, 1] > 3.15) & (a[:, 1] < 3.75)), ID["birdw"], ID["birdk"]); b.edges = [ID["birdw"]]
        hd = V3(0, 3.15 - .5 * nod, 1.45 + .3 * nod); Rh = euler(38 * nod, look, 0); H_ = lambda p: hd + Rh @ np.asarray(p, float); add(loft([H_((0, -.25, -.62)), H_((0, 0, -.35)), H_((0, .06, .05)), H_((0, .0, .45)), H_((0, -.06, .66))], [.38, .52, .55, .36, .16], [.36, .52, .54, .36, .18], "birdk", 20, up=Rh[:, 1])); add(loft([H_((0, -.05, .52)), H_((0, -.06, .95)), H_((0, -.22, 1.45))], [.17, .13, .02], [.20, .15, .02], "beak", 12, up=Rh[:, 1]))
        for x in (-.22, 0, .22): add(loft([(x, 1.15, -1.7), (x * 1.5, .75, -3.0), (x * 1.7, .45, -3.9)], [.16, .26, .16], [.06, .05, .03], "birdk", 8))
        for sg in (-1, 1):
            a = flap * (62 + 40 * math.sin(beat)); g = loft([(0, 0, .75), (.05, .02, .1), (.05, -.05, -1.0), (0, -.2, -2.1 - .7 * flap)], np.array([.10, .16, .14, .02]), np.array([.35, .62, .58, .08]) * (1 + 1.0 * flap), "birdk", 14); g.paint = lambda q: np.where(np.abs(((q[:, 1] * 1.7 + 1.2 * np.abs(q[:, 0] - .5)) % 1) - .5) < .06, ID["birdk_l"], ID["birdk"]); g.edges = [ID["birdk_l"]]; g.V = (g.V + [0, -.45 - .7 * flap, 0]) @ rot(Z, sg * a).T + [sg * .92, 2.1 + .2 * flap, .1]; add(g)
        for sg in (-1, 1): add(tube([(sg * .35, 1.0, .1), (sg * .35, .45, .25), (sg * .35, .0, .15)], .08, "beak", n=6)) if flap < .5 else None
        s.eyes = [(f(H_((sg * .50, .10, .22)))[0], R0 @ Rh @ V3(sg, .1, .35)) for sg in (-1, 1)]; super().__init__(ms, at=at + V3(0, 1.5 * k, 0), marks=s.mk, **kw)
    def mk(s, cv, cam, W0, ppu):
        for p, n in s.eyes:
            f = float(np.dot(nrm(n), nrm(cam.pos - p)))
            if f < .15: continue
            q = cam.proj(p[None])[0]; R = .14 * s.k_ * cam.f / q[2]; th = np.linspace(0, 2 * math.pi, 16, endpoint=False); e = lambda a, b=0: q[:2] + np.c_[np.cos(th) * a * R * max(.5, f), np.sin(th) * a * R] - [0, b * R]; cv.poly(e(1.2), C["birdw"]); cv.poly(e(.72), INKC)
def boats(im, cam, L, t=0., haze=.25, sky="#cfe6e0"):
    """Sewn boats with square mat sails, far out on the water. L: (x, z, size, which way, seed)."""
    im = np.ascontiguousarray(im).astype(np.float32); hz = np.array(bgr(sky), np.float32) / 255
    for x, z, k, dr, sd in sorted(L, key=lambda b: b[1]):
        bob = .25 * math.sin(t * 1.3 + sd); q = cam.proj(np.array([[x + dr * t * 2.2, G + bob, z]]))[0]
        if q[2] < 10: continue
        p = cam.f / q[2] * k; rl = math.radians(2.0 * math.sin(t * 1.1 + sd)); M = np.array([[math.cos(rl), -math.sin(rl)], [math.sin(rl), math.cos(rl)]]); T = lambda P: np.round((q[:2] + (np.asarray(P, float) * [dr, -1]) @ M.T * p) * 16).astype(np.int32); f = haze * min(1, q[2] / 400)
        def poly(P, col, w=0): c = np.array(bgr(col), np.float32) / 255 * (1 - f) + hz * f; cv2.fillPoly(im, [T(P)], tuple(map(float, c)), cv2.LINE_AA, 4); cv2.polylines(im, [T(P)], True, tuple(float(v) for v in (np.array([.08, .07, .10]) * (1 - f) + hz * f)), max(1, int(min(6, p * .22))), cv2.LINE_AA, 4)
        poly([(.2, 1), (.45, 14.5), (.1, 14.5), (-.25, 1)], "#5a3826"); bl = 1.2 + .2 * math.sin(t * 2 + sd); poly(np.vstack([catmull(np.array([(-4.6, 13.4), (-4.4 + bl * .4, 8.5), (-4.0, 3.6)]), 6), catmull(np.array([(4.2, 3.4), (5.0 + bl, 8.5), (4.6, 13.8)]), 6)]), "#e2c388")
        for u in (.25, .5, .75): cv2.line(im, tuple(int(v) for v in T([(-4.5 + .3 * u, 13.4 - 9.8 * u)])[0] // 16), tuple(int(v) for v in T([(4.6 + bl * .7 * math.sin(math.pi * u), 13.7 - 10.2 * u)])[0] // 16), (.42, .58, .70), max(1, int(p * .10)), cv2.LINE_AA)
        poly(np.vstack([catmull(np.array([(-7.5, 2.9), (-6.2, .6), (-3, -.5), (3, -.5), (6.4, .8), (8.6, 3.8)]), 5), catmull(np.array([(7.2, 2.5), (0, 1.5), (-6.2, 2.0)]), 5)]), "#7a4a2c")
    return im
