"""Things: the Lewis gun, crates, cartridges, signs, desk, typewriter, papers, fence, sacks."""
from inkedkit import *
from cast import *
from PIL import Image, ImageDraw, ImageFont
import functools, os
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "fredoka700.woff"); TYPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "DejaVuSansMono-Bold.ttf")

def moved(ms, at=(0, 0, 0), R=np.eye(3), k=1.):
    """Place meshes built round the origin."""
    for m in ms: m.V = np.asarray(at, float) + k * m.V @ np.asarray(R).T
    return ms
def box(size, col, at=(0, 0, 0), R=np.eye(3), name="prop", paint=None, edges=(), bev=.0, n=1):
    """A box; paint(a) gets (face, u, v): face 0..5 (right, left, top, bottom, front, back), u and v in -1..1."""
    s = np.asarray(size, float) / 2; V, T, A = [], [], []; F = [((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, -1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0))]
    for i, (c, u, v) in enumerate(F):
        c, u, v = map(np.array, (c, u, v)); b = len(V)
        g = np.linspace(-1, 1, 9); [(V.append((c + u * a_ + v * e_) * s), A.append((i, a_, e_))) for e_ in g for a_ in g]        # a grid, so hidden edges can be told from visible ones
        T += [[b + r * 9 + q, b + r * 9 + q + 1, b + r * 9 + q + 10] for r in range(8) for q in range(8)] + [[b + r * 9 + q, b + r * 9 + q + 10, b + r * 9 + q + 9] for r in range(8) for q in range(8)]
    m = Mesh(np.array(V, float), np.array(T), np.full(len(T), ID[col]), name, contour=False); m.A = np.array(A, float)
    if paint: m.paint = paint; m.edges = [ID[e] for e in edges]
    return moved([m], at, R)[0]

def lewis(at, aim=(0, 0, 1), recoil=0., legs=True, spin=0., k=1.):
    """A Lewis gun pointing along aim: fat cooling jacket, flat drum on top, wooden butt. at: where the drum sits."""
    f = nrm(aim); r = nrm(np.cross(Y, f)); u = np.cross(f, r); R = np.stack([r, u, f], 1); z = -recoil; o = []
    j = lathe([(0, 1.0), (.40, 1.0), (.46, 1.1), (.46, 6.2), (.40, 6.35), (.40, 6.9), (.48, 7.1), (.48, 7.9), (.30, 7.95), (0, 7.9)], "gunmetal", n=28); j.V = j.V[:, [0, 2, 1]] * [1, 1, 1]; j.T = j.T[:, ::-1]; j.A = np.c_[np.arctan2(j.V[:, 0], j.V[:, 1]), j.V[:, 2]]
    j.paint = lambda a: np.where(((a[:, 1] * 2.2) % 1 < .14) & (a[:, 1] > 1.2) & (a[:, 1] < 6.1) | (a[:, 1] > 7.6), ID["gunmetal_d"], ID["gunmetal"]); o.append(j)
    o.append(box((.62, .78, 3.4), "gunmetal_d", (0, -.02, -.6))); o.append(box((.34, .30, 1.2), "gunmetal", (0, .48, -1.4)))
    d = lathe([(0, .62), (1.42, .62), (1.55, .68), (1.55, .98), (1.42, 1.06), (.42, 1.10), (.42, 1.20), (0, 1.22)], "gunmetal", (0, 0, .2), n=40); th = np.arctan2(d.V[:, 0], d.V[:, 2] - .2); rr = np.hypot(d.V[:, 0], d.V[:, 2] - .2); d.A = np.c_[d.V[:, 0], d.V[:, 2] - .2, d.V[:, 1]]
    def dp(a, spin=spin): t = np.arctan2(a[:, 0], a[:, 1]) + spin; r_ = np.hypot(a[:, 0], a[:, 1]); id = np.full(len(a), ID["gunmetal"]); id[(np.abs(((t / (2 * np.pi) * 16) % 1) - .5) < .10) & (r_ > .55) & (r_ < 1.40) & (a[:, 2] > .9)] = ID["gunmetal_d"]; id[r_ < .42] = ID["brass"]; return id
    d.paint = dp; d.edges = [ID["gunmetal_d"], ID["brass"]]; o.append(d)
    b = tube([(0, -.05, -2.2), (0, -.16, -3.0), (0, -.42, -4.2), (0, -.52, -5.2)], [.30, .36, .56, .66], "wood", n=16); b.V[:, 0] *= .55; o.append(b); g = tube([(0, -.3, -1.75), (0, -.95, -2.05), (0, -1.35, -2.2)], [.24, .24, .20], "wood", n=12); o.append(g); o.append(tube([(0, -.35, -1.2), (0, -.75, -1.25), (0, -.8, -1.6)], .06, "gunmetal_d", n=8))
    if legs: o += [tube([(0, -.3, 5.4), (s * 1.0, -2.9, 5.9)], .11, "gunmetal_d", n=10) for s in (-1, 1)]
    for m in o: m.V = m.V + [0, 0, z]
    return moved(o, at, R, k)
GRIP, FORE = np.array([0, -.85, -2.0]), np.array([0, -.75, 1.6])  # where the hands go, in the gun's own terms
def gun_at(at, aim, p, k=1.): f = nrm(aim); r = nrm(np.cross(Y, f)); u = np.cross(f, r); return np.asarray(at, float) + k * (r * p[0] + u * p[1] + f * p[2])

@functools.lru_cache(None)
def words_mask(text, w, h, size, font=FONT, spacing=8):
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(font, size); b = d.multiline_textbbox((0, 0), text, font=f, align="center", spacing=spacing); d.multiline_text(((w - b[2] + b[0]) / 2 - b[0], (h - b[3] + b[1]) / 2 - b[1]), text, font=f, fill=255, align="center", spacing=spacing); return np.asarray(im)
def lettered(col, ink, text, w, h, size, face=4, **k):
    """Paint for a box face with drawn lettering on it."""
    M = words_mask(text, w, h, size, **k)
    def paint(a): id = np.full(len(a), ID[col]); m = np.round(a[:, 0]).astype(int) == face; x = np.clip(((a[m, 1] + 1) / 2 * w).astype(int), 0, w - 1); y = np.clip(((1 - a[m, 2]) / 2 * h).astype(int), 0, h - 1); q = id[m]; q[M[y, x] > 110] = ID[ink]; id[m] = q; return id
    return paint
def crate(at, yaw=0., k=1., text="AMMUNITION\n.303"):
    """An ammunition crate with battens and rope handles. at: middle of its bottom."""
    P = lettered("crate", "leather_d", text, 460, 250, 58); 
    def paint(a): id = P(a); id[(np.abs(np.abs(a[:, 2]) - .34) < .02) & (np.abs(a[:, 0]) != 4)] = ID["crate_d"]; return id
    o = [box((5.0, 2.7, 2.9), "crate", (0, 1.35, 0), paint=paint, edges=["crate_d"])]
    for s in (-1, 1): o += [box((.34, 2.8, 3.05), "crate_d", (s * 2.2, 1.38, 0)), tube([(s * 2.52, 1.9, -.6), (s * 2.85, 1.35, -.45), (s * 2.92, 1.2, 0), (s * 2.85, 1.35, .45), (s * 2.52, 1.9, .6)], .11, "cream_d", n=8)]
    return moved(o, at, rot(Y, yaw), k)
def round303(at, d, k=1.):
    """One .303 cartridge, pointing along d."""
    d = nrm(d); a = nrm(np.cross(d, Y if abs(d[1]) < .9 else X)); R = np.stack([a, d, np.cross(a, d)], 1); m = lathe([(0, 0), (.23, 0), (.23, .08), (.18, .10), (.18, .16), (.21, .2), (.19, 1.55), (.13, 1.85), (.13, 2.05)], "brass", n=16); q = lathe([(.125, 2.0), (.125, 2.3), (.09, 2.65), (.02, 2.95)], "clay", n=16); return moved([m, q], at, R, k)
def sign(at, text, yaw=0., lean=0., w=7.5, h=4.2, size=150, post=9.5):
    R = rot(Y, yaw) @ rot(Z, lean); return moved([box((.5, post, .4), "crate_d", (0, post / 2, -.25)), box((w, h, .3), "paper", (0, post - h * .45, .1), paint=lettered("paper", "red_d", text, 640, int(640 * h / w), size), edges=["red_d"])], at, R)
def fence(x0, x1, z, gap=(), yaw=0., seed=3, broken=(), wires=(2.2, 4.0, 5.8)):
    """Bush posts and wire. gap and broken: post numbers that are missing or knocked over."""
    o = []; xs = np.arange(x0, x1 + .1, 6.5); r = np.random.default_rng(seed); tops = []
    for i, x in enumerate(xs):
        ln = r.uniform(-5, 5) + (62 if i in broken else 0); R = rot(Z, -ln); b = np.array([x, GROUND, z]); tops.append((b, R)); 
        if i not in gap: o.append(tube([b + R @ np.array([.12 * math.sin(h * 1.3 + i), h, 0]) for h in np.linspace(-.3, 7.4 + r.uniform(-.5, .5), 6)], [.42, .40, .38, .40, .37, .36], "wood", n=10))
    for w in wires:
        for i in range(len(xs) - 1):
            if i in gap or i + 1 in gap: continue
            a, b = tops[i][0] + tops[i][1] @ np.array([0, w, .3]), tops[i + 1][0] + tops[i + 1][1] @ np.array([0, w, .3]); o.append(tube([lerp(a, b, u) - [0, .5 * 4 * u * (1 - u) * .35, 0] for u in np.linspace(0, 1, 7)], .055, "gunmetal_d", "spear", 5))
    return o
def sack(at, yaw=0., k=1., text="WHEAT"):
    m = lathe([(0, 0), (1.5, 0), (1.85, .5), (1.95, 1.8), (1.8, 3.2), (1.35, 3.9), (.75, 4.15), (.62, 4.4), (1.0, 4.9), (.8, 4.95), (0, 4.7)], "cream_d", n=36); M = words_mask(text, 420, 160, 104); m.A[:, 2] = m.V[:, 1] / 5
    def paint(a, M=M): t = np.arctan2(a[:, 0], a[:, 1]); id = np.full(len(a), ID["cream_d"]); x = ((t / 1.5 + .5) * 420).astype(int); y = ((.62 - a[:, 2]) / .22 * 160).astype(int); ok = (x >= 0) & (x < 420) & (y >= 0) & (y < 160); q = id[ok]; q[M[y[ok], x[ok]] > 110] = ID["red_d"]; id[ok] = q; return id
    m.paint = paint; m.edges = [ID["red_d"]]; return moved([m, tube([(.70 * math.sin(a), 4.38, .70 * math.cos(a)) for a in np.linspace(0, 6.28, 22)], .10, "crate_d", n=8)], at, rot(Y, yaw), k)
def typewriter(at, yaw=0., key=0., slide=0., k=1., paper=.6):
    """Black typewriter, facing its typist at +z. slide: carriage, -1 to 1; key: which keys are down, by time."""
    o = [box((5.4, .5, 4.6), "gunmetal_d", (0, .25, 0)), box((4.9, 2.2, 2.2), "gunmetal_d", (0, .85, -1.0))]
    pr = [(0, 0), (.42, 0), (.42, 6.4), (0, 6.4)]; c = lathe(pr, "gunmetal", n=20); c.V = c.V[:, [1, 0, 2]] - [3.2, 0, 0]; c.T = c.T[:, ::-1]; c.V = c.V + [slide, 2.35, -1.1]; o.append(c); o += [tube([(slide + s * 3.2, 2.35, -1.1), (slide + s * 3.6, 2.35, -1.1)], .34, "gunmetal_d", n=12) for s in (-1, 1)]
    for r in range(3):
        for i in range(9): dn = .16 * (((i * 7 + r * 3) % 9) == int(key) % 9); o.append(lathe([(0, .12), (.20, .12), (.22, 0), (0, 0)], "cream", ((i - 4) * .52 + .13 * r, .72 + .30 * (2 - r) - dn, .55 + .62 * r), n=12))
    if paper: V = np.array([[slide + x, 2.6 + h * paper * 1.0, -1.25 - .10 * h * h * .3] for h in np.linspace(0, 5.2, 8) for x in (-1.9, 1.9)]); T = [[2 * i, 2 * i + 1, 2 * i + 3] for i in range(7)] + [[2 * i, 2 * i + 3, 2 * i + 2] for i in range(7)]; T = np.array(T + [t[::-1] for t in T]); o.append(Mesh(V, T, np.full(len(T), ID["paper"]), "prop", contour=False))
    return moved(o, at, rot(Y, yaw), k)
def sheet_of(c, n, up, w=3.4, h=4.6, text=None, size=60, col="paper", inkc="ink", curl=.25, tex=(520, 700), font=TYPE):
    """A sheet of paper, facing n."""
    n = nrm(n); up = nrm(np.asarray(up, float) - n * np.dot(up, n)); r = np.cross(up, n); V, A = [], []
    for v in np.linspace(-1, 1, 9):
        for u in np.linspace(-1, 1, 7): V.append(np.asarray(c, float) + r * u * w / 2 + up * v * h / 2 + n * curl * (u * u - .3 + .5 * v * v)); A.append((4, u, v))
    q = tris([[i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j] for i in range(8) for j in range(6)]); m = Mesh(np.array(V), np.concatenate([q, q[:, ::-1]]), np.full(2 * len(q), ID[col]), "prop", contour=False); m.A = np.array(A, float)
    if text: m.paint = lettered(col, inkc, text, *tex, size, font=font, spacing=16)
    return m
def pin(p, bone, V, col, r=.16):
    """A little round thing on somebody's chest."""
    return tube([p.at(bone, V), p.at(bone, np.asarray(V) + [0, 0, .12])], r, col, "ring", 14)
def muzzle(points, col="gold"):
    """after-paint: a hand-drawn muzzle flash at each (3D point, size, seed) for this frame."""
    def f(im, cam):
        for P, s, sd in points:
            q = cam.proj(np.asarray(P, float)[None])[0]; R = cam.f / max(q[2], 1) * s; r = np.random.default_rng(sd); n = 11; a0 = r.uniform(0, 6); im = np.ascontiguousarray(im)
            yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; g = np.exp(-((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (R * 2.6) ** 2) * .55; g = cv2.resize(g, (W, H))[..., None]; im = im + (1 - im) * g * np.array(bgr("#ffc863"), np.float32) / 255
            for k, c in ((1.16, "#1a0f12"), (1., "#ff9a2e"), (.66, "#ffd45c"), (.34, "#fff6dc")):
                r2 = np.random.default_rng(sd); L = r2.uniform(.75, 1.25, n); P2 = np.array([q[:2] + R * (k * (L[i // 2] if i % 2 == 0 else .42)) * np.array([math.cos(a0 + i * math.pi / n), math.sin(a0 + i * math.pi / n)]) for i in range(2 * n - 1)]); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(P2 * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m[..., None] / 255.; im = im * (1 - m) + np.array(bgr(c), np.float32) / 255 * m
        return im.astype(np.float32)
    return f
