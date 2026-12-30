"""Where it happens: the palace of old Oyo under its thatch, the granite hill above it, the town and its wall, the road out, and two courtyards of today."""
import copy, functools
from inkedkit import *
from inkedkit.bg import noise, lookup, raster_solids, hut
from things import V3
G_ = GROUND

def paint3d(im, cam, solids, p, coc):
    """Solids drawn far to near over a 0..1 image. Neighbours that are about equally sharp are painted together, which is much quicker for a whole town."""
    Q = []
    for s in sorted(solids, key=lambda s: -np.dot(s.c - cam.pos, cam.R[2])):
        d = float(np.dot(s.c - cam.pos, cam.R[2])); q = cam.proj(s.V); q = q[q[:, 2] > 1]
        if d < 4 or not len(q) or q[:, 0].max() < 0 or q[:, 0].min() > W or q[:, 1].max() < 0 or q[:, 1].min() > H: continue
        b = max(.8, coc(d)); bx = [q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()]
        if Q and abs(Q[-1][1] - b) < .12 + .10 * b: g = Q[-1]; g[0].append(s); g[2] = [min(g[2][0], bx[0]), min(g[2][1], bx[1]), max(g[2][2], bx[2]), max(g[2][3], bx[3])]
        else: Q.append([[s], b, bx])
    im = np.ascontiguousarray(im)
    for g, b, bx in Q:
        c, a, _ = raster_solids(cam, g); m = int(b * 4) + 3; x0, y0, x1, y1 = max(0, int(bx[0]) - m), max(0, int(bx[1]) - m), min(W, int(bx[2]) + m), min(H, int(bx[3]) + m); a = a[y0:y1, x0:x1].astype(np.float32); c = cv2.GaussianBlur(c[y0:y1, x0:x1] * a[..., None], (0, 0), b); a = cv2.GaussianBlur(a, (0, 0), b); R_ = im[y0:y1, x0:x1]; im[y0:y1, x0:x1] = R_ * (1 - a[..., None]) + c / 255
    return im

DAY = dict(sky=[(-.02, "#fdeec4"), (.07, "#f0e3bf"), (.20, "#a9d4cf"), (.48, "#5fafc4"), (1.0, "#2f7ea6")], ridge="#b98a52", ridge2="#c9a878", far="#c9b75c", mid="#c08f4c", near="#a9693f", shade="#5a3a3a", bush="#5f7a36", bushl="#aebf58", tree="#3f6a34", sun="#fff6d2", h1="#d8bd90", h2="#c79c62", h3="#a88246", mist="#fbe9be", wat="#6fb4bf")
MORN = dict(DAY, sky=[(-.02, "#ffe9b4"), (.07, "#ffd49a"), (.20, "#f0b795"), (.46, "#8fb2c4"), (1.0, "#4a86ae")], far="#d2ae60", mid="#bd884e", near="#9c623e", shade="#4c343e", bush="#5c7038", bushl="#d0b45a", tree="#46603a", mist="#ffe0ae", h1="#e0b48c", h2="#c08c62", h3="#96704a")
DUSK = dict(sky=[(-.02, "#ffb25a"), (.07, "#f58148"), (.20, "#c65458"), (.46, "#6c3f70"), (1.0, "#272c5a")], ridge="#6a3f50", ridge2="#8d4f56", far="#a96a44", mid="#8a5040", near="#5a3038", shade="#231c3e", bush="#46303c", bushl="#a87848", tree="#2c2438", sun="#ffdc98", h1="#a4585c", h2="#734456", h3="#4a3048", mist="#f4915a", wat="#c86a4c")
NIGHT = dict(sky=[(-.02, "#3f6a86"), (.07, "#2c5072"), (.20, "#1d375c"), (.46, "#122242"), (1.0, "#0a1229")], ridge="#1c3450", ridge2="#28476a", far="#4a5868", mid="#3a4458", near="#262c40", shade="#0c1126", bush="#1a2a40", bushl="#4f6478", tree="#121d34", sun="#fff3cf", h1="#2c4c6a", h2="#203a56", h3="#152840", mist="#50789a", wat="#2c4a68")
DARK = dict(sky=[(-.02, "#c4553c"), (.07, "#8f3140"), (.20, "#54223f"), (.46, "#2b1836"), (1.0, "#120d22")], ridge="#3a1c34", ridge2="#5a2a3c", far="#6a3a38", mid="#4e2c34", near="#33202c", shade="#120d20", bush="#251828", bushl="#6a4040", tree="#160f20", sun="#ffb070", h1="#6a2c3c", h2="#46203a", h3="#2a162c", mist="#a84440", wat="#7a3040")
WAR = dict(sky=[(-.02, "#f3d9a0"), (.07, "#e6bf84"), (.20, "#cfa07c"), (.46, "#94858e"), (1.0, "#566a86")], ridge="#a87a50", ridge2="#bd946c", far="#cfa15c", mid="#bb8448", near="#935c38", shade="#4a3038", bush="#77663a", bushl="#cfa650", tree="#5a5232", sun="#fff0c8", h1="#cfa680", h2="#b08460", h3="#8c6448", mist="#f0cf96", wat="#a88a70")

STORM = dict(sky=[(-.02, "#f08a45"), (.05, "#cf5f36"), (.13, "#85383a"), (.30, "#3a2236"), (.60, "#191426"), (1.0, "#0b0913")], ridge="#54303a", ridge2="#7a4238", far="#8a5a42", mid="#6a443c", near="#44303a", shade="#1c1626", bush="#2e2a30", bushl="#86643e", tree="#241f28", sun="#ffbe78", h1="#8a4436", h2="#5e3034", h3="#3a2430", mist="#c4643c", wat="#7a4038")
BLAZE = dict(sky=[(-.02, "#8a3426"), (.06, "#5a2230"), (.16, "#33182e"), (.36, "#1c1226"), (1.0, "#0a0812")], ridge="#3a1c2a", ridge2="#56262e", far="#7a3e30", mid="#5a2e2e", near="#38222c", shade="#140e1c", bush="#241a24", bushl="#8a4a30", tree="#18121c", sun="#ff9a4a", h1="#5a2a30", h2="#3e2030", h3="#281828", mist="#7a3028", wat="#6a3028")
ASHY = dict(sky=[(-.02, "#dcd6cc"), (.08, "#cfcac6"), (.22, "#b3b1b6"), (.50, "#8d8e9a"), (1.0, "#62667a")], ridge="#8f8a8c", ridge2="#a6a1a0", far="#b5ada0", mid="#9c948c", near="#7a7274", shade="#44404c", bush="#6c6a66", bushl="#bab09c", tree="#4e4c54", sun="#f6f0e4", h1="#b8b3b2", h2="#9c9899", h3="#807d82", mist="#d6d0c8", wat="#8a8c96")

for P_, a_, b_ in ((STORM, "#241a26", "#8a5442"), (BLAZE, "#1a1220", "#7a4030"), (ASHY, "#5a545a", "#aaa29c"), (DAY, "#6b4a44", "#d9a884"), (MORN, "#6e4a4a", "#e0a886"), (DUSK, "#331f3c", "#a8604e"), (NIGHT, "#141f38", "#5f7690"), (DARK, "#1a1022", "#6a3a40"), (WAR, "#5c423e", "#c09878")): P_.update(bark=a_, barkl=b_)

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
            g = []
            while left and dp(left[0].c) > d: g.append(left.pop(0))
            if g: im = np.clip(paint3d(im / 255, cam, g, None, coc), 0, 1) * 255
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

# ---------------------------------------------------------------- walls of polished clay under thatch
LIT = {"day": ("#d98a5c", "#6a3640"), "morn": ("#e59a6a", "#6c3c48"), "dusk": ("#b85a42", "#341c40"), "night": ("#52647f", "#131a34"), "storm": ("#a8543c", "#2a1a2c"), "blaze": ("#d8602e", "#2c1424"), "ash": ("#a39a94", "#4c4650")}
SUNS = {"day": (.6, .6, .5), "morn": (-.6, .4, .5), "dusk": (.5, .35, .1), "night": (.4, .6, .4), "storm": (.6, .30, .35), "blaze": (.1, .5, .8), "ash": (.1, .9, .4)}
STRAW = {"day": ("#d9b165", "#6b4a3c"), "morn": ("#e4b76c", "#6c4844"), "dusk": ("#b8764a", "#3c2440"), "night": ("#5f7490", "#19233f"), "storm": ("#a86a40", "#2c1e2c"), "blaze": ("#c46a34", "#2a1622"), "ash": ("#a8a096", "#504a50")}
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
            m = q == 6                                             # a palace wall: a band of raised figures, dark carved doors
            if m.any(): X1, H1, nd = np.where(m, b[:, 3], 1.), np.where(m, b[:, 2], 1.), np.where(m, b[:, 0], 1.); R_ = _relief(); e = lookup(R_, np.clip((v - H1 * .60) / (H1 * .26), 0, .999) * 127, (u / 22. % 1) * 1023); z_ = m & (v > H1 * .60) & (v < H1 * .86); mix[z_] = .62 * e[z_]; e2 = lookup(R_, np.clip((v + .45 - H1 * .60) / (H1 * .26), 0, .999) * 127, ((u + .4) / 22. % 1) * 1023); al[z_ & (e2 > .5) & (e < .3)] *= .62; al[m & (np.abs(v - H1 * .585) < .22)] *= .55; al[m & (v < H1 * .16)] *= .72; wd = X1 * 2 / np.maximum(nd, 1); du = np.abs(((u + X1) / wd) % 1 - .5) * wd; dr = m & (nd > 0) & (du < 3.0) & (v < H1 * .56); al[m & (nd > 0) & (du < 3.9) & (v < H1 * .585) & ~dr] *= .55; q[dr] = 7
            m = q == 3                                             # a painted front: big raised knots in cream
            if m.any(): H1 = b[:, 2]; cu = ((u / 7.) % 1 - .5) * 7.; cv = v - H1 * .60; r_ = np.hypot(cu, cv); z_ = m & ((np.abs(r_ - 2.2) < .28) | ((np.abs(np.abs(cu) - np.abs(cv)) < .32) & (r_ < 3.1)) | (np.abs(cv) > 3.2) & (np.abs(cv) < 3.6)); mix[z_] = .7; al[m & (np.abs(r_ - 2.6) < .12)] *= .6
            m = q == 4                                             # a great gate: planks and iron studs
            if m.any(): c = np.array(bgr("#6b4028"), np.float32); 
            out = lo * (1 - l[:, None]) + hi * l[:, None]
            if (q == 4).any(): z_ = q == 4; pl = np.abs(((u / 1.7) % 1) - .5) > .46; st = (np.hypot(((u / 1.7) % 1 - .5) * 1.7, ((v / 2.2) % 1 - .5) * 2.2) < .26); c = np.where(st[:, None], np.array(bgr("#c9a25a"), np.float32), np.where(pl[:, None], np.array(bgr("#2c1716"), np.float32), np.array(bgr("#7a4a2c"), np.float32))) * (.55 + .6 * l[:, None]); out = np.where(z_[:, None], c, out)
            if (q == 7).any(): z_ = q == 7; c = np.array(bgr("#4a2a24"), np.float32) * (.35 + .6 * l[:, None]); g_ = (np.abs(((v / 2.6) % 1) - .5) > .44) | (np.abs(((u / 1.5) % 1) - .5) > .46); c = np.where(g_[:, None], c * .45, c); out = np.where(z_[:, None], c, out)
            if (q == 5).any(): out = np.where((q == 5)[:, None], np.array(bgr("#140d1c"), np.float32), out)
            out = out * (1 - mix[:, None]) + cream * (.35 + .65 * l[:, None]) * mix[:, None]; out = out * al[:, None]; return np.clip(out * (1 - haze) + mi * haze, 0, 255)
        return Solid(np.array(s.V), np.array(s.T), np.array(s.A, float), paint)

def slab(m, x, z, w, d, h, yaw=0., up=0., front=0, par=(0, 0, 0, 0), t=.25): F = rot(Y, yaw); m.block(F, np.array([x, G_ + up, z]), -w / 2, w / 2, -d / 2, d / 2, 0, h, t, front, 0, par)
@functools.lru_cache(None)
def _relief():
    """Raised figures on the clay: a long snake, a lizard, rings."""
    im = np.zeros((128, 1024), np.float32); u = np.arange(0, 1024, 4); P = np.stack([u, 64 + 26 * np.sin(u * 2 * np.pi / 128)], 1); cv2.polylines(im, [np.round(P * 8).astype(np.int32)], False, 1., 13, cv2.LINE_AA, 3); cv2.polylines(im, [np.round(P * 8).astype(np.int32)], False, .45, 3, cv2.LINE_AA, 3)
    for i in range(8): c = (64 + 128 * i, 64 + (34 if i % 2 else -34)); cv2.circle(im, c, 15, 1., 5, cv2.LINE_AA); cv2.circle(im, c, 5, 1., -1, cv2.LINE_AA)
    return im
def roof(x, z, w, d, h, rise, yaw=0., mood="day", over=6., seed=0, burn=0.):
    """A steep hipped roof of thatch: long ridge, deep eaves, courses of grass. burn: 0 whole, 1 black with glowing edges."""
    F = rot(Y, yaw); at = np.array([x, G_, z]); r = np.random.default_rng(seed + 5); X_, Z_ = w / 2 + over, d / 2 + over; rx = max(w / 2 - d * .42, 1.); V, T, A, N_ = [], [], [], []; n, m = 26, 9; e0 = h * .90 - over * .35; hi, lo = (np.array(bgr(q), np.float32) for q in STRAW[mood]); sun = nrm(np.array(SUNS[mood], float)); tx = dabs(seed % 5 + 31, 4200, 1024, 20, 90, .16)
    for a, b, c, d_ in (((-X_, Z_), (X_, Z_), (rx, 0), (-rx, 0)), ((X_, Z_), (X_, -Z_), (rx, 0), (rx, 0)), ((X_, -Z_), (-X_, -Z_), (-rx, 0), (rx, 0)), ((-X_, -Z_), (-X_, Z_), (-rx, 0), (-rx, 0))):
        a, b, c, d_ = (np.array(q, float) for q in (a, b, c, d_)); L = np.linalg.norm(b - a); i0 = len(V); nm = nrm(F @ np.cross(np.r_[b - a, 0][[0, 2, 1]], np.r_[d_ - a, 0][[0, 2, 1]] + V3(0, rise, 0)))
        for j in range(m + 1):
            v = j / m
            for i in range(n + 1): u = i / n; q = lerp(lerp(a, b, u), lerp(d_, c, u), v); y = e0 + (h + rise - e0) * v ** 1.12 + (r.uniform(-.5, .5) if j == 0 else 0) + .35 * math.sin(u * 9 + seed) * (1 - v); V.append(at + F @ np.array([q[0], y, q[1]])); A.append((u * L, v, len(N_)))
        N_.append(nm if nm[1] > 0 else -nm)
        for j in range(m):
            for i in range(n): p = i0 + j * (n + 1) + i; T += [(p, p + 1, p + n + 2), (p, p + n + 2, p + n + 1)]
    L_ = np.array([np.clip(np.dot(q, sun) * 1.0 + .30, 0, 1) for q in N_]); S_ = math.hypot(rise + h - e0, d / 2 + over)
    def paint(a, p, nn):
        k = np.clip(np.round(a[:, 2]).astype(int), 0, 3); u, v = a[:, 0], a[:, 1] * S_; t = lookup(tx, v * 13 + k * 200, u * 34 + seed * 77) - .5; t2 = lookup(tx, v * 30, u * 90 + k * 130) - .5; l = np.clip(L_[k] + t * .55 + t2 * .35, 0, 1); lay_ = ((v + t * 1.5) % 5.2) / 5.2; c = (lo * (1 - l[:, None]) + (hi + t[:, None] * 60) * l[:, None]) * (.66 + .34 * lay_[:, None]); c *= (1 - .35 * np.clip(1 - v / 1.4, 0, 1))[:, None]; rd = a[:, 1] > .955; c[rd] = c[rd] * .62
        if burn: e = np.clip(burn * 1.5 - .25 + t * .9 - .35 * (1 - a[:, 1]), 0, 1)[:, None]; g = np.exp(-((e - .5) / .16) ** 2); c = c * (1 - e) + np.array(bgr("#1a1018"), np.float32) * e; c = c * (1 - .85 * g) + np.array(bgr("#ff8a2a"), np.float32) * .85 * g
        return np.clip(c, 0, 255)
    return Solid(np.array(V), np.array(T), np.array(A, float), paint)
def posts(P, h, mood="day", r=.75, seed=0, yaw=0., k=1.):
    """Carved veranda posts: figures one above another, coloured red, white and black. P: (x, z)."""
    V, T, A = [], [], []; F = rot(Y, yaw); n = 12; th = np.linspace(0, 2 * math.pi, n, endpoint=False); prof = [(1.5, 0), (1.5, .05), (1.0, .06), (1.0, .10), (1.45, .13), (1.6, .22), (1.15, .30), (1.25, .36), (1.0, .42), (.72, .47), (1.5, .49), (1.5, .53), (.85, .54), (1.35, .60), (1.45, .68), (1.0, .74), (1.2, .80), (.75, .86), (1.55, .90), (1.7, 1.)]
    for i, (x, z) in enumerate(P):
        i0 = len(V)
        for j, (q, y) in enumerate(prof):
            for t_ in th: V.append((x + r * q * math.sin(t_), G_ + h * y, z + r * q * math.cos(t_))); A.append((t_, y, i))
        for j in range(len(prof) - 1):
            for q in range(n): a, b = i0 + j * n + q, i0 + j * n + (q + 1) % n; T += [(a, b, b + n), (a, b + n, a + n)]
    sun = nrm(np.array(SUNS[mood], float)); hi, lo = (np.array(bgr(q), np.float32) for q in LIT[mood]); dim = (hi / 255).mean() / .62
    def paint(a, p, nn):
        y = a[:, 1]; l = np.clip(nn @ sun + .35, .12, 1)[:, None]; f = np.cos(a[:, 0] - math.radians(yaw)); c = np.tile(np.array(bgr("#7a4630"), np.float32), (len(a), 1))
        for y0, y1, col in ((0, .055, "#2b1a1e"), (.13, .30, "#a03226"), (.30, .42, "#7a4630"), (.485, .535, "#efe2c8"), (.55, .74, "#7a4630"), (.60, .68, "#efe2c8"), (.89, 1.1, "#2b1a1e")): c[(y >= y0) & (y < y1)] = np.array(bgr(col), np.float32)
        for y0 in (.375, .79): e = (np.abs(np.abs(a[:, 0] - math.pi * 0) - 0) > 9); c[(np.abs(y - y0 - .012) < .012) & (f > .45) & (f < .93)] = np.array(bgr("#f6ead0"), np.float32); c[(np.abs(y - y0 + .024) < .007) & (f > .75)] = np.array(bgr("#2b1a1e"), np.float32)
        c[np.abs(((y * 34) % 1) - .5) > .46] *= .7; gr = {'ash': .72, 'night': .45, 'storm': .2}.get(mood, 0.); c = c * (1 - gr) + c.mean(1, keepdims=True) * gr; return np.clip(c * (lo / 255 * (1 - l) * 1.4 + l * (.35 + .75 * hi / 255 * 1.1)), 0, 255)
    return Solid(np.array(V), np.array(T), np.array(A, float), paint)
def hall(x, z, w=60., d=24., h=21., rise=24., yaw=0., mood="day", seed=0, porch=9., bays=None, burn=0., doors=1, over=6., gable=False):
    """One wing of the palace: polished clay walls with raised figures, a deep veranda on carved posts, a steep thatched roof."""
    F = rot(Y, yaw); at = np.array([x, G_, z]); m = Mud(mood, seed, 1.); X_, Z_ = w / 2, d / 2; m.block(F, at, -X_, X_, -Z_, Z_ - porch, 0, h, .2, 6, 0, (doors, 0, h, X_)); m.block(F, at, -X_ - 1, X_ + 1, -Z_, Z_ + 1.5, 0, 1.3, .3); q = [m.solid()]; bays = bays or max(3, int(w / 9.5)); P = [at + F @ V3(u, 0, Z_ - .6) for u in np.linspace(-X_ + 1.4, X_ - 1.4, bays + 1)]
    q.append(posts([(p[0], p[2]) for p in P], h * .93, mood, .85, seed, yaw)); burn < 2 and q.append(roof(x, z, w, d, h, rise, yaw, mood, over, seed, burn)); return q + (porchgable(x, z, w, d, h, rise, yaw, mood, seed) if gable and burn < 2 else [])
def porchgable(x, z, w, d, h, rise, yaw, mood, seed):
    """The king's tall entrance: a second steep roof that stands out over the middle of the long one."""
    F = rot(Y, yaw); p = np.array([x, 0, z]) + F @ V3(0, 0, d / 2 + 5); a = [np.array([x, 0, z]) + F @ V3(u, 0, d / 2 + 11) for u in (-9.5, -4.6, 4.6, 9.5)]; return [posts([(q[0], q[2]) for q in a], h * 1.12, mood, 1.15, seed + 3, yaw), roof(p[0], p[2], 21, 16, h * 1.22, rise * 1.02, yaw + 90, mood, 4.4, seed + 4)]
def bones(x, z, w, d, h, rise, yaw=0., seed=0, col="#1e161e"):
    """What fire leaves of a roof: black rafters, some fallen."""
    F = rot(Y, yaw); at = np.array([x, G_, z]); r = np.random.default_rng(seed); m = []; rx = w / 2 - d * .3; B = []
    for u in np.linspace(-w / 2, w / 2, 9):
        for sg in (-1, 1):
            k = r.uniform(.35, 1.) if r.random() < .7 else .15; p0 = V3(u, h, sg * d / 2); p1 = V3(np.clip(u, -rx, rx), h + rise, 0); B.append((p0, lerp(p0, p1, k)))
    B.append((V3(-rx * .62, h + rise, 0), V3(-rx * .10, h + rise, 0))); B += [(V3(-rx * .62, h, -sg * d / 2), V3(-rx * .62, h + rise, 0)) for sg in (-1, 1)] + [(V3(-rx * .10, h, -sg * d / 2), V3(-rx * .10, h + rise, 0)) for sg in (-1, 1)]; V, T, A = [], [], []
    for a, b in B:
        a, b = at + F @ a, at + F @ b; dr = nrm(b - a); s_ = nrm(np.cross(dr, V3(.3, .2, 1))); o = np.cross(dr, s_); i = len(V); [V.append(p + (s_ * q[0] + o * q[1]) * .55) for p in (a, b) for q in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; A += [(0, 0, 0)] * 8; T += [t for j in range(4) for t in ((i + j, i + (j + 1) % 4, i + 4 + (j + 1) % 4), (i + j, i + 4 + (j + 1) % 4, i + 4 + j))]
    c = np.array(bgr(col), np.float32); return Solid(np.array(V), np.array(T), np.array(A, float), lambda a, p, nn: c * (.7 + .5 * np.clip(nn[:, 1:2], 0, 1)))
def wall(m, P, h=22., th=5.0, step=4.2, up=1., horns=True):
    """A city wall along the points P (x, z): thick at the foot, thin at the top, with rounded teeth. up: how much of it has been built, 0..1. The outside is on the right hand of the direction of travel."""
    hh = max(.05, h * up)
    for (xa, za), (xb, zb) in zip(P, P[1:]):
        d = np.array([xb - xa, 0, zb - za]); L = np.linalg.norm(d); d = d / L; L = L / m.k; F = np.stack([d, Y, np.cross(d, Y)], 1); at = np.array([(xa + xb) / 2, G_, (za + zb) / 2]); T_ = th * .30 * up; m.block(F, at, -L / 2 - th * .25, L / 2 + th * .25, -th / 2, th / 2, 0, hh, T_)
        if up > .92 and horns:
            n = max(1, int(L / step))
            for i in range(n): c = -L / 2 + (i + .5) * L / n; m.block(F, at, c - step * .30, c + step * .30, th / 2 - T_ - 1.3, th / 2 - T_ - .1, hh - .1, hh + 2.6 * min(1, (up - .92) / .08), .34)
def made(mood, seed, *f, haze=0.):
    """One solid from several pieces: made("day", 1, (palace, 0, -90), (house, 40, -80, 18))."""
    m = Mud(mood, seed); [q[0](m, *[x for x in q[1:] if not isinstance(x, dict)], **{k: v for x in q[1:] if isinstance(x, dict) for k, v in x.items()}) for q in f]; return m.solid(haze)


# ---------------------------------------------------------------- the granite
ROCK = {"day": ("#c4aaa0", "#5c4a58"), "morn": ("#d8b4a0", "#5e4856"), "dusk": ("#a8685a", "#2e2040"), "night": ("#5c6e88", "#141c38"), "storm": ("#a86a50", "#241a2c"), "blaze": ("#b0563a", "#22141f"), "ash": ("#a8a4a4", "#4c4a56")}
def granite(x, z, w=60., h=50., mood="day", seed=1, squash=.7, flat=0., top=True):
    """A bare hill of grey granite, streaked by rain, with split boulders perched on it. flat: how level its top is."""
    r = np.random.default_rng(seed); n, m = 64, 14; V, A, T = [], [], []; ph = r.uniform(0, 6.28, 8); hi, lo = (np.array(bgr(q), np.float32) for q in ROCK[mood]); sun = nrm(np.array(SUNS[mood], float)); tx = dabs(394, 2600, 1024, 40, 190, .40); tx2 = dabs(395, 4200, 1024, 20, 90, .2)
    def grid(cx, cy, cz, rx, ry, rz, kind, ro=0.):
        i0 = len(V)
        for j in range(m + 1):
            f = j / m; a_ = f * math.pi / 2 if kind == 0 else -math.pi / 2 + f * math.pi
            for i in range(n):
                a = 2 * math.pi * i / n + ro; wob = 1 + (.09 * math.sin(3 * a + ph[0]) + .06 * math.sin(5 * a + ph[1] + 2 * f) + .03 * math.sin(11 * a + ph[2])) * (1 if kind == 0 else .8); c = math.cos(a_) ** (.62 if kind == 0 else .75) if math.cos(a_) > 1e-9 else 0.; s_ = math.sin(a_); y = s_ if not flat or kind else min(1, s_ / (1 - flat)) ** .9; V.append((cx + rx * c * wob * math.sin(a), cy + ry * y, cz + rz * c * wob * math.cos(a))); A.append((i / n, f, kind))
        for j in range(m):
            for i in range(n): a, b = i0 + j * n + i, i0 + j * n + (i + 1) % n; T.extend([(a, b, b + n), (a, b + n, a + n)])
    grid(x, G_, z, w, h, w * squash, 0)
    if top:
        for q, k, s_ in ((-.22, .17, 1), (.10, .22, 2), (.42, .11, 3)): R_ = w * k; yy = G_ + h * math.cos(math.asin(min(.95, abs(q)))) ** .8 + R_ * .52; grid(x + w * q, yy, z + w * .05, R_ * 1.1, R_ * .78, R_ * .9, 1, s_)
    def paint(a, p, nn):
        an = a[:, 0] * 2 * math.pi; t = lookup(tx, p[:, 0] * 11 + p[:, 2] * 8, p[:, 1] * 10) - .5; g = lookup(tx2, p[:, 0] * 40 + p[:, 2] * 37, p[:, 1] * 40) - .5; l = np.clip(nn @ sun * 1.0 + .26 + t * .5 + g * .2, 0, 1); l = np.round(l * 6) / 6 * .55 + l * .45; c = lo * (1 - l[:, None]) + hi * l[:, None]; st = np.clip(np.sin(an * 23 + 1.5 * np.sin(p[:, 1] * .05) + t * 3) - .55, 0, 1) * np.clip(1.2 - a[:, 1], 0, 1) * (a[:, 2] < .5); c = c * (1 - .55 * st)[:, None]; crk = (np.abs(((p[:, 0] * .045 + .5 * np.sin(p[:, 1] * .09) + t * .12) % 1) - .5) > .491); c[crk] *= .5; sp = (a[:, 2] > .5) & (np.abs(np.sin(an * .5 + 1.2) - .18 * (a[:, 1] - .5)) < .035); c[sp] *= .28; return np.clip(c, 0, 255)
    return Solid(np.array(V), np.array(T), np.array(A, float), paint)
def ledge(mood="storm", r=30., drop=26., seed=2, at=(0, 0)):
    """The bare rock at the top of the hill that people stand on: almost level, then falling away. Its surface is the ground."""
    n, m = 72, 22; rg = np.random.default_rng(seed); ph = rg.uniform(0, 6.28, 6); V, A, T = [], [], []; hi, lo = (np.array(bgr(q), np.float32) for q in ROCK[mood]); sun = nrm(np.array(SUNS[mood], float)); tx = dabs(394, 2600, 1024, 40, 190, .40); tx2 = dabs(395, 4200, 1024, 20, 90, .2)
    for j in range(m + 1):
        q = (j / m) ** 1.2 * 2.2
        for i in range(n): a = 2 * math.pi * i / n; R_ = r * q * (1 + .10 * math.sin(3 * a + ph[0]) + .06 * math.sin(7 * a + ph[1])); y = -drop * max(0, q - .92) ** 1.7 * 1.5; V.append((at[0] + R_ * math.sin(a), G_ + y - .02, at[1] + R_ * math.cos(a))); A.append((q, a, 0))
    for j in range(m):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; T += [(a, a + n, b + n), (a, b + n, b)]
    def paint(a, p, nn):
        t = lookup(tx, p[:, 0] * 16, p[:, 2] * 22 + p[:, 1] * 9) - .5; g = lookup(tx2, p[:, 0] * 50, p[:, 2] * 60 + p[:, 1] * 30) - .5; nn = np.where((nn[:, 1:2] < 0), -nn, nn); l = np.clip(nn @ sun * .9 + .30 + t * .55 + g * .3, 0, 1); l = np.round(l * 6) / 6 * .5 + l * .5; c = lo * (1 - l[:, None]) + hi * l[:, None]; crk = np.abs(((p[:, 0] * .07 + .35 * np.sin(p[:, 2] * .22 + 1) + t * .12) % 1) - .5) > .492; c[crk] *= .45; crk = np.abs(((p[:, 2] * .055 + .3 * np.sin(p[:, 0] * .16) + t * .10) % 1) - .5) > .493; c[crk] *= .5; return np.clip(c, 0, 255)
    return Solid(np.array(V), np.array(T), np.array(A, float), paint)
class Crest:
    """The top of the hill: the rock underfoot, and far below it the land and the palace."""
    def __init__(s, bg, deep, rocks): s.bg, s.deep, s.rocks = bg, deep, rocks
    def render(s, cam, focus=26., blur=1., t=0., turn=0.):
        c = copy.copy(cam); c.pos = cam.pos + np.array([0, s.deep, 0.]); im = s.bg.render(c, focus=focus * 5, blur=blur * .6, t=t, turn=turn); coc = lambda d: blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6 * .7; return np.clip(paint3d(im, cam, s.rocks, None, coc), 0, 1)

# ---------------------------------------------------------------- places
MOODS = {"day": (DAY, dict(sun_az=(.55, .60), mist=.8)), "morn": (MORN, dict(sun_az=(-.30, .16), mist=.9)), "dusk": (DUSK, dict(sun_az=(.12, .055), mist=.7)), "night": (NIGHT, dict(stars=True, moon=(.22, .40), mist=.6)), "storm": (STORM, dict(mist=.8)), "blaze": (BLAZE, dict(mist=.7)), "ash": (ASHY, dict(mist=1.))}
WILD = (("tree", 34, 16, 30), ("acacia", 7, 18, 30), ("baobab", 2, 36, 52))
def place(name, mood="day", solids=(), plants=(), **k):
    """Land with buildings on it. solids: functions that make them (built once)."""
    pal, d = MOODS[mood]; pal = dict(pal, **k.pop('tint', {})); q = dict(dict(seed=31, hill=.6, bushes=260, keep=lambda x, z: abs(x) > 40 or z < -60, plants=plants, wild=WILD, near=200., far=540.), **d); q.update(k); return once((name, mood), lambda: Land(pal, **dict(q, huts=[o for f in solids for o in (lambda v: v if isinstance(v, list) else [v])(f())])))
def savanna(mood="day", name="", plants=(("tree", -44, -88, 30, 1), ("acacia", 46, -130, 36, 2), ("tree", 24, -92, 20, 3), ("baobab", -86, -170, 52, 4)), solids=(), **k): return place("savanna" + name, mood, solids, plants, **dict(dict(seed=47, hill=.7, bushes=430, keep=lambda x, z: math.hypot(x, z) > 9), **k))
def palace(mood="day", x=0., z=-110., burn=0., gable=True): return [lambda: hall(x, z, 96, 30, 23, 27, 0, mood, 1, gable=gable, burn=burn, doors=3), lambda: hall(x - 66, z + 40, 54, 22, 19, 21, 90, mood, 2, burn=burn), lambda: hall(x + 66, z + 40, 54, 22, 19, 21, -90, mood, 3, burn=burn)]
def yard(mood="day", name="", burn=0., z=-104., hills=True, **k):
    """The great court of the palace, with the granite hill behind it."""
    return place("yard" + name, mood, palace(mood, 0, z, burn) + ([lambda: granite(-150, -420, 170, 150, mood, 4), lambda: granite(170, -520, 150, 110, mood, 7)] if hills else []), k.pop("plants", (("tree", -34, -150, 50, 2), ("tree", 46, -160, 58, 4), ("tree", 108, -150, 50, 6))), **dict(dict(hill=.4), **k))
def court(cx, cz, k, mood, seed, burn=0.):
    """A hollow square of four wings round a yard, seen from above."""
    q = 34 * k; return hall(cx, cz - q, 2 * q + 14 * k, 17 * k, 15 * k, 17 * k, 0, mood, seed, porch=5 * k, burn=burn, over=4 * k) + hall(cx, cz + q, 2 * q + 14 * k, 17 * k, 15 * k, 17 * k, 180, mood, seed + 1, porch=5 * k, burn=burn, over=4 * k) + hall(cx - q, cz, 2 * q - 6 * k, 17 * k, 14 * k, 16 * k, 90, mood, seed + 2, porch=5 * k, burn=burn, over=4 * k) + hall(cx + q, cz, 2 * q - 6 * k, 17 * k, 14 * k, 16 * k, -90, mood, seed + 3, porch=5 * k, burn=burn, over=4 * k)
def townhouses(P, mood): return [o for x, z, w, d, yaw, sd in P for o in hall(x, z, w, d, 11, 13, yaw, mood, sd, porch=4, bays=3, over=3.4)]
def quarter(cx, cz, r, n, mood, seed, keep=None, gap=34.):
    g = np.random.default_rng(seed); P = []; k = 0
    while len(P) < n and k < 5000:
        k += 1; a, q = g.uniform(0, 6.283), r * math.sqrt(g.random()); x, z = cx + q * math.sin(a), cz + q * math.cos(a)
        if all(math.hypot(x - p[0], z - p[1]) > gap for p in P) and (keep is None or keep(x, z)): P.append((x, z, g.uniform(20, 30), g.uniform(11, 15), g.choice([0, 0, 90, -90, 180]) + g.uniform(-8, 8), int(g.integers(0, 99))))
    return townhouses(P, mood)
PAL_AT = (0., -300.)
def oyo(mood="day", burn=0., name=""):
    """The town from above: the palace, four wings round each yard, houses under thatch, the wall, and granite hills."""
    x, z = PAL_AT; pal = MOODS[mood][0]; far = dict(far="#b7ae66", mid="#a39a54") if mood == "day" else {}; return place("oyo" + name, mood, [lambda: court(x, z, 1.25, mood, 10, burn), lambda: court(x - 92, z - 44, .8, mood, 20, burn * .6), lambda: court(x + 90, z - 50, .8, mood, 30), lambda: quarter(x, z - 60, 300, 34, mood, 5, keep=lambda a, b: math.hypot(a - x, b - z + 10) > 150 and b > z - 330 and b < z + 150), lambda: granite(-260, -760, 200, 150, mood, 4), lambda: granite(250, -800, 230, 120, mood, 7), lambda: made(mood, 6, (wall, [(q, -640 + 40 * math.sin(q * .006)) for q in range(420, -481, -60)], 20.), )], tuple((("tree", "tree", "acacia")[i % 3], a, b, h, i) for i, (a, b, h) in enumerate(((-52, -190, 34), (60, -204, 30), (-160, -250, 36), (165, -240, 34), (20, -420, 36), (-120, -430, 34), (130, -440, 36), (-210, -380, 40), (215, -390, 38), (0, -520, 40), (-60, -180, 26), (110, -170, 30)))), **dict(dict(hill=.7, mist=.35, bushes=300, near=330., far=900., wild=(("tree", 60, 22, 40),), keep=lambda a, b: False, tint=far)))
def crest(mood="storm", burn=0., deep=130., r=13., seed=2, rocks=(), name="", at=(0, 0)): return once(("crest" + name, mood, burn), lambda: Crest(oyo(mood, burn, f"b{burn}"), deep, [ledge(mood, r, 26., seed, at)] + [f() for f in rocks]))
def gateway(mood="ash", name="", z=-60., **k):
    """The town wall with its gate, a clay gatehouse under thatch."""
    return place("gate" + name, mood, [lambda: made(mood, 5, (wall, [(-420, z - 50), (-190, z - 14), (-90, z - 3), (-17, z)], 21., 5., 4.2, 1., False), (wall, [(17, z), (90, z - 3), (190, z - 14), (420, z - 50)], 21., 5., 4.2, 1., False), (slab, -13.5, z, 9, 13, 24, 0, 0, 6, (0, 0, 24, 4.5)), (slab, 13.5, z, 9, 13, 24, 0, 0, 6, (0, 0, 24, 4.5))), lambda: roof(0, z, 37, 15, 24, 17, 0, mood, 4.5, 9), lambda: posts([(-9, z + 7.2), (9, z + 7.2)], 22, mood, 1.0, 8), lambda: quarter(0, z - 110, 120, 9, mood, 9, keep=lambda a, b: b < z - 40 and abs(a) > 22)], k.pop("plants", (("tree", -72, z + 14, 36, 1), ("tree", 80, z + 18, 40, 2), ("tree", 34, z - 60, 40, 3))), **dict(dict(keep=lambda a, q: abs(a) > 14 and q > z + 8), **k))
def ruin(mood="ash", name="", z=-84., **k):
    """The court after the fire."""
    return place("ruin" + name, mood, [lambda: hall(0, z, 96, 30, 23, 27, 0, mood, 1, burn=2, doors=3), lambda: bones(0, z, 96, 30, 23, 27, 0, 3), lambda: hall(-66, z + 40, 54, 22, 19, 21, 90, mood, 2, burn=2), lambda: bones(-66, z + 40, 54, 22, 19, 21, 90, 4), lambda: hall(66, z + 40, 54, 22, 19, 21, -90, mood, 3, burn=2), lambda: bones(66, z + 40, 54, 22, 19, 21, -90, 5), lambda: granite(-150, -420, 170, 150, mood, 4)], k.pop("plants", (("bare", -34, -140, 50, 2), ("bare", 46, -150, 58, 4))), **dict(dict(hill=.4, bushes=60), **k))
# ---------------------------------------------------------------- mist
def drifting(im, cam, t, col, amt=.6, y0=0., h=5., z=(-60, 10), seed=3, n=26, speed=2.5):
    """Banks of low mist sliding past."""
    m = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); zz = z[0] + (z[1] - z[0]) * u[0]; x = ((u[1] * 160 + t * speed * (1 + u[2])) % 160) - 80; q = cam.proj(np.array([[x, GROUND + y0 + h * .5 * u[3], zz]]))[0]
        if q[2] < 5: continue
        k = cam.f / q[2] / 4; cv2.ellipse(m, ((float(q[0] / 4), float(q[1] / 4)), (float(k * 30 * (.6 + u[4])), float(k * h * .8)), 0.), float(.34), -1, cv2.LINE_AA)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 14), 0, 1); m = cv2.resize(m, (W, H))[..., None] * amt; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
def street(mood="day", name="", **k):
    """A lane between houses."""
    return place("street" + name, mood, [lambda: hall(-33, -46, 44, 17, 13, 15, 82, mood, 7, porch=5, bays=4, over=4), lambda: hall(35, -52, 46, 17, 13, 15, -84, mood, 8, porch=5, bays=4, over=4), lambda: hall(-6, -118, 48, 18, 14, 17, 4, mood, 9, porch=5, bays=4, over=4), lambda: quarter(0, -230, 120, 9, mood, 14)], k.pop("plants", (("tree", 24, -96, 40, 3), ("tree", -52, -100, 36, 5))), **k)
def slope(mood="dusk", name="", **k):
    """The bare side of the hill: rock all the way up."""
    return place("slope" + name, mood, [lambda: granite(20, -170, 260, 190, mood, 12, .5, 0., False), lambda: granite(-52, -58, 15, 12, mood, 3, .8, 0., False), lambda: granite(46, -44, 11, 9, mood, 5, .8, 0., False), lambda: granite(8, -74, 20, 15, mood, 8, .7, 0., False)], k.pop("plants", (("bare", 34, -66, 22, 2), ("tree", -26, -80, 18, 4))), **dict(dict(bushes=200, keep=lambda x, z: abs(z + 3) > 8), **k))

# ---------------------------------------------------------------- today: a street in Nigeria, a square in Brazil
def front(x, z, w, h, col, yaw=0., style="ng", mood="day", seed=0, trim="#f6ecd8", roofc="#a8553c", d=14.):
    """A painted house front. ng: plaster, louvred windows, a rusty sheet roof. br: tall colonial fronts with arched doors and white trim."""
    F = rot(Y, yaw); at = np.array([x, G_, z]); V, T, A, N_ = [], [], [], []; X_ = w / 2; ov, rh = (3.2, 7.) if style == "ng" else (1.3, 3.4)
    def quad(P, uv, n, k): i = len(V); V.extend([at + F @ np.array(p, float) for p in P]); A.extend([(u, v, len(N_)) for u, v in uv]); N_.append((nrm(F @ np.array(n, float)), k)); T.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])
    quad([(-X_, 0, 0), (X_, 0, 0), (X_, h, 0), (-X_, h, 0)], [(-X_, 0), (X_, 0), (X_, h), (-X_, h)], (0, 0, 1), 0); quad([(X_, 0, 0), (X_, 0, -d), (X_, h, -d), (X_, h, 0)], [(0, 0), (d, 0), (d, h), (0, h)], (1, 0, 0), 1); quad([(-X_, 0, -d), (-X_, 0, 0), (-X_, h, 0), (-X_, h, -d)], [(0, 0), (d, 0), (d, h), (0, h)], (-1, 0, 0), 1); quad([(-X_ - 1, h - .6, ov), (X_ + 1, h - .6, ov), (X_ + 1, h + rh, -d * .6), (-X_ - 1, h + rh, -d * .6)], [(-X_, 0), (X_, 0), (X_, 9), (-X_, 9)], (0, .8, .6), 2)
    hi, lo = (np.array(bgr(q), np.float32) / 255 for q in {"day": ("#fff4e0", "#6a5a78"), "dusk": ("#ffb988", "#4a3560")}[mood]); sun = nrm(np.array(SUNS[mood], float)); wc, tc, rc = (np.array(bgr(q), np.float32) for q in (col, trim, roofc)); tx = dabs(391, 4200, 1024, 20, 90, .30); L_ = np.array([np.clip(np.dot(n, sun) * .85 + .38, 0, 1) for n, _ in N_]); K = np.array([k for _, k in N_]); r = np.random.default_rng(seed); nb = max(2, int(w / (8.5 if style == "ng" else 6.6))); dr = int(r.integers(0, nb))
    def paint(a, p, nn):
        k = np.clip(np.round(a[:, 2]).astype(int), 0, 3); u, v, q = a[:, 0], a[:, 1], K[k]; t = lookup(tx, (p[:, 0] + p[:, 2]) * 14 + seed * 90, p[:, 1] * 17) - .5; c = np.tile(wc, (len(a), 1)); f = q == 0; b = w / nb; i = np.clip(np.floor((u + X_) / b), 0, nb - 1); du = np.abs(u + X_ - (i + .5) * b); ww = b * .27; al = 1 + t * .12
        if style == "ng":
            low, high = h * .34, h * .72; win = f & (i != dr) & (du < ww) & (v > low) & (v < high); fr_ = f & (i != dr) & (du < ww + .5) & (v > low - .5) & (v < high + .5); door = f & (i == dr) & (du < ww * .85) & (v < h * .72); c[fr_] = tc; c[win] = np.where((np.abs(((v[win] / 1.1) % 1) - .5) > .3)[:, None], np.array(bgr("#33405a"), np.float32), np.array(bgr("#8fb2c4"), np.float32)); c[f & (i == dr) & (du < ww * .85 + .5) & (v < h * .72 + .5)] = tc; c[door] = np.array(bgr("#6b2f2a"), np.float32); c[f & (v < h * .13)] *= .62
        else:
            for y0, y1, arch in ((0, h * .36, True), (h * .52, h * .80, True)):
                e = y1 - .9 * (du / ww) ** 2 * ww; fr_ = f & (du < ww + .55) & (v > y0 - .5) & (v < e + .6); c[fr_] = tc; op = f & (du < ww) & (v > y0) & (v < e); c[op] = np.where((np.abs(((u[op] * 1.4) % 1) - .5) > .42)[:, None], np.array(bgr("#24304a"), np.float32), np.array(bgr(("#3f6a6e", "#5a4a7a", "#8a4436")[seed % 3]), np.float32))
            c[f & ((np.abs(v - h * .44) < .35) | (v > h * .93) | (np.abs(np.abs(u) - X_) < .6))] = tc
        m = q == 2; c[m] = rc; al = np.where(m, al * (.80 + .28 * (np.abs(((u / (1.1 if style == "ng" else .9)) % 1) - .5) > .22)), al); al = np.where(f & (v > h - ov * .9), al * .62, al); l = np.clip(L_[k] + t * .10, 0, 1)[:, None]; return np.clip(c * al[:, None] * (lo * (1 - l) + hi * l), 0, 255)
    return Solid(np.array(V), np.array(T), np.array(A, float), paint)
def lagos(mood="day", name="", **k):
    """A compound in Yorubaland today."""
    return place("now" + name, mood, [lambda: front(-34, -44, 44, 17, "#d8a86a", 62, "ng", mood, 1), lambda: front(38, -50, 46, 18, "#7fb0a4", -62, "ng", mood, 2, roofc="#8a5a4a"), lambda: front(2, -92, 62, 19, "#e6cfa0", 0, "ng", mood, 3, roofc="#b0603c"), lambda: front(-74, -120, 40, 26, "#c98a78", 20, "ng", mood, 4), lambda: front(76, -124, 40, 24, "#b9c08a", -20, "ng", mood, 5)], k.pop("plants", (("tree", -20, -74, 44, 2), ("tree", 24, -104, 56, 4), ("tree", 60, -70, 40, 6))), **dict(dict(bushes=40, hill=.35), **k))
def bahia(mood="day", name="", **k):
    """An old square in Salvador: tall painted houses, white trim."""
    C = ("#e7b24a", "#d86a5a", "#6fb0c0", "#e9d9b8", "#7fae7a", "#c98ab0", "#e08a4a"); return place("bahia" + name, mood, [(lambda i=i: front(-66 + 19 * i, -78 - 5 * (i % 2) - .010 * (i - 3.5) ** 2, 18.6, (31, 36, 29, 34, 38, 30, 35, 32)[i], C[i % 7], 0, "br", mood, i)) for i in range(8)] + [lambda: front(-46, -40, 40, 33, "#7fae7a", 78, "br", mood, 9), lambda: front(48, -44, 40, 34, "#e7b24a", -78, "br", mood, 10)], k.pop("plants", (("tree", -30, -58, 22, 3),)), **dict(dict(bushes=0, wild=(), hill=.3, tint=dict(far="#c9b9a4", mid="#b8a593", near="#9a8780", shade="#5a4c5c")), **k))
