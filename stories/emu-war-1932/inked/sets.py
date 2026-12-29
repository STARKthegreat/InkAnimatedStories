"""Where it happens: the wheat, the farm, the bare block, the army's camp at night, and a map."""
from inkedkit import *
from inkedkit.bg import Solid, noise, dabs, lookup
from cast import *
from wheat import field, Row
from props import *

DAY = dict(sky=[(-.02, "#fbe6b8"), (.05, "#f6e3c0"), (.16, "#cfe0d2"), (.34, "#8fc4cf"), (.62, "#4f9fbd"), (1.0, "#2f7fa8")], ridge="#7fa3b5", ridge2="#a9bcae", far="#f2c768", mid="#dba63e", near="#a8702a", shade="#7a4a2a", bush="#5d6b3a", bushl="#9aa05a", tree="#55683f", sun="#fff4d2")
HOT = dict(DAY, sky=[(-.02, "#ffe39a"), (.06, "#ffd98f"), (.18, "#fbc98a"), (.40, "#eeb189"), (.7, "#d99a8c"), (1.0, "#b98594")], ridge="#c08a86", ridge2="#dba37f", far="#f5bf5a", mid="#d8922f", near="#95561f", shade="#6a3426", tree="#7a5a48", sun="#fff0c0")
EVE = dict(DAY, sky=[(-.02, "#ffc070"), (.05, "#ff9f5e"), (.15, "#f0785a"), (.32, "#b85a72"), (.58, "#6b4a80"), (1.0, "#3a3468")], ridge="#6b4568", ridge2="#9a5668", far="#e89a48", mid="#b8682f", near="#5e3228", shade="#33203a", bush="#3a2f45", bushl="#8a5a4c", tree="#43304e", sun="#ffe0a0")
DIRT = dict(DAY, sky=[(-.02, "#f7e0bd"), (.06, "#efdcc0"), (.20, "#d5d9cb"), (.42, "#a3c4c9"), (1.0, "#5c9ab2")], far="#d9a878", mid="#b97a4c", near="#8a4f35", shade="#5b3030", bush="#6b6a42", bushl="#a59a66", tree="#6d6a4c")
NIGHTC = dict(NIGHT, far="#3a4468", mid="#2b3252", near="#1c203a", shade="#0d1024")
_made = {}
def once(name, make):
    if name not in _made: _made[name] = make()
    return _made[name]
ACROSS = lambda z0=-30: (lambda x, z: z < z0)
def day(): return once("day", lambda: Plain(DAY, seed=11, sun_az=(.30, .42), trees=12, bushes=0, ridge=.7))
def hot(): return once("hot", lambda: Plain(HOT, seed=12, sun_az=(-.14, .22), trees=9, bushes=0, ridge=.7))
def eve(): return once("eve", lambda: Plain(EVE, seed=13, sun_az=(.10, .085), trees=12, bushes=0, ridge=.7))
def dirt(huts=True): return once(("dirt", huts), lambda: Plain(DIRT, seed=14, sun_az=(.34, .5), trees=6, bushes=90, keep=lambda x, z: z < -26 and not (abs(x + 12) < 42 and z > -80), ridge=.6, huts=farm(-16, -62) if huts else None))
def night(): return once("night", lambda: Plain(NIGHTC, seed=15, stars=True, moon=(-.17, .40), trees=9, bushes=60, keep=lambda x, z: z < -30 and not (abs(x - 13) < 22 and z > -60), ridge=.7, huts=tent(13, -34)))
def dayfarm(pal=DAY, x=20, z=-75, key="dayfarm"): return once(key, lambda: Plain(pal, seed=16, sun_az=(-.30, .42), trees=7, bushes=0, ridge=.7, huts=farm(x, z)))

# ---------------------------------------------------------------- painted buildings
def _quad(P, paint, n=2): V = np.array(P, float); return Solid(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), paint)
def farm(x, z, wreck=False, sun=(.6, .6, .55)):
    """Weatherboard house with a red tin roof and a veranda, a water tank, a windmill tower."""
    tx = dabs(77, 4200, 1024, 20, 90, .16); c = lambda h: np.array(bgr(h), np.float32); G = GROUND; w, d, h = 17., 12., 11.5; o = []
    def wall(lit):
        def p(a, q, n):
            y = q[:, 1] - G; t = lookup(tx, q[:, 0] * 30 + q[:, 2] * 30, y * 40) - .5; k = c("#efe0bf") * lit + t[:, None] * 26; k = np.where((((y * .9) % 1) < .12)[:, None], k * .74, k); u = a[:, 0]
            if lit > .9:
                dr = (np.abs(u - .46) < .055) & (y < 8.2); k[dr] = c("#5a2a22"); k[(np.abs(np.abs(u - .46) - .062) < .008) & (y < 8.6)] = c("#7a3a2a")
                for cx in (.20, .74): wi = (np.abs(u - cx) < .075) & (np.abs(y - 6.2) < 1.9); k[wi] = c("#3f6478"); k[(np.abs(np.abs(u - cx) - .078) < .009) & (np.abs(y - 6.2) < 2.2) | (np.abs(u - cx) < .078) & (np.abs(np.abs(y - 6.2) - 2.0) < .22) | (np.abs(u - cx) < .006) & (np.abs(y - 6.2) < 1.9)] = c("#fff4da")
            return k
        return p
    def roof(lit):
        def p(a, q, n): t = lookup(tx, a[:, 0] * 900, a[:, 1] * 300) - .5; r = .5 + .5 * np.sin(a[:, 0] * 150); return (c("#b8432f") * lit + t[:, None] * 40) * (.80 + .20 * r)[:, None]
        return p
    f, b = z + d, z - d; o.append(_quad([(x - w, G, f), (x + w, G, f), (x + w, G + h, f), (x - w, G + h, f)], wall(1.))); o.append(_quad([(x + w, G, f), (x + w, G, b), (x + w, G + h, b), (x + w, G + h, f)], wall(.72))); o.append(_quad([(x - w, G, b), (x - w, G, f), (x - w, G + h, f), (x - w, G + h, b)], wall(.66)))
    e = 2.4; rh = 8.; o.append(_quad([(x - w - e, G + h - .4, f + e), (x + w + e, G + h - .4, f + e), (x + w * .55, G + h + rh, z), (x - w * .55, G + h + rh, z)], roof(1.))); o.append(_quad([(x + w + e, G + h - .4, f + e), (x + w + e, G + h - .4, b - e), (x + w * .55, G + h + rh, z), (x + w * .55, G + h + rh, z)], roof(.74))); o.append(_quad([(x - w - e, G + h - .4, b - e), (x - w - e, G + h - .4, f + e), (x - w * .55, G + h + rh, z), (x - w * .55, G + h + rh, z)], roof(.70)))
    o.append(_quad([(x - w - 1, G + h - 2.6, f + 9), (x + w + 1, G + h - 2.6, f + 9), (x + w + 1, G + h - .6, f), (x - w - 1, G + h - .6, f)], roof(.92)))
    for px in np.linspace(x - w, x + w, 5): o.append(_quad([(px - .35, G, f + 8.6), (px + .35, G, f + 8.6), (px + .35, G + h - 2.6, f + 8.6), (px - .35, G + h - 2.6, f + 8.6)], lambda a, q, n: np.tile(c("#fff0d0"), (len(a), 1))))
    # tank on a stand
    th = np.linspace(0, 2 * np.pi, 28, endpoint=False); cx, cz, r = x + w + 9, z + 5, 5.; V = np.array([(cx + r * math.sin(t), G + y, cz + r * math.cos(t)) for y in (4, 14) for t in th] + [(cx, G + 15.4, cz)]); T = [[i, (i + 1) % 28, 28 + (i + 1) % 28] for i in range(28)] + [[i, 28 + (i + 1) % 28, 28 + i] for i in range(28)] + [[28 + i, 28 + (i + 1) % 28, 56] for i in range(28)]; sn = nrm(np.array(sun))
    o.append(Solid(V, T, np.zeros((57, 2)), lambda a, q, n: (c("#9fb0ac") * np.clip(.62 + .5 * (n @ sn), .45, 1.1)[:, None]) * np.where((((q[:, 1] - G) * .8) % 1) < .22, .82, 1.)[:, None])); o.append(_quad([(cx - 4, G, cz), (cx + 4, G, cz), (cx + 4, G + 4, cz), (cx - 4, G + 4, cz)], lambda a, q, n: np.tile(c("#6b4028"), (len(a), 1)) * np.where(np.abs(((a[:, 0] * 3) % 1) - .5) > .3, 1., .55)[:, None]))
    return o
def windmill(x, z, t, h=30., k=1.):
    """A water-pump windmill, drawn as an inked thing so its blades can turn."""
    o = []; G = GROUND; top = np.array([x, G + h, z])
    for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1)): o.append(tube([(x + sx * 3.2, G, z + sz * 3.2), top], .22, "gunmetal", "spear", 6))
    for f in (.25, .5, .75): r = 3.2 * (1 - f); o.append(tube([(x - r, G + h * f, z + r), (x + r, G + h * f, z + r)], .14, "gunmetal", "spear", 5)); o.append(tube([(x - r, G + h * f, z + r), (x + r * .72, G + h * (f + .2), z + r * .72)], .10, "gunmetal", "spear", 5))
    c = top + [0, .5, 1.6]
    for i in range(12):
        a = t * 2.2 + i * math.pi / 6; d = np.array([math.cos(a), math.sin(a), 0]); n = np.array([-d[1], d[0], .5]); V = np.array([c + d * 1.4 - n * .35, c + d * 5.2 - n * .95, c + d * 5.4 + n * .95, c + d * 1.4 + n * .35]); o.append(Mesh(V, np.array([[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]]), np.full(4, ID["cream_d"]), "spear", contour=False))
    o.append(box((.2, 3.2, 4.2), "red_d", top + [0, .5, -4.])); o.append(tube([top + [0, .5, -2.5], c], .2, "gunmetal", "spear", 6)); return o
def tent(x, z):
    c = lambda h: np.array(bgr(h), np.float32); G = GROUND; w, h, d = 13., 16., 14.
    def cv_(l): return lambda a, q, n: c("#c9a35e") * l * (1 - .35 * np.clip((q[:, 1:2] - G) / h, 0, 1)) + 14 * np.sin(q[:, 0:1] * 1.7 + q[:, 2:3])
    return [_quad([(x - w, G, z + d), (x + w, G, z + d), (x, G + h, z + d), (x, G + h, z + d)], cv_(1.)), _quad([(x - 2.6, G, z + d + .1), (x + 2.6, G, z + d + .1), (x, G + h * .72, z + d + .1), (x, G + h * .72, z + d + .1)], lambda a, q, n: np.tile(c("#ffd48a"), (len(a), 1))), _quad([(x - w, G, z - d), (x - w, G, z + d), (x, G + h, z + d), (x, G + h, z - d)], cv_(.55)), _quad([(x + w, G, z + d), (x + w, G, z - d), (x, G + h, z - d), (x, G + h, z + d)], cv_(.45))]

# ---------------------------------------------------------------- the map: Australia on old paper
AUS = [(113.7, -22.6), (114.2, -26.3), (113.6, -26.7), (114.6, -28.8), (115.7, -31.6), (115.0, -34.2), (117.9, -35.1), (120.0, -33.9), (123.6, -33.9), (124.2, -33.0), (126.1, -32.3), (129.0, -31.7), (131.2, -31.5), (134.2, -32.7), (135.2, -34.6), (136.0, -34.8), (137.8, -32.6), (137.0, -35.2), (138.1, -34.3), (138.5, -35.6), (139.7, -36.9), (140.6, -38.0), (143.5, -38.8), (144.9, -37.9), (146.4, -39.1), (149.9, -37.5), (150.8, -34.8), (152.5, -32.4), (153.6, -28.6), (153.1, -25.9), (150.8, -23.4), (149.2, -20.9), (146.4, -19.0), (145.4, -15.0), (143.8, -14.4), (142.5, -10.7), (141.6, -13.0), (141.6, -15.0), (140.9, -17.4), (139.2, -17.4), (135.9, -15.0), (136.8, -12.2), (133.0, -11.4), (130.9, -12.4), (129.6, -14.9), (128.2, -14.9), (126.0, -14.0), (123.6, -16.4), (122.2, -18.0), (121.0, -19.6), (117.3, -20.7)]
TAS = [(144.7, -40.7), (148.3, -40.9), (148.0, -43.0), (146.8, -43.6), (145.4, -42.4)]
@functools.lru_cache(None)
def map_sheet():
    """2400 x 2400 painted map, and where a longitude and latitude land on it."""
    S = 3200; k = 46.; P = lambda q: np.array([(np.asarray(q, float)[:, 0] - 110) * k * .92 + 570, (-np.asarray(q, float)[:, 1] - 8) * k + 780]).T; r = noise((S, S), 256, 3, 5); d = cv2.resize(dabs(5, 5200, 1024, 30, 120, .3), (S, S)); im = np.array(bgr("#9fc3bd"), np.float32) * (.90 + .16 * r[..., None]) + (d[..., None] - .5) * 16
    def fill(poly, col, tex=22): m = np.zeros((S, S), np.uint8); cv2.fillPoly(m, [np.round(poly * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m[..., None] / 255.; return im * (1 - m) + (np.array(bgr(col), np.float32) + (d[..., None] - .5) * tex) * m, m
    from inkedkit.ink3d import catmull, pen
    A = catmull(P(AUS), 6, closed=True); T = catmull(P(TAS), 6, closed=True)
    for o in (26, 14): im2 = im.copy(); [cv2.polylines(im2, [np.round(q * 16).astype(np.int32)], True, bgr("#7fa9a6"), o * 2, cv2.LINE_AA, 4) for q in (A, T)]; im = im * .5 + im2 * .5
    im, mA = fill(A, "#ecd39a"); im, _ = fill(T, "#ecd39a"); wa = np.zeros((S, S), np.uint8); x = P([(129.0, 0)])[0, 0]; wa[:, :int(x)] = 255; w = (wa[..., None] / 255.) * mA; im = im * (1 - w) + (np.array(bgr("#dd8a45"), np.float32) + (d[..., None] - .5) * 30) * w
    im = np.ascontiguousarray(im); ink = (22, 16, 40); [pen(im, np.r_[q, q[:2]], 9, 3, ink, 8, 1.2, 1, .4) for q in (A, T)]
    for a, b in (((129, -14.9), (129, -31.7)), ((129, -26), (141, -26)), ((138, -16.6), (138, -26)), ((141, -26), (141, -38)), ((141, -29), (153, -28.6)), ((141, -34.1), (149.9, -37.5))): q = P([a, b]); [pen(im, q[0] + (q[1] - q[0]) * np.array([[u], [u + .02], [u + .04]]), 5, 1, ink, 4, .4, 1, .1) for u in np.arange(0, .97, .075)]
    return im.clip(0, 255).astype(np.float32) / 255, P
def map_view(cx, cy, wide, turn=0.):
    """The map seen from straight above: centre in map pixels, how many map pixels span the picture, tilt in degrees."""
    im, P = map_sheet(); s = W / wide; a = math.radians(turn); M = np.array([[s * math.cos(a), -s * math.sin(a), 0], [s * math.sin(a), s * math.cos(a), 0]]); M[:, 2] = np.array([W / 2, H / 2]) - M[:, :2] @ [cx, cy]; o = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); return o, M
def stamp(im, text, c, size, col="#5a2418", turn=0., k=1.):
    """Lettering set on the picture, in the story's own font."""
    M = words_mask(text, 1400, 420, 150); s = size / 150 * k; a = math.radians(turn); A = np.array([[s * math.cos(a), -s * math.sin(a), 0], [s * math.sin(a), s * math.cos(a), 0]]); A[:, 2] = np.asarray(c, float) - A[:, :2] @ [700, 210]; m = cv2.warpAffine(M, A, (W, H), flags=cv2.INTER_AREA)[..., None] / 255.; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
