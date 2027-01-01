"""Where it happens: the green hills of Buganda, and the king's court on the clouds."""
import copy, functools
from inkedkit import *
from inkedkit.bg import noise, lookup, raster_solids, hut
G_ = GROUND

DAY = dict(sky=[(-.02, "#fdf3d2"), (.07, "#d8edd8"), (.20, "#9ed6d0"), (.48, "#5fb0c6"), (1.0, "#3a86ac")], ridge="#6fa276", ridge2="#7fb4a0", far="#b9c65e", mid="#7f9c42", near="#4f6a34", shade="#2c4438", bush="#2f6b3c", bushl="#a4c95a", tree="#2f6a44", sun="#fff6d2", h1="#a4cdb0", h2="#7fb586", h3="#569458", mist="#f0f4da")
DAWN = dict(sky=[(-.02, "#ffe9b4"), (.07, "#fdcb94"), (.20, "#eeb09a"), (.46, "#9fb0c8"), (1.0, "#5589b4")], ridge="#7f9f78", ridge2="#9db090", far="#d6c56a", mid="#93a04c", near="#58683a", shade="#33454a", bush="#3a6a46", bushl="#bcc65e", tree="#3a6648", sun="#fff0c0", h1="#d2c09a", h2="#a3b084", h3="#6f9262", mist="#ffe6b8")
DUSK = dict(sky=[(-.02, "#ff9f58"), (.07, "#ef7450"), (.20, "#b84f66"), (.46, "#5c4078"), (1.0, "#262e5c")], ridge="#54465e", ridge2="#7a5060", far="#93804a", mid="#5b5c44", near="#303c3e", shade="#1c2042", bush="#263c44", bushl="#7a6a4e", tree="#28364c", sun="#ffd294", h1="#a4586a", h2="#664868", h3="#3c3c5a", mist="#f0905e")
NIGHT = dict(sky=[(-.02, "#3a6f8c"), (.07, "#2a587c"), (.20, "#1c3c64"), (.46, "#122648"), (1.0, "#0a1430")], ridge="#1b3654", ridge2="#234a68", far="#35605e", mid="#25443f", near="#132a34", shade="#0a1328", bush="#103436", bushl="#2f6a5c", tree="#0f2c36", sun="#fff3cf", h1="#2a5c74", h2="#1e445c", h3="#143246", mist="#4a86a0")
SKY = dict(sky=[(-.02, "#fff4d6"), (.08, "#fde6bc"), (.22, "#d9e6da"), (.46, "#93cbdc"), (1.0, "#4b97c2")], ridge="#fbe9cc", ridge2="#f3e2cc", far="#fdf0d6", mid="#f5e3c8", near="#dccbb8", shade="#a9a0b0", bush="#cfc3c4", bushl="#fff8e8", tree="#cdbfc4", sun="#fff8dc", h1="#f6e2c6", h2="#f9e9d0", h3="#fdf2de", mist="#fff6e0")
STORM = dict(sky=[(-.02, "#f3c79a"), (.08, "#cf9c96"), (.22, "#8b7a9c"), (.46, "#55588c"), (1.0, "#2c335f")], ridge="#c9a6a4", ridge2="#b394a4", far="#dcc0b4", mid="#b7a0ac", near="#857a98", shade="#4c4a72", bush="#6d678c", bushl="#e4c8b8", tree="#6a6488", sun="#ffe0b0", h1="#a88ca0", h2="#bd9ea6", h3="#d0b0ae", mist="#e8bfa0")
EVE = dict(sky=[(-.02, "#7f8fb4"), (.08, "#5f719e"), (.22, "#40517f"), (.46, "#2b3764"), (1.0, "#151c42")], ridge="#8a93b4", ridge2="#707aa2", far="#a4a9c4", mid="#7c84a8", near="#4b5379", shade="#262c52", bush="#454d78", bushl="#a7aecb", tree="#3f4770", sun="#f6f0da", h1="#5a668f", h2="#6d789f", h3="#828cb0", mist="#8d9abc")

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
def _cumulus(i):
    """A heaped cloud, flat below, bright on top."""
    r = np.random.default_rng(500 + i); w, h = 620, 380; a, v = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); L = [(310 + r.normal(0, 95), 250 - abs(r.normal(0, 60)), r.uniform(52, 92)) for _ in range(11)] + [(310, 210, 120), (190, 285, 78), (430, 285, 82)]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for x, y, q in sorted(L, key=lambda c: c[1]):
        d = np.hypot(xx - x, yy - y); m = np.clip((q - d) / 1.5, 0, 1); lit = np.clip(.62 - (yy - y) / (1.7 * q) - (xx - x) / (3.4 * q), 0, 1); v = v * (1 - m) + lit * m; a = np.maximum(a, m); rim = np.clip(1 - np.abs(q - d) / 2.6, 0, 1) * (yy < y + q * .3); v = v * (1 - .22 * rim)
    a *= np.clip((338 - yy) / 26, 0, 1); return v, a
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

class Land(Plain):
    """The kit's plain with rounded hills, haze, and painted things standing on it. plants: (kind, x, z, height, which); kind is banana, tree or cloud. lumpy: the hills are heaped like clouds."""
    def __init__(s, pal, seed=1, hill=1., mist=.6, plants=(), wild=(("tree", 26, 14, 30),), near=80., far=420., lumpy=False, **k):
        super().__init__(pal, seed=seed, trees=0, **dict(dict(ridge=.35), **k)); s.hk, s.mist, s.lumpy = hill, mist, lumpy; s.hn = [noise((1, 2048), c, seed + 20 + i, 2)[0] for i, c in enumerate((620, 420, 300))]; r = np.random.default_rng(seed + 9); s.pl = [(x, z, h, w, bool(w % 2), kd) for kd, x, z, h, w in plants]
        if lumpy:
            for i in range(3): u = np.arange(2048); f = (13, 19, 29)[i]; b = np.abs(np.sin(np.pi * f * u / 2048 + 2 * np.sin(2 * np.pi * u / 2048 * 3 + i))) ** .6; s.hn[i] = .40 * s.hn[i] + .42 * b * (.6 + .8 * s.hn[(i + 1) % 3][::-1])
        for kd, n, a, b in wild: s.pl += [(r.uniform(-.75, .75) * (z := -r.uniform(near, far)) * -1, z, r.uniform(a, b), int(r.integers(0, 9)), r.random() < .5, kd) for _ in range(n)]
    def _sky(s, el, az, p, t):
        im = super()._sky(el, az, p, t); mi = np.array(bgr(s.pal["mist"]), np.float32)
        for i, (nm, hgt, base) in enumerate((("h1", .150, .055), ("h2", .105, .030), ("h3", .062, .012))):
            u = ((az / (2 * np.pi) + .5) * (3 + i) % 1) * 2048; prof = (np.interp(u, np.arange(2048), np.r_[s.hn[i][:-1], s.hn[i][0]]) * hgt + base) * s.hk; prof = prof + .0022 * np.sin(az * 310 + i) * np.sin(az * 97) * (i + 1); m = np.clip((prof - el) / .0028, 0, 1)[..., None]; col = np.array(bgr(s.pal[nm]), np.float32); fade = np.clip(1 - (el / np.maximum(prof, 1e-3)), 0, 1); low = np.clip(fade * 1.15 - .12, 0, 1)[..., None] * s.mist
            c = col + ((s._c2 - .5) * 16)[..., None] + (np.clip((el - prof * .8) / (prof * .2 + 1e-4), 0, 1) * 10)[..., None]; im = im * (1 - m) + (c * (1 - low) + mi * low) * m
        return im
    def render(s, cam, focus=26., blur=1., t=0., turn=0.):
        im = super().render(cam, focus, blur, t, turn) * 255; ct, st = math.cos(turn), math.sin(turn); hz = np.array(bgr(s.pal["mist"]), np.float32); P = [(x * ct + z * st, -x * st + z * ct, *q) for x, z, *q in s.pl]; A, B = np.array(bgr(s.pal["tree"]), np.float32), np.array(bgr(s.pal["bushl"]), np.float32)
        for x, z, h, i, fl, kd in sorted(P, key=lambda v: float(np.dot(np.array([v[0], G_, v[1]]) - cam.pos, cam.R[2])), reverse=True):
            c0 = cam.proj(np.array([[x, G_, z]]))[0]
            if c0[2] < 14: continue
            k = cam.f / c0[2] * h; f = min(.70, c0[2] / 700 * s.mist); b = max(.7, blur * 26 * abs(1 / c0[2] - 1 / focus) * focus / 6 * .7); sprite(im, c0, k, KIND[kd](i), A * (1 - f) + hz * f, B * (1 - f) + hz * f, b, fl)
        return np.clip(im, 0, 255) / 255
KIND = dict(banana=_banana, tree=_tree, cloud=_cumulus)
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
GROVE = [("banana", -34, -58, 40, 1), ("banana", -46, -74, 46, 2), ("banana", -26, -82, 42, 3), ("banana", 38, -66, 44, 4), ("banana", 50, -84, 48, 5), ("banana", 30, -96, 42, 6), ("tree", -78, -120, 46, 2), ("tree", 84, -130, 50, 5)]
MOODS = {"day": (DAY, dict(sun_az=(.55, .55))), "dawn": (DAWN, dict(sun_az=(-.16, .10), mist=.8)), "dusk": (DUSK, dict(sun_az=(.12, .055), mist=.7)), "night": (NIGHT, dict(stars=True, moon=(.16, .34), mist=.6))}
def buganda(mood="day", name="", **k):
    pal, d = MOODS[mood]; q = dict(dict(seed=31, hill=1.35, bushes=240, keep=lambda x, z: z < -30 or abs(x) > 34, plants=GROVE, wild=(("tree", 30, 14, 30), ("banana", 26, 16, 26))), **d); q.update(k); return once((mood, name), lambda: Land(pal, **q))
COURT = dict(day=(SKY, dict(sun_az=(-.5, .52))), storm=(STORM, dict(sun_az=(.3, .12))), eve=(EVE, dict(stars=True, moon=(-.22, .36))))
PALE = dict(wall="#e3cfa4", wall_d="#8a7a8c", band="#4f8fb0", straw="#efd9a2", straw_d="#a08c84")
def court(mood="day", name="", huts=((-66, -150, 1.5, 3, .5), (8, -178, 2.3, 4, 0.), (78, -160, 1.4, 5, -.5)), **k):
    pal, d = COURT[mood]; q = dict(dict(seed=17, hill=1.5, lumpy=True, bushes=0, mist=.45, huts=houses(huts, PALE if mood == "day" else dict(PALE, straw={"storm": "#c9a99a", "eve": "#8b90b2"}[mood], wall={"storm": "#a88f98", "eve": "#6a7096"}[mood], straw_d={"storm": "#6f6480", "eve": "#4a5078"}[mood])) if huts else None, plants=[("cloud", -40, -70, 22, 1), ("cloud", 44, -82, 26, 2), ("cloud", -18, -112, 20, 3), ("cloud", 30, -124, 22, 4), ("cloud", -90, -120, 34, 5), ("cloud", 100, -130, 36, 6)], wild=(("cloud", 16, 16, 30),)), **d); q.update(k); return once(("court", mood, name), lambda: Land(pal, **q))
class Above:
    """A place seen from high over it: the people stand on cloud, the land lies `deep` below."""
    def __init__(s, bg, deep): s.bg, s.deep = bg, deep
    def render(s, cam, **k): c = copy.copy(cam); c.pos = cam.pos + np.array([0, s.deep, 0.]); return s.bg.render(c, **k)

# ---------------------------------------------------------------- mist
def drifting(im, cam, t, col, amt=.6, y0=0., h=5., z=(-60, 10), seed=3, n=26, speed=2.5):
    """Banks of low mist sliding past."""
    m = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); zz = z[0] + (z[1] - z[0]) * u[0]; x = ((u[1] * 160 + t * speed * (1 + u[2])) % 160) - 80; q = cam.proj(np.array([[x, GROUND + y0 + h * .5 * u[3], zz]]))[0]
        if q[2] < 5: continue
        k = cam.f / q[2] / 4; cv2.ellipse(m, ((float(q[0] / 4), float(q[1] / 4)), (float(k * 30 * (.6 + u[4])), float(k * h * .8)), 0.), float(.34), -1, cv2.LINE_AA)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 14), 0, 1); m = cv2.resize(m, (W, H))[..., None] * amt; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
