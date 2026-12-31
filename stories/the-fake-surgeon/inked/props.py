"""Everything that is held, thrown, read or pulled."""
from sets import *
def put_(ms, at=(0, 0, 0), R=np.eye(3), k=1.):
    o = []
    for m in ms: q = copy.copy(m); q.A = getattr(m, "A", None); q.V = (m.V * k) @ np.asarray(R).T + np.asarray(at, float); o.append(q)
    for q in o:
        if q.A is None: del q.A
    return o
def aim(f, up=Y): """Turn so that local +z runs along f and +y stays near `up`."""; z = nrm(np.asarray(f, float)); x = nrm(np.cross(np.asarray(up, float), z)); return np.stack([x, np.cross(z, x), z], 1)
def scalpel(at, f, up=Y, k=1.):
    """at: where it is held; the blade points along f and its cutting edge away from `up`."""
    b = np.array([(0, .30, 2.0), (0, .34, 3.4), (0, .16, 4.5), (0, -.10, 5.0), (0, -.36, 4.2), (0, -.44, 3.1), (0, -.30, 2.0)]); n = len(b); V = np.vstack([b + [.05, 0, 0], b - [.05, 0, 0]]); T = [[0, i, i + 1] for i in range(1, n - 1)] + [[n, n + i + 1, n + i] for i in range(1, n - 1)] + [t for i in range(n) for t in ([i, i + n, (i + 1) % n], [(i + 1) % n, i + n, (i + 1) % n + n])]
    return put_([tube([(0, 0, z) for z in np.linspace(-2.2, 1.6, 26)], .24, "steel_d", "horn", 12, flat=.7), tube([(0, 0, 1.5), (0, 0, 2.2)], .20, "steel", "horn", 12), Mesh(V, np.array(T), np.full(len(T), ID["steel"]), "horn", two_sided=True)] + [tube([(0, 0, z), (0, 0, z + .12)], .28, "steel", "horn", 12, flat=.75) for z in (.3, .7, 1.1)], at, aim(f, up), k)
def tip(at, f, up=Y, k=1.): return np.asarray(at, float) + aim(f, up) @ np.array([0, .1, 4.6]) * k
def glint(cv_im, cam, p, a, size=1.):
    """A four-pointed flash on something shiny. a: 0 to 1."""
    if a <= .02: return cv_im
    q = cam.proj(np.asarray(p, float)[None])[0]
    if q[2] < 1: return cv_im
    R = 330 * a * size; m = np.zeros((H, W), np.float32); th = np.arange(8) * np.pi / 4 + .25 * a; r = np.where(np.arange(8) % 2 == 0, R, R * .11); P = np.c_[q[0] + r * np.cos(th), q[1] + r * np.sin(th)]; cv2.fillPoly(m, [np.round(P * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); g = cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7); g = cv2.resize(g, (W, H)); m = np.clip(m + 1.1 * g, 0, 1)[..., None]; return cv_im * (1 - m) + np.array((.93, 1., 1.), np.float32) * m

# ---------------------------------------------------------------- printed things
from inkedkit.draw import attr
from garb import _skull
def page(f, nu=9, nv=9, col="sheet"):
    """A sheet of paper as a surface: f(u, v) gives a point, u left to right and v bottom to top as the reader sees it."""
    V = np.array([f(i / (nu - 1), j / (nv - 1)) for j in range(nv) for i in range(nu)], float); q = [j * nu + i for j in range(nv - 1) for i in range(nu - 1)]; T = np.array([t for k in q for t in ([k, k + 1, k + nu + 1], [k, k + nu + 1, k + nu])]); m = Mesh(V, T, np.full(len(T), ID[col]), "prop", two_sided=True); m.A = np.array([(i / (nu - 1), j / (nv - 1), 0) for j in range(nv) for i in range(nu)], float); return m
def card(at, w, h, R=np.eye(3), bend=0., wave=0., t=0., col="sheet"):
    """A flat sheet, its middle at `at`, facing local +z. bend: how far its sides curl back; wave: how much it flutters."""
    at = np.asarray(at, float); return page(lambda u, v: at + R @ np.array([(u - .5) * w, (v - .5) * h, -bend * (2 * u - 1) ** 2 + wave * math.sin(u * 5 + v * 3 + t * 9)]), 11, 9, col)
def printed(*pairs):
    """Hook that prints pictures on sheets: (mesh, Tex) pairs. Ink lines and shade on the sheet stay."""
    def f(cv, cam, W0, ppu):
        for m, q in pairs:
            i = [j for j, (x, _) in enumerate(cv.sc.meshes) if x is m]
            if not i: continue
            ys, xs, a = attr(cv.sc, i[0], m.A)
            if not len(ys): continue
            im = q.im; k = 1
            while np.sqrt(im.shape[0] * im.shape[1] / k / k / max(len(ys), 1)) > 1.6 and k < 16: k *= 2
            if k > 1: q.mip = getattr(q, "mip", {}); im = q.mip.setdefault(k, cv2.resize(q.im.astype(np.float32), (max(1, q.im.shape[1] // k), max(1, q.im.shape[0] // k)), interpolation=cv2.INTER_AREA))
            n = len(ys); w = 4096; pad = (-n) % w; mu = np.pad(a[:, 0] * im.shape[1] - .5, (0, pad)).reshape(-1, w).astype(np.float32); mv = np.pad((1 - a[:, 1]) * im.shape[0] - .5, (0, pad)).reshape(-1, w).astype(np.float32); c = np.concatenate([cv2.remap(im.astype(np.float32), mu[j:j + 4096], mv[j:j + 4096], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for j in range(0, len(mu), 4096)]).reshape(-1, 3)[:n]; base = np.array(C["sheet"], np.float32); cv.c[ys, xs] = np.clip(cv.c[ys, xs].astype(np.float32) / base * c * 255, 0, 255).astype(np.uint8)
    return f
def _squiggle(q, x, y, w, n, gap, col="#8b867c", th=.07, seed=0):
    r = np.random.default_rng(seed); [q.line([(x, y - i * gap), (x + w * (r.uniform(.45, .8) if i == n - 1 else r.uniform(.9, 1)), y - i * gap)], th, col) for i in range(n)]
def _demara_mug(q, x, y, k):
    """His caricature, as the paper drew him."""
    q.oval(x, y - 2.6 * k, 2.3 * k, 1.5 * k, "#f4f1e6", .09); q.oval(x, y, 1.5 * k, 1.62 * k, "#d9b79c", .1); q.poly([(x - 1.42 * k, y + .55 * k), (x - 1.2 * k, y + 1.35 * k), (x, y + 1.75 * k), (x + 1.2 * k, y + 1.35 * k), (x + 1.42 * k, y + .55 * k), (x + .7 * k, y + .95 * k), (x - .7 * k, y + .95 * k)], "#4a3226", .07)
    for s in (-1, 1): q.oval(x + .55 * s * k, y + .1 * k, .42 * k, col="#f7f3e8", ink=.12); q.oval(x + .55 * s * k, y + .1 * k, .13 * k, col="#241c28", ink=0)
    q.line([(x - .14 * k, y + .1 * k), (x + .14 * k, y + .1 * k)], .1); q.line([(x + .8 * k * u, y - .72 * k - .30 * k * (1 - u * u)) for u in np.linspace(-1, 1, 9)], .12)
@functools.lru_cache(None)
def news_tex():
    q = Tex(12, 16, "#f1e9d2", px=44, seed=201); q.text(6, 14.9, "THE MORNING TIDE", .72, weight=.18); q.line([(.6, 14.2), (11.4, 14.2)], .12); q.line([(.6, 13.98), (11.4, 13.98)], .05); q.text(6, 12.7, "MIRACLE", 1.75, weight=.24); q.text(6, 10.4, "SURGEON", 1.72, weight=.24); q.rect(.7, 1.0, 6.4, 7.9, "#9db4bd", .12); _demara_mug(q, 3.9, 5.6, 1.65); q.text(9.3, 8.3, "SAVES", .62, "#a3282a", .22); q.text(9.3, 7.2, "THEM ALL", .62, "#a3282a", .22); _squiggle(q, 7.6, 6.2, 3.7, 12, .43, seed=1); return q.done(edge=.05, blur=.5)
@functools.lru_cache(None)
def newsback_tex():
    q = Tex(12, 16, "#efe7cf", px=30, seed=203); [_squiggle(q, .7 + 3.8 * i, 14.4 - 7.4 * j, 3.2, 13, .46, seed=i + 3 * j) for i in range(3) for j in range(2) if (i, j) != (1, 0)]; q.rect(4.5, 9.0, 3.2, 5.6, "#c9c2ae", .09); q.text(6.1, 11.8, "SOAP", .8, weight=.2); return q.done(edge=.05, blur=.5)
@functools.lru_cache(None)
def xray_tex():
    """A chest X-ray the right way up."""
    q = Tex(10, 12, "#14243a", px=44, seed=205); q.rect(.3, .3, 9.4, 11.4, "#1f3a58", .05); b = "#d8ecf4"; g = "#9cc4d8"
    [q.rect(4.55, .9 + i * 1.02, .9, .78, b, 0, r=.2) for i in range(10)]
    for i in range(7):
        y = 9.2 - i * 1.05; r = 2.4 + 1.25 * math.sin((i + 1.2) / 7 * 2.4)
        for s in (-1, 1): q.line([(5 + s * (.45 + r * math.sin(a)), y + .5 - 1.05 * (1 - math.cos(a)) * .9) for a in np.linspace(0, 1.95, 14)], .34, g if i % 2 else b)
    for s in (-1, 1): q.line([(5 + s * .5, 10.0), (5 + s * 2.2, 10.7), (5 + s * 4.1, 10.3)], .42, b)
    q.poly([(5.1, 5.6), (6.9, 5.2), (7.0, 3.6), (5.6, 3.1), (4.8, 3.9)], "#5f8fae", 0); q.text(1.6, 11.0, "TOP", .75, "#f2c230", .2); q.poly([(3.0, 10.6), (3.35, 11.4), (3.7, 10.6)], "#f2c230", 0); return q.done(edge=.08, blur=.6)
@functools.lru_cache(None)
def diploma_tex(name="DR J. CYR"):
    q = Tex(12, 9, "#fbf3dc", px=40, seed=207); q.rect(.45, .45, 11.1, 8.1, None, .16, line="#c9a04a"); q.rect(.75, .75, 10.5, 7.5, None, .06, line="#c9a04a"); q.text(6, 7.1, "DOCTOR OF", .85, "#7d2338", .2); q.text(6, 5.8, "MEDICINE", .95, "#7d2338", .2); q.text(6, 4.1, name, .95, "#1a2745", .18); _squiggle(q, 1.6, 2.7, 5.6, 3, .55, seed=2); q.poly([(9.0, 2.4), (9.6, .9), (10.0, 1.6), (10.5, .9), (10.7, 2.4)], "#c9352f", .07); q.oval(9.85, 2.6, .95, col="#d1322e", ink=.1); q.oval(9.85, 2.6, .6, col="#e8584a", ink=.05); return q.done(edge=.06, blur=.5)
@functools.lru_cache(None)
def badge_tex(): q = Tex(9, 3.6, "#fdfaf0", px=60, seed=209); q.rect(0, 2.75, 9, .85, "#c9352f", 0); q.text(4.5, 1.45, "DR J. CYR", 1.25, "#1a2745", .2); return q.done(edge=.1, blur=.5)
@functools.lru_cache(None)
def wire_tex():
    q = Tex(11, 8, "#f5e4a8", px=46, seed=211); q.text(5.5, 7.1, "MESSAGE", .62, "#7a6a3a", .18); q.line([(.5, 6.5), (10.5, 6.5)], .07, "#7a6a3a")
    for i, s in enumerate(("YOUR SURGEON", "IS A FAKE")): q.rect(.6, 3.75 - i * 2.6, 9.8, 2.0, "#fbf6e2", .06); q.text(5.5, 4.75 - i * 2.6, s, .90, "#241c28", .2)
    return q.done(edge=.06, blur=.5)
@functools.lru_cache(None)
def strip_tex():
    q = Tex(60, 2.4, "#f9f1d2", px=24, seed=213); r = np.random.default_rng(4); x = 1.
    while x < 58: k = r.integers(3); w = (.45, 1.1, 1.8)[k]; q.rect(x, .85, w, .7, "#3a3140", 0); x += w + r.uniform(.4, .9)
    return q.done(edge=0, blur=.4)
@functools.lru_cache(None)
def book_tex(side=0):
    q = Tex(8, 11, "#f8f0d8", px=40, seed=215 + side)
    if side == 2: _squiggle(q, .9, 10.2, 6.2, 20, .48, seed=5); return q.done(edge=.04, blur=.5)
    if side == 0: q.text(4, 9.9, "SURGERY", .85, "#7d2338", .2); q.oval(4, 6.6, 1.5, 2.2, "#f0c6a4", .1); q.line([(4, 8.3), (4, 5.0)], .12, "#c9352f"); [q.line([(3.6, y), (4.4, y)], .09, "#c9352f") for y in np.arange(5.3, 8.2, .5)]; _squiggle(q, .9, 3.4, 6.2, 6, .45, seed=side)
    else: _squiggle(q, .9, 10.2, 6.2, 9, .48, seed=side); q.text(4, 5.1, "STEP 1", .72, "#1a2745", .18); _squiggle(q, .9, 4.1, 6.2, 6, .48, seed=side + 9)
    return q.done(edge=.04, blur=.5)

# ---------------------------------------------------------------- the doctor's bag
for n, c in dict(glass_="#cfe8ee", serum="#7fd0c4", toothc="#fbf4dc", toothd="#d8c89a", gum_="#b8323f", tong_="#e8707a", rot_="#5a3a28", heartc="#e8323c", heart_d="#a01c2c", cuffc="#c3cfd8", cuff_d="#7f8f9e", suitc="#a8622e", suit_d="#6e3c1c", coffee="#5a2f1a", helm="#5f6f4a", phone_="#2f2a34", poleb="#b98a52", canv="#8f9a62").items(): colour(n, c)
def syringe(at, f, k=1., push=0., up=Y):
    """Held at the barrel, needle along f. push: 0 full, 1 empty."""
    R = aim(f, up); z = 1.9 - 2.5 * push; L = lambda P, c, n="horn": lathe([(r, h) for r, h in P], c, (0, 0, 0), n, 20, R=euler(90, 0, 0)); return put_([L([(0, -1.6), (.55, -1.6), (.55, 1.7), (.22, 2.1), (.18, 2.5), (0, 2.5)], "glass_"), L([(.57, -1.0), (.57, 1.5)], "serum"), L([(0, 2.4), (.05, 2.5), (.045, 4.4), (0, 4.6)], "steel", "ring"), L([(0, -1.6 - z), (.16, -1.6 - z), (.16, -1.5), (0, -1.5)], "steel_d"), L([(0, -1.85 - z), (.62, -1.85 - z), (.62, -1.6 - z), (0, -1.6 - z)], "steel"), L([(.55, -1.7), (.95, -1.7), (.95, -1.5), (.55, -1.5)], "steel")], at, R, k)
def needle(at, f, k=1., up=Y): return np.asarray(at, float) + aim(f, up) @ np.array([0, 0, 4.6]) * k
def pliers(at, f, open_=.0, k=1., up=Y):
    """Held at the handles; the jaws point along f."""
    o = []
    for s in (-1, 1): a = .10 + .14 * open_; o += [tube([(s * .55, 0, -2.4), (s * .62, 0, -.8), (s * .40, 0, .8), (s * .05, 0, 1.7)], [.24, .27, .22, .24], "redp", "horn", 12), tube([(-s * .02, 0, 1.6), (-s * (.30 + a), 0, 2.4), (-s * (.26 + a), 0, 3.0), (-s * a * .8, 0, 3.6)], [.24, .26, .22, .14], "steel", "horn", 12)]
    return put_(o + [lathe([(0, -.32), (.34, -.30), (.34, .30), (0, .32)], "steel_d", (0, 0, 1.65), "horn", 16)], at, aim(f, up), k)
def tooth(at, R=np.eye(3), k=1., rot=True):
    m = lathe([(0, -.25), (.62, -.15), (.80, .35), (.74, .85), (.48, 1.02), (.18, .82), (0, .80)], "toothc", (0, 0, 0), "horn", 26); m.A = m.V.copy(); m.paint = lambda a: np.where(((a[:, 0] - .25) / .30) ** 2 + ((a[:, 1] - .45) / .28) ** 2 + (a[:, 2] < 0) * 9 + 9 * (not rot) < 1, ID["rot_"], ID["toothc"]); return put_([m] + [tube([(s * .38, -.05, 0), (s * .46, -.8, 0), (s * .30, -1.45, 0)], [.34, .24, .08], "toothc", "horn", 12) for s in (-1, 1)], at, R, k)
def hammer(at, f, k=1., up=Y): return put_([tube([(0, 0, z) for z in np.linspace(-2, 2.6, 9)], .13, "steel", "horn", 10), tube([(-.95, 0, 2.7), (-.5, 0, 2.7), (.5, 0, 2.7), (.95, 0, 2.7)], [.30, .50, .50, .30], "redp", "horn", 16)], at, aim(f, up), k)
def heart(at, k=1., R=np.eye(3)):
    """A fat, rounded heart."""
    n, m = 60, 7; th = np.linspace(0, 2 * np.pi, n, endpoint=False); x, y = 16 * np.sin(th) ** 3 / 16, (13 * np.cos(th) - 5 * np.cos(2 * th) - 2 * np.cos(3 * th) - np.cos(4 * th)) / 16; V = []
    for j in range(m): a = math.pi * j / (m - 1); r = math.sin(a) ** .6 if 0 < j < m - 1 else .02; V.append(np.c_[x * r, y * r + .1 * (1 - r), np.full(n, .55 * math.cos(a))])
    T = tris([[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(m - 1) for i in range(n)]); return put_([Mesh(np.vstack(V), T, np.full(len(T), ID["heartc"]), "horn"), tube([(-.62, .60, .36), (-.70, .36, .42), (-.62, .14, .46)], [.06, .13, .05], "foam", "ring", 9)], at, R, k)
def ringm(c, r, w, col, R=np.eye(3), n=36, a0=0., a1=360.): th = np.radians(np.linspace(a0, a1, n)); return tube(np.asarray(c, float) + np.c_[r * np.cos(th), r * np.sin(th), 0 * th] @ np.asarray(R).T, w, col, "horn", 12, cap=a1 - a0 < 359)
def cuffs(at, t, k=1., open_=0.):
    """Handcuffs hanging from the left ring, swinging."""
    o = []; s = math.sin(t * 5) * .25
    for q in (-1, 1): c = V_(q * 2.0, -.7 * abs(q) + .3 * math.sin(t * 5 + q), 0); o += [ringm(c, 1.25, .26, "cuffc", euler(0, q * 14, q * 8), a0=90 + 25 * open_, a1=450 - 25 * open_), box(c + [0, 1.0, -.35], (1.0, .85, .7), "cuff_d")]
    for i in range(4): u = (i + .5) / 4; o.append(ringm((-1.0 + 2.0 * u, .75 - .75 * math.sin(math.pi * u), 0), .30, .10, "cuff_d", euler(0, 80 * (i % 2), 0), 14))
    return put_(o, at, euler(0, 0, math.degrees(s)), k)
def V_(*a): return np.array(a, float)
def suitcase(at, R=np.eye(3), k=1., papers=True, t=0.):
    """Handle at `at`. Diplomas stick out of the lid."""
    o = [box((0, -6.0, 0), (7.4, 5.0, 2.3), "suitc"), ringm((0, -1.0, 0), .95, .20, "suit_d", a0=0, a1=180, n=14)] + [box((x, -6.05, 0), (.7, 5.1, 2.42), "suit_d") for x in (-2.4, 2.4)] + [lathe([(0, 0), (.32, .05), (0, .18)], "brassc", (x, -2.2, 1.2), "ring", 10, R=euler(90, 0, 0)) for x in (-2.4, 2.4)]; pr = []
    if papers:
        for i, (x, a, h) in enumerate(((-2.2, 14, 2.6), (.6, -8, 3.0), (2.4, -24, 2.3))): m = card((x, -1.2 + .12 * math.sin(t * 9 + i), -.35 + .3 * i), 3.2, h, euler(0, 0, a), col="sheet"); o.append(m)
    n = len(o); o2 = put_(o, at, R, k); return o2
def mug(at, tilt=0., k=1., col="blues", full=True):
    R = euler(0, 0, tilt); o = [lathe([(0, 0), (.95, 0), (1.1, .2), (1.15, 2.1), (1.02, 2.15), (.98, 1.8), (0, 1.8)], col, (0, 0, 0), "horn", 30), ringm((1.45, 1.1, 0), .62, .17, col, a0=-110, a1=110, n=16)] + ([lathe([(0, 1.82), (.97, 1.82)], "coffee", (0, 0, 0), "ring", 26)] if full else []); return put_(o, at, R, k)
def plate(at, k=1.): return put_([lathe([(0, 0), (1.6, 0), (2.5, .28), (2.45, .36), (1.5, .14), (0, .14)], "paintw", (0, 0, 0), "prop", 36), lathe([(0, .1), (1.05, .16), (.9, .24), (0, .3)], "foam", (-.2, .06, .1), "ring", 22), lathe([(0, .3), (.42, .32), (.3, .58), (0, .66)], "yell", (-.2, .02, .1), "ring", 18), box((1.1, .16, -.7), (1.2, .3, 1.2), "camel")], at, np.eye(3), k)
def stretcher(at, yaw=0., L=17., w=4.6, roll=0.):
    """Two poles and canvas, along local z, lying at height `at`."""
    R = euler(0, yaw, roll); at = np.asarray(at, float); m = page(lambda u, v: at + R @ V_((u - .5) * w, -.35 * (1 - (2 * u - 1) ** 2), (v - .5) * (L - 5)), 9, 14, "canv"); return [rod(at + R @ V_(s * w / 2, 0, -L / 2), at + R @ V_(s * w / 2, 0, L / 2), .24, "poleb") for s in (-1, 1)] + [m]
def helmet(p, k=1.):
    """A steel helmet on someone's head."""
    hs = prep(p.b.kind)["hs"]; m = lathe([(0, 1.95), (.62, 1.86), (1.12, 1.45), (1.30, .98), (1.34, .72), (1.62, .60), (1.60, .52), (1.25, .62)], "helm", (0, 0, .05), "prop", 34); m.V = np.array([p.at("head", v * hs * k) for v in m.V]); return [m]
def phones(p):
    """Radio headphones."""
    hs = prep(p.b.kind)["hs"]; sx = _skull(p.b.kind)[0]; h = lambda x, y, z: p.at("head", (x * sx * 1.06, y * hs, z * hs)); th = np.radians(np.linspace(0, 180, 21)); return [tube([h(math.cos(a), .45 + 1.30 * math.sin(a), 0) for a in th], .13, "phone_", "horn", 9)] + [tube([h(s * .93, .35, -.02), h(s * 1.22, .35, -.02)], .56 * hs, "phone_", "horn", 18) for s in (-1, 1)]
@functools.lru_cache(None)
def cover_tex(): q = Tex(8.35, 11.7, "#c9352f", px=40, seed=219); [q.line(p, .14, "#f2c14e") for p in ([(.7, .7), (7.65, .7)], [(.7, 11.), (7.65, 11.)], [(.7, .7), (.7, 11.)], [(7.65, .7), (7.65, 11.)])]; q.text(4.17, 3.0, "SURGERY", 1.05, "#fbf0d0", .24); q.oval(4.17, 7.4, 1.5, 2.2, "#f0c6a4", .1); q.line([(4.17, 9.1), (4.17, 5.7)], .13, "#241c28"); [q.line([(3.75, y), (4.6, y)], .1, "#241c28") for y in np.arange(6.1, 8.9, .5)]; return q.done(edge=.04, blur=.5)
def book(at, R=np.eye(3), k=1., open_=1., lift=0., t=0., flips=()):
    """An open book facing local +z, its spine at `at`. open_: 0 shut, 1 flat. flips: 0 to 1 for each page in the air. Returns meshes and what is printed on them."""
    at = np.asarray(at, float); o, pr = [], []; w, h = 8., 11.
    def leaf(ang, lift_, c=0., r=w): return lambda u, v: at + R @ (V_(math.cos(ang) * u * r - math.sin(ang) * (lift_ + c * math.sin(math.pi * u)), (v - .5) * h, math.sin(ang) * u * r + math.cos(ang) * (lift_ + c * math.sin(math.pi * u)))) * k
    for s in (-1, 1):
        a = (1 - open_) * math.pi / 2 + .05; f = lambda u, v, s=s, a=a: leaf(a, .0, .0, w + .35)(u, v); g = lambda F, s: (lambda u, v: at + R @ ((R.T @ (F(u, v) - at)) * [s, 1, 1]))
        cv_ = page(lambda u, v, s=s: at + R @ V_(s * math.cos(a) * u * (w + .35), (v - .5) * (h + .7), math.sin(a) * u * (w + .35) - .12) * k, 9, 12, "sheet"); cv_.A = 1 - cv_.A; o.append(cv_); pr.append((cv_, cover_tex() if s > 0 else mirrored(cover_tex())))
        bulge = lambda u: .75 * (1 - (1 - min(1, u * 3.2)) ** 2) * (1 - .25 * u); pg = page((lambda u, v, s=s: at + R @ V_(s * (math.cos(a) * u * w), (v - .5) * h, math.sin(a) * u * w + bulge(u)) * k) if s > 0 else (lambda u, v: at + R @ V_(-(math.cos(a) * (1 - u) * w), (v - .5) * h, math.sin(a) * (1 - u) * w + bulge(1 - u)) * k), 17, 12); o.append(pg); pr.append((pg, book_tex(0 if s < 0 else 1)))
        P = [at + R @ V_(s * math.cos(a) * w * u, -h / 2, z + math.sin(a) * w * u) * k for z in (0, 1) for u in np.linspace(0, 1, 9)]; V = np.array([at + R @ V_(s * math.cos(a) * w * u, y * h / 2, math.sin(a) * w * u + (bulge(u) if top else -.05)) * k for y in (-1,) for top in (0, 1) for u in np.linspace(0, 1, 17)]); T = np.array([q for i in range(16) for q in ([i, i + 1, i + 18], [i, i + 18, i + 17])]); o.append(Mesh(V, T, np.full(len(T), ID["sheet_d"]), "prop", two_sided=True))
    for i, f in enumerate(flips):
        if not 0 < f < 1: continue
        a = math.pi * f; c = 1.5 * math.sin(math.pi * f) * (1 if f < .5 else -1); m = page(lambda u, v: at + R @ V_(math.cos(a) * u * w + c * math.sin(math.pi * u) * math.sin(a) * .6, (v - .5) * h, math.sin(a) * u * w * .92 + .5 + .4 * abs(c) * math.sin(math.pi * u)) * k, 13, 9); o.append(m); pr.append((m, book_tex(2)))
    return o, pr
def curtain(x0, x1, y0, y1, z, t=0., n=9, col="blank", open_=0.):
    """A hanging cloth in folds. open_: how far it is bunched towards x1."""
    a = x0 + (x1 - x0) * .82 * open_; return page(lambda u, v: V_(a + (x1 - a) * u, y0 + (y1 - y0) * v, z + (.55 + .5 * open_) * math.sin(u * n * 2 * math.pi + .6 * math.sin(t * 7 + v * 2)) * (1.15 - .3 * v)), n * 10 + 1, 9, col)
def gap(p, x=.17, w=.12, y0=-.17, y1=.02):
    """A missing tooth: a dark slot on the teeth."""
    D = p.b.kind; b = prep(D); hs = b["hs"]; q = (b["b"].V0 - b["hc"]) / hs; m = b["mouth"]; f = q[(np.abs(q[:, 0] - x) < .15) & (np.abs(q[:, 1] - m) < .15)][:, 2].max(); hb = p.b.head["head"]; at = lambda u, v, z: p.at("head", (np.array([u, v, z]) * hs + b["hc"] - hb)); V = np.array([at(x - w / 2, m + y0, f + .05), at(x + w / 2, m + y0, f + .05), at(x + w / 2, m + y1, f + .05), at(x - w / 2, m + y1, f + .05)]); return Mesh(V, np.array([[0, 1, 2], [0, 2, 3]]), np.full(2, ID["ink_b"]), "ring", two_sided=True)
def cone(at, f, r, h, col): return put_([lathe([(0, 0), (r, 0), (.02, h)], col, (0, 0, 0), "horn", 16)], at, aim(f) @ euler(90, 0, 0))

def mirrored(q):
    """The same print for the far side of a sheet, seen from behind."""
    from types import SimpleNamespace
    if not hasattr(q, "far"): q.far = SimpleNamespace(im=q.im[:, ::-1].copy())
    return q.far
