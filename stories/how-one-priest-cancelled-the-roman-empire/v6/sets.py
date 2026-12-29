"""Where it happens: the beach below Troy, the walls and the houses behind them, the king's hall, the open sea, and a Rome that may never be.
Places are painted and out of focus. What the walls and the hall are based on, and what is invented, is in README.md."""
import functools
from inkedkit import *
from inkedkit.bg import noise, lookup, Solid, raster_solids, dabs
from inkedkit import mh as _mh

def rgb(h): return np.array(bgr(h), np.float32)
MORNING = dict(sky=[(-.02, "#ffe9c4"), (.05, "#fcdcb0"), (.15, "#f2ccb4"), (.34, "#c2ccd6"), (.62, "#8fb9da"), (1.0, "#5f97c8")], ridge="#8b9dbd", ridge2="#b4b1c0", far="#f2d6a4", mid="#dfb076", near="#a8754e", shade="#5b4a66", bush="#5f7358", bushl="#b3ad74", tree="#6a7a80", sun="#fff3d0", sea=("#a9cfd0", "#3f86a3", "#235a80"))
LEGEND = dict(sky=[(-.02, "#ffc37e"), (.05, "#f9a56c"), (.16, "#ec8a72"), (.34, "#b97b98"), (.62, "#6f6aa0"), (1.0, "#434a86")], ridge="#6a5b8c", ridge2="#a7708a", far="#eeb072", mid="#c67f52", near="#74444a", shade="#33284f", bush="#3f4260", bushl="#93705f", tree="#54496f", sun="#ffe2a6", sea=("#e39a7c", "#5b6690", "#2c3866"))
CLEAR = dict(MORNING, sky=[(-.02, "#eaf3ee"), (.05, "#d3e9ee"), (.16, "#b4dbec"), (.36, "#8cc3e4"), (.62, "#64a6d8"), (1.0, "#3f82c0")], ridge="#7f9fc0", ridge2="#a9bccb", sea=("#a4d6d8", "#2f8fae", "#1c5f8a"), sun="#fffbe6")
BURN = dict(sky=[(-.02, "#ff9a3c"), (.05, "#ee6a30"), (.15, "#b03a34"), (.32, "#5f2742"), (.60, "#2c1b3c"), (1.0, "#130f28")], ridge="#3a1f3c", ridge2="#6b2a36", far="#e0702e", mid="#8a3a2c", near="#3a1c2c", shade="#170f22", bush="#2a1830", bushl="#7a3428", tree="#241630", sun="#ffd27a", sea=("#d9602f", "#5a2a3c", "#1d1630"))

# ---------------------------------------------------------------- the beach
class Shore(Plain):
    """The kit's plain with a sea that keeps its own colour, and foam that slides up the sand."""
    def __init__(s, pal, line=-26., all_sea=False, **k):
        s.line, s.all = line, all_sea; super().__init__(pal, water=(lambda x, z: np.full_like(x, 60.)) if all_sea else s._w, **k); s.pal = {a: b for a, b in pal.items() if a != "sea"}; s.sc = [rgb(q) for q in pal["sea"]]; s._n = 0
    def edge(s, x, t=0.): return s.line + 2.6 * np.sin(x * .045 + .8) + 1.2 * np.sin(x * .13 + 2.) + 1.3 * np.sin(t * 1.15 + x * .02)
    def _w(s, x, z): return s.edge(x) - z
    def render(s, cam, focus=26., blur=1., t=0., turn=0.): s._n = 0; im = super().render(cam, focus, blur, t, turn); return im if s.all else s.foam(im, cam, t, focus, blur)
    def _sky(s, el, az, p, t):
        s._n += 1
        if s._n == 1: return super()._sky(el, az, p, t)
        e = np.clip(el - .03, 0, 1.2); a, b, c = s.sc; im = np.stack([np.interp(e, [0, .05, .22, .7], [a[k], a[k] * .45 + b[k] * .55, b[k], c[k]]) for k in range(3)], -1).astype(np.float32); sw = cv2.remap(s.n2, ((az * 420 + t * 9) % 1024).astype(np.float32), ((e * 5200) % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) - .5; im += (sw * 34)[..., None]
        if s.az is not None: im += (p["sun"] - im) * (np.exp(-((az - s.az[0]) / .16) ** 2) * np.clip((sw - .16) * 5, 0, 1) * .8)[..., None]
        return im
    def foam(s, im, cam, t, focus, blur):
        lay = np.zeros((H, W), np.float32); x = np.arange(-160, 161, 2.); r = np.random.default_rng(3)
        for j, (off, w, al) in enumerate(((0, .55, .95), (-3.2, .30, .65), (-7.5, .34, .5), (-13, .4, .42), (-21, .5, .32), (-34, .6, .22))):
            mv = 1.4 * math.sin(t * 1.15 - j * .9) + (0 if j == 0 else ((t * 1.1 + j * .37) % 1) * 1.2); z = s.edge(x, t) + off + mv + .5 * np.sin(x * .4 + j * 2 + t); q = cam.proj(np.c_[x, np.full(len(x), GROUND + .05), z])
            for i in range(len(x) - 1):
                if min(q[i, 2], q[i + 1, 2]) < 3 or r.random() < (.06 if j == 0 else .42): continue
                a, b = q[i, :2], q[i + 1, :2]
                if max(a[0], b[0]) < -20 or min(a[0], b[0]) > W + 20: continue
                cv2.line(lay, (int(a[0] * 8), int(a[1] * 8)), (int(b[0] * 8), int(b[1] * 8)), float(al), max(1, int(w * (.7 + .6 * r.random()) * cam.f / q[i, 2] * .55)), cv2.LINE_AA, 3)
        a = cv2.GaussianBlur(lay, (0, 0), 2.0 + 3. * blur)[..., None] * .9; return im * (1 - a) + (s.sc[0] * .25 + 255 * .75) / 255 * a

# ---------------------------------------------------------------- painted buildings
class Pile:
    """Boxes and sheets collected into one painted solid. Every face carries (across, up, material, shade)."""
    def __init__(s): s.V, s.A, s.T = [], [], []
    def quad(s, P, mat, tone=0., uv=None):
        i = len(s.V); P = np.asarray(P, float); u = np.linalg.norm(P[1] - P[0]); v = np.linalg.norm(P[3] - P[0]); s.V += list(P); s.A += [(a * u + (uv or (0, 0))[0], b * v + (uv or (0, 0))[1], mat, tone) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; s.T += [(i, i + 1, i + 2), (i, i + 2, i + 3)]; return s
    def box(s, x, y, z, w, h, d, mat, top=None, tone=0., yaw=0., batter=0.):
        """x, z: middle of the foot; y: height of the foot above the ground. batter: how far each face leans in over its height."""
        c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); f = lambda a, b, e, k: np.array([x + (a * c + b * n), GROUND + y + e, z + (-a * n + b * c)]); W2, D2 = w / 2, d / 2; b = batter
        lo = [f(-W2, D2, 0, 0), f(W2, D2, 0, 0), f(W2, -D2, 0, 0), f(-W2, -D2, 0, 0)]; hi = [f(-W2 + b, D2 - b, h, 0), f(W2 - b, D2 - b, h, 0), f(W2 - b, -D2 + b, h, 0), f(-W2 + b, -D2 + b, h, 0)]
        for i in range(4): j = (i + 1) % 4; s.quad([lo[i], lo[j], hi[j], hi[i]], mat, tone, (i * 37.7 + x * .3, y))
        s.quad(hi, mat if top is None else top, tone); return s
    def gable(s, x, y, z, w, h, d, mat, roof, tone=0., yaw=0.):
        c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); f = lambda a, b, e: np.array([x + (a * c + b * n), GROUND + y + e, z + (-a * n + b * c)]); W2, D2 = w / 2, d / 2
        s.quad([f(-W2, D2, 0), f(W2, D2, 0), f(0, D2, h), f(0, D2, h)], mat, tone); s.quad([f(-W2, D2 + .6, -.4), f(0, D2 + .6, h), f(0, -D2, h), f(-W2, -D2, -.4)], roof, tone); s.quad([f(0, D2 + .6, h), f(W2, D2 + .6, -.4), f(W2, -D2, -.4), f(0, -D2, h)], roof, tone); return s
    def col(s, x, y, z, r, h, mat, n=8, r2=None, tone=0.):
        r2 = r if r2 is None else r2
        for i in range(n): a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n; s.quad([(x + r * math.sin(a), GROUND + y, z + r * math.cos(a)), (x + r * math.sin(b), GROUND + y, z + r * math.cos(b)), (x + r2 * math.sin(b), GROUND + y + h, z + r2 * math.cos(b)), (x + r2 * math.sin(a), GROUND + y + h, z + r2 * math.cos(a))], mat, tone)
        return s
    def solid(s, paint): return Solid(np.array(s.V), np.array(s.T), np.array(s.A), paint)
STONE, BRICK, PLASTER, WOODEN, ROOF, DARK, CLOTHR, TILE, MARBLE_, GRASS, GOLDEN_ = range(11)
def painter(pal, sun, seed=5, glow=None):
    """Paints stone courses, mudbrick, plaster, wood and flat clay roofs in one light. glow(world, t) -> 0..1 adds firelight."""
    sun = nrm(np.array(sun, float)); tx, tx2 = dabs(seed + 31, 4200, 1024, 18, 80, .24), dabs(seed + 32, 2600, 1024, 40, 170, .3); lit = np.stack([rgb(q[0]) for q in pal]); dk = np.stack([rgb(q[1]) for q in pal]); state = dict(t=0.)
    def pt(a, w, n):
        u, v, m, tone = a[:, 0], a[:, 1], np.round(a[:, 2]).astype(int), a[:, 3]; t = lookup(tx, v * 30 + u * 3, u * 26 + w[:, 2] * 7) - .5; t2 = lookup(tx2, v * 15 + 200, u * 11 + 90) - .5; l = np.clip(n @ sun * 1.35 + .34 + t * .30 + t2 * .25 + tone, 0, 1); l = l * l * (3 - 2 * l); c = dk[m] * (1 - l[:, None]) + (lit[m] + (t * 34 + t2 * 30)[:, None]) * l[:, None]
        st = m == STONE; row = np.floor(v / 3.1); off = (row * 2.37 + np.sin(row * 7.1) * 1.3) % 5.2; jn = np.minimum((v / 3.1) % 1, 1 - (v / 3.1) % 1) * 3.1; ju = np.abs(((u + off) / 5.2) % 1 - .5) * 5.2; g = st & ((jn < .17) | (ju < .17)); hue = np.sin(row * 12.9 + np.floor((u + off) / 5.2 + .5) * 78.2) * 10; c[st] += hue[st, None]; c[g] = c[g] * .62
        bk = m == BRICK; row = np.floor(v / 1.5); jn = np.minimum((v / 1.5) % 1, 1 - (v / 1.5) % 1) * 1.5; g = bk & (jn < .12) & (t > -.2); c[g] = c[g] * .78
        wd = m == WOODEN; g = wd & (np.abs((u / 1.7) % 1 - .5) < .05); c[g] = c[g] * .55
        tl = m == TILE; g = tl & (np.abs((v / 1.3) % 1 - .5) < .10); c[g] = c[g] * .72
        if glow is not None: q = np.clip(glow(w, state["t"]), 0, 1.4)[:, None]; c = c * (.50 + .75 * q) + np.array(bgr("#ff7a2a"), np.float32) * .34 * q
        return np.clip(c, 0, 255)
    pt.state = state; return pt
DAYP = [("#d8c4a2", "#6f6480"), ("#cf9a68", "#7a5468"), ("#eadcc0", "#8a7f98"), ("#8a5a38", "#43304a"), ("#dcae80", "#8a6a74"), ("#3a2a38", "#241a2c"), ("#b3261f", "#5f1a34"), ("#c0623c", "#6a3448"), ("#f3ebde", "#a59bb4"), ("#a7b06a", "#5a6a62"), ("#e9ab35", "#8a5a3a")]
DUSKP = [("#d9a486", "#54426c"), ("#c97a54", "#5f3a5c"), ("#e9bb9c", "#6f587e"), ("#7a4a38", "#352444"), ("#d38f68", "#6a4664"), ("#2c1e34", "#1a1328"), ("#a8262a", "#4c1636"), ("#b0523a", "#552a48"), ("#f0d0b8", "#8a76a0"), ("#8f8a5c", "#4a4a5e"), ("#e39a3a", "#7a4a3e")]
FIREP = [("#a8765c", "#3a2434"), ("#9a5236", "#381c2c"), ("#b98468", "#442a3a"), ("#5a2e22", "#201422"), ("#8f5236", "#341e2c"), ("#160e18", "#0e0a14"), ("#8a1c1c", "#380e20"), ("#7a3222", "#300f20"), ("#b98468", "#442a3a"), ("#4a3a2c", "#1c1624"), ("#c07a2a", "#4a2a24")]

def merlons(P, x0, x1, y, z, d=5., step=5.2, w=3.0, h=3.4, mat=BRICK):
    for x in np.arange(x0 + step / 2, x1, step): P.box(x, y, z, w, h, d, mat)
def house(P, x, y, z, w, h, d, r, mat=None):
    """A flat-roofed house: no windows low down, beam ends under the roof, a parapet."""
    m = mat if mat is not None else (PLASTER if r.random() < .55 else BRICK); tn = r.uniform(-.10, .10); P.box(x, y, z, w, h, d, m, ROOF, tn); P.box(x, y + h, z, w + 1.2, 1.1, d + 1.2, ROOF, ROOF, tn)
    for i in range(int(w // 5)): P.box(x - w / 2 + 3 + i * 5, y + h * .62, z + d / 2 + .05, 1.6, 2.6, .2, DARK)
    for i in range(int(w // 2.6)): P.box(x - w / 2 + 1.4 + i * 2.6, y + h - 1.3, z + d / 2 + .3, .6, .6, .8, WOODEN)
@functools.lru_cache(None)
def troy_parts(gate_open):
    """The citadel: a sloping limestone wall in short straight lengths, mudbrick above it, a square tower by the gate, and terraces of houses behind."""
    P = Pile(); r = np.random.default_rng(4)
    for sd in (-1, 1):                                          # lengths of wall, each stepping out a little from the last
        x = 9. if sd > 0 else -9.
        for i in range(9): w = 17. + 2 * math.sin(i * 2.3); z = -2. - i * 1.5 + 1.2 * (i % 2); cx = x + sd * w / 2; P.box(cx, 0, z, w, 24, 12, STONE, batter=2.4, tone=.03 * (-1) ** i); P.box(cx, 24, z, w - .6, 11, 7, BRICK, batter=.2, tone=.03 * (-1) ** i); merlons(P, cx - w / 2, cx + w / 2, 35, z); x += sd * w
    T = Pile(); T.box(-19., 0, 7, 19, 31, 19, STONE, batter=2.6); T.box(-19., 31, 7, 15.6, 13, 15.6, BRICK); merlons(T, -27, -11, 44, 12.6, 3.); [T.box(x, 36, 14.9, 2.2, 5, .3, DARK) for x in (-23, -15)]
    T.box(17., 0, 2, 13, 27, 13, STONE, batter=2.2); T.box(17., 27, 2, 11, 11, 11, BRICK); merlons(T, 11.4, 22.6, 38, 6, 3.)
    T.box(0, 23, -2, 21, 4, 9, WOODEN); T.box(0, 27, -2, 20, 9, 8, BRICK); merlons(T, -10, 10, 36, 1.); [T.box(x, 0, 2.6, 2.6, 23, 2.6, WOODEN) for x in (-8.8, 8.8)]
    if gate_open: [T.box(sd * 9.6, 0, -8, 1.2, 22, 14, WOODEN) for sd in (-1, 1)]
    else: T.box(-3.9, 0, -1, 7.6, 22.6, 1.4, WOODEN); T.box(3.9, 0, -1, 7.6, 22.6, 1.4, WOODEN); [T.box(0, y, -.1, 15.4, 1.1, .4, DARK) for y in (4, 12, 20)]
    for x in (-26.5, -11.5): T.box(x, 26, 16.2, 1.0, 1.0, 3., WOODEN)
    Q = Pile()
    for lv, (y, z, n, sp) in enumerate(((26, -34, 9, 17), (40, -58, 8, 18), (54, -84, 6, 20))):
        Q.box(0, 0, z - 4, 190 - lv * 34, y, 30, STONE if lv else BRICK, ROOF, batter=1.)
        for i in range(n): house(Q, (i - (n - 1) / 2) * sp + r.uniform(-3, 3), y, z + r.uniform(-3, 4), r.uniform(11, 16), r.uniform(9, 16), r.uniform(10, 14), r)
    Q.box(4, 68, -112, 58, 22, 30, PLASTER, ROOF); Q.box(4, 90, -112, 61, 2.2, 33, WOODEN, ROOF); [Q.col(4 + (i - 1.5) * 11, 68, -94, 1.7, 21, CLOTHR, r2=2.2) for i in range(4)]; Q.box(4, 89, -96, 48, 2.4, 8, WOODEN, ROOF)      # the king's hall, highest of all
    return P, T, Q
class Troy(Plain):
    def __init__(s, pal, tones, sun, gate_open=False, fire=False, at=-46., **k):
        super().__init__({a: b for a, b in pal.items() if a != "sea"}, trees=0, **dict(dict(bushes=70, keep=lambda x, z: abs(x) > 16 and z > at + 14), **k)); s.at, s.fire = at, fire; gl = (lambda w, t: np.clip(1.15 - (w[:, 1] - GROUND) / 62. + .20 * np.sin(w[:, 0] * .11 + t * 9) * np.sin(w[:, 0] * .05 - t * 13), .12, 1.3)) if fire else None
        s.pt = painter(tones, sun, glow=gl); s.sol = [p.solid(s.pt) for p in troy_parts(gate_open)]
        for q in s.sol: q.V[:, 2] += at; q.c = q.V.mean(0)
        s.sol[0].c = np.array([0, 0, at - 1.]); s.sol[1].c = np.array([0, 0, at + 6.]); s.sol[2].c = np.array([0, 0, at - 70.])
    def render(s, cam, focus=30., blur=1., t=0., turn=0.):
        im = super().render(cam, focus, blur, t, turn); s.pt.state["t"] = t; coc = lambda d: blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6
        if s.fire: im = smoke(im, cam, t, s.at)
        im = paint3d(im, cam, [s.sol[2]], None, coc)
        if s.fire: im = blaze(im, cam, t, s.at - 22., 17, 26, 34, 26., coc(-s.at + 40), 3); im = blaze(im, cam, t, s.at - 15., 3, 0, 22, 9., coc(-s.at + 30), 5)
        im = paint3d(im, cam, [s.sol[0]], None, coc); im = paint3d(im, cam, [s.sol[1]], None, coc); return np.clip(im, 0, 1)
def smoke(im, cam, t, z):
    lay = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(8)
    for i in range(60):
        a = (t * .10 + r.random()) % 1; q = cam.proj(np.array([[r.uniform(-110, 110) + 40 * a, GROUND + 50 + 170 * a, z - 80]]))[0]
        if q[2] > 5: R = cam.f / q[2] * (12 + 34 * a) / 4; cv2.ellipse(lay, ((float(q[0] / 4), float(q[1] / 4)), (float(2 * R), float(1.3 * R)), float(r.uniform(-30, 30))), float(.5 * (1 - a) * min(1, a * 6)), -1, cv2.LINE_AA)
    a = cv2.resize(cv2.GaussianBlur(lay, (0, 0), 7), (W, H))[..., None]; return im * (1 - a) + rgb("#2a1622") / 255 * a
def blaze(im, cam, t, z, n, y, hh, w, blur, seed=1, x0=0., rows=((1., "#d8411c"), (.72, "#ff8a2a"), (.42, "#ffd76a"))):
    """Painted fire: soft tongues that change shape."""
    k = .5; lay = np.zeros((int(H * k), int(W * k), 4), np.float32); th = np.linspace(-1, 1, 11)
    for i in range(n):
        r = np.random.default_rng(seed * 50 + i); x = x0 + (i - (n - 1) / 2) * w * .62 + r.uniform(-4, 4); p0 = r.uniform(0, 6)
        for q_, c in rows:
            P = []
            for u in th: f = (1 - abs(u)) ** 1.15 * (1 + .28 * math.sin(t * 11 + p0 + u * 5) + .20 * math.sin(t * 17 + p0 * 2 - u * 9)); P.append((x + (u * w * .5 + 3 * math.sin(t * 7 + p0 + f * 3) * f) * q_, GROUND + y + hh * max(0, f) * q_ * r.uniform(.85, 1.1), z))
            P = cam.proj(np.array(P + [(x + w * .4 * q_, GROUND + y - 6, z), (x - w * .4 * q_, GROUND + y - 6, z)]))
            if P[:, 2].min() < 3: continue
            cv2.fillPoly(lay, [np.round(catmull(P[:, :2] * k, 4, closed=True) * 16).astype(np.int32)], (*(float(v) / 255 for v in bgr(c)), 1.), cv2.LINE_AA, 4)
    lay = cv2.resize(cv2.GaussianBlur(lay, (0, 0), max(1., blur * k)), (W, H)); return im * (1 - lay[..., 3:]) + lay[..., :3]
def embers(im, cam, t, n=70, seed=2, box=(-26, 26, -30, 12), up=26., size=.10):
    r = np.random.default_rng(seed); lay = np.zeros((H, W, 3), np.float32)
    for i in range(n):
        u = r.random(6); a = (t * (.35 + .4 * u[0]) + u[1]) % 1; p = np.array([[box[0] + (box[1] - box[0]) * u[2] + 3 * math.sin(t * 3 + i) + 5 * a, GROUND + 1 + up * a * (1 + u[3]), box[2] + (box[3] - box[2]) * u[4]]]); q = cam.proj(p)[0]
        if q[2] < 9 or not (-20 < q[0] < W + 20 and -20 < q[1] < H + 20): continue
        R = max(1.2, size * (.5 + u[5]) * cam.f / q[2]); al = (1 - a) * min(1, a * 8); cv2.ellipse(lay, ((float(q[0]), float(q[1])), (float(2 * R), float(1.3 * R)), float(t * 300 + i * 40)), tuple(float(v * al) for v in ((.18, .55, 1.) if i % 3 else (.45, .85, 1.))), -1, cv2.LINE_AA)
    return np.clip(im + lay + cv2.GaussianBlur(lay, (0, 0), 9) * 1.2, 0, 1)

# ---------------------------------------------------------------- the king's hall
class Hall:
    """A long room with a painted wall, red columns that widen upwards and a round hearth, lit from the fire and the lamps."""
    def __init__(s): s.sol = s._build(); s.t = 0.
    def _build(s):
        tx, tx2 = dabs(77, 4200, 1024, 20, 90, .22), dabs(78, 2600, 1024, 50, 190, .30); WARM, COOL = np.array(bgr("#ffb066"), np.float32) / 255, np.array(bgr("#3a2f6a"), np.float32) / 255; L = np.array([[0, GROUND + 9, -8.], [-22, GROUND + 19, -20.], [22, GROUND + 19, -20.]])
        def tint(c, w, n):
            l = np.zeros(len(w))
            for i, p in enumerate(L): d = p - w; r = np.linalg.norm(d, axis=1); l += (1.7 if i == 0 else 1.25) * (1 + .05 * math.sin(s.t * 15 + i * 2)) * (np.clip(np.einsum("ij,ij->i", n, d) / r, 0, 1) * .7 + .3) / (1 + (r / 15.) ** 2)
            q = np.clip(l, 0, 1); q = (q * q * (3 - 2 * q))[:, None]; return np.clip(c * (COOL * 1.0 * (1 - q) + (WARM * .55 + .50) * q), 0, 255)
        red, cream, blue, och, blk = (rgb(v) for v in ("#a8392a", "#efdcb8", "#3f6f9c", "#d8963c", "#3a2430"))
        def wall(a, w, n):
            u, v = a[:, 0], a[:, 1]; t = lookup(tx, u * 26, v * 34) - .5; t2 = lookup(tx2, u * 13 + 90, v * 20) - .5; c = cream + (t * 34 + t2 * 32)[:, None]; c[v < 7] = red + (t * 40)[v < 7, None]; m = (v > 7) & (v < 7.7) | (v > 24.6) & (v < 25.2) | (v > 19.4) & (v < 19.9); c[m] = blk + (t * 20)[m, None]
            b = (v > 19.9) & (v < 24.6); c[b] = blue + (t * 40)[b, None]; cx = (u % 5.2) - 2.6; cy = v - 22.25; rr = np.hypot(cx, cy); an = np.arctan2(cy, cx); sp = b & (np.abs((rr / .62 - an / (2 * np.pi)) % 1 - .5) < .24) & (rr < 1.9); c[sp] = cream + (t * 30)[sp, None]; dot = b & (rr < .4); c[dot] = och
            wv = (v > 9.5 + .5 * np.sin(u * .9)) & (v < 10.3 + .5 * np.sin(u * .9)); c[wv] = och + (t * 30)[wv, None]; return tint(c, w, n)
        def floor(a, w, n): t = lookup(tx, w[:, 0] * 24, w[:, 2] * 22) - .5; g = (np.abs((w[:, 0] / 6) % 1 - .5) < .03) | (np.abs((w[:, 2] / 6) % 1 - .5) < .03); k = ((np.floor(w[:, 0] / 6 + .5) + np.floor(w[:, 2] / 6 + .5)) % 2)[:, None]; c = rgb("#b9825a") * (1 - k * .16) + (t * 34)[:, None]; c[g] *= .7; return tint(c, w, np.tile([0, 1., 0], (len(w), 1)))
        def beams(a, w, n): t = lookup(tx, w[:, 0] * 24, w[:, 2] * 30) - .5; c = rgb("#6a4230") + (t * 30)[:, None]; c[np.abs((w[:, 0] / 5) % 1 - .5) < .14] *= .55; return tint(c, w, np.tile([0, -1., 0], (len(w), 1)))
        def colm(a, w, n): v = a[:, 1]; t = lookup(tx, a[:, 0] * 30, v * 30) - .5; c = red + (t * 40)[:, None]; c[(v > 24.5)] = blk; c[(v > 25.3) & (v < 26.6)] = och; c[v < 1.4] = cream; return tint(c, w, n)
        def cloth_(a, w, n): u, v = a[:, 0], a[:, 1]; t = lookup(tx, u * 40, v * 20) - .5; f = np.sin(u * 2.3 + .3 * np.sin(v * .4)); c = rgb("#8f2230") * (.86 + .14 * f)[:, None] + (t * 24)[:, None]; e = (v < 1.2) | (np.abs(v - 2.6) < .25); c[e] = och * (.86 + .14 * f)[e, None]; return tint(c, w, n)
        o = []; Q = lambda P, f: o.append(Pile().quad(P, 0).solid(f)); G = GROUND
        def grid(P, f, n=8):
            q = Pile(); P = np.asarray(P, float); U = np.linalg.norm(P[1] - P[0]); Vv = np.linalg.norm(P[3] - P[0]); pt = lambda u, v: P[0] + (P[1] - P[0]) * u + (P[3] - P[0]) * v
            for i in range(n):
                for j in range(n): q.quad([pt(i / n, j / n), pt((i + 1) / n, j / n), pt((i + 1) / n, (j + 1) / n), pt(i / n, (j + 1) / n)], 0, 0, (U * i / n, Vv * j / n))
            o.append(q.solid(f))
        grid([(-34, G, -30), (34, G, -30), (34, G + 34, -30), (-34, G + 34, -30)], wall); grid([(-34, G, 26), (-34, G, -30), (-34, G + 34, -30), (-34, G + 34, 26)], wall); grid([(34, G, -30), (34, G, 26), (34, G + 34, 26), (34, G + 34, -30)], wall); grid([(-34, G, 26), (34, G, 26), (34, G, -30), (-34, G, -30)], floor); grid([(-34, G + 34, -30), (34, G + 34, -30), (34, G + 34, 26), (-34, G + 34, 26)], beams)
        for x in (-6.5, 6.5): q = Pile(); [q.quad([(x + (a + b) * .5 - 2.6, G + 14, -29.6), (x + (a + b) * .5 - 1.0, G + 14, -29.6), (x + (a + b) * .5 - 1.0, G + 14, -29.6), (x + (a + b) * .5 - 2.6, G + 14, -29.6)], 0) for a, b in ()]
        for x, z in ((-17, -21), (17, -21), (-25, -4), (25, -4)):
            q = Pile(); hs = [0, 1.4, 1.41, 24.5, 24.51, 26.6, 27.5, 34]; rs = [2.5, 2.5, 1.55, 2.15, 3.0, 3.1, 3.4, 3.4]
            for a, b, r0, r1 in zip(hs, hs[1:], rs, rs[1:]):
                for i in range(12): t0, t1 = i * math.pi / 6, (i + 1) * math.pi / 6; k = len(q.V); q.quad([(x + r0 * math.sin(t0), G + a, z + r0 * math.cos(t0)), (x + r0 * math.sin(t1), G + a, z + r0 * math.cos(t1)), (x + r1 * math.sin(t1), G + b, z + r1 * math.cos(t1)), (x + r1 * math.sin(t0), G + b, z + r1 * math.cos(t0))], 0, 0, (i * 1.1, a))
            o.append(q.solid(colm))
        grid([(-5.5, G + 7.8, -29.2), (5.5, G + 7.8, -29.2), (5.5, G + 19.2, -29.2), (-5.5, G + 19.2, -29.2)], cloth_, 6); s.lamps = L; return o
    def render(s, cam, focus=20., blur=1., t=0.):
        s.t = t; im, m, zb = raster_solids(cam, s.sol, .5); im = np.where(m[..., None], im, 10.).astype(np.float32); coc = blur * 26. * abs(1 / 45. - 1 / focus) * focus / 6 * .5; far = cv2.GaussianBlur(im, (0, 0), max(.8, coc)); im = np.clip(cv2.resize(far, (W, H), interpolation=cv2.INTER_CUBIC) / 255, 0, 1)
        for i, p in enumerate(s.lamps[1:]): im = lamp(im, cam, p, t + i, blur)
        return np.clip(im, 0, 1)
def lamp(im, cam, p, t, blur=1.):
    q = cam.proj(np.asarray(p, float)[None])[0]
    if q[2] < 3 or not (-400 < q[0] < W + 400): return im
    k = cam.f / q[2]; yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; g = np.exp(-(((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (7 * k) ** 2)) * (.42 + .03 * math.sin(t * 17)); im = im + cv2.resize(g, (W, H))[..., None] * np.array([.22, .55, .95], np.float32); lay = np.zeros((H, W), np.float32); cv2.ellipse(lay, ((float(q[0]), float(q[1])), (float(1.1 * k), float((2.2 + .3 * math.sin(t * 13)) * k)), 0.), 1., -1, cv2.LINE_AA); a = cv2.GaussianBlur(lay, (0, 0), 3 + 4 * blur)[..., None]; return im * (1 - a) + np.array([.55, .90, 1.], np.float32) * a

# ---------------------------------------------------------------- Italy: seven hills, and the city that grows on them
HILLS = [(-46, -96, 40, 17), (-14, -120, 44, 24), (26, -104, 40, 20), (60, -124, 44, 25), (-78, -128, 46, 22), (6, -78, 34, 11), (44, -72, 32, 9)]
def hill(x, z, r, h, seed):
    n, m = 28, 7; g = np.random.default_rng(seed); P = Pile(); w = 1 + .12 * np.sin(np.arange(n) * 3 * 2 * np.pi / n + g.uniform(0, 6)); f = lambda i, j: np.array([x + r * w[i % n] * math.sin(i * 2 * np.pi / n) * math.cos(j / m * math.pi / 2), GROUND - .5 + h * math.sin(j / m * math.pi / 2) ** .8, z + r * w[i % n] * .8 * math.cos(i * 2 * np.pi / n) * math.cos(j / m * math.pi / 2)])
    for i in range(n):
        for j in range(m): P.quad([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], GRASS, .10 * math.sin(i * 2.1 + seed), (i * 6., j * 5.))
    return P
def temple(x, y, z, w, h, d, up=1., roof=TILE, yaw=0.):
    """A columned temple. up: how much of it there is, 0 to 1."""
    P = Pile()
    if up <= .02: return P
    P.box(x, y - 3, z, w + 3, 4.2, d + 3, MARBLE_); P.box(x, y + 1.2, z - 1.5, w * .74, h * .62 * up, d * .7, MARBLE_, tone=-.62); n = max(4, int(w // 3.4))
    for i in range(n): P.col(x + (i - (n - 1) / 2) * w / (n - .4), y + 1.2, z + d / 2 - .6, .72, h * .62 * up, MARBLE_, 7)
    P.box(x, y + 1.2 + h * .62 * up, z, w + 1, h * .11 * up, d + 1, MARBLE_); P.gable(x, y + 1.2 + h * .73 * up, z, w + 1.4, h * .27 * up, d + 1.2, MARBLE_, roof); return P
TEMPLES = [(1, 0, 19, 20, 14), (3, 0, 21, 19, 14), (2, -4, 15, 15, 12), (0, 3, 17, 16, 12), (4, 0, 17, 15, 12), (5, -2, 14, 14, 10), (6, 2, 13, 12, 10)]      # hill, across, width, height, depth
class Italy(Shore):
    """The coast of Italy: `up` is a function of a temple's number, 0 when it is not there yet and 1 when it is built."""
    def __init__(s, pal, tones, sun, line=-46., **k): super().__init__(pal, line=line, **dict(dict(trees=0, bushes=0), **k)); s.pt = painter(tones, sun, 9); s.hl = [hill(x, z, r, h, i).solid(s.pt) for i, (x, z, r, h) in enumerate(HILLS)]; [setattr(q, "c", np.array([HILLS[i][0], 0., HILLS[i][1]])) for i, q in enumerate(s.hl)]
    def spot(s, i): j, dx, w, h, d = TEMPLES[i]; x, z, r, hh = HILLS[j]; return np.array([x + dx, GROUND + hh * .97, z + r * .10]), h
    def render(s, cam, focus=30., blur=1., t=0., turn=0., up=lambda i: 1.):
        im = super().render(cam, focus, blur, t, turn); coc = lambda d: blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6; o = list(s.hl); s.pt.state["t"] = t
        for i, (j, dx, w, h, d) in enumerate(TEMPLES):
            u = up(i)
            if u > .02: p, _ = s.spot(i); q = temple(p[0], p[1] - GROUND - .4, p[2], w, h, d, u).solid(s.pt); q.c = p * [1, 0, 1] + [0, 0, 4.]; o.append(q)
        r = np.random.default_rng(5)
        return np.clip(paint3d(im, cam, o, None, coc), 0, 1)

_made = {}
def once(name, make):
    if name not in _made: _made[name] = make()
    return _made[name]
GRASSY = lambda x, z: z > -20 and abs(x) > 17
def beach(mood="day"):
    if mood == "day": return once("b", lambda: Shore(MORNING, seed=11, trees=0, bushes=46, keep=GRASSY, sun_az=(-.42, .10), ridge=.9))
    return once("bl", lambda: Shore(LEGEND, seed=11, trees=0, bushes=46, keep=GRASSY, sun_az=(.34, .055), ridge=.9))
def troy(mood="day", gate=False):
    if mood == "fire": return once("tf", lambda: Troy(BURN, FIREP, (.2, .4, 1.), True, True, seed=7, bushes=30))
    if mood == "legend": return once("tl", lambda: Troy(LEGEND, DUSKP, (-.8, .5, .5), True, seed=7))
    return once("td%d" % gate, lambda: Troy(MORNING, DAYP, (-.7, .65, .55), gate, seed=7))
def sea(mood="day"): return once("s" + mood, lambda: Shore(dict(day=CLEAR, legend=LEGEND)[mood], all_sea=True, seed=13, trees=0, bushes=0, sun_az=(.30, .09) if mood == "legend" else (-.35, .30), ridge=1.))
def italy(mood="day"): return once("i" + mood, lambda: Italy(dict(day=CLEAR, legend=LEGEND)[mood], dict(day=DAYP, legend=DUSKP)[mood], (-.7, .6, .6), seed=17, sun_az=(-.5, .22) if mood == "day" else (-.30, .10)))
def crossing(): return once("ix", lambda: Italy(LEGEND, DUSKP, (-.7, .6, .6), all_sea=True, seed=17, sun_az=(-.30, .10)))      # the same coast from out at sea
def hall(): return once("h", Hall)
