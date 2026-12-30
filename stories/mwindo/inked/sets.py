"""Where it happens: a village on a cleared hilltop in the mountain rainforest, a wide brown river, the forest from inside, the inside of a drum, and the land of the dead."""
import copy, functools
from inkedkit import *
from inkedkit.bg import noise, lookup, raster_solids, hut, paint3d
from things import V3
G_ = GROUND

DAY = dict(sky=[(-.02, "#eef3d6"), (.07, "#d2e8d2"), (.20, "#9ccfc6"), (.48, "#62aab8"), (1.0, "#3a7f9c")], ridge="#4f8a68", ridge2="#6fa393", far="#86b060", mid="#8d8a4a", near="#8a5a3a", shade="#2c4038", bush="#24613c", bushl="#93c456", tree="#1f5a3c", sun="#fff8d8", h1="#8dbcae", h2="#5a9a7c", h3="#33764f", mist="#e6efd8", wat="#a8713f")
DAWN = dict(sky=[(-.02, "#ffe7b8"), (.07, "#fbcfa0"), (.20, "#e6b4a6"), (.46, "#9cb2c4"), (1.0, "#5589ac")], ridge="#6d8f7c", ridge2="#93ab98", far="#b9b864", mid="#a5854c", near="#8a5a40", shade="#33434a", bush="#2f6646", bushl="#b6c062", tree="#2c5c48", sun="#fff2c8", h1="#c4b8a0", h2="#8aa692", h3="#55846a", mist="#ffe6c0", wat="#b88050")
DUSK = dict(sky=[(-.02, "#ff9f58"), (.07, "#ee7450"), (.20, "#b04f66"), (.46, "#563f74"), (1.0, "#242d58")], ridge="#4b4460", ridge2="#724c62", far="#7d7048", mid="#6a4a44", near="#452c36", shade="#1c1f42", bush="#1f3844", bushl="#6a6c4e", tree="#20324a", sun="#ffd294", h1="#94566a", h2="#5a4668", h3="#33395a", mist="#ee8a5e", wat="#7a4038")
NIGHT = dict(sky=[(-.02, "#38707f"), (.07, "#28566f"), (.20, "#1a3a58"), (.46, "#11243f"), (1.0, "#091328")], ridge="#17344a", ridge2="#22495e", far="#2f5a52", mid="#2c4048", near="#1c2834", shade="#0a1226", bush="#0e3034", bushl="#2c6858", tree="#0c2830", sun="#fff3cf", h1="#28566a", h2="#1b4052", h3="#102e3e", mist="#4a8896", wat="#2c3a48")
STORM = dict(sky=[(-.02, "#a9a8c4"), (.07, "#7f7fa8"), (.20, "#54557f"), (.46, "#33355c"), (1.0, "#191b38")], ridge="#3c4662", ridge2="#565e80", far="#5f7a58", mid="#5a5450", near="#46343c", shade="#181b34", bush="#1c3c40", bushl="#5f8a66", tree="#1a3640", sun="#e8e4ff", h1="#646c90", h2="#44506e", h3="#2a3c50", mist="#9c9cc0", wat="#5a4a50")
DEAD = dict(sky=[(-.02, "#b9c0cc"), (.07, "#959db0"), (.20, "#646b86"), (.46, "#3b4060"), (1.0, "#1b1e38")], ridge="#5a6078", ridge2="#7a8096", far="#9a9fae", mid="#6f7488", near="#464a60", shade="#20233c", bush="#4a4f66", bushl="#8a90a4", tree="#363a54", sun="#e8ecf4", h1="#7d8398", h2="#5b6078", h3="#3f435c", mist="#aeb6c6", wat="#4a5068")
DEEP = dict(DAY, sky=[(-.02, "#cfe0a0"), (.1, "#93bd76"), (.4, "#467f54"), (1.0, "#1b4438")], far="#7f9a52", mid="#5f5c36", near="#443626", shade="#1a2a28", bush="#1f5238", bushl="#84b856", tree="#204c3a", sun="#f7ffd0", mist="#c6dca0", bark="#4b3b34", barkl="#927c5e", leaf="#17402f", leafl="#74a84c", h1="#a8c890", h2="#7aa870", h3="#4f8456", wat="#96683c")
DEEPN = dict(NIGHT, sky=[(-.02, "#4a4a74"), (.1, "#363a64"), (.4, "#20244a"), (1.0, "#0d1028")], far="#3a4a58", mid="#2c3444", near="#1c2030", shade="#0a0d1e", bush="#142c38", bushl="#3f6a72", tree="#102430", mist="#565c88", bark="#1e2438", barkl="#5a6890", leaf="#0c1a28", leafl="#2c5060", h1="#3a4268", h2="#2a3254", h3="#1c2440")

@functools.lru_cache(None)
def _banana(i):
    """One plantain plant: broad torn leaves arching from a short thick stem."""
    r = np.random.default_rng(300 + i); w, h = 460, 480; a, v = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); x0 = w / 2 + r.uniform(-8, 8); top = np.array([x0 + r.uniform(-14, 14), 250.]); cv2.fillPoly(a, [np.array([(x0 - 17, 474), (top[0] - 11, 250), (top[0] + 11, 250), (x0 + 17, 474)], np.int32)], 1., cv2.LINE_AA); cv2.line(v, (int(x0 - 8), 470), (int(top[0] - 6), 255), .5, 5, cv2.LINE_AA)
    for k in range(10):
        an = math.pi * (k / 9) * 1.14 - .07 * math.pi + r.normal(0, .07); L = r.uniform(165, 215); d0 = np.array([math.cos(an), -math.sin(an)]); lit = float(np.clip(.42 + .45 * math.sin(an) + r.normal(0, .08), .1, 1)); Q = np.array([top + d0 * L * u * (1 - .10 * u) + [0, (150 - 70 * math.sin(an)) * u ** 2.3] for u in np.linspace(0, 1, 26)])
        n = np.gradient(Q, axis=0); n = np.c_[-n[:, 1], n[:, 0]] / np.linalg.norm(n, axis=1)[:, None]; u = np.linspace(0, 1, 26); wd = 33 * np.sin(np.pi * np.clip(.10 + .90 * u, 0, 1)) ** .7 * (1 + .10 * np.sin(u * 40 + k))
        for sg in (-1, 1):
            P = np.vstack([Q, (Q + sg * n * wd[:, None])[::-1]]); cv2.fillPoly(a, [np.round(P * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); cv2.fillPoly(v, [np.round(P * 16).astype(np.int32)], float(np.clip(lit + .13 * sg, 0, 1)), cv2.LINE_AA, 4)
            for j in r.integers(6, 25, 4): e = Q[j] + sg * n[j] * wd[j]; q = Q[j] + sg * n[j] * wd[j] * r.uniform(.2, .5); t = (Q[min(25, j + 1)] - Q[j]) * .5; cv2.fillPoly(a, [np.round(np.array([e - t, q, e + t]) * 16).astype(np.int32)], 0., cv2.LINE_AA, 4)
        for j in range(25): cv2.line(a, tuple(int(z * 8) for z in Q[j]), tuple(int(z * 8) for z in Q[j + 1]), 1., 5, cv2.LINE_AA, 3); cv2.line(v, tuple(int(z * 8) for z in Q[j]), tuple(int(z * 8) for z in Q[j + 1]), min(1., lit + .35), 3, cv2.LINE_AA, 3)
    return v, np.clip(a, 0, 1)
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
def _tall(i):
    """A rainforest giant: a long pale trunk with buttress roots, and a wide, layered crown far above the rest."""
    r = np.random.default_rng(1100 + i); w, h = 440, 760; a, v = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); ln = r.uniform(-26, 26); top = 250; P = np.array([(220 + ln * (1 - u) ** 2, 752 - (752 - top) * u) for u in np.linspace(0, 1, 24)])
    for j in range(23): wd = int(15 - 5 * j / 23 + 26 * max(0, 1 - j / 4.) ** 2); cv2.line(a, tuple(int(q * 8) for q in P[j]), tuple(int(q * 8) for q in P[j + 1]), 1., wd, cv2.LINE_AA, 3); cv2.line(v, (int(P[j][0] - 4), int(P[j][1])), (int(P[j + 1][0] - 4), int(P[j + 1][1])), .75, max(2, wd // 3), cv2.LINE_AA)
    B = []
    for k in range(5): an = -math.pi / 2 + (k - 2) * .42 + r.normal(0, .08); L = r.uniform(110, 165); e = P[-1] + np.array([math.cos(an) * L * 1.15, math.sin(an) * L * .85]); cv2.line(a, tuple(int(q) for q in P[-3]), tuple(int(q) for q in e), 1., 7, cv2.LINE_AA); cv2.line(v, tuple(int(q) for q in P[-3]), tuple(int(q) for q in e), .5, 3, cv2.LINE_AA); B.append(e)
    L = [(e[0] + r.normal(0, 18), e[1] + r.normal(0, 10), r.uniform(46, 74)) for e in B for _ in range(2)]
    for x, y, q in sorted(L, key=lambda c: -c[1]):
        cv2.ellipse(a, ((float(x), float(y)), (float(2.2 * q), float(1.0 * q)), 0.), 1., -1, cv2.LINE_AA); cv2.ellipse(v, ((float(x), float(y)), (float(2.2 * q), float(1.0 * q)), 0.), .16, -1, cv2.LINE_AA)
        for _ in range(60): an = r.uniform(0, 6.28); d = q * math.sqrt(r.random()); X_, Y_ = x + 1.05 * math.cos(an) * d, y + .46 * math.sin(an) * d; lit = np.clip(.45 - (Y_ - y) / (.8 * q) - .22 * (X_ - x) / q + r.normal(0, .14), 0, 1); cv2.ellipse(v, ((float(X_), float(Y_)), (float(r.uniform(10, 26)), float(r.uniform(4, 9))), float(r.normal(0, 18))), float(lit), -1, cv2.LINE_AA); cv2.ellipse(a, ((float(X_), float(Y_)), (float(r.uniform(10, 26)), float(r.uniform(4, 9))), 0.), 1., -1, cv2.LINE_AA)
    return v, np.clip(a, 0, 1)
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
def _crown(i):
    """The top of a tree seen from above the forest: a heaped dome of leaves."""
    r = np.random.default_rng(1500 + i); w, h = 420, 300; a, v = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); L = [(210 + r.normal(0, 70), 150 - 40 * math.cos((x - 210) / 90.) + r.normal(0, 16), r.uniform(48, 74)) for x in r.uniform(90, 330, 13)]
    for x, y, q in sorted(L, key=lambda c: c[1]):
        cv2.ellipse(a, ((float(x), float(y)), (float(2 * q), float(1.5 * q)), 0.), 1., -1, cv2.LINE_AA); cv2.ellipse(v, ((float(x), float(y)), (float(2 * q), float(1.5 * q)), 0.), .10, -1, cv2.LINE_AA)
        for _ in range(70): an = r.uniform(0, 6.28); d = q * math.sqrt(r.random()); X_, Y_ = x + .95 * math.cos(an) * d, y + .70 * math.sin(an) * d; lit = np.clip(.42 - (Y_ - y) / (1.0 * q) - .22 * (X_ - x) / q + r.normal(0, .14), 0, 1); cv2.ellipse(v, ((float(X_), float(Y_)), (float(r.uniform(9, 22)), float(r.uniform(5, 10))), float(r.normal(0, 25))), float(lit), -1, cv2.LINE_AA)
    cv2.rectangle(a, (120, 170), (300, 300), 1., -1); v *= np.interp(np.arange(h), [30, 110, 175, 230], [1.35, 1.0, .35, .10])[:, None].astype(np.float32); return np.clip(v, 0, 1), a
KIND = dict(banana=_banana, tree=_tree, tall=_tall, bare=_bare, crown=_crown)
class Land(Plain):
    """The kit's plain with rounded hills, haze, and painted things standing on it. plants: (kind, x, z, height, which); kind is banana, tree or cloud. lumpy: the hills are heaped like clouds."""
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
        if s._n == 2 and "wat" in s.pal: im = im * .26 + np.array(bgr(s.pal["wat"]), np.float32) * .84     # the second call is the river's mirror: brown water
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
            im = upto(np.ascontiguousarray(im), c0[2]); k = cam.f / c0[2] * h; f = min(.70, c0[2] / 700 * s.mist); b = max(.7, blur * 26 * abs(1 / c0[2] - 1 / focus) * focus / 6 * .7); sprite(im, c0, k, KIND[kd](i), A * (1 - f) + hz * f, B * (1 - f) + hz * f, b, fl)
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


GROVE = [("banana", -34, -58, 34, 1), ("banana", -46, -74, 40, 2), ("banana", -24, -84, 36, 3), ("banana", 38, -66, 38, 4), ("banana", 50, -84, 42, 5), ("banana", 28, -98, 36, 6), ("tall", -72, -128, 118, 1), ("tall", 80, -140, 126, 2), ("tall", -30, -190, 124, 3), ("tall", 34, -210, 130, 4), ("tall", 120, -190, 120, 5), ("tall", -128, -180, 126, 6), ("tree", -92, -120, 50, 2), ("tree", 98, -126, 54, 5)]
HUTS = ((-40, -104, .92, 3, .5), (4, -124, 1.25, 4, 0.), (50, -112, .95, 5, -.5), (-84, -132, .90, 6, .7), (92, -146, .95, 7, -.7))
MOODS = {"day": (DAY, dict(sun_az=(.55, .60), mist=.85)), "dawn": (DAWN, dict(sun_az=(-.16, .10), mist=.95)), "dusk": (DUSK, dict(sun_az=(.12, .055), mist=.7)), "night": (NIGHT, dict(stars=True, moon=(.16, .34), mist=.6)), "storm": (STORM, dict(mist=.6))}
WALLS = {"day": {}, "dawn": dict(wall="#c08a62", straw="#d9ac64"), "dusk": dict(wall="#9a5a44", wall_d="#3a2442", band="#8a4a40", straw="#b8744a", straw_d="#4e3048"), "night": dict(wall="#4a5a6e", wall_d="#16203a", band="#3c4a60", straw="#5f7482", straw_d="#1e2a42"), "storm": dict(wall="#7f6a74", wall_d="#2c2844", band="#6a5464", straw="#8f8488", straw_d="#3c3850")}
SUNS = {"day": (.6, .6, .4), "dawn": (-.5, .4, .5), "dusk": (.3, .35, -.5), "night": (.4, .6, .4), "storm": (-.3, .7, .3)}
def village(mood="day", name="", huts=HUTS, **k):
    """Tubondo, on its cleared hilltop: thatched houses, plantains behind them, forest giants and misty hills all round."""
    pal, d = MOODS[mood]; q = dict(dict(seed=31, hill=1.5, bushes=230, keep=lambda x, z: z < -44 or abs(x) > 40, plants=GROVE, wild=(("tall", 26, 70, 120), ("tree", 30, 26, 46), ("banana", 10, 24, 34)), near=170., far=460., huts=houses(huts, WALLS[mood], SUNS[mood])), **d); q.update(k); return once(("village", mood, name), lambda: Land(pal, **q))
FAR = [("tall", x, z, h, i) for i, (x, z, h) in enumerate(((-90, -128, 110), (-58, -140, 126), (-22, -132, 104), (8, -146, 130), (44, -134, 112), (78, -142, 128), (110, -132, 108)))] + [("tree", x, z, h, i) for i, (x, z, h) in enumerate(((-108, -104, 44), (-74, -100, 50), (-44, -103, 40), (-12, -100, 48), (22, -102, 44), (56, -100, 52), (92, -104, 46)))] + [("banana", -30, -98, 32, 2), ("banana", 36, -98, 34, 5)]
def river(mood="day", name="", near=None, bank=-88., **k):
    """The brown river between walls of forest. near: where the near bank begins (z), None for water right up to us."""
    pal, d = MOODS[mood]; e = 1e3 if near is None else near; q = dict(dict(seed=47, hill=1.5, bushes=260, keep=lambda x, z: z < bank - 3 or z > e + 2, plants=FAR, wild=(("tall", 20, 80, 130), ("tree", 24, 30, 50)), near=170., far=460., water=lambda X_, Z_: np.minimum(Z_ - bank + 3.5 * np.sin(X_ * .05), e - Z_ + 1.6 * np.sin(X_ * .11))), **d); q.update(k); return once(("river", mood, name), lambda: Land(pal, **q))
def under(name="", **k):
    """The land of the dead: grey, still, no sun, dead trees, slopes like the inside of a crater."""
    q = dict(dict(seed=71, hill=2.6, bushes=70, keep=lambda x, z: z < -30 or abs(x) > 40, mist=.9, plants=[("bare", -26, -58, 46, 1), ("bare", 34, -74, 58, 2), ("bare", -58, -96, 62, 3), ("bare", 8, -120, 56, 4), ("bare", 70, -120, 64, 5)], wild=(("bare", 16, 30, 54),), near=130., far=420.), **k); return once(("under", name), lambda: Land(DEAD, **q))
def forest(mood="day", name="", **k): return once(("forest", mood, name), lambda: Forest(DEEP if mood == "day" else DEEPN, **dict(dict(shafts=.8 if mood == "day" else .35), **k)))

class InsideDrum:
    """Inside the drum: hollowed wood all round, a hide overhead with daylight coming through it. knock: the hide lights up where somebody taps."""
    def __init__(s, r=5.2, h=13., wood="#6d4228", dark="#1c0f16", light="#ffbf74"):
        s.r, s.h = r, h; s.w, s.d, s.l = (np.array(bgr(q), np.float32) for q in (wood, dark, light)); n = 64; tx, tx2 = dabs(311, 4200, 1024, 24, 120, .12), dabs(312, 2600, 1024, 50, 190, .40); V, A, T = [], [], []; m = 14
        for j in range(m + 1):
            for i in range(n + 1): a = 2 * math.pi * i / n; V.append((r * math.sin(a), G_ + h * j / m, r * math.cos(a))); A.append((i / n, j / m))
        for j in range(m):
            for i in range(n): q = j * (n + 1) + i; T += [(q, q + 1, q + n + 2), (q, q + n + 2, q + n + 1)]
        def wall(a, p, nn): t, t2 = lookup(tx, a[:, 0] * 2100, a[:, 1] * 260) - .5, lookup(tx2, a[:, 0] * 900, a[:, 1] * 300) - .5; g_ = np.sin(a[:, 0] * 236 + 2.6 * np.sin(a[:, 1] * 7 + a[:, 0] * 40)) * .5 + .5 * np.sin(a[:, 0] * 590 + 3 * np.sin(a[:, 1] * 11)); l = np.clip(.10 + .80 * a[:, 1] ** 1.7 + .10 * g_ + .05 * t, 0, 1)[:, None]; return s.d * (1 - l) + (s.w * .55 + s.l * .45 * l + (g_[:, None] * 12)) * l
        def top(a, p, nn): x, z = p[:, 0], p[:, 2]; t2 = lookup(tx2, x * 34 + 400, z * 34 + 400) - .5; rr = np.hypot(x, z) / s.r; l = np.clip(1.02 - .55 * rr ** 2 + .28 * t2, 0, 1)[:, None]; c = np.array(bgr("#b0522c"), np.float32) * (1 - l) + np.array(bgr("#ffd08a"), np.float32) * l; return c
        def flr(a, p, nn): return np.tile(s.d * .9, (len(p), 1))
        q = np.linspace(0, 2 * math.pi, 48, endpoint=False); disc = lambda y: np.vstack([[0, y, 0], np.c_[r * np.sin(q), np.full(48, y), r * np.cos(q)]]); DT = np.array([(0, i + 1, (i + 1) % 48 + 1) for i in range(48)]); s.sol = [Solid(np.array(V), np.array(T), np.array(A), wall), Solid(disc(G_ + h), DT, np.zeros((49, 2)), top), Solid(disc(G_ - .3), DT, np.zeros((49, 2)), flr)]
    def render(s, cam, focus=20., blur=1., t=0.): im, m, _ = raster_solids(cam, s.sol, .5); im = np.where(m[..., None], im, s.d * .8); im = cv2.GaussianBlur(im.astype(np.float32), (0, 0), max(.6, 2.4 * blur)); return np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC) / 255, 0, 1)

# ---------------------------------------------------------------- mist
def drifting(im, cam, t, col, amt=.6, y0=0., h=5., z=(-60, 10), seed=3, n=26, speed=2.5):
    """Banks of low mist sliding past."""
    m = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); zz = z[0] + (z[1] - z[0]) * u[0]; x = ((u[1] * 160 + t * speed * (1 + u[2])) % 160) - 80; q = cam.proj(np.array([[x, GROUND + y0 + h * .5 * u[3], zz]]))[0]
        if q[2] < 5: continue
        k = cam.f / q[2] / 4; cv2.ellipse(m, ((float(q[0] / 4), float(q[1] / 4)), (float(k * 30 * (.6 + u[4])), float(k * h * .8)), 0.), float(.34), -1, cv2.LINE_AA)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 14), 0, 1); m = cv2.resize(m, (W, H))[..., None] * amt; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m

class Forest(Plain):
    """Trunks from the ground to beyond the top of the picture, ferns between them, leaves overhead and light coming through."""
    def __init__(s, pal, seed=5, clear=16., n=54, near=20., far=230., shafts=.5, **k):
        super().__init__(pal, seed=seed, trees=0, ridge=.0, **dict(dict(bushes=420, keep=lambda x, z: math.hypot(x, z) > clear and z < 30), **k)); r = np.random.default_rng(seed + 1); s.sf = shafts; s.tk = []
        while len(s.tk) < n:
            z = 14 - r.random() ** 1.5 * far; x = r.uniform(-1, 1) * (26 + .55 * abs(z - 14))
            if math.hypot(x, z) > clear and (z < -clear * .8 or abs(x) > clear) and all(math.hypot(x - q[0], z - q[1]) > 6 for q in s.tk): s.tk.append((x, z, r.uniform(1.8, 4.2), int(r.integers(0, 99)), r.uniform(-.06, .06)))
        s.tx = dabs(seed + 40, 5200, 1024, 24, 150, .10); s.lf = dabs(seed + 41, 5200, 1024, 18, 60, .5)
    def render(s, cam, focus=26., blur=1., t=0., turn=0.):
        im = (super().render(cam, focus, blur, t, turn) * 255).astype(np.float32); p = {k: np.array(bgr(v), np.float32) for k, v in s.pal.items() if isinstance(v, str)}; hz = p["mist"]; yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32) * 2; up = np.clip((H * .52 - yy) / (H * .5), 0, 1)
        lf = cv2.resize(s.lf, (W, W), interpolation=cv2.INTER_LINEAR); lf = np.tile(lf, (2, 1))[:H, :W]; c = np.clip((lf - .52 + .55 * cv2.resize(up, (W, H)) ** 1.2) * 5, 0, 1)[..., None] * .96; im = im * (1 - c) + (p["leaf"] + (p["leafl"] - p["leaf"]) * np.clip((lf[..., None] - .55) * 2.2, 0, 1) * .7) * c
        for x, z, r, sd, ln in sorted(s.tk, key=lambda v: float(np.dot(np.array([v[0], G_, v[1]]) - cam.pos, cam.R[2])), reverse=True):
            q = cam.proj(np.array([[x, G_, z], [x + ln * 90, G_ + 90, z]]))
            if q[0, 2] < 9 or q[1, 2] < 5: continue
            k = cam.f / q[0, 2]; f = float(np.clip(q[0, 2] / 260, 0, .82)); b = max(.7, blur * 26 * abs(1 / q[0, 2] - 1 / focus) * focus / 6 * .8); y1 = int(min(H - 1, q[0, 1])); dy = q[0, 1] - q[1, 1]
            if y1 < 2 or dy < 5: continue
            Y_ = np.arange(0, y1 + 1, dtype=np.float32); u = (q[0, 1] - Y_) / dy; cx = q[0, 0] + (q[1, 0] - q[0, 0]) * u + 3 * np.sin(u * 23 + sd) * k * .05; hw = r * k * (1 + 1.1 * np.exp(-u * 26) - .25 * np.clip(u, 0, 1)); X0, X1 = int(max(0, (cx - hw).min() - 3 * b - 2)), int(min(W, (cx + hw).max() + 3 * b + 3))
            if X1 - X0 < 2: continue
            gx = np.arange(X0, X1, dtype=np.float32)[None]; v = (gx - cx[:, None]) / hw[:, None]; root = .16 * np.sin(v * 13 + sd) * np.exp(-u * 30)[:, None]; a = np.clip((1 - np.abs(v) + root) * hw[:, None] / (1.2 * b + 1), 0, 1); tx = s.tx[(u[:, None] * 900 + sd * 11).astype(int) % 1024, (np.arcsin(np.clip(v, -1, 1)) * 160 + sd * 37).astype(int) % 1024]
            if b > 1.5: tx = cv2.GaussianBlur(tx, (0, 0), b * .7)
            l = np.clip(.42 - .55 * v + (tx - .5) * 1.1, 0, 1)[..., None]; col = p["bark"] * (1 - l) * .75 + p["barkl"] * l * .85; col = col * (1 - f) + hz * f; R_ = im[0:y1 + 1, X0:X1]; R_[:] = R_ * (1 - a[..., None]) + col * a[..., None]
        if s.sf:
            sh = np.zeros((H // 4, W // 4), np.float32)
            for i in range(7): g = np.random.default_rng(i + s.seed * 9); x0 = g.uniform(-.2, 1.0) * W / 4; w_ = g.uniform(14, 46); cv2.fillPoly(sh, [np.array([(x0, -5), (x0 + w_, -5), (x0 + w_ * 2.2 + 120, H / 4 * .8), (x0 + 95, H / 4 * .8)], np.int32)], float(g.uniform(.35, 1.)))
            sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 7), (W, H)) * np.linspace(1, .15, H, dtype=np.float32)[:, None]; im = im + (p["sun"] - im * .5) * (sh * .20 * s.sf)[..., None]
        return np.clip(im, 0, 255) / 255
