"""Where it happens: a clay palace and its court, the grassland with its baobabs, the road into exile, the sorcerer's tower, the plain where the battle was fought."""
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

# ---------------------------------------------------------------- buildings of clay
LIT = {"day": ("#e8ab68", "#7a4544"), "morn": ("#f0ad72", "#77444c"), "dusk": ("#c06a48", "#3a2146"), "night": ("#5f6f8c", "#161d3a"), "dark": ("#7e3a3c", "#1c1024"), "war": ("#d9a066", "#6a4040")}
SUNS = {"day": (.6, .6, .5), "morn": (-.6, .4, .5), "dusk": (.5, .35, .1), "night": (.4, .6, .4), "dark": (-.5, .3, .1), "war": (.4, .7, .5)}
WALLS = {"day": {}, "morn": dict(wall="#c58a5c"), "dusk": dict(wall="#9c5842", wall_d="#3a2246", band="#8a4a40", straw="#c07a44", straw_d="#4e2c48"), "night": dict(wall="#4a5a74", wall_d="#141b36", band="#3c4a60", straw="#5f7490", straw_d="#1c2744"), "dark": dict(wall="#5a2c34", wall_d="#1a1024", band="#4a2430", straw="#6e3a38", straw_d="#241428"), "war": dict(wall="#b07a50")}
def clay(x, z, w=60., d=34., h=34., yaw=0., seed=0, mood="day", door=0., bays=7, tall=0., wins=True):
    """A great house of sun-dried clay: buttresses that end in cones above the roof, rows of beam ends, small windows, one dark doorway. tall: how much the middle rises."""
    r = np.random.default_rng(seed + 90); tx, tx2 = dabs(391, 4200, 1024, 20, 90, .30), dabs(392, 2600, 1024, 50, 190, .40); R = rot(Y, yaw); hi, lo = (np.array(bgr(q), np.float32) for q in LIT[mood]); sun = R.T @ nrm(np.array(SUNS[mood], float)); at = np.array([x, G_, z]); V, T, A, N_ = [], [], [], []
    def quad(P, uv, n): i = len(V); V.extend(P); A.extend([(u, v, len(N_)) for u, v in uv]); N_.append(n); T.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])
    def block(x0, x1, z0, z1, y1): quad([(x0, 0, z1), (x1, 0, z1), (x1, y1, z1), (x0, y1, z1)], [(x0, 0), (x1, 0), (x1, y1), (x0, y1)], (0, 0, 1)); quad([(x1, 0, z1), (x1, 0, z0), (x1, y1, z0), (x1, y1, z1)], [(z1, 0), (z0, 0), (z0, y1), (z1, y1)], (1, 0, 0)); quad([(x0, 0, z0), (x0, 0, z1), (x0, y1, z1), (x0, y1, z0)], [(z0, 0), (z1, 0), (z1, y1), (z0, y1)], (-1, 0, 0)); quad([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], [(x0, 0), (x1, 0), (x1, 1), (x0, 1)], (0, 1, 0))
    X_, Z_ = w / 2, d / 2; hx = lambda u: h * (1 + tall * math.exp(-(u / (w * .22)) ** 4)); step = w / bays; main = len(N_); block(-X_, X_, -Z_, Z_, h)
    if tall: block(-w * .26, w * .26, -Z_ * .6, Z_ * .6, h * (1 + tall))
    front = {main}
    for i in range(bays + 1):                                     # buttresses, each with its cone
        u = -X_ + i * step; ww = step * .17; top = h * 1.04; big = 1.25 if i in (0, bays) else 1.; ww *= big; block(u - ww, u + ww, Z_, Z_ + 2.0 * big, top); m = 10; th = np.linspace(0, 2 * math.pi, m, endpoint=False); prof = [(1.15, 0), (1.05, .30), (.80, .60), (.42, .86), (.02, 1.)]; ch = step * .62 * big
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            for j in range(m): t0, t1 = th[j], th[(j + 1) % m]; f = lambda q, t_, y_: (u + ww * 1.05 * q * math.sin(t_), top + ch * y_, Z_ + 1.0 * big + ww * 1.05 * q * math.cos(t_)); quad([f(r0, t0, y0), f(r0, t1, y0), f(r1, t1, y1), f(r1, t0, y1)], [(j, 0), (j + 1, 0), (j + 1, 1), (j, 1)], (math.sin((t0 + t0 + 2 * math.pi / m) / 2) * .9, .35, math.cos((t0 + t0 + 2 * math.pi / m) / 2) * .9))
    L_ = np.array([np.clip(np.dot(nrm(np.array(n, float)), sun) * .95 + .34, 0, 1) for n in N_]); rows = [h * q for q in ((.42, .66, .90) if h > 24 else (.5, .86))]
    def paint(a, p, nn):
        k = np.clip(np.round(a[:, 2]).astype(int), 0, len(L_) - 1); u, v = a[:, 0], a[:, 1]; q = (p - at) @ R; t, t2 = lookup(tx, q[:, 0] * 22 + q[:, 2] * 17 + seed * 90, q[:, 1] * 22) - .5, lookup(tx2, q[:, 0] * 7 + q[:, 2] * 5 + seed * 40, q[:, 1] * 6) - .5; l = np.clip(L_[k] + t * .20 + t2 * .26, 0, 1); al = np.ones((len(a), 3), np.float32); al *= (1 - .25 * np.clip(1 - q[:, 1] / 5, 0, 1))[:, None]; fr = k == main; side = (k == main + 1) | (k == main + 2)
        for i in range(bays + 1): e = (u - (-X_ + i * step)) - step * .17; al[fr & (e > 0) & (e < step * .16)] *= .62       # the shadow each buttress throws
        for y0 in rows:                                          # beam ends, with a shadow under each
            s_ = step / 3; g = ((u + (s_ / 2)) / s_) % 1 - .5; m = (fr | side) & (np.abs(g) < .13) & (np.abs(v - y0) < .55); al[m] *= .30; m = (fr | side) & (np.abs(g - .06) < .15) & (v < y0 - .55) & (v > y0 - 2.6); al[m] *= .66
        if wins:
            for i in range(bays):
                c = -X_ + (i + .5) * step
                if abs(c - door) > step * .6: m = fr & (np.abs(u - c) < step * .11) & (np.abs(v - h * .53) < h * .052); al[m] *= .24
        dw, dh = min(step * .30, 4.6), min(h * .36, 13.); du = np.abs(u - door); m = fr & (du < dw + 1.2) & (v < dh + 1.6); al[m] *= 1.12; m = fr & (du < dw) & (v < dh - .10 * du ** 2); al[m] *= .17
        return np.clip((lo * (1 - l[:, None]) + hi * l[:, None]) * al, 0, 255)
    return Solid(np.array(V, float) @ R.T + at, np.array(T), np.array(A, float), paint)
def tower(x, z, r=15., h=92., mood="dark", lit=True, storeys=7):
    """The sorcerer's tower: seven storeys of dark clay, each a little narrower, spiked with beams."""
    n = 40; th = np.linspace(0, 2 * math.pi, n, endpoint=False); V, A, T = [], [], []; prof = []; fh = h / storeys
    for i in range(storeys): q = r * (1 - .085 * i); prof += [(q * 1.04, i * fh), (q * .97, (i + .92) * fh), (q * 1.07, (i + .93) * fh), (q * 1.07, (i + 1) * fh)]
    prof += [(r * .40, h), (r * .34, h + 3), (.05, h + 15)]
    for j, (q, y) in enumerate(prof):
        for t_ in range(n): V.append((x + q * math.sin(th[t_]), G_ + y, z + q * math.cos(th[t_]))); A.append((t_ / n, y, j))
    for j in range(len(prof) - 1):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; T += [(a, b, b + n), (a, b + n, a + n)]
    tx = dabs(393, 4200, 1024, 20, 90, .30); hi, lo = (np.array(bgr(q), np.float32) for q in LIT[mood]); sun = nrm(np.array(SUNS[mood], float))
    def paint(a, p, nn):
        an = np.arctan2(p[:, 0] - x, p[:, 2] - z); y = p[:, 1] - G_; t = lookup(tx, an * 330, y * 20) - .5; l = np.clip(nn @ sun * .9 + .30 + t * .3, 0, 1)[:, None]; c = lo * (1 - l) + hi * l; f = (y % fh) / fh; k = np.floor(y / fh); c = c * (1 - .45 * np.clip((f - .72) / .2, 0, 1))[:, None]; g = ((an * 9 / math.pi + .5 * (k % 2)) % 1) - .5; c[(np.abs(g) < .13) & (np.abs(f - .80) < .035) & (y < h)] *= .35; w = (np.abs((((an + .3 * k) * 3 / math.pi) % 1) - .5) < .075) & (np.abs(f - .42) < .15) & (y < h) & (k > 0); c[w] = np.array(bgr("#ffab4a" if lit else "#140c1c"), np.float32); d_ = (np.abs(an) < .26) & (y < fh * .80); c[d_] = np.array(bgr("#0e0816"), np.float32); return c
    return Solid(np.array(V), np.array(T), np.array(A, float), paint)
def cliff(x, z, w=46., h=40., mood="war", cave=0., seed=2):
    """A rocky hill with a black cave at its foot."""
    r = np.random.default_rng(seed); n, m = 56, 9; V, A, T = [], [], []; ph = r.uniform(0, 6.28, 8)
    for j in range(m + 1):
        u = j / m
        for i in range(n): a = 2 * math.pi * i / n; k = (1 - .62 * u ** 1.4) * (1 + .10 * math.sin(3 * a + ph[0]) + .08 * math.sin(7 * a + ph[1] + 3 * u) + .05 * math.sin(13 * a + ph[2] + 7 * u)); y = h * (u ** .85) * (1 + .16 * math.sin(2 * a + ph[3]) * u); V.append((x + w * k * math.sin(a), G_ + y, z + w * .6 * k * math.cos(a))); A.append((i / n, u))
    V.append((x, G_ + h * 1.04, z)); A.append((0, 1))
    for j in range(m):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; T += [(a, b, b + n), (a, b + n, a + n)]
    T += [(m * n + i, m * n + (i + 1) % n, (m + 1) * n) for i in range(n)]; tx = dabs(394, 2600, 1024, 40, 190, .40); hi, lo = (np.array(bgr(q), np.float32) for q in (("#b98a68", "#4c3240") if mood == "war" else LIT[mood])); sun = nrm(np.array(SUNS[mood], float))
    def paint(a, p, nn): t = lookup(tx, p[:, 0] * 14 + p[:, 2] * 9, p[:, 1] * 9) - .5; l = np.clip(nn @ sun * 1.0 + .26 + t * .55, 0, 1); l = np.round(l * 5) / 5 * .6 + l * .4; c = lo * (1 - l[:, None]) + hi * l[:, None]; cr = np.abs(((p[:, 0] * .11 + .6 * np.sin(p[:, 1] * .16) + t * .8) % 1) - .5) > .475; c[cr] *= .5; dx, y = p[:, 0] - x - cave, p[:, 1] - G_; c[(np.abs(dx) < 7.2 * np.sqrt(np.clip(1 - (y / 15.) ** 2, 0, 1)) * (1 + .1 * np.sin(y * 1.3))) & (y < 15) & (p[:, 2] > z)] = np.array(bgr("#120c18"), np.float32); return c
    return Solid(np.array(V), np.array(T), np.array(A, float), paint)

# ---------------------------------------------------------------- places
MOODS = {"day": (DAY, dict(sun_az=(.55, .60), mist=.8)), "morn": (MORN, dict(sun_az=(-.30, .16), mist=.9)), "dusk": (DUSK, dict(sun_az=(.12, .055), mist=.7)), "night": (NIGHT, dict(stars=True, moon=(.22, .40), mist=.6)), "dark": (DARK, dict(sun_az=(-.14, .03), mist=.7)), "war": (WAR, dict(sun_az=(.40, .40), mist=1.))}
def huts(P, mood="day"): return houses(P, dict(dict(wall="#c98d5a", wall_d="#5a3540", band="#e8cf9c", straw="#dcb35e", straw_d="#80553f"), **WALLS[mood]), SUNS[mood])
COURT = [("baobab", -56, -78, 58, 1), ("baobab", 72, -120, 66, 2), ("acacia", -96, -150, 34, 3), ("acacia", 110, -170, 36, 4), ("baobab", -118, -190, 60, 5)]
WILD = (("baobab", 7, 36, 62), ("acacia", 22, 16, 32))
def court(mood="day", name="", house=(4, -96, {}), side=((-46, -112, 1.0, 3, .5), (58, -98, .95, 5, -.5), (92, -132, 1.0, 6, -.6)), plants=COURT, **k):
    """The beaten yard in front of the king's great house."""
    pal, d = MOODS[mood]; q = dict(dict(seed=31, hill=.55, bushes=150, keep=lambda x, z: z < -60 or abs(x) > 46, plants=plants, wild=WILD, near=190., far=520.), **d); q.update(k); hx, hz, hk = house; return once(("court", mood, name), lambda: Land(pal, **dict(q, huts=[clay(hx, hz, mood=mood, **dict(dict(w=74, d=36, h=36, bays=7, tall=.30), **hk))] + huts(side, mood))))
def savanna(mood="day", name="", plants=(("baobab", -40, -88, 58, 1), ("baobab", 46, -130, 66, 2), ("acacia", 24, -92, 26, 3), ("acacia", -86, -140, 34, 4)), solids=(), **k):
    """Open grassland: dry gold grass, baobabs, flat-topped acacias."""
    pal, d = MOODS[mood]; q = dict(dict(seed=47, hill=.6, bushes=430, keep=lambda x, z: math.hypot(x, z) > 9, plants=plants, wild=WILD, near=150., far=520.), **d); q.update(k); return once(("savanna", mood, name), lambda: Land(pal, **dict(q, huts=[f() for f in solids])))

# ---------------------------------------------------------------- mist
def drifting(im, cam, t, col, amt=.6, y0=0., h=5., z=(-60, 10), seed=3, n=26, speed=2.5):
    """Banks of low mist sliding past."""
    m = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); zz = z[0] + (z[1] - z[0]) * u[0]; x = ((u[1] * 160 + t * speed * (1 + u[2])) % 160) - 80; q = cam.proj(np.array([[x, GROUND + y0 + h * .5 * u[3], zz]]))[0]
        if q[2] < 5: continue
        k = cam.f / q[2] / 4; cv2.ellipse(m, ((float(q[0] / 4), float(q[1] / 4)), (float(k * 30 * (.6 + u[4])), float(k * h * .8)), 0.), float(.34), -1, cv2.LINE_AA)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 14), 0, 1); m = cv2.resize(m, (W, H))[..., None] * amt; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
