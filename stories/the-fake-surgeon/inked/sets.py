"""Where it happens: painted rooms with real corners (sick bay, cabin, wardroom, radio room, navy office, clinic, kitchen), and the open air (deck, sea, border).
1 unit = 10 cm. A room is a box; each wall is a painted sheet, and the holes in it (portholes, windows, doors) show the world outside."""
from inkedkit import *
from inkedkit.bg import noise, dabs
from inkedkit.mh import euler
from inkedkit.ink3d import Mesh
from cast import *
G = GROUND
rgb = lambda h: np.array(bgr(h), np.float32)
SKY = [(-.02, "#dff1f4"), (.05, "#c4e6f2"), (.16, "#8fd0ee"), (.34, "#54aee6"), (.62, "#2f8bd8"), (1.0, "#1f6fc2")]
DAWN_ = [(-.02, "#ffe6a8"), (.06, "#ffc98a"), (.18, "#f6a58c"), (.36, "#b99ac4"), (.62, "#7f9ad2"), (1.0, "#5b82c2")]
NIGHT_ = [(-.02, "#3f5596"), (.06, "#34487f"), (.2, "#263568"), (.45, "#1a2450"), (1.0, "#0e1330")]
SNOWY = [(-.02, "#eef4f6"), (.08, "#dcebf4"), (.25, "#b4d6ee"), (.5, "#86bfe8"), (1.0, "#5aa3dc")]
def roll_(t, k=1.): """How far the ship leans at time t (radians)."""; return k * (.034 * math.sin(t * 1.55) + .012 * math.sin(t * 2.7 + 1))

# ---------------------------------------------------------------- a painted sheet, measured in units from its bottom left corner
FONT = cv2.FONT_HERSHEY_DUPLEX
class Tex:
    def __init__(s, w, h, base, px=26, seed=1, grain=16):
        s.w, s.h, s.px = w, h, px; s.im = np.full((int(h * px), int(w * px), 3), rgb(base), np.float32); s.al = np.ones(s.im.shape[:2], np.float32); s.seed, s.grain = seed, grain
    def q(s, P): P = np.asarray(P, float); return np.round(np.c_[P[:, 0] * s.px, (s.h - P[:, 1]) * s.px] * 16).astype(np.int32)
    def poly(s, P, col=None, ink=.11, line="#241c28", closed=True):
        Q = s.q(P)
        if col: cv2.fillPoly(s.im, [Q], [float(v) for v in rgb(col)], cv2.LINE_AA, 4)
        if ink: cv2.polylines(s.im, [Q], closed, [float(v) for v in rgb(line)], max(1, int(round(ink * s.px))), cv2.LINE_AA, 4)
        return s
    def rect(s, x, y, w, h, col=None, ink=.11, r=0., **k):
        if r: t = np.linspace(0, np.pi / 2, 7); P = [(cx + r * math.cos(a + q), cy + r * math.sin(a + q)) for cx, cy, a in ((x + w - r, y + h - r, 0), (x + r, y + h - r, np.pi / 2), (x + r, y + r, np.pi), (x + w - r, y + r, 1.5 * np.pi)) for q in t]
        else: P = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        return s.poly(P, col, ink, **k)
    def oval(s, x, y, a, b=None, col=None, ink=.11, **k): t = np.linspace(0, 2 * np.pi, 48, endpoint=False); return s.poly(np.c_[x + a * np.cos(t), y + (b or a) * np.sin(t)], col, ink, **k)
    def line(s, P, w=.1, col="#241c28"): return s.poly(P, None, w, col, closed=False)
    def text(s, x, y, msg, size, col="#241c28", weight=.16, wide=None):
        """size: height of a capital in units; x, y: the middle."""
        k = size * s.px / 21.; th = max(1, int(weight * size * s.px)); (w, h), _ = cv2.getTextSize(msg, FONT, k, th); lay = np.zeros(s.im.shape[:2], np.uint8); cv2.putText(lay, msg, (int(x * s.px - w / 2), int((s.h - y) * s.px + h / 2)), FONT, k, 255, th, cv2.LINE_AA); a = lay[..., None] / 255.; s.im = (s.im * (1 - a) + rgb(col) * a).astype(np.float32); return s
    def hole(s, P): m = np.zeros(s.al.shape, np.uint8); cv2.fillPoly(m, [s.q(P)], 255, cv2.LINE_AA, 4); s.al *= 1 - m / 255.; return s
    def port(s, x, y, r=2.3, rim="#c9a04a", rim2="#8a6426"):
        """A brass porthole."""
        s.oval(x, y, r + .75, col=rim2); s.oval(x, y + .06, r + .58, col=rim, ink=0); s.oval(x, y, r, ink=.13); t = np.linspace(0, 2 * np.pi, 48, endpoint=False); s.hole(np.c_[x + (r - .05) * np.cos(t), y + (r - .05) * np.sin(t)])
        for i in range(8): a = i * np.pi / 4 + .39; s.oval(x + (r + .36) * math.cos(a), y + (r + .36) * math.sin(a), .13, col="#f0cf80", ink=.05)
        return s
    def pipe(s, P, w, col, dark):
        s.line(P, w + .22); s.line(P, w, dark); s.line(np.asarray(P, float) + [0, w * .16], w * .62, col); return s
    def done(s, edge=.16, blur=.7):
        h, w = s.im.shape[:2]; n = np.tile(dabs(s.seed, 4200, 1024, 24, 110, .3), (h // 1024 + 1, w // 1024 + 1))[:h, :w]; n2 = noise((h, w), 200, s.seed + 5, 3); s.im += ((n - .5) * s.grain + (n2 - .5) * s.grain * .9)[..., None]
        if edge: cv2.rectangle(s.im, (0, 0), (w - 1, h - 1), [float(v) for v in rgb("#241c28")], int(edge * s.px * 2))
        s.im = np.clip(cv2.GaussianBlur(s.im, (0, 0), blur), 0, 255) / 255; return s

# ---------------------------------------------------------------- the world outside
def sky_col(stops, el): return np.stack([np.interp(el, [q for q, _ in stops], [bgr(c)[k] / 255. for _, c in stops]) for k in range(3)], -1).astype(np.float32)
@functools.lru_cache(None)
def clouds(seed=3):
    """A strip of flat, fat cartoon clouds, once round the horizon: value and alpha."""
    r = np.random.default_rng(seed); K = 8 / 3; h, w = 1120, 8192; a, v = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for i in range(13):
        x, y, k = (i + r.uniform(.1, .9)) * w / 13, r.uniform(400, 930), r.uniform(.55, 1.15) * K
        for j in range(7):
            u = (j - 3) / 3; R = k * 62 * (1.05 - .55 * abs(u)) * r.uniform(.8, 1.15); cx = x + u * 118 * k
            for ox in (-w, 0, w): cv2.circle(a, (int(cx + ox), int(y - R * .45)), int(R), 1., -1, cv2.LINE_AA); cv2.circle(v, (int(cx + ox - 9 * k), int(y - R * .45 - 13 * k)), int(R * .94), 1., -1, cv2.LINE_AA)
        a[int(y):, max(0, int(x - 220 * k)):int(x + 220 * k)] *= 0
    return cv2.GaussianBlur(v, (0, 0), 2.), cv2.GaussianBlur(a, (0, 0), 1.4)
@functools.lru_cache(None)
def pines(seed=5):
    """A strip of snowy pines and hills, once round."""
    r = np.random.default_rng(seed); h, w, K = 340, 4096, 2.5; im = np.zeros((int(h * K), int(w * K), 4), np.float32)
    def ply(P, c, ink=2): Q = np.round(np.asarray(P, float) * 16 * K).astype(np.int32); C_ = (*[float(v) / 255 for v in rgb(c)], 1.); cv2.fillPoly(im, [Q], C_, cv2.LINE_AA, 4); ink and cv2.polylines(im, [Q], True, (.18, .13, .14, 1.), ink * 3, cv2.LINE_AA, 4)
    x = np.arange(0, w + 8, 8); y = 190 - 60 * np.interp(x % w, np.arange(0, w, 256), r.random(16)) - 20 * np.sin(x / w * 2 * np.pi * 5); ply(np.r_[np.c_[x, y], [(w, h), (0, h)]], "#a9c4dc", 0); y2 = 262 - 34 * np.sin(x / w * 2 * np.pi * 7 + 1); ply(np.r_[np.c_[x, y2], [(w, h), (0, h)]], "#e6eff5", 0)
    for i in range(120):
        cx, k = r.uniform(0, w), r.uniform(.6, 1.35); b = 300 + r.uniform(-14, 20)
        for ox in (0, -w, w):
            if not -90 < cx + ox < w + 90: continue
            c = cx + ox
            for j in range(3): t, q = b - (34 + j * 34) * k, (46 - j * 11) * k; ply([(c - q, t + 34 * k), (c, t - 26 * k), (c + q, t + 34 * k)], ["#2f6b57", "#347a62", "#3d8a6c"][j]); ply([(c - q * .5, t + 5 * k), (c, t - 26 * k), (c + q * .5, t + 5 * k), (c + q * .2, t), (c, t + 9 * k), (c - q * .24, t)], "#f7fafb", 1)
    return im
def wraps(n, az, el, lo, hi):
    h, w = n.shape[:2]; return cv2.remap(n, ((az / (2 * np.pi) + .5) * (w - 1)).astype(np.float32), ((1 - (el - lo) / (hi - lo)) * (h - 1)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
def angles(D): return np.arctan2(D[..., 1], np.hypot(D[..., 0], D[..., 2])), np.arctan2(D[..., 0], -D[..., 2])
def outside(kind, D, t, o=None, lean=1.):
    """What a ray D sees out of doors. kind: sea, night, dawn, snow, street."""
    D = D.astype(np.float32); sea = kind in ("sea", "night", "dawn")
    if sea and lean: a = roll_(t, lean); c, s_ = math.cos(a), math.sin(a); D = np.stack([D[..., 0] * c - D[..., 1] * s_, D[..., 0] * s_ + D[..., 1] * c, D[..., 2]], -1); D[..., 1] += .022 * math.sin(t * 1.25 + .7) * lean * np.hypot(D[..., 0], D[..., 2])
    el, az = angles(D); im = sky_col(dict(sea=SKY, street=SKY, night=NIGHT_, dawn=DAWN_, snow=SNOWY)[kind], el)
    if kind != "night":
        v, a = clouds(); m = wraps(a, (az + t * .006 + np.pi) % (2 * np.pi) - np.pi, el, .02, .72)[..., None]; q = wraps(v, (az + t * .006 + np.pi) % (2 * np.pi) - np.pi, el, .02, .72)[..., None]; lit, dk = (np.array((.78, .90, 1.)), np.array((.62, .60, .92))) if kind == "dawn" else (np.array((1., 1., 1.)), np.array((.95, .88, .80))); im = im * (1 - m) + (dk * (1 - q) + lit * q).astype(np.float32) * m
    else:
        st = np.random.default_rng(4); S = np.zeros((512, 2048), np.float32); [cv2.circle(S, (int(x), int(y)), 1 + int(k > .8), 1., -1, cv2.LINE_AA) for x, y, k in zip(st.uniform(0, 2048, 260), st.uniform(0, 470, 260), st.random(260))]; im = np.maximum(im, wraps(S, az, el, .05, 1.2)[..., None] * np.array((.85, .95, 1.), np.float32)); mo = np.hypot(az - .10, el - .20); im = np.where((mo < .062)[..., None], np.array((.80, .95, 1.), np.float32), im)
    if sea:
        g = el < 0; o = np.array([0, 30., 0]) if o is None else o; T = np.where(g, 40. / np.maximum(-D[..., 1], 1e-3), 0); x, z = o[0] + D[..., 0] * T, o[2] + D[..., 2] * T; d = np.hypot(x - o[0], z - o[2]); n = dabs(12, 2600, 1024, 40, 190, .16); n2 = dabs(19, 4200, 1024, 20, 90, .16)
        s1 = cv2.remap(n, ((x * 2.2 + t * 26) % 1024).astype(np.float32), ((z * 6.5 + t * 34) % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); s2 = cv2.remap(n2, ((x * 5 - t * 30) % 1024).astype(np.float32), ((z * 11 + t * 40) % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); f = np.clip(1.25 - d / 900, .0, 1)
        near, far, hi = [np.array(rgb(c) / 255) for c in dict(sea=("#1763b0", "#4aa9dc", "#e8f8fb"), night=("#141f4c", "#2d4182", "#8fa6dc"), dawn=("#3a5fa6", "#d9a094", "#ffe9b4"))[kind]]
        q = np.clip(d / 700, 0, 1)[..., None] ** .6; w = near * (1 - q) + far * q; w = w * (1 - (.32 * (s1 > .62) * f)[..., None]) + near * .55 * (.32 * (s1 > .62) * f)[..., None]; w = w * (1 - (.75 * np.clip((s2 - .86) * 14, 0, 1) * f)[..., None]) + hi * (.75 * np.clip((s2 - .86) * 14, 0, 1) * f)[..., None]; m = np.clip(-el / .003, 0, 1)[..., None]; im = im * (1 - m) + w.astype(np.float32) * m
    if kind == "snow":
        p = wraps(pines(), az, el, -.16, .30); im = im * (1 - p[..., 3:]) + p[..., :3]; im = np.where((el < -.13)[..., None], np.array((.97, .95, .92), np.float32), im)
    if kind == "street":
        b = np.floor((az + 4) * 5); h = .16 + .12 * np.abs(np.sin(b * 2.7)); m = (el < h)[..., None]; c = np.stack([.45 + .12 * np.sin(b * 1.9 + k) for k in (0, 2.1, 4.)], -1); w = ((az + 4) * 5 % 1 * 4 % 1 > .45) & ((el * 26) % 1 > .5) & (el < h - .02); im = np.where(m, np.where(w[..., None], np.array((.85, .93, .98)), c), im).astype(np.float32); im = np.where((el < -.05)[..., None], np.array((.62, .68, .72), np.float32), im)
    return im.astype(np.float32)
def flakes(im, cam, t, n=170, seed=2, wind=-3., box=(46, 40, 46), at=(0, 12, 0)):
    """Snow falling through the picture."""
    r = np.random.default_rng(seed); B = np.array(box, float); P = r.uniform(0, 1, (n, 3)) * B; v = np.array([wind, -9., 1.]) * r.uniform(.7, 1.3, (n, 1)); P = (P + v * t + np.c_[np.sin(t * 2 + P[:, 2]), np.zeros(n), np.zeros(n)]) % B - B / 2 + at; q = cam.proj(P); im = im.copy()
    for x, y, z in q:
        if z > 5 and -20 < x < W + 20 and -20 < y < H + 20: cv2.circle(im, (int(x * 8), int(y * 8)), int(max(2.2, cam.f / z * .13) * 8), (1., 1., 1.), -1, cv2.LINE_AA, 3)
    return im

def rays(cam):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx, dy = (xx + .5 - W / 2 - cam.shift[0]) / cam.f, -(yy + .5 - H / 2 - cam.shift[1]) / cam.f; R = cam.R.astype(np.float32); return dx[..., None] * R[0] + dy[..., None] * R[1] + R[2]

# ---------------------------------------------------------------- a room
class Box:
    """size: half width, height, z of the back wall, z of the front. walls: dict of Tex for back, left, right, floor, ceil, front. lamp: function t -> position of the light, or None for flat day."""
    def __init__(s, a, h, zb, zf, walls, lamp=None, out="sea", amb=(.80, .78, .74), warm=(.86, 1.02, 1.16), power=.62, reach=17., lean=1.): s.a, s.h, s.zb, s.zf, s.walls, s.lamp, s.out, s.amb, s.warm, s.pw, s.reach, s.lean = a, h, zb, zf, walls, lamp, out, np.array(amb, np.float32), np.array(warm, np.float32), power, reach, lean
    def render(s, cam, t=0., focus=24., blur=1., out=None, dark=0.):
        """out: another world for the windows. dark: 0 to 1, dims the room."""
        D = rays(cam); o = cam.pos.astype(np.float32); e = 1e-5; d = np.where(np.abs(D) < e, e, D); tx = np.where(d[..., 0] > 0, s.a - o[0], -s.a - o[0]) / d[..., 0]; ty = np.where(d[..., 1] > 0, G + s.h - o[1], G - o[1]) / d[..., 1]; tz = np.where(d[..., 2] > 0, s.zf - o[2], s.zb - o[2]) / d[..., 2]
        T = np.stack([tx, ty, tz], -1); T[T < 0] = 1e6; ax = T.argmin(-1); T = T.min(-1); P = o + D * T[..., None]; im = np.zeros((H, W, 3), np.float32); x, y, z = P[..., 0], P[..., 1] - G, P[..., 2]; L = s.zf - s.zb; hole = np.zeros((H, W), np.float32)
        for name, m, u, v in (("back", (ax == 2) & (D[..., 2] < 0), x + s.a, y), ("front", (ax == 2) & (D[..., 2] > 0), s.a - x, y), ("left", (ax == 0) & (D[..., 0] < 0), s.zf - z, y), ("right", (ax == 0) & (D[..., 0] > 0), z - s.zb, y), ("floor", (ax == 1) & (D[..., 1] < 0), x + s.a, s.zf - z), ("ceil", (ax == 1) & (D[..., 1] > 0), x + s.a, z - s.zb)):
            if not m.any(): continue
            q = s.walls.get(name) or s.walls["left"]; ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]; b = np.s_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; mu, mv = (u[b] * q.px).astype(np.float32), ((q.h - v[b]) * q.px).astype(np.float32); c = cv2.remap(q.im, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); al = cv2.remap(q.al, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); mm = m[b]; im[b][mm] = c[mm]; hole[b][mm] = 1 - al[mm]
        # soft shade in the corners, then the pool of light
        k = np.minimum.reduce([np.where(ax == 0, 9e3, s.a - np.abs(x)), np.where(ax == 1, 9e3, np.minimum(y, s.h - y)), np.where(ax == 2, 9e3, np.minimum(z - s.zb, s.zf - z))]); ao = 1 - .26 * np.exp(-np.maximum(k, 0) / 2.4)
        if s.lamp:
            lp = np.asarray(s.lamp(t), np.float32); r = np.linalg.norm(P - lp, axis=-1); f = 1 / (1 + (r / s.reach) ** 2); f = np.where((y + G > lp[1] + .6), f * .35, f); f = .55 * f + .45 * np.clip((f - .42) * 7, 0, 1) * .62; lit = s.amb + s.warm * (s.pw * f)[..., None]
        else: lit = np.ones(3, np.float32) * np.where(ax == 0, .93, 1.)[..., None]
        im = im * (lit * ao[..., None] * (1 - .62 * dark))
        if dark: im = im * (1 - np.array((-.10, .06, .16), np.float32) * dark)
        if hole.max() > 0: w = outside(out or s.out, D, t, o + [0, 30, 0], s.lean); im = im * (1 - hole[..., None]) + w * hole[..., None]
        im = np.clip(im, 0, 1).astype(np.float32); dist = T * np.linalg.norm(D, axis=-1); b = blur * 22 * np.abs(1 / np.maximum(dist, 4) - 1 / focus) * focus / 7; bm = float(np.percentile(b, 80))
        if bm > .7: so = cv2.GaussianBlur(cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), bm / 2); so = cv2.resize(so, (W, H), interpolation=cv2.INTER_LINEAR); w = np.clip(b / bm, 0, 1)[..., None].astype(np.float32); im = im * (1 - w) + so * w
        return im
_made = {}
def once(name, make):
    if name not in _made: _made[name] = make()
    return _made[name]

# ---------------------------------------------------------------- solid furniture
for n, c in dict(paintw="#eef0e4", paintw_d="#b7c0b4", sheet="#fbf8ee", sheet_d="#c8d2d8", steel="#b3c2cf", steel_d="#6b7c90", hull="#8d9bab", hull_d="#5f6d80", hull_l="#aebac6", redp="#c9352f", redp_d="#8c1f24", woodl="#c98a4e", woodl_d="#8a5630", woodk="#7a4526", woodk_d="#4d2a18", blank="#5b7fb0", blank_d="#3a5583", foam="#f4fbfd", brassc="#e3aa3c", brass_l="#f3cf78", lampg="#2f7a5c", lampg_d="#1c4f3e", bulb="#fff6c8", glowc="#ffeaa0", yell="#f2c230", tyre="#33303c", leath="#8a4a34", leath_d="#5a2c22", rail_="#eef2f4", check="#d8433a").items(): colour(n, c)
def box(c, s, col, R=np.eye(3), taper=1., top=None, name="prop"):
    """A block with square edges. c: middle of its underside; s: width, height, depth. taper: size of the top against the bottom."""
    w, h, d = np.asarray(s, float) / [2, 1, 2]; B = np.array([(-w, 0, -d), (w, 0, -d), (w, 0, d), (-w, 0, d)]); K = B * [taper, 1, taper] + [0, h, 0]; V = []; T = []; M = []
    for f, m in (([B[3], B[2], K[2], K[3]], col), ([B[1], B[0], K[0], K[1]], col), ([B[2], B[1], K[1], K[2]], col), ([B[0], B[3], K[3], K[0]], col), ([K[3], K[2], K[1], K[0]], top or col), ([B[0], B[1], B[2], B[3]], col)): i = len(V); f = np.array(f); nu, nv = (int(np.clip(np.linalg.norm(f[q] - f[0]) / 1.1, 1, 26)) for q in (1, 3)); V += [(f[0] * (1 - u) + f[1] * u) * (1 - v) + (f[3] * (1 - u) + f[2] * u) * v for v in np.linspace(0, 1, nv + 1) for u in np.linspace(0, 1, nu + 1)]; q = [i + b * (nu + 1) + a for b in range(nv) for a in range(nu)]; T += [t for k in q for t in ([k, k + 1, k + nu + 2], [k, k + nu + 2, k + nu + 1])]; M += [ID[m]] * (2 * len(q))
    return Mesh(np.array(V) @ np.asarray(R).T + np.asarray(c, float), np.array(T), np.array(M), name)
def rod(a, b, r=.2, col="steel", name="prop", n=10): a, b = np.asarray(a, float), np.asarray(b, float); return tube([a + (b - a) * u for u in np.linspace(0, 1, int(np.clip(np.linalg.norm(b - a) / 1.1, 1, 40)) + 1)], r, col, name, n)
def lamp_at(t, top=(0., 15.7, 1.), L=6.2, k=1.):
    """The hanging lamp swings with the ship. Returns the bulb's place and how it hangs."""
    a = k * (.17 * math.sin(t * 1.9 + .4) + .04 * math.sin(t * 3.1)); d = np.array([math.sin(a), -math.cos(a), .10 * k * math.sin(t * 1.4)]); d = d / np.linalg.norm(d); return np.asarray(top, float) + d * L, d
def lamp(t, top=(0., 15.7, 1.), L=6.2, k=1., size=1.):
    p, d = lamp_at(t, top, L, k); y = -d; x = nrm(np.cross(y, Z)); R = np.stack([x, y, np.cross(x, y)], 1); prof = lambda P, c, n: Mesh(*(lambda m: (m.V @ R.T * size + p, m.T, m.mat, n))(lathe(P, c, (0, 0, 0), n, 34)))
    return Obj([tube([np.asarray(top, float), p + y * 2.2 * size], .09, "ink_b", "ring", 7), prof([(2.7, .35), (2.75, .55), (1.5, 1.6), (.55, 2.05), (.5, 2.5), (0, 2.6)], "lampg", "horn"), prof([(0, .45), (2.6, .45)], "glowc", "prop"), prof([(0, -.75), (.55, -.55), (.78, 0), (.55, .5), (0, .6)], "bulb", "ring")], at=p, shadow=False, shade=0.)
def halo(im, cam, p, k=.34, r=5.2):
    """The glow round a lamp, laid over the finished picture."""
    q = cam.proj(np.asarray(p, float)[None])[0]
    if q[2] < 1: return im
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; R = cam.f / q[2] * r; d = np.hypot(xx - q[0], yy - q[1]) / R; g = cv2.resize(k * np.exp(-d * d * 1.6) + k * .5 * np.exp(-d * 1.3), (W, H))[..., None]; return 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(g * np.array((.55, .85, 1.), np.float32), 0, 1))
def optable(x=0., z=0., yaw=0., h=8.2, sheet=True):
    """The operating table: a padded top on one fat steel leg, a sheet hanging over the edge."""
    R = euler(0, yaw, 0); at = np.array([x, G, z]); o = [lathe([(0, 0), (3.2, 0), (3.2, .5), (1.2, 1.1), (.9, h - 1.2), (1.6, h - .5), (0, h - .5)], "steel", at, "prop", 26), box(at + [0, h - .6, 0], (20.5, .6, 6.4), "steel", R), box(at + [0, h, 0], (20., 1.0, 6.0), "blank", R, .985)]
    if sheet:
        n, m = 41, 10; V = []
        for j in range(m):
            for i in range(n): u, v = i / (n - 1), j / (m - 1); s_ = v * 11.4 - 5.7; q = max(0, abs(s_) - 3.3); V.append((-6.2 + 12.4 * u, h + 1.18 - q * (1.35 + .16 * math.sin(u * 23 + (s_ > 0))), math.copysign(min(abs(s_), 3.45) + .16 * q + (.10 * q * math.sin(u * 31)), s_)))
        T = [t for j in range(m - 1) for i in range(n - 1) for t in ([j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1], [j * n + i, (j + 1) * n + i + 1, j * n + i + 1])]; o.append(Mesh(np.array(V) @ R.T + at, np.array(T), np.full(len(T), ID["sheet"]), "prop", two_sided=True))
    return o
def trolley(x, z, yaw=0., h=8.6):
    R = euler(0, yaw, 0); at = np.array([x, G, z]); w = lambda a, b, c: at + R @ np.array([a, b, c], float); o = [box(at + [0, h, 0], (7.2, .35, 4.6), "steel", R), box(at + [0, 3., 0], (7., .3, 4.4), "steel_d", R)]
    for a in (-3.3, 3.3):
        for c in (-2., 2.): o += [rod(w(a, .7, c), w(a, h, c), .17, "steel"), lathe([(0, 0), (.5, .1), (.55, .5), (.3, .8), (0, .8)], "tyre", w(a, 0, c), "prop", 12)]
    return o
def cot(x, z, yaw=0., col="blank", h=4.6, l=19., w=7.2):
    """A bunk on legs: mattress, blanket, pillow."""
    R = euler(0, yaw, 0); at = np.array([x, G, z]); p = lambda a, b, c: at + R @ np.array([a, b, c], float); o = [box(p(0, h - 1.4, 0), (l, .5, w), "steel_d", R), box(p(0, h - .9, 0), (l - .4, 1.3, w - .3), "sheet", R, .98), box(p(1.6, h - .7, 0), (l - 6., 1.35, w + .1), col, R, .985), box(p(-l / 2 + 2.4, h + .3, 0), (3.4, 1.2, w - 1.6), "sheet", R, .8)]
    for a in (-l / 2, l / 2): o += [rod(p(a, 0, -w / 2), p(a, h + 2.4, -w / 2), .24, "steel"), rod(p(a, 0, w / 2), p(a, h + 2.4, w / 2), .24, "steel"), rod(p(a, h + 2.3, -w / 2), p(a, h + 2.3, w / 2), .24, "steel")]
    return o
def desk(x, z, yaw=0., s=(14., 7.6, 6.), col="woodl", drawers=True):
    R = euler(0, yaw, 0); at = np.array([x, G, z]); p = lambda a, b, c: at + R @ np.array([a, b, c], float); w, h, d = s; o = [box(p(0, h - .55, 0), (w, .55, d), col, R)]
    for q in (-1, 1): o.append(box(p(q * (w / 2 - 1.9), 0, 0), (3.2, h - .55, d - .6), col + "_d" if False else col, R))
    if drawers: o += [box(p(q * (w / 2 - 1.9), .5 + 2.1 * i, d / 2 - .25), (2.7, 1.85, .22), col, R) for q in (-1, 1) for i in range(3)] + [lathe([(0, -.16), (.2, 0), (0, .16)], "brassc", p(q * (w / 2 - 1.9), 1.45 + 2.1 * i, d / 2 + .1), "ring", 9) for q in (-1, 1) for i in range(3)]
    return o
def round_table(x, z, r=6.5, h=7.4):
    """A small breakfast table with a checked cloth."""
    at = np.array([x, G, z]); m = lathe([(0, h), (r * .5, h), (r, h), (r + .12, h - .3), (r + .35, h - 2.6)], "sheet", at, "prop", 60); th = np.arange(len(m.V)); m.A = m.V - at; m.paint = lambda a: np.where((np.floor(a[:, 0] / 1.15 + 50) + np.floor((a[:, 2] + np.minimum(a[:, 1] - h, 0) * -1) / 1.15 + 50)) % 2 == 0, ID["check"], ID["sheet"]); return [lathe([(0, 0), (2.6, .1), (2.4, .5), (.6, 1.1), (.55, h - .3)], "woodk", at, "prop", 20), m]
def stool(x, z, h=4.6, r=2., col="leath"): at = (x, G, z); return [lathe([(0, 0), (1.9, 0), (1.9, .3), (.4, .7), (.35, h - .8), (r * .9, h - .6), (r, h - .3), (r * .9, h), (0, h + .05)], col, at, "prop", 26)]
def chair(x, z, yaw=0., h=4.8, col="woodl", back=6.):
    R = euler(0, yaw, 0); at = np.array([x, G, z]); p = lambda a, b, c: at + R @ np.array([a, b, c], float); o = [box(p(0, h - .5, 0), (4.8, .5, 4.6), col, R)]
    for a in (-2.1, 2.1): o += [rod(p(a, 0, 2), p(a, h - .4, 1.9), .22, col), rod(p(a, 0, -2.1), p(a, h + back, -2.4), .24, col)]
    return o + [box(p(0, h + back - 2.4, -2.35), (4.6, 2.2, .35), col, R)]

# ---------------------------------------------------------------- the ship's rooms
def steelwall(w, h, seed, base="#a9cdbd", low="#5f9488", lowh=7.4, seam=7., rib=True):
    q = Tex(w, h, base, seed=seed); q.rect(0, 0, w, lowh, low, 0); q.line([(0, lowh), (w, lowh)], .34, "#f0ead2"); q.line([(0, lowh + .2), (w, lowh + .2)], .07); q.line([(0, lowh - .2), (w, lowh - .2)], .07); r = np.random.default_rng(seed)
    for x in np.arange(seam * .6, w, seam):
        q.line([(x, 0), (x, h)], .10, "#33504e")
        for y in np.arange(.8, h, 1.5): [q.oval(x + s_ * .42, y, .13, col="#dcebe0" if y > lowh else "#8db8ab", ink=.04) for s_ in (-1, 1)]
    return q
def pipes(q, y, cols=(("#d98a3c", "#a35a22"), ("#e8e4d2", "#b0aa94"), ("#c9352f", "#8c1f24")), gap=1.35):
    for i, (a, b) in enumerate(cols):
        yy = y + i * gap; q.pipe([(-1, yy), (q.w + 1, yy)], .62, a, b)
        for x in np.arange(3 + i * 2.3, q.w, 9.5): q.rect(x, yy - .5, .6, 1.0, a); q.oval(x + .3, yy + .5, .14, col="#fff3d0", ink=.04)
    return q
def deckfloor(w, d, seed, a="#6f8f96", b="#587880"):
    q = Tex(w, d, a, seed=seed, px=20)
    for j in range(int(d // 4) + 1):
        for i in range(int(w // 4) + 1):
            if (i + j) % 2: q.rect(i * 4, j * 4, 4, 4, b, 0)
    for i in range(int(w // 4) + 1): q.line([(i * 4, 0), (i * 4, d)], .06, "#33484e")
    for j in range(int(d // 4) + 1): q.line([(0, j * 4), (w, j * 4)], .06, "#33484e")
    return q
def cross(q, x, y, r, bg_="#f6f3e6"): q.oval(x, y, r, col=bg_); k = r * .2; q.poly([(x + a * r * .66, y + b * r * .66) for a, b in ((-.3, 1), (.3, 1), (.3, .3), (1, .3), (1, -.3), (.3, -.3), (.3, -1), (-.3, -1), (-.3, -.3), (-1, -.3), (-1, .3), (-.3, .3))], "#d1322e", .09); return q
def cabinet(q, x, y, w, h):
    """Glass doors, bottles inside, a red cross on top."""
    r = np.random.default_rng(int(x * 7)); q.rect(x, y, w, h, "#f1f0e2", .15, r=.4); q.rect(x + .6, y + .6, w - 1.2, h - 1.2, "#4a6f74", .1)
    for j in range(3):
        yy = y + .8 + j * (h - 1.4) / 3; u = x + .9
        while u < x + w - 1.6: bw, bh = r.uniform(.7, 1.15), r.uniform(1.0, (h - 1.4) / 3 - .8); c = ["#c9762a", "#e8ecda", "#7fb8d8", "#b8433a", "#8fbf7a", "#e9b53a"][r.integers(6)]; q.rect(u, yy, bw, bh, c, .07, r=.15); q.rect(u + bw * .28, yy + bh, bw * .44, .32, "#efe2c0", .06); q.rect(u + .1, yy + bh * .25, bw - .2, bh * .35, "#fbf6e4", 0); u += bw + .18
        q.line([(x + .6, yy - .08), (x + w - .6, yy - .08)], .16, "#e8eae0")
    q.line([(x + w / 2, y + .6), (x + w / 2, y + h - .6)], .34, "#f1f0e2"); q.line([(x + w / 2, y + .4), (x + w / 2, y + h - .4)], .07); q.oval(x + w / 2 - .5, y + h * .45, .2, col="#e3aa3c", ink=.05); q.oval(x + w / 2 + .5, y + h * .45, .2, col="#e3aa3c", ink=.05); return q
def hatch(q, x, w=8.4, h=17.5, sill=1.2, col="#8fb5a6", openit=False, label=None):
    """A ship's door with round corners, six clips and a wheel."""
    q.rect(x - w / 2 - .7, sill - .7, w + 1.4, h + 1.4, "#6d948a", .14, r=2.0)
    if openit: t = Tex.rect; r_ = 1.7; q.rect(x - w / 2, sill, w, h, "#2a3f48", .12, r=r_); return q
    q.rect(x - w / 2, sill, w, h, col, .13, r=1.7); q.rect(x - w / 2 + .8, sill + .8, w - 1.6, h - 1.6, None, .07, r=1.2); q.oval(x, sill + h * .52, 1.5, ink=.32, line="#c9a04a"); [q.line([(x, sill + h * .52), (x + 1.5 * math.cos(a), sill + h * .52 + 1.5 * math.sin(a))], .2, "#c9a04a") for a in (.5, 2.6, 4.7)]
    for s_ in (-1, 1): [q.rect(x + s_ * (w / 2 - .1) - .8, sill + y * h, 1.6, .5, "#dfe6da", .08, r=.2) for y in (.14, .5, .84)]
    if label: q.rect(x - 3.4, sill + h + 1.3, 6.8, 1.9, "#f6f3e6", .1, r=.3); q.text(x, sill + h + 2.25, label, .95, "#8c1f24")
    return q
def _sick():
    a, h, zb, zf = 17., 24., -15., 24.; L = zf - zb; B = steelwall(34, h, 3); pipes(B, 19.6); B.port(7.0, 13.2, 2.5); B.port(27.0, 13.2, 2.5); cabinet(B, 12.3, 8.6, 9.4, 8.6); cross(B, 17., 18.3, 1.35)
    l = steelwall(L, h, 5); pipes(l, 19.6); hatch(l, 26., label="SICK BAY"); l.rect(8, 9, 7, 6, "#f6f3e6", .12); [l.line([(8.8, 13.9 - i * .9), (14.2 - (i % 3) * .9, 13.9 - i * .9)], .13, "#8a97a0") for i in range(5)]; l.port(34.6, 13.2)
    r = steelwall(L, h, 7); pipes(r, 19.6); r.port(8.4, 13.2); r.port(17.4, 13.2); cabinet(r, 24., 8.6, 9., 8.6)
    f = steelwall(34, h, 9); pipes(f, 19.6); hatch(f, 9.); c = Tex(34, L, "#d9e2d4", seed=11, px=18); [c.line([(0, y), (34, y)], .5, "#9fb5ac") for y in np.arange(4, L, 6.5)]; [q.done() for q in (B, l, r, f)]; return Box(a, h, zb, zf, dict(back=B, left=l, right=r, front=f, floor=deckfloor(34, L, 13).done(), ceil=c.done()), lamp=lambda t: lamp_at(t)[0])
def sickbay(): return once("sick", _sick)
def _cabin():
    a, h, zb, zf = 11., 23., -9., 22.; L = zf - zb; K = dict(base="#9db9d6", low="#4f6f9c"); B = steelwall(22, h, 21, **K); pipes(B, 19.4, (("#d98a3c", "#a35a22"), ("#e8e4d2", "#b0aa94"))); B.port(11., 13.6, 2.9); B.rect(1.4, 10.4, 5., 6., "#f6f0dc", .1); B.text(3.9, 15.4, "1951", .75, "#8c1f24"); [B.rect(1.9 + i * .82, 11. + j * .78, .5, .42, "#c7d3df" if (i + j) % 4 else "#d1322e", .03) for i in range(5) for j in range(4)]; B.rect(16.4, 9.6, 4.6, .5, "#7a4526"); [B.rect(16.7 + i * .72, 10.1, .62, 2.5 + .5 * math.sin(i * 2.2), c, .07) for i, c in enumerate(("#c9352f", "#e9b53a", "#2f7a5c", "#4f86b8", "#8a4a7a"))]
    l = steelwall(L, h, 23, **K); hatch(l, 21., col="#7f9cc0"); r = steelwall(L, h, 25, **K); f = steelwall(22, h, 27, **K); hatch(f, 11., col="#7f9cc0"); c = Tex(22, L, "#c9d6e4", seed=29, px=18); [c.line([(0, y), (22, y)], .5, "#8fa5c0") for y in np.arange(4, L, 6.5)]; [q.done() for q in (B, l, r, f)]; return Box(a, h, zb, zf, dict(back=B, left=l, right=r, front=f, floor=deckfloor(22, L, 31, "#7a6a62", "#69594f").done(), ceil=c.done()), lamp=lambda t: lamp_at(t, (3.2, 14.7, -1.), 4.6)[0], out="night", amb=(.72, .66, .62), power=.85, reach=13.)
def cabin(): return once("cabin", _cabin)
def panelled(w, h, seed, a="#b8743f", b="#8f5229", top="#e9d3a4", ph=12.):
    q = Tex(w, h, top, seed=seed); q.rect(0, 0, w, ph, a, 0)
    for x in np.arange(.4, w, 5.2): q.rect(x + .5, 2.2, 4.2, ph - 4, b, .1); q.rect(x + 1., 2.7, 3.2, ph - 5, a, .07)
    q.rect(-1, ph - .7, w + 2, 1.1, "#d99a5a", .1); q.rect(-1, 0, w + 2, 1.2, b, .1); return q
def _ward():
    a, h, zb, zf = 19., 24., -14., 26.; L = zf - zb; B = panelled(38, h, 41); [B.port(x, 16.6, 2.2) for x in (6.5, 31.5)]; B.rect(12.4, 13.6, 13.2, 7.4, "#c9a04a", .14); B.rect(13.1, 14.3, 11.8, 6., "#7fc4ea", .1); B.rect(13.1, 14.3, 11.8, 2.1, "#2a6fae", 0); B.poly([(14.4, 16.6), (23.6, 16.6), (22.8, 15.4), (15.4, 15.4)], "#8d9bab"); B.rect(17.4, 16.6, 3., 1.1, "#aebac6", .07); B.rect(18.4, 17.7, .9, 1.3, "#c9352f", .07)
    l = panelled(L, h, 43); [l.port(x, 16.6, 2.2) for x in (8, 20, 32)]; r = panelled(L, h, 45); [r.port(x, 16.6, 2.2) for x in (8, 20)]; c = Tex(38, L, "#f0e4c4", seed=47, px=18); [c.line([(0, y), (38, y)], .6, "#c9a878") for y in np.arange(4, L, 6.5)]; [q.done() for q in (B, l, r)]; return Box(a, h, zb, zf, dict(back=B, left=l, right=r, front=r, floor=deckfloor(38, L, 49, "#a3413a", "#8f322f").done(), ceil=c.done()), lamp=lambda t: lamp_at(t, (0, 15.7, 2.), 4.8)[0], power=.5)
def wardroom(): return once("ward", _ward)
def dials(q, x, y, w, h, seed, t=0.):
    r = np.random.default_rng(seed); q.rect(x, y, w, h, "#3c4a55", .15, r=.35); q.rect(x + .4, y + .4, w - .8, h - .8, "#52646f", .07, r=.25); n = max(1, int(w // 3.2))
    for i in range(n): cx = x + (i + .5) * w / n; q.oval(cx, y + h - 2.0, 1.15, col="#f3e6b8", ink=.1); a = r.uniform(.6, 2.6); q.line([(cx, y + h - 2.2), (cx + .9 * math.cos(a), y + h - 2.2 + .9 * math.sin(a))], .11, "#c9352f"); [q.line([(cx + .85 * math.cos(b), y + h - 2.2 + .85 * math.sin(b)), (cx + 1.05 * math.cos(b), y + h - 2.2 + 1.05 * math.sin(b))], .05) for b in np.linspace(.4, 2.74, 7)]
    for j in range(max(1, int((h - 4) // 1.5))):
        for i in range(int(w // 1.25)): cx, cy = x + .9 + i * 1.22, y + 1. + j * 1.45; k = r.integers(4); q.oval(cx, cy, .42 if k < 2 else .26, col=["#1f2830", "#d9ddd2", "#e24a3a", "#f2c230"][k], ink=.07)
    return q
def _radio():
    a, h, zb, zf = 13., 23., -10., 24.; L = zf - zb; K = dict(base="#6f9a94", low="#3f6a6a"); B = steelwall(26, h, 61, **K); pipes(B, 19.6, (("#d98a3c", "#a35a22"), ("#e8e4d2", "#b0aa94"))); dials(B, 1.2, 7.8, 7.4, 10.4, 1); dials(B, 9., 7.8, 8.2, 7.2, 2); dials(B, 17.6, 7.8, 7.4, 10.4, 3); B.oval(13.1, 17.2, 1.5, col="#f6f3e6"); B.line([(13.1, 17.2), (13.1, 18.3)], .13); B.line([(13.1, 17.2), (13.9, 16.9)], .13)
    l = steelwall(L, h, 63, **K); dials(l, 22, 7.8, 8, 9.6, 5); hatch(l, 13., col="#5f8a84"); r = steelwall(L, h, 65, **K); dials(r, 3, 7.8, 9, 9.6, 6); dials(r, 13, 7.8, 7, 8, 7); c = Tex(26, L, "#a7c0b8", seed=67, px=18); [c.line([(0, y), (26, y)], .5, "#74938c") for y in np.arange(4, L, 6.5)]; [q.done() for q in (B, l, r)]; return Box(a, h, zb, zf, dict(back=B, left=l, right=r, front=r, floor=deckfloor(26, L, 69).done(), ceil=c.done()), lamp=lambda t: lamp_at(t, (0, 14.7, 2.), 4.6)[0], power=.7, amb=(.76, .74, .68))
def radio(): return once("radio", _radio)

# ---------------------------------------------------------------- ashore
def planks(w, d, seed, a="#c78a52", b="#a86c3a"):
    q = Tex(w, d, a, seed=seed, px=20); r = np.random.default_rng(seed)
    for i, x in enumerate(np.arange(0, w, 1.9)):
        if i % 2: q.rect(x, 0, 1.9, d, b, 0)
        q.line([(x, 0), (x, d)], .07, "#5a3218"); y = r.uniform(0, 9)
        while y < d: q.line([(x, y), (x + 1.9, y)], .07, "#5a3218"); y += r.uniform(6, 13)
    return q
def poster(q, x, y, w, h, top, bottom, seed=0):
    """A recruiting poster of our own: a ship coming on under a yellow sun."""
    q.rect(x, y, w, h, "#f6ecd0", .13); q.rect(x + .3, y + h * .30, w - .6, h * .66, "#3f8fcb", .07); q.oval(x + w * .70, y + h * .74, w * .13, col="#f7cf4a", ink=.06); q.rect(x + .3, y + h * .30, w - .6, h * .16, "#1f5c9c", 0); cx = x + w * .46; b = y + h * .36; q.poly([(cx - w * .16, b + h * .22), (cx + w * .16, b + h * .22), (cx + w * .03, b), (cx - w * .03, b)], "#b9c4ce"); q.rect(cx - w * .09, b + h * .22, w * .18, h * .11, "#d9e0e6", .08); q.rect(cx - w * .03, b + h * .33, w * .06, h * .09, "#c9352f", .07); q.poly([(cx - w * .24, b), (cx + w * .24, b), (cx + w * .1, b + h * .06), (cx, b + h * .02), (cx - w * .1, b + h * .06)], "#ffffff", .06)
    q.text(x + w / 2, y + h * .20, top, h * .085, "#c9352f", .2); q.text(x + w / 2, y + h * .075, bottom, h * .06, "#1a2745", .17); return q
def plaster(w, h, seed, up="#f1dfae", low="#7fa37c", lowh=7.6): q = Tex(w, h, up, seed=seed); q.rect(0, 0, w, lowh, low, 0); q.rect(-1, lowh, w + 2, .7, "#8a5630", .1); q.rect(-1, 0, w + 2, 1.3, "#6b4226", .1); return q
def _office():
    a, h, zb, zf = 19., 27., -10., 30.; L = zf - zb; B = plaster(38, h, 71); B.rect(12.6, 0, 12.8, 20.6, "#8a5630", .16); B.rect(13.6, 0, 10.8, 19.6, "#c98a4e", .1); B.hole([(13.7, .1), (24.3, .1), (24.3, 19.5), (13.7, 19.5)]); B.rect(12.2, 21.2, 13.6, 3.0, "#1f3f78", .14, r=.3); B.text(19., 22.7, "NAVY OFFICE", 1.35, "#f7e6a8", .17); poster(B, 1.6, 9.6, 8.4, 11.4, "JOIN UP", "SEE THE SEA"); poster(B, 28., 9.6, 8.4, 11.4, "THE NAVY", "WANTS YOU")
    l = plaster(L, h, 73); l.rect(9, 10, 9, 10, "#8a5630", .14); l.rect(9.7, 10.7, 7.6, 8.6, "#f6ecd0", .08); l.text(13.5, 17.4, "MEN", 1.2, "#1a2745"); l.text(13.5, 15., "WANTED", 1.2, "#c9352f"); r = plaster(L, h, 75); poster(r, 8, 9.6, 8.4, 11.4, "JOIN UP", "SEE THE SEA"); [q.done() for q in (B, l, r)]; return Box(a, h, zb, zf, dict(back=B, left=l, right=r, front=r, floor=planks(38, L, 77).done(), ceil=Tex(38, L, "#f3ead2", seed=79, px=14).done()), out="street", lean=0)
def office(): return once("office", _office)
def window(q, x, y, w, h, frame="#f7f4ea", nx=2, ny=2):
    q.rect(x - .7, y - .7, w + 1.4, h + 1.4, frame, .14); q.rect(x - 1.2, y - 1.5, w + 2.4, .9, frame, .12)
    for i in range(nx):
        for j in range(ny): u, v, a, b = x + i * w / nx + .18, y + j * h / ny + .18, w / nx - .36, h / ny - .36; q.rect(u, v, a, b, "#cfe6f2", .1); q.hole([(u, v), (u + a, v), (u + a, v + b), (u, v + b)])
    return q
def _clinic():
    a, h, zb, zf = 18., 25., -12., 26.; L = zf - zb; B = plaster(36, h, 81, "#cfe6e2", "#6fa9b0"); window(B, 12., 10., 12., 10.6); B.rect(27.6, 9.4, 5.8, 11.6, "#fbf8ee", .13); [B.text(30.5, 19.6 - i * 1.95, s_, 1.45 * .8 ** i, "#1d1722", .18) for i, s_ in enumerate(("E", "F P", "T O Z", "L P E D", "P E C F D"))]; B.rect(2.6, 12., 6.8, 5.6, "#c9a04a", .13); B.rect(3.2, 12.6, 5.6, 4.4, "#fbf3dc", .07); B.text(6., 15.9, "DOCTOR", .62, "#7d2338"); [B.line([(4., 14.7 - i * .6), (8. - i * .5, 14.7 - i * .6)], .09, "#8a97a0") for i in range(3)]; B.oval(7.7, 13.4, .42, col="#d1322e", ink=.06)
    [B.rect(12.6 + i * 1.1, 1.6, .85, 5.2, "#f1efe4", .09, r=.35) for i in range(10)]; l = plaster(L, h, 83, "#cfe6e2", "#6fa9b0"); window(l, 10, 10, 9, 10); r = plaster(L, h, 85, "#cfe6e2", "#6fa9b0"); [q.done() for q in (B, l, r)]; return Box(a, h, zb, zf, dict(back=B, left=l, right=r, front=r, floor=planks(36, L, 87, "#d8c39a", "#c8b085").done(), ceil=Tex(36, L, "#f5f3e8", seed=89, px=14).done()), out="snow", lean=0)
def clinic(): return once("clinic", _clinic)
def _kitchen():
    a, h, zb, zf = 15., 23., -9., 24.; L = zf - zb
    def paper(w, seed):
        q = Tex(w, h, "#f7cf6a", seed=seed); [q.rect(x, 0, 1.1, h, "#f2bd4c", 0) for x in np.arange(0, w, 2.4)]
        for j, y in enumerate(np.arange(9.4, h, 2.8)):
            for x in np.arange(.55 + 2.4 * (j % 2), w, 4.8): [q.oval(x + .34 * math.cos(k), y + .34 * math.sin(k), .27, col="#fffaf0", ink=0) for k in np.arange(0, 6.2, 1.2566)]; q.oval(x, y, .2, col="#e0632e", ink=0)
        q.rect(0, 0, w, 7.8, "#f7f1de", 0); [q.line([(x, 1.2), (x, 7.6)], .06, "#b8a684") for x in np.arange(0, w, 1.6)]; q.rect(-1, 7.5, w + 2, .7, "#4f9a8c", .1); q.rect(-1, 0, w + 2, 1.2, "#4f9a8c", .1); return q
    B = paper(30, 91); window(B, 9.5, 10.4, 11., 9.2, "#fbf8ee"); [B.poly([(x, 20.6), (x + 3.2 * s_, 20.6), (x + 2.6 * s_, 15.), (x + 1.0 * s_, 10.4), (x, 10.)], "#d8433a", .11) for x, s_ in ((8.4, 1), (21.6, -1))]; B.rect(7.4, 20.4, 15.2, .6, "#8a5630", .1); B.rect(24., 15.2, 5., .5, "#8a5630", .1); [B.rect(24.4 + i * 1.45, 15.7, 1.1, 1.9 - .2 * i, c, .08, r=.25) for i, c in enumerate(("#4f86b8", "#f7f1de", "#d8433a"))]
    l = paper(L, 93); r = paper(L, 95); [q.done() for q in (B, l, r)]; f = Tex(30, L, "#fbf5e4", seed=97, px=20); [f.rect(i * 3, j * 3, 3, 3, "#5fa89a", 0) for i in range(10) for j in range(12) if (i + j) % 2]; return Box(a, h, zb, zf, dict(back=B, left=l, right=r, front=r, floor=f.done(), ceil=Tex(30, L, "#fbf6e6", seed=99, px=14).done()), out="snow", lean=0)
def kitchen(): return once("kitchen", _kitchen)

# ---------------------------------------------------------------- the open air
class Flat:
    """A painted floor out of doors. tex covers x from -a to a and z from zb to zf; beyond it is the world outside. side: a wall along the left edge, or None."""
    def __init__(s, a, zb, zf, tex, out, side=None, sideh=0., lean=1., spread=None): s.a, s.zb, s.zf, s.tex, s.out, s.side, s.sh, s.lean, s.spread = a, zb, zf, tex, out, side, sideh, lean, spread
    def render(s, cam, t=0., focus=26., blur=1., out=None, dark=0.):
        D = rays(cam); o = cam.pos.astype(np.float32); im = outside(out or s.out, D, t, o + [0, 30, 0], s.lean); T = np.where(D[..., 1] < -1e-4, (G - o[1]) / np.minimum(D[..., 1], -1e-4), 1e6); x, z = o[0] + D[..., 0] * T, o[2] + D[..., 2] * T; q = s.tex
        if s.spread: far = (T < 9e5); d = np.clip(T / 420, 0, 1)[..., None]; g = np.array(rgb(s.spread[0]) / 255) * (1 - d) + np.array(rgb(s.spread[1]) / 255) * d; n = cv2.remap(dabs(33, 2600, 1024, 40, 190, .3), ((x * 7) % 1024).astype(np.float32), ((z * 12) % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); g = g + ((n - .5) * .06)[..., None]; im = np.where((far & (D[..., 1] < -.004))[..., None], g, im)
        m = (np.abs(x) < s.a) & (z > s.zb) & (z < s.zf) & (T < 9e5); c = cv2.remap(q.im, ((x + s.a) * q.px).astype(np.float32), ((q.h - (s.zf - z)) * q.px).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); al = cv2.remap(q.al, ((x + s.a) * q.px).astype(np.float32), ((q.h - (s.zf - z)) * q.px).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); im = np.where(m[..., None], im * (1 - al[..., None]) + c * al[..., None], im)
        if s.side is not None:
            T2 = np.where(D[..., 0] < -1e-4, (-s.a - o[0]) / np.minimum(D[..., 0], -1e-4), 1e6); y2, z2 = o[1] + D[..., 1] * T2 - G, o[2] + D[..., 2] * T2; m = (T2 > 0) & (T2 < 9e5) & (y2 > 0) & (y2 < s.sh) & (z2 > s.zb) & (z2 < s.zf); w = s.side; c = cv2.remap(w.im, ((s.zf - z2) * w.px).astype(np.float32), ((w.h - y2) * w.px).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * .90; im = np.where(m[..., None], c, im)
        im = np.clip(im, 0, 1).astype(np.float32); b = blur * 1.5; so = cv2.GaussianBlur(im, (0, 0), b) if b > .3 else im; w = np.clip((T - focus * 1.4) / focus / 2, 0, 1)[..., None].astype(np.float32); return im * (1 - w) + so * w
def _deck():
    q = Tex(52, 60, "#8b9aa8", seed=101, px=20); [q.line([(x, 0), (x, 60)], .09, "#4d5a6a") for x in np.arange(0, 53, 6.5)]; [q.line([(0, y), (52, y)], .09, "#4d5a6a") for y in np.arange(0, 61, 10)]; r = np.random.default_rng(3); [q.oval(x + s_ * .4, y, .13, col="#c3ced8", ink=.04) for x in np.arange(0, 53, 6.5) for y in np.arange(.8, 60, 1.6) for s_ in (-1, 1)]; q.rect(0, 56.6, 52, .7, "#f2c230", .08)
    w = Tex(60, 30, "#a3b1be", seed=103); [w.line([(x, 0), (x, 30)], .1, "#55637a") for x in np.arange(4, 60, 8)]; [w.oval(x + s_ * .4, y, .13, col="#dfe6ec", ink=.04) for x in np.arange(4, 60, 8) for y in np.arange(.8, 30, 1.6) for s_ in (-1, 1)]; hatch(w, 36, col="#8d9bab"); w.port(22, 14); w.port(49, 14); w.rect(-1, 27, 62, 1.4, "#6f7d8f", .1); return Flat(26., -18., 42., q.done(edge=0), "sea", w.done(edge=0), 30.)
def deck(): return once("deck", _deck)
def rail(z=-17., x0=-26., x1=30., h=10.5, step=7.): return [rod((x, G, z), (x, G + h, z), .26, "rail_") for x in np.arange(x0, x1 + .1, step)] + [rod((x0, G + h * k, z), (x1, G + h * k, z), .17 if k < 1 else .26, "rail_") for k in (.36, .68, 1.)]
def buoy(x, y, z, r=2.6):
    """A life ring on the rail."""
    th = np.linspace(0, 2 * np.pi, 33); m = tube(np.c_[x + r * np.cos(th), y + r * np.sin(th), np.full(33, z)], r * .27, "redp", "prop", 12, cap=False); m.A = m.V - [x, y, z]; m.paint = lambda a: np.where((np.degrees(np.arctan2(a[:, 1], a[:, 0])) + 382.5) % 90 < 45, ID["sheet"], ID["redp"]); return m
def turret(x, z, yaw=0., lift=10., k=1.):
    """A twin gun."""
    R = euler(0, yaw, 0); at = np.array([x, G, z]); p = lambda a, b, c: at + R @ (np.array([a, b, c], float) * k); o = [lathe([(0, 0), (6 * k, 0), (6 * k, 1.6 * k), (0, 1.6 * k)], "hull_d", at, "prop", 40), box(p(0, 1.6, 0), (9.6 * k, 6.4 * k, 9 * k), "hull", R, .80)]; e = math.radians(lift)
    for s_ in (-1, 1): d = np.array([0, math.sin(e), math.cos(e)]); a = np.array([s_ * 1.7, 5., 3.6]); o += [tube([p(*a), p(*(a + d * 3.)), p(*(a + d * 14)), p(*(a + d * 14.8))], [.85 * k, .7 * k, .5 * k, .62 * k], "hull_l", "horn", 14)]
    return o
def _border():
    q = Tex(40, 90, "#d9d4c8", seed=111, px=20); q.rect(0, 0, 7, 90, "#f7f8f6", 0); q.rect(33, 0, 7, 90, "#f7f8f6", 0); [q.line([(x, y) for y in np.linspace(0, 90, 60) for x in (x0 + .5 * math.sin(y * .7 + x0) + .25 * math.sin(y * 1.9),)], .12) for x0 in (7, 33)]; [q.rect(19.4, y, 1.2, 6, "#f7f4ea", .05) for y in np.arange(2, 90, 11) if not 24 < y < 52]; q.rect(7, 44, 26, 2.2, "#f2c230", .12); [q.poly([(x, 44), (x + 1.4, 44), (x + 2.8, 46.2), (x + 1.4, 46.2)], "#2a2230", 0) for x in np.arange(7.2, 31, 2.8)]
    q.im = (lambda t: t)(q.im); q.text(20, 38., "CANADA", 2.4, "#f7f4ea", .2); return Flat(20., -44., 46., q.done(edge=0), "snow", lean=0, spread=("#f4f6f6", "#dfeaf1"))
def border(): return once("border", _border)
def striped(a, b, r=.45, n=9):
    a, b = np.asarray(a, float), np.asarray(b, float); m = tube([a + (b - a) * u for u in np.linspace(0, 1, 40)], r, "redp", "prop", 14); d = nrm(b - a); L = np.linalg.norm(b - a); m.A = m.V.copy(); m.paint = lambda v: np.where(np.floor(((v - a) @ d) / L * n * 2) % 2 == 0, ID["redp"], ID["sheet"]); return m
def gate(z=-4., up=0., side=1):
    """The border gate: a striped arm on a post. up: 0 shut, 1 open."""
    x = 15.5 * side; p = np.array([x, G + 9.6, z]); a = up * 1.25; return [box((x, G, z), (2.6, 11, 2.6), "sheet", top="redp"), striped(p + [0, 0, 1.7], p + np.array([-side * 30 * math.cos(a), 30 * math.sin(a), 1.7]))]
def hut(x, z, yaw=0., col="redp"):
    """The sentry's hut with snow on its roof."""
    R = euler(0, yaw, 0); at = np.array([x, G, z]); return [box(at, (9.5, 22, 9.5), col, R), box(at + R @ np.array([0, 1., 4.7]), (6.2, 17.5, .3), "woodk", R), box(at + R @ np.array([0, 10.5, 4.9]), (4.4, 6, .25), "steel", R), box(at + [0, 22, 0], (12.5, 2.2, 12.5), "foam", R, .72)]

# ---------------------------------------------------------------- the destroyer, whole. In its own units: 1 unit is about 1 metre
SEA_Y = -10.
def ship(t=0., at=(0, SEA_Y, 0), yaw=0., k=1.):
    """Bow along +x. Rocks with the sea."""
    a = roll_(t) * 26; Q = euler(0, yaw, 0) @ euler(a, 0, 2.2 * math.sin(t * 1.3)); at = np.asarray(at, float) + [0, .5 * math.sin(t * 1.3 + 1), 0]; n, m = 34, 7; xs = np.linspace(-34, 38, n); V = []
    for x in xs:
        u = (x + 34) / 72; b = 4.3 * min(1, (1 - u) * 3.4) ** .62 * (.80 + .2 * min(1, u * 6)); top = 4.2 + (3.4 if x > 6 else 0) * min(1, max(0, (x - 6) / 1.5)) + 2.2 * max(0, u - .6) ** 1.2
        for j in range(m): v = j / (m - 1); V.append((x + 3.2 * max(0, u - .82) / .18 * v, -2 + (top + 2) * v, b * (.72 + .28 * v)))
    V = np.array(V); F = np.array([q for i in range(n - 1) for j in range(m - 1) for q in ([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1], [i * m + j, (i + 1) * m + j + 1, i * m + j + 1])]); hull = [Mesh(np.vstack([V, V * [1, 1, -1]]), np.vstack([F, F[:, ::-1] + len(V)]), np.full(2 * len(F), ID["hull"]), "prop")]; hull[0].A = np.vstack([V, V * [1, 1, -1]])
    def pt(a):
        x, y, z = a.T; o = np.where(y < .1, ID["redp"], ID["hull"]); o[(y > .1) & (y < .75)] = ID["ink_b"]
        for i, ch in enumerate(("2", "1", "8")): o[_digit(ch, (x - 24.6 - i * 2.2) / 1.5, (y - 3.0) / 3.) & (z > 0)] = ID["sheet"]
        return o
    hull[0].paint = pt; e = np.arange(n) * m + m - 1; D = np.vstack([V[e], V[e] * [1, 1, -1]]); dk = Mesh(D, np.array([q for i in range(n - 1) for q in ([i, i + 1, n + i + 1], [i, n + i + 1, n + i])]), np.full(2 * (n - 1), ID["hull_d"]), "prop"); o = hull + [dk]
    B = lambda x, y, s_, c="hull_l", tp=.94: box((x, y, 0), s_, c, taper=tp); o += [B(9, 7.4, (13, 4.2, 6.4)), B(10, 11.6, (8, 3.0, 5.6)), B(11.5, 12.6, (5.4, 1.1, 5.8), "ink_b", 1.), B(9, 14.6, (5, 1.6, 4.4)), B(-6, 4.2, (24, 3., 5.6)), B(-24, 4.2, (9, 2.8, 5.2))]
    for x, r in ((-1, 2.1), (-10, 1.8)): o += [tube([(x, 7, 0), (x - 1.0, 13.4, 0)], [r, r * .9], "hull", "prop", 20, flat=.8), tube([(x - 1., 13.3, 0), (x - 1.25, 14.8, 0)], [r * .95, r * .92], "ink_b", "prop", 20, flat=.8)]
    o += [tube([(5, 14, 0), (4.4, 29, 0)], [.42, .2], "hull_d", "prop", 8), tube([(4.7, 22, -4), (4.7, 22, 4)], .18, "hull_d", "prop", 6), tube([(4.6, 25.5, -2.4), (4.6, 25.5, 2.4)], .16, "hull_d", "prop", 6), tube([(-15, 7, 0), (-15.5, 17, 0)], [.3, .15], "hull_d", "prop", 8)]
    for x, y, f in ((21, 8.2, 1), (27, 7.4, 1), (-24, 7, -1), (-30, 4.2, -1)): o += [box((x, y, 0), (4.6, 2.6, 4.2), "hull_l", taper=.8)] + [tube([(x + f * 1.6, y + 1.5, s_), (x + f * 7.4, y + 2.4, s_)], [.32, .24], "hull_d", "prop", 8) for s_ in (-.7, .7)]
    g = lambda u, v: 4.3 + .4 * math.sin(u * 7 - t * 7) * (.3 + u); w, h = 9, 5; F_ = []
    for i in range(w):
        for j in range(h): u, v = i / (w - 1), j / (h - 1); F_.append((-34.6 - 7 * u, 13 + 3.5 * v + .5 * math.sin(u * 6 - t * 8) * u, .6 * math.sin(u * 5 - t * 7) * u))
    o += [tube([(-34, 5, 0), (-34.6, 17.5, 0)], .16, "hull_d", "prop", 6), Mesh(np.array(F_), np.array([q for i in range(w - 1) for j in range(h - 1) for q in ([i * h + j, (i + 1) * h + j, (i + 1) * h + j + 1], [i * h + j, (i + 1) * h + j + 1, i * h + j + 1])]), np.full(2 * (w - 1) * (h - 1), ID["sheet"]), "prop", two_sided=True)]
    fl = o[-1]; fl.A = np.array([(i / (w - 1), j / (h - 1)) for i in range(w) for j in range(h)]); fl.paint = ensign
    for q in o: q.V = q.V @ Q.T * k + at
    return o
def ensign(a):
    """The white ensign: a red cross, and a blue corner by the pole."""
    u, v = a.T; o = np.full(len(a), ID["sheet"]); c = (u < .44) & (v > .56); o[c] = ID["navy"]; o[c & ((np.abs(u - .22) < .04) | (np.abs(v - .78) < .06))] = ID["redp"]; o[(np.abs(u - .47) < .045) | (np.abs(v - .5) < .07)] = ID["redp"]; return o
def _digit(ch, x, y):
    """Seven-bar numerals in a box from 0 to 1."""
    seg = {"1": "bc", "2": "abged", "8": "abcdefg"}[ch]; i = (x > 0) & (x < 1) & (y > 0) & (y < 1); w = .24; b = dict(a=y > 1 - .14, d=y < .14, g=np.abs(y - .5) < .07, b=(x > 1 - w) & (y > .5), c=(x > 1 - w) & (y < .5), f=(x < w) & (y > .5), e=(x < w) & (y < .5)); return i & np.logical_or.reduce([b[k] for k in seg])
class Ocean:
    """Nothing but sea and sky, seen by a camera `up` units above the water."""
    def __init__(s, kind="sea"): s.kind = kind
    def render(s, cam, t=0., focus=60., blur=0., out=None, dark=0.): D = rays(cam); return outside(out or s.kind, D, t, np.array([cam.pos[0], 0, cam.pos[2]]) + 0., 0.)
