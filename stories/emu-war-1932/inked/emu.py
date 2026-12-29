"""The emu: one smooth body grown from capsules, a small skeleton, painted plumage, and a coat of drawn feathers."""
import functools
from inkedkit import *
from inkedkit import mh
from inkedkit.mh import euler
from inkedkit.ink3d import pen

for n, c in dict(emu="#7a5c42", emu_d="#4a352b", emu_l="#a88660", emu_b="#4f93bd", emu_bd="#2c5876", emu_h="#29242c", emu_leg="#81766f", emu_legd="#57504f", emu_eye="#f39a1e", emu_bill="#35303a").items(): colour(n, c)
# joints in the resting pose; y counts from the ground, the bird faces +z
NECK = [np.array(p, float) for p in ((0, 9.9, 2.1), (0, 11.5, 2.65), (0, 13.0, 3.0), (0, 14.4, 3.25))]; HEAD = np.array([0, 15.75, 3.5])
HIP, HOCK, ANK = np.array([.95, 8.3, -.4]), np.array([1.05, 4.35, -1.25]), np.array([1.05, .42, -.05]); C0 = np.array([0, 9., -.6])
TALL = np.array([-9., -3., 4., 8.])                              # the neck held high: degrees each part of it bends forward
FEED = np.array([80., 28., 4., -10.])
def neckpose(down): return TALL + (FEED - TALL) * float(np.clip(down, 0, 1.15))

def _caps():
    c = [("body", (0, 9.2, -2.6), (0, 9.35, 1.0), 2.35, 2.15, .92), ("body", (0, 8.5, -2.2), (0, 8.5, .8), 2.05, 1.9, 1.), ("body", (0, 8.6, -4.6), (0, 9.0, -2.6), 1.15, 2.0, .9), ("body", (0, 9.4, 1.2), (0, 10.1, 2.2), 1.75, 1.05, .9)]
    P = NECK + [HEAD]; r = [1.02, .74, .60, .54, .52]
    for i in range(4): c.append(("n%d" % i, P[i], P[i + 1], r[i], r[i + 1], .95))
    c += [("head", HEAD + [0, .10, -.05], HEAD + [0, .16, .75], .80, .66, .92), ("head", HEAD + [0, .0, .8], HEAD + [0, -.08, 1.45], .52, .30, .95)]
    for s, n in ((1, "L"), (-1, "R")):
        m = np.array([s, 1, 1]); c += [("u" + n, HIP * m, HOCK * m, 1.28, .40, .82), ("l" + n, HOCK * m, ANK * m, .37, .30, 1.)]
        c += [("f" + n, ANK * m + [0, -.05, .05], ANK * m + [dx * s, -.18, dz], .30, .19, 1.) for dx, dz in ((0, 1.75), (.62, 1.25), (-.55, 1.2))]
    return c
@functools.lru_cache(None)
def rest():
    from skimage.measure import marching_cubes
    caps = [(n, np.array(a, float), np.array(b, float), ra, rb, sx) for n, a, b, ra, rb, sx in _caps()]; st = .20; lo = np.array([-2.9, -.4, -6.4]); hi = np.array([2.9, 17.4, 6.2]); n = ((hi - lo) / st).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + st * np.arange(n[i]) for i in range(3)], indexing="ij"), -1); f = None
    def dist(p, a, b, ra, rb, sx): q = p - a; d = b - a; t = np.clip((q @ d) / (d @ d + 1e-9), 0, 1); e = q - t[..., None] * d; return np.sqrt((e[..., 0] / sx) ** 2 + e[..., 1] ** 2 + e[..., 2] ** 2) - (ra + (rb - ra) * t)
    for c in caps: d = dist(g, *c[1:]); k = .30 if c[0][0] in "bn" else .15; f = d if f is None else -k * np.logaddexp(-f / k, -d / k)
    V, T, _, _ = marching_cubes(f, 0., spacing=(st,) * 3); V = V + lo; T = T.astype(np.int64); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if np.einsum("ij,ij->", N, V[T].mean(1) - V.mean(0)) < 0: T = T[:, ::-1]
    names = list(dict.fromkeys(c[0] for c in caps)); D = np.full((len(V), len(names)), 1e3)
    for c in caps: j = names.index(c[0]); D[:, j] = np.minimum(D[:, j], np.maximum(dist(V, *c[1:]), 0))
    for j, nm in enumerate(names):
        if nm[0] in "ulf": D[(V[:, 0] * (1 if nm[-1] == "L" else -1)) < 0, j] = 1e3
    w = 1 / (D + .22) ** 4; w /= w.sum(1, keepdims=True); T = np.ascontiguousarray(T); return dict(V=V, T=T, W=w, names=names, an=Anchors(V, T), N=vnormals(V, T))

class EmuPose:
    """root: (x, height above the ground, z). feet: {"L": (forward, up, pitch, across)}. neck: four bends in degrees, forward is plus."""
    def __init__(s, root=(0, 0, 0), yaw=0., pitch=0., feet=None, neck=None, head=0., turn=0., beak=0., roll=0., sway=0., tilt=0., size=1.):
        D = rest(); s.D, s.k, s.yaw, s.beak = D, size, yaw, beak; k = size; neck = TALL if neck is None else np.asarray(neck, float); R0 = euler(0, yaw, 0); Rb = R0 @ euler(pitch, sway, roll); base = np.array([root[0], GROUND + root[1], root[2]], float); s.R0 = R0
        place = lambda p: base + k * (R0 @ C0 + Rb @ (np.asarray(p, float) - C0)); Rg, P, H_ = {}, {}, {}; Rg["body"], P["body"], H_["body"] = Rb, place(C0), C0; J = NECK + [HEAD]; R, at = Rb, place(J[0])
        for i in range(4): R = R @ euler(neck[i], turn * (.10, .20, .25, .20)[i], tilt * .12); Rg["n%d" % i], P["n%d" % i], H_["n%d" % i] = R, at, J[i]; at = at + k * R @ (J[i + 1] - J[i])
        Rg["head"], P["head"], H_["head"] = R @ euler(head, turn * .25, tilt * .52), at, HEAD; feet = feet or {}
        for S, sx in (("L", 1), ("R", -1)):
            m = np.array([sx, 1, 1]); a, b, l = HIP * m, HOCK * m, ANK * m; dz, dy, pit, dx = (tuple(feet.get(S, ())) + (0, 0, 0, 0))[:4]; tgt = base + R0 @ (k * l + [dx, dy, dz]); A = place(a); L1, L2 = k * np.linalg.norm(b - a), k * np.linalg.norm(l - b); v = tgt - A; dd = np.linalg.norm(v); dm = (L1 + L2) * .997
            if dd > dm: tgt = A + v / dd * dm; dd = dm
            u = nrm(tgt - A); w = (L1 ** 2 - L2 ** 2 + dd ** 2) / (2 * dd); y = math.sqrt(max(0, L1 ** 2 - w * w)); pole = -(R0 @ Z); M = A + u * w + nrm(pole - u * np.dot(pole, u)) * y       # an emu's hock bends backwards
            Rg["u" + S], P["u" + S], H_["u" + S] = mh.between(b - a, Z, M - A, R0 @ Z), A, a; Rg["l" + S], P["l" + S], H_["l" + S] = mh.between(l - b, Z, tgt - M, R0 @ Z), M, b; Rg["f" + S], P["f" + S], H_["f" + S] = R0 @ euler(pit, 0, 0), tgt, l
        s.Rg, s.P, s.H = Rg, P, H_; V = np.zeros_like(D["V"])
        for j, nm in enumerate(D["names"]): V += D["W"][:, j, None] * (k * (D["V"] - H_[nm]) @ Rg[nm].T + P[nm])
        s.V = V
    def at(s, b, p): return s.P[b] + s.k * (np.asarray(p, float) - s.H[b]) @ s.Rg[b].T

# ---------------------------------------------------------------- how they move
def emu_stand(x=0., z=0., yaw=0., down=0., t=0., seed=0, turn=0., head=0., tilt=0., size=1., beak=0., stag=.5, neck=None, pitch=0.):
    b = math.sin(t * 2.1 + seed * 1.7); n = neckpose(down) if neck is None else np.asarray(neck, float)
    return EmuPose((x, .06 * b - .5 * down, z), yaw, pitch + 13 * down + .8 * b, {"L": (stag, 0, 0), "R": (-stag, 0, 0)}, n + np.array([1., .5, -.5, -1]) * 1.4 * b, head, turn, beak, 0, 0, tilt, size)
def emu_walk(dist, x=0., z0=0., yaw=0., t=0., seed=0, down=0., stride=5.4, turn=0., head=0., size=1., beak=0., bobs=1.):
    """Stalking along: a foot stays planted while it carries weight. dist runs along the heading."""
    st = stride * size; du = .62; ph = dist * du / st + seed * .37; F = {}
    for S, o in (("L", 0.), ("R", .5)):
        u = (ph + o) % 1.
        if u < du: F[S] = (st * (.5 - u / du), 0, 26 * max(0, u / du - .82) / .18)
        else: q = (u - du) / (1 - du); F[S] = (st * (-.5 + q * q * (3 - 2 * q)), 2.0 * size * math.sin(math.pi * q) ** 1.1, 26 * (1 - q) + 42 * math.sin(math.pi * q) * (1 - q) - 14 * math.sin(math.pi * q) * q)
    d = euler(0, yaw, 0) @ Z; a = 4 * math.pi * ph; b = math.sin(a + .6) * bobs                # the head pecks forward once a step
    return EmuPose((x + d[0] * dist, -.42 * size + .16 * b - .5 * down, z0 + d[2] * dist), yaw, 1.4 * b + 13 * down, F, neckpose(down) + np.array([5.5, 2., -4., -4.5]) * b * (1 - .5 * down), head, turn, beak, 2.2 * math.sin(2 * math.pi * ph), 0, 0, size)
def emu_run(dist, x=0., z0=0., yaw=0., t=0., seed=0, down=0., stride=12.5, turn=0., head=0., size=1., beak=0., bobs=1.):
    """Flat out: body low, neck stretched, both feet off the ground between strides."""
    du = .34; st = stride * du * 1.12 * size; cyc = st / du; ph = dist / cyc + seed * .37; F = {}
    for S, o in (("L", 0.), ("R", .5)):
        u = (ph + o) % 1.
        if u < du: F[S] = (st * (.5 - u / du), 0, 34 * max(0, u / du - .7) / .3, -.5 if S == "L" else .5)
        else:
            q = (u - du) / (1 - du); e = q * q * (3 - 2 * q); F[S] = (st * (-.5 + e) - 2.4 * math.sin(math.pi * min(1, q * 1.7)) * (q < .59) + 1.5 * math.sin(math.pi * q ** 1.6) * (q > .3), (4.3 * math.sin(math.pi * q ** .8) ** 1.2) * size, 34 + 58 * math.sin(math.pi * q ** .7) - 46 * q, -.5 if S == "L" else .5)
    d = euler(0, yaw, 0) @ Z; a = 4 * math.pi * ph; b = math.sin(a - .5) * bobs
    return EmuPose((x + d[0] * dist, -.9 * size + .5 * b, z0 + d[2] * dist), yaw, 9 + 3 * b, F, np.array([30., 10., -12., -16.]) + np.array([5., 2., -4., -4.]) * b, head - 10, turn, beak, 4.5 * math.sin(2 * math.pi * ph), 6 * math.sin(2 * math.pi * ph), 0, size)

@functools.lru_cache(None)
def _coat(n):
    """Where the drawn feathers sit: spot, direction, length, width and shade, from the tail forward so they lie like roof tiles."""
    D = rest(); V, T = D["V"], D["T"]; c = V[T].mean(1); N = nrm(D["N"][T].mean(1)); r = np.random.default_rng(8); leg = D["W"][:, [i for i, k in enumerate(D["names"]) if k[0] in "ulf"]].sum(1)[T].mean(1)
    ok = np.where((c[:, 1] > 7.0) & (c[:, 1] < 11.4) & (c[:, 2] < 2.9) & (c[:, 1] < 12.6 - .55 * c[:, 2]) & ((leg < .5) | (c[:, 1] > 7.6)))[0]; ar = np.linalg.norm(np.cross(V[T[ok, 1]] - V[T[ok, 0]], V[T[ok, 2]] - V[T[ok, 0]]), axis=1); ar = ar * np.where(c[ok, 1] < 8.6, 1.9, 1.); i = ok[r.choice(len(ok), n, p=ar / ar.sum())]; o = []
    for j in i:
        p, m = c[j], N[j]; low = np.clip((10.2 - p[1]) / 3., 0, 1); d = np.array([.16 * np.sign(p[0]) * low, -.32 - .95 * low, -1.05 + .35 * low]) + r.normal(0, .13, 3); d = nrm(d - m * np.dot(d, m) * .85); ln = r.uniform(1.25, 2.0) * (1 + .55 * low) * (1 - .4 * (p[2] > 1.4)); o.append((p[2] * .8 + p[1] * .55, p, d, m, ln, r.uniform(.13, .21), int(r.integers(6)), int(r.integers(9999))))
    o.sort(key=lambda q: q[0]); return D["an"].pin([q[1] for q in o]), np.array([q[2] for q in o]), np.array([q[3] for q in o]), [q[4:] for q in o]

class Emu:
    """One emu in a scene. lid: 0 wide open, 1 shut. n: how many drawn feathers; fewer for a flock."""
    def __init__(s, p, seed=0, lw=1., blur=0., grade=None, lid=.38, look=(0, 0), group=None, sdir=None, shadow=True, z=None, n=190, wind=.4): s.p, s.seed, s.lw, s.blur, s.grade, s.lid, s.look, s.group, s.sdir, s.shadow, s.z, s.n, s.wind = p, seed, lw, blur, grade, lid, look, group, sdir, shadow, z, n, wind
    def prep(s, skirts):
        p, D = s.p, s.p.D; m = Mesh(p.V, D["T"], np.full(len(D["T"]), ID["emu"]), "emu"); m.A = np.c_[D["V"], D["W"][:, [i for i, k in enumerate(D["names"]) if k[0] == "l" or k[0] == "f"]].sum(1)]; r = np.random.default_rng(s.seed + 5); ph = r.uniform(0, 6.3, 4)
        def paint(a):
            x, y, z, lg = a.T; j = .16 * np.sin(np.arctan2(x, z - 2.6) * 5 + ph[0]) + .10 * np.sin(np.arctan2(x, z - 2.6) * 11 + ph[1]); al = -z - .5 * y; ac = y - .5 * z + .5 * np.sin(x * 2.3 + ph[3]); n = np.sin(ac * 4.6 + x * 3.1 + ph[0] + 1.3 * np.sin(al * 1.1 + x * 1.7 + ph[1])) + .7 * np.sin(al * 2.1 + ac * 1.7 - x * 2.6 + ph[2])
            id = np.where(n > 1.05, ID["emu_l"], np.where(n < -.85, ID["emu_d"], ID["emu"])); h = y + .35 * (z - 2.3); nk = (h > 11.5 + j) & (z > 1.0); id[nk] = ID["emu_b"]
            id[nk & (y > 16.0 + .10 * np.sin(x * 9) - .55 * np.clip((z - 4.0), -.4, .8) - .5 * (z < 3.4))] = ID["emu_h"]; id[(y > 14.5) & (z > 4.75)] = ID["emu_h"]; id[(lg > .45) & (y < 5.4)] = ID["emu_leg"]; id[(y < .55) & (z > .75) | (y < .30)] = ID["emu_legd"]; return id
        m.paint = paint; m.edges = [ID["emu_b"], ID["emu_h"], ID["emu_leg"]]; o = [m]; g = p.beak; W_ = lambda q: np.array([p.at("head", v) for v in q]); k = p.k
        o.append(tube(W_([(0, 15.80, 4.45), (0, 15.78, 4.95), (0, 15.62, 5.65), (0, 15.40, 6.12)]), k * np.array([.44, .36, .22, .05]), "emu_bill", "horn", 12, flat=1.)); q = np.array([(0, 0, 0), (0, -.02, .5), (0, .02, 1.05), (0, .06, 1.42)]) @ rot(X, 34 * g).T + [0, 15.42, 4.45]; o.append(tube(W_(q), k * np.array([.32, .27, .17, .04]), "emu_bill", "horn", 12))
        s.ms = o; return s
    def pos(s): return s.p.P["body"]
    def head(s):
        V = s.p.V; lo, hi = V.min(0) - 1.7, V.max(0) + 1.7; return np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1] + 1.4, hi[1]) for z in (lo[2], hi[2])] + [s.p.at("head", v) for v in ((0, 18.6, 3.4), (1.6, 17.9, 3.2), (-1.6, 17.9, 3.2))])
    def draw(s, cam, boil, k, sc=None, others=()):
        p, D, an = s.p, s.p.D, s.p.D["an"]; V = p.V; hr = p.Rg["head"]; N = vnormals(V, D["T"]); SH = ["emu", "emu", "emu_d", "emu_l", "emu", "emu_d"]; tw = boil * .7
        def feathers(cv, cam_, W0, ppu):
            A, dv, nm, q = _coat(s.n); P3 = an.at(V, A); n = nrm(an.at(N, A)); jb = p.Rg["body"]; vis = np.einsum("ij,ij->i", n, nrm(cam_.pos - P3)); pr = cam_.proj(P3 + n * .05); ok = cv.sc.visible(pr, .45); dv = dv @ jb.T; fat = (190 / s.n) ** .33
            for i, (ln, wd, sh, sd) in enumerate(q):
                if vis[i] < -.10 or not ok[i]: continue
                f = s.wind * (.5 * math.sin(tw * 1.9 + sd) + .5) * .5; d = nrm(dv[i] + n[i] * .10 + p.R0 @ np.array([0, .25, -.55]) * f); L_ = ln * p.k * fat; b = P3[i] + n[i] * .04; lock(cv, cam_, W0 * .82, ppu, boil, np.array([b, b + d * L_ * .5 + n[i] * .10, b + d * L_ + np.array([0, -.16, 0]) * L_]), wd * p.k * fat, SH[sh], z=pr[i, 2] - .35, seed=sd, inner=0, taper=.55, fat=.7)
        def marks(cv, cam_, W0, ppu):
            Ln = liner(cv, cam_, boil)
            for a, w in _lines():
                P3 = an.at(V, a)
                if np.einsum("ij,ij->i", an.at(N, a), nrm(cam_.pos - P3)).mean() > .06: Ln(P3, W0 * w, t=6, eps=.12)
            for sg in (-1, 1):
                a = an.pin([np.array([sg * .72, 16.03, 4.02])]); c = an.at(V, a)[0]; e = nrm(an.at(N, a)[0]); vs = np.dot(e, nrm(cam_.pos - c)); pc = cam_.proj(c[None]); L_ = nrm(cam_.pos - c)
                if vs < .05 or not cv.sc.visible(pc, .35)[0]: continue
                fz = nrm(hr @ np.array([0, 0, 1.]) - e * np.dot(hr @ Z, e)); fy = nrm(np.cross(e, fz)); fy = fy * np.sign(np.dot(fy, hr @ Y)); th = np.linspace(0, 2 * np.pi, 30); r_ = .40 * p.k; E = lambda kx, ky, ox=0, oy=0, t_=th: cam_.proj(c + e * .05 + (fz * (np.cos(t_) * kx + ox)[:, None] + fy * (np.sin(t_) * ky + oy)[:, None]) * r_)[:, :2]; zz = pc[0, 2]; kw = dict(z=zz, bias=.4)
                cv.poly(E(1.32, 1.28), C["emu_bd"], **kw); cv.poly(E(1, 1), C["emu_eye"], **kw); lx, ly = .30 * s.look[0], .30 * s.look[1]; cv.poly(E(.50, .52, .06 + lx, ly), C["ink"], **kw); cv.poly(E(.15, .15, .24 + lx, .22 + ly), C["white"], **kw)
                yl = 1.02 - 2.04 * float(np.clip(s.lid, 0, 1)); xs = np.linspace(-1, 1, 15); al = np.pi - np.arccos(np.clip(-xs, -1, 1)); w = np.sqrt(np.maximum(0, 1.12 ** 2 - yl * yl)); top = np.linspace(math.atan2(yl, w), math.pi - math.atan2(yl, w), 18); cp = E(1.12, 1.12, 0, 0, top); q0 = E(1., 1., 0, 0, np.array([0.]))
                lidc = np.vstack([cp, ]); cv.poly(lidc, C["emu_bd"], **kw) if s.lid > .02 else None; cv.line(E(1.05, 1.03), W0 * .8, sm=0, t0=0, t1=0, **kw)
                ed = c + e * .06 + (fz * np.linspace(-w * 1.08, w * 1.12, 12)[:, None] + fy * (yl + .10 * (1 - np.linspace(-1, 1, 12) ** 2) - .06 * np.linspace(-1, 1, 12))[:, None]) * r_; cv.line(cam_.proj(ed)[:, :2], W0 * 1.35, sm=0, **kw)
            b0 = [(-46, 1.55), (-28, 1.9), (-10, 2.1), (9, 2.15), (27, 1.9), (45, 1.5)]                       # the ruffled crest
            for row, zz0 in ((0, 3.25), (1, 3.75)):
                for i, (an_, l) in enumerate(b0):
                    ra = math.radians(an_ * (1.1 if row else .9) + 3 * math.sin(tw * 2 + i * 1.7 + row)); b = p.at("head", (.62 * math.sin(ra), 15.95 + .72 * math.cos(ra), zz0)); d = hr @ nrm(np.array([math.sin(ra), math.cos(ra), -.42 + .35 * row])); l = l * p.k * (.84 if row else 1.); zc = cam_.proj(b[None])[0, 2]; lock(cv, cam_, W0 * .8, ppu, boil, np.array([b, b + d * l * .5, b + d * l + hr @ np.array([.10 * (i - 2.5), 0, -.30]) * p.k]), .125 * p.k, "emu_h", z=zc - .75, seed=i + 9 * row, inner=0, taper=.75)
        at = p.P["head"] * .4 + p.P["body"] * .6; cv = render_obj(s.ms, cam, at, s.lw, boil, marks, s.sdir, None, s.grade, k, sc, others, extra=s.head())
        if cv is not None: ppu = cam.f / max(cv.zref, 1); feathers(cv, cv.sc.cam, s.lw * np.clip(4.6 * (ppu / 120) ** .42, 1.5, 8.5), ppu)      # over the body's outline, so the edge is all feathers
        return cv
@functools.lru_cache(None)
def _lines():
    """Pen marks on the neck, the legs' scales and the bill."""
    D = rest(); an = D["an"]; r = np.random.default_rng(4); o = []
    for sg in (-1, 1):
        for _ in range(13): u = r.uniform(.12, .93); y = 11.7 + 3.9 * u; z = 2.7 + .85 * u + r.uniform(-.38, .38); l = r.uniform(.35, .85); o.append((an.cast(np.array([(z, y), (z + .05, y - l * .5), (z + .02, y - l)]), "x", sg), .5))
        o.append((an.cast(catmull([(5.55, 15.52), (5.0, 15.62), (4.5, 15.66), (4.15, 15.52)], 5), "x", sg), .8)); m = np.array([sg, 1, 1])
        for i in range(10): c = (HOCK + (ANK - HOCK) * (.08 + .088 * i)) * m; o.append((an.cast(np.array([(c[0] - .30, c[1]), (c[0], c[1] - .09), (c[0] + .30, c[1])]), "z", 1, D["V"][D["T"]][:, :, 1].max(1) < 5), .42))
        for i in range(10): c = (HOCK + (ANK - HOCK) * (.08 + .088 * i)) * m; o.append((an.cast(np.array([(c[2] - .20, c[1] + .02), (c[2] + .10, c[1] - .06), (c[2] + .32, c[1])]), "x", sg, D["V"][D["T"]][:, :, 1].max(1) < 5), .38))
    for x in (-.25, .05, .3):
        for y in (12.6, 13.7, 14.6): o.append((an.cast(np.array([(x, y + .3), (x + .03, y), (x, y - .3)]), "z", 1), .45))
    return o
