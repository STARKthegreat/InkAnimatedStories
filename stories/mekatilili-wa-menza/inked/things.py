"""Things people wear, hold, ride on or run from, and the small drawn effects."""
import functools, copy
from inkedkit import *
from inkedkit.draw import liner, catmull, _headpt, SWAY
from inkedkit.ink3d import Mesh, tris
from inkedkit.mh import euler
from inkedkit import mh
import cast as _cast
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

# ---------------------------------------------------------------- hats and boots
@functools.lru_cache(None)
def _skull(kind):
    D = prep(kind); u = np.unique(D["T"]); u = u[D["parts"]["head"][u] > .5]; q = D["R"][u] - D["hc"]; b = q[(q[:, 1] > .85) & (q[:, 1] < 1.2)]; f, k = b[:, 2].max(), b[:, 2].min(); return np.abs(b[:, 0]).max() + .10, (f - k) / 2 + .10, (f + k) / 2, q[:, 1].max()
def _onhead(p, V, tip=(0, 0, 0)): R = p.Rg["head"] @ euler(*tip); return np.asarray(V, float) @ R.T + p.P["head"]
def _shell(rings, col, name="hat"):
    n = len(rings[0]); V = np.vstack(rings); m = Mesh(V, tris([[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rings) - 1) for i in range(n)]), np.full(2 * n * (len(rings) - 1), ID[col]), name); m.A = np.c_[np.tile(np.linspace(0, 1, n, endpoint=False), len(rings)), np.repeat(np.arange(len(rings)), n), V[:, 1]]; return m
def helmet(p, tip=(0, 0, 0)):
    """A cork sun helmet in a khaki cover, with a folded cloth band and a long brim behind."""
    rx, rz, zc, top = _skull(p.b.kind); n = 60; th = np.linspace(0, 2 * np.pi, n, endpoint=False); s, c = np.sin(th), np.cos(th); y0 = .82; H_ = top - y0 + .30; E = lambda kx, kz, y: np.c_[s * rx * kx, np.broadcast_to(y, (n,)), c * rz * kz + zc]
    dome = _shell([E(k, k, y0 + H_ * h) for k, h in ((1.09, 0.), (1.13, .16), (1.12, .34), (1.04, .56), (.86, .78), (.58, .93), (.26, .995), (.02, 1.))], "helm"); dome.paint = lambda a: np.where((a[:, 1] < 1.9) & (a[:, 1] > .35), np.where((a[:, 1] * 2.4 % 1) < .16, ID["khaki_d"], ID["khaki"]), np.where(np.abs(((a[:, 0] * 6 + .25) % 1) - .5) > .492, ID["helm_d"], ID["helm"])); dome.edges = [ID["khaki"], ID["khaki_d"], ID["helm_d"]]
    ext = 1.24 + .30 * np.maximum(0, c) ** 1.5 + .52 * np.maximum(0, -c) ** 1.5; drop = -.10 - .34 * np.maximum(0, c) ** 1.6 - .60 * np.maximum(0, -c) ** 1.5; rim = lambda u, dy: np.c_[s * rx * (1.06 + (np.minimum(ext, 1.36) - 1.06) * u), y0 + .04 + drop * u ** 1.25 + dy, c * rz * (1.06 + (ext - 1.06) * u) + zc]
    brim = _shell([rim(0, .06), rim(.5, .05), rim(1, .03), rim(1.02, -.03), rim(.5, -.05), rim(0, -.05)], "helm"); brim.mat = np.where(np.tile(np.repeat(np.arange(5), n), 2) >= 3, ID["helm_d"], ID["helm"]); knob = lathe([(0, 0), (.13, 0), (.13, .10), (.05, .17), (0, .18)], "helm", (0, y0 + H_ - .02, zc), "hat", 16)
    o = [dome, brim, knob]
    for m in o: m.V = _onhead(p, m.V, tip)
    return o
def fez(p, tip=(0, 0, 0), t=0.):
    """A tall fez in a khaki cover with a peak in front and a cloth hanging over the neck."""
    rx, rz, zc, top = _skull(p.b.kind); n = 48; th = np.linspace(0, 2 * np.pi, n, endpoint=False); s, c = np.sin(th), np.cos(th); y0 = .86; E = lambda k, y: np.c_[s * rx * k, np.full(n, y), c * rz * k + zc]
    cr = _shell([E(1.03, y0), E(1.045, y0 + .20), E(1.0, y0 + .7), E(.90, top + .42), E(.84, top + .50), E(.02, top + .52)], "fez"); cr.paint = lambda a: np.where(np.abs(((a[:, 0] * 5 + .5) % 1) - .5) > .492, ID["fez_d"], np.where(a[:, 1] < .9, ID["fez_d"], ID["fez"])); cr.edges = [ID["fez_d"]]
    def sheet(P, nu, nv, col): V = np.array(P); q = tris([[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]); return Mesh(V, q, np.full(len(q), ID[col]), "cape")
    a = np.linspace(-1.05, 1.05, 21); peak = sheet([(math.sin(x) * rx * (1.03 + .05 * v), y0 + .06 - .22 * v ** 1.3, math.cos(x) * rz * (1.03 + .52 * v * max(.0, math.cos(x * 1.3))) + zc) for v in np.linspace(0, 1, 6) for x in a], 21, 6, "fez_d"); b = np.linspace(math.pi - 1.75, math.pi + 1.75, 25)
    flap = sheet([(math.sin(x) * rx * (1.05 + .16 * math.exp(-((v - .35) / .30) ** 2) + .22 * v + .05 * v * math.sin(x * 9)), y0 + .10 - 1.75 * v, math.cos(x) * rz * (1.04 + .10 * v + .06 * v * math.sin(x * 9 + t * 5)) + zc - .08 * v) for v in np.linspace(0, 1, 9) for x in b], 25, 9, "fez"); o = [cr, peak, flap]
    for m in o: m.V = _onhead(p, m.V, tip)
    return o
@functools.lru_cache(None)
def _boot(kind):
    """A hull round the toes and one round the heel, so no toes show."""
    from scipy.spatial import ConvexHull
    D = prep(kind); R = D["R"]; h = D["b"].head; used = np.zeros(len(R), bool); used[np.unique(D["T"])] = True; o = []
    for S in "LR":
        a = h["foot." + S]; f = used & (D["parts"]["leg" + S] > .5) & (R[:, 1] < a[1] + .55); low = R[:, 1] - GROUND
        for sel in (f & (low < (a[1] - GROUND) * .80), f & (R[:, 2] < a[2] + .75)):
            i = np.where(sel)[0]; q = ConvexHull(R[i]); T = i[q.simplices]; c = R[i].mean(0); n = np.cross(R[T[:, 1]] - R[T[:, 0]], R[T[:, 2]] - R[T[:, 0]]); fl = np.einsum("ij,ij->i", n, R[T].mean(1) - c) < 0; T[fl] = T[fl][:, ::-1]; u, inv = np.unique(T, return_inverse=True); inv = inv.reshape(-1, 3); o.append(("foot." + S, u, inv, vnormals(R[u], inv)))
    return o
def boots(p, kind, col="leather_d"): V = p.verts(); return [Mesh(V[u] + N @ p.Rg[b].T * .13, T, np.full(len(T), ID[col]), "ring") for b, u, T, N in _boot(kind)]

# ---------------------------------------------------------------- weapons and gear
def _up(d): d = nrm(np.asarray(d, float)); a = nrm(np.cross(d, X if abs(d[0]) < .9 else Z)); return np.stack([a, d, np.cross(a, d)], 1)
def rifle(h, d, up=Y, k=1.):
    """A service rifle. h: the hand behind the trigger; d: where it points."""
    R = frame_of(d, up); P = lambda *q: np.asarray(h, float) + R @ (np.array(q, float) * k)
    st = loft([P(0, .08, -.2), P(0, -.14, -1.1), P(0, -.42, -2.4), P(0, -.58, -3.4)], np.array([.17, .17, .23, .25]) * k, np.array([.22, .28, .48, .58]) * k, "stock", 16, up=R[:, 1]); fo = loft([P(0, .16, -.3), P(0, .18, 1.), P(0, .20, 3.6), P(0, .22, 5.6)], np.array([.21, .22, .18, .14]) * k, np.array([.24, .26, .20, .15]) * k, "stock", 14, up=R[:, 1])
    ba = tube([P(0, .34, .2), P(0, .34, 7.4)], np.array([.13, .10]) * k, "gun", "spear", 10); re = loft([P(0, .36, -.55), P(0, .36, .9)], .19 * k, .20 * k, "gun_d", 12, up=R[:, 1]); bo = tube([P(0, .40, -.1), P(.42, .30, -.18), P(.62, .10, -.2)], .075 * k, "gun", "spear", 8); tg = tube([P(0, -.05, .55), P(0, -.34, .4), P(0, -.34, -.05), P(0, -.05, -.2)], .05 * k, "gun_d", "spear", 7); s1 = tube([P(0, .34, 7.0), P(0, .60, 7.05)], .05 * k, "gun_d", "spear", 6)
    return [st, fo, ba, re, bo, tg, s1] + [tube([P(0, .24, q), P(0, .24, q + .16)], .25 * k, "gun_d", "spear", 12) for q in (3.4, 5.4)]
def lampglow(im, cam, pts, r=4.2, k=.75, col="#ffd27a", reach=3.2):
    """Light round a lamp, added to the finished picture."""
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; g = np.zeros((H // 8, W // 8), np.float32)
    for p in pts:
        q = cam.proj(np.asarray(p, float)[None])[0]
        if q[2] < 1: continue
        R = cam.f / q[2] * r; d2 = ((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (R * R); g += k * (np.exp(-d2) + .16 * np.exp(-d2 / reach ** 2))
    g = cv2.resize(g, (W, H))[..., None]; return np.clip(im + (1 - im * .6) * g * np.array(bgr(col), np.float32) / 255, 0, 1)

# ---------------------------------------------------------------- rocks and grass
def weld(m):
    """Join points that sit on top of each other, so the poles of a ball shade smoothly."""
    _, k, inv = np.unique(np.round(m.V, 5), axis=0, return_index=True, return_inverse=True); T = np.asarray(inv).ravel()[m.T]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); return Mesh(m.V[k], T[ok], np.asarray(m.mat)[ok], m.name, m.contour, m.border)
class Rocks(Obj):
    """Weathered granite, half sunk in the ground. spec: (x, z, radius, seed)."""
    def __init__(s, spec, **k): s.spec = spec; super().__init__([weld(stone_ball(np.array([x, G + r * .30, z]), r, sd, "granite", (1.15, .78, 1.))) for x, z, r, sd in spec], marks=s.cracks, **k)
    def cracks(s, cv, cam, W0, ppu):
        f = liner(cv, cam)
        for (x, z, r, sd), m in zip(s.spec, s.ms):
            g = np.random.default_rng(sd + 5); c = np.array([x, G + r * .30, z]); N = m.V - c
            for i in range(11):
                d = nrm(g.normal(0, 1, 3) + [0, .35, .7]); q = [d]
                for j in range(int(g.integers(3, 6))): q.append(nrm(q[-1] + g.normal(0, .11, 3)))
                P = np.array([m.V[np.argmax(nrm(N) @ v)] * .0 + c + v * (N[np.argsort(-(nrm(N) @ v))[:4]] @ v).max() for v in q]); f(P, W0 * (.55 if i % 3 else .85), t=9, eps=.10 * r, seed=i, sm=1)
colour("granite", "#8b8794"); colour("granite_l", "#a7a3ab"); colour("granite_d", "#5e5a6c")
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
def chips(im, cam, at, t, n=16, seed=1, speed=1., size=.42, cols=("#a98d78", "#8b8794", "#6a5a58")):
    """Bits thrown up by a blow or a bullet, t seconds after it."""
    if not 0 <= t < .9: return im
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        v = np.array([r.uniform(-9, 9), r.uniform(4, 17), r.uniform(2, 14)]) * speed; p = np.asarray(at, float) + v * t + np.array([0, -30, 0]) * t * t
        if p[1] < G: continue
        q = cam.proj(p[None])[0]; k = size * cam.f / q[2] * r.uniform(.5, 1.5); a = r.uniform(0, 6) + t * r.uniform(-20, 20); c, s_ = math.cos(a), math.sin(a); P = np.array([(-1, -.4), (.5, -.6), (1.1, .1), (.4, .6), (-.8, .5)]) @ np.array([[c, s_], [-s_, c]]) * k + q[:2]; P = np.round(P * 16).astype(np.int32); cv2.fillPoly(im, [P], tuple(float(v_) / 255 for v_ in bgr(cols[i % 3])), cv2.LINE_AA, 4); cv2.polylines(im, [P], True, (.08, .06, .07), 2, cv2.LINE_AA, 4)
    return im
def slashes(im, cam, at, t, n=9, seed=1, r0=1.2, r1=3.6, col=(.08, .06, .07)):
    """Short radiating strokes round a knock."""
    if not 0 <= t < .22: return im
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(at, float)[None])[0]; k = cam.f / q[2]; r = np.random.default_rng(seed); u = t / .22
    for i in range(n): a = 2 * np.pi * (i + r.uniform(-.2, .2)) / n; l0, l1 = (r0 + (r1 - r0) * u ** .6) * k, (r0 + (r1 - r0) * min(1, u + .45) ** .6) * k * r.uniform(.8, 1.1); d = np.array([math.cos(a), math.sin(a)]); n_ = np.array([-d[1], d[0]]) * k * .07 * (1 - u); P = np.array([q[:2] + d * l0 + n_, q[:2] + d * l1, q[:2] + d * l0 - n_]); cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], col, cv2.LINE_AA, 4)
    return im

def lantern(at, k=1.):
    at = np.asarray(at, float); return [lathe([(0, 0), (1.0 * k, 0), (1.05 * k, .3 * k), (.75 * k, .7 * k), (.5 * k, .8 * k), (0, .8 * k)], "brass_d", at, n=24), lathe([(.42 * k, .8 * k), (.75 * k, 1.5 * k), (.72 * k, 2.2 * k), (.42 * k, 3.0 * k), (.36 * k, 3.6 * k)], "glow", at, n=24), lathe([(.4 * k, 3.6 * k), (.62 * k, 3.7 * k), (.30 * k, 4.2 * k), (0, 4.25 * k)], "brass_d", at, n=20)]

# ---------------------------------------------------------------- the hen and her chicks
class Bird(Obj):
    """A hen (or, with chick=True, a chick) at a point on the ground, looking along yaw (0 = +z). Units: 10 cm.
    stride: distance walked, moves legs and head. peck: 0..1 thrusts the head forward and down. flap: 0..1 spreads the wings; beat: their phase. lift: height off the ground. tilt: nose up."""
    def __init__(s, x=0., z=0., yaw=0., t=0., stride=0., peck=0., flap=0., beat=0., lift=0., tilt=0., k=1., chick=False, look=0., gape=0., puff=0., reach=(0, 0, 0), seed=0, **kw):
        R0 = rot(Y, yaw); at = V3(x, G + lift, z); hip = V3(0, 1.75, -.1); Rb = rot(X, -tilt); w0 = lambda p: at + (np.atleast_2d(np.asarray(p, float)) * k) @ R0.T; body_ = lambda p: (np.atleast_2d(np.asarray(p, float)) - hip) @ Rb.T + hip; w = lambda p: w0(body_(p)); one = lambda f, p: f(p)[0]
        ph = stride * 2.1 / k; bob = .10 * abs(math.sin(ph)); ms = []; c = dict(body="chick", dark="chick_d", tail="chick_d", breast="chick") if chick else dict(body="henc", dark="henc_d", tail="hent", breast="hencl"); s.eyes = []
        def add(m, f=w): m.V = f(m.V); ms.append(m)
        if chick: add(loft([(0, 1.5 + bob, -1.35), (0, 1.55 + bob, -1.0), (0, 1.6 + bob, -.2), (0, 1.75 + bob, .6), (0, 1.9 + bob, 1.05)], [.15, .75, 1.05, .85, .2], [.12, .70, .95, .85, .2], "chick", 26))
        else:
            b = loft([(0, 3.1 + bob, -2.3), (0, 2.95 + bob, -1.7), (0, 2.6 + bob, -.6), (0, 2.5 + bob, .5), (0, 2.8 + bob, 1.35), (0, 3.2 + bob, 1.75)], np.array([.25, .85, 1.30, 1.34, .95, .35]) * (1 + .22 * puff), np.array([.22, .75, 1.20, 1.28, 1.05, .35]) * (1 + .18 * puff), "henc", 36)
            b.paint = lambda a: np.where(np.sin(a[:, 0] * 2 * math.pi * 9 + np.floor(a[:, 1] / .42) * math.pi) * .5 + .5 > .93 - .0 * a[:, 1], ID["henc_d"], np.where((a[:, 2] > 3.3), ID["hencl"], ID["henc"])); b.edges = [ID["henc_d"], ID["hencl"]]; add(b)
            for i, (an, ln) in enumerate(((-34, 1.7), (-18, 2.1), (0, 2.3), (18, 2.1), (34, 1.7))):       # tail feathers, a fan
                d = nrm(V3(math.sin(math.radians(an)) * .8, 1.15 + .3 * flap, -1.)); q = V3(0, 3.25 + bob, -1.95); add(loft([q, q + d * ln * .5 + V3(0, .05, 0), q + d * ln * .9 - V3(0, .06, .15), q + d * ln - V3(0, .16, .25)], [.10, .24, .22, .02], [.30, .42, .36, .02], "hent", 12, up=X))
            for sg in (-1, 1):                                    # wings: folded flat, or beating
                fa = flap * (52 + 46 * math.sin(beat)); P = [(0, 0, .85), (.02, .02, .3), (.03, 0, -.6), (.0, -.08, -1.5 - .5 * flap), (0, -.1, -1.9 - .8 * flap)]; g = loft(P, np.array([.10, .16, .16, .10, .02]), np.array([.45, .78, .82, .60, .06]) * (1 + .7 * flap), "henc_d", 16); g.paint = lambda a: np.where(a[:, 1] > 1.7, ID["hent"], np.where(((a[:, 1] * 2.6 + 1.4 * np.abs(a[:, 0] - .5)) % 1) < .12, ID["hent"], ID["henc_d"])); g.edges = [ID["hent"]]
                V = g.V + [0, -.45 - .5 * flap, 0]; g.V = V @ rot(Z, sg * fa).T + [sg * (1.22 + .1 * puff), 3.05 + bob + .25 * flap, .1]; add(g)
        nod = .16 * math.sin(ph * 2); nb = V3(0, 3.15 + bob, 1.35) if not chick else V3(0, 2.0 + bob, .7); hd0 = V3(0, 4.75 + bob, 2.15 + nod) if not chick else V3(0, 2.75 + bob, 1.0 + nod * .6); hdp = V3(0, 2.6, 4.3) if not chick else V3(0, 1.0, 2.0); hd = lerp(hd0, hdp, peck) + np.asarray(reach, float); dirh = nrm(lerp((math.sin(math.radians(look)), 0, math.cos(math.radians(look))), (0, -.75, 1), peck)); mid = lerp(nb, hd, .5) + V3(0, .0, -.12) + V3(0, .25, .1) * peck
        if not chick:
            nk = loft(catmull(np.array([nb - V3(0, .3, .35), nb, mid, hd - dirh * .15]), 4), np.interp(np.linspace(0, 1, 13), [0, .3, .7, 1], [.92, .78, .50, .44]) * (1 + .5 * puff), np.interp(np.linspace(0, 1, 13), [0, .3, .7, 1], [.92, .80, .52, .46]) * (1 + .5 * puff), "hencl", 26, up=Z); nk.paint = lambda a: np.where(np.sin(a[:, 0] * 2 * math.pi * 8 + np.floor(a[:, 1] / .30) * math.pi) > .90, ID["henc"], ID["hencl"]); nk.edges = [ID["henc"]]; add(nk)
        r = .50 if not chick else .66; Rh = frame_of(dirh); H_ = lambda p: hd + Rh @ np.asarray(p, float); add(loft([H_((0, -.02, -r * 1.02)), H_((0, .02, -r * .7)), H_((0, .04, 0)), H_((0, 0, r * .72)), H_((0, -.05, r * 1.02))], np.array([.1, .68, 1., .66, .12]) * r, np.array([.1, .72, 1., .70, .12]) * r, "hencl" if not chick else "chick", 24, up=Rh[:, 1]))
        bl = .62 if not chick else .34
        for sg, op in ((1, gape * .30), (-1, -gape * .42)): e = V3(0, op * .5, 1) ; add(loft([H_((0, .04 * sg - .04, r * .70)), H_((0, .03 * sg - .04 + op * .3, r * .70 + bl * .55)), H_((0, -.08 + op * .62 - (.06 if sg > 0 else 0), r * .70 + bl))], [.20 * r / .5, .13 * r / .5, .015], [.12 * r / .5, .08 * r / .5, .012], "beak", 12, up=Rh[:, 1]))
        if not chick:
            cb = loft([H_((0, r * .85, .42)), H_((0, r * 1.30, .22)), H_((0, r * 1.02, .06)), H_((0, r * 1.42, -.10)), H_((0, r * 1.05, -.26)), H_((0, r * 1.25, -.42)), H_((0, r * .72, -.56))], .10, [.12, .22, .22, .26, .22, .18, .06], "comb", 10, up=Rh[:, 1]); add(cb)
            for sg in (-1, 1): add(loft([H_((sg * .10, -r * .55, .36)), H_((sg * .13, -r * .95, .40)), H_((sg * .12, -r * 1.35, .36))], [.07, .13, .04], [.10, .16, .04], "comb", 10, up=X))
        s.eyes = [(one(w, H_((sg * r * .93, .12 * r, r * .30))), R0 @ Rb @ Rh @ V3(sg, .1, .25), .17 if not chick else .15) for sg in (-1, 1)]
        for sg in (-1, 1):                                       # legs: stride keeps the feet moving under the body
            q = math.sin(ph + (0 if sg > 0 else math.pi)); up = max(0, math.cos(ph + (0 if sg > 0 else math.pi))); L = 1.75 if not chick else .95; f = V3(sg * (.55 if not chick else .42), .10 + .55 * up * (stride != 0) + (.5 * lift if lift > .3 else 0) * 0, .75 * q * (stride != 0) + .15); hipj = one(body_, V3(sg * (.55 if not chick else .42), 1.9 if not chick else 1.0, -.05)); kn = lerp(hipj, f, .5) + V3(0, .05, -.30)
            add(tube([hipj, kn, f], np.array([.16, .11, .10]) * (1 if not chick else .8), "beak", n=8), w0)
            for a_ in (-32, 0, 32, 180): d = V3(math.sin(math.radians(a_)), -.05, math.cos(math.radians(a_))) * (.70 if a_ != 180 else .35) * (1 if not chick else .6); add(tube([f, f + d * .6 + V3(0, .06, 0), f + d], np.array([.09, .07, .03]) * (1 if not chick else .8), "beak", n=7), w0)
        s.k_ = k; super().__init__(ms, at=at + V3(0, 2.5 * k, 0), marks=s.mk, **kw)
    def mk(s, cv, cam, W0, ppu):
        for p, n, r in s.eyes:
            v = nrm(cam.pos - p); f = float(np.dot(nrm(n), v))
            if f < .12: continue
            q = cam.proj(p[None])[0]; R = r * s.k_ * cam.f / q[2]; th = np.linspace(0, 2 * math.pi, 18, endpoint=False); e = lambda a, b=0, c=0: q[:2] + np.c_[np.cos(th) * a * R * max(.45, f), np.sin(th) * a * R] + [b * R, c * R]
            cv.poly(e(1.25), INKC); cv.poly(e(1.), C["marigold"] if s.k_ > .6 else INKC); cv.poly(e(.62), INKC); cv.poly(e(.20, -.18, -.22), C["white"])
def feathers(im, cam, at, t, n=16, seed=1, cols=("#8f3f22", "#c9702f", "#23303a")):
    """Feathers thrown up by the hen's attack, t seconds after it, drifting down."""
    if t < 0: return im
    im = np.ascontiguousarray(im).astype(np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        v = V3(r.uniform(-8, 8), r.uniform(5, 14), r.uniform(-3, 6)); e = (1 - math.exp(-3.2 * t)) / 3.2; p = np.asarray(at, float) + v * e + V3(.8 * math.sin(t * 5 + i), -1.7 * t * t, 0); q = cam.proj(p[None])[0]
        if q[2] < 2 or p[1] < G: continue
        k = r.uniform(.5, .95) * cam.f / q[2]; a = r.uniform(0, 6) + 1.2 * math.sin(t * 6 + i); c, s_ = math.cos(a), math.sin(a); M = np.array([[c, s_], [-s_, c]]); P = catmull(np.array([(-1, 0), (-.4, .26), (.4, .24), (1, .02), (.4, -.18), (-.4, -.20)]), 4, closed=True) @ M * k + q[:2]; cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], tuple(float(v_) / 255 for v_ in bgr(cols[i % 3])), cv2.LINE_AA, 4); cv2.polylines(im, [np.round(P * 16).astype(np.int32)], True, (.08, .06, .07), 3, cv2.LINE_AA, 4); L = np.array([(-1.25, 0), (.7, .02)]) @ M * k + q[:2]; cv2.polylines(im, [np.round(L * 16).astype(np.int32)], False, (.08, .06, .07), 2, cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- drums and rattles
def drum(x, z, h=8.6, r=2.3, lean=0., yaw=0.):
    """A tall goblet drum with a laced skin."""
    R = rot(Y, yaw) @ rot(X, lean); at = V3(x, G, z); b = lathe([(0, 0), (r * .72, 0), (r * .66, h * .08), (r * .50, h * .34), (r * .62, h * .55), (r * .98, h * .84), (r, h * .97)], "stock", at, n=40, R=R); b.paint = lambda a: np.where((a[:, 2] > .80) & (np.abs(((np.arctan2(a[:, 0], a[:, 1]) / math.pi * 8 + a[:, 2] * 9) % 1) - .5) < .09), ID["shell"], np.where((np.abs(a[:, 2] - .46) < .05), ID["madder"], ID["stock"])); b.edges = [ID["shell"], ID["madder"]]
    s = lathe([(r * 1.05, h * .93), (r * 1.06, h * .985), (r * .96, h), (0, h * 1.004)], "drumskin", at, n=40, R=R); return [b, s]
def kayamba(c, R, w=5.4, h=3.6):
    """The flat reed rattle: two layers of reeds with seeds between them. R: its axes as columns (across, up, out)."""
    m = box(np.asarray(c, float), (w, h, .55), "reedc", R); m.paint = lambda a: np.where((np.abs(a[:, 0] - .5) > .46) | (np.abs(a[:, 1] - .5) < .045) | (np.abs(np.abs(a[:, 1] - .5) - .36) < .035), ID["leather"], np.where(np.abs(((a[:, 0] * 13) % 1) - .5) > .42, ID["reedc_d"], ID["reedc"])); m.edges = [ID["leather"], ID["reedc_d"]]; return m

# ---------------------------------------------------------------- the prison
def gate(x=0., z=3., w=15., h=20., yaw=0., hinge=-1, n=6, y=0., r=.34, bars=(1.2, 9.4, 25.6)):
    """A barred iron door. yaw: how far it stands open round its hinge."""
    R = rot(Y, yaw); hx = hinge * w / 2; f = lambda p: (np.asarray(p, float) - [hx, 0, 0]) @ R.T + [hx + x, G + y, z]; ms = [tube([f((q, .3, 0)), f((q, h * .5, 0)), f((q, h, 0))], r, "iron", "spear", 12) for q in np.linspace(-w / 2 + .6, w / 2 - .6, n)]
    for yy in bars: b = box((0, yy, 0), (w, .95, .55), "iron_d"); b.V = f(b.V); ms.append(b)
    lk = box((-hx - hinge * -1.0 * 0 - math.copysign(1.2, -hx), 9.4, .35), (2.0, 2.6, .7), "iron_d"); lk.V = f(lk.V); lk.paint = lambda a: np.where(np.hypot(a[:, 0] - .5, (a[:, 1] - .58) * 1.2) < .12, ID["ink"], ID["iron_d"]); lk.edges = [ID["ink"]]; return ms + [lk]
def rope(P, r=.16):
    """A twisted rope along a path."""
    m = tube(catmull(np.asarray(P, float), 5), r, "sand", "spear", 9); m.A = np.c_[np.tile(np.arange(9) / 9., len(m.V) // 9 + 1)[:len(m.V)], np.arange(len(m.V)) // 9, np.zeros(len(m.V))]; m.paint = lambda a: np.where(((a[:, 1] * .45 + a[:, 0]) % 1) < .22, ID["sand_d"], ID["sand"]); m.edges = [ID["sand_d"]]; return m
def rope_to(a, b, sag=1.2, n=7): return rope([lerp(a, b, u) - [0, sag * 4 * u * (1 - u), 0] for u in np.linspace(0, 1, n)])

# ---------------------------------------------------------------- odds and ends of the meeting
def tin(c, w=5.2, h=2.6, d=3.6, R=np.eye(3)):
    """An open cash box, dark inside, its lid standing open behind it."""
    R = np.asarray(R, float); c = np.asarray(c, float); f = lambda s, o, col="tin", Q=np.eye(3): moved(box((0, 0, 0), s, col), R @ Q, c + R @ V3(*o)); q = .16; o = [f((w, q, d), (0, -h / 2, 0))]
    for sg in (-1, 1): o += [f((w, h, q), (0, 0, sg * d / 2)), f((q, h, d), (sg * w / 2, 0, 0)), f((w - q, h - .1, .04), (0, 0, sg * (d / 2 - q * .8)), "ink"), f((.04, h - .1, d - q), (sg * (w / 2 - q * .8), 0, 0), "ink")]
    o.append(f((w - q, .05, d - q), (0, -h / 2 + q, 0), "ink")); a = 108.; return o + [f((w, q, d), (0, h / 2 + math.sin(math.radians(a)) * d / 2, -d / 2 + math.cos(math.radians(a)) * d / 2), "tin_d", rot(X, -a))]
def coin(c, n, r=.55): m = lathe([(0, -.05), (r, -.05), (r, .05), (0, .05)], "iron_l", n=22, R=_up(n)); m.V = m.V + np.asarray(c, float); m.A = np.c_[m.A[:, 2], m.A[:, 2], m.A[:, 2]]; return m
def stake(x, z, h=6., sink=0., col="stock"): a = V3(x, G - sink, z); return [tube([a, a + V3(0, h, 0)], [.24, .30], col, "spear", 10), loft([a + V3(.25, h - 1.0, 0), a + V3(1.6, h - .9, .1), a + V3(2.8, h - 1.1, 0)], .05, [.42, .40, .30], "madder", 10)]
def stool(x, z, h=4.6, r=2.1): return [lathe([(0, h - .5), (r, h - .5), (r, h), (0, h)], "stock", V3(x, G, z), n=30)] + [tube([V3(x + q * r * .6, G + h - .4, z + p * r * .6), V3(x + q * r * .85, G, z + p * r * .85)], .22, "stock_d", n=9) for q in (-1, 1) for p in (-1, 1)]
