"""Where it happens: a red clay Hausa city with its long wall and gates, the lanes and the ruler's yard, the dry grassland."""
import copy, functools
from inkedkit import *
from inkedkit.bg import noise, lookup, raster_solids, hut, paint3d
from things import V3
G_ = GROUND

DAY = dict(sky=[(-.02, "#fdeec4"), (.07, "#f0e3bf"), (.20, "#a9d4cf"), (.48, "#5fafc4"), (1.0, "#2f7ea6")], ridge="#b98a52", ridge2="#c9a878", far="#dcb35c", mid="#d29a4a", near="#bb7a3c", shade="#6a4238", bush="#8a7a34", bushl="#e2bd56", tree="#5e6a30", sun="#fff6d2", h1="#d8bd90", h2="#c79c62", h3="#a88246", mist="#fbe9be", wat="#6fb4bf")
MORN = dict(DAY, sky=[(-.02, "#ffe9b4"), (.07, "#ffd49a"), (.20, "#f0b795"), (.46, "#8fb2c4"), (1.0, "#4a86ae")], far="#dcae62", mid="#c98f4e", near="#a96b3e", shade="#573a40", mist="#ffe0ae", h1="#e0b48c", h2="#c08c62", h3="#96704a")
DUSK = dict(sky=[(-.02, "#ffb25a"), (.07, "#f58148"), (.20, "#c65458"), (.46, "#6c3f70"), (1.0, "#272c5a")], ridge="#6a3f50", ridge2="#8d4f56", far="#a96a44", mid="#8a5040", near="#5a3038", shade="#231c3e", bush="#46303c", bushl="#a87848", tree="#2c2438", sun="#ffdc98", h1="#a4585c", h2="#734456", h3="#4a3048", mist="#f4915a", wat="#c86a4c")
NIGHT = dict(sky=[(-.02, "#3f6a86"), (.07, "#2c5072"), (.20, "#1d375c"), (.46, "#122242"), (1.0, "#0a1229")], ridge="#1c3450", ridge2="#28476a", far="#4a5868", mid="#3a4458", near="#262c40", shade="#0c1126", bush="#1a2a40", bushl="#4f6478", tree="#121d34", sun="#fff3cf", h1="#2c4c6a", h2="#203a56", h3="#152840", mist="#50789a", wat="#2c4a68")
DARK = dict(sky=[(-.02, "#c4553c"), (.07, "#8f3140"), (.20, "#54223f"), (.46, "#2b1836"), (1.0, "#120d22")], ridge="#3a1c34", ridge2="#5a2a3c", far="#6a3a38", mid="#4e2c34", near="#33202c", shade="#120d20", bush="#251828", bushl="#6a4040", tree="#160f20", sun="#ffb070", h1="#6a2c3c", h2="#46203a", h3="#2a162c", mist="#a84440", wat="#7a3040")
WAR = dict(sky=[(-.02, "#f3d9a0"), (.07, "#e6bf84"), (.20, "#cfa07c"), (.46, "#94858e"), (1.0, "#566a86")], ridge="#a87a50", ridge2="#bd946c", far="#cfa15c", mid="#bb8448", near="#935c38", shade="#4a3038", bush="#77663a", bushl="#cfa650", tree="#5a5232", sun="#fff0c8", h1="#cfa680", h2="#b08460", h3="#8c6448", mist="#f0cf96", wat="#a88a70")

for P_, a_, b_ in ((DAY, "#6b4a44", "#d9a884"), (MORN, "#6e4a4a", "#e0a886"), (DUSK, "#331f3c", "#a8604e"), (NIGHT, "#141f38", "#5f7690"), (DARK, "#1a1022", "#6a3a40"), (WAR, "#5c423e", "#c09878")): P_.update(bark=a_, barkl=b_)

@functools.lru_cache(None)
def _tree(i, lush=0):
    """One round-headed tree: value and alpha."""
    r = np.random.default_rng(700 + i); w, h = 260, 300; a = np.zeros((h, w), np.float32); v = np.zeros((h, w), np.float32); cv2.line(a, (130, 296), (130 + int(r.integers(-14, 14)), 150), 1., 15, cv2.LINE_AA)
    L = [(130 + r.normal(0, 34), 110 + r.normal(0, 24), r.uniform(34, 56)) for _ in range(9)]
    for x, y, q in L: cv2.ellipse(a, ((float(x), float(y)), (float(2 * q), float(1.5 * q)), 0.), 1., -1, cv2.LINE_AA)
    for _ in range(420): x, y, q = L[int(r.integers(0, 9))]; an = r.uniform(0, 6.28); d = q * math.sqrt(r.random()); X_, Y_ = x + math.cos(an) * d, y + .72 * math.sin(an) * d; lit = np.clip(.5 - (Y_ - y) / (1.4 * q) - .25 * (X_ - x) / q + r.normal(0, .15), 0, 1); cv2.ellipse(v, ((float(X_), float(Y_)), (float(r.uniform(8, 20)), float(r.uniform(4, 9))), float(r.normal(0, 25))), float(lit), -1, cv2.LINE_AA)
    return v, a
def sprite(im, c0, hpx, va, ca, cb, b, fl=False, base=1., alpha=.96):
    """Stand a painted sprite on a projected ground point."""
    v, a = va; v, a = (v[:, ::-1], a[:, ::-1]) if fl else (v, a); h0, w0 = a.shape; hh = max(4, int(hpx)); ww = max(4, int(hpx * w0 / h0)); pad = int(b * 3) + 2; x0, y0 = int(c0[0] - ww / 2) - pad, int(c0[1] - hh * base) - pad
    if x0 > W or y0 > H or x0 + ww + 2 * pad < 0 or y0 + hh + 2 * pad < 0 or hh > 5200: return
    v2, a2 = cv2.resize(v, (ww, hh), interpolation=cv2.INTER_AREA if hh < h0 else cv2.INTER_CUBIC), cv2.resize(a, (ww, hh), interpolation=cv2.INTER_AREA if hh < h0 else cv2.INTER_CUBIC); v2, a2 = (cv2.GaussianBlur(cv2.copyMakeBorder(q, pad, pad, pad, pad, cv2.BORDER_CONSTANT), (0, 0), b) for q in (v2 * a2, a2)); v2 = np.clip(v2 / np.maximum(a2, 1e-3), 0, 1); a2 = np.clip(a2, 0, 1); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + a2.shape[1]), min(H, y0 + a2.shape[0])
    if X1 <= X0 or Y1 <= Y0: return
    v3, a3 = v2[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None], a2[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]; R_ = im[Y0:Y1, X0:X1]; R_[:] = R_ * (1 - a3 * alpha) + (ca * (1 - v3 * .75) + cb * v3 * .75) * a3 * alpha
@functools.lru_cache(None)
def _bare(i):
    """A dead tree: only trunk and branches."""
    r = np.random.default_rng(1300 + i); w, h = 420, 560; a, v = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    def go(p, an, l, wd, dep):
        P = [p]; b = an
        for _ in range(5): b += r.normal(0, .13); P.append(P[-1] + np.array([math.cos(b), -math.sin(b)]) * l / 5)
        for j in range(5): q = max(1, int(wd * (1 - .08 * j))); cv2.line(a, tuple(int(z * 8) for z in P[j]), tuple(int(z * 8) for z in P[j + 1]), 1., q, cv2.LINE_AA, 3); cv2.line(v, tuple(int(z * 8) for z in P[j] - [q * .22, 0]), tuple(int(z * 8) for z in P[j + 1] - [q * .22, 0]), .8, max(1, q // 3), cv2.LINE_AA, 3)
        if dep < 5:
            for j in range(2 if dep else 3): go(P[-1] if j < 2 else P[3], b + r.uniform(.25, .75) * (1 if j % 2 else -1), l * r.uniform(.62, .82), wd * .62, dep + 1)
    go(np.array([210., 556.]), math.pi / 2, 190, 26, 0); return v, a

@functools.lru_cache(None)
def _baobabs(i):
    """A baobab: a swollen trunk, short bare arms at the top, and small caps of leaves."""
    r = np.random.default_rng(2100 + i); w, h = 520, 560; a, v = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); tw = r.uniform(62, 84); u = np.linspace(0, 1, 24); half = tw * (1.12 - .10 * np.sin(u * np.pi) * -1 - .46 * u ** 2 + .34 * np.exp(-u * 14)); y = 552 - 300 * u; cx = 260 + 10 * np.sin(u * 3 + i); P = np.r_[np.c_[cx - half, y], np.c_[cx + half, y][::-1]]; cv2.fillPoly(a, [np.round(P * 8).astype(np.int32)], 1., cv2.LINE_AA, 3)
    for k in range(9):
        q = -.86 + .2 * k; X_ = cx + half * q; cv2.polylines(v, [np.round(np.c_[X_, y] * 8).astype(np.int32)], False, float(np.clip(.52 - .42 * q + r.normal(0, .05), .05, 1)), max(3, int(tw * .22)), cv2.LINE_AA, 3)
    for k in range(6): q = r.uniform(-.8, .8); X_ = cx + half * q + 3 * np.sin(u * 20 + k); j = int(r.integers(2, 14)); cv2.polylines(v, [np.round(np.c_[X_, y][j:j + 9] * 8).astype(np.int32)], False, .06, 3, cv2.LINE_AA, 3)
    tips = []
    def arm(p, an, l, wd, dep):
        Q = [p]; b = an
        for _ in range(4): b += r.normal(0, .13); Q.append(Q[-1] + np.array([math.cos(b), -math.sin(b)]) * l / 4)
        for j in range(4): cv2.line(a, tuple(int(z * 8) for z in Q[j]), tuple(int(z * 8) for z in Q[j + 1]), 1., max(2, int(wd * (1 - .12 * j))), cv2.LINE_AA, 3); cv2.line(v, tuple(int(z * 8) for z in Q[j] - [wd * .2, 0]), tuple(int(z * 8) for z in Q[j + 1] - [wd * .2, 0]), .62, max(1, int(wd * .34)), cv2.LINE_AA, 3)
        if dep < 2:
            for sg in (-1, 1): arm(Q[-1], b + sg * r.uniform(.25, .6), l * r.uniform(.55, .72), wd * .56, dep + 1)
        else: tips.append(Q[-1])
    for k in range(6): an = math.pi * (.10 + .16 * k) + r.normal(0, .05); arm(np.array([260 + 40 * math.cos(an), 262. - 8 * math.sin(an)]), an, r.uniform(74, 100), 28, 0)
    la, lv = np.zeros_like(a), np.zeros_like(a)
    for x, y_ in tips:
        q = r.uniform(17, 27)
        for _ in range(9): X_, Y_ = x + r.normal(0, q * .7), y_ + r.normal(0, q * .38); e = ((float(X_), float(Y_)), (float(q * 1.5), float(q * .9)), 0.); cv2.ellipse(la, e, 1., -1, cv2.LINE_AA); cv2.ellipse(lv, e, float(np.clip(.62 - (Y_ - y_) / q * .5 + r.normal(0, .1), .1, 1)), -1, cv2.LINE_AA)
    return (v, a), (lv, la)
@functools.lru_cache(None)
def _acacia(i):
    """A flat-topped acacia."""
    r = np.random.default_rng(2300 + i); w, h = 420, 300; a, v = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); f = np.array([210 + r.uniform(-14, 14), 170.])
    for e in ((210, 296), (120, 96), (180, 84), (246, 86), (306, 98)): cv2.line(a, (int(f[0]), int(f[1])), (int(e[0]), int(e[1])), 1., 13 if e[1] > 200 else 7, cv2.LINE_AA); cv2.line(v, (int(f[0]) - 2, int(f[1])), (int(e[0]) - 2, int(e[1])), .5, 4, cv2.LINE_AA)
    for k in range(3):
        x0, y0, rx, ry = 210 + r.uniform(-52, 52), 78 - 14 * k + r.uniform(-6, 6), r.uniform(110, 170) * (1 - .2 * k), r.uniform(18, 26); cv2.ellipse(a, ((float(x0), float(y0)), (float(2 * rx), float(2 * ry)), 0.), 1., -1, cv2.LINE_AA); cv2.ellipse(v, ((float(x0), float(y0)), (float(2 * rx), float(2 * ry)), 0.), .14, -1, cv2.LINE_AA)
        for _ in range(110): an = r.uniform(0, 6.28); d = math.sqrt(r.random()); X_, Y_ = x0 + rx * d * math.cos(an), y0 + ry * d * math.sin(an); e = ((float(X_), float(Y_)), (float(r.uniform(12, 28)), float(r.uniform(4, 8))), 0.); cv2.ellipse(v, e, float(np.clip(.5 - (Y_ - y0) / ry * .45 + r.normal(0, .12), 0, 1)), -1, cv2.LINE_AA); cv2.ellipse(a, e, 1., -1, cv2.LINE_AA)
    return v, np.clip(a, 0, 1)
KIND = dict( acacia=_acacia, tree=_tree, bare=_bare)
class Land(Plain):
    """The kit's plain with rounded hills, haze, and painted things standing on it. plants: (kind, x, z, height, which); kind is baobab, acacia, tree or bare. lumpy: the hills are heaped like clouds."""
    def __init__(s, pal, seed=1, hill=1., mist=.6, plants=(), wild=(("tree", 26, 14, 30),), near=80., far=420., lumpy=False, **k):
        super().__init__(pal, seed=seed, trees=0, **dict(dict(ridge=.35), **k)); s.hk, s.mist, s.lumpy = hill, mist, lumpy; s.hn = [noise((1, 2048), c, seed + 20 + i, 2)[0] for i, c in enumerate((620, 420, 300))]; r = np.random.default_rng(seed + 9); s.pl = [(x, z, h, w, bool(w % 2), kd) for kd, x, z, h, w in plants]
        if lumpy:
            for i in range(3): u = np.arange(2048); f = (13, 19, 29)[i]; b = np.abs(np.sin(np.pi * f * u / 2048 + 2 * np.sin(2 * np.pi * u / 2048 * 3 + i))) ** .6; s.hn[i] = .40 * s.hn[i] + .42 * b * (.6 + .8 * s.hn[(i + 1) % 3][::-1])
        for kd, n, a, b in wild: s.pl += [(r.uniform(-.75, .75) * (z := -r.uniform(near, far)) * -1, z, r.uniform(a, b), int(r.integers(0, 9)), r.random() < .5, kd) for _ in range(n)]
    def _sky(s, el, az, p, t):
        s._n = getattr(s, "_n", 0) + 1; im = super()._sky(el, az, p, t); mi = np.array(bgr(s.pal["mist"]), np.float32)
        for i, (nm, hgt, base) in enumerate((("h1", .150, .055), ("h2", .105, .030), ("h3", .062, .012))):
            u = ((az / (2 * np.pi) + .5) * (3 + i) % 1) * 2048; prof = (np.interp(u, np.arange(2048), np.r_[s.hn[i][:-1], s.hn[i][0]]) * hgt + base) * s.hk; prof = prof + .0022 * np.sin(az * 310 + i) * np.sin(az * 97) * (i + 1); m = np.clip((prof - el) / .0028, 0, 1)[..., None]; col = np.array(bgr(s.pal[nm]), np.float32); fade = np.clip(1 - (el / np.maximum(prof, 1e-3)), 0, 1); low = np.clip(fade * 1.15 - .12, 0, 1)[..., None] * s.mist
            c = col + ((s._c2 - .5) * 16)[..., None] + (np.clip((el - prof * .8) / (prof * .2 + 1e-4), 0, 1) * 10)[..., None]; im = im * (1 - m) + (c * (1 - low) + mi * low) * m
        if s._n == 2 and "wat" in s.pal: im = im * .45 + np.array(bgr(s.pal["wat"]), np.float32) * .60     # the second call is the river's mirror
        return im
    def render(s, cam, focus=26., blur=1., t=0., turn=0.):
        s._n = 0; hs, s.huts = s.huts, []; im = super().render(cam, focus, blur, t, turn) * 255; s.huts = hs; dp = lambda c: float(np.dot(c - cam.pos, cam.R[2])); left = sorted(hs, key=lambda q: -dp(q.c)); coc = lambda d: blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6
        def upto(im, d):
            """The houses stand among the trees: paint every house that is farther away than d."""
            while left and dp(left[0].c) > d: im = np.clip(paint3d(im / 255, cam, [left.pop(0)], None, coc), 0, 1) * 255
            return im
        ct, st = math.cos(turn), math.sin(turn); hz = np.array(bgr(s.pal["mist"]), np.float32); P = [(x * ct + z * st, -x * st + z * ct, *q) for x, z, *q in s.pl]; A, B = np.array(bgr(s.pal["tree"]), np.float32), np.array(bgr(s.pal["bushl"]), np.float32)
        for x, z, h, i, fl, kd in sorted(P, key=lambda v: float(np.dot(np.array([v[0], G_, v[1]]) - cam.pos, cam.R[2])), reverse=True):
            c0 = cam.proj(np.array([[x, G_, z]]))[0]
            if c0[2] < 14: continue
            im = upto(np.ascontiguousarray(im), c0[2]); k = cam.f / c0[2] * h; f = min(.70, c0[2] / 700 * s.mist); b = max(.7, blur * 26 * abs(1 / c0[2] - 1 / focus) * focus / 6 * .7); mx = lambda c: c * (1 - f) + hz * f
            if kd == "baobab": bk, lf = _baobabs(i); sprite(im, c0, k, bk, mx(np.array(bgr(s.pal["bark"]), np.float32)), mx(np.array(bgr(s.pal["barkl"]), np.float32)), b, fl); sprite(im, c0, k, lf, mx(A), mx(B), b, fl)
            else: sprite(im, c0, k, KIND[kd](i), mx(A), mx(B), b, fl)
        return np.clip(upto(im, -1e9), 0, 255) / 255
_made = {}
def once(name, make):
    if name not in _made: _made[name] = make()
    return _made[name]
def houses(P, pal=None, sun=(.6, .6, .4)):
    """Round houses under thatch that comes almost to the ground. P: (x, z, size, seed, door angle)."""
    o = []
    for x, z, k, sd, door in P:
        w, f = hut(x, z, 17 * k, 9 * k, 30 * k, 21.5 * k, sd, dict(dict(wall="#b98a55", wall_d="#4a3040", band="#a8633c", straw="#cfa957", straw_d="#6f5445"), **(pal or {})), sun, door); V = f.V.copy(); q = V[:, [0, 2]] - [x, z]; h = np.clip(np.hypot(*q.T) / (21.5 * k), 1e-3, 1.1); h1 = 1 - np.minimum(1, h) ** (1 / .92); r2 = np.clip(1 - h1 ** 1.75, 0, 1) ** .62; V[:, [0, 2]] = [x, z] + q * (r2 / h * np.minimum(1, h) ** 0)[:, None]; o += [w, Solid(V, f.T, f.A, f.f if hasattr(f, "f") else f.paint)]      # the cone swells into a dome
    return o
class Above:
    """A place seen from high over it: the people stand on cloud, the land lies `deep` below."""
    def __init__(s, bg, deep): s.bg, s.deep = bg, deep
    def render(s, cam, **k): c = copy.copy(cam); c.pos = cam.pos + np.array([0, s.deep, 0.]); return s.bg.render(c, **k)

# ---------------------------------------------------------------- a red clay city
LIT = {"day": ("#e2935a", "#6f3a3c"), "morn": ("#ee9f68", "#6e3c46"), "dusk": ("#c55f42", "#371d42"), "night": ("#56688a", "#141b38"), "war": ("#cf8a5a", "#5c3438"), "dry": ("#d9955f", "#744640")}
SUNS = {"day": (.6, .6, .5), "morn": (-.6, .4, .5), "dusk": (.5, .35, .1), "night": (.4, .6, .4), "war": (.4, .7, .5), "dry": (.6, .7, .4)}
class Mud:
    """Collects flat pieces of sun-dried earth and turns them into one painted solid. Everything is given in its own frame: x along the front, y up, z out towards the viewer."""
    def __init__(s, mood, seed=0, k=1.8): s.V, s.T, s.A, s.N, s.K, s.B, s.mood, s.seed, s.k = [], [], [], [], [], [], mood, seed, k      # k: units of the buildings to units of the people
    def quad(s, P, uv, n, kind=0, par=(0, 0, 0, 0)): i = len(s.V); s.V.extend([np.asarray(p, float) for p in P]); s.A.extend([(u, v, len(s.N)) for u, v in uv]); s.N.append(nrm(np.asarray(n, float))); s.K.append(kind); s.B.append(par); s.T.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])
    def block(s, F, at, x0, x1, z0, z1, y0, y1, t=0., front=0, side=0, par=(0, 0, 0, 0), top=True):
        """A block that leans inwards by t at the top. front, side: which decoration is painted there."""
        f = lambda x, y, z: at + F @ np.array([x, y, z], float) * s.k; a, b, c, d = x0 + t, x1 - t, z0 + t, z1 - t; h = y1 - y0
        s.quad([f(x0, y0, z1), f(x1, y0, z1), f(b, y1, d), f(a, y1, d)], [(x0, y0), (x1, y0), (b, y1), (a, y1)], F @ np.array([0, t / max(h, .1), 1.]), front, par); s.quad([f(x1, y0, z1), f(x1, y0, z0), f(b, y1, c), f(b, y1, d)], [(z1, y0), (z0, y0), (c, y1), (d, y1)], F @ np.array([1., t / max(h, .1), 0]), side, (0, 0, y1, 0)); s.quad([f(x0, y0, z0), f(x0, y0, z1), f(a, y1, d), f(a, y1, c)], [(z0, y0), (z1, y0), (d, y1), (c, y1)], F @ np.array([-1., t / max(h, .1), 0]), side, (0, 0, y1, 0)); s.quad([f(x1, y0, z0), f(x0, y0, z0), f(a, y1, c), f(b, y1, c)], [(x1, y0), (x0, y0), (a, y1), (b, y1)], F @ np.array([0, t / max(h, .1), -1.]), side, (0, 0, y1, 0))
        if top: s.quad([f(a, y1, d), f(b, y1, d), f(b, y1, c), f(a, y1, c)], [(0, y1)] * 4, F @ np.array([0, 1., 0]), 0)
    def horn(s, F, at, x, z, y, r, h, m=7):
        """A roof pinnacle: a fat upright horn of clay."""
        th = np.linspace(0, 2 * math.pi, m, endpoint=False); f = lambda q, a, v: at + F @ np.array([x + r * q * math.sin(a), y + h * v, z + r * q * math.cos(a)], float) * s.k
        for (r0, y0), (r1, y1) in zip(((1., 0), (.92, .35), (.66, .72), (.10, 1.)), ((.92, .35), (.66, .72), (.10, 1.), (.0, 1.02))):
            for j in range(m): a, b = th[j], th[(j + 1) % m]; g = a + math.pi / m; s.quad([f(r0, a, y0), f(r0, b, y0), f(r1, b, y1), f(r1, a, y1)], [(x, y + h * y0)] * 2 + [(x, y + h * y1)] * 2, F @ np.array([math.sin(g), .35, math.cos(g)]), 0)
    def solid(s, haze=0., glow=0.):
        tx, tx2 = dabs(391, 4200, 1024, 20, 90, .30), dabs(392, 2600, 1024, 50, 190, .40); hi, lo = (np.array(bgr(q), np.float32) for q in LIT[s.mood]); sun = nrm(np.array(SUNS[s.mood], float)); L_ = np.array([np.clip(np.dot(n, sun) * .95 + .34, 0, 1) for n in s.N]); N_, K, B = np.array(s.N), np.array(s.K), np.array(s.B, float); mi = np.array(bgr(MOODS[s.mood][0]["mist"]), np.float32); sd = s.seed; cream = np.array(bgr("#f0dcb4"), np.float32)
        def paint(a, p, nn):
            k = np.clip(np.round(a[:, 2]).astype(int), 0, len(L_) - 1); u, v = a[:, 0], a[:, 1]; y = p[:, 1] - G_; w = np.where(np.abs(N_[k, 0]) > np.abs(N_[k, 2]), p[:, 2], p[:, 0]); t, t2 = lookup(tx, w * 14 + sd * 90, y * 17) - .5, lookup(tx2, w * 4 + sd * 40, y * 3.4) - .5; l = np.clip(L_[k] + t * .18 + t2 * .30, 0, 1); al = np.ones(len(a), np.float32); al *= 1 - .28 * np.clip(1 - y / 8, 0, 1); al *= 1 - .10 * (np.abs(((y + t * 1.5) / 5.6) % 1 - .5) > .46); q = K[k]; b = B[k]; mix = np.zeros(len(a), np.float32)
            m = (q == 1) | (q == 2)                                # a house front: a dark door, a raised frame, slit windows high up
            if m.any():
                X0, dw, H1, X1 = b[:, 0], b[:, 1], b[:, 2], b[:, 3]; du = np.abs(u - X0); dh = np.minimum(H1 * .55, 13.5); fr = m & (du < dw * 1.75) & (v < dh * 1.22); al[fr] *= 1.13; al[m & (np.abs(du - dw * 1.75) < .22) & (v < dh * 1.24)] *= .6; al[m & (du < dw * 1.8) & (np.abs(v - dh * 1.23) < .22)] *= .6; g = np.abs((((v - dh * .1) / 2.0) % 1) - .5) + np.abs((du - dw * 1.38) / 1.3); z_ = fr & (du > dw * 1.1) & (g < .42); mix[z_ & (q == 2)] = .75; al[z_ & (g > .26) & (g < .42)] *= .62; al[m & (du < dw) & (v < dh - .25 * du ** 2 / max(.1, 1))] *= .16
                for c in (-.62, .62): al[m & (np.abs(u - X1 * c) < .62) & (np.abs(v - H1 * .72) < H1 * .07)] *= .24
            m = q == 3                                             # a painted front: big raised knots in cream
            if m.any(): H1 = b[:, 2]; cu = ((u / 7.) % 1 - .5) * 7.; cv = v - H1 * .60; r_ = np.hypot(cu, cv); z_ = m & ((np.abs(r_ - 2.2) < .28) | ((np.abs(np.abs(cu) - np.abs(cv)) < .32) & (r_ < 3.1)) | (np.abs(cv) > 3.2) & (np.abs(cv) < 3.6)); mix[z_] = .7; al[m & (np.abs(r_ - 2.6) < .12)] *= .6
            m = q == 4                                             # a great gate: planks and iron studs
            if m.any(): c = np.array(bgr("#6b4028"), np.float32); 
            out = lo * (1 - l[:, None]) + hi * l[:, None]
            if (q == 4).any(): z_ = q == 4; pl = np.abs(((u / 1.7) % 1) - .5) > .46; st = (np.hypot(((u / 1.7) % 1 - .5) * 1.7, ((v / 2.2) % 1 - .5) * 2.2) < .26); c = np.where(st[:, None], np.array(bgr("#c9a25a"), np.float32), np.where(pl[:, None], np.array(bgr("#2c1716"), np.float32), np.array(bgr("#7a4a2c"), np.float32))) * (.55 + .6 * l[:, None]); out = np.where(z_[:, None], c, out)
            if (q == 5).any(): out = np.where((q == 5)[:, None], np.array(bgr("#140d1c"), np.float32), out)
            out = out * (1 - mix[:, None]) + cream * (.35 + .65 * l[:, None]) * mix[:, None]; out = out * al[:, None]; return np.clip(out * (1 - haze) + mi * haze, 0, 255)
        return Solid(np.array(s.V), np.array(s.T), np.array(s.A, float), paint)
def house(m, x, z, w=18., d=15., h=13., yaw=0., door=True, front=1, seed=0, up=0.):
    """A flat-roofed clay house with a low parapet and a horn at each corner."""
    r = np.random.default_rng(seed + 11); F = rot(Y, yaw); at = np.array([x, G_ + up, z]); X_, Z_ = w / 2, d / 2; t = .06 * h; m.block(F, at, -X_, X_, -Z_, Z_, 0, h, t, front if door else 0, 0, (r.uniform(-.25, .25) * w, min(1.9, w * .13), h, X_)); a, b = X_ - t, Z_ - t
    for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1)): m.horn(F, at, sx * (a - .9), sz * (b - .9), h - .2, 1.05, 3.4 + r.uniform(0, .9))
    for q in np.linspace(-a + 3.4, a - 3.4, max(0, int(w / 6.5))): m.horn(F, at, q, b - .8, h - .2, .8, 1.9)
    if r.random() < .6: m.block(F, at, a - 1.9, a - 1.2, b - .2, b + 1.9, h - 1.5, h - 1.0, 0.)          # a rain spout
def wall(m, P, h=22., th=5.0, step=4.2, up=1., horns=True):
    """A city wall along the points P (x, z): thick at the foot, thin at the top, with rounded teeth. up: how much of it has been built, 0..1. The outside is on the right hand of the direction of travel."""
    hh = max(.05, h * up)
    for (xa, za), (xb, zb) in zip(P, P[1:]):
        d = np.array([xb - xa, 0, zb - za]); L = np.linalg.norm(d); d = d / L; L = L / m.k; F = np.stack([d, Y, np.cross(d, Y)], 1); at = np.array([(xa + xb) / 2, G_, (za + zb) / 2]); T_ = th * .30 * up; m.block(F, at, -L / 2 - th * .25, L / 2 + th * .25, -th / 2, th / 2, 0, hh, T_)
        if up > .92 and horns:
            n = max(1, int(L / step))
            for i in range(n): c = -L / 2 + (i + .5) * L / n; m.block(F, at, c - step * .30, c + step * .30, th / 2 - T_ - 1.3, th / 2 - T_ - .1, hh - .1, hh + 2.6 * min(1, (up - .92) / .08), .34)
def gate(m, x, z, yaw=0., h=31., w=13., open_=1., tw=8.):
    """A city gate: two broad towers, a lintel over the way in, and two leaves of planks. open_: 1 is wide open."""
    F = rot(Y, yaw); at = np.array([x, G_, z])
    for sx in (-1, 1):
        c = sx * (w / 2 + tw / 2); m.block(F, at, c - tw / 2, c + tw / 2, -5, 5, 0, h, 1.3, 3, 0, (0, 0, h, 0))
        for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1)): m.horn(F, at, c + a * (tw / 2 - 2.2), b * 2.8, h - .2, 1.15, 4.2)
        R = F @ rot(Y, -sx * 88 * open_); q = at + F @ np.array([sx * w / 2, 0, 3.0]) * m.k; m.block(R, q, *((-w / 2, 0) if sx > 0 else (0, w / 2)), -.35, .35, 0, h * .60, 0., 4, 4)
    m.block(F, at, -w / 2 - .6, w / 2 + .6, -3.6, 3.6, h * .62, h * .88, .3, 3, 0, (0, 0, h * 1.25, 0)); [m.horn(F, at, q, 2.4, h * .88 - .1, .9, 2.8) for q in (-w * .32, 0, w * .32)]
def palace(m, x, z, w=64., d=26., h=26., yaw=0., seed=0):
    """The ruler's house: a long painted front, a taller porch in the middle, horns all along the roof."""
    F = rot(Y, yaw); at = np.array([x, G_, z]); X_, Z_ = w / 2, d / 2; m.block(F, at, -X_, X_, -Z_, Z_, 0, h, 1.4, 3, 0, (0, 0, h, 0)); m.block(F, at, -11, 11, Z_ - 3, Z_ + 5, 0, h * 1.34, 1.5, 2, 0, (0, 3.4, h * 1.34, 11))
    for q in np.linspace(-X_ + 3, X_ - 3, 13): m.horn(F, at, q, Z_ - 2.6, h - .2, 1.15, 4.4 if abs(q) > 11 else 0.01)
    for q in (-8.6, -4.3, 0, 4.3, 8.6): m.horn(F, at, q, Z_ + 2.4, h * 1.34 - .2, 1.15, 4.6 + (1.6 if q == 0 else 0))
def town(cx, cz, r=70., n=26, mood="day", seed=1, h=(9., 15.), keep=None, big=True, haze=0., scale=1.):
    """A crowd of clay houses with lanes between them. keep(x, z): where they may stand."""
    g = np.random.default_rng(seed); m = Mud(mood, seed); P = []; k = 0
    while len(P) < n and k < 4000:
        k += 1; a, q = g.uniform(0, 6.283), r * math.sqrt(g.random()); x, z = cx + q * math.sin(a), cz + q * math.cos(a)
        if all(math.hypot(x - u, z - v) > 36 * scale for u, v in P) and (keep is None or keep(x, z)): P.append((x, z)); house(m, x, z, g.uniform(13, 20) * scale, g.uniform(11, 16) * scale, g.uniform(*h) * scale, g.choice([0, 0, 90, -90, 12, -14]) + g.uniform(-6, 6), True, int(g.choice([1, 1, 2])), int(g.integers(0, 999)))
    return m.solid(haze)
def ring(cx, cz, r, n=20, squash=1., a0=0., a1=360., wob=.05, seed=3):
    """Points of a town wall that goes round (cx, cz), seen from above in the direction that keeps the outside on the right."""
    g = np.random.default_rng(seed); ph = g.uniform(0, 6.28, 3); o = []
    for a in np.radians(np.linspace(a0, a1, n + 1)): q = r * (1 + wob * math.sin(2 * a + ph[0]) + wob * .7 * math.sin(3 * a + ph[1])); o.append((cx - q * math.sin(a) * -1, cz + q * math.cos(a) * squash))
    return o
def made(mood, seed, *f, haze=0.):
    """One solid from several pieces: made("day", 1, (palace, 0, -90), (house, 40, -80, 18))."""
    m = Mud(mood, seed); [q[0](m, *[x for x in q[1:] if not isinstance(x, dict)], **{k: v for x in q[1:] if isinstance(x, dict) for k, v in x.items()}) for q in f]; return m.solid(haze)

# ---------------------------------------------------------------- places
DRY = dict(DAY, sky=[(-.02, "#fbe6bc"), (.07, "#f3d9ae"), (.20, "#d9c9ac"), (.48, "#9fb9b8"), (1.0, "#5f93a8")], mist="#f6ddb0")
MOODS = {"day": (DAY, dict(sun_az=(.55, .60), mist=.8)), "morn": (MORN, dict(sun_az=(-.30, .16), mist=.9)), "dusk": (DUSK, dict(sun_az=(.12, .055), mist=.7)), "night": (NIGHT, dict(stars=True, moon=(.22, .40), mist=.6)), "war": (WAR, dict(sun_az=(.40, .40), mist=1.)), "dry": (DRY, dict(sun_az=(.55, .60), mist=1.))}
WILD = (("acacia", 26, 16, 32), ("tree", 14, 12, 22), ("baobab", 3, 36, 52))
def place(name, mood="day", solids=(), plants=(), **k):
    """Land with buildings on it. solids: functions that make them (built once)."""
    pal, d = MOODS[mood]; q = dict(dict(seed=31, hill=.5, bushes=220, keep=lambda x, z: abs(x) > 40 or z < -60, plants=plants, wild=WILD, near=200., far=540.), **d); q.update(k); return once((name, mood), lambda: Land(pal, **dict(q, huts=[f() for f in solids])))
def savanna(mood="day", name="", plants=(("acacia", -44, -88, 30, 1), ("acacia", 46, -130, 36, 2), ("tree", 24, -92, 20, 3), ("baobab", -86, -170, 52, 4)), solids=(), **k):
    """Open dry grassland."""
    return place("savanna" + name, mood, solids, plants, **dict(dict(seed=47, hill=.6, bushes=430, keep=lambda x, z: math.hypot(x, z) > 9), **k))
def yard(mood="day", name="", **k):
    """The open ground in front of the ruler's house."""
    return place("yard" + name, mood, [lambda: town(-130, -150, 66, 8, mood, 5), lambda: town(136, -146, 66, 8, mood, 6), lambda: made(mood, 2, (palace, 0, -150))], k.pop("plants", (("tree", -46, -96, 34, 2), ("tree", 50, -110, 38, 4), ("acacia", 150, -240, 46, 5))), **k)
def street(mood="day", name="", **k):
    """A lane between houses."""
    return place("street" + name, mood, [lambda: made(mood, 7, (house, -44, -50, 22, 22, 15, 84, True, 2, 3), (house, -40, -104, 20, 20, 13, 90, True, 1, 4)), lambda: made(mood, 8, (house, 45, -62, 24, 22, 14, -86, True, 1, 6), (house, 42, -116, 20, 22, 16, -90, True, 2, 7)), lambda: made(mood, 9, (house, 4, -190, 34, 20, 18, 0, True, 2, 8)), lambda: town(0, -290, 110, 10, mood, 9)], (("tree", 20, -142, 30, 3),), **k)
def citywall(mood="day", name="", open_=1., z=-70, town_=True, plants=(("acacia", -92, -34, 34, 1), ("acacia", 100, -30, 38, 2)), **k):
    """Outside the gate."""
    return place("citywall" + name, mood, [lambda: made(mood, 5, (wall, [(-420, z - 60), (-190, z - 18), (-90, z - 4), (-26, z)]), (wall, [(26, z), (90, z - 4), (190, z - 18), (420, z - 60)]), (gate, 0, z, 0, 31, 13, open_))] + ([lambda: town(0, z - 130, 110, 14, mood, 3, keep=lambda x, q: q < z - 45)] if town_ else []), plants, **dict(dict(keep=lambda x, q: abs(x) > 14 and q > z + 8), **k))

# ---------------------------------------------------------------- mist
def drifting(im, cam, t, col, amt=.6, y0=0., h=5., z=(-60, 10), seed=3, n=26, speed=2.5):
    """Banks of low mist sliding past."""
    m = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); zz = z[0] + (z[1] - z[0]) * u[0]; x = ((u[1] * 160 + t * speed * (1 + u[2])) % 160) - 80; q = cam.proj(np.array([[x, GROUND + y0 + h * .5 * u[3], zz]]))[0]
        if q[2] < 5: continue
        k = cam.f / q[2] / 4; cv2.ellipse(m, ((float(q[0] / 4), float(q[1] / 4)), (float(k * 30 * (.6 + u[4])), float(k * h * .8)), 0.), float(.34), -1, cv2.LINE_AA)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 14), 0, 1); m = cv2.resize(m, (W, H))[..., None] * amt; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
def oldwall(m, P, h=20., seed=1):
    """What is left of a city wall: slumped, rounded by rain, higher here and lower there."""
    g = np.random.default_rng(seed); ph = g.uniform(0, 6.28, 4); k = 0.
    for (xa, za), (xb, zb) in zip(P, P[1:]):
        d = np.array([xb - xa, 0, zb - za]); L = np.linalg.norm(d); d = d / L; F = np.stack([d, Y, np.cross(d, Y)], 1); n = max(1, int(L / 10.))
        for i in range(n): k += 10.; q = .62 + .22 * math.sin(k * .031 + ph[0]) + .13 * math.sin(k * .083 + ph[1]) + .06 * math.sin(k * .31 + ph[2]); c = np.array([xa, G_, za]) + d * L * (i + .5) / n; w = L / n / m.k; hh = max(3., h * q); m.block(F, c, -w * .62, w * .62, -4.2, 4.2, 0, hh, min(1.5, hh * .12)); g.random() < .6 and m.block(F, c + F @ np.array([0, 0, 7.5]), -w * .8, w * .6, -3, 3, 0, hh * g.uniform(.12, .34), 1.6)
OLDP = [(q, -78 + 13 * math.sin(q * .013 + 1)) for q in range(-420, 421, 42)]
def ruins(mood="day", name="", P=OLDP, h=20., **k):
    """The old walls today, with grass and trees growing against them."""
    return place("ruins" + name, mood, [lambda: made(mood, 12, (oldwall, P, h, 4))], k.pop("plants", (("tree", -46, -52, 30, 2), ("acacia", 62, -48, 34, 3), ("tree", 110, -60, 26, 5), ("tree", -120, -62, 30, 6))), **dict(dict(bushes=620, keep=lambda x, z: z < -10 or abs(x) > 20), **k))
