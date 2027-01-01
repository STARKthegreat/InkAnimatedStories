"""Where it happens: an old town of coral stone on the Swahili coast, by day, dusk and night; the well at its edge; the beach; a cell; and rooms with niches in the walls."""
import functools
from inkedkit import *
from inkedkit.bg import noise, lookup, raster_solids, hut
G_ = GROUND

DAY = dict(sky=[(-.02, "#fbf0cf"), (.07, "#d9ecdf"), (.20, "#9fd8d8"), (.48, "#5fb3cd"), (1.0, "#3787b4")], ridge="#6f9f86", ridge2="#5fa9b8", far="#e4cd86", mid="#c39a52", near="#8a6238", shade="#3d4a4a", bush="#2f6b48", bushl="#9cc25e", tree="#2f6a4c", sun="#fff6d2", h1="#a8cfc6", h2="#86b9a4", h3="#5f9a78", mist="#eef3dc")
GOLD_ = dict(sky=[(-.02, "#ffe2a0"), (.07, "#fcc98a"), (.20, "#eeb492"), (.46, "#a9b4c6"), (1.0, "#5f94bd")], ridge="#8d9a74", ridge2="#b3a77f", far="#efb866", mid="#c98242", near="#83502f", shade="#3a3a56", bush="#3f6440", bushl="#b8b352", tree="#3f6244", sun="#ffeeb6", h1="#d8b58c", h2="#a8a07a", h3="#76885e", mist="#ffe3ae")
DUSK_ = dict(sky=[(-.02, "#ff9a4e"), (.07, "#ee6c4c"), (.20, "#b84a62"), (.46, "#5f3f76"), (1.0, "#27305e")], ridge="#5a4460", ridge2="#80505f", far="#c26a43", mid="#7c4238", near="#3f2b3e", shade="#1f2145", bush="#28374a", bushl="#7c5a50", tree="#2b3350", sun="#ffd08a", h1="#a8566a", h2="#6c4568", h3="#42385e", mist="#f0885a")
NIGHT_ = dict(sky=[(-.02, "#2f6a86"), (.07, "#26567a"), (.20, "#1b3d64"), (.46, "#122648"), (1.0, "#0a1430")], ridge="#1b3654", ridge2="#234a68", far="#355a6c", mid="#264156", near="#15283e", shade="#0a1328", bush="#103040", bushl="#2f6470", tree="#0f2a3c", sun="#fff3cf", h1="#28587a", h2="#1e4263", h3="#15304c", mist="#3f7c92")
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
MOODS = {"day": (DAY, dict(sun_az=(.55, .55))), "gold": (GOLD_, dict(sun_az=(-.42, .20), mist=.8)), "dusk": (DUSK_, dict(sun_az=(.12, .055), mist=.7)), "night": (NIGHT_, dict(stars=True, moon=(.16, .31), mist=.6)), "dawn": (DAWN_, dict(sun_az=(-.12, .06), mist=.8))}

# ---------------------------------------------------------------- houses of coral stone
LIT = dict(day=("#f4ead2", "#8d93b0"), gold=("#f8dcae", "#8c7690"), dusk=("#e8a98a", "#4c4470"), night=("#7d93b8", "#1b2748"), dawn=("#f2cdb4", "#7482a8"))
SUNS = dict(day=(.55, .62, .56), gold=(-.62, .42, .55), dusk=(.25, .30, -.6), night=(.35, .6, .45), dawn=(-.4, .35, .6))
def stonehouse(x, z, w=34., d=26., h=26., yaw=0., seed=0, mood="day", door=0., wins=None, floors=2, tint=None, lamp=False, arch=False, crown=True):
    """A flat-roofed house: whitewashed coral, a row of mangrove pole ends under each floor, shuttered windows, a carved door with a straight lintel (or an arch).
    door: how far along the front the door stands (world units from the middle), None for none. The front looks along yaw (0 = +z)."""
    r = np.random.default_rng(seed + 50); tx, tx2 = dabs(191, 4200, 1024, 20, 90, .30), dabs(192, 2600, 1024, 50, 190, .40); R = rot(Y, yaw); hi, lo = (np.array(bgr(q), np.float32) for q in LIT[mood]); tn = np.array(bgr(tint or ("#ffffff", "#fbeedd", "#fff3e0", "#f3ece6")[seed % 4]), np.float32) / 255; sun = nrm(np.array(SUNS[mood], float)); night = mood in ("night", "dusk"); at = np.array([x, G_, z]); fl = h / floors
    wins = wins if wins is not None else [(u, fl * (floors - 1) + fl * .34) for u in np.linspace(-w * .33, w * .33, 3 if w > 28 else 2)]; glow_ = [bool(lamp and r.random() < .5) for _ in wins]; V, T, A = [], [], []
    def face(P, fw, fh, k): i = len(V); V.extend(P); A.extend([(-fw / 2, 0, k), (fw / 2, 0, k), (fw / 2, fh, k), (-fw / 2, fh, k)]); T.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])
    X_, Z_ = w / 2, d / 2; face([(-X_, 0, Z_), (X_, 0, Z_), (X_, h, Z_), (-X_, h, Z_)], w, h, 0); face([(X_, 0, Z_), (X_, 0, -Z_), (X_, h, -Z_), (X_, h, Z_)], d, h, 1); face([(-X_, 0, -Z_), (-X_, 0, Z_), (-X_, h, Z_), (-X_, h, -Z_)], d, h, 2); face([(-X_, h, Z_), (X_, h, Z_), (X_, h, -Z_), (-X_, h, -Z_)], w, d, 3)
    if crown:                                                     # stepped merlons along the roof edge
        for sx, sz, ln, ax in ((0, Z_, w, 0), (X_, 0, d, 1), (-X_, 0, d, 1)):
            n = max(3, int(ln / 4.4))
            for i in range(n):
                c = (i + .5) / n * ln - ln / 2; a = ln / n * .34
                for hh, k in ((1.5, 1.), (2.5, .5)):
                    b = [(c - a * k, h), (c + a * k, h), (c + a * k, h + hh), (c - a * k, h + hh)]; P = [(u, y, sz) if ax == 0 else (sx, y, -u if sx > 0 else u) for u, y in b]; face(P, 2 * a, hh, 4 + ax)
    N = [(0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)]
    def paint(a, p, nn):
        u, v, k = a[:, 0], a[:, 1], np.round(a[:, 2]).astype(int); t, t2 = lookup(tx, u * 24 + k * 200 + seed * 90, v * 24) - .5, lookup(tx2, u * 8 + k * 300 + seed * 40, v * 8) - .5; L = np.array([np.clip(np.dot(R @ np.array(n_, float), sun) * .85 + .42, 0, 1) for n_ in N])[np.clip(k, 0, 5)]; l = np.clip(L + t * .16 + t2 * .22, 0, 1); al = np.full((len(a), 3), 1., np.float32) * tn; bare = t2 + .5 * t > .27; al[bare] *= np.array([.80, .88, .94], np.float32); al *= (1 - .22 * np.clip(1 - v / 4.5, 0, 1) * (.6 + t))[:, None]
        fr = k == 0; dark = np.zeros(len(a), bool); wood = np.zeros(len(a), np.float32); lit = np.zeros(len(a), bool)
        for q in range(1, floors + 1): y0 = fl * q - 1.1; m = (k < 3) & (np.abs(v - y0) < .42) & (np.abs(((u / 1.9) % 1) - .5) < .24); al[m] *= .42; m = (k < 3) & (np.abs(v - y0 - .62) < .10); al[m] *= .72
        if door is not None:
            du, dv = np.abs(u - door), v; dw, dh = 3.6, 13.2; top = dh + (2.6 * np.sqrt(np.clip(1 - (du / dw) ** 1.5, 0, 1)) if arch else 0); fm = fr & (du < dw + 1.15) & (dv < top + 1.7); al[fm] = np.array([.30, .42, .60]); m = fm & ((np.abs(((dv + du) * .9 % 1) - .5) < .16) | (np.abs(du - dw - .55) < .09)); al[m] *= .55; m = fr & (du < dw) & (dv < top); al[m] = np.array([.20, .30, .47]); g = m & ((np.abs(du) < .14) | (np.abs(((dv / 3.1) % 1) - .5) > .47)); al[g] *= .45; s_ = m & (np.hypot(((du % 1.75) - .87), ((dv % 1.55) - .78)) < .20); al[s_] = np.array([.35, .62, .80])
        for (wu, wv), gl in zip(wins, glow_):
            du, dv = np.abs(u - wu), v - wv; m = fr & (du < 2.1) & (dv > -.5) & (dv < 6.2); al[m] = np.array([.32, .44, .60]); m = fr & (du < 1.65) & (dv > 0) & (dv < 5.7); al[m] = np.array([.16, .22, .34]); b = m & (np.abs(((du * 1.45) % 1) - .5) < .16); al[b] = np.array([.28, .40, .56])
            if gl: lit |= m & ~b
        c = (lo * (1 - l[:, None]) + hi * l[:, None]) * al
        if lit.any(): c[lit] = np.array(bgr("#ffbe62"), np.float32)
        c[k == 3] *= .9; return c
    return Solid(np.array(V, float) @ R.T + at, np.array(T), np.array(A, float), paint)
def town(P, mood): return [stonehouse(x, z, mood=mood, **k) for x, z, k in P]
def palmhut(x, z, k=1., seed=0, mood="day", door=0.):
    """A house of poles and mud under palm thatch, at the edge of town."""
    hi, lo = LIT[mood]; mx = lambda c, a: "#" + "".join("%02x" % int(int(c[i:i + 2], 16) * int(a[i:i + 2], 16) / 255) for i in (1, 3, 5)); return hut(x, z, 13 * k, 9 * k, 24 * k, 17 * k, seed, dict(wall=mx("#cf9a68", hi), wall_d=mx("#a08070", lo), band=mx("#cf9a68", hi), straw=mx("#d8b06a", hi), straw_d=mx("#a08a80", lo)), SUNS[mood], door)
SQUARE = [(-31, -62, dict(w=36, d=26, h=30, yaw=16, seed=1, door=4)), (33, -66, dict(w=34, d=28, h=27, yaw=-18, seed=2, door=-5, arch=True)), (2, -112, dict(w=44, d=30, h=36, yaw=0, seed=3, door=0, arch=True, floors=3)), (-74, -92, dict(w=40, d=30, h=26, yaw=26, seed=4, door=6)), (76, -98, dict(w=40, d=30, h=31, yaw=-26, seed=5, door=-4)), (-40, -140, dict(w=40, d=30, h=34, yaw=6, seed=6, door=None)), (48, -142, dict(w=38, d=30, h=30, yaw=-8, seed=7, door=None))]
def swahili(mood="day", name="sq", P=None, palms=((-9, -84, 58), (14, -88, 62), (-60, -60, 56), (62, -62, 60), (-22, -150, 60), (26, -160, 64)), lamps=None, **k):
    """The open ground by the well, with the town behind it."""
    pal, d = MOODS[mood]; lamps = mood in ("night", "dusk") if lamps is None else lamps
    def make(): q = dict(dict(seed=31, bushes=70, hill=.25, npalm=6, nwood=4, near=170., keep=lambda x, z: abs(x) > 40 and z < -20, huts=town([(x, z, dict(kk, lamp=lamps)) for x, z, kk in (P or SQUARE)], mood)), **d); q.update(k); return Coast(pal, **dict(q, palms=palms))
    return once(("town", mood, name), make)
SHORE = lambda X_, Z_: (-Z_ - 34 - 5 * np.sin(X_ * .035) + .10 * X_)
def harbour(mood="day", name="", **k):
    """Looking out to sea from the edge of the town."""
    pal, d = MOODS[mood]; return once(("sea", mood, name), lambda: Coast(pal, **dict(dict(dict(seed=45, bushes=0, hill=.04, npalm=0, nwood=0, ridge=.0, water=SHORE), **d), **k)))

# ---------------------------------------------------------------- rooms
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

class Chamber(Cell):
    """A long, narrow coast room: white plaster, rows of niches in the back wall with pots and bowls in them, mangrove poles across the ceiling, a mat on the floor.
    lamp: where the light comes from; reach: how far it carries; amb: how light the shade is. pots: things in the niches."""
    def __init__(s, zb=22., w=21., h=30., lamp=(9., 6., 6.), reach=24., amb=.30, power=1.15, cold="#3a3560", light="#ffc98a", base="#efe4cf", front=60., mat=(9., 13.), pots=True, seed=3, rows=(9.5, 16.2, 22.6)):
        s.zb, s.t, s.lp, s.reach, s.amb, s.pw, s.pots, s.seed, s.mat, s.rows = zb, 0., np.array(lamp, float), reach, amb, power, pots, seed, mat, rows; s.cold, s.lt, s.base = (np.array(bgr(q), np.float32) for q in (cold, light, base)); s.sol = s._build(zb, w, h, front)
    def _light(s, p, n): d = s.lp - p; r = np.linalg.norm(d, axis=1); q = np.abs(np.einsum("ij,ij->i", n, d)) / r; return np.clip(s.amb + s.pw * (.35 + .65 * q) / (1 + (r / s.reach) ** 2) * (1 + .025 * math.sin(s.t * 13)), 0, 1)
    def _build(s, zb, w, h, front):
        tx, tx2 = dabs(191, 4200, 1024, 20, 90, .30), dabs(192, 2600, 1024, 50, 190, .40); g = G_; r0 = np.random.default_rng(s.seed)
        def tint(c, l): l = l * l * (3 - 2 * l); return s.cold * (c / 190) * (1 - l[:, None]) + s.lt * (c / 225) * l[:, None]
        def plaster(a, p, n, k=1.):
            u, v = a[:, 0], a[:, 1]; t, t2 = lookup(tx, u * 22, v * 22) - .5, lookup(tx2, u * 8, v * 8) - .5; c = np.tile(s.base, (len(a), 1)) * k + (t * 20 + t2 * 26)[:, None]; return c, np.clip(s._light(p, n) + t * .06 + t2 * .08, 0, 1)
        def side(a, p, n):
            c, l = plaster(a, p, n, .94); v = a[:, 1]; c[np.abs(v - 5.2) < .16] *= .74; c[np.abs(v - 26.2) < .16] *= .74; return tint(c, l)
        cols = np.arange(-4, 5) * 4.7; what = {(i, j): int(r0.integers(0, 5)) for i in range(9) for j in range(9)}
        def back(a, p, n):
            c, l = plaster(a, p, n); u, v = a[:, 0], a[:, 1]; c[np.abs(v - 5.2) < .16] *= .74; c[np.abs(v - 26.2) < .16] *= .74
            for j, y0 in enumerate(s.rows):
                for i, x0 in enumerate(cols):
                    du, dv = u - x0, v - y0; top = 3.5 + 1.15 * np.clip(1 - (np.abs(du) / 1.62) ** 1.7, 0, 1); f = (np.abs(du) < 2.05) & (dv > -.42) & (dv < top + .5); c[f] *= .86; m = (np.abs(du) < 1.62) & (dv > 0) & (dv < top); l[m] *= .52; c[m] *= .78; sh = m & ((du * np.sign(s.lp[0] - x0) > .95) | (dv > top - .55)); l[sh] *= .45
                    q = what[i, j]
                    if s.pots and q:
                        if q in (1, 2): b = (du / (.92 if q == 1 else .70)) ** 2 + ((dv - .95) / .95) ** 2 < 1; b |= (np.abs(du) < .34) & (dv > 1.5) & (dv < 2.25); cc = (.33, .47, .82) if q == 1 else (.70, .58, .36)
                        elif q == 3: b = (dv > .05) & (dv < 1.05) & (np.abs(du) < .45 + .75 * dv); cc = (.80, .70, .42)
                        else: b = (np.abs(du) < .62) & (dv > 0) & (dv < 1.9); cc = (.36, .52, .74)
                        b &= m; c[b] = np.array(cc, np.float32) * 235; l[b] = np.clip(l[b] * 1.5 - .18 * du[b] * np.sign(x0 - s.lp[0]), 0, 1)
            m = (v > 27.0) & (v < 28.6); z_ = np.abs(((u * .62) % 1) - .5) * 2; c[m & (((v - 27.0) / 1.6) < z_)] *= .66; return tint(c, l)
        def floor(a, p, n):
            t, t2 = lookup(tx, p[:, 0] * 26, p[:, 2] * 24) - .5, lookup(tx2, p[:, 0] * 10, p[:, 2] * 10) - .5; c = s.base * .80 + (t * 22 + t2 * 26)[:, None]; mx, mz = s.mat; m = (np.abs(p[:, 0]) < mx) & (np.abs(p[:, 2]) < mz)
            c[m] = np.array(bgr("#d8b06a"), np.float32) + (t[m] * 30)[:, None]; w_ = m & ((np.floor(p[:, 0] * 1.6) + np.floor(p[:, 2] * 1.6)) % 2 == 0); c[w_] *= .90; e = np.minimum(mx - np.abs(p[:, 0]), mz - np.abs(p[:, 2])); b = m & (np.abs(e - 1.1) < .34); c[b] = np.array(bgr("#a8432c"), np.float32); c[m & (e < .22)] *= .55
            return tint(c, np.clip(s._light(p, np.tile([0, 1., 0], (len(p), 1))) + t * .06, 0, 1))
        def ceil(a, p, n): f = np.abs(((p[:, 2] / 3.4) % 1) - .5); c = np.tile(s.base * .82, (len(p), 1)); c[f < .30] = np.array(bgr("#8a5a3c"), np.float32); c[f < .10] *= 1.25; return tint(c, s._light(p, np.tile([0, -1., 0], (len(p), 1))) * .8)
        def quad(P, uv, f, n=14): P, uv = np.asarray(P, float), np.asarray(uv, float); gr = np.linspace(0, 1, n); bl = lambda q: np.array([(q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v for v in gr for u in gr]); return Solid(bl(P), tris([[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(n - 1) for i in range(n - 1)]), bl(uv), f)
        o = [quad([(-w, g, front), (w, g, front), (w, g, -zb), (-w, g, -zb)], [(0, 0)] * 4, floor), quad([(-w, g, -zb), (w, g, -zb), (w, g + h, -zb), (-w, g + h, -zb)], [(-w, 0), (w, 0), (w, h), (-w, h)], back)]
        for sg in (-1, 1): o.append(quad([(sg * w, g, front), (sg * w, g, -zb), (sg * w, g + h, -zb), (sg * w, g + h, front)], [(0, 0), (front + zb, 0), (front + zb, h), (0, h)], side))
        return o + [quad([(-w, g + h, front), (w, g + h, front), (w, g + h, -zb), (-w, g + h, -zb)], [(0, 0)] * 4, ceil)]
    def render(s, cam, focus=20., blur=1., t=0.): s.t = t; return super().render(cam, focus, blur, t)

# ---------------------------------------------------------------- mist and surf
def drifting(im, cam, t, col, amt=.6, y0=0., h=5., z=(-60, 10), seed=3, n=26, speed=2.5):
    """Banks of low mist sliding past."""
    m = np.zeros((H // 4, W // 4), np.float32); r = np.random.default_rng(seed)
    for i in range(n):
        u = r.random(5); zz = z[0] + (z[1] - z[0]) * u[0]; x = ((u[1] * 160 + t * speed * (1 + u[2])) % 160) - 80; q = cam.proj(np.array([[x, GROUND + y0 + h * .5 * u[3], zz]]))[0]
        if q[2] < 5: continue
        k = cam.f / q[2] / 4; cv2.ellipse(m, ((float(q[0] / 4), float(q[1] / 4)), (float(k * 30 * (.6 + u[4])), float(k * h * .8)), 0.), float(.34), -1, cv2.LINE_AA)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 14), 0, 1); m = cv2.resize(m, (W, H))[..., None] * amt; return im * (1 - m) + np.array(bgr(col), np.float32) / 255 * m
