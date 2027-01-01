"""What people wear on the head that is not part of the body: Sango's brass crown and the soft caps of the men of Oyo."""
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
def crown(p, y=.74, k=1.05, h=.50, n=7):
    """A crown of beaten brass: a broad band, seven upright blades, a row of red and white beads."""
    rx, rz, zc, top = _skull(p.b.kind); m = 64; th = np.linspace(0, 2 * math.pi, m, endpoint=False); s, c = np.sin(th), np.cos(th); tl = .15 * c; R = [np.c_[s * (rx * k + g), y + u + tl, c * (rz * k + g) + zc] for g, u in ((.02, 0.), (.09, .02), (.10, .10), (.07, .30), (.11, .38), (.10, .44), (-.02, .44), (-.02, .0), (.02, 0.))]
    b = _shell(R, "bras"); b.V = onhead(p, b.V); b.paint = lambda a: np.where((a[:, 1] > 2.2) & (a[:, 1] < 2.8) & (np.abs(((a[:, 0] * 22) % 1) - .5) < .30), np.where(np.floor(a[:, 0] * 22) % 2 > 0, ID["wht"], ID["alari"]), np.where((np.abs(a[:, 1] - 2.0) < .12) | (np.abs(a[:, 1] - 3.0) < .10), ID["bras_d"], ID["bras"])); b.edges = [ID["wht"], ID["alari"], ID["bras_d"]]; o = [b]
    for i in range(n):
        a = (i - (n - 1) / 2) * math.radians(33); q = V3(math.sin(a) * (rx * k + .05), y + .40 + .15 * math.cos(a), math.cos(a) * (rz * k + .05) + zc); u = nrm(V3(math.sin(a) * .18, 1, math.cos(a) * .18)); L = h * (1.35 - .16 * abs(i - (n - 1) / 2)); P = onhead(p, [q + u * L * v for v in (0, .25, .55, .82, 1.)]); f = p.Rg["head"] @ nrm(V3(math.cos(a), 0, -math.sin(a))); bl = loft(P, [.13, .17, .19, .12, .01], [.035, .04, .04, .035, .01], "bras", 12, up=np.cross(P[-1] - P[0], f)); bl.paint = lambda a, w=.5: np.where(np.abs(np.abs(np.cos(a[:, 0] * 2 * math.pi)) - 1) < .02, ID["bras_l"], ID["bras"]); bl.edges = [ID["bras_l"]]; o += [bl, ball(P[-1], .075, "alari", n=10)]
    return o
def gobi(p, cols, side=1, y=.84, k=1.05, h=2.1):
    """A soft tall cap that folds over to one side."""
    rx, rz, zc, top = _skull(p.b.kind); n = 48; th = np.linspace(0, 2 * math.pi, n, endpoint=False); s, c = np.sin(th), np.cos(th); R = []
    for u in np.linspace(0, 1, 11): q = (1.02 + .06 * math.sin(u * 3)) * (1 - max(0, u - .74) / .26 * .97) ** (.6 if u < 1 else 1); bend = side * (.95 * max(0, u - .30) ** 1.5); R.append(np.c_[s * rx * k * q + bend, y + .14 * c * (1 - u) + h * (u - .42 * max(0, u - .35) ** 1.3) + .10 * s * -side * u, c * rz * k * q + zc - .10 * u])
    m = _shell(R, cols[0]); m.V = onhead(p, m.V); m.paint = lambda a: np.where((a[:, 1] < .9) | (np.abs(a[:, 1] - 6.4 - 1.2 * np.sin(a[:, 0] * 2 * math.pi + 1)) < .16), ID[cols[1]], ID[cols[0]]); m.edges = [ID[cols[1]]]; return m
def abeti(p, cols, y=.84, k=1.05):
    """The dog-eared cap: round on top, with two pointed flaps that stand out over the ears."""
    rx, rz, zc, top = _skull(p.b.kind); n = 48; th = np.linspace(0, 2 * math.pi, n, endpoint=False); s, c = np.sin(th), np.cos(th); H_ = top - y + .42; m = _shell([np.c_[s * rx * k * q, y + .12 * c * (1 - u) + H_ * u, c * rz * k * q + zc] for q, u in ((1., 0.), (1.04, .25), (.98, .55), (.76, .82), (.40, .96), (.02, 1.))], cols[0]); m.V = onhead(p, m.V); m.paint = lambda a: np.where(np.abs(((a[:, 0] * 12) % 1) - .5) > .455, ID[cols[1]], ID[cols[0]]); m.edges = [ID[cols[1]]]; o = [m]
    for sg in (-1, 1): q = V3(sg * rx * k * .98, y + .30, zc); P = onhead(p, [q + V3(sg * .02, .25, 0), q + V3(sg * .16, .16, 0), q + V3(sg * .55, .02, 0), q + V3(sg * 1.05, -.16, .02)]); f = loft(P, [.07, .08, .07, .02], [.50, .58, .36, .02], cols[1], 20, up=p.Rg["head"] @ V3(0, 1, 0)); o.append(f)
    return o
