"""Where it happens. Painted places, out of focus behind the ink: Paris by day and night, the hotel, the salon, the forger's room, Vienna, a cell."""
import functools
from inkedkit import *
from inkedkit.bg import noise, lookup, Solid, raster_solids, dabs, paint3d
from inkedkit import mh as _mh
from things import tower_glyph, Leaf, hw, leg, G, V3, rnd
def rgb(h): return np.array(bgr(h), np.float32)
_made = {}
def once(name, make):
    if name not in _made: _made[name] = make()
    return _made[name]
DAY = dict(sky=[(-.02, "#fbe3bd"), (.05, "#f8d5b0"), (.14, "#efc6b2"), (.32, "#c9c8d4"), (.60, "#97bbda"), (1.0, "#6a9dcb")], ridge="#a9b0c4", ridge2="#c3bcc6", far="#cfd08f", mid="#a3ad62", near="#6f7d47", shade="#5a5068", bush="#5f7358", bushl="#a7ad74", tree="#6a7a80", sun="#fff3d0")
EVENING = dict(sky=[(-.02, "#ffd08a"), (.05, "#fbb777"), (.15, "#ee9a80"), (.32, "#c98a9c"), (.60, "#8884b2"), (1.0, "#5a66a0")], ridge="#8b7a9c", ridge2="#b08a9c", far="#d9b46e", mid="#a39256", near="#665f45", shade="#40355c", bush="#4a5560", bushl="#938060", tree="#5b5a72", sun="#ffe6a8")
NIGHTP = dict(sky=[(-.02, "#6a5f96"), (.05, "#544f8c"), (.16, "#3b3c78"), (.42, "#232a58"), (1.0, "#101634")], ridge="#2b3160", ridge2="#383e72", far="#465a7c", mid="#2f4260", near="#1a2a40", shade="#0d1126", bush="#141b38", bushl="#39466f", tree="#1a2142", sun="#fff1cc")
class Pile:
    """Painted boxes and quads. Attributes: across, up, material, tone."""
    def __init__(s): s.V, s.T, s.A = [], [], []
    def quad(s, P, mat, tone=0., uv=(0., 0.), n=(1, 1)):
        P = np.asarray(P, float); U = np.linalg.norm(P[1] - P[0]); H_ = np.linalg.norm(P[3] - P[0]); a, b = n; k = len(s.V)
        for j in range(b + 1):
            for i in range(a + 1): u, v = i / a, j / b; s.V.append((P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v); s.A.append((uv[0] + U * u, uv[1] + H_ * v, mat, tone))
        for j in range(b):
            for i in range(a): q = k + j * (a + 1) + i; s.T += [(q, q + 1, q + a + 2), (q, q + a + 2, q + a + 1)]
        return s
    def box(s, x, y, z, w, h, d, mat, top=None, tone=0., n=1):
        f = lambda a, b, e: np.array([x + a * w / 2, G + y + e, z + b * d / 2]); lo = [f(-1, 1, 0), f(1, 1, 0), f(1, -1, 0), f(-1, -1, 0)]; hi = [q + V3(0, h, 0) for q in lo]
        for i in range(4): j = (i + 1) % 4; s.quad([lo[i], lo[j], hi[j], hi[i]], mat, tone, (i * 37. + x * .3, y), (n, max(1, n // 2)))
        s.quad(hi, mat if top is None else top, tone, n=(n, n)); return s
    def solid(s, paint): return Solid(np.array(s.V), np.array(s.T), np.array(s.A), paint)
STONE_, ROOF_, GLASS_, SAND_, LEAF_, TRUNK_, WALLP, GOLD_, DARK_, COBB_ = range(10)
def city(pal, sun, lit=0., seed=5, storey=5.2, bay=4.2, grain=1.):
    """Paints Paris stone, slate roofs and windows. lit: how many windows have a light on."""
    sun = nrm(np.array(sun, float)); tx, tx2 = dabs(seed + 31, 4200, 1024, 18, 80, .24), dabs(seed + 32, 2600, 1024, 40, 170, .3); L = np.stack([rgb(q[0]) for q in pal]); D = np.stack([rgb(q[1]) for q in pal])
    def pt(a, w, n):
        u, v, m, tone = a[:, 0], a[:, 1], np.round(a[:, 2]).astype(int), a[:, 3]; t = lookup(tx, v * 30 + u * 3, u * 26 + w[:, 2] * 7) - .5; t2 = lookup(tx2, v * 15 + 200, u * 11 + 90) - .5; t, t2 = t * grain, t2 * grain; l = np.clip(n @ sun * 1.3 + .38 + t * .28 + t2 * .25 + tone, 0, 1); l = l * l * (3 - 2 * l); c = D[m] * (1 - l[:, None]) + (L[m] + (t * 30 + t2 * 26)[:, None]) * l[:, None]; vert = np.abs(n[:, 1]) < .5
        st = (m == STONE_) & vert; fl = v / storey; j = np.floor(fl); q = (u / bay) % 1; i = np.floor(u / bay); win = st & (j >= 1) & (np.abs(q - .5) < .22) & (fl - j > .18) & (fl - j < .80); door = st & (j < 1) & (np.abs(q - .5) < .33) & (fl < .80 - .22 * (np.abs(q - .5) / .33) ** 2); g = win | door; r = rnd(i * 3.1 + j * 7.7 + np.floor(w[:, 2] * .01) + seed); on = g & (r < lit); c[g] = c[g] * .30 + L[GLASS_] * .28; c[on] = rgb("#ffcf7a") * (.80 + .3 * r[on, None] / max(lit, .01)); fr = win & (np.abs(q - .5) < .018); c[fr] *= .6; bn = st & (np.abs(fl - np.round(fl)) < .035) & (fl > .7); c[bn] *= .72; rl = st & (j >= 1) & (np.abs(fl - j - .20) < .045) & (np.abs(q - .5) < .30) & ((u * 3) % 1 < .5); c[rl] = c[rl] * .4
        rf = (m == ROOF_) & vert; dm = rf & (np.abs(q - .5) < .20) & (v % 6 > .8) & (v % 6 < 3.6); c[dm] = L[STONE_] * .72; dw = rf & (np.abs(q - .5) < .11) & (v % 6 > 1.2) & (v % 6 < 3.0); c[dw] = np.where((r[dw] < lit)[:, None], rgb("#ffcf7a"), L[GLASS_] * .5)
        cb = m == COBB_
        if cb.any(): a_, b_ = w[cb, 0] / 2.3, w[cb, 2] / 1.7; k = np.floor(b_); gx = np.abs(((a_ + .5 * (k % 2)) % 1) - .5) > .43; gz = np.abs(b_ - k - .5) > .42; q_ = c[cb]; q_ += (rnd(np.floor(a_ + .5 * (k % 2)) * 3.3 + k * 9.1)[:, None] - .5) * 26; q_[gx | gz] *= .72; c[cb] = q_
        return np.clip(c, 0, 255)
    return pt
CITYD = [("#ecd9b6", "#a08c9c"), ("#8f95ad", "#565a7c"), ("#7d93a6", "#4a5674"), ("#e2cb98", "#a4906c"), ("#8f9a55", "#4a5a50"), ("#6a4a3a", "#43304a"), ("#1f6468", "#143f47"), ("#e2a73a", "#8c6230"), ("#3a2a38", "#241a2c"), ("#b9a795", "#76687c")]
CITYE = [("#f2c896", "#83688a"), ("#8c7f9c", "#4c4668"), ("#7f7f9c", "#443f62"), ("#d9b07c", "#866258"), ("#8a7f4c", "#443f50"), ("#5c3c38", "#352640"), ("#1f6468", "#143f47"), ("#e2a73a", "#8c6230"), ("#3a2a38", "#241a2c"), ("#b08d80", "#5c4c66")]
CITYN = [("#6f6c9c", "#2c2d58"), ("#3d4273", "#1c2146"), ("#2a3260", "#161b3a"), ("#565a86", "#2c3158"), ("#33466a", "#161f3c"), ("#2c2a4c", "#151632"), ("#1f4458", "#10253a"), ("#c08a3a", "#5c4430"), ("#1a1830", "#0f0e20"), ("#4a4c78", "#22264a")]
def house(P, x, z, w, h, d, r, n=1): tn = r.uniform(-.07, .07); P.box(x, 0, z, w, h, d, STONE_, ROOF_, tn, n); P.box(x, h, z, w + .8, .7, d + .8, STONE_, STONE_, .1, n); P.box(x, h + .7, z, w - 1.4, 6., d - 1.4, ROOF_, ROOF_, tn, n); [P.box(x + r.uniform(-.4, .4) * w, h + 5.5, z + r.uniform(-.2, .2) * d, 1.4, 3.6, 1.2, STONE_, DARK_, -.2) for _ in range(2)]
def ball(P, x, y, z, r, tone, ry=1.):
    n, m = 12, 6; f = lambda i, j: np.array([x + r * math.sin(i * 2 * math.pi / n) * math.sin(j * math.pi / m), G + y + r * ry * math.cos(j * math.pi / m), z + r * math.cos(i * 2 * math.pi / n) * math.sin(j * math.pi / m)])
    for i in range(n):
        for j in range(m): P.quad([f(i, j + 1), f(i + 1, j + 1), f(i + 1, j), f(i, j)], LEAF_, tone + .16 * math.sin(i * 2.7 + j * 1.9 + x), (i * 3. + x, j * 3.))
class Paris(Plain):
    """The Champ-de-Mars, with lawns, a gravel walk, chestnut trees and the city behind. The tower is not here: it is drawn in ink, see things.py."""
    def __init__(s, pal, tones, sun, lit=0., seed=3, **k):
        super().__init__(pal, seed=seed, trees=0, bushes=0, ridge=.7, **k); s.pt = city(tones, sun, lit, seed); r = np.random.default_rng(seed); s.sol = []
        for row, (z, h0) in enumerate(((-640, 27), (-560, 25))):
            P = Pile(); x = -330.
            while x < 330: w = r.uniform(26, 44); h = h0 + r.uniform(-3, 6); (abs(x + w / 2) > 74 or row == 0) and house(P, x + w / 2, z + r.uniform(-6, 6), w, h, 22, r); x += w
            q = P.solid(s.pt); q.c = np.array([0, 0, z + 11.]); s.sol.append(q)
        for z in range(-500, -90, 46):                            # both sides of the gardens, nearer and nearer
            P = Pile()
            for sd in (-1, 1): house(P, sd * (150 + r.uniform(0, 8)), z, 44, 25 + r.uniform(-3, 5), 44, r)
            for sd in (-1, 1):
                for q in (0, 1):
                    x, zz = sd * (92 + 16 * q + r.uniform(-2, 2)), z + 12 + r.uniform(-4, 4) + q * 9; P.box(x, 0, zz, 1.2, 9, 1.2, TRUNK_)
                    for i in range(4): ball(P, x + r.uniform(-4, 4), 12.5 + r.uniform(-2, 3.5), zz + r.uniform(-4, 4), r.uniform(5., 7.2), r.uniform(-.15, .12))
            q = P.solid(s.pt); q.c = np.array([0, 0, z + 0.]); s.sol.append(q)
        P = Pile(); P.quad([(-30, G + .02, 60), (30, G + .02, 60), (34, G + .02, -330), (-34, G + .02, -330)], SAND_, .3, n=(4, 300)); P.quad([(-150, G + .02, -330), (150, G + .02, -330), (150, G + .02, -540), (-150, G + .02, -540)], SAND_, .3, n=(8, 8)); s.path = P.solid(lambda a, w, n: s.pt(a, w, np.tile([0, 1., 0], (len(w), 1)))); s.path.c = np.array([0, G, 0.])
    def render(s, cam, focus=30., blur=1., t=0., turn=0.):
        im = super().render(cam, focus, blur, t, turn); coc = lambda d: blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6; return np.clip(paint3d(im, cam, s.sol, None, coc) if 0 else paint3d(flat(im, cam, s.path, coc(60.)), cam, s.sol, None, coc), 0, 1)
def flat(im, cam, sol, b):
    """Something painted on the ground: laid in before anything that stands on it."""
    q = cam.proj(sol.V); keep = (q[sol.T][:, :, 2] > .25).all(1); s2 = Solid(sol.V, sol.T[keep], sol.A, sol.paint)
    if not keep.any(): return im
    c, a, _ = raster_solids(cam, [s2]); a = a.astype(np.float32); c = cv2.GaussianBlur(c * a[..., None], (0, 0), max(1., b)); a = cv2.GaussianBlur(a, (0, 0), max(1., b)); return im * (1 - a[..., None]) + c / 255
class Street(Plain):
    """A Paris street running away from us to the river, cobbles underfoot, houses close on both sides."""
    def __init__(s, pal, tones, sun, lit=.4, seed=8, wide=27., **k):
        super().__init__(pal, seed=seed, trees=0, bushes=0, ridge=.6, **k); s.pt = city(tones, sun, lit, seed, 9.5, 8.); r = np.random.default_rng(seed); s.sol = []
        for z in range(-300, 60, 30):
            P = Pile()
            for sd in (-1, 1): house(P, sd * (wide + 15), z, 30, 52 + r.uniform(-4, 7), 29.4, r, 6); P.box(sd * (wide - 4), 0, z, 8, .7, 30, SAND_, SAND_, -.1, 6)
            q = P.solid(s.pt); q.c = np.array([0, 0, float(z)]); s.sol.append(q)
        P = Pile(); P.quad([(-wide, G + .02, 74), (wide, G + .02, 74), (wide, G + .02, -330), (-wide, G + .02, -330)], COBB_, .1, n=(6, 60)); s.path = P.solid(lambda a, w, n: s.pt(a, w, np.tile([0, 1., 0], (len(w), 1)))); s.lamps = [(sd * (wide - 7), z) for z in range(-230, 30, 46) for sd in (-1, 1)]; s.glow = lit > .2
    def render(s, cam, focus=30., blur=1., t=0., turn=0.):
        im = super().render(cam, focus, blur, t, turn); coc = lambda d: blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6; im = paint3d(flat(im, cam, s.path, 1.5), cam, [clip_near(q, cam) for q in s.sol], None, coc)
        for x, z in s.lamps: im = lamppost(im, cam, x, z, s.glow, coc)
        return np.clip(im, 0, 1)
def clip_near(sol, cam): q = cam.proj(sol.V); keep = (q[sol.T][:, :, 2] > 2.5).all(1); o = Solid(sol.V, sol.T[keep] if keep.any() else sol.T[:1], sol.A, sol.paint); o.c = sol.c; return o
def lamppost(im, cam, x, z, on, coc):
    q = cam.proj(np.array([[x, G, z], [x, G + 24, z], [x, G + 27, z]]))
    if q[:, 2].min() < 6 or not -200 < q[0, 0] < W + 200: return im
    k = cam.f / q[0, 2]; lay = np.zeros((H, W), np.float32); P = lambda p: tuple(int(v) for v in p[:2]); cv2.line(lay, P(q[0]), P(q[1]), 1., max(1, int(.8 * k)), cv2.LINE_AA); cv2.line(lay, P(q[0]), (P(q[0])[0], int(q[0, 1] - 4 * k)), 1., max(2, int(1.6 * k)), cv2.LINE_AA); cv2.fillPoly(lay, [np.array([(q[1, 0] - 1.0 * k, q[1, 1]), (q[1, 0] + 1.0 * k, q[1, 1]), (q[1, 0] + 1.6 * k, q[2, 1]), (q[1, 0], q[2, 1] - 1.4 * k), (q[1, 0] - 1.6 * k, q[2, 1])]).astype(np.int32)], 1., cv2.LINE_AA)
    a = cv2.GaussianBlur(lay, (0, 0), max(.8, coc(q[0, 2])))[..., None]; im = im * (1 - a) + rgb("#1c1a2c") / 255 * a
    if on: g = np.zeros((H // 4, W // 4), np.float32); cv2.circle(g, (int(q[1, 0] / 4), int((q[1, 1] + q[2, 1]) / 8)), max(1, int(1.2 * k / 4)), 1., -1, cv2.LINE_AA); im = im + (cv2.resize(cv2.GaussianBlur(g, (0, 0), max(1., 2.2 * k)), (W, H)) * 9)[..., None] * np.array([.25, .55, .95], np.float32) + cv2.resize(cv2.GaussianBlur(g, (0, 0), 1.2), (W, H))[..., None] * np.array([.55, .85, 1.], np.float32)
    return im

# ---------------------------------------------------------------- rooms
@functools.lru_cache(None)
def _tower_mask():
    f = Leaf(600, 900, "paper"); tower_glyph(f, 300, 880, 840); a = f.done(); return (a != a[0, 0]).astype(np.float32)
def outside(u, v, pal, tower=True, lights=0.):
    """What a window shows: sky, roofs and the tower, far off. u -1..1 across, v 0..1 up."""
    e = [0, .35, .7, 1.]; c = np.stack([np.interp(v, e, [rgb(q)[k] for q in pal["win"]]) for k in range(3)], -1); x_ = u * 3.1 + 7; b_ = np.floor(x_); q_ = np.abs(x_ - b_ - .5); r = .105 + .035 * rnd(b_ * 1.7) + .035 * np.clip((.5 - q_) * 5, 0, 1); ch = (np.abs(x_ - b_ - .25 - .5 * rnd(b_ * 3.3)) < .045); r = r + .028 * ch; m = v < r; c[m] = rgb(pal["roofs"])
    if tower: M = _tower_mask(); x, y = ((u - .12) / .62 * .5 + .5), (v - .10) / .80; k = (x > 0) & (x < 1) & (y > 0) & (y < 1); q = np.zeros(len(u)); q[k] = M[((1 - y[k]) * 899).astype(int), (x[k] * 599).astype(int)]; c = c * (1 - q[:, None]) + rgb(pal["tower"]) * q[:, None]
    return c
SALON = dict(wall="#2b6f70", wall2="#357f7c", pat="#c39a55", dado="#e9d6ac", trim="#e2a73a", floor="#b06f42", ceil="#d9c7a2", curtain="#a8283a", win=("#ffd79c", "#f3b08c", "#b79bb8", "#7f98c4"), roofs="#7a6f92", tower="#6b5a78", amb="#4b4a86", warm="#ffcf8e", style="salon", bright=.95)
SALONN = dict(SALON, win=("#565a92", "#3a4078", "#262d5c", "#151a3c"), roofs="#1d2146", tower="#141735", bright=.72)
WORKSHOP = dict(wall="#7c4a38", wall2="#8a5440", pat="#5c3630", dado="#5a3a34", trim="#3c2628", floor="#5d3a30", ceil="#3c2a30", curtain="#3f4f4a", win=("#565a92", "#3a4078", "#262d5c", "#151a3c"), roofs="#1d2146", tower="#141735", amb="#2c2b5a", warm="#ffb55e", style="brick", bright=.62)
CAFE = dict(wall="#d9bd8c", wall2="#e3ca9c", pat="#b98d56", dado="#6b3d2a", trim="#8c5a30", floor="#a9836a", ceil="#e2cfa8", curtain="#5c6a3c", win=("#f6e6c4", "#dfe0d6", "#b4cadb", "#8fb3d3"), roofs="#8d93a8", tower="#8d93a8", amb="#6f6a92", warm="#ffe2ae", style="cafe", bright=1.05)
HOME = dict(wall="#4a4f78", wall2="#535986", pat="#7a78a0", dado="#3c3450", trim="#8a6a48", floor="#5a4350", ceil="#3c3a5a", curtain="#5c2c44", win=("#6a6a9c", "#4a4f88", "#30386a", "#1c2248"), roofs="#22264c", tower="#171b3c", amb="#2b2c60", warm="#ffb870", style="salon", bright=.55)
OFFICE = dict(SALON, wall="#7a3040", wall2="#87384a", pat="#b9804a", dado="#5a3626", curtain="#3c5a4a", bright=.85)
CELL = dict(wall="#7b88a6", wall2="#8592b0", pat="#66728f", dado="#5b6784", trim="#46506e", floor="#5d6680", ceil="#4a5270", curtain="#46506e", win=("#4a5c9c", "#3a4a86", "#26336a", "#141c44"), roofs="#1a2246", tower="#1a2246", amb="#3a4478", warm="#dfe6ff", style="cell", bright=.62)
class Chamber:
    """A room: 68 across, 34 high, its back wall at z = -26. lights: points that light it. The window is in the back wall."""
    def __init__(s, p, lights=((0, 16, -6), (-20, 13, -23), (20, 13, -23)), window=(-9., 10., 9., 27.), tower=True, seed=5, bw=34., deep=26., tall=34.):
        s.p, s.L, s.t = p, np.array([(x, G + y, z) for x, y, z in lights], float), 0.; tx, tx2 = dabs(seed + 77, 4200, 1024, 20, 90, .22), dabs(seed + 78, 2600, 1024, 50, 190, .30); WARM, COOL = rgb(p["warm"]) / 255, rgb(p["amb"]) / 255; col = {k: rgb(v) for k, v in p.items() if isinstance(v, str) and v[0] == "#"}; st = p["style"]; win = window
        def tint(c, w, n, gain=1.):
            l = np.zeros(len(w))
            for i, q in enumerate(s.L): d = q - w; r = np.linalg.norm(d, axis=1); l += (1.7 if i == 0 else 1.1) * (np.clip(np.einsum("ij,ij->i", n, d) / r, 0, 1) * .65 + .35) / (1 + (r / 17.) ** 2)
            q = np.clip(l * p["bright"] * gain, 0, 1); q = (q * q * (3 - 2 * q))[:, None]; return np.clip(c * (COOL * 1.1 * (1 - q) + (WARM * .55 + .52) * q), 0, 255)
        def wall(back):
            def f(a, w, n):
                u, v = a[:, 0] - (bw if back else deep), a[:, 1]; t = lookup(tx, u * 26 + 500, v * 34) - .5; t2 = lookup(tx2, u * 13 + 590, v * 20) - .5; c = np.where((np.floor(u / 3.2) % 2 == 0)[:, None], col["wall"], col["wall2"]) + (t * 22 + t2 * 26)[:, None]
                if st == "salon": dx, dy = (u / 3.2) % 1 - .5, (v / 4.4 + .5 * (np.floor(u / 3.2) % 2)) % 1 - .5; m = (np.abs(dx) * 3.2 + np.abs(dy) * 4.4 < .62) & (v > 8); c[m] = c[m] * .35 + col["pat"] * .65; m2 = np.abs(((u / 11.3) % 1) - .5) > .475; c[m2 & (v > 8)] = col["trim"] * .92
                elif st == "brick": row = np.floor(v / 1.5); g = (np.minimum((v / 1.5) % 1, 1 - (v / 1.5) % 1) * 1.5 < .12) | (np.abs(((u + 1.3 * (row % 2)) / 2.8) % 1 - .5) > .46); c += (rnd(row * 5.1 + np.floor((u + 1.3 * (row % 2)) / 2.8 + .0) * 3.3)[:, None] - .5) * 26; c[g] *= .70
                elif st == "cafe": m = np.abs(((u / 9.) % 1) - .5) > .45; c[m] = col["trim"] + (t[m] * 30)[:, None]; mr = (np.abs(((u / 9.) % 1) - .5) < .36) & (v > 11) & (v < 25); c[mr] = c[mr] * .45 + rgb("#b9cbd2") * .55 + (t[mr] * 30)[:, None]
                elif st == "cell": row = np.floor(v / 3.2); g = (np.minimum((v / 3.2) % 1, 1 - (v / 3.2) % 1) * 3.2 < .13) | (np.abs(((u + 3. * (row % 2)) / 6.) % 1 - .5) > .478); c[g] *= .72; h_ = v < 9.; c[h_] = c[h_] * .55 + col["dado"] * .45
                if st != "cell": d = v < 7.6; c[d] = col["dado"] + (t[d] * 30 + t2[d] * 20)[:, None]; pn = d & (np.abs(((u / 5.6) % 1) - .5) < .40) & (v > 1.6) & (v < 6.2) & ~((np.abs(((u / 5.6) % 1) - .5) < .37) & (v > 1.9) & (v < 5.9)); c[pn] = c[pn] * .72; e = (np.abs(v - 7.9) < .34) | (np.abs(v - (tall - 1.4)) < .5) | (np.abs(v - (tall - 3.)) < .16); c[e] = col["trim"]
                c = tint(c, w, n)
                if back and win:
                    x0, y0, hw_, y1 = win[0], win[1], win[2] / 2, win[3]; x = (u - x0) / hw_; y = (v - y0) / (y1 - y0); fr = (np.abs(x) < 1.10) & (y > -.04) & (y < 1.04); c[fr] = tint(np.tile(col["dado"] if st != "cell" else col["trim"], (int(fr.sum()), 1)), w[fr], n[fr]); i = (np.abs(x) < 1) & (y > 0) & (y < 1); c[i] = outside(x[i], y[i], p, tower); bar = i & ((np.abs(x) < .035) | (np.abs(y - .62) < .012) | (np.abs(y - .30) < .010)) if st != "cell" else i & (np.abs(((x + 1) * 2.0) % 1 - .5) < .13); c[bar] = tint(np.tile(col["dado"] if st != "cell" else rgb("#2a3150"), (int(bar.sum()), 1)), w[bar], n[bar])
                return c
            return f
        def floor(a, w, n):
            t = lookup(tx, w[:, 0] * 24 + 500, w[:, 2] * 22 + 500) - .5
            if st in ("cell", "cafe"): k = ((np.floor(w[:, 0] / 4.6) + np.floor(w[:, 2] / 4.6)) % 2)[:, None]; c = col["floor"] * (1 - .20 * k) + (t * 24)[:, None]
            else: b = np.floor((w[:, 0] + w[:, 2]) / 2.2), np.floor((w[:, 0] - w[:, 2]) / 2.2); k = rnd(np.where(np.floor(w[:, 2] / 6) % 2 == 0, b[0], b[1]) * 1.7); c = col["floor"] * (.84 + .28 * k)[:, None] + (t * 26)[:, None]
            return tint(c, w, np.tile([0, 1., 0], (len(w), 1)))
        def ceil(a, w, n): t = lookup(tx, w[:, 0] * 24 + 500, w[:, 2] * 30 + 500) - .5; return tint(col["ceil"] + (t * 22)[:, None], w, np.tile([0, -1., 0], (len(w), 1)))
        def cloth_(a, w, n): u, v = a[:, 0], a[:, 1]; t = lookup(tx, u * 40, v * 20) - .5; f = np.sin(w[:, 0] * 3.4 + .4 * np.sin(v * .3)); c = col["curtain"] * (.80 + .24 * f)[:, None] + (t * 24)[:, None]; e = v < .9; c[e] = col["trim"] * (.8 + .2 * f)[e, None]; return tint(c, w, np.tile([0, .2, .98], (len(w), 1)), 1.1)
        o = []; g0, g1 = G, G + tall; zf = 24.
        def grid(P, f, n=8): o.append(Pile().quad(P, 0, n=(n, n)).solid(f))
        grid([(-bw, g0, -deep), (bw, g0, -deep), (bw, g1, -deep), (-bw, g1, -deep)], wall(True)); grid([(-bw, g0, zf), (-bw, g0, -deep), (-bw, g1, -deep), (-bw, g1, zf)], wall(False)); grid([(bw, g0, -deep), (bw, g0, zf), (bw, g1, zf), (bw, g1, -deep)], wall(False)); grid([(-bw, g0, zf), (bw, g0, zf), (bw, g0, -deep), (-bw, g0, -deep)], floor, 10); grid([(-bw, g1, -deep), (bw, g1, -deep), (bw, g1, zf), (-bw, g1, zf)], ceil)
        if win and st in ("salon", "cafe"):
            for sd in (-1, 1):
                x0 = win[0] + sd * (win[2] / 2 + 1.2); P = Pile(); m = 12
                for i in range(m):
                    for j in range(8):
                        f = lambda i, j: np.array([x0 + sd * ((i / m) * (4.2 + 2.2 * abs(j / 8 - .42) ** 1.2) - 1.6 + (2.2 if sd * 0 else 0) * 0), G + .5 + (win[3] + 1.4) * j / 8, -deep + 1.2 + .5 * math.sin(i * 2.1)]); P.quad([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)] if sd > 0 else [f(i + 1, j), f(i, j), f(i, j + 1), f(i + 1, j + 1)], 0, 0., (i * 1., (win[3] + 1.4) * j / 8))
                o.append(P.solid(cloth_))
            o.append(Pile().box(win[0], win[3] + 1.0, -deep + 1.3, win[2] + 9.5, 1.5, 1.8, 0).solid(lambda a, w, n: tint(np.tile(col["trim"], (len(w), 1)), w, np.tile([0, .1, 1.], (len(w), 1)))))
        s.sol = o; s.style = st
    def render(s, cam, focus=20., blur=1., t=0.):
        s.t = t; so = [clip_near(q, cam) for q in s.sol]; im, m, zb = raster_solids(cam, so, .5); im = np.where(m[..., None], im, 14.).astype(np.float32); coc = blur * 26. * abs(1 / 45. - 1 / focus) * focus / 6 * .5; im = cv2.GaussianBlur(im, (0, 0), max(.8, coc)); im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC) / 255, 0, 1)
        for i, p in enumerate(s.L[1:]):
            if s.style in ("salon", "cafe"): im = sconce(im, cam, p, t + i, blur)
        return np.clip(im, 0, 1)
def sconce(im, cam, p, t, blur=1., k_=1.):
    """A wall light: a brass arm and a glass globe, with its glow."""
    q = cam.proj(np.asarray(p, float)[None])[0]
    if q[2] < 3 or not (-400 < q[0] < W + 400): return im
    k = cam.f / q[2] * k_; yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; g = np.exp(-(((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (6 * k) ** 2)) * .34; im = im + cv2.resize(g, (W, H))[..., None] * np.array([.25, .55, .90], np.float32); lay = np.zeros((H, W), np.float32); cv2.ellipse(lay, ((float(q[0]), float(q[1] + 2.2 * k)), (float(1.1 * k), float(2.6 * k)), 0.), 1., -1, cv2.LINE_AA); a = cv2.GaussianBlur(lay, (0, 0), 1.5 + 4 * blur)[..., None]; im = im * (1 - a) + rgb("#b98436") / 255 * a; lay[:] = 0; cv2.ellipse(lay, ((float(q[0]), float(q[1])), (float(2.2 * k), float(2.7 * k)), 0.), 1., -1, cv2.LINE_AA); a = cv2.GaussianBlur(lay, (0, 0), 2 + 4 * blur)[..., None]; return im * (1 - a) + np.array([.62, .90, 1.], np.float32) * a
class Top:
    """A table top from above. kind: wood, blotter, marble, felt. pool: where the lamplight falls (x, z, radius)."""
    def __init__(s, kind="wood", y=0., pool=(0, 0, 13.), warm="#ffd39a", cool="#3d2f5e", seed=4, low=.30): s.k, s.y, s.pool, s.warm, s.cool, s.low = kind, y, pool, rgb(warm) / 255, rgb(cool) / 255, low; s.t1, s.t2 = dabs(seed + 40, 4200, 1024, 24, 110, .10), dabs(seed + 41, 2600, 1024, 40, 170, .3)
    def render(s, cam, focus=20., blur=1., t=0.):
        h2, w2 = H // 2, W // 2; yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32); yy, xx = yy * 2 + 1, xx * 2 + 1; dx, dy = (xx - W / 2 - cam.shift[0]) / cam.f, -(yy - H / 2 - cam.shift[1]) / cam.f; D = dx[..., None] * cam.R[0] + dy[..., None] * cam.R[1] + cam.R[2]; T = (s.y - cam.pos[1]) / np.minimum(D[..., 1], -1e-3); T = np.minimum(T, 400); X_, Z_ = (cam.pos[0] + D[..., 0] * T).ravel(), (cam.pos[2] + D[..., 2] * T).ravel(); d = T.ravel()
        a, b = lookup(s.t1, X_ * 22 + 4000, Z_ * 40 + 4000) - .5, lookup(s.t2, X_ * 9 + 4000, Z_ * 12 + 4000) - .5
        def wood(): p = np.floor(Z_ / 5.2); c = rgb("#9c5531") * (.90 + .20 * rnd(p * 3.1))[:, None] + (a * 44 + b * 30)[:, None]; g = np.abs(Z_ / 5.2 - p - .5) > .485; c[g] *= .5; gr = np.abs(np.sin(Z_ * 2.6 + .9 * np.sin(X_ * .25 + p) + p * 4)) < .045; c[gr] *= .80; return c
        if s.k == "marble": v = np.abs(np.sin(X_ * .35 + Z_ * .5 + 1.9 * np.sin(X_ * .16 - Z_ * .27 + 1) + b * 2.2)); c = rgb("#ddd3cb") + (a * 14 + b * 26)[:, None]; c[v < .07] = c[v < .07] * .80; r = np.hypot(X_, Z_ + 1.); e = r > 14.5; c[e] = rgb("#8c5f3a") * .9; f = r > 15.4; c[f] = rgb("#5a4048") + (a * 24)[f, None]
        elif s.k == "blotter": c = wood(); i = (np.abs(X_) < 15) & (np.abs(Z_ + .5) < 11.5); c[i] = rgb("#34695a") + (a * 14 + b * 22)[i, None]; e = i & ((np.abs(np.abs(X_) - 13.9) < .16) & (np.abs(Z_ + .5) < 10.5) | (np.abs(np.abs(Z_ + .5) - 10.4) < .16) & (np.abs(X_) < 14)); c[e] = rgb("#d9a645")
        else: c = wood()
        l = np.clip(1.25 - np.hypot(X_ - s.pool[0], Z_ - s.pool[1]) / s.pool[2], 0, 1) + b * .10; l = np.clip(l, s.low, 1)[:, None]; c = c * (s.cool * 1.15 * (1 - l) + (s.warm * .55 + .50) * l); im = np.clip(c, 0, 255).reshape(h2, w2, 3).astype(np.float32); coc = lambda q: blur * 26. * abs(1 / max(q, 3.) - 1 / focus) * focus / 6
        far = cv2.GaussianBlur(im, (0, 0), 6.); w = np.clip(np.abs(1 / np.maximum(T, 4) - 1 / focus) * focus * 1.7 * blur, 0, 1)[..., None].astype(np.float32); im = im * (1 - w) + far * w; return np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC) / 255, 0, 1)

# ---------------------------------------------------------------- the hotel on the square
class Crillon(Plain):
    """The Hôtel de Crillon on the Place de la Concorde: an arcade below, a long row of tall columns above it, a pediment at the end."""
    def __init__(s, pal=EVENING, tones=CITYE, at=-92., **k):
        super().__init__(dict(pal, far="#dcb894", mid="#b88e78", near="#6f5058"), seed=21, trees=0, bushes=0, ridge=.6, **k); P = Pile(); z = at; n = 11; bay = 13.; w = n * bay; r = np.random.default_rng(2)
        P.box(0, 0, z - 14, w + 44, 78, 20, LEAF_, ROOF_, -.1, 4); P.box(0, 0, z - 1, w + 44, 24.5, 6, STONE_, STONE_, .05, 4); P.box(0, 24.5, z + 1.5, w + 46, 2.4, 9, STONE_, STONE_, .16, 4); P.box(0, 71, z - 1, w + 46, 7.5, 9, STONE_, STONE_, .10, 4); P.box(0, 78.5, z + .5, w + 48, 1.8, 12, STONE_, STONE_, .2, 4)
        for i in range(n):                                       # arches, then tall windows between the columns
            x = (i - (n - 1) / 2) * bay; m = 10
            for j in range(m): a0, a1 = math.pi * j / m, math.pi * (j + 1) / m; P.quad([(x, G + 13.5, z + 2.2), (x + 4.1 * math.cos(a0), G + 13.5 + 4.1 * math.sin(a0), z + 2.2), (x + 4.1 * math.cos(a1), G + 13.5 + 4.1 * math.sin(a1), z + 2.2), (x, G + 13.5, z + 2.2)], DARK_, .1)
            P.quad([(x - 4.1, G, z + 2.2), (x + 4.1, G, z + 2.2), (x + 4.1, G + 13.6, z + 2.2), (x - 4.1, G + 13.6, z + 2.2)], DARK_, .1); P.quad([(x - 2.7, G + 30, z - 3.8), (x + 2.7, G + 30, z - 3.8), (x + 2.7, G + 47, z - 3.8), (x - 2.7, G + 47, z - 3.8)], GLASS_, .3 if r.random() < .6 else 1.); P.quad([(x - 2.4, G + 53, z - 3.8), (x + 2.4, G + 53, z - 3.8), (x + 2.4, G + 63, z - 3.8), (x - 2.4, G + 63, z - 3.8)], GLASS_, .3)
        for i in range(n + 1):
            x = (i - n / 2) * bay; m = 10
            for (r0, r1, y0, y1) in ((2.5, 2.5, 26.9, 28.6), (2.0, 1.75, 28.6, 68), (1.75, 2.8, 68, 71)):
                for j in range(m): a0, a1 = j * 2 * math.pi / m, (j + 1) * 2 * math.pi / m; P.quad([(x + r0 * math.sin(a0), G + y0, z + 2.6 + r0 * math.cos(a0)), (x + r0 * math.sin(a1), G + y0, z + 2.6 + r0 * math.cos(a1)), (x + r1 * math.sin(a1), G + y1, z + 2.6 + r1 * math.cos(a1)), (x + r1 * math.sin(a0), G + y1, z + 2.6 + r1 * math.cos(a0))], WALLP, .22)
        for i in range(24): P.box((i - 11.5) * 8, 80.3, z + 3, 6.6, 3.4, .8, STONE_, STONE_, .1)
        t2 = list(tones); t2[WALLP] = t2[STONE_]; t2[GLASS_] = ("#ffcf7a", "#6f6a8c"); t2[LEAF_] = ("#c08c78", "#7a5670"); base = city(t2, (-.75, .35, .55), 0., 21, 999., 999., .38); s.at = at
        s.big = P.solid(base); s.big.c = np.array([0, 0, at])
    def render(s, cam, focus=60., blur=1., t=0., turn=0.):
        im = super().render(cam, focus, blur, t, turn); coc = lambda d: blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6; return np.clip(paint3d(im, cam, [s.big], None, coc), 0, 1)

def paris(m="day"):
    if m == "night": return once("pn", lambda: Paris(NIGHTP, CITYN, (.4, .7, .4), .42, stars=True, moon=(-.22, .46)))
    if m == "evening": return once("pe", lambda: Paris(EVENING, CITYE, (-.7, .5, .5), .10, sun_az=(-.30, .16)))
    return once("pd", lambda: Paris(DAY, CITYD, (-.7, .6, .55), 0., sun_az=(-.34, .42)))
def street(m="night"): return once("st" + m, lambda: Street(NIGHTP, CITYN, (.3, .8, .5), .30, stars=True, moon=(.24, .62)))
def crillon(): return once("cr", lambda: Crillon(sun_az=(-.5, .30)))
def salon(): return once("salon", lambda: Chamber(SALON))
def salon_night(): return once("salonn", lambda: Chamber(SALONN))
def workshop(): return once("work", lambda: Chamber(WORKSHOP, ((3, 11, -2), (3, 11, -2)), (14., 12., 7., 24.), seed=9))
def cafe(): return once("cafe", lambda: Chamber(CAFE, ((0, 18, 0), (-13, 17, -24), (14, 17, -24)), (1., 9., 14., 27.), False, seed=11))
def home(): return once("home", lambda: Chamber(HOME, ((9, 12, 2), (17, 15, -24)), (-7., 10., 9., 27.), True, seed=13))
def office(): return once("office", lambda: Chamber(OFFICE, ((4, 14, 2), (-20, 15, -24), (20, 15, -24)), (-6., 11., 9., 26.), True, seed=15))
def cell(): return once("cell", lambda: Chamber(CELL, ((-4, 22, -20), (-4, 22, -20)), (-4., 17., 7., 26.), False, seed=17))
def desk(kind="wood", **k): return once(("top", kind, tuple(sorted(k.items()))), lambda: Top(kind, **k))
def wien(): return once("wien", lambda: Plain(dict(NIGHTP, far="#4b5a80", mid="#2f3d62"), seed=31, trees=0, bushes=150, stars=True, moon=(.20, .34), ridge=1.6, keep=lambda x, z: z < -46))
