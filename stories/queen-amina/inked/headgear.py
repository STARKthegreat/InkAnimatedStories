"""What people wear on the head that is not part of the body: Amina's rolled band and its long tail, turbans, and the riders' padded helmets with feathers."""
import functools
from inkedkit import *
from inkedkit.draw import prep
from inkedkit.ink3d import Mesh, tris
from inkedkit.mh import euler
from things import loft, ball, V3, plump

@functools.lru_cache(None)
def _skull(kind):
    D = prep(kind); u = np.unique(D["T"]); u = u[D["parts"]["head"][u] > .5]; q = D["R"][u] - D["hc"]; b = q[(q[:, 1] > .85) & (q[:, 1] < 1.2)]; f, k = b[:, 2].max(), b[:, 2].min(); return np.abs(b[:, 0]).max() + .10, (f - k) / 2 + .10, (f + k) / 2, q[:, 1].max()
def onhead(p, V, tip=(0, 0, 0)): R = p.Rg["head"] @ euler(*tip); return np.asarray(V, float) @ R.T + p.P["head"]
def _shell(rings, col, name="hat"):
    n = len(rings[0]); V = np.vstack(rings); m = Mesh(V, tris([[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rings) - 1) for i in range(n)]), np.full(2 * n * (len(rings) - 1), ID[col]), name); m.A = np.c_[np.tile(np.linspace(0, 1, n, endpoint=False), len(rings)), np.repeat(np.arange(len(rings)), n), V[:, 1]]; return m
def roll(p, cols=("cot", "cot_d"), y=.80, r=.30, k=1., tilt=.16, wraps=9, grow=0., fold=.10):
    """A thick band of cloth wound round the brow: fatter behind, with the turns of the cloth showing."""
    rx, rz, zc, top = _skull(p.b.kind); n, m = 73, 15; th = np.linspace(math.pi, 3 * math.pi, n); ph = np.linspace(math.pi, 3 * math.pi, m); V, A = [], []
    for i, a in enumerate(th):
        s, c = math.sin(a), math.cos(a); fat = r * (1 + .22 * max(0, -c) + fold * abs(math.sin(a * wraps / 2))); q = V3(s * (rx * k + fat * .45), y + tilt * c, c * (rz * k + fat * .45) + zc); o = nrm(V3(s / rx, 0, c / rz))
        for j, b in enumerate(ph): V.append(q + o * fat * math.cos(b) * .85 + Y * fat * math.sin(b) * 1.12); A.append((a / (2 * math.pi), b / (2 * math.pi), 0))
    m_ = Mesh(onhead(p, np.array(V)), tris([[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(n - 1) for j in range(m - 1)]), np.full(2 * (n - 1) * (m - 1), ID[cols[0]]), "hat", border=False); m_.T = m_.T[:, ::-1]; m_.A = np.array(A); m_.paint = lambda a: np.where(np.abs(((a[:, 0] * wraps + a[:, 1] * 1.) % 1) - .5) > .455, ID[cols[1]], ID[cols[0]]); m_.edges = [ID[cols[1]]]; return m_
def dome(p, cols=("cot", "cot_d"), y=.80, h=.55, k=1.04, turns=3.):
    """The top of a turban: cloth wound over the crown."""
    rx, rz, zc, top = _skull(p.b.kind); n = 60; th = np.linspace(math.pi, 3 * math.pi, n, endpoint=False); s, c = np.sin(th), np.cos(th); H_ = top - y + h; R = [np.c_[s * rx * k * q, y + H_ * u + 0 * th, c * rz * k * q + zc] for q, u in ((1., 0.), (1.05, .2), (1.03, .45), (.88, .70), (.60, .90), (.28, .985), (.02, 1.))]; m = _shell(R, cols[0]); m.V = onhead(p, m.V); m.paint = lambda a: np.where(np.abs(((a[:, 0] * turns + a[:, 1] * .55) % 1) - .5) > .46, ID[cols[1]], ID[cols[0]]); m.edges = [ID[cols[1]]]; return m
def tail(p, cols=("cot", "cot_d"), at=(-.25, .75, -1.0), L=5.2, w=.62, t=0., flow=0., side=0., back=None, bars=None, seed=0):
    """The loose end of the cloth: hangs down the back, or streams out behind when the wind takes it (flow 0..1). back: the way the wind blows, in the world."""
    b = onhead(p, [at])[0]; bk = nrm(np.asarray(back if back is not None else p.Rg["head"] @ V3(0, 0, -1), float)); n = 11; P = []
    for i in range(n): u = i / (n - 1); q = u * L; wv = math.sin(t * 8.5 - u * 5 + seed) * u; hang = b + p.Rg["head"] @ V3(side * u, 0, -.35 * min(1, u * 5)) - Y * q * .96 + bk * .18 * q + X * .12 * math.sin(t * 2 + u * 3) * u; blow = b + bk * q * .96 + Y * (.55 * wv + .25 * q * .3 - .10 * q * u) + np.cross(bk, Y) * .5 * math.cos(t * 7 - u * 4) * u; P.append(lerp(hang, blow, flow))
    m = loft(P, np.linspace(w * .62, w, n), .07, cols[0], 14, up=nrm(lerp(p.Rg["head"] @ V3(0, 0, -1), np.cross(bk, Y) + Y * .25, flow)), name="hat"); L_ = L
    m.paint = lambda a: np.where((a[:, 1] > L_ * .80) & ((a[:, 1] * 3.2) % 1 < .5), ID[bars or cols[1]], ID[cols[0]]); m.edges = [ID[bars or cols[1]]]; return m
def helm(p, cols=("qred", "qred_d"), feathers="qcream", n_=5, t=0., flow=0., cup="brass"):
    """A padded helmet: rolls of bound rag, one on another, with a metal cup on top and ostrich feathers."""
    rx, rz, zc, top = _skull(p.b.kind); n = 60; th = np.linspace(math.pi, 3 * math.pi, n, endpoint=False); s, c = np.sin(th), np.cos(th); y0 = .60; H_ = top - y0 + .62; prof = []; N_ = 5
    for i in range(N_): u0 = i / N_; q = 1.12 * (1 - u0 ** 2.3 * .72); prof += [(q * .97, u0), (q * 1.09, u0 + .35 / N_), (q * 1.07, u0 + .68 / N_)]
    prof += [(.30, 1.0), (.02, 1.04)]; m = _shell([np.c_[s * rx * q, y0 + .08 * c + H_ * u, c * rz * q + zc] for q, u in prof], cols[0]); m.V = onhead(p, m.V); m.paint = lambda a: np.where(np.abs(((a[:, 0] * 16 + np.floor(a[:, 1] / 3) * .5) % 1) - .5) > .44, ID[cols[1]], ID[cols[0]]); m.edges = [ID[cols[1]]]; tip = onhead(p, [(0, y0 + H_ * .98, zc)])[0]; R = p.Rg["head"]; o = [m, loft([tip - R @ V3(0, .30, 0), tip + R @ V3(0, .1, 0), tip + R @ V3(0, .55, 0)], [.52, .40, .05], [.52, .40, .05], cup, 16, name="hat")]
    for j in range(n_): a = (j - (n_ - 1) / 2) * .30; w_ = .15 * math.sin(t * 5 + j) - .55 * flow; d = lambda q, b: R @ V3(math.sin(a) * q, q * 1.0, b); o.append(plump([tip, tip + d(.8, .10 * 1 + w_ * .2), tip + d(1.7, .1 + w_ * .8), tip + d(2.4, .35 + w_ * 1.7), tip + d(2.55, .75 + w_ * 2.2)], [.05, .20, .34, .32, .06], [.04, .08, .10, .10, .03], feathers if j % 2 == 0 else cols[0], 12, 4, up=R @ Z, name="hat"))
    return o
def rings(p, r=.26, col="gold_l", y=-.42, z=.02, fat=.075):
    """Earrings."""
    rx, *_ = _skull(p.b.kind); return []
def necklace(p, cols=("red_", "gold"), r=1.05, drop=.55, n=26, size=.17, y=.05, big=None):
    """Beads round the neck, lying on the chest."""
    R = p.Rg.get("spine01", p.Rg["neck01"]); c = p.P["neck01"]; o = []; rk = p.b.head["head"][1] - p.b.head["neck01"][1]
    for i in range(n): a = 2 * math.pi * i / n; s, q = math.sin(a), math.cos(a); o.append(ball(c + R @ V3(s * r, y - drop * max(0, q) ** 1.5, q * r * 1.02 + .18), size * (1.35 if i == 0 and big else 1), (big if i == 0 and big else cols[i % len(cols)]), n=9))
    return o
