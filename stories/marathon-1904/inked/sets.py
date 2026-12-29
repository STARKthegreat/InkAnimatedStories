"""Where it happens: the stadium and its crowd, the dusty country road, the orchard. Painted, a little out of focus behind the ink."""
from inkedkit import *
from inkedkit.bg import noise, dabs, lookup
from cast import *
G = GROUND
rgb = lambda h: np.array(bgr(h), np.float32)
BLUE = [(-.02, "#dff1f4"), (.05, "#c4e6f2"), (.16, "#8fd0ee"), (.34, "#54aee6"), (.62, "#2f8bd8"), (1.0, "#1f6fc2")]
DAYS = dict(sky=BLUE, ridge="#7fae9a", ridge2="#a6cbbf", far="#b9c25c", mid="#8fa844", near="#5f8038", shade="#3f5f3a", bush="#3f6b34", bushl="#a8bf52", tree="#4c7d46", sun="#fff6d8")
HOTS = dict(DAYS, sky=[(-.02, "#ffe9b0"), (.05, "#ffe2a0"), (.14, "#c8dfd0"), (.32, "#6fb9e2"), (.62, "#3a92d6"), (1.0, "#2472c0")], far="#d8c462", mid="#b0a046", near="#7d7434", shade="#5a5a30", bush="#6a7a34", bushl="#c9bf5e")
SICK = dict(DAYS, sky=[(-.02, "#f3e2b4"), (.06, "#e3dca8"), (.18, "#b9cfa0"), (.36, "#86b49a"), (.62, "#5b8f98"), (1.0, "#46708f")], far="#c2b968", mid="#978f4c", near="#66623a", ridge="#8aa57e", ridge2="#b3bd90", shade="#4b4a34", tree="#5a7350")
TRACKC, TRACKD, DIRTC, DIRTD = "#cf8152", "#a85e3e", "#dcb277", "#a9774a"
_made = {}
def once(name, make):
    if name not in _made: _made[name] = make()
    return _made[name]

# ---------------------------------------------------------------- the cartoon crowd: strips of people, painted once, then made to bob
TW, TH, NP = 1040, 460, 8                                         # one strip: eight people across
COATS = ["#c4302b", "#2450a8", "#1f6468", "#e9b53a", "#5b4636", "#7a3d72", "#3f9a6b", "#efe4cb", "#3b3742", "#dd7a2c", "#5fa9d2", "#a34a5a"]
FACES = ["#e8ab84", "#dc9468", "#f1bd98", "#c97f58", "#8a5238", "#e3a27a", "#b06f48", "#f0b48c"]
@functools.lru_cache(None)
def strip(seed, mood, up):
    """mood: cheer, calm or boo. up: arms raised or not. Returns colour (BGR 0..1) times alpha, and alpha."""
    r = np.random.default_rng(seed); S = 2; w, h = TW * S, TH * S; im = np.zeros((h, w, 3), np.uint8); al = np.zeros((h, w), np.uint8); ink = bgr("#1c1420"); lw = 5 * S
    def poly(P, col, line=True, closed=True):
        Q = np.round(np.asarray(P, float) * S * 8).astype(np.int32); cv2.fillPoly(im, [Q], bgr(col), cv2.LINE_AA, 3); cv2.fillPoly(al, [Q], 255, cv2.LINE_AA, 3)
        if line: cv2.polylines(im, [Q], closed, ink, lw, cv2.LINE_AA, 3); cv2.polylines(al, [Q], closed, 255, lw, cv2.LINE_AA, 3)
    def ell(c, a, b, col, line=True, t0=0, t1=360, tilt=0): th = np.radians(np.linspace(t0, t1, 28)); T = math.radians(tilt); x, y = a * np.cos(th), b * np.sin(th); poly(np.c_[c[0] + x * math.cos(T) - y * math.sin(T), c[1] + x * math.sin(T) + y * math.cos(T)], col, line)
    def stroke(P, col, wd):
        Q = np.round(np.asarray(P, float) * S * 8).astype(np.int32)
        for c_, q in ((ink, wd * S + 2 * lw), (bgr(col), wd * S)): cv2.polylines(im, [Q], False, c_, int(q), cv2.LINE_AA, 3); cv2.polylines(al, [Q], False, 255, int(q), cv2.LINE_AA, 3)
    for i in range(NP):
        st = np.random.default_rng(seed * 100 + i); cx = (i + .5) * TW / NP + st.uniform(-10, 10); hy = 232 + st.uniform(-26, 26); co, fa = COATS[st.integers(len(COATS))], FACES[st.integers(len(FACES))]; lady = st.random() < .35; kind = st.integers(4); big = st.uniform(.92, 1.12); hr = ["#4a2a1c", "#2b1c1a", "#b1552a", "#a7a2a5", "#c79a55"][st.integers(5)]; raised = up and st.random() < .8
        hw = 38 * big; poly([(cx - 64 * big, TH + 20), (cx - 60 * big, hy + 86), (cx - 28, hy + 58), (cx + 28, hy + 58), (cx + 60 * big, hy + 86), (cx + 64 * big, TH + 20)], co); poly([(cx - 17, hy + 58), (cx, hy + 112), (cx + 17, hy + 58)], "#f4ead6" if not lady else fa); lady or poly([(cx - 6, hy + 62), (cx, hy + 104), (cx + 6, hy + 62)], COATS[st.integers(len(COATS))], False)
        if lady: ell((cx, hy + 6), hw + 13, 54, hr)
        ell((cx, hy + 6), hw, 47, fa); lady or [ell((cx + s * (hw + 1), hy + 10), 8, 12, fa) for s in (-1, 1)]; lo = st.uniform(-6, 6)
        for s in (-1, 1):
            e = (cx + s * 15 + lo * .5, hy - 2); ell(e, 8.5, 10 if mood != "calm" else 8, "#fbf6ea", False); ell((e[0] + lo * .4, e[1] + 1), 4.5, 5.5, "#1c1420", False)
            b = [(e[0] - s * 9, e[1] - 13 + (7 if mood == "boo" else 0)), (e[0] + s * 11, e[1] - 16 - (3 if mood == "boo" else -3))]; cv2.line(im, *[tuple(int(v * S) for v in q) for q in b], ink, 5 * S, cv2.LINE_AA)
        cv2.line(im, (int((cx + lo) * S), int((hy + 4) * S)), (int((cx + lo + 5) * S), int((hy + 14) * S)), ink, 3 * S, cv2.LINE_AA)
        if mood == "cheer": ell((cx + lo * .6, hy + 24), 15, 13, "#6a1c26", True, 0, 180); ell((cx + lo * .6, hy + 26), 12, 3.5, "#fbf6ea", False)
        elif mood == "boo": ell((cx + lo * .6, hy + 31), 13, 9, "#6a1c26", True, 180, 360) if i % 2 else ell((cx + lo * .6, hy + 28), 8, 9, "#6a1c26")
        else: cv2.line(im, (int((cx - 8) * S), int((hy + 28) * S)), (int((cx + 9) * S), int((hy + 27) * S)), ink, 4 * S, cv2.LINE_AA)
        if not lady and st.random() < .5: poly([(cx - 20, hy + 21), (cx, hy + 13), (cx + 20, hy + 21), (cx, hy + 20)], hr)
        hy2 = hy - 26
        if lady: ell((cx, hy2 + 2), hw + 24, 13, COATS[(st.integers(len(COATS)))]); ell((cx, hy2 - 8), hw * .8, 17, "#efe4cb", True, 180, 360); [ell((cx + dx, hy2 - 10 - abs(dx) * -.1), 9, 9, q) for dx, q in ((-16, "#d8485a"), (2, "#e9b53a"), (18, "#d8485a"))]
        elif kind == 0: ell((cx, hy2), hw + 19, 9, "#e6c26a"); poly([(cx - hw + 3, hy2 - 3), (cx - hw + 5, hy2 - 27), (cx + hw - 5, hy2 - 27), (cx + hw - 3, hy2 - 3)], "#e6c26a"); poly([(cx - hw + 3, hy2 - 3), (cx - hw + 4, hy2 - 13), (cx + hw - 4, hy2 - 13), (cx + hw - 3, hy2 - 3)], ["#c4302b", "#2450a8"][st.integers(2)], False)
        elif kind == 1: hc = ["#2a2230", "#5b4636", "#6e6a78"][st.integers(3)]; ell((cx, hy2 - 1), hw * .92, 34, hc, True, 180, 360); ell((cx, hy2), hw + 15, 8, hc)
        elif kind == 2: hc = ["#6b5a3a", "#8a6a48", "#4d5a60"][st.integers(3)]; ell((cx, hy2 - 8), hw + 8, 18, hc, True); ell((cx + 6, hy2 + 3), hw * .8, 6, hc)
        else: poly([(cx - hw + 5, hy2), (cx - hw + 4, hy2 - 46), (cx + hw - 4, hy2 - 46), (cx + hw - 5, hy2)], "#2a2230"); ell((cx, hy2), hw + 13, 7, "#2a2230")
        if raised:
            for s in (-1, 1):
                if mood == "boo" and s < 0: continue
                k = st.uniform(.75, 1.); P = [(cx + s * 50, hy + 100), (cx + s * (66 + 6 * k), hy + 26), (cx + s * (56 + 14 * k), hy - 66 * k)]; stroke(P, co, 22); ell((P[2][0], P[2][1] - 10), 14, 15, fa)
                if s > 0 and st.random() < .3 and mood == "cheer": ell((P[2][0] + 3, P[2][1] - 30), 32, 11, "#e6c26a", tilt=-18); ell((P[2][0], P[2][1] - 38), 18, 11, "#e6c26a", True, 180, 360, -18)
    a = cv2.resize(al, (TW, TH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; c = cv2.resize(im.astype(np.float32) * (al[..., None] / 255.), (TW, TH), interpolation=cv2.INTER_AREA) / 255; return c.astype(np.float32), a

def warp_in(L, A, cam, P, c, a, shade=1.):
    """Lay a strip on the quad P (bottom left, bottom right, top right, top left) of a layer."""
    q = cam.proj(np.asarray(P, float))
    if q[:, 2].min() < 4: return
    q = q[:, :2]; x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 2 or y1 - y0 < 2: return
    h, w = a.shape; k = max(1, int(w / max(np.linalg.norm(q[1] - q[0]), 1)))
    if k > 1: c, a = _mip(c, k), _mip(a, k); h, w = a.shape
    M = cv2.getPerspectiveTransform(np.float32([(0, h), (w, h), (w, 0), (0, 0)]), np.float32(q - [x0, y0])); sz = (x1 - x0, y1 - y0); c2 = cv2.warpPerspective(c, M, sz, flags=cv2.INTER_LINEAR); a2 = cv2.warpPerspective(a, M, sz, flags=cv2.INTER_LINEAR); R = L[y0:y1, x0:x1]; R[:] = R * (1 - a2[..., None]) + c2 * shade; R = A[y0:y1, x0:x1]; R[:] = R * (1 - a2) + a2
_mips = {}
def _mip(c, k):
    key = (id(c), k)
    if key not in _mips: _mips[key] = (c, cv2.resize(c, (c.shape[1] // k, c.shape[0] // k), interpolation=cv2.INTER_AREA))
    return _mips[key][1]
@functools.lru_cache(None)
def wall_tex(seed=3):
    """Dressed stone with red, white and blue bunting along the top."""
    r = np.random.default_rng(seed); w, h = 1200, 260; im = np.full((h, w, 3), rgb("#d9c7a0"), np.float32); n = dabs(9, 4200, 1024, 20, 90, .16)[:h, :][:, np.arange(w) % 1024]; im += (n[..., None] - .5) * 34
    for j in range(4):
        y = j * 65; cv2.line(im, (0, y), (w, y), bgr("#8a7458"), 5, cv2.LINE_AA)
        for i in range(9): x = int(i * 150 + (75 if j % 2 else 0)); im[y + 4:y + 62, x + 4:min(w, x + 146)] *= r.uniform(.93, 1.06); cv2.line(im, (x, y), (x, y + 65), bgr("#8a7458"), 5, cv2.LINE_AA)
    for i in range(4):
        cx = i * 300 + 150
        for rad, col in ((150, "#c4302b"), (108, "#f6efdc"), (64, "#2450a8")): cv2.ellipse(im, (cx, 0), (rad, int(rad * .95)), 0, 0, 180, bgr(col), -1, cv2.LINE_AA); cv2.ellipse(im, (cx, 0), (rad, int(rad * .95)), 0, 0, 180, bgr("#1c1420"), 5, cv2.LINE_AA)
        for a in range(20, 170, 26): cv2.line(im, (cx, 0), (int(cx + 150 * math.cos(math.radians(a))), int(142 * math.sin(math.radians(a)))), bgr("#7a5a5a"), 2, cv2.LINE_AA)
    return (im / 255).clip(0, 1), np.ones((h, w), np.float32)
@functools.lru_cache(None)
def step_tex():
    im = np.full((60, 600, 3), rgb("#b9a27c"), np.float32); im[:14] = rgb("#e2d2ac"); im[40:] *= .7; return im / 255, np.ones((60, 600), np.float32)

class Ground(Plain):
    """A Plain with a road or a track laid on it, drifting clouds, and (for the stadium) the stands."""
    def __init__(s, pal, road="x", at=(-26, 30), col=(DIRTC, DIRTD), lanes=(), stand=None, seed=21, clouds=7, line=None, **k):
        super().__init__(pal, seed=seed, **dict(dict(trees=0, bushes=0, ridge=1.1), **k)); s.oaks, s.tr = s.tr, []; s.road, s.at_, s.col, s.lanes, s.stand, s.line = road, at, [rgb(c) for c in col], lanes, stand, line; r = np.random.default_rng(seed + 2); s.cls = [(r.uniform(-1.3, 1.3), r.uniform(.10, .62), r.uniform(.7, 1.5), int(r.integers(99))) for _ in range(clouds)]
    def render(s, cam, focus=26., blur=1., t=0., turn=0., mood="calm", drift=0., energy=1.):
        """drift: how far the ground has slid by under a tracking camera (used with cameras that stay put)."""
        im = super().render(cam, focus, blur, t, turn).astype(np.float32); coc = lambda d: blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6; im = s.clouds(im, cam, t); im = s.woods(im, cam, coc)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx, dy = (xx - W / 2 - cam.shift[0]) / cam.f, -(yy - H / 2 - cam.shift[1]) / cam.f; R = cam.R.astype(np.float32); Dy = dx * R[0, 1] + dy * R[1, 1] + R[2, 1]; g = Dy < -.004
        if g.any():
            T = np.where(g, (GROUND - cam.pos[1]) / np.minimum(Dy, -.004), 1e5); X_ = cam.pos[0] + (dx * R[0, 0] + dy * R[1, 0] + R[2, 0]) * T; Z_ = cam.pos[2] + (dx * R[0, 2] + dy * R[1, 2] + R[2, 2]) * T; X_, Z_ = X_.astype(np.float32), Z_.astype(np.float32); u = Z_ if s.road == "x" else X_; f = np.clip(1.3 - T / 260, .12, 1)
            tx = lambda n, a, b: cv2.remap(n, ((X_ * a) % 1024).astype(np.float32), ((Z_ * b) % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) - .5
            lanes = bool(s.lanes); n1, n2 = tx(s.n1, 9., 16.) if s.road == "x" else tx(s.n1, 16., 9.), tx(s.n2, 5., 9.) if s.road == "x" else tx(s.n2, 9., 5.); e = u + n2 * (0.6 if lanes else 7.); m = np.clip((e - s.at_[0]) / .5, 0, 1) * np.clip((s.at_[1] - e) / .5, 0, 1) * g; k = np.clip(.62 + n1 * .9 * f + n2 * .7 * f, 0, 1)[..., None]; c = s.col[1] * (1 - k) + s.col[0] * k
            if not lanes:                                          # wheel ruts
                mid = (s.at_[0] + s.at_[1]) / 2
                for off in (-7, 7): rt = np.exp(-((u - mid - off + n2 * 2) / 1.5) ** 2)[..., None] * .35; c = c * (1 - rt) + s.col[1] * .75 * rt
            for l in s.lanes: w = np.clip((.26 + T * .0009 - np.abs(u - l)) / (.05 + T * .001), 0, 1)[..., None] * .92; c = c * (1 - w) + rgb("#fbf3e0") * w
            if s.line is not None: v = X_ if s.road == "x" else Z_; w = np.clip((.55 - np.abs(v - s.line)) / .08, 0, 1)[..., None] * .95; c = c * (1 - w) + rgb("#fffaf0") * w
            edge = np.exp(-(np.minimum(np.abs(e - s.at_[0]), np.abs(e - s.at_[1])) / .45) ** 2)[..., None] * m[..., None] * .55; c = c * (1 - edge) + rgb("#5a3a2a") * edge; im = im * (1 - m[..., None]) + np.clip(c, 0, 255) / 255 * m[..., None]
        if s.stand: im = s.stands(im, cam, t, mood, coc, energy)
        return np.clip(im, 0, 1)
    def woods(s, im, cam, coc):
        """Round leafy trees along the horizon."""
        for x, z, h, sd in sorted(s.oaks, key=lambda q: q[1]):
            c = cam.proj(np.array([[x, GROUND, z]]))[0]; k = cam.f / max(c[2], 1) * h * 1.15
            if c[2] < 60 or not -k < c[0] < W + k: continue
            r = np.random.default_rng(sd); x0, x1, y0, y1 = int(max(0, c[0] - 1.1 * k)), int(min(W, c[0] + 1.1 * k)), int(max(0, c[1] - 1.5 * k)), int(min(H, c[1] + .08 * k))
            if x1 - x0 < 4 or y1 - y0 < 4: continue
            Rg = im[y0:y1, x0:x1]; b = max(1., coc(c[2]) * .5); hz = rgb("#a9d3cf") / 255
            def lay(col, f): m = np.zeros((y1 - y0, x1 - x0), np.float32); f(m); m = cv2.GaussianBlur(m, (0, 0), b)[..., None]; Rg[:] = Rg * (1 - m) + (rgb(col) / 255 * .72 + hz * .28) * m
            P = [(r.uniform(-.55, .55), r.uniform(.55, 1.12), r.uniform(.24, .40)) for _ in range(11)]; at = lambda dx, dy: (int(c[0] - x0 + dx * k), int(c[1] - y0 - dy * k)); lay("#6a4a34", lambda m: cv2.line(m, at(0, 0), at(0, .7), 1., max(2, int(.09 * k)), cv2.LINE_AA)); lay(("#3f7a3c", "#4c8a3e", "#3a6f48")[sd % 3], lambda m: [cv2.circle(m, at(a, e), int(q * k), 1., -1, cv2.LINE_AA) for a, e, q in P]); lay(("#6ba646", "#83b54c", "#5f9c58")[sd % 3], lambda m: [cv2.circle(m, at(a - .07, e + .09), int(q * k * .62), 1., -1, cv2.LINE_AA) for a, e, q in P])
        return im
    def clouds(s, im, cam, t):
        for az, el, sz, sd in s.cls:
            c = cam.proj((cam.pos + 900 * np.array([math.sin(az + t * .006) * math.cos(el), math.sin(el), -math.cos(az + t * .006) * math.cos(el)]))[None])[0]; k = cam.f * .085 * sz
            if c[2] < 1 or not -2.4 * k < c[0] < W + 2.4 * k or c[1] > H + k: continue
            r = np.random.default_rng(sd); x0, x1, y0, y1 = int(max(0, c[0] - 2.5 * k)), int(min(W, c[0] + 2.5 * k)), int(max(0, c[1] - 1.7 * k)), int(min(H, c[1] + .9 * k))
            if x1 - x0 < 4 or y1 - y0 < 4: continue
            m, hi = np.zeros((y1 - y0, x1 - x0), np.float32), np.zeros((y1 - y0, x1 - x0), np.float32); blobs = [(q, -.42 * (1 - abs(q) / 1.9) * r.uniform(.6, 1.3), r.uniform(.42, .72) * (1.15 - abs(q) / 2.6)) for q in np.linspace(-1.6, 1.6, 7)]
            for q, y, a in blobs: cv2.circle(m, (int(c[0] - x0 + q * k), int(c[1] - y0 + y * k)), int(a * k), 1., -1, cv2.LINE_AA); cv2.circle(hi, (int(c[0] - x0 + q * k - .06 * k), int(c[1] - y0 + y * k - .13 * k)), int(a * k * .92), 1., -1, cv2.LINE_AA)
            cut = max(0, int(c[1] - y0 + .30 * k)); m[cut:] = 0; m = cv2.GaussianBlur(m, (0, 0), max(1.2, .012 * k))[..., None]; hi = cv2.GaussianBlur(hi, (0, 0), max(1.2, .03 * k))[..., None]; Rg = im[y0:y1, x0:x1]; col = rgb("#bfe0ef") / 255 * (1 - hi) + rgb("#fffdf5") / 255 * hi; hz = np.clip((c[1] + k * .3 - np.arange(y0, y1)) / (1.), 0, 1); Rg[:] = Rg * (1 - m * .95) + col * m * .95
        return im
    def stands(s, im, cam, t, mood, coc, energy=1.):
        z0, rows = s.stand; L, A = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); bw = 44.; zf = lambda x: z0 + 55 * (x / 230) ** 2; rn = np.random.default_rng(4)
        for r_ in range(rows - 1, -1, -1):
            y = G + 11 + r_ * 6.6; dz = -7.5 * r_ - 2.5
            for i in range(-6, 6):
                x0, x1 = i * bw + (r_ % 2) * 9, (i + 1) * bw + (r_ % 2) * 9; za, zb = zf(x0) + dz, zf(x1) + dz; sd = (i * 7 + r_ * 5) % 9; ph = rnd(np.array([i * 3.1 + r_ * 1.7]))[0]; b = abs(math.sin(math.pi * (t * (2.1 if mood == "cheer" else 1.1) + ph))) if mood != "calm" else .25 * math.sin(2 * math.pi * (t * .5 + ph)); up = mood != "calm" and math.sin(2 * math.pi * (t * 1.05 + ph)) > -.35; hop = b * (1.9 if mood == "cheer" else .8) * energy; c, a = strip(sd, mood, up); w2 = bw * TH / TW
                warp_in(L, A, cam, [(x0, y - 7 + hop, za), (x1, y - 7 + hop, zb), (x1, y - 7 + hop + w2, zb), (x0, y - 7 + hop + w2, za)], c, a, 1. - .035 * r_)
                c, a = step_tex(); warp_in(L, A, cam, [(i * bw, y - 6.6, zf(i * bw) + dz + 5), ((i + 1) * bw, y - 6.6, zf((i + 1) * bw) + dz + 5), ((i + 1) * bw, y - 3.2, zf((i + 1) * bw) + dz + 5), (i * bw, y - 3.2, zf(i * bw) + dz + 5)], c, a)
        for i in range(-6, 6): c, a = wall_tex(); warp_in(L, A, cam, [(i * bw, G - .3, zf(i * bw) + 4), ((i + 1) * bw, G - .3, zf((i + 1) * bw) + 4), ((i + 1) * bw, G + 9.2, zf((i + 1) * bw) + 4), (i * bw, G + 9.2, zf(i * bw) + 4)], c, a)
        b = max(.7, coc(abs(cam.pos[2] - z0)) * .55); L = cv2.GaussianBlur(L, (0, 0), b); A = cv2.GaussianBlur(A, (0, 0), b)[..., None]; hz = rgb("#cfe6ea") / 255; return im * (1 - A) + (L * .90 + hz * .10 * A)
LANES = (-20., -11., -2., 7., 16.)
def stadium(line=None): return once(("stadium", line), lambda: Ground(DAYS, at=(-26, 24), col=(TRACKC, TRACKD), lanes=LANES, stand=(-78, 7), seed=21, line=line))
def lanes_z(line=None): return once(("lanes_z", line), lambda: Ground(DAYS, road="z", at=(-24, 24), col=(TRACKC, TRACKD), lanes=(-20, -10, 0, 10, 20), stand=(-150, 9), seed=22, line=line))
def road(pal=HOTS, key="road", trees=22): return once(key, lambda: Ground(pal, at=(-22, 40), seed=23, trees=trees, bushes=260, keep=lambda x, z: -190 < z < -27))
def road_z(pal=HOTS, key="road_z", trees=22): return once(key, lambda: Ground(pal, road="z", at=(-15, 15), seed=24, trees=trees, bushes=420, keep=lambda x, z: abs(x) > 20 and z < -8))
def sick(): return road(SICK, "sick")
def sick_z(): return road_z(SICK, "sick_z")
def meadow(): return once("meadow", lambda: Ground(DAYS, at=(500, 501), seed=25, trees=26, bushes=320, keep=lambda x, z: z < -40))
