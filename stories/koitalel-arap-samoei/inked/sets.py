"""Where it happens: the Nandi hills by day, dusk, night and rain; the captain's tent."""
import functools
from inkedkit import *
from inkedkit.bg import noise, lookup, raster_solids

DAY = dict(sky=[(-.02, "#f3efd8"), (.08, "#dbe8df"), (.22, "#b0d3dc"), (.50, "#7fb3cf"), (1.0, "#5590ba")], ridge="#7ba08f", ridge2="#9dbaa6", far="#b9c96f", mid="#7aa24a", near="#456f3f", shade="#27493f", bush="#2f6540", bushl="#93bd5e", tree="#3a6547", sun="#fff7d6", h1="#a9c3b8", h2="#7fa694", h3="#5a8a6a", mist="#eef0dc")
MORN = dict(sky=[(-.02, "#ffe9c4"), (.08, "#fbd9b0"), (.22, "#e6cdbf"), (.48, "#a9bfd2"), (1.0, "#6f9cc4")], ridge="#93a79a", ridge2="#b7bda6", far="#cfcf7c", mid="#8aa04a", near="#4d6a3c", shade="#2c4544", bush="#39613f", bushl="#a8b85c", tree="#46654a", sun="#fff0c8", h1="#c9c4b4", h2="#98a99c", h3="#6d8b6c", mist="#fbeccd")
DUSK_ = dict(sky=[(-.02, "#f9b06a"), (.08, "#ee8a5a"), (.22, "#c86470"), (.48, "#7d4f7c"), (1.0, "#3f3a68")], ridge="#7a5a78", ridge2="#a86f74", far="#c98d52", mid="#7f6a45", near="#43404a", shade="#262844", bush="#34424a", bushl="#8b7a5a", tree="#3b3d50", sun="#ffd79a", h1="#b9707a", h2="#805a7c", h3="#54486c", mist="#f3a876")
NIGHT_ = dict(sky=[(-.02, "#3f5488"), (.08, "#33457a"), (.22, "#26335f"), (.48, "#182145"), (1.0, "#0d1230")], ridge="#223056", ridge2="#2c3d69", far="#33507a", mid="#23405c", near="#142840", shade="#0b1226", bush="#10233a", bushl="#2f5570", tree="#122138", sun="#fff3cf", h1="#2f4272", h2="#243560", h3="#1a284c", mist="#4c6296")
RAIN_ = dict(sky=[(-.02, "#a9b3b8"), (.08, "#8d9aa6"), (.22, "#6b7a8c"), (.48, "#4b586e"), (1.0, "#313a52")], ridge="#5c6e74", ridge2="#7a8a8c", far="#7f8f72", mid="#566d50", near="#30453f", shade="#1c2b33", bush="#274239", bushl="#66805c", tree="#2b4240", sun="#e6eef2", h1="#8796a0", h2="#647783", h3="#475e66", mist="#b9c3c6")

class Hills(Plain):
    """The kit's plain with rounded green hills behind it, mist lying between them, and round-headed trees."""
    def __init__(s, pal, seed=1, hill=1., mist=.7, woods=26, **k):
        super().__init__(pal, seed=seed, trees=0, **dict(dict(ridge=.6), **k)); s.hk, s.mist = hill, mist; s.hn = [noise((1, 2048), c, seed + 20 + i, 2)[0] for i, c in enumerate((620, 420, 300))]; r = np.random.default_rng(seed + 9); s.wd = [(r.uniform(-300, 300), r.uniform(-620, -120), r.uniform(16, 34), int(r.integers(0, 12)), r.random()) for _ in range(woods)]
    def _sky(s, el, az, p, t):
        im = super()._sky(el, az, p, t); mi = np.array(bgr(s.pal["mist"]), np.float32)
        for i, (nm, hgt, base) in enumerate((("h1", .150, .055), ("h2", .105, .030), ("h3", .062, .012))):
            u = ((az / (2 * np.pi) + .5) * (3 + i) % 1) * 2048; prof = (np.interp(u, np.arange(2048), np.r_[s.hn[i][:-1], s.hn[i][0]]) * hgt + base) * s.hk; prof = prof + .0022 * np.sin(az * 310 + i) * np.sin(az * 97) * (i + 1); m = np.clip((prof - el) / .0028, 0, 1)[..., None]; col = np.array(bgr(s.pal[nm]), np.float32); fade = np.clip(1 - (el / np.maximum(prof, 1e-3)), 0, 1); low = np.clip(fade * 1.15 - .12, 0, 1)[..., None] * s.mist
            c = col + ((s._c2 - .5) * 16)[..., None] + (np.clip((el - prof * .8) / (prof * .2 + 1e-4), 0, 1) * 10)[..., None]; im = im * (1 - m) + (c * (1 - low) + mi * low) * m
        return im
    def render(s, cam, focus=26., blur=1., t=0., turn=0.):
        im = super().render(cam, focus, blur, t, turn) * 255; ct, st = math.cos(turn), math.sin(turn); hz = np.array(bgr(s.pal["mist"]), np.float32)
        P = [(x * ct + z * st, -x * st + z * ct, h, i, q) for x, z, h, i, q in s.wd]
        for x, z, h, i, q in sorted(P, key=lambda v: float(np.dot(np.array([v[0], G_, v[1]]) - cam.pos, cam.R[2])), reverse=True):
            c0 = cam.proj(np.array([[x, G_, z]]))[0]
            if c0[2] < 90: continue
            k = cam.f / c0[2] * h; far = min(.75, c0[2] / 800 * s.mist); tree(im, c0, k, i, np.array(bgr(s.pal["tree"]), np.float32) * (1 - far) + hz * far, np.array(bgr(s.pal["bushl"]), np.float32) * (1 - far) + hz * far, max(.8, blur * 26 * abs(1 / c0[2] - 1 / focus) * focus / 6 * .6), q < .5)
        return np.clip(im, 0, 255) / 255
G_ = GROUND
@functools.lru_cache(None)
def _tree(i):
    """One round-headed forest tree: value and alpha."""
    r = np.random.default_rng(700 + i); w, h = 260, 300; a = np.zeros((h, w), np.float32); v = np.zeros((h, w), np.float32); cv2.line(a, (130, 296), (130 + int(r.integers(-14, 14)), 150), 1., 13, cv2.LINE_AA)
    L = [(130 + r.normal(0, 34), 110 + r.normal(0, 24), r.uniform(34, 56)) for _ in range(9)]
    for x, y, q in L: cv2.ellipse(a, ((float(x), float(y)), (float(2 * q), float(1.5 * q)), 0.), 1., -1, cv2.LINE_AA)
    for _ in range(420):
        x, y, q = L[int(r.integers(0, 9))]; an = r.uniform(0, 6.28); d = q * math.sqrt(r.random()); X_, Y_ = x + math.cos(an) * d, y + .72 * math.sin(an) * d; lit = np.clip(.5 - (Y_ - y) / (1.4 * q) - .25 * (X_ - x) / q + r.normal(0, .15), 0, 1); cv2.ellipse(v, ((float(X_), float(Y_)), (float(r.uniform(8, 20)), float(r.uniform(4, 9))), float(r.normal(0, 25))), float(lit), -1, cv2.LINE_AA)
    return v, a
def tree(im, c0, hpx, i, ca, cb, b, fl):
    v, a = _tree(i); v, a = (v[:, ::-1], a[:, ::-1]) if fl else (v, a); hh = max(4, int(hpx)); ww = max(4, int(hpx * 260 / 300)); pad = int(b * 3) + 2; x0, y0 = int(c0[0] - ww / 2) - pad, int(c0[1] - hh) - pad
    if x0 > W or y0 > H or x0 + ww + 2 * pad < 0 or y0 + hh + 2 * pad < 0 or hh > 3000: return
    v2, a2 = cv2.resize(v, (ww, hh), interpolation=cv2.INTER_AREA), cv2.resize(a, (ww, hh), interpolation=cv2.INTER_AREA); v2, a2 = (cv2.GaussianBlur(cv2.copyMakeBorder(q, pad, pad, pad, pad, cv2.BORDER_CONSTANT), (0, 0), b) for q in (v2 * a2, a2)); v2 = v2 / np.maximum(a2, 1e-3); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + a2.shape[1]), min(H, y0 + a2.shape[0])
    if X1 <= X0 or Y1 <= Y0: return
    v3, a3 = v2[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None], a2[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]; R_ = im[Y0:Y1, X0:X1]; R_[:] = R_ * (1 - a3 * .95) + (ca * (1 - v3 * .7) + cb * v3 * .7) * a3 * .95
_made = {}
def once(name, make):
    if name not in _made: _made[name] = make()
    return _made[name]
def hills(mood="day", **k):
    """'day', 'morn', 'dusk', 'night' or 'rain'. Extra settings make their own version."""
    pal, d = {"day": (DAY, dict(sun_az=(.5, .45), mist=.55)), "morn": (MORN, dict(sun_az=(-.35, .20), mist=.85)), "dusk": (DUSK_, dict(sun_az=(-.18, .075), mist=.55)), "night": (NIGHT_, dict(stars=True, moon=(.22, .42), mist=.45)), "rain": (RAIN_, dict(mist=.95))}[mood]; q = dict(dict(seed=31, bushes=420, keep=lambda x, z: z < -26 or abs(x) > 26), **d); q.update(k); return once((mood, tuple(sorted((a, id(b) if callable(b) else str(b)) for a, b in k.items()))), lambda: Hills(pal, **q))

# ---------------------------------------------------------------- the captain's tent
class Tent:
    """Inside a ridge tent at night, lit by one lamp. Lamp: a point; the wall behind is at z = -zb."""
    def __init__(s, lamp=(5., 2.6, 3.), zb=24., w=30., wall=13., top=30.): s.lamp = np.array(lamp, float); s.t = 0.; s.sol = s._build(zb, w, wall, top)
    def light(s, w_, n): d = s.lamp + [0, .8, 0] - w_; r = np.linalg.norm(d, axis=1); fl = 1 + .05 * math.sin(s.t * 15) + .04 * math.sin(s.t * 27 + 1); return np.clip(2.0 * fl * (np.abs(np.einsum("ij,ij->i", n, d)) / r * .7 + .3) / (1 + (r / 13.) ** 2), 0, 1.2)
    def _build(s, zb, w, wall, top):
        tx, tx2 = dabs(81, 4200, 1024, 20, 90, .22), dabs(82, 2600, 1024, 50, 190, .30); W_, C_ = np.array(bgr("#ffb45e"), np.float32) / 255, np.array(bgr("#39406e"), np.float32) / 255; base = np.array(bgr("#d8bf8c"), np.float32)
        def tint(c, l): q = np.clip(l * 1.05, 0, 1)[:, None]; q = q * q * (3 - 2 * q); return c * (C_ * .62 * (1 - q) + (W_ * .65 + .42) * q)
        def canvas(a, p, n): u, v = a[:, 0], a[:, 1]; t = lookup(tx, u * 26, v * 20) - .5; t2 = lookup(tx2, u * 13 + 77, v * 9) - .5; c = base + (t * 26 + t2 * 34)[:, None]; k = np.abs((u / 7.5) % 1 - .5) * 7.5; c[k < .16] *= .62; f = .10 * np.sin(u * .9 + .5 * np.sin(v * .3)); return tint(c, s.light(p, n) * (1 + f))
        def floor(a, p, n): t = lookup(tx, p[:, 0] * 30, p[:, 2] * 26) - .5; return tint(np.array(bgr("#8a6a4c"), np.float32) + (t * 40)[:, None], s.light(p, np.tile([0, 1., 0], (len(p), 1))) * .8)
        def quad(P, uv, f, n=10):
            P, uv = np.asarray(P, float), np.asarray(uv, float); g = np.linspace(0, 1, n); bl = lambda q: np.array([(q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v for v in g for u in g]); return Solid(bl(P), tris([[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(n - 1) for i in range(n - 1)]), bl(uv), f)
        g = GROUND; o = [quad([(-w, g, 24), (w, g, 24), (w, g, -zb), (-w, g, -zb)], [(0, 0)] * 4, floor), quad([(-w, g, -zb), (w, g, -zb), (w, g + wall, -zb), (-w, g + wall, -zb)], [(-w, 0), (w, 0), (w, wall), (-w, wall)], canvas), quad([(-w, g + wall, -zb), (w, g + wall, -zb), (0.1, g + top, -zb), (-.1, g + top, -zb)], [(-w, wall), (w, wall), (0, top), (0, top)], canvas)]
        for sg in (-1, 1): o += [quad([(sg * w, g, 24), (sg * w, g, -zb), (sg * w, g + wall, -zb), (sg * w, g + wall, 24)], [(0, 0), (48, 0), (48, wall), (0, wall)], canvas), quad([(sg * w, g + wall, 24), (sg * w, g + wall, -zb), (0, g + top, -zb), (0, g + top, 24)], [(0, 0), (48, 0), (48, w), (0, w)], canvas)]
        return o
    def render(s, cam, focus=20., blur=1., t=0.):
        s.t = t; im, m, zb = raster_solids(cam, s.sol, .5); im = np.where(m[..., None], im, 14.); im = cv2.GaussianBlur(im.astype(np.float32), (0, 0), max(.6, 2.6 * blur)); im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC) / 255, 0, 1); q = cam.proj(s.lamp[None])[0]
        if q[2] > 1: yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; rr = cam.f / q[2] * 8.; g = np.exp(-(((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / rr ** 2)) * .30; im = np.clip(im + cv2.resize(g, (W, H))[..., None] * np.array(bgr("#ffb45e"), np.float32) / 255, 0, 1)
        return im

# ---------------------------------------------------------------- weather, as in Wanjiru
def _rng(n, seed): return np.random.default_rng(seed).random((n, 6))
def rain(im, t, amt=1., slant=.13, seed=1, near=True, col=(.96, .93, .88)):
    """Falling streaks in three depths, over the finished picture."""
    lay = np.zeros((H, W), np.float32)
    for n, ln, sp, th, al, sd in ((230, 70, 2300, 1, .34, 1), (90, 150, 3300, 2, .42, 2), (16 * near, 330, 4600, 5, .26, 3)):
        for u in _rng(int(n * amt), seed * 10 + sd): y = (u[0] * (H + 500) + t * sp * (.85 + .3 * u[1])) % (H + 500) - 250; x = u[2] * (W + 400) - 200 - (y - H / 2) * slant; l = ln * (.6 + .8 * u[3]); cv2.line(lay, (int((x + slant * l / 2) * 8), int((y - l / 2) * 8)), (int((x - slant * l / 2) * 8), int((y + l / 2) * 8)), float(al * (.5 + .5 * u[4])), th, cv2.LINE_AA, 3)
    a = cv2.GaussianBlur(lay, (0, 0), .8)[..., None]; return im * (1 - a) + np.array(col, np.float32) * a
def drifting(im, cam, t, col, amt=.6, y0=0., h=5., z=(-60, 10), seed=3, n=26, speed=2.5):
    """Banks of low mist sliding past."""
    m = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); zz = z[0] + (z[1] - z[0]) * u[0]; x = ((u[1] * 160 + t * speed * (1 + u[2])) % 160) - 80; q = cam.proj(np.array([[x, GROUND + y0 + h * .5 * u[3], zz]]))[0]
        if q[2] < 5: continue
        k = cam.f / q[2] / 4; cv2.ellipse(m, ((float(q[0] / 4), float(q[1] / 4)), (float(k * 30 * (.6 + u[4])), float(k * h * .8)), 0.), float(.34), -1, cv2.LINE_AA)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 14), 0, 1); m = cv2.resize(m, (W, H))[..., None] * amt; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
