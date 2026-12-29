"""Things in the story: the hen, the longhorn cattle, the bee, the food, the pot, the millet; and drawn effects like cloud and glow."""
import copy, functools
from inkedkit import *
from inkedkit import cow as _cow, mh
from inkedkit.mh import euler
from inkedkit.ink3d import Mesh, tris
from inkedkit.bg import *
G = GROUND

def V3(*a): return np.array(a, float)

# ---------------------------------------------------------------- building blocks
def loft(P, rx, ry, col, n=28, up=Y, sq=1., name="prop", cap=True):
    """A skin over ellipses strung along a path. A = (angle 0..1 from the top, distance along, step). sq < 1 makes the section boxier."""
    P = np.asarray(P, float); m = len(P); rx, ry = (np.broadcast_to(np.asarray(r, float), (m,)) for r in (rx, ry)); d = nrm(np.gradient(P, axis=0)); th = np.linspace(0, 2 * math.pi, n, endpoint=False); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, A = [], []
    for i in range(m): u = nrm(up - d[i] * np.dot(up, d[i])); r = np.cross(u, d[i]); c, w = np.sin(th), np.cos(th); c, w = np.sign(c) * np.abs(c) ** sq, np.sign(w) * np.abs(w) ** sq; V.append(P[i] + c[:, None] * r * rx[i] + w[:, None] * u * ry[i]); A.append(np.c_[th / (2 * math.pi), np.full(n, s[i]), np.full(n, i)])
    T = tris([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]); V, A = np.concatenate(V), np.concatenate(A)
    if cap:
        for i, sg in ((0, 1), (m - 1, -1)): V = np.vstack([V, P[i]]); A = np.vstack([A, [0, s[i], i]]); c = len(V) - 1; T = np.vstack([T, [[c, i * n + (j + 1) % n, i * n + j][::sg] for j in range(n)]])
    ms = Mesh(V, T, np.full(len(T), ID[col]), name); ms.A = A; return ms
def box(c, size, col, R=np.eye(3), name="prop", taper=1.):
    x, y, z = np.asarray(size, float) / 2; V = np.array([(a * x * (taper if b > 0 else 1), b * y, d * z * (taper if b > 0 else 1)) for d in (1, -1) for b in (-1, 1) for a in (-1, 1)]) @ np.asarray(R).T + c; F = [(0, 1, 3, 2), (5, 4, 6, 7), (4, 0, 2, 6), (1, 5, 7, 3), (2, 3, 7, 6), (4, 5, 1, 0)]; W_, T = [], []
    for f in F: i = len(W_); W_ += [V[j] for j in f]; T += [(i, i + 1, i + 2), (i, i + 2, i + 3)]                # every face on its own, so edges stay hard
    m = Mesh(np.array(W_), np.array(T), np.full(len(T), ID[col]), name); m.A = np.array([(a, b, k) for k in range(6) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], float); return m
def moved(m, R=np.eye(3), at=(0, 0, 0), k=1.): q = copy.copy(m); q.V = m.V @ (np.asarray(R).T * k) + at; return q
def frame_of(d, up=Y): """A turn that takes +z to d, keeping +y near `up`."""; f = nrm(np.asarray(d, float)); r = nrm(np.cross(np.asarray(up, float), f)); return np.stack([r, np.cross(f, r), f], 1)
def join(ms, name="prop"):
    V, T, M, o = [], [], [], 0
    for m in ms: V.append(m.V); T.append(m.T + o); M.append(m.mat); o += len(m.V)
    return Mesh(np.concatenate(V), np.concatenate(T), np.concatenate(M), name)
def _up(d): d = nrm(np.asarray(d, float)); a = nrm(np.cross(d, X if abs(d[0]) < .9 else Z)); return np.stack([a, d, np.cross(a, d)], 1)

# ---------------------------------------------------------------- drawn effects
def smoke(im, cam, puffs, col="#8d8794", dark="#4a4453", line=True, alpha=1.):
    """Solid cartoon smoke: (point, size, seed, light 0..1), far ones first."""
    im = np.ascontiguousarray(im).astype(np.float32); a0, b0 = np.array(bgr(dark), np.float32) / 255, np.array(bgr(col), np.float32) / 255
    for p, size, sd, li in sorted(puffs, key=lambda q: -np.dot(np.asarray(q[0]) - cam.pos, cam.R[2])):
        q = cam.proj(np.asarray(p, float)[None])[0]
        if q[2] < 2 or size <= .02: continue
        k = cam.f / q[2] * size
        if not (-1.6 * k < q[0] < W + 1.6 * k and -1.6 * k < q[1] < H + 1.6 * k): continue
        r = np.random.default_rng(abs(int(sd)) + 11); x0, y0, x1, y1 = [int(v) for v in (max(-40, q[0] - 1.7 * k - 4), max(-40, q[1] - 1.7 * k - 4), min(W + 40, q[0] + 1.7 * k + 4), min(H + 40, q[1] + 1.7 * k + 4))]
        if x1 - x0 < 3 or y1 - y0 < 3: continue
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        for i in range(9): an = i * 2.4 + r.uniform(-.3, .3); d = 0 if i == 0 else r.uniform(.45, .85); R = .72 if i == 0 else r.uniform(.34, .58); cv2.circle(m, (int((q[0] - x0 + math.cos(an) * d * k) * 8), int((q[1] - y0 - math.sin(an) * d * k * .85) * 8)), max(1, int(R * k * 8)), 255, -1, cv2.LINE_AA, 3)
        sh = cv2.warpAffine(m, np.array([[1., 0, int(k * .20)], [0, 1., -int(k * .30)]]), (m.shape[1], m.shape[0]), borderMode=cv2.BORDER_REPLICATE); X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if X1 <= X0 or Y1 <= Y0: continue
        cut = lambda a: a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)[..., None] / 255; al = cut(m) * alpha; c = a0 * (1 - li) + b0 * li; R_ = im[Y0:Y1, X0:X1]; R_[:] = R_ * (1 - al) + (c * (.72 + .28 * cut(sh))) * al
        if line:
            for ct in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
                if len(ct) > 20: ct = ct + np.array([x0, y0]); cv2.polylines(im, [ct], True, (.07, .05, .08), max(2, int(min(7, k * .03))), cv2.LINE_AA)
    return im
def slashes(im, cam, at, t, n=9, seed=1, r0=1.2, r1=3.6, col=(.08, .06, .07)):
    """Short radiating strokes round a knock."""
    if not 0 <= t < .22: return im
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(at, float)[None])[0]; k = cam.f / q[2]; r = np.random.default_rng(seed); u = t / .22
    for i in range(n): a = 2 * np.pi * (i + r.uniform(-.2, .2)) / n; l0, l1 = (r0 + (r1 - r0) * u ** .6) * k, (r0 + (r1 - r0) * min(1, u + .45) ** .6) * k * r.uniform(.8, 1.1); d = np.array([math.cos(a), math.sin(a)]); n_ = np.array([-d[1], d[0]]) * k * .07 * (1 - u); P = np.array([q[:2] + d * l0 + n_, q[:2] + d * l1, q[:2] + d * l0 - n_]); cv2.fillPoly(im, [np.round(P * 16).astype(np.int32)], col, cv2.LINE_AA, 4)
    return im

# ---------------------------------------------------------------- grass
class Tufts:
    """Grass, drawn as inked blades. spec: (x, z, height, seed)."""
    def __init__(s, spec, t=0., blur=0., n=11, grade=None, cols=("grass_c", "grass_d"), part=None, z=None):
        s.blur, s.shadow, s.group, s.z, s.grade = blur, False, None, z, grade; s.L = []
        for x, zz, h, sd in spec:
            r = np.random.default_rng(int(sd) + 3)
            for i in range(n):
                b = np.array([x + r.normal(0, .6), G - .05, zz + r.normal(0, .4)]); l = h * r.uniform(.6, 1.2); q = r.normal(0, .30) + .10 * math.sin(t * 2.4 + i + x)
                if part: q += part(b, h)
                s.L.append(dict(pts=np.array([b, b + [q * .3 * l, l * .55, 0], b + [q * l, l * (1 - .25 * min(1, abs(q))), .1]]), w=.03 * h ** .5 + .035, col=cols[i % len(cols)], seed=i, inner=0))
        s.at = np.array([np.mean([p[0] for p in spec]), G, np.mean([p[1] for p in spec])]); P = np.concatenate([q["pts"] for q in s.L]); s.ms = [Mesh(P, np.zeros((1, 3), int), np.zeros(1, int), "prop", contour=False, border=False)]
    def prep(s, skirts): return s
    def pos(s): return s.at
    def head(s): return s.ms[0].V[:1]
    def draw(s, cam, boil, k, sc=None, others=()):
        def mk(cv, cam_, W0, ppu): [lock(cv, cam_, W0, cam_.f / max(1., float(np.dot(q["pts"][0] - cam_.pos, cam_.R[2]))), boil, **q) for q in sorted(s.L, key=lambda q: -float(np.dot(q["pts"][0] - cam_.pos, cam_.R[2]))) if float(np.dot(q["pts"][0] - cam_.pos, cam_.R[2])) > 2.5]
        return render_obj(s.ms, cam, s.at, .8, boil, mk, scale=k, shade_k=0, pad=30, grade=s.grade)

# ---------------------------------------------------------------- the hen
class Bird(Obj):
    """A hen (or, with chick=True, a chick) at a point on the ground, looking along yaw (0 = +z). Units: 10 cm.
    stride: distance walked, moves legs and head. peck: 0..1 thrusts the head forward and down. flap: 0..1 spreads the wings; beat: their phase. lift: height off the ground. tilt: nose up."""
    def __init__(s, x=0., z=0., yaw=0., t=0., stride=0., peck=0., flap=0., beat=0., lift=0., tilt=0., k=1., chick=False, look=0., gape=0., puff=0., reach=(0, 0, 0), seed=0, **kw):
        R0 = rot(Y, yaw); at = V3(x, G + lift, z); hip = V3(0, 1.75, -.1); Rb = rot(X, -tilt); w0 = lambda p: at + (np.atleast_2d(np.asarray(p, float)) * k) @ R0.T; body_ = lambda p: (np.atleast_2d(np.asarray(p, float)) - hip) @ Rb.T + hip; w = lambda p: w0(body_(p)); one = lambda f, p: f(p)[0]
        ph = stride * 2.1 / k; bob = .10 * abs(math.sin(ph)); ms = []; c = dict(body="chick", dark="chick_d", tail="chick_d", breast="chick") if chick else dict(body="henc", dark="henc_d", tail="hent", breast="hencl"); s.eyes = []
        def add(m, f=w): m.V = f(m.V); ms.append(m)
        if chick: add(loft([(0, 1.5 + bob, -1.35), (0, 1.55 + bob, -1.0), (0, 1.6 + bob, -.2), (0, 1.75 + bob, .6), (0, 1.9 + bob, 1.05)], [.15, .75, 1.05, .85, .2], [.12, .70, .95, .85, .2], "chick", 26))
        else:
            b = loft([(0, 3.1 + bob, -2.3), (0, 2.95 + bob, -1.7), (0, 2.6 + bob, -.6), (0, 2.5 + bob, .5), (0, 2.8 + bob, 1.35), (0, 3.2 + bob, 1.75)], np.array([.25, .85, 1.30, 1.34, .95, .35]) * (1 + .22 * puff), np.array([.22, .75, 1.20, 1.28, 1.05, .35]) * (1 + .18 * puff), "henc", 36)
            b.paint = lambda a: np.where(np.sin(a[:, 0] * 2 * math.pi * 9 + np.floor(a[:, 1] / .42) * math.pi) * .5 + .5 > .93 - .0 * a[:, 1], ID["henc_d"], np.where((a[:, 2] > 3.3), ID["hencl"], ID["henc"])); b.edges = [ID["henc_d"], ID["hencl"]]; add(b)
            for i, (an, ln) in enumerate(((-34, 1.7), (-18, 2.1), (0, 2.3), (18, 2.1), (34, 1.7))):       # tail feathers, a fan
                d = nrm(V3(math.sin(math.radians(an)) * .8, 1.15 + .3 * flap, -1.)); q = V3(0, 3.25 + bob, -1.95); add(loft([q, q + d * ln * .5 + V3(0, .05, 0), q + d * ln * .9 - V3(0, .06, .15), q + d * ln - V3(0, .16, .25)], [.10, .24, .22, .02], [.30, .42, .36, .02], "hent", 12, up=X))
            for sg in (-1, 1):                                    # wings: folded flat, or beating
                fa = flap * (52 + 46 * math.sin(beat)); P = [(0, 0, .85), (.02, .02, .3), (.03, 0, -.6), (.0, -.08, -1.5 - .5 * flap), (0, -.1, -1.9 - .8 * flap)]; g = loft(P, np.array([.10, .16, .16, .10, .02]), np.array([.45, .78, .82, .60, .06]) * (1 + .7 * flap), "henc_d", 16); g.paint = lambda a: np.where(a[:, 1] > 1.7, ID["hent"], np.where(((a[:, 1] * 2.6 + 1.4 * np.abs(a[:, 0] - .5)) % 1) < .12, ID["hent"], ID["henc_d"])); g.edges = [ID["hent"]]
                V = g.V + [0, -.45 - .5 * flap, 0]; g.V = V @ rot(Z, sg * fa).T + [sg * (1.22 + .1 * puff), 3.05 + bob + .25 * flap, .1]; add(g)
        nod = .16 * math.sin(ph * 2); nb = V3(0, 3.15 + bob, 1.35) if not chick else V3(0, 2.0 + bob, .7); hd0 = V3(0, 4.75 + bob, 2.15 + nod) if not chick else V3(0, 2.75 + bob, 1.0 + nod * .6); hdp = V3(0, 2.6, 4.3) if not chick else V3(0, 1.0, 2.0); hd = lerp(hd0, hdp, peck) + np.asarray(reach, float); dirh = nrm(lerp((math.sin(math.radians(look)), 0, math.cos(math.radians(look))), (0, -.75, 1), peck)); mid = lerp(nb, hd, .5) + V3(0, .0, -.12) + V3(0, .25, .1) * peck
        if not chick:
            nk = loft(catmull(np.array([nb - V3(0, .3, .35), nb, mid, hd - dirh * .15]), 4), np.interp(np.linspace(0, 1, 13), [0, .3, .7, 1], [.92, .78, .50, .44]) * (1 + .5 * puff), np.interp(np.linspace(0, 1, 13), [0, .3, .7, 1], [.92, .80, .52, .46]) * (1 + .5 * puff), "hencl", 26, up=Z); nk.paint = lambda a: np.where(np.sin(a[:, 0] * 2 * math.pi * 8 + np.floor(a[:, 1] / .30) * math.pi) > .90, ID["henc"], ID["hencl"]); nk.edges = [ID["henc"]]; add(nk)
        r = .50 if not chick else .66; Rh = frame_of(dirh); H_ = lambda p: hd + Rh @ np.asarray(p, float); add(loft([H_((0, -.02, -r * 1.02)), H_((0, .02, -r * .7)), H_((0, .04, 0)), H_((0, 0, r * .72)), H_((0, -.05, r * 1.02))], np.array([.1, .68, 1., .66, .12]) * r, np.array([.1, .72, 1., .70, .12]) * r, "hencl" if not chick else "chick", 24, up=Rh[:, 1]))
        bl = .62 if not chick else .34
        for sg, op in ((1, gape * .30), (-1, -gape * .42)): e = V3(0, op * .5, 1) ; add(loft([H_((0, .04 * sg - .04, r * .70)), H_((0, .03 * sg - .04 + op * .3, r * .70 + bl * .55)), H_((0, -.08 + op * .62 - (.06 if sg > 0 else 0), r * .70 + bl))], [.20 * r / .5, .13 * r / .5, .015], [.12 * r / .5, .08 * r / .5, .012], "beak", 12, up=Rh[:, 1]))
        if not chick:
            cb = loft([H_((0, r * .85, .42)), H_((0, r * 1.30, .22)), H_((0, r * 1.02, .06)), H_((0, r * 1.42, -.10)), H_((0, r * 1.05, -.26)), H_((0, r * 1.25, -.42)), H_((0, r * .72, -.56))], .10, [.12, .22, .22, .26, .22, .18, .06], "comb", 10, up=Rh[:, 1]); add(cb)
            for sg in (-1, 1): add(loft([H_((sg * .10, -r * .55, .36)), H_((sg * .13, -r * .95, .40)), H_((sg * .12, -r * 1.35, .36))], [.07, .13, .04], [.10, .16, .04], "comb", 10, up=X))
        s.eyes = [(one(w, H_((sg * r * .93, .12 * r, r * .30))), R0 @ Rb @ Rh @ V3(sg, .1, .25), .17 if not chick else .15) for sg in (-1, 1)]
        for sg in (-1, 1):                                       # legs: stride keeps the feet moving under the body
            q = math.sin(ph + (0 if sg > 0 else math.pi)); up = max(0, math.cos(ph + (0 if sg > 0 else math.pi))); L = 1.75 if not chick else .95; f = V3(sg * (.55 if not chick else .42), .10 + .55 * up * (stride != 0) + (.5 * lift if lift > .3 else 0) * 0, .75 * q * (stride != 0) + .15); hipj = one(body_, V3(sg * (.55 if not chick else .42), 1.9 if not chick else 1.0, -.05)); kn = lerp(hipj, f, .5) + V3(0, .05, -.30)
            add(tube([hipj, kn, f], np.array([.16, .11, .10]) * (1 if not chick else .8), "beak", n=8), w0)
            for a_ in (-32, 0, 32, 180): d = V3(math.sin(math.radians(a_)), -.05, math.cos(math.radians(a_))) * (.70 if a_ != 180 else .35) * (1 if not chick else .6); add(tube([f, f + d * .6 + V3(0, .06, 0), f + d], np.array([.09, .07, .03]) * (1 if not chick else .8), "beak", n=7), w0)
        s.k_ = k; super().__init__(ms, at=at + V3(0, 2.5 * k, 0), marks=s.mk, **kw)
    def mk(s, cv, cam, W0, ppu):
        for p, n, r in s.eyes:
            v = nrm(cam.pos - p); f = float(np.dot(nrm(n), v))
            if f < .12: continue
            q = cam.proj(p[None])[0]; R = r * s.k_ * cam.f / q[2]; th = np.linspace(0, 2 * math.pi, 18, endpoint=False); e = lambda a, b=0, c=0: q[:2] + np.c_[np.cos(th) * a * R * max(.45, f), np.sin(th) * a * R] + [b * R, c * R]
            cv.poly(e(1.25), INKC); cv.poly(e(1.), C["gild"] if s.k_ > .6 else INKC); cv.poly(e(.62), INKC); cv.poly(e(.20, -.18, -.22), C["white"])
# ---------------------------------------------------------------- cattle with the long horns of the Ankole herds
class Longhorn(Cow):
    """The kit's cow with a long pair of horns. All of them wear the same coat: that is the test."""
    def __init__(s, p, coat=0, horn=1., **k): super().__init__(p, coat, **k); s.horn = horn
    def prep(s, skirts):
        super().prep(skirts); s.ms = [m for m in s.ms if m.mat[0] != ID["hornc"]]
        for sg in (-1, 1):
            t = np.linspace(0, 1, 26); L = s.horn; q = np.c_[sg * (.55 + L * (4.6 * np.sin(t * 2.0) - .6 * t ** 3)), 12.70 + L * (.6 * t + 8.4 * t ** 1.9), 7.65 - 1.5 * t + .9 * t * t]
            m = tube(np.array([s.p.at("head", v) for v in q]), .62 * (1 - t) ** .60 + .04, "hornl", "horn", 16); m.A = np.c_[np.interp(np.arange(len(m.V)) // 16, np.arange(26), t), np.zeros(len(m.V)), np.zeros(len(m.V))]
            m.paint = lambda a: np.where(a[:, 0] > .86, ID["hornl_d"], ID["hornl"]); m.edges = [ID["hornl_d"]]; s.ms.append(m)
        return s
    def horntip(s, sg=1, u=.55): t = u; L = s.horn; return s.p.at("head", (sg * (.55 + L * (4.6 * math.sin(t * 2.0) - .6 * t ** 3)), 12.70 + L * (.6 * t + 8.4 * t ** 1.9), 7.65 - 1.5 * t + .9 * t * t))
    def head(s): return np.array([s.horntip(-1, 1.), s.horntip(1, 1.), s.p.V[0], s.p.V[1]])

# ---------------------------------------------------------------- the bee
class Bee(Obj):
    """A bee at a point in the air, facing along yaw (0 = +z). k: size, 1 = as big as a fist, for close shots."""
    def __init__(s, at, yaw=0., t=0., k=.4, pitch=0., still=0., **kw):
        at = np.asarray(at, float); R = rot(Y, yaw) @ rot(X, pitch); f = lambda p: at + (np.asarray(p, float) * k) @ R.T; ms = []; s.R, s.k_, s.p0 = R, k, at
        ab = loft([(0, .05, -1.55), (0, .02, -1.25), (0, .0, -.75), (0, .02, -.2), (0, .06, .15)], [.03, .34, .62, .60, .28], [.03, .32, .56, .56, .28], "beey", 26); ab.paint = lambda a: np.where(((a[:, 1] * 1.75 + .05) % 1) < .46, ID["beek"], ID["beey"]); ab.edges = [ID["beek"]]; ab.V = f(ab.V); ms.append(ab)
        th = loft([(0, .06, .05), (0, .10, .35), (0, .10, .70), (0, .06, .95)], [.25, .52, .50, .22], [.25, .50, .48, .22], "beey", 22); th.V = f(th.V); ms.append(th); hd = loft([(0, .02, .92), (0, .02, 1.12), (0, .0, 1.38), (0, -.04, 1.52)], [.20, .38, .34, .08], [.20, .38, .36, .08], "beek", 20); hd.V = f(hd.V); ms.append(hd)
        for sg in (-1, 1): ms.append(tube([f((sg * .12, .30, 1.30)), f((sg * .24, .58, 1.52)), f((sg * .34, .62, 1.80))], .035 * k, "beek", n=6))
        for sg in (-1, 1):
            for z in (.2, .5, .75): ms.append(tube([f((sg * .32, -.25, z)), f((sg * .70, -.45, z - .05)), f((sg * .82, -.95, z - .15))], .045 * k, "beek", n=6))
        s.wing = [(sg, (0 if still else 34 * math.sin(t * 95 + (sg > 0) * .3)), z, l) for sg in (-1, 1) for z, l in ((.55, 1.75), (.25, 1.25))]; s.still = still; s.f = f; super().__init__(ms, at=at, marks=s.mk, extra=np.array([f((x, y, z)) for x in (-2, 2) for y in (-1.3, 2) for z in (-2, 2)]), **kw)
    def mk(s, cv, cam, W0, ppu):
        for sg, an, z, l in s.wing:
            for g, al in (((an, 1.),) if s.still else ((an, 1.), (-an, 1.))):
                a = math.radians(28 + g); u = np.array([sg * math.cos(a), math.sin(a), -.35 - .5 * s.still]); u = nrm(u); w = nrm(np.array([0, .15, 1.])); th = np.linspace(0, 2 * math.pi, 22, endpoint=False); P = np.array([s.f(np.array([sg * .22, .45, z]) + u * l * (.5 - .5 * math.cos(q)) + w * .34 * l * math.sin(q) * (.55 + .45 * (.5 - .5 * math.cos(q)))) for q in th]); q = cam.proj(P); cv.poly(q[:, :2], C["wingc"]); cv.line(np.vstack([q[:, :2], q[:1, :2]]), W0 * .5, t0=0, t1=0)
        for sg in (-1, 1):
            p = s.f((sg * .30, .10, 1.28)); n = s.R @ nrm(V3(sg, .15, .55))
            if np.dot(n, nrm(cam.pos - p)) < .05: continue
            q = cam.proj(p[None])[0]; r = .17 * s.k_ * cam.f / q[2]; th = np.linspace(0, 6.283, 18); cv.poly(q[:2] + np.c_[np.cos(th), np.sin(th) * 1.25] * r, C["white"]); cv.poly(q[:2] + np.c_[np.cos(th), np.sin(th) * 1.25] * r * .55, C["ink"])
def buzz(im, cam, P, col=(.10, .07, .09)):
    """The bee's path as a dotted line. P: points already flown, newest last."""
    if len(P) < 4: return im
    im = np.ascontiguousarray(im).astype(np.float32); q = cam.proj(np.asarray(P, float)); n = len(q)
    for i in range(0, n - 1, 3): cv2.line(im, tuple(int(v * 8) for v in q[i, :2]), tuple(int(v * 8) for v in q[min(n - 1, i + 1), :2]), tuple(float(c + (1 - i / n) * .0) for c in col), max(2, int(2 + 4 * i / n)), cv2.LINE_AA, 3)
    return im

# ---------------------------------------------------------------- pots, baskets, food
def pot(x, z, k=1., y=0., R=np.eye(3), fill=None, at=None):
    """A round clay water pot with a short neck. fill: how high the water stands, 0..1."""
    c = V3(x, G + y, z) if at is None else np.asarray(at, float); prof = [(0, 0), (.9, 0), (1.9, .55), (2.55, 1.6), (2.6, 2.4), (2.1, 3.4), (1.35, 4.0), (1.20, 4.45), (1.55, 4.95), (1.62, 5.1), (1.42, 5.1), (1.08, 4.5), (1.20, 4.0), (1.9, 3.2)]; m = lathe([(a * k, b * k) for a, b in prof], "clayp", c, n=54, R=R)
    m.paint = lambda a: np.where((np.abs(a[:, 2] - .40) < .035) & (((np.arctan2(a[:, 0], a[:, 1]) / math.pi * 13) % 1) < .55), ID["clayp_l"], np.where((np.abs(a[:, 2] - .46) < .010) | (np.abs(a[:, 2] - .335) < .010), ID["clayp_d"], ID["clayp"])); m.edges = [ID["clayp_l"], ID["clayp_d"]]; o = [m]
    if fill is not None: h = 3.2 + 1.65 * fill; rr = float(np.interp(h, [3.2, 4.0, 4.5, 5.1], [1.9, 1.22, 1.10, 1.44])); o.append(lathe([(0, (h) * k), (rr * k, h * k)], "dewc", c, n=40, R=R))
    return o
def basket(x, z, r=2.4, h=2.2, y=0., at=None):
    c = V3(x, G + y, z) if at is None else np.asarray(at, float); m = lathe([(0, 0), (r * .62, 0), (r * .84, h * .45), (r, h), (r * 1.05, h * 1.02), (r * .93, h * 1.0), (r * .78, h * .55), (0, h * .5)], "basket", c, n=48)
    m.paint = lambda a: np.where((np.floor(a[:, 2] * 9) + np.floor(np.arctan2(a[:, 0], a[:, 1]) / math.pi * 12)).astype(int) % 2 == 0, ID["basket"], np.where(((a[:, 2] * 9) % 1) < .5, ID["basket_d"], ID["basket"])); m.edges = [ID["basket_d"]]; return m
def ball(c, r, col, k=(1, 1, 1), R=np.eye(3), n=18, dark=None, f=5.):
    p = np.linspace(-math.pi / 2, math.pi / 2, 11); m = lathe([(max(1e-3, math.cos(a)), math.sin(a)) for a in p], col, n=n); m.V = (m.V * r * np.asarray(k)) @ np.asarray(R).T + np.asarray(c, float)
    if dark: m.A = m.V - np.asarray(c, float); m.paint = lambda a: np.where(np.sin(a[:, 0] * f / r + 2 * np.sin(a[:, 1] * f / r)) > .82, ID[dark], ID[col]); m.edges = [ID[dark]]
    return m
def plantain(c, yaw=0., k=1., n=8, seed=0):
    """A hand of green plantain."""
    o = []; r = np.random.default_rng(seed)
    for i in range(n): a = (i - (n - 1) / 2) * .24; R = rot(Y, yaw); P = [V3(a * .6, .1, 0), V3(a * 1.1, .10 + .55, .7), V3(a * 1.6, .55 + .3, 1.6), V3(a * 1.8, .4, 2.4 + .1 * r.normal())]; o.append(loft([np.asarray(c, float) + k * (R @ p) for p in catmull(np.array(P), 4)], k * np.interp(np.linspace(0, 1, 13), [0, .15, .5, .85, 1], [.12, .30, .36, .28, .06]), k * np.interp(np.linspace(0, 1, 13), [0, .15, .5, .85, 1], [.12, .30, .36, .28, .06]), "plant" if i % 3 else "plant_l", 9))
    return o
def bowlfood(x, z, kind, seed=0, y=0., k=1.):
    """A basket heaped with one kind of food: mash, roots, meat, fish or plantain."""
    b = V3(x, G + y, z); r = np.random.default_rng(seed); o = [basket(x, z, 2.4 * k, 2.0 * k, y)]; top = b + V3(0, 1.75 * k, 0)
    if kind == "mash": o.append(ball(top, 2.15 * k, "mash", (1, .85, 1), dark="mash_d", f=3.))
    elif kind == "plantain": [o.extend(plantain(top + V3(.7 * math.cos(i * 2.1), .3 + .5 * i, .7 * math.sin(i * 2.1)) * k, i * 118 + seed * 40, .85 * k, 6, i)) for i in range(4)]
    else:
        col, dk, q = dict(roots=("madder", None, (1.5, .72, .75)), meat=("meat", "meat_d", (1.25, .8, .95)), fish=("fishc", "fishc_d", (2.1, .50, .75)))[kind]
        for i in range(11): u = i / 11; a = i * 2.4; rr = 1.55 * math.sqrt(1 - u) * k; o.append(ball(top + V3(rr * math.cos(a), (.2 + 2.0 * u) * k, rr * math.sin(a)), .72 * k, col, q, rot(Y, r.uniform(0, 180)) @ rot(Z, r.uniform(-22, 22)), 12, dk, 3.))
    return o
def grains(n, f, col=("millet", "millet_l"), r=.075, seed=0):
    """Millet seeds: f(i, random) gives each one's place, or None."""
    q = np.random.default_rng(seed); o = []
    for i in range(n):
        p = f(i, q.random(6))
        if p is not None: m = ball(p, r * (1 + .3 * math.sin(i)), col[i % len(col)], (1, 1.2, 1), n=7); o.append(m)
    return o
def sack(at, k=1., R=np.eye(3), col="cloud", tie="sash_d"):
    """A little cloth bag of millet, tied at the neck."""
    at = np.asarray(at, float); m = lathe([(0, 0), (.9, .02), (1.45, .55), (1.50, 1.2), (1.10, 2.0), (.42, 2.45), (.40, 2.65), (.75, 3.15), (.95, 3.35), (.60, 3.3), (0, 2.9)], col, n=34); th = np.arctan2(m.V[:, 0], m.V[:, 2]); m.V = m.V * (1 + (.05 * np.sin(th * 7) + .03 * np.sin(th * 12))[:, None] * [1, 0, 1]); m.V = (m.V * k) @ np.asarray(R).T + at; t = lathe([(.44, 2.42), (.54, 2.5), (.54, 2.62), (.44, 2.7)], tie, n=24); t.V = (t.V * k) @ np.asarray(R).T + at; return [m, t]
def fence(x0, x1, z, h=17., step=1.1, y=0.):
    """A tall fence of reeds, bound across: how a Ganda king's enclosure is closed off."""
    n = int(abs(x1 - x0) / step); o = []; r = np.random.default_rng(int(abs(x0 * 7 + z)))
    m = box(((x0 + x1) / 2, G + y + h / 2, z), (abs(x1 - x0), h, .6), "reed"); w = abs(x1 - x0); m.paint = lambda a: np.where(np.abs(((a[:, 0] * w / .85) % 1) - .5) > .40, ID["reed_d"], np.where(np.abs(((a[:, 1] * h / 4.4) % 1) - .5) < .05, ID["stoolc"], ID["reed"])); m.edges = [ID["reed_d"], ID["stoolc"]]; return [m]
def leafblade(P, w, col="leaf", light="leaf_l", up=Y):
    """A long leaf along a path, with a pale rib."""
    P = catmull(np.asarray(P, float), 6); n = len(P); u = np.linspace(0, 1, n); m = loft(P, w * np.sin(np.pi * np.clip(u, .02, 1) ** .7) + .02, .05, col, 14, up=up); m.paint = lambda a: np.where((np.abs(a[:, 0] - .0) < .035) | (np.abs(a[:, 0] - 1.) < .035), ID[light], ID[col]); m.edges = [ID[light]]; return m
def drops(im, cam, P, col="#dff2f7", k=1., hi=True):
    """Drops of dew: (point, radius)."""
    im = np.ascontiguousarray(im).astype(np.float32)
    for p, r in P:
        q = cam.proj(np.asarray(p, float)[None])[0]
        if q[2] < 1: continue
        R = max(2., r * k * cam.f / q[2]); c = (int(q[0] * 8), int(q[1] * 8)); cv2.circle(im, c, int((R + max(2, R * .16)) * 8), (.13, .09, .08), -1, cv2.LINE_AA, 3); cv2.circle(im, c, int(R * 8), tuple(float(v) / 255 for v in bgr("#8fc4d6")), -1, cv2.LINE_AA, 3); cv2.circle(im, (int((q[0] - .16 * R) * 8), int((q[1] - .18 * R) * 8)), int(R * .72 * 8), tuple(float(v) / 255 for v in bgr(col)), -1, cv2.LINE_AA, 3); hi and cv2.circle(im, (int((q[0] - .34 * R) * 8), int((q[1] - .38 * R) * 8)), int(R * .24 * 8), (1., 1., 1.), -1, cv2.LINE_AA, 3)
    return im
