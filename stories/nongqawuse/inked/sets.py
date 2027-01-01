"""Where it happens: the green coast of the land of the Xhosa, its dome houses, its cattle folds and gardens, a misty river mouth, the sea, and the same hills afterwards."""
import copy, functools
from inkedkit import *
from inkedkit.bg import noise, lookup, raster_solids, dabs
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


DAY = dict(sky=[(-.02, "#f3efd4"), (.07, "#d9e6d6"), (.20, "#a3cbd0"), (.48, "#6aa3bd"), (1.0, "#3a7196")], ridge="#6f9480", ridge2="#93b096", far="#b9bd72", mid="#8c9c50", near="#5c7440", shade="#2d4646", bush="#3f6a3c", bushl="#a9b85a", tree="#335c38", sun="#fff6d8", h1="#93b39a", h2="#6f9a72", h3="#55825a", mist="#e6ecd6", wat="#5f97a6")
GOLD = dict(sky=[(-.02, "#ffe2a0"), (.06, "#fdc878"), (.18, "#eea873"), (.42, "#a99fa8"), (1.0, "#4f7f9c")], ridge="#8a8a62", ridge2="#b39c6c", far="#cdb25a", mid="#94953f", near="#5c6a34", shade="#2f3a3c", bush="#4a6432", bushl="#ccb650", tree="#3c5434", sun="#fff0c0", h1="#c3a870", h2="#94945a", h3="#6c7c48", mist="#ffdf9e", wat="#c9a26c")
SICK = dict(sky=[(-.02, "#d8d6b6"), (.08, "#c2c5a8"), (.22, "#98a69a"), (.50, "#6d8088"), (1.0, "#475766")], ridge="#74806c", ridge2="#949a80", far="#a8a068", mid="#7f8050", near="#565e40", shade="#2c3638", bush="#4a5638", bushl="#949256", tree="#3a4636", sun="#f2ecca", h1="#8f9a80", h2="#747f62", h3="#59674e", mist="#cfd0b0", wat="#6f8688")
MISTY = dict(sky=[(-.02, "#dbe8ee"), (.08, "#bdd3e0"), (.22, "#8fb0c8"), (.50, "#56799c"), (1.0, "#27426a")], ridge="#6b8aa0", ridge2="#8fabbd", far="#7f9c8e", mid="#5a7a74", near="#38565a", shade="#16283c", bush="#2c4a50", bushl="#7c9c8c", tree="#27434e", sun="#ffffff", h1="#87a6b8", h2="#678a9c", h3="#4b6e80", mist="#d6e6ee", wat="#7fa3b8")
DUSK = dict(sky=[(-.02, "#f0a070"), (.07, "#cf7268"), (.20, "#8c5878"), (.46, "#4a4278"), (1.0, "#1d2450")], ridge="#4f4a68", ridge2="#74587a", far="#7c7458", mid="#585c50", near="#343f48", shade="#141c36", bush="#2a3a40", bushl="#7c7a54", tree="#202e3a", sun="#ffd9a0", h1="#75567a", h2="#4f4a6c", h3="#353c58", mist="#d8806c", wat="#8c5a74")
PRE = dict(sky=[(-.02, "#e08a68"), (.05, "#a9607c"), (.15, "#5c4a86"), (.40, "#2a3068"), (1.0, "#0c1436")], ridge="#2c3058", ridge2="#473c68", far="#3c4864", mid="#2a3654", near="#182440", shade="#0a1024", bush="#18283c", bushl="#4a5878", tree="#121d34", sun="#ffb48c", h1="#46406e", h2="#2c3258", h3="#1c2444", mist="#a05c78", wat="#5a4674")
RED = dict(sky=[(-.02, "#c8503c"), (.05, "#a0343a"), (.15, "#74233e"), (.40, "#43183c"), (1.0, "#180e2a")], ridge="#4a1a38", ridge2="#6c2238", far="#7c3a38", mid="#542838", near="#2c1a30", shade="#100a1c", bush="#241428", bushl="#8a3c3a", tree="#1a1024", sun="#ff3a24", h1="#6e2440", h2="#481c3a", h3="#2c1630", mist="#d84038", wat="#c03a3a")
PALE = dict(sky=[(-.02, "#f4ecd8"), (.08, "#e6e2d4"), (.22, "#c4cdd0"), (.50, "#9aacb8"), (1.0, "#6c8294")], ridge="#94a09c", ridge2="#b0b8b0", far="#c0bca0", mid="#9c9c84", near="#727868", shade="#444c50", bush="#66705c", bushl="#b4b494", tree="#4c564e", sun="#fffbee", h1="#b0bab6", h2="#94a09a", h3="#788680", mist="#eae8dc", wat="#a4b2b6")
ASHY = dict(sky=[(-.02, "#cdc9c4"), (.08, "#b8b6b6"), (.22, "#94979e"), (.50, "#6b727e"), (1.0, "#444c5c")], ridge="#767a7e", ridge2="#90928f", far="#969184", mid="#767468", near="#54564f", shade="#2f343a", bush="#4c4e46", bushl="#908c78", tree="#3a3e3e", sun="#e8e4dc", h1="#94989a", h2="#777c7e", h3="#5f6669", mist="#c0bebc", wat="#7e858c")
COLD = dict(DAY, sky=[(-.02, "#f2efe0"), (.07, "#dfe6e2"), (.20, "#b4ccd8"), (.48, "#7ea4c0"), (1.0, "#4a7298")], far="#aebc80", mid="#83a05e", near="#58784a", h1="#a3bcae", h2="#7ca088", h3="#5e866c")
for P_, a_, b_ in ((DAY, "#4a4438", "#a89a70"), (GOLD, "#4c4030", "#c09a60"), (SICK, "#443e36", "#908868"), (MISTY, "#243644", "#7c98a4"), (DUSK, "#1f2236", "#6c5a68"), (PRE, "#0e1428", "#46466a"), (RED, "#140a18", "#6a2a34"), (PALE, "#5c5c58", "#b0ac9c"), (ASHY, "#3c3c40", "#84847e"), (COLD, "#4a4640", "#a8a07c")): P_.update(bark=a_, barkl=b_)
SUNS = dict(day=(.55, .70, .45), gold=(-.62, .38, .50), sick=(.3, .8, .4), misty=(.1, .9, .3), dusk=(-.5, .4, .3), pre=(0, .5, -.6), red=(0, .35, -.9), pale=(-.4, .8, .3), ash=(.2, .9, .3), cold=(.5, .75, .45))
MOODS = {"day": (DAY, dict(sun_az=(.55, .60), mist=.8)), "gold": (GOLD, dict(sun_az=(-.62, .13), mist=.9)), "sick": (SICK, dict(mist=1.)), "misty": (MISTY, dict(mist=1.1)), "dusk": (DUSK, dict(mist=.7)), "pre": (PRE, dict(stars=True, mist=.8)), "red": (RED, dict(mist=.8)), "pale": (PALE, dict(sun_az=(0., .16), mist=1.)), "ash": (ASHY, dict(mist=1.1)), "cold": (COLD, dict(sun_az=(.55, .60), mist=.8))}
WILD = (("tree", 26, 9, 18),)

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

def place(name, mood="day", solids=(), plants=(), **k):
    """Land with things built on it. solids: functions that make them (built once)."""
    pal, d = MOODS[mood]; pal = dict(pal, **k.pop('tint', {})); q = dict(dict(seed=31, hill=.8, bushes=200, keep=lambda x, z: math.hypot(x, z) > 24, plants=plants, wild=WILD, near=150., far=520.), **d); q.update(k); return once((name, mood), lambda: Land(pal, **dict(q, huts=[o for f in solids for o in (lambda v: v if isinstance(v, list) else [v])(f())])))
def tone(mood, a, b=None): """A colour of this mood's own land, as numbers."""; p = MOODS[mood][0]; return np.array(bgr(p.get(a, a)), np.float32)

# ---------------------------------------------------------------- the hills
class Hill:
    """One rounded green hill, or several run together. bumps: (x, z, height, radius x, radius z). h(x, z) is how high the land stands above the plain."""
    def __init__(s, bumps, mood="day", seed=1, paths=(), n=90, fields=()):
        s.b, s.mood = bumps, mood; x0, x1 = min(b[0] - b[3] * 1.05 for b in bumps), max(b[0] + b[3] * 1.05 for b in bumps); z0, z1 = min(b[1] - b[4] * 1.05 for b in bumps), max(b[1] + b[4] * 1.05 for b in bumps)
        gx, gz = np.meshgrid(np.linspace(x0, x1, n), np.linspace(z0, z1, n)); y = s.h(gx, gz); V = np.stack([gx, G_ + y - .3, gz], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); a_, b_, c_, d_ = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); T = np.r_[np.c_[a_, d_, c_], np.c_[a_, c_, b_]]; T = T[(y.reshape(-1)[T] > .02).any(1)]
        t1, t2 = dabs(seed + 211, 4200, 1024, 20, 90, .2), dabs(seed + 212, 2600, 1024, 40, 190, .3); hi, mi, lo = tone(mood, "far"), tone(mood, "mid"), tone(mood, "near") * .8 + tone(mood, "shade") * .2; sun = nrm(np.array(SUNS[mood], float)); top = max(b[2] for b in bumps); s.fields = fields
        def paint(a, p, nn):
            nn = np.where(nn[:, 1:2] < 0, -nn, nn); g = lookup(t1, p[:, 0] * 9 + 40, p[:, 2] * 9 - p[:, 1] * 22) - .5; q = lookup(t2, p[:, 0] * 3.2, p[:, 2] * 4 - p[:, 1] * 13) - .5; l = np.clip((nn @ sun) * 1.5 - .35 + g * .30 + q * .55 + .30 * (p[:, 1] - G_) / top, 0, 1)[:, None]; c = np.where(l > .5, mi + (hi - mi) * (l * 2 - 1), lo + (mi - lo) * l * 2); c = c + (g * 16)[:, None]
            for x, z, w, d, an, col in fields: u, v = p[:, 0] - x, p[:, 2] - z; ca, sa = math.cos(an), math.sin(an); u, v = u * ca + v * sa, -u * sa + v * ca; m = (np.abs(u) < w) & (np.abs(v) < d); f = np.array(bgr(col), np.float32); c[m] = c[m] * .25 + f * (.75 * (.72 + .28 * (np.sin(v[m] * 1.6) > 0)))[:, None]
            for P in paths: d = np.min([np.hypot(p[:, 0] - x, (p[:, 2] - z)) for x, z in catmull(np.asarray(P, float), 14)], 0) + g * 2; m = np.clip(1.6 - d / 1.3, 0, 1)[:, None] * .75; c = c * (1 - m) + (hi * .5 + np.array(bgr("#cfa877"), np.float32) * .5) * m
            return np.clip(c, 0, 255)
        s.solid = Solid(V, T, np.zeros((len(V), 1)), paint); s.solid.c = np.array([np.mean([b[0] for b in bumps]), G_, z0 + .3 * (z1 - z0)])
    def h(s, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); o = np.zeros(np.broadcast(x, z).shape)
        for bx, bz, hh, rx, rz in s.b: d2 = np.clip(1 - ((x - bx) / rx) ** 2 - ((z - bz) / rz) ** 2, 0, 1); o = np.maximum(o, hh * d2 ** 1.25 * (1 + .05 * np.sin(x * .06 + bz) * d2))
        return o
    def at(s, x, z): return V3(x, G_ + float(s.h(x, z)), z)

# ---------------------------------------------------------------- what people built
def dome(x, z, k=1., y=0., seed=0, mood="day", door=0., cold=0.):
    """A round house: a whole dome of grass thatch, tied down in rings, with a low doorway."""
    r, h = 11. * k, 11.8 * k; n, m = 40, 12; th = np.linspace(0, 2 * np.pi, n, endpoint=False); g = np.random.default_rng(seed); j_ = g.uniform(-1, 1, n); V, A, T = [], [], []; sun = nrm(np.array(SUNS[mood], float)); tx = dabs(seed % 5 + 31, 4200, 1024, 20, 90, .16); mi = tone(mood, "mist"); far = np.clip((-z - 60) / 700, 0, .6)
    hi, lo = np.array(bgr("#d8b468"), np.float32), np.array(bgr("#6a5040"), np.float32); hi, lo = (c * (1 - cold) + np.array(bgr(q), np.float32) * cold for c, q in ((hi, "#a09c94"), (lo, "#4c4a50"))); lum = {"day": 1., "gold": 1.04, "sick": .84, "misty": .62, "dusk": .58, "pre": .32, "red": .45, "pale": .98, "ash": .80, "cold": 1.}[mood]; tint = {"misty": (1.12, 1., .82), "dusk": (1.2, .9, 1.), "pre": (1.5, 1., .9), "red": (.8, .7, 1.25), "gold": (.86, .98, 1.06)}.get(mood, (1, 1, 1))
    for j in range(m + 1):
        f = j / m; rr, yy = r * math.cos(f * math.pi / 2) ** .80, h * math.sin(f * math.pi / 2) ** .92
        for i, t in enumerate(th): V.append((x + rr * math.sin(t), G_ + y + yy + (.35 * j_[i] * k if j == 0 else 0), z + rr * math.cos(t))); A.append((f, i / n))
    for j in range(m):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; T += [(a, b, b + n), (a, b + n, a + n)]
    def paint(a, p, nn):
        an = np.arctan2(p[:, 0] - x, p[:, 2] - z); t = lookup(tx, p[:, 1] * 20 / k, an * 420) - .5; t2 = lookup(tx, p[:, 1] * 44 / k, an * 1000) - .5; l = np.clip(nn @ sun * 1.25 + .30 + t * .45 + t2 * .3, 0, 1); lay = ((a[:, 0] * 7 + t * .25) % 1); c = lo + (hi - lo) * l[:, None]; c = c * (.70 + .30 * lay[:, None]); c[np.abs(((a[:, 0] * 3.5) % 1) - .5) < .035] *= .55
        q = (an - door + np.pi) % (2 * np.pi) - np.pi; yy = (p[:, 1] - G_ - y) / k; dw = np.abs(q) * r / k; arch = (dw < 2.3) & (yy < 4.9 - .28 * dw ** 2); rim = (dw < 3.0) & (yy < 5.9 - .26 * dw ** 2) & ~arch; c[rim] = c[rim] * .4 + np.array(bgr("#8a5c40"), np.float32) * .6; c[arch] = np.array(bgr("#1a1218"), np.float32); c = c * lum * np.array(tint, np.float32); return np.clip(c * (1 - far) + mi * far, 0, 255)
    return Solid(np.array(V), np.array(T), np.array(A), paint)
def fold(x, z, r=22., h=5.2, y=None, seed=0, mood="day", gap=.24, face=0.):
    """A cattle fold: a ring of thorn brush with one way in. y: a function that says how high the land is."""
    n, g = 150, np.random.default_rng(seed); tx = dabs(77, 5200, 1024, 14, 70, .12); V, A, T = [], [], []; y = y or (lambda a, b: 0.); lo, hi = tone(mood, "shade") * .6, tone(mood, "bushl") * .45 + np.array(bgr("#8d7152"), np.float32) * .45 * {"ash": .8, "pre": .4, "dusk": .6, "red": .5}.get(mood, 1.); an = face + gap / 2 + np.linspace(0, 2 * math.pi - gap, n); jag = g.uniform(.55, 1.25, n)
    for i, a in enumerate(an):
        for d, u in ((1.9, 0.), (1.2, .55), (.2, 1. * jag[i]), (-.9, .55), (-1.7, 0.)): xx, zz = x + (r + d) * math.sin(a), z + (r + d) * math.cos(a); V.append((xx, G_ + float(y(xx, zz)) + h * u, zz)); A.append((a * r, u + (d < 0) * 2))
    for i in range(n - 1):
        for j in range(4): a = i * 5 + j; T += [(a, a + 5, a + 6), (a, a + 6, a + 1)]
    def paint(a, p, nn): t = lookup(tx, a[:, 0] * 42, a[:, 1] * 190 + a[:, 0] * 21); t2 = lookup(tx, a[:, 0] * 90 + 300, a[:, 1] * 160 - a[:, 0] * 50); l = np.clip((t - .42) * 1.7, 0, 1) * .6 + np.clip((t2 - .55) * 2.4, 0, 1) * .6 + .10; return np.clip(lo + (hi - lo) * np.clip(l, 0, 1)[:, None], 0, 255)
    return Solid(np.array(V), np.array(T), np.array(A), paint)
def village(P, mood="day", hill=None, cold=0.): """Dome houses. P: (x, z, size, seed, which way the door looks)."""; return [dome(x, z, k, float(hill.h(x, z)) if hill else 0., sd, mood, d, cold) for x, z, k, sd, d in P]

# ---------------------------------------------------------------- after: straight lines
def farm(x, z, y=0., k=1., yaw=0., mood="cold", seed=0):
    """A settler's farmhouse: whitewashed walls, a dark door, two windows, a hipped thatch roof and a chimney."""
    V, A, T = [], [], []; R_ = rot(Y, yaw); w, d, h, rr = 17. * k, 8. * k, 9. * k, 8. * k; sun = nrm(np.array(SUNS[mood], float)); tx = dabs(41, 4200, 1024, 20, 90, .16)
    def quad(P, kind, uv=((0, 0), (1, 0), (1, 1), (0, 1))): i = len(V); V.extend([V3(x, G_ + y, z) + R_ @ V3(*p) for p in P]); A.extend([(kind, *q) for q in uv]); T.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])
    quad([(-w, 0, d), (w, 0, d), (w, h, d), (-w, h, d)], 1); quad([(w, 0, d), (w, 0, -d), (w, h, -d), (w, h, d)], 2); quad([(-w, 0, -d), (-w, 0, d), (-w, h, d), (-w, h, -d)], 2); e = 1.6 * k; q = w * .52
    quad([(-w - e, h - .8 * k, d + e), (w + e, h - .8 * k, d + e), (q, h + rr, 0), (-q, h + rr, 0)], 3); quad([(w + e, h - .8 * k, -d - e), (-w - e, h - .8 * k, -d - e), (-q, h + rr, 0), (q, h + rr, 0)], 3); quad([(w + e, h - .8 * k, d + e), (w + e, h - .8 * k, -d - e), (q, h + rr, 0), (q, h + rr, .01)], 3); quad([(-w - e, h - .8 * k, -d - e), (-w - e, h - .8 * k, d + e), (-q, h + rr, .01), (-q, h + rr, 0)], 3)
    c = 1.5 * k; X0 = w * .30
    for a_, b_ in (((-c, c), (c, c)), ((c, c), (c, -c)), ((c, -c), (-c, -c)), ((-c, -c), (-c, c))): quad([(X0 + a_[0], h + rr * .5, a_[1]), (X0 + b_[0], h + rr * .5, b_[1]), (X0 + b_[0], h + rr * 1.55, b_[1]), (X0 + a_[0], h + rr * 1.55, a_[1])], 4)
    def paint(a, p, nn):
        ty = np.round(a[:, 0]); t = lookup(tx, p[:, 0] * 18, p[:, 1] * 24 + p[:, 2] * 15) - .5; nn = np.where(((nn * (p - np.array([x, G_ + y + h * .5, z]))).sum(1) < 0)[:, None], -nn, nn); l = np.clip(nn @ sun * .9 + .42 + t * .25, 0, 1)[:, None]; c = np.array(bgr("#8a90a0"), np.float32) * (1 - l) + np.array(bgr("#fbf5e6"), np.float32) * l; f = ty == 1; u, v = a[:, 1], a[:, 2]
        dr = f & (np.abs(u - .5) < .055) & (v < .72); wd = f & ((np.abs(np.abs(u - .5) - .27) < .055) & (np.abs(v - .55) < .20)); c[dr] = bgr("#4a2c22"); c[wd] = bgr("#33475a"); c[wd & ((np.abs(np.abs(u - .5) - .27) < .006) | (np.abs(v - .55) < .022))] = bgr("#fbf5e6"); r_ = ty == 3; c[r_] = np.array(bgr("#4c4036"), np.float32) + (np.array(bgr("#b89c68"), np.float32) - bgr("#4c4036")) * np.clip(l[r_] * .85 + .8 * t[r_, None], 0, 1); return np.clip(c, 0, 255)
    return Solid(np.array(V), np.array(T), np.array(A, float), paint)
def rails(im, cam, L, col="#e9dfc8", dark="#3c3430", h=4.6, amt=1., step=7., lw=.42, hide=None):
    """Post-and-rail fences. L: lists of ground points. amt: how much of each is built so far."""
    im = np.ascontiguousarray(im).astype(np.float32); O = []
    for P in L:
        P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(d[-1] / step)); u = np.linspace(0, d[-1], n); Q = np.stack([np.interp(u, d, P[:, k]) for k in range(3)], 1); m = amt * (n - 1)
        for i in range(n):
            if i > m + .001: break
            g = min(1., (m - i) * 1.2 + .15) if amt < 1 else 1.; O.append((Q[i], Q[i] + V3(0, h * g, 0), 1.3))
            if i and i <= m: O += [(Q[i - 1] + V3(0, h * f, 0), Q[i] + V3(0, h * f, 0), .8) for f in (.45, .85)]
    if hide:                                                      # what stands behind a house is not drawn over it
        zb = raster_solids(cam, hide, .5)[2]; O2 = []
        for a, b, w in O:
            m = 3 if w < 1 else 2
            for j in range(m):
                p, r = lerp(a, b, j / m), lerp(a, b, (j + 1) / m); c = cam.proj(((p + r) / 2)[None])[0]; x, y = int(c[0] / 2), int(c[1] / 2)
                if not (0 <= x < zb.shape[1] and 0 <= y < zb.shape[0]) or c[2] < zb[y, x] + 2: O2.append((p, r, w))
        O = O2
    O.sort(key=lambda o: -float(np.dot(o[0] - cam.pos, cam.R[2])))
    for a, b, w in O:
        q = cam.proj(np.stack([a, b]))
        if q[:, 2].min() < 2.5: continue
        k = cam.f / q[:, 2].mean() * lw * w; p = [tuple(int(np.clip(v, -9e4, 9e4) * 8) for v in r[:2]) for r in q]; cv2.line(im, p[0], p[1], tuple(float(v) / 255 for v in bgr(dark)), max(1, int(k + 2.6)), cv2.LINE_AA, 3); cv2.line(im, p[0], p[1], tuple(float(v) / 255 for v in bgr(col)), max(1, int(k)), cv2.LINE_AA, 3)
    return im
def ship(im, cam, x, z, k=1., t=0., yaw=0., haze=0., sky="#cfd8d8", bulls=True, G0=G_):
    """A square-rigged sailing ship, with cattle standing at the rail."""
    im = np.ascontiguousarray(im).astype(np.float32); hz = np.array(bgr(sky), np.float32) / 255; rl = math.radians(2.4 * math.sin(t * 1.1)); pt = math.radians(1.6 * math.sin(t * .8 + 1)); bob = .5 * math.sin(t * 1.3) * k; c0 = V3(x, G0 + bob, z); ax = rot(Y, yaw) @ X; q0 = cam.proj(c0[None])[0]; ppu = cam.f / q0[2] * k
    def T(P): P = np.asarray(P, float); a = P[:, 0] * math.cos(pt) - P[:, 1] * math.sin(pt); b = P[:, 0] * math.sin(pt) + P[:, 1] * math.cos(pt); W3 = c0 + ax[None] * (a[:, None] * k) + Y[None] * (b[:, None] * k); return np.round(cam.proj(W3)[:, :2] * 16).astype(np.int32)
    def poly(P, col, lw=.22): c = np.array(bgr(col), np.float32) / 255 * (1 - haze) + hz * haze; p = T(P); cv2.fillPoly(im, [p], tuple(map(float, c)), cv2.LINE_AA, 4); cv2.polylines(im, [p], True, tuple(float(v) for v in np.array([.08, .07, .10]) * (1 - haze) + hz * haze), max(1, int(min(7, ppu * lw))), cv2.LINE_AA, 4)
    def line(a, b, col, w): c = np.array(bgr(col), np.float32) / 255 * (1 - haze) + hz * haze; p = T([a, b]); cv2.line(im, tuple(map(int, p[0])), tuple(map(int, p[1])), tuple(map(float, c)), max(1, int(ppu * w)), cv2.LINE_AA, 4)
    M = ((-17, 46), (1, 54), (17, 44)); line((25, 9), (44, 19), "#2c2024", .7)
    for mx, mh_ in M: line((mx, 5), (mx, mh_), "#2c2024", .8)
    for mx, mh_ in M: [line((mx, mh_ * .93), (mx + s_, 7.5), "#3a3034", .12) for s_ in (-10, -7, 7, 10)]
    line((44, 19), (17, 42), "#3a3034", .14); line((-27, 12), (-17, 44), "#3a3034", .14); bl = 1.2 + .35 * math.sin(t * 1.7)
    for mx, mh_ in M:
        top = mh_ - 2.5
        for w_, h_ in ((6.6, 8.5), (8.2, 10.5), (9.6, 13.0)):
            y1, y0 = top, top - h_; poly(np.vstack([[(mx - w_ * .86, y1), (mx + w_ * .86, y1)], catmull(np.array([(mx + w_ * .86, y1), (mx + w_ + bl, (y0 + y1) / 2), (mx + w_, y0)]), 5), catmull(np.array([(mx + w_, y0), (mx, y0 + 1.5), (mx - w_, y0)]), 6), catmull(np.array([(mx - w_, y0), (mx - w_ + bl, (y0 + y1) / 2), (mx - w_ * .86, y1)]), 5)]), "#efe3c8"); line((mx - w_ * .3 + bl * .5, y1 - .8), (mx - w_ * .3 + bl * .9, y0 + 1.6), "#c4b394", .14); line((mx + w_ * .35 + bl * .5, y1 - .8), (mx + w_ * .35 + bl * .9, y0 + 1.6), "#c4b394", .14); line((mx - w_, y1 + .3), (mx + w_, y1 + .3), "#2c2024", .5); top = y0 - .7
    if bulls:
        for i in range(6): bx = -13.5 + i * 5.2; ny = .35 * math.sin(t * 2.2 + i * 2); cl, sp = (("#2b2430", "#f0e8da"), ("#f0e8da", "#2b2430"))[i % 2]; poly([(bx - 2.2, 7.5), (bx - 2.4, 10.4), (bx + 1.2, 10.9), (bx + 2.4, 11.8 + ny), (bx + 3.9, 10.9 + ny), (bx + 3.7, 10.0 + ny), (bx + 2.4, 9.7 + ny), (bx + 1.9, 7.5)], cl, .16); poly([(bx - 1.4, 9.0), (bx - .2, 10.4), (bx + .7, 9.2), (bx - .3, 8.2)], sp, .06); line((bx + 2.5, 11.7 + ny), (bx + 2.9, 12.8 + ny), "#efe3c8", .28)
    poly(np.vstack([catmull(np.array([(-29, 11.5), (-28, 5), (-25, .0), (-18, -2.5), (0, -3), (18, -2.5), (25, 1.0), (31, 10.5)]), 6), catmull(np.array([(31, 10.5), (12, 7.8), (-10, 7.8), (-20, 9.5), (-29, 11.5)]), 5)]), "#3b2a2c"); poly(np.vstack([catmull(np.array([(-28.3, 7.2), (0, 4.4), (28.6, 6.6)]), 6), catmull(np.array([(28.2, 5.0), (0, 2.8), (-27.8, 5.4)]), 6)]), "#dcc9a0", .1); [poly([(u - .7, 3.9 + .0022 * u * u), (u + .7, 3.9 + .0022 * u * u), (u + .7, 5.0 + .0022 * u * u), (u - .7, 5.0 + .0022 * u * u)], "#1c1418", .05) for u in range(-22, 24, 5)]
    fw = T([(-31, -1.0), (33, -1.0)]); w0, w1 = fw[0] / 16, fw[1] / 16
    for i in range(16): u = i / 15; p = w0 + (w1 - w0) * u; s_ = ppu * (1.6 + .8 * math.sin(i * 2.7 + t * 4)); cv2.ellipse(im, (int(p[0]), int(p[1] + ppu * .6)), (max(1, int(s_ * 1.6)), max(1, int(s_ * .5))), 0, 0, 360, tuple(float(v) for v in (np.array([.96, .97, .95]) * (1 - haze * .6) + hz * haze * .6)), -1, cv2.LINE_AA)
    return im
class Above:
    """A place seen from high over it: the people stand on cloud, the land lies `deep` below."""
    def __init__(s, bg, deep): s.bg, s.deep = bg, deep
    def render(s, cam, **k): c = copy.copy(cam); c.pos = cam.pos + np.array([0, s.deep, 0.]); return s.bg.render(c, **k)

# ---------------------------------------------------------------- walls of polished clay under thatch
LIT = {"day": ("#d98a5c", "#6a3640"), "morn": ("#e59a6a", "#6c3c48"), "dusk": ("#b85a42", "#341c40"), "night": ("#52647f", "#131a34"), "storm": ("#a8543c", "#2a1a2c"), "blaze": ("#d8602e", "#2c1424"), "ash": ("#a39a94", "#4c4650")}
STRAW = {"day": ("#d9b165", "#6b4a3c"), "morn": ("#e4b76c", "#6c4844"), "dusk": ("#b8764a", "#3c2440"), "night": ("#5f7490", "#19233f"), "storm": ("#a86a40", "#2c1e2c"), "blaze": ("#c46a34", "#2a1622"), "ash": ("#a8a096", "#504a50")}
# ---------------------------------------------------------------- mist
def drifting(im, cam, t, col, amt=.6, y0=0., h=5., z=(-60, 10), seed=3, n=26, speed=2.5):
    """Banks of low mist sliding past."""
    m = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); zz = z[0] + (z[1] - z[0]) * u[0]; x = ((u[1] * 160 + t * speed * (1 + u[2])) % 160) - 80; q = cam.proj(np.array([[x, GROUND + y0 + h * .5 * u[3], zz]]))[0]
        if q[2] < 5: continue
        k = cam.f / q[2] / 4; cv2.ellipse(m, ((float(q[0] / 4), float(q[1] / 4)), (float(k * 30 * (.6 + u[4])), float(k * h * .8)), 0.), float(.34), -1, cv2.LINE_AA)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 14), 0, 1); m = cv2.resize(m, (W, H))[..., None] * amt; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
