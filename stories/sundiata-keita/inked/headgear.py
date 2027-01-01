"""What people wear that is not part of the body: the sorcerer's horned cap, and the red leather amulet that Sundiata keeps from childhood."""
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
def horns(p):
    """A close dark cap with a band of shells and two long horns that sweep out and up."""
    rx, rz, zc, top = _skull(p.b.kind); n = 64; th = np.linspace(np.pi, 3 * np.pi, n, endpoint=False); s, c = np.sin(th), np.cos(th); y0 = .72
    def ring(q, h): return np.c_[s * rx * q, np.full(n, y0 + h) + .08 * c * (1 - min(1, h / .3)), c * rz * q + zc]
    H_ = top - y0 + .14; m = _shell([ring(q, h * H_) for q, h in ((1.02, 0.), (1.10, .04), (1.12, .22), (1.08, .45), (.92, .68), (.66, .86), (.34, .97), (.02, 1.))], "night_d")
    def pt(a): h = (a[:, 2] - y0); return np.where(h < .24, np.where(np.abs(((a[:, 0] * 22) % 1) - .5) < .34, ID["shell"], ID["night_d"]), np.where((h > .27) & (h < .33), ID["blood"], ID["night_d"]))
    m.paint = pt; m.edges = [ID["shell"], ID["night_d"], ID["blood"]]; o = [m]
    from things import loft
    for sg in (-1, 1):
        P = catmull(np.array([(sg * rx * .72, top - .06, zc), (sg * rx * 1.18, top + .22, zc - .04), (sg * rx * 1.62, top + .72, zc - .02), (sg * rx * 1.70, top + 1.30, zc + .06), (sg * rx * 1.42, top + 1.80, zc + .20)], float), 5); k = len(P); r = .27 * (1 - np.linspace(0, 1, k) ** 1.5) + .015; q = loft(P, r, r, "bone", 18, name="hat"); q.paint = lambda a, K=k: np.where((np.abs(((a[:, 2] * .62) % 1) - .5) < .09) & (a[:, 2] < K * .62), ID["bone_d"], np.where(a[:, 2] > K * .74, ID["night_d"], ID["bone"])); q.edges = [ID["bone_d"], ID["night_d"]]; o.append(q)
    for q in o: q.V = onhead(p, q.V)
    return o
def amulet(p, k=1., out=.26):
    """A red leather packet on a cord round the neck."""
    F = p.Rg["spine01"] if "spine01" in p.Rg else p.Rg["root"]; nk = p.P["neck01"]; from things import box, moved
    b = p.b; h = b.head; f = lambda q: nk + F @ (np.asarray(q, float) * k); z = 1.02 / k * (h["upperarm01.L"][0] / 1.55) + out / k - .28; c = f((0, -1.75, z)); m = box((0, 0, 0), (.62 * k, .74 * k, .20 * k), "red_"); m.paint = lambda a: np.where((np.abs(a[:, 0] - .5) > .40) | (np.abs(a[:, 1] - .5) > .40), ID["red_d"], np.where(np.hypot(a[:, 0] - .5, a[:, 1] - .5) < .15, ID["shell"], ID["red_"])); m.edges = [ID["red_d"], ID["shell"]]; m = moved(m, F, c)
    return [m] + [tube(catmull(np.array([c + F @ V_(sg * .12, .30, 0) * k, f((sg * .42, -.95, z * .97)), f((sg * .68, -.10, z * .52)), f((sg * .55, .12, -.25))]), 5), .045 * k, "lea_d", "spear", 7) for sg in (-1, 1)]
def V_(*a): return np.array(a, float)
