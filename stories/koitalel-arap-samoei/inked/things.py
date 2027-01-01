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

# ---------------------------------------------------------------- the monkey-skin cloak
def mantle(a, t, length=10.5, wide=1., lift=0., wind=0., sway=1.):
    """A long cloak of black fur hanging from both shoulders, with a white band above the hem. lift: how far it streams out behind; wind: sideways."""
    p = a.p; L_, R_ = p.P["upperarm01.L"], p.P["upperarm01.R"]; Rc = p.Rg["spine01"]; fw, up, sd = Rc @ Z, Rc @ Y, nrm(L_ - R_); hz = nrm(fw * [1, 0, 1]); nu, nv = 33, 19; V, A = [], []; mid = (L_ + R_) / 2; half = np.linalg.norm(L_ - R_) / 2
    for v in np.linspace(0, 1, nv):
        for u in np.linspace(-1, 1, nu):
            c = mid + sd * half * 1.12 * u + up * (.62 - .42 * abs(u) ** 2) + fw * (-1.15 * math.sqrt(max(0, 1 - u * u)) - .20 + .55 * abs(u) ** 6); d = v * length; w = (.16 + .80 * v) * wide; f = (.08 + .40 * v) * math.sin(u * 7.5 + .6 * math.sin(t * 2 + v * 2)); q = c + sd * u * w * 1.35 - hz * (.35 * v * (1 - .6 * abs(u)) + f * .5 + lift * length * v ** .8) + sd * (f * .2 + wind * v * 2) - Y * d * math.sqrt(max(.08, 1 - min(.92, lift ** 2)))
            V.append(q + sway * v * (Y * .5 * lift * math.sin(t * 10 - v * 5 + u) + sd * .28 * math.sin(t * 7 - v * 4) * (.25 + lift))); A.append((u, v, 0))
    V = np.array(V); V[:, 1] = np.maximum(V[:, 1], G + .1); q = tris([[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]); m = Mesh(V, q, np.full(len(q), ID["fur"]), "cape"); m.A = np.array(A); m.nu, m.nv = nu, nv
    def pt(A_): u, v = A_[:, 0], A_[:, 1]; e = .012 * np.sin(u * 47) + .010 * np.sin(u * 91 + 1); return np.where((v > .80 + e + .05 * np.abs(u)) & (v < .955 + e), ID["furw"], ID["fur"])
    m.paint = pt; m.spots = []; return m
def shag(cam, m, t=0., seed=2):
    """Loose hair over the cloak: rows of locks lying down the fur, longer and white at the hem."""
    g = m.V.reshape(m.nv, m.nu, 3); r = np.random.default_rng(seed); o = []; q = cam.proj(m.V).reshape(m.nv, m.nu, 3); c = m.V.mean(0)
    for j in list(range(2, m.nv, 3)) + [m.nv - 1]:
        for i in range(0, m.nu, 1 if j == m.nv - 1 else 2):
            k = min(m.nu - 1, i + (j % 2 if j < m.nv - 1 else 0)); d = nrm(g[j, k] - g[j - 1, k]); ed = k in (0, m.nu - 1); end = j == m.nv - 1; l = (1.15 if end else .75) * r.uniform(.75, 1.25); side = nrm(g[j, min(k + 1, m.nu - 1)] - g[j, max(k - 1, 0)]); w = math.sin(t * 6 + i * .7 + j) * .05
            P = np.array([g[j, k] + d * l * u + side * (r.normal(0, .10) + w) * u * u * l for u in (0, .5, 1)]); white = end or .80 < j / (m.nv - 1) < .94; o.append(dict(pts=P, w=.15 if end else .10, col="furw" if white else "fur", line=INKC if white else bgr("#6b5f74"), z=q[j, k, 2] - (.12 if not end else .02), seed=i + 40 * j, inner=int(end), taper=.8, fat=.4))
    return o

# ---------------------------------------------------------------- hair of the young men
def tags(act, p, t=0., n=13, swing=0., back=0.):
    """Small ochred twists over the brow, as locks."""
    o = []; r = np.random.default_rng(5)
    for i in range(n):
        a = (i / (n - 1) - .5) * 2.5; b = np.array(_headpt(act, (math.sin(a), 1.02, math.cos(a)), 200 + i)); out = np.array([math.sin(a), 0, math.cos(a)]); l = r.uniform(.40, .50); P = np.array([p.at("head", (b + out * (.06 + .16 * math.sin(u * 2.2)) + np.array([swing * u * u * .3, .10 * (1 - u) - l * u ** 1.3, back * u * u * .2])) * act.D["hs"]) for u in np.linspace(0, 1, 5)])
        o.append(dict(pts=P, w=.095, col="twist_l" if i % 2 else "twist", seed=i, inner=1, taper=.35, fat=.1, facing=p.Rg["head"] @ out))
    return o
def pigtail(p, t=0., swing=0., back=0.):
    """The rest of the hair, bound into one tail behind."""
    P = catmull(np.array([p.at("head", (0, .75, -.78)), p.at("head", (0, .42, -1.12)), p.at("head", (.10 * swing, -.25, -1.22 - .25 * back)), p.at("head", (.35 * swing, -1.05 + .2 * back, -1.15 - .7 * back))]), 6); n = len(P); u = np.linspace(0, 1, n); m = loft(P, .30 - .12 * u + .10 * np.exp(-((u - .1) / .12) ** 2), .27 - .12 * u + .08 * np.exp(-((u - .1) / .12) ** 2), "twist", 14, up=Z); m.paint = lambda a, L=m.A[:, 1].max(): np.where(((a[:, 1] * 2.6 + a[:, 0]) % 1) < .22, ID["twist_l"], np.where((a[:, 1] > L * .86), ID["leather_d"], ID["twist"])); m.edges = [ID["twist_l"], ID["leather_d"]]; return m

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
def staff(h, d, L=19., at=.62, ground=False):
    """The leader's staff: a long polished stick with a worn knob and a bound grip. at: how far up the hand is."""
    h, d = np.asarray(h, float), nrm(np.asarray(d, float)); a, b = h - d * ((h[1] - G) / d[1] if ground else L * at), h + d * L * (1 - at); m = tube([a, lerp(a, b, .3), lerp(a, b, .6), b], [.15, .19, .20, .21], "stock", "spear", 12); k = lathe([(0, -.1), (.24, -.1), (.42, .25), (.50, .62), (.40, .98), (.18, 1.14), (0, 1.16)], "stock_d", b, n=22, R=_up(d)); r = [tube([b - d * q, b - d * (q + .28)], .28, c, "spear", 12) for q, c in ((.35, "brass"), (.75, "furw"), (1.15, "brass"))]; return [m, k] + r
def _up(d): d = nrm(np.asarray(d, float)); a = nrm(np.cross(d, X if abs(d[0]) < .9 else Z)); return np.stack([a, d, np.cross(a, d)], 1)
def club(h, d, L=5.2, at=.3):
    """A short club with a round stone head."""
    h, d = np.asarray(h, float), nrm(np.asarray(d, float)); a, b = h - d * L * at, h + d * L * (1 - at); return [tube([a, b], [.15, .19], "stock", "spear", 10), lathe([(0, -.55), (.35, -.45), (.58, 0), (.40, .42), (0, .55)], "stone", b, n=20, R=_up(d))]
def spear(a, b, turn=True):
    """A fighting spear with a long blade, its flat side to the front."""
    ms = spear_mesh(a, b, r=.10, blade=5.2, bw=.36); a, b = np.asarray(a, float), np.asarray(b, float); d = nrm(b - a)
    if turn and abs(d[1]) > .9: ms[1].V = (ms[1].V - a) @ rot(d, 90).T + a
    ms[0].mat = np.where(ms[0].mat == ID["red"], ID["leather_d"], ms[0].mat); return ms
def _nshield(a): x, v, e = a.T; id = np.where(x < 0, ID["redhide"], ID["furw"]); id[np.abs(x) < .11] = ID["fur"]; r = np.hypot((np.abs(x) - .56) / .20, ((v - .0) / .34)); id[(x > 0) & (r < 1)] = ID["fur"]; id[(x > 0) & (r < .60)] = ID["furw"]; id[(x < 0) & (np.abs(((v * 3.2) % 1) - .5) < .10) & (x > -.75) & (np.abs(v) < .7)] = ID["furw"]; id[np.abs(e) > .90] = ID["fur"]; return id
SHIELDS["warrior"] = (_nshield, ["furw", "fur"], .62)
def rifle(h, d, up=Y, k=1.):
    """A service rifle. h: the hand behind the trigger; d: where it points."""
    R = frame_of(d, up); P = lambda *q: np.asarray(h, float) + R @ (np.array(q, float) * k)
    st = loft([P(0, .08, -.2), P(0, -.14, -1.1), P(0, -.42, -2.4), P(0, -.58, -3.4)], np.array([.17, .17, .23, .25]) * k, np.array([.22, .28, .48, .58]) * k, "stock", 16, up=R[:, 1]); fo = loft([P(0, .16, -.3), P(0, .18, 1.), P(0, .20, 3.6), P(0, .22, 5.6)], np.array([.21, .22, .18, .14]) * k, np.array([.24, .26, .20, .15]) * k, "stock", 14, up=R[:, 1])
    ba = tube([P(0, .34, .2), P(0, .34, 7.4)], np.array([.13, .10]) * k, "gun", "spear", 10); re = loft([P(0, .36, -.55), P(0, .36, .9)], .19 * k, .20 * k, "gun_d", 12, up=R[:, 1]); bo = tube([P(0, .40, -.1), P(.42, .30, -.18), P(.62, .10, -.2)], .075 * k, "gun", "spear", 8); tg = tube([P(0, -.05, .55), P(0, -.34, .4), P(0, -.34, -.05), P(0, -.05, -.2)], .05 * k, "gun_d", "spear", 7); s1 = tube([P(0, .34, 7.0), P(0, .60, 7.05)], .05 * k, "gun_d", "spear", 6)
    return [st, fo, ba, re, bo, tg, s1] + [tube([P(0, .24, q), P(0, .24, q + .16)], .25 * k, "gun_d", "spear", 12) for q in (3.4, 5.4)]
def muzzle_of(h, d, up=Y, k=1.): R = frame_of(d, up); return np.asarray(h, float) + R @ np.array([0, .34, 7.6]) * k
def revolver(h, d, up=Y, k=1.):
    """A service revolver. h: the middle of the grip."""
    R = frame_of(d, up); P = lambda *q: np.asarray(h, float) + R @ (np.array(q, float) * k); return [loft([P(0, -.45, -.12), P(0, 0, .02), P(0, .42, .16)], np.array([.17, .15, .15]) * k, np.array([.26, .22, .24]) * k, "stock_d", 14, up=R[:, 2]), loft([P(0, .58, .0), P(0, .60, 1.1)], .13 * k, .22 * k, "gun_d", 12, up=R[:, 1]), tube([P(0, .58, .42), P(0, .58, .98)], .27 * k, "gun", "prop", 14), tube([P(0, .72, .9), P(0, .72, 2.5)], np.array([.115, .10]) * k, "gun", "spear", 10), tube([P(0, .72, 2.4), P(0, .90, 2.42)], .04 * k, "gun_d", "spear", 6), tube([P(0, .30, .75), P(0, .10, .62), P(0, .12, .28)], .04 * k, "gun_d", "spear", 6), tube([P(0, .74, -.05), P(0, .98, -.2)], .06 * k, "gun_d", "spear", 6)]

# ---------------------------------------------------------------- the iron snake
def _wheel(r, cols=("iron_d", "iron_l"), n=36, spokes=10):
    m = lathe([(0, -.7), (r, -.7), (r, .5), (r * 1.09, .5), (r * 1.09, .9), (0, .9)], cols[0], n=n, R=rot(Z, 90)); m.A = m.V.copy()
    def pt(a): q = np.hypot(a[:, 1], a[:, 2]); an = np.arctan2(a[:, 1], a[:, 2]); sp = np.abs(((an / (2 * np.pi) * spokes) % 1) - .5) * 2 * np.pi / spokes * q; id = np.full(len(a), ID["ink"]); id[sp < r * .055] = ID["rust"]; id[q > r * .84] = ID["iron_l"]; id[q < r * .24] = ID["rust"]; return id
    m.paint = pt; m.edges = [ID["ink"], ID["iron_l"]]; return m
@functools.lru_cache(None)
def _loco():
    """A small colonial tank engine, front at z = 0, looking along +z, rails at y = 0. Units: 10 cm."""
    o = {}; yc = 19.; bo = loft([(0, yc, -58), (0, yc, -8.2)], 6.6, 6.6, "iron_d", 44); bo.paint = lambda a: np.where(((a[:, 1] + 3) % 12.4) < .8, ID["brass"], np.where((a[:, 0] > .08) & (a[:, 0] < .92) & (((a[:, 0] - .5) * 2) ** 2 < .001), ID["iron_d"], ID["iron"])); bo.edges = [ID["brass"]]; o["boiler"] = bo
    o["box"] = loft([(0, yc, -9), (0, yc, .2)], 7.5, 7.5, "iron_d", 44); fr = lathe([(0, 1.5), (2.2, 1.35), (4.8, .9), (6.1, .25), (6.1, 0), (7.5, 0)], "iron", n=48, R=rot(X, 90)); fr.V = fr.V + [0, yc, .2]; fr.A = np.c_[fr.V[:, 0], fr.V[:, 1] - yc, fr.V[:, 2]]
    def fp(a): r = np.hypot(a[:, 0], a[:, 1]); an = np.arctan2(a[:, 0], a[:, 1]); id = np.full(len(a), ID["iron_d"]); id[r < 6.1] = ID["iron"]; id[(r > 5.2) & (r < 5.55)] = ID["iron_d"]; id[(np.abs(a[:, 1] - 2.2) < .45) & (a[:, 0] < 0) & (r < 6) | (np.abs(a[:, 1] + 2.2) < .45) & (a[:, 0] < 0) & (r < 6)] = ID["iron_d"]; id[r < .9] = ID["brass"]; k = np.abs(((an / (2 * np.pi) * 14) % 1) - .5); id[(r > 6.35) & (r < 7.1) & (k < .10)] = ID["iron_l"]; return id
    fr.paint = fp; fr.edges = [ID["iron_d"], ID["brass"], ID["iron_l"]]; o["face"] = fr
    o["funnel"] = lathe([(0, 0), (3.2, 0), (2.5, 1.4), (2.2, 3.4), (2.3, 7.4), (3.3, 8.6), (3.5, 9.4), (3.1, 9.7), (2.0, 9.7), (0, 9.2)], "iron_d", (0, yc + 6.7, -4.4), n=36); o["dome"] = lathe([(0, 0), (3.4, 0), (3.0, 1.2), (2.9, 3.6), (2.3, 4.9), (1.0, 5.5), (0, 5.6)], "brass", (0, yc + 6., -27), n=32); o["dome2"] = lathe([(0, 0), (2.6, 0), (2.3, 1.2), (2.2, 2.6), (1.6, 3.6), (0, 4.)], "iron", (0, yc + 6., -42), n=28)
    o["foot"] = box((0, 11.2, -34), (19, 1.0, 74), "iron_d"); tk = [box((s * 8.0, 17., -40), (4.4, 10.4, 34), "rust") for s in (-1, 1)]
    for m in tk: m.paint = lambda a: np.where((np.abs(a[:, 0] - .5) > .465) | (np.abs(a[:, 1] - .5) > .44), ID["iron_d"], ID["rust"]); m.edges = [ID["iron_d"]]
    o["tl"], o["tr"] = tk; cab = box((0, 21.5, -68), (19.4, 20, 18), "rust"); cab.paint = lambda a: np.where((np.round(a[:, 2]) == 0) & (np.abs(np.abs(a[:, 0] - .5) - .33) < .10) & (np.abs(a[:, 1] - .72) < .13) | (np.round(a[:, 2]) >= 2) & (np.round(a[:, 2]) <= 3) & (np.abs(a[:, 0] - .5) < .28) & (np.abs(a[:, 1] - .70) < .18), ID["ember"], ID["rust"]); cab.edges = [ID["ember"]]; o["cab"] = cab
    o["roof"] = loft([(0, 31.6, -79), (0, 31.6, -56)], 11.2, 2.0, "iron_d", 28, sq=.8); o["beam"] = box((0, 10.4, .8), (21, 4.0, 1.8), "red_d"); o["buf"] = join([tube([(s * 7.4, 10.6, 1.4), (s * 7.4, 10.6, 3.4), (s * 7.4, 10.6, 3.5), (s * 7.4, 10.6, 4.1)], [.8, .8, 1.9, 1.9], "iron", n=22) for s in (-1, 1)])
    cc = [tube([(x * .95, 8.6, 1.4), (x * .55, 1.2, 8.6 - 3.2 * abs(x / 9) ** 1.4)], .46, "iron_l", "spear", 8) for x in np.linspace(-9, 9, 11)] + [tube([(x * .55, 1.2, 8.6 - 3.2 * abs(x / 9) ** 1.4) for x in np.linspace(-9, 9, 13)], .6, "iron_l", "spear", 8)]; o["catcher"] = join(cc)
    for s in (-1, 1): lm = lathe([(0, 0), (2.0, 0), (2.2, .4), (2.2, 2.4), (1.75, 2.5), (1.7, 2.1), (0, 2.1)], "iron_d", n=30, R=rot(X, 90)); lm.V = lm.V + [s * 5.2, 25.9 if False else 14.6, 1.6 if False else 1.2]; lm.A = np.c_[lm.V[:, 0] - s * 5.2, lm.V[:, 1] - 14.6, lm.V[:, 2]]; lm.paint = lambda a: np.where((np.hypot(a[:, 0], a[:, 1]) < 1.72) & (a[:, 2] > 2.9), np.where(np.hypot(a[:, 0], a[:, 1]) < 1.05, ID["white"], ID["glow"]), ID["brass_d"]); lm.edges = [ID["glow"], ID["white"]]; o["lamp%d" % s] = lm
    o["cyl"] = join([loft([(s * 9.4, 6.6, -13), (s * 9.4, 6.6, -4)], 2.4, 2.4, "iron", 22) for s in (-1, 1)]); return o
LAMPS = [V3(-5.2, 14.6, 3.7), V3(5.2, 14.6, 3.7)]
class Train:
    """The engine and its wagons. at: (x, z) of the engine's front; yaw 0 looks at +z; roll turns the wheels (units travelled)."""
    def __init__(s, at=(0, 0), yaw=0., roll=0., cars=3, k=1., y=0., rock=0.): s.R = rot(Y, yaw) @ rot(Z, rock); s.at = np.array([at[0], G + y, at[1]], float); s.k, s.roll, s.cars = k, roll, cars; s.w = lambda p: s.at + (np.asarray(p, float) @ s.R.T) * k
    def obj(s, **kw):
        ms = []
        for q in _loco().values(): m = copy.copy(q); m.V = s.w(q.V); ms.append(m)
        for z, r in ((-20, 4.6), (-34, 4.6), (-48, 4.6), (-6, 2.7), (-70, 2.7)):
            for x in (-6.9, 6.9): q = _wheel(r); m = copy.copy(q); m.V = s.w((q.V * [1 if x > 0 else -1, 1, 1]) @ rot(X, math.degrees(s.roll / r)).T + [x, r + .1, z]); m.T = q.T if x > 0 else q.T[:, ::-1]; ms.append(m)
        an = s.roll / 4.6
        for x in (-8.6, 8.6): c = [(x, 4.7 + 1.9 * math.sin(-an), z + 1.9 * math.cos(-an)) for z in (-20, -34, -48)]; ms.append(tube([s.w(p) for p in c], .5 * s.k, "iron_l", "spear", 8)); ms.append(tube([s.w(c[1]), s.w((x + (.6 if x > 0 else -.6), 6.6, -10))], .4 * s.k, "iron_l", "spear", 8))
        for i in range(s.cars): z = -84 - i * 52; b = box((0, 17, z - 24), (18.6, 15, 46), "stock_d"); b.paint = lambda a: np.where(np.abs(((a[:, 0] * 11) % 1) - .5) > .46, ID["ink"], np.where(a[:, 1] > .9, ID["iron_d"], ID["stock"])); b.edges = [ID["ink"]]; r = loft([(0, 24.6, z - 47.4), (0, 24.6, z - .6)], 10.4, 2.0, "iron_d", 24, sq=.8); ms += [moved_w(b, s.w), moved_w(r, s.w), moved_w(box((0, 8.4, z - 24), (17, 2, 46), "iron_d"), s.w)] + [moved_w(moved(_wheel(3.2), at=(x, 3.3, z - 24 + zz)), s.w) for zz in (-15, 15) for x in (6.9,)]
        return Obj(ms, at=s.w((0, 15, -8)), **dict(dict(sdir=(-.3, 1., .5)), **kw))
def moved_w(m, w): q = copy.copy(m); q.V = w(m.V); return q
def lampglow(im, cam, pts, r=4.2, k=.75, col="#ffd27a", reach=3.2):
    """Light round a lamp, added to the finished picture."""
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; g = np.zeros((H // 8, W // 8), np.float32)
    for p in pts:
        q = cam.proj(np.asarray(p, float)[None])[0]
        if q[2] < 1: continue
        R = cam.f / q[2] * r; d2 = ((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (R * R); g += k * (np.exp(-d2) + .16 * np.exp(-d2 / reach ** 2))
    g = cv2.resize(g, (W, H))[..., None]; return np.clip(im + (1 - im * .6) * g * np.array(bgr(col), np.float32) / 255, 0, 1)

def track(x0=0., z0=-400., z1=60., gauge=6.9, bed=True, yaw=0., missing=(), c=(0, 0), lift=None):
    """A stretch of metre-gauge line along z: rails, sleepers and a low bed of stones. missing: rails taken away, as (side, z from, z to)."""
    R = rot(Y, yaw); w = lambda p: np.asarray(p, float) @ R.T + [c[0], 0, c[1]]; ms = []; zz = np.arange(z0, z1, 7.2)
    if bed: V = np.array([(x + x0, G + y, z) for z in np.linspace(z0, z1, 24) for x, y in ((-13.5, -.1), (-11, .7), (11, .7), (13.5, -.1))]); q = tris([[j * 4 + i, j * 4 + i + 1, (j + 1) * 4 + i + 1, (j + 1) * 4 + i][::-1] for j in range(23) for i in range(3)]); ms.append(Mesh(w(V), q, np.full(len(q), ID["soil_r"]), "prop"))
    for z in zz: ms.append(moved_w(box((x0, G + 1.25, z), (20, 1.0, 2.4), "stock_d"), w))
    for sd in (-1, 1):
        cuts = sorted([(a, b) for q, a, b in missing if q == sd]); z = z0
        for a, b in cuts + [(z1, z1)]:
            if a - z > 1: ms.append(moved_w(rail(V3(x0 + sd * gauge, G + 1.75, z), V3(x0 + sd * gauge, G + 1.75, a)), w))
            z = b
    return ms
colour("soil_r", "#8a5a42"); colour("soil_rd", "#5f3a32")
def rail(a, b, up=Y, n=2):
    """One rail between two points: a flat foot, a thin web and a shiny head."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = nrm(b - a); s = nrm(np.cross(d, up)); u = np.cross(s, d); pr = [(-.62, 0), (.62, 0), (.62, .18), (.16, .30), (.16, .85), (.36, .95), (.36, 1.25), (-.36, 1.25), (-.36, .95), (-.16, .85), (-.16, .30), (-.62, .18)]; m = len(pr); V = np.array([p + s * x + u * y for p in np.linspace(a, b, n) for x, y in pr]); T = tris([[j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i] for j in range(n - 1) for i in range(m)]); cap = [[0, i + 1, i] for i in range(1, m - 1)] + [[(n - 1) * m, (n - 1) * m + i, (n - 1) * m + i + 1] for i in range(1, m - 1)]; T = np.vstack([T, cap]); q = Mesh(V, T, np.full(len(T), ID["rust"]), "prop"); q.A = np.tile(np.array(pr), (n, 1)); q.paint = lambda A: np.where(A[:, 1] > .93, ID["iron_l"], ID["rust"]); q.edges = [ID["iron_l"]]; return q
def pole(x, z, h=46.): b = V3(x, G, z); return [tube([b, b + [0, h, 0]], [.62, .46], "tarw", n=10), tube([b + [-4, h - 4, 0], b + [4, h - 4, 0]], .36, "tarw", n=8)] + [lathe([(0, 0), (.34, 0), (.42, .4), (.30, .9), (0, 1.)], "furw", b + [q, h - 3.6, 0], n=12) for q in (-3.4, 3.4)]
def wire(a, b, sag=3., n=15, r=.07): return tube([lerp(a, b, u) - [0, sag * 4 * u * (1 - u), 0] for u in np.linspace(0, 1, n)], r, "gun_d", "spear", 5)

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
def muzzle(im, cam, points):
    """A hand-drawn flash at each (3D point, size, seed)."""
    im = np.ascontiguousarray(im).astype(np.float32)
    for P, s, sd in points:
        q = cam.proj(np.asarray(P, float)[None])[0]
        if q[2] < 1: continue
        R = cam.f / q[2] * s; n = 9; r2 = np.random.default_rng(sd); a0 = r2.uniform(0, 6); L = r2.uniform(.7, 1.25, n)
        for k, c in ((1.16, "#1a0f12"), (1., "#ff9a2e"), (.66, "#ffd45c"), (.34, "#fff6dc")): P2 = np.array([q[:2] + R * (k * (L[i // 2] if i % 2 == 0 else .42)) * np.array([math.cos(a0 + i * math.pi / n), math.sin(a0 + i * math.pi / n)]) for i in range(2 * n)]); cv2.fillPoly(im, [np.round(P2 * 16).astype(np.int32)], tuple(float(v) / 255 for v in bgr(c)), cv2.LINE_AA, 4)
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

# ---------------------------------------------------------------- paper and desk
def letter(c, n, up, w=3.6, h=4.6, curl=.12, fold=0., seal=True):
    """A handwritten sheet with a red wax seal, facing n."""
    n = nrm(np.asarray(n, float)); up = nrm(np.asarray(up, float) - n * np.dot(up, n)); r = np.cross(up, n); V, A = [], []; g = np.linspace(-1, 1, 11)
    for v in g:
        for u in g: V.append(np.asarray(c, float) + r * u * w / 2 + up * v * h / 2 + n * (curl * (u * u - .3) + fold * max(0, v) ** 2)); A.append((u, v, 0))
    q = tris([[i * 11 + j, i * 11 + j + 1, (i + 1) * 11 + j + 1, (i + 1) * 11 + j] for i in range(10) for j in range(10)]); m = Mesh(np.array(V), q, np.full(len(q), ID["paper"]), "cape"); m.A = np.array(A, float)
    def pt(a):
        u, v = a[:, 0], a[:, 1]; id = np.full(len(a), ID["paper"]); k = (.80 - v) / .19; i = np.floor(k); wv = .16 * np.sin(u * 41 + i * 7) + .10 * np.sin(u * 77 + i * 3); word = np.sin(u * 13 + i * 2.7) > -.75; id[(np.abs(k - i - .5 - wv) < .13) & (i >= 0) & (i < 6) & (np.abs(u) < np.where(i == 5, .2, .78)) & word] = ID["ink"]
        if seal: d = np.hypot((u - .45) * w / 2, (v + .66) * h / 2); id[d < .48] = ID["red_d"]; id[d < .33] = ID["red"]
        return id
    m.paint = pt; m.edges = [ID["red_d"], ID["red"]]; return m
def campdesk(z=2.4, y=8.4, w=17., d=7.):
    top = box((0, G + y - .35, z), (w, .7, d), "stock"); body_ = box((0, G + (y - .7) / 2, z - .3), (w - 1.6, y - .7, d - 1.4), "stock_d"); body_.paint = lambda a: np.where((np.abs(a[:, 1] - .5) < .012) | (np.abs(a[:, 0] - .5) < .006), ID["ink"], np.where((np.abs(np.abs(a[:, 0] - .5) - .25) < .02) & (np.abs(np.abs(a[:, 1] - .5) - .25) < .05), ID["brass"], ID["stock_d"])); body_.edges = [ID["ink"], ID["brass"]]; return [top, body_]
def lantern(at, k=1.):
    at = np.asarray(at, float); return [lathe([(0, 0), (1.0 * k, 0), (1.05 * k, .3 * k), (.75 * k, .7 * k), (.5 * k, .8 * k), (0, .8 * k)], "brass_d", at, n=24), lathe([(.42 * k, .8 * k), (.75 * k, 1.5 * k), (.72 * k, 2.2 * k), (.42 * k, 3.0 * k), (.36 * k, 3.6 * k)], "glow", at, n=24), lathe([(.4 * k, 3.6 * k), (.62 * k, 3.7 * k), (.30 * k, 4.2 * k), (0, 4.25 * k)], "brass_d", at, n=20)]
