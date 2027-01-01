"""What people wear on their heads that is not part of the body: the Sultan's turban and the princess's hair."""
import functools
from inkedkit import *
from inkedkit.draw import prep
from inkedkit.ink3d import Mesh, tris

@functools.lru_cache(None)
def _skull(kind):
    D = prep(kind); u = np.unique(D["T"]); u = u[D["parts"]["head"][u] > .5]; q = D["R"][u] - D["hc"]; b = q[(q[:, 1] > .85) & (q[:, 1] < 1.2)]; f, k = b[:, 2].max(), b[:, 2].min(); return np.abs(b[:, 0]).max() + .10, (f - k) / 2 + .10, (f + k) / 2, q[:, 1].max()
def onhead(p, V, tip=(0, 0, 0)): R = p.Rg["head"] @ euler(*tip); return np.asarray(V, float) @ R.T + p.P["head"]
def _shell(rings, col, name="hat"):
    n = len(rings[0]); V = np.vstack(rings); m = Mesh(V, tris([[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rings) - 1) for i in range(n)]), np.full(2 * n * (len(rings) - 1), ID[col]), name); m.A = np.c_[np.tile(np.linspace(0, 1, n, endpoint=False), len(rings)), np.repeat(np.arange(len(rings)), n), V[:, 1]]; return m
def turban(p, col="ivory", band="velvet", trim="gild", k=1., tail=True, t=0.):
    """A big wound turban: folds that cross over the brow, thin stripes of gold, one end hanging behind."""
    rx, rz, zc, top = _skull(p.b.kind); n = 72; th = np.linspace(np.pi, 3 * np.pi, n, endpoint=False); s, c = np.sin(th), np.cos(th); y0 = .74; H_ = (top - y0) + .62 * k
    def ring(q, h): b = 1 + .05 * np.sin(th * 3 + h * 9) * np.sin(np.pi * min(1, h * 1.1)); return np.c_[s * rx * q * b, np.full(n, y0 + H_ * h) - .10 * c * (1 - h) + .10 * np.clip(-c, 0, 1), c * rz * q * b + zc - .10 * h]
    m = _shell([ring(q, h) for q, h in ((1.0, 0.), (1.16, .06), (1.32 * k, .20), (1.40 * k, .36), (1.38 * k, .54), (1.24 * k, .72), (.96 * k, .87), (.58 * k, .96), (.02, 1.))], col)
    def pt(a):
        h = (a[:, 2] - y0) / H_; w = h * 4.4 + 2 * a[:, 0]; f = w % 1; i = np.full(len(a), ID[col]); g = np.floor(w).astype(int) % 2 == 0; i[(np.abs(f - .5) < .16) & g] = ID[band]; i[(np.abs(np.abs(f - .5) - .22) < .045) & g] = ID[trim]; i[np.abs(f - .5) > .47] = ID["ivory_d"]; return i
    m.paint = pt; m.edges = [band, trim, "ivory_d"]; m.edges = [ID[e] for e in m.edges]; o = [m]
    if tail:
        V = np.array([(x * (.34 + .10 * v), y0 + .25 - 1.9 * v, zc - rz * 1.18 - .18 * v + .06 * math.sin(3 * v + t * 2)) for v in np.linspace(0, 1, 8) for x in np.linspace(-1, 1, 7)]); q = tris([[j * 7 + i, j * 7 + i + 1, (j + 1) * 7 + i + 1, (j + 1) * 7 + i] for j in range(7) for i in range(6)]); o.append(Mesh(V, q, np.full(len(q), ID[col]), "cape"))
    for q in o: q.V = onhead(p, q.V)
    return o
def buns(p):
    """Two round knots of hair, each with a gold ring, and a gold chain over the brow."""
    rx, rz, zc, top = _skull(p.b.kind); o = []
    for sg in (-1, 1):
        a = np.linspace(-math.pi / 2, math.pi / 2, 11); m = lathe([(max(1e-3, math.cos(q) * .44), math.sin(q) * .42) for q in a], "hair", (0, 0, 0), "hat", 22); R = rot(Z, -34 * sg); c = np.array([sg * rx * .62, top + .16, zc - .12]); m.V = m.V @ R.T + c; g = lathe([(.24, -.36), (.34, -.36), (.34, -.22), (.24, -.22)], "gild", (0, 0, 0), "hat", 22); g.V = g.V @ R.T + c; o += [m, g]
    th = np.linspace(-1.35, 1.35, 22); o.append(tube([(math.sin(x) * rx * .985, 1.02 + .10 * math.cos(x) - .16 * math.exp(-(x / .16) ** 2) * 0, math.cos(x) * rz * .955 + zc) for x in th], .045, "gild", "hat", 8)); d = lathe([(0, -.10), (.09, 0), (0, .10)], "gild", (0, 1.0, rz * 1.0 + zc), "hat", 12); o.append(d)
    for q in o: q.V = onhead(p, q.V)
    return o
HEADGEAR = dict(sultan=lambda p, t: turban(p, t=t), princess=lambda p, t: buns(p))
