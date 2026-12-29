"""Where it happens: the coast by day, dusk and night; the kaya forest; a river, a beach and a dry plain; the green hills of the west; a cell; and a drawn map."""
import functools
from inkedkit import *
from inkedkit.bg import noise, lookup, raster_solids, hut
G_ = GROUND

DAY = dict(sky=[(-.02, "#fbf0cf"), (.07, "#d9ecdf"), (.20, "#9fd8d8"), (.48, "#5fb3cd"), (1.0, "#3787b4")], ridge="#6f9f86", ridge2="#5fa9b8", far="#e4cd86", mid="#c39a52", near="#8a6238", shade="#3d4a4a", bush="#2f6b48", bushl="#9cc25e", tree="#2f6a4c", sun="#fff6d2", h1="#a8cfc6", h2="#86b9a4", h3="#5f9a78", mist="#eef3dc")
GOLD_ = dict(sky=[(-.02, "#ffe2a0"), (.07, "#fcc98a"), (.20, "#eeb492"), (.46, "#a9b4c6"), (1.0, "#5f94bd")], ridge="#8d9a74", ridge2="#b3a77f", far="#efb866", mid="#c98242", near="#83502f", shade="#3a3a56", bush="#3f6440", bushl="#b8b352", tree="#3f6244", sun="#ffeeb6", h1="#d8b58c", h2="#a8a07a", h3="#76885e", mist="#ffe3ae")
DUSK_ = dict(sky=[(-.02, "#ff9a4e"), (.07, "#ee6c4c"), (.20, "#b84a62"), (.46, "#5f3f76"), (1.0, "#27305e")], ridge="#5a4460", ridge2="#80505f", far="#c26a43", mid="#7c4238", near="#3f2b3e", shade="#1f2145", bush="#28374a", bushl="#7c5a50", tree="#2b3350", sun="#ffd08a", h1="#a8566a", h2="#6c4568", h3="#42385e", mist="#f0885a")
NIGHT_ = dict(sky=[(-.02, "#2f6a86"), (.07, "#26567a"), (.20, "#1b3d64"), (.46, "#122648"), (1.0, "#0a1430")], ridge="#1b3654", ridge2="#234a68", far="#355a6c", mid="#264156", near="#15283e", shade="#0a1328", bush="#103040", bushl="#2f6470", tree="#0f2a3c", sun="#fff3cf", h1="#28587a", h2="#1e4263", h3="#15304c", mist="#3f7c92")
HIGH = dict(sky=[(-.02, "#f9b06a"), (.08, "#ee8a5a"), (.22, "#c86470"), (.48, "#7d4f7c"), (1.0, "#3f3a68")], ridge="#7a5a78", ridge2="#a86f74", far="#86905a", mid="#56704a", near="#33454a", shade="#262844", bush="#2f4a4a", bushl="#8b8a5a", tree="#2f4450", sun="#ffd79a", h1="#b9707a", h2="#7a6480", h3="#4c5a64", mist="#f3a876")
DUST_ = dict(sky=[(-.02, "#ffd98a"), (.07, "#ffb95c"), (.20, "#f59a4c"), (.46, "#dd7a4c"), (1.0, "#b4565a")], ridge="#c9804e", ridge2="#dc9a5c", far="#f3b45c", mid="#d6803c", near="#9a4a2c", shade="#6a2f3a", bush="#8a5a34", bushl="#d9a052", tree="#8a4f38", sun="#fff0b8", h1="#e8a463", h2="#d48a54", h3="#b86c46", mist="#ffcf86")
DAWN_ = dict(sky=[(-.02, "#ffe3b8"), (.07, "#fcc4a0"), (.20, "#e8a4a6"), (.46, "#94a4cc"), (1.0, "#4f7fb8")], ridge="#6f8f9a", ridge2="#5f9fb4", far="#ecd09a", mid="#c79a6a", near="#80604c", shade="#3a4660", bush="#3a6a58", bushl="#a8b878", tree="#345f5c", sun="#fff2cc", h1="#c9b4b8", h2="#94a8b0", h3="#64908e", mist="#ffdcb8")

@functools.lru_cache(None)
def _palm(i):
    """One coconut palm: value and alpha."""
    r = np.random.default_rng(900 + i); w, h = 420, 620; a, v = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); ln = r.uniform(-60, 60); P = np.array([(210 - ln * .5 + ln * (u ** 1.7), 612 - 440 * u) for u in np.linspace(0, 1, 26)])
    for j in range(25): cv2.line(a, tuple(int(q * 8) for q in P[j]), tuple(int(q * 8) for q in P[j + 1]), 1., int(17 - 7 * j / 25 + 9 * max(0, 1 - j / 3)), cv2.LINE_AA, 3); cv2.line(v, (int(P[j][0] - 7), int(P[j][1])), (int(P[j][0] - 2), int(P[j][1])), .55 if j % 2 else .25, 5, cv2.LINE_AA)
    c = P[-1]
    for k in range(15):                                          # fronds: an arching rib with leaflets hanging off both sides, sky showing between them
        an = math.pi * (k / 14) * 1.30 - .15 * math.pi + r.normal(0, .05); L = r.uniform(150, 200); d0 = np.array([math.cos(an), -math.sin(an)]); lit = np.clip(.50 + .40 * math.sin(an) + r.normal(0, .1), .1, 1); Q = np.array([c + d0 * L * u * (1 - .12 * u) + [0, (130 - 50 * math.sin(an)) * u ** 2.2] for u in np.linspace(0, 1, 30)])
        for j in range(3, 30):
            t = nrm(Q[j] - Q[j - 1]); n = np.array([-t[1], t[0]]); lf = 44 * math.sin(math.pi * min(1, .22 + j / 38)) ** .8 * (1 - .5 * (j / 30) ** 6)
            for sg in (-1, 1): e = Q[j] + n * sg * lf * .48 + t * lf * .62 + [0, lf * .34]; P_ = np.array([Q[j] - t * 2.4, e, Q[j] + t * 2.4]); PP = np.round(P_ * 16).astype(np.int32); cv2.fillPoly(a, [PP], 1., cv2.LINE_AA, 4); cv2.fillPoly(v, [PP], float(np.clip(lit + .10 * sg + r.normal(0, .08), 0, 1)), cv2.LINE_AA, 4)
        for j in range(29): cv2.line(a, tuple(int(z * 8) for z in Q[j]), tuple(int(z * 8) for z in Q[j + 1]), 1., 4 if j < 18 else 3, cv2.LINE_AA, 3); cv2.line(v, tuple(int(z * 8) for z in Q[j]), tuple(int(z * 8) for z in Q[j + 1]), float(min(1, lit + .25)), 2, cv2.LINE_AA, 3)
    for k in range(5): cv2.circle(a, (int(c[0] + r.normal(0, 14)), int(c[1] + 12 + r.normal(0, 7))), 10, 1., -1, cv2.LINE_AA)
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

class Coast(Plain):
    """The kit's plain with low rounded hills, haze, coconut palms and round trees. palms / trees_: (x, z, height, which, flip)."""
    def __init__(s, pal, seed=1, hill=.55, mist=.6, palms=(), woods=(), npalm=16, nwood=12, path=None, near=70., far=360., **k):
        super().__init__(pal, seed=seed, trees=0, **dict(dict(ridge=.35), **k)); s.hk, s.mist, s.path = hill, mist, path; s.hn = [noise((1, 2048), c, seed + 20 + i, 2)[0] for i, c in enumerate((620, 420, 300))]; r = np.random.default_rng(seed + 9)
        s.pl = [(x, z, h, i % 7, bool(i % 2), 1) for i, (x, z, h) in enumerate(palms)] + [(x, z, h, i % 9, bool(i % 2), 0) for i, (x, z, h) in enumerate(woods)]; s.pl += [(r.uniform(-.75, .75) * (z := -r.uniform(near, far)) * -1, z, r.uniform(34, 56), int(r.integers(0, 7)), r.random() < .5, 1) for _ in range(npalm)] + [(r.uniform(-.75, .75) * (z := -r.uniform(near + 20, far)) * -1, z, r.uniform(16, 30), int(r.integers(0, 9)), r.random() < .5, 0) for _ in range(nwood)]
    def _sky(s, el, az, p, t):
        im = super()._sky(el, az, p, t); mi = np.array(bgr(s.pal["mist"]), np.float32)
        for i, (nm, hgt, base) in enumerate((("h1", .150, .055), ("h2", .105, .030), ("h3", .062, .012))):
            u = ((az / (2 * np.pi) + .5) * (3 + i) % 1) * 2048; prof = (np.interp(u, np.arange(2048), np.r_[s.hn[i][:-1], s.hn[i][0]]) * hgt + base) * s.hk; prof = prof + .0022 * np.sin(az * 310 + i) * np.sin(az * 97) * (i + 1); m = np.clip((prof - el) / .0028, 0, 1)[..., None]; col = np.array(bgr(s.pal[nm]), np.float32); fade = np.clip(1 - (el / np.maximum(prof, 1e-3)), 0, 1); low = np.clip(fade * 1.15 - .12, 0, 1)[..., None] * s.mist
            c = col + ((s._c2 - .5) * 16)[..., None] + (np.clip((el - prof * .8) / (prof * .2 + 1e-4), 0, 1) * 10)[..., None]; im = im * (1 - m) + (c * (1 - low) + mi * low) * m
        return im
    def render(s, cam, focus=26., blur=1., t=0., turn=0.):
        im = super().render(cam, focus, blur, t, turn) * 255; ct, st = math.cos(turn), math.sin(turn); hz = np.array(bgr(s.pal["mist"]), np.float32); P = [(x * ct + z * st, -x * st + z * ct, *q) for x, z, *q in s.pl]; A, B = np.array(bgr(s.pal["tree"]), np.float32), np.array(bgr(s.pal["bushl"]), np.float32)
        for x, z, h, i, fl, pm in sorted(P, key=lambda v: float(np.dot(np.array([v[0], G_, v[1]]) - cam.pos, cam.R[2])), reverse=True):
            c0 = cam.proj(np.array([[x, G_, z]]))[0]
            if c0[2] < 14: continue
            k = cam.f / c0[2] * h; f = min(.70, c0[2] / 700 * s.mist); b = max(.7, blur * 26 * abs(1 / c0[2] - 1 / focus) * focus / 6 * .7); sprite(im, c0, k, _palm(i) if pm else _tree(i), A * (1 - f) + hz * f, B * (1 - f) + hz * f, b, fl)
        return np.clip(im, 0, 255) / 255
_made = {}
def once(name, make):
    if name not in _made: _made[name] = make()
    return _made[name]
MOODS = {"day": (DAY, dict(sun_az=(.55, .55))), "gold": (GOLD_, dict(sun_az=(-.42, .20), mist=.8)), "dusk": (DUSK_, dict(sun_az=(.12, .055), mist=.7)), "night": (NIGHT_, dict(stars=True, moon=(.16, .31), mist=.6)), "west": (HIGH, dict(sun_az=(-.18, .075), hill=1.25, npalm=0, nwood=30)), "dust": (DUST_, dict(sun_az=(0., .17), mist=.9, npalm=0, nwood=4, bushes=90, hill=.35)), "dawn": (DAWN_, dict(sun_az=(-.12, .06), mist=.8))}
def houses(P, pal=None, sun=(.6, .6, .4)):
    """Giriama houses: grass thatch from the top almost to the ground. P: (x, z, size, seed, door angle)."""
    o = []
    for x, z, k, sd, door in P: o += hut(x, z, 17 * k, 9 * k, 30 * k, 21.5 * k, sd, dict(dict(wall="#a8633c", wall_d="#4a3040", band="#a8633c", straw="#c9a45c", straw_d="#6a4f4a"), **(pal or {})), sun, door)
    return o
def coast(mood="day", name=None, **k):
    pal, d = MOODS[mood]; q = dict(dict(seed=31, bushes=260, keep=lambda x, z: z < -34 or abs(x) > 34), **d); q.update(k); return once((mood, name or tuple(sorted((a, id(b) if callable(b) else str(b)[:200]) for a, b in k.items()))), lambda: Coast(pal, **q))

# ---------------------------------------------------------------- the kaya: a forest of old, tall trees
FOR_D = dict(DAY, sky=[(-.02, "#cfe0a0"), (.1, "#9cc27a"), (.4, "#4f8a58"), (1.0, "#1f4a3c")], far="#8fa35a", mid="#5f6a3a", near="#3f3a28", shade="#1c2c2a", bush="#24543c", bushl="#8cba5a", tree="#24503c", sun="#f7ffd0", mist="#cfe2a4", bark="#4f3f38", barkl="#8f7a5c", leaf="#1b4434", leafl="#7fae4e")
FOR_N = dict(NIGHT_, sky=[(-.02, "#2f7a86"), (.1, "#23607a"), (.4, "#143a54"), (1.0, "#081a30")], far="#2f5a60", mid="#1f3f4a", near="#10242e", shade="#07121e", bush="#0d3338", bushl="#2f7a78", tree="#0c2c34", mist="#3f8a94", bark="#1c2f3e", barkl="#4f8090", leaf="#08202a", leafl="#245a5e")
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
def kaya(mood="night", **k): return once(("kaya", mood, tuple(sorted(k.items()))), lambda: Forest(FOR_N if mood == "night" else FOR_D, **dict(dict(stars=False, moon=None, shafts=.45 if mood == "night" else 1.), **k)))

# ---------------------------------------------------------------- a cell
class Cell:
    """Four walls of rough stone and one small barred window high in the back wall; cold light falls from it."""
    def __init__(s, zb=26., w=17., h=34., win=(3.5, 23., 3.4, 3.2), cold="#22304e", light="#9fc6ea", base="#7f7f8c", front=60.): s.win, s.zb, s.t = win, zb, 0.; s.cold, s.lt, s.base = (np.array(bgr(q), np.float32) for q in (cold, light, base)); s.sol = s._build(zb, w, h, front)
    def _light(s, p, n): c = np.array([s.win[0], G_ + s.win[1], -s.zb - 3.]); d = c - p; r = np.linalg.norm(d, axis=1); q = np.abs(np.einsum("ij,ij->i", n, d)) / r; return np.clip((.25 + .75 * q) / (1 + (r / 26.) ** 2) * 1.15, 0, 1)
    def _pool(s, p):
        """Where the window's light lands: a slanting beam onto the floor."""
        d = np.array([-.16, -.80, .80]); c = np.array([s.win[0], G_ + s.win[1], -s.zb]); k = (p[:, 2] - c[2]) / d[2]; q = p - k[:, None] * d - c; b = np.abs(((q[:, 0] / s.win[2] * 2.5 + .5) % 1) - .5) < .12; return ((np.abs(q[:, 0]) < s.win[2]) & (np.abs(q[:, 1]) < s.win[3]) & ~b).astype(np.float32)
    def _build(s, zb, w, h, front):
        tx, tx2 = dabs(91, 4200, 1024, 20, 90, .30), dabs(92, 2600, 1024, 50, 190, .40); g = G_
        def tint(c, l): return s.cold * (c / 128) * (1 - l[:, None]) + s.lt * (c / 150) * l[:, None]
        def stone(a, p, n):
            u, v = a[:, 0], a[:, 1]; row = np.floor(v / 3.4); uu = u / 6.2 + .5 * (row % 2) + .13 * np.sin(row * 7); cu, cv_ = np.abs((uu % 1) - .5), np.abs(((v / 3.4) % 1) - .5); k = np.sin(np.floor(uu) * 12.99 + row * 78.2) * .5 + .5; t = lookup(tx, u * 26, v * 26) - .5; t2 = lookup(tx2, u * 9, v * 9) - .5; c = s.base * (.78 + .34 * k)[:, None] + (t * 44 + t2 * 40)[:, None]; m = (cu > .472) | (cv_ > .455); c[m] *= .46; l = s._light(p, n); l = np.maximum(l, .95 * s._pool(p) * (np.abs(n[:, 2]) < .5)); return tint(c, np.clip(l + t * .12, 0, 1))
        def back(a, p, n):
            c = stone(a, p, n); u, v = a[:, 0] - s.win[0], a[:, 1] - s.win[1]; i = (np.abs(u) < s.win[2]) & (np.abs(v) < s.win[3]); f = (np.abs(u) < s.win[2] + 1.0) & (np.abs(v) < s.win[3] + 1.0) & ~i; c[f] *= .62; c[i] = s.lt * 1.25 + 20; b = i & ((np.abs(((u / s.win[2] * 2.5 + .5) % 1) - .5) < .13) | (np.abs(v) < .28)); c[b] = np.array([34, 24, 22]); return c
        def floor(a, p, n): t = lookup(tx, p[:, 0] * 30, p[:, 2] * 26) - .5; t2 = lookup(tx2, p[:, 0] * 11, p[:, 2] * 11) - .5; c = s.base * .72 + (t * 40 + t2 * 30)[:, None]; return tint(c, np.clip(s._light(p, np.tile([0, 1., 0], (len(p), 1))) * .6 + .95 * s._pool(p) + t * .1, 0, 1))
        def quad(P, uv, f, n=14): P, uv = np.asarray(P, float), np.asarray(uv, float); gr = np.linspace(0, 1, n); bl = lambda q: np.array([(q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v for v in gr for u in gr]); return Solid(bl(P), tris([[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(n - 1) for i in range(n - 1)]), bl(uv), f)
        o = [quad([(-w, g, front), (w, g, front), (w, g, -zb), (-w, g, -zb)], [(0, 0)] * 4, floor), quad([(-w, g, -zb), (w, g, -zb), (w, g + h, -zb), (-w, g + h, -zb)], [(-w, 0), (w, 0), (w, h), (-w, h)], back)]
        for sg in (-1, 1): o.append(quad([(sg * w, g, front), (sg * w, g, -zb), (sg * w, g + h, -zb), (sg * w, g + h, front)], [(0, 0), (front + zb, 0), (front + zb, h), (0, h)], stone))
        return o + [quad([(-w, g + h, front), (w, g + h, front), (w, g + h, -zb), (-w, g + h, -zb)], [(0, 0), (2 * w, 0), (2 * w, front), (0, front)], stone)]
    def render(s, cam, focus=20., blur=1., t=0.):
        im, m, _ = raster_solids(cam, s.sol, .5); im = np.where(m[..., None], im, 8.); im = cv2.GaussianBlur(im.astype(np.float32), (0, 0), max(.6, 2.2 * blur)); return np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC) / 255, 0, 1)
    def beam(s, im, cam, amt=.22):
        """The shaft of light in the dusty air."""
        x, y, a, b = s.win; d = np.array([-.16, -.80, .80]); c = np.array([x, G_ + y, -s.zb]); k = y / .80; P = [c + [-a, b, 0], c + [a, b, 0], c + [a, -b, 0], c + [-a, -b, 0]]; Q = [p + d * ((p[1] - G_) / .80) for p in P]; m = np.zeros((H // 4, W // 4), np.float32); q = cam.proj(np.array(P + Q)); h_ = cv2.convexHull(np.round(q[:, :2] / 4).astype(np.int32)); cv2.fillConvexPoly(m, h_, 1.); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 6), (W, H))[..., None] * amt; return np.clip(im + (1 - im * .6) * m * s.lt / 255, 0, 1)

# ---------------------------------------------------------------- a drawn map of the coast and the road west
def LL(lon, lat): return np.array([(lon - 33.2) * 262, (1.75 - lat) * 262 + 560])
COASTLINE = [(39.3, -9.5), (39.5, -8.3), (39.25, -7.2), (39.55, -6.7), (38.85, -6.1), (38.8, -5.6), (39.05, -5.05), (39.22, -4.66), (39.55, -4.35), (39.68, -4.05), (39.86, -3.62), (40.05, -3.35), (40.13, -3.2), (40.12, -2.98), (40.25, -2.70), (40.35, -2.55), (40.64, -2.50), (40.85, -2.30), (41.05, -2.10), (41.35, -1.85), (41.60, -1.65), (41.95, -1.15), (42.25, -.75), (42.55, -.36), (42.95, .05), (43.5, .55), (44.1, 1.05), (45.2, 1.95)]
LAKE = [(33.0, .25), (33.5, .30), (33.95, .15), (34.05, -.05), (34.35, -.10), (34.72, -.10), (34.62, -.30), (34.35, -.38), (34.10, -.55), (34.05, -.85), (33.95, -1.15), (33.65, -1.45), (33.35, -1.95), (33.0, -2.2)]
HOME, WEST, NORTH = LL(39.62, -3.72), LL(34.77, -.68), LL(42.50, -.32)
@functools.lru_cache(None)
def _map():
    w, h = int(LL(45, 0)[0]), 2900; tx, tx2 = dabs(101, 5200, 1024, 20, 90, .22), dabs(102, 2600, 1024, 60, 220, .30); tile = lambda t: np.tile(t, (4, 4))[:h, :w]; im = np.array(bgr("#ecd9ab"), np.float32) + ((tile(tx) - .5) * 20 + (tile(tx2) - .5) * 34)[..., None]; S = lambda P: np.round(P * 16).astype(np.int32); INK_ = bgr("#3a2418"); r = np.random.default_rng(4)
    sea = np.zeros((h, w), np.uint8); cl = catmull(np.array([LL(*q) for q in COASTLINE]), 8); cl = cl + np.c_[r.normal(0, 1.6, len(cl)), r.normal(0, 1.6, len(cl))]; cv2.fillPoly(sea, [S(np.vstack([cl, [w + 40, cl[-1][1]], [w + 40, h + 40], [cl[0][0], h + 40]]))], 255, cv2.LINE_AA, 4); lk = catmull(np.array([LL(*q) for q in LAKE] + [(-60, LL(33, -2.2)[1]), (-60, LL(33, .25)[1])]), 8, closed=True); cv2.fillPoly(sea, [S(lk)], 255, cv2.LINE_AA, 4); m = sea.astype(np.float32)[..., None] / 255; blue = np.array(bgr("#8fbcb6"), np.float32) + ((tile(tx2) - .5) * 26)[..., None]
    d = cv2.distanceTransform(sea, cv2.DIST_L2, 5); wave = ((d % 26 < 3.2) & (d > 8) & (d < 110)).astype(np.float32); wave = cv2.GaussianBlur(wave, (0, 0), .8)[..., None] * np.clip(1 - d / 120, 0, 1)[..., None]; im = im * (1 - m) + blue * m; im = im * (1 - wave * .5) + np.array(bgr("#3f7078"), np.float32) * wave * .5; im = np.ascontiguousarray(im)
    for P, c in ((cl, False), (lk, True)): cv2.polylines(im, [S(P)], c, INK_, 7, cv2.LINE_AA, 4)
    def hill(x, y, s): P = catmull(np.array([(x - s, y), (x - .45 * s, y - .75 * s), (x + .05 * s, y - .95 * s), (x + .5 * s, y - .55 * s), (x + s, y)]), 6); cv2.polylines(im, [S(P)], False, INK_, 5, cv2.LINE_AA, 4); [cv2.line(im, (int((x + (.18 + .16 * i) * s)), int(y - (.72 - .2 * i) * s)), (int(x + (.05 + .2 * i) * s), int(y - .1 * s)), INK_, 2, cv2.LINE_AA) for i in range(3)]
    def tree_(x, y, s): cv2.line(im, (int(x), int(y)), (int(x), int(y - s)), INK_, 4, cv2.LINE_AA); cv2.ellipse(im, (int(x), int(y - s * 1.05)), (int(s * .8), int(s * .30)), 0, 0, 360, bgr("#8fa25a"), -1, cv2.LINE_AA); cv2.ellipse(im, (int(x), int(y - s * 1.05)), (int(s * .8), int(s * .30)), 0, 0, 360, INK_, 3, cv2.LINE_AA)
    def palm_(x, y, s): cv2.polylines(im, [S(catmull(np.array([(x, y), (x + .08 * s, y - .5 * s), (x + .22 * s, y - s)]), 6))], False, INK_, 6, cv2.LINE_AA, 4); [cv2.polylines(im, [S(catmull(np.array([(x + .22 * s, y - s), (x + .22 * s + math.cos(a) * s * .35, y - s - math.sin(a) * s * .34), (x + .22 * s + math.cos(a) * s * .62, y - s - math.sin(a) * s * .34 + .30 * s)]), 6))], False, bgr("#4f7a3c"), 9, cv2.LINE_AA, 4) for a in (-.1, .6, 1.4, 2.2, 3.2)]
    for lon, lat, s in ((37.3, -.15, 120), (36.5, -.55, 70), (35.6, -.35, 62), (35.35, -.95, 58), (36.05, -1.25, 52), (37.35, -3.05, 130), (35.1, .55, 66), (34.6, .95, 80), (38.0, -.9, 48)): hill(*LL(lon, lat), s)
    for lon, lat in ((38.3, -2.0), (38.8, -2.5), (37.9, -2.4), (38.5, -3.1), (39.2, -1.7), (39.9, -1.4), (39.4, -2.6), (40.3, -.8), (40.9, -.4), (38.9, -.5), (39.7, -.3), (36.8, -2.0), (36.2, -2.3), (40.8, -1.4), (41.4, .2), (35.3, -1.7)): tree_(*LL(lon, lat), 34)
    for dx, dy in ((-50, -34), (-14, -58), (34, 26)): palm_(HOME[0] + dx - 60, HOME[1] + dy + 40, 78)
    c = LL(42.9, -3.6); [cv2.fillPoly(im, [S(c + np.array([(math.sin(a) * L, -math.cos(a) * L), (math.sin(a + .5) * 26, -math.cos(a + .5) * 26), (0, 0), (math.sin(a - .5) * 26, -math.cos(a - .5) * 26)]))], bgr("#3a2418") if i % 2 == 0 else bgr("#a8302a"), cv2.LINE_AA, 4) for i, (a, L) in enumerate([(k * math.pi / 4, 120 if k % 2 == 0 else 74) for k in range(8)])]; cv2.circle(im, tuple(int(q) for q in c), 90, INK_, 3, cv2.LINE_AA)
    def dot(p, col): cv2.circle(im, tuple(int(q) for q in p), 19, INK_, -1, cv2.LINE_AA); cv2.circle(im, tuple(int(q) for q in p), 13, bgr(col), -1, cv2.LINE_AA)
    dot(HOME, "#f7e9c4")
    for p, s in ((WEST, 1), (NORTH, 1)):                          # a small barred window marks each prison
        x, y = p; x, y = int(x), int(y); cv2.rectangle(im, (x - 34, y - 78), (x + 34, y - 14), bgr("#f3e3b8"), -1); cv2.rectangle(im, (x - 34, y - 78), (x + 34, y - 14), INK_, 7, cv2.LINE_AA); [cv2.line(im, (x + q, y - 76), (x + q, y - 16), INK_, 6, cv2.LINE_AA) for q in (-14, 6, 24)]
        dot(p, "#a8302a")
    e = np.minimum.reduce([np.arange(w)[None] + 0 * np.arange(h)[:, None], w - 1 - np.arange(w)[None] + 0 * np.arange(h)[:, None], np.arange(h)[:, None] + 0 * np.arange(w)[None], h - 1 - np.arange(h)[:, None] + 0 * np.arange(w)[None]]).astype(np.float32); im = im * (.55 + .45 * np.clip(e / 200, 0, 1))[..., None]; return np.clip(im, 0, 255)
ROAD_W = [HOME, LL(38.9, -3.35), LL(38.1, -2.75), LL(37.2, -1.75), LL(36.6, -1.30), LL(35.9, -.70), LL(35.3, -.45), WEST]
ROAD_N = [HOME, LL(39.95, -2.95), LL(40.35, -2.25), LL(41.0, -1.55), LL(41.7, -.95), NORTH]
def mapshot(c, z, rot_=0., routes=()):
    """The map seen from above. c: map point in the middle, z: zoom. routes: (path, how far drawn 0..1, colour)."""
    im = _map(); ca, sa = math.cos(math.radians(rot_)) * z, math.sin(math.radians(rot_)) * z; M = np.array([[ca, -sa, W / 2 - ca * c[0] + sa * c[1]], [sa, ca, H / 2 - sa * c[0] - ca * c[1]]]); o = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=bgr("#3a2a24")); T = lambda P: np.asarray(P, float) @ M[:, :2].T + M[:, 2]; o = np.ascontiguousarray(o)
    for P, u, col in routes:
        if u <= 0: continue
        Q = catmull(np.array(P), 24); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; e = s[-1] * min(1, u); dash = 30.; k = 0
        while k * dash < e: a, b = k * dash, min(e, (k + .62) * dash); q = np.array([[np.interp(v, s, Q[:, 0]), np.interp(v, s, Q[:, 1])] for v in np.linspace(a, b, 5)]); [cv2.polylines(o, [np.round(T(q) * 16).astype(np.int32)], False, bgr(cc), max(2, int(w_ * z)), cv2.LINE_AA, 4) for cc, w_ in (("#2a1410", 21), (col, 13))]; k += 1
        q = T([[np.interp(e, s, Q[:, 0]), np.interp(e, s, Q[:, 1])]])[0]; [cv2.circle(o, (int(q[0] * 8), int(q[1] * 8)), int(rr * z * 8), bgr(cc), -1, cv2.LINE_AA, 3) for rr, cc in ((24, "#2a1410"), (17, col))]
    return np.clip(o, 0, 255).astype(np.float32) / 255

# ---------------------------------------------------------------- mist
def drifting(im, cam, t, col, amt=.6, y0=0., h=5., z=(-60, 10), seed=3, n=26, speed=2.5):
    """Banks of low mist sliding past."""
    m = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); zz = z[0] + (z[1] - z[0]) * u[0]; x = ((u[1] * 160 + t * speed * (1 + u[2])) % 160) - 80; q = cam.proj(np.array([[x, GROUND + y0 + h * .5 * u[3], zz]]))[0]
        if q[2] < 5: continue
        k = cam.f / q[2] / 4; cv2.ellipse(m, ((float(q[0] / 4), float(q[1] / 4)), (float(k * 30 * (.6 + u[4])), float(k * h * .8)), 0.), float(.34), -1, cv2.LINE_AA)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 14), 0, 1); m = cv2.resize(m, (W, H))[..., None] * amt; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
