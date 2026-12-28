"""Where it happens: the homestead below Mount Kenya in the drought, in the storm and after the rain; the dry river; the earth that opens."""
import functools
from inkedkit import *
from inkedkit import draw as _draw
from inkedkit.bg import noise, lookup

DROUGHT = dict(sky=[(-.02, "#fbe3b4"), (.06, "#f6d2a0"), (.20, "#ecc3a0"), (.45, "#cfbfb2"), (1.0, "#9db4c4")], ridge="#a98d8c", ridge2="#c9a68e", far="#ebbd78", mid="#cf8a4a", near="#8c4f36", shade="#573a45", bush="#6d4f42", bushl="#b8915a", tree="#6b5048", sun="#fff4d2")
STORM = dict(sky=[(-.02, "#7d8cab"), (.06, "#5f7196"), (.20, "#445479"), (.45, "#2d385d"), (1.0, "#1a2142")], ridge="#3a4768", ridge2="#4d5d80", far="#6d6c84", mid="#5a4c60", near="#332b3d", shade="#191b33", bush="#242e48", bushl="#4a5c80", tree="#212a45", sun="#dfe9ff")
GREEN = dict(sky=[(-.02, "#eef4e4"), (.06, "#cfe8ec"), (.20, "#a3d3e8"), (.50, "#70b4dc"), (1.0, "#4a91c6")], ridge="#5f8f96", ridge2="#86b098", far="#b4cf6c", mid="#76a848", near="#3f7040", shade="#234a44", bush="#2b6a42", bushl="#93c85e", tree="#2f604a", sun="#fff7d6")
GOLD = dict(GREEN, sky=[(-.02, "#ffe1a0"), (.07, "#fccb92"), (.20, "#eeb8a2"), (.45, "#b3b6d0"), (1.0, "#6e97c6")], ridge="#7d8aa0", ridge2="#a99f98", far="#d6cf6c", mid="#86a548", near="#44683c", sun="#fff0c0")
MOUNT = {"dry": ("#8f8fae", "#6f6f96", "#f3ece6"), "storm": ("#39466c", "#2b355a", "#8f9dc0"), "green": ("#6d8fb8", "#527299", "#ffffff"), "gold": ("#8d8fb8", "#6d6f9c", "#fff1dc")}
HUTS = {"dry": dict(wall="#a8623e", wall_d="#573845", band="#a8623e", straw="#d6a55a", straw_d="#74503f", dark="#2c1c2a"), "storm": dict(wall="#54506e", wall_d="#262845", band="#54506e", straw="#6d6f8c", straw_d="#2d3050", dark="#12142a"),
        "green": dict(wall="#a5643c", wall_d="#4c3a4c", band="#a5643c", straw="#c9a24e", straw_d="#6b5a3e", dark="#241c2c"), "gold": dict(wall="#b8683c", wall_d="#5a3a4c", band="#b8683c", straw="#e0ae54", straw_d="#7a5a44", dark="#2a1c2c")}

class Highland(Plain):
    """The kit's plain, with Mount Kenya's two peaks standing over the ridges."""
    def __init__(s, pal, mood, mount=None, **k): super().__init__(pal, **k); s.mc = [np.array(bgr(q), np.float32) for q in MOUNT[mood]]; s.mount = mount or (.10, .62, .205); g = noise((1, 1024), 90, 41, 5)[0]; s.jag = (g - g.mean()) * 2
    def _sky(s, el, az, p, t):
        im = super()._sky(el, az, p, t); c2 = s._c2; a0, w, h = s.mount; u = (az - a0) / w; au = np.abs(u); j = np.interp((u + 1) * 511, np.arange(1024), s.jag)
        pk = lambda c, b, q: np.maximum(0, 1 - np.abs(u - c) / b) ** q; rg = 1 + .30 * j; prof = h * (.46 * np.clip(1 - au, 0, 1) ** 1.15 + .54 * np.maximum.reduce([pk(-.035, .15, 1.25), .84 * pk(.075, .12, 1.1), .60 * pk(-.17, .16, 1.2), .52 * pk(.23, .15, 1.3)]) * rg + .05 * j * np.clip(1.1 - au, 0, 1)); m = np.clip((prof - el) / .003, 0, 1) * (au < 1)
        lit = np.clip(((u - .02 + .10 * j) * -6 + (c2 - .5) * 2.2 + 1.2 * np.sin((el / h) * 19 + u * 23)) * .6 + .5, 0, 1); snow = np.clip((el / h - .60 + .16 * j + (c2 - .5) * .16 + .10 * np.sin(u * 60 + 3 * j) + .35 * au) * 9, 0, 1); col = s.mc[0] * lit[..., None] + s.mc[1] * (1 - lit[..., None]); col = col * (1 - snow[..., None]) + (s.mc[2] * (.80 + .20 * lit[..., None])) * snow[..., None]; hz = np.clip(1 - el / (h * .55), 0, 1)[..., None] * .55
        low = np.array(bgr(s.pal["sky"][0][1]), np.float32); col = col * (1 - hz) + low * hz + ((c2 - .5) * 9)[..., None]; m = m[..., None]; return im * (1 - m) + col * m

def granary(x, z, pal, seed=0):
    """A small store on legs, out of reach of rats and damp."""
    o = hut(x, z, r=7.5, wall=9, apex=21, eave=10.5, seed=seed, door=9., pal=pal)
    for s in o: s.V[:, 1] += 5.5; s.c = s.V.mean(0)
    for i in range(5): a = i * 1.257; m = tube([(x + 6 * math.sin(a), GROUND, z + 6 * math.cos(a)), (x + 6 * math.sin(a), GROUND + 6, z + 6 * math.cos(a))], .6, "wood", n=7); o.append(Solid(m.V, m.T, np.zeros((len(m.V), 1)), lambda a_, w, n: np.tile(np.array(bgr(pal["wall_d"]), np.float32), (len(a_), 1))))
    return o
def homestead(mood): p = HUTS[mood]; return sum([hut(x, z, seed=i, door=d, pal=p, r=r, wall=12, apex=39, eave=r + 8) for i, (x, z, d, r) in enumerate([(-50, -74, .55, 20), (47, -86, -.5, 21), (-14, -138, .1, 20), (104, -128, -.7, 20), (-118, -140, .7, 21), (62, -190, -.3, 20)])], []) + granary(20, -104, p, 3) + granary(-84, -112, p, 5)
_made = {}
def once(name, make):
    if name not in _made: _made[name] = make()
    return _made[name]
CLEAR = lambda x, z: z < -34 or (abs(x) > 34 and z < 6)
def village(mood):
    """'dry', 'storm', 'green' or 'gold': the same place, drawn once."""
    k = dict(huts=homestead(mood), keep=CLEAR)
    if mood == "dry": return once(mood, lambda: Highland(DROUGHT, mood, seed=11, sun_az=(-.30, .42), trees=5, bushes=150, **k))
    if mood == "storm": return once(mood, lambda: Highland(STORM, mood, seed=11, trees=5, bushes=190, water=puddles, **k))
    return once(mood, lambda: Highland(dict(green=GREEN, gold=GOLD)[mood], mood, seed=11, sun_az=(-.30, .42) if mood == "green" else (-.36, .12), trees=9, bushes=620, huts=k["huts"], keep=lambda x, z: z < -30 or abs(x) > 24))
def puddles(x, z): return 4.2 * (np.sin(x * .21 + 1.3) * np.sin(z * .33 + .4) + .5 * np.sin(x * .47 + z * .29) - .92)
def riverbed(): return once("river", lambda: Highland(dict(DROUGHT, mid="#c99a68", near="#94694c"), "dry", mount=(-.12, .60, .19), seed=23, sun_az=(.28, .40), trees=6, bushes=260, keep=lambda x, z: abs(x - 10 * math.sin(z * .025)) > 30, shade=lambda x, z: 5. - np.abs(np.abs(x - 10 * np.sin(z * .025)) - 27)))

# ---------------------------------------------------------------- cracked earth
@functools.lru_cache(None)
def _crackle(seed, cell, reach):
    from scipy.spatial import Voronoi
    r = np.random.default_rng(seed); n = int((2 * reach / cell)); g = np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) * cell - reach + r.uniform(-.42, .42, (n * n, 2)) * cell; v = Voronoi(g); o = []
    for a, b in v.ridge_vertices:
        if a < 0 or b < 0: continue
        A, B = v.vertices[a], v.vertices[b]
        if max(np.abs(A).max(), np.abs(B).max()) > reach or r.random() < .20: continue
        m = int(max(2, np.linalg.norm(B - A) / .55)); t = np.linspace(0, 1, m + 1)[:, None]; d = nrm(np.array([-(B - A)[1], (B - A)[0]])); P = A + (B - A) * t + d * (r.normal(0, .10, (m + 1, 1)) * np.sin(np.pi * t)); o.append((P, r.uniform(.5, 1.2)))
    return o
def crackle(im, cam, at=(0, 0), amt=1., reach=46., cell=3.4, seed=1, col="#4a2a26", w=.13, fade=70., near=None, grow=None):
    """Dried mud splitting into plates. grow(distance) -> 0..1 lets the cracks run outwards."""
    lay = np.zeros((H, W), np.float32)
    for P, ww in _crackle(seed, cell, reach):
        q = np.c_[P[:, 0] + at[0], np.full(len(P), GROUND), P[:, 1] + at[1]]; c = q.mean(0); g = 1. if grow is None else grow(math.hypot(c[0] - at[0], c[2] - at[1]))
        if g <= .03: continue
        s = cam.proj(q)
        if s[:, 2].min() < 3 or s[:, 0].max() < -40 or s[:, 0].min() > W + 40 or s[:, 1].min() > H + 40: continue
        z = s[:, 2].mean(); th = w * ww * g * cam.f / z; al = np.clip(1.3 - z / fade, 0, 1) * min(1, th / 1.2)
        if al <= .03: continue
        n = len(s); wd = np.maximum(th * (.35 + .65 * np.sin(np.pi * np.linspace(.08, .92, n))), .9) * .5; d = np.gradient(s[:, :2], axis=0); nn = np.stack([-d[:, 1], d[:, 0] * 1.], 1); nn /= np.hypot(*nn.T)[:, None] + 1e-9; poly = np.concatenate([s[:, :2] + nn * wd[:, None], (s[:, :2] - nn * wd[:, None])[::-1]]); cv2.fillPoly(lay, [np.round(poly * 16).astype(np.int32)], float(al), cv2.LINE_AA, 4)
    a = lay[..., None] * .82 * amt; return im * (1 - a) + np.array(bgr(col), np.float32) / 255 * a

# ---------------------------------------------------------------- the earth opens
class Unseen(Obj):
    """Ground that isn't drawn, but hides whatever is under it."""
    def draw(s, *a, **k): return None
def ground_lid(c, R_):
    """Unseen ground round a pit of radius R_: hides what is under it, with a step down so the broken plates still show."""
    th = np.linspace(0, 2 * np.pi, 48, endpoint=False); P = [(R_, -.04), (R_, -.8), (R_ * 1.2, -.8), (R_ * 1.2, 0)] + [(R_ * 1.2 + q, 0) for q in (2., 5., 9., 14., 30.)]; V = np.array([(c[0] + r * math.sin(a), GROUND + y, c[1] + r * math.cos(a)) for r, y in P for a in th]); T = tris([[j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i] for j in range(len(P) - 1) for i in range(48)])
    return Unseen([Mesh(V, T, np.zeros(len(T), int), "prop")], at=(c[0], GROUND, c[1]), shadow=False, group="pit")
def sinkhole(c, R_=4.2, D=2.4, tilt=1., wet=False, seed=3, t=0., grade=None, heave=0., slabs=13):
    """A funnel of loose soil ringed by broken plates of earth that tip inwards. heave > 0 lifts the middle instead."""
    r = np.random.default_rng(seed); base, dk, lt = (("mud", "mud_d", "mud_l") if wet else ("soil", "soil_d", "soil_l")); nth, nr = 60, 15; V = []; cx, cz = c; ph = r.uniform(0, 6.3, 4)
    for i in range(nr):
        q = (i / (nr - 1)) ** .9
        for k in range(nth): a = 2 * math.pi * k / nth; rr = R_ * q * (1 + (.06 * math.sin(3 * a + ph[0]) + .04 * math.sin(7 * a + ph[1])) * (1 - q ** 6)); y = -D * (1 - q) ** 1.05 + heave * math.exp(-(q / .45) ** 2) + .10 * math.sin(9 * a + 14 * q + ph[2]) * (1 - q) * min(1, D + heave) - .06; V.append((cx + rr * math.sin(a), GROUND + y, cz + rr * math.cos(a)))
    T = tris([[i * nth + k, i * nth + (k + 1) % nth, (i + 1) * nth + (k + 1) % nth, (i + 1) * nth + k] for i in range(nr - 1) for k in range(nth)]); m = Mesh(np.array(V), T, np.full(len(T), ID[dk]), "prop", border=False); m.A = np.array(V) - [cx, GROUND, cz]
    def paint(a): rr = np.hypot(a[:, 0], a[:, 2]) / R_; th = np.arctan2(a[:, 0], a[:, 2]); n = np.sin(rr * 26 + 3 * np.sin(th * 5) + t * 5) + .7 * np.sin(th * 17 + rr * 9); return np.where(n > 1.15, ID[base], ID[dk])
    m.paint = paint; m.edges = [] if heave else [ID[base]]; o = [weld(m)]; an = np.linspace(0, 2 * math.pi, slabs, endpoint=False) + r.uniform(-.12, .12, slabs)
    for i, a in enumerate(an):                                  # each plate hinges on its outer edge
        w = (2 * math.pi / slabs) * .43 * r.uniform(.82, 1.05); out, inn = R_ * r.uniform(1.04, 1.18), R_ * r.uniform(.56, .74); dn = tilt * r.uniform(16, 40); th_ = .55; P = []
        for lay in (0, 1):
            for rad, aa in ((out, a - w), (out, a + w), (inn, a + w * .8), (inn * 1.06, a), (inn, a - w * .8)): P.append((rad, aa, -lay * th_))
        Q = []
        for rad, aa, y in P: d = out - rad; ca, sa = math.cos(math.radians(dn)), math.sin(math.radians(dn)); Q.append((cx + (out - d * ca + y * sa) * math.sin(aa), GROUND + .05 + (heave * .5 if heave else 0) * math.exp(-((rad / R_) / .8) ** 2) - (d * sa if not heave else -d * sa * .8) + y * ca, cz + (out - d * ca + y * sa) * math.cos(aa)))
        F = [(0, 1, 2), (0, 2, 3), (0, 3, 4)] + [(5, 7, 6), (5, 8, 7), (5, 9, 8)]; M = [ID[lt if i % 3 == 0 else base]] * 3 + [ID[dk]] * 3
        for j in range(5): k = (j + 1) % 5; F += [(j, j + 5, k + 5), (j, k + 5, k)]; M += [ID[dk]] * 2
        o.append(Mesh(np.array(Q), np.array(F), np.array(M), "prop"))
    return Obj(o, at=(cx, GROUND, cz), group="pit", shadow=False, grade=grade, sdir=(-.5, .9, .5), shade=.8)
class Sunk(Fig):
    """Someone standing `depth` below the ground: cloth hangs past the surface and nothing shows under the soil."""
    def __init__(s, *a, soil=3., **k): super().__init__(*a, **dict(dict(group="pit"), **k)); s.soil = soil
    def prep(s, skirts):
        skirts.setdefault(s.sk, garment(s.look, seed=sum(map(ord, s.sk)) % 17)); g = _draw.GROUND; _draw.GROUND = -60.
        try: super().prep(skirts)
        finally: _draw.GROUND = g
        def cut(m, y): m = copy_mesh(m); m.T0 = m.T; m.T = np.where((m.V[m.T][:, :, 1].max(1) > y)[:, None], m.T, 0); return m
        s.ms = [cut(m, GROUND - s.soil) for m in s.ms]; s.sm = [cut(m, GROUND - .2) for m in s.sm]; return s
def copy_mesh(m): import copy; return copy.copy(m)
def weld(m):
    """Join points that sit on top of each other, so the poles of a ball and the bottom of a funnel shade smoothly."""
    _, k, inv = np.unique(np.round(m.V, 5), axis=0, return_index=True, return_inverse=True); inv = np.asarray(inv).ravel(); A = getattr(m, "A", None); T = inv[m.T]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); n = Mesh(m.V[k], T[ok], np.asarray(m.mat)[ok], m.name, m.contour, m.border)
    for q in ("paint", "edges"):
        if hasattr(m, q): setattr(n, q, getattr(m, q))
    if A is not None: n.A = A[k]
    return n
def clods(c, r0, r1, n, seed=1, wet=False, k=1.):
    """Loose lumps of earth."""
    r = np.random.default_rng(seed); return [weld(stone_ball(np.array([c[0] + q * math.sin(a), GROUND + .12, c[1] + q * math.cos(a)]), s, int(r.integers(0, 99)), ("mud", "mud_l") [i % 2] if wet else ("soil", "soil_l")[i % 2])) for i in range(n) for a, q, s in [(r.uniform(0, 6.28), r.uniform(r0, r1), k * r.uniform(.16, .5))]]

# ---------------------------------------------------------------- weather
def _rng(n, seed): return np.random.default_rng(seed).random((n, 6))
def rain(im, t, amt=1., slant=.13, seed=1, near=True):
    """Falling streaks in three depths, over the finished picture."""
    lay = np.zeros((H, W), np.float32)
    for n, ln, sp, th, al, sd in ((230, 70, 2300, 1, .34, 1), (90, 150, 3300, 2, .42, 2), (16 * near, 330, 4600, 5, .30, 3)):
        for u in _rng(int(n * amt), seed * 10 + sd): y = (u[0] * (H + 500) + t * sp * (.85 + .3 * u[1])) % (H + 500) - 250; x = u[2] * (W + 400) - 200 - (y - H / 2) * slant; l = ln * (.6 + .8 * u[3]); cv2.line(lay, (int((x + slant * l / 2) * 8), int((y - l / 2) * 8)), (int((x - slant * l / 2) * 8), int((y + l / 2) * 8)), float(al * (.5 + .5 * u[4])), th, cv2.LINE_AA, 3)
    a = cv2.GaussianBlur(lay, (0, 0), .8)[..., None]; return im * (1 - a) + np.array([.98, .92, .84], np.float32) * a
def ring3(im, cam, x, z, r, w, al, col=(.98, .92, .84)):
    th = np.linspace(0, 2 * np.pi, 40); q = cam.proj(np.c_[x + r * np.cos(th), np.full(40, GROUND + .03), z + r * np.sin(th)])
    if q[:, 2].min() < 2.5 or al <= .02: return im
    x0, y0 = np.floor(q[:, :2].min(0) - 8).astype(int); x1, y1 = np.ceil(q[:, :2].max(0) + 8).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 3 or y1 - y0 < 3: return im
    m = np.zeros((y1 - y0, x1 - x0), np.float32); cv2.polylines(m, [np.round((q[:, :2] - [x0, y0]) * 16).astype(np.int32)], True, 1., max(1, int(round(w * cam.f / q[:, 2].mean()))), cv2.LINE_AA, 4); m = m[..., None] * al; im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - m) + np.array(col, np.float32) * m; return im
def splashes(im, cam, t, amt=1., area=(-16, 16, -30, 14), seed=4, n=130):
    """Rings and little crowns where drops hit the ground."""
    im = np.ascontiguousarray(im).astype(np.float32); per = .42
    for i, u in enumerate(_rng(int(n * amt), seed)):
        k, a = divmod(t / per + u[0], 1.); v = np.random.default_rng(int(k) * 997 + i).random(3); x, z = area[0] + (area[1] - area[0]) * v[0], area[2] + (area[3] - area[2]) * v[1]; im = ring3(im, cam, x, z, .12 + .62 * a, .045, .62 * (1 - a))
        if a < .5:
            for j in range(4): an = j * 1.57 + v[2] * 6; h = .75 * math.sin(math.pi * a * 2) * (.6 + .5 * u[3]); q = cam.proj(np.array([[x + .30 * math.cos(an) * a * 2, GROUND + h, z + .30 * math.sin(an) * a * 2]]))[0]; s = .055 * cam.f / max(q[2], 3); (q[2] > 3 and s > .7) and cv2.circle(im, (int(q[0] * 8), int(q[1] * 8)), int(s * 8), (.98, .92, .84), -1, cv2.LINE_AA, 3)
    return im
def bolt(im, x, y0, y1, seed=1, al=1., w=9.):
    """A drawn fork of lightning with its glow."""
    r = np.random.default_rng(seed); lay = np.zeros((H, W), np.float32)
    def go(x, y, ye, w, dep):
        P = [(x, y)]
        while y < ye: y += r.uniform(45, 105); x += r.normal(0, 46); P.append((x, y)); (dep < 2 and r.random() < .33) and go(x, y, y + r.uniform(120, 330), w * .5, dep + 1)
        n = len(P); q = np.array(P, float); ww = w * np.linspace(1, .25, n); d = np.gradient(q, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1); nn /= np.hypot(*nn.T)[:, None] + 1e-9; cv2.fillPoly(lay, [np.round(np.r_[q + nn * ww[:, None], (q - nn * ww[:, None])[::-1]] * 8).astype(np.int32)], 1., cv2.LINE_AA, 3)
    go(x, y0, y1, w, 0); g = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 6, H // 6), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H)); a = np.clip(lay + g * 1.6, 0, 1)[..., None] * al; return im * (1 - a) + np.array([1., .97, .90], np.float32) * a

# ---------------------------------------------------------------- things people hold, and what grows
def dead_tree(x, z, h=22., seed=1, col="wood"):
    r = np.random.default_rng(seed); o = []
    def go(p, d, l, rad, dep):
        P = [p]; dd = d
        for i in range(5): dd = nrm(dd + r.normal(0, .13, 3) + [0, .05, 0]); P.append(P[-1] + dd * l / 5)
        o.append(tube(np.array(P), np.linspace(rad, rad * .62, 6), col, "prop", 9))
        if dep < 4:
            for j in range(2 if dep else 3): a = r.uniform(0, 6.28); go(P[-1] if j < 2 else P[3], nrm(dd + .85 * np.array([math.cos(a), r.uniform(-.1, .55), math.sin(a)])), l * r.uniform(.58, .78), rad * .60, dep + 1)
    go(np.array([x, GROUND - .3, z], float), np.array([.08, 1, 0]), h * .40, h * .042, 0); return o
def grass(x, z, n=12, h=1.8, seed=1, t=0., col=("grasscut", "reed")):
    r = np.random.default_rng(seed); o = []
    for i in range(n): b = np.array([x + r.normal(0, .5), GROUND - .05, z + r.normal(0, .4)]); l = h * r.uniform(.6, 1.2); s = r.normal(0, .35) + .10 * math.sin(t * 2.4 + i); o.append(dict(pts=np.array([b, b + [s * .3 * l, l * .55, 0], b + [s * l, l, .1]]), w=.10, col=col[i % 2], seed=i, inner=0))
    return o
class Tufts:
    """Grass, drawn as inked blades. spec: (x, z, height, seed)."""
    def __init__(s, spec, t=0., blur=0., n=11, grade=None): s.sp, s.t, s.blur, s.ms, s.shadow, s.group, s.z, s.n, s.grade = spec, t, blur, [], False, None, None, n, grade; s.L = [q for x, z, h, sd in spec for q in grass(x, z, n, h, sd, t)]; s.at = np.array([np.mean([p[0] for p in spec]), GROUND, np.mean([p[1] for p in spec])]); P = np.concatenate([q["pts"] for q in s.L]); s.ms = [Mesh(P, np.zeros((1, 3), int), np.zeros(1, int), "prop", contour=False, border=False)]
    def prep(s, skirts): return s
    def pos(s): return s.at
    def head(s): return s.ms[0].V[:1]
    def draw(s, cam, boil, k, sc=None, others=()):
        def mk(cv, cam_, W0, ppu): [lock(cv, cam_, W0, ppu * 1., boil, **q) for q in sorted(s.L, key=lambda q: q["pts"][0][2])]
        return render_obj(s.ms, cam, s.at, .8, boil, mk, scale=k, shade_k=0, pad=30, grade=s.grade)
def gourd(at, d=(0, 1, 0), k=1.):
    """A calabash. d points out of its mouth."""
    d = nrm(d); a = nrm(np.cross(d, X if abs(d[0]) < .9 else Z)); R = np.stack([a, d, np.cross(a, d)], 1); m = lathe([(0, 0), (.75 * k, .08 * k), (1.18 * k, .75 * k), (1.05 * k, 1.5 * k), (.52 * k, 2.15 * k), (.33 * k, 2.8 * k), (.42 * k, 3.2 * k), (.34 * k, 3.2 * k), (.25 * k, 2.8 * k)], "gourd", at, n=30, R=R); return m
def whisk(h, d, sway, k=1., col="cream"):
    """An elder's fly whisk: a wooden handle and a cow's tail. Returns meshes and the hair as locks."""
    d = nrm(d); top = h + d * 1.1; s = np.asarray(sway, float); return [tube([h - d * 1.1, h + d * 1.2], .15, "wood", "spear"), tube([h + d * .95, h + d * 1.35], .20, "ochred", "spear")], [dict(pts=np.array([top, top + d * .9 + s * .25 + [.10 * (j - 4), 0, 0], top + d * 1.2 + s * .8 + [.20 * (j - 4), -.7, .1], top + d * .9 + s * 1.3 + [.27 * (j - 4), -2.0 - .25 * math.cos(j), .1]]), w=.20, col=col, seed=j, inner=1, fat=.9) for j in range(9)]
def beadring(c, n, r=.62, k=.13):
    """Wanjiru's ear ring, a hoop of white and blue beads. n: the direction it faces."""
    n = nrm(n); a = nrm(np.cross(n, X if abs(n[0]) < .9 else Z)); b = np.cross(n, a); nu, nv = 121, 13; V, A = [], []
    for u in np.linspace(0, 2 * np.pi, nu):
        e = a * math.cos(u) + b * math.sin(u)
        for v in np.linspace(0, 2 * np.pi, nv)[:-1]: V.append(np.asarray(c, float) + e * (r + k * 1.35 * math.cos(v)) + n * k * .7 * math.sin(v)); A.append((u, math.cos(v), 0))
    q = nv - 1; m = Mesh(np.array(V), tris([[i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j] for i in range(nu - 1) for j in range(q)]), np.full(2 * (nu - 1) * q, ID["white"]), "prop"); m.A = np.array(A)
    def paint(a_): s_ = (a_[:, 0] / (2 * np.pi) * np.where(a_[:, 1] > .05, 34, 26)) % 1; return np.where(s_ < .13, ID["seam"], np.where(a_[:, 1] > .05, ID["white"], ID["bead"]))
    m.paint = paint; m.edges = []; return m
def rope(a, b, sag=.6, n=11, r=.07, col="cord"): return tube([lerp(a, b, u) - [0, sag * 4 * u * (1 - u), 0] for u in np.linspace(0, 1, n)], r, col, "spear", 7)
