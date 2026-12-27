"""Where it happens: painted places, and the things in them."""
from inkedkit import *

SEA = dict(sky=[(-.02, "#7fb0b0"), (.04, "#5f97a6"), (.14, "#3c6f8f"), (.38, "#264a74"), (1.0, "#152a50")], ridge="#335a7c", ridge2="#41708c", far="#8fa6a0", mid="#6f8590", near="#33465f", shade="#12233f", bush="#14304a", bushl="#4c7a86", tree="#17324c", sun="#fff1c4")
_made = {}
def once(name, make):
    """Painting a place takes a few seconds, so keep it."""
    if name not in _made: _made[name] = make()
    return _made[name]
def shore(moon=True): return once(("shore", moon), lambda: Plain(SEA, seed=31, moon=(-.16, .30) if moon else None, stars=True, trees=0, bushes=150, water=lambda x, z: np.maximum(-z - 13 + 3 * np.sin(x * .09), .8 * x - 7 + .1 * z) * .6, keep=lambda x, z: z > 4 and abs(x) > 13, ridge=.5))
def beach(): return once("beach", lambda: Plain(SEA, seed=33, stars=True, trees=7, bushes=420, keep=lambda x, z: z < -26))

def net(tip, d, wide, long, turn=0., spokes=12, rings=5, col="cream"):
    """A cast net: a tip, and a skirt of cord that opens `wide` and trails `long` along direction d."""
    d = nrm(d); u = nrm(np.cross(d, Y if abs(d[1]) < .9 else X)); v = np.cross(d, u); r = np.random.default_rng(4); sag = r.uniform(.88, 1.1, spokes)
    def at(f, a): i = int(round(a / (2 * np.pi) * spokes)) % spokes; w = wide * math.sin(f * math.pi / 2) ** .8 * sag[i]; return np.asarray(tip) + d * long * f * sag[i] + (u * math.cos(a + turn) + v * math.sin(a + turn)) * w
    A = np.linspace(0, 2 * np.pi, spokes, endpoint=False); o = [tube([at(f, a) for f in np.linspace(.02, 1, 7)], .055, col, "spear", 5) for a in A]
    for f in np.linspace(.28, 1, rings): o.append(tube(catmull([at(f, a) for a in A], 4, closed=True).tolist() + [at(f, 0)], .05 if f < 1 else .11, col, "spear", 5, cap=False))
    return o
def bagged(c, r, spokes=11, rings=5, col="cream", sway=0.):
    """The same net with something round in it: it lies over the ball, then hangs."""
    c = np.asarray(c, float); g = np.random.default_rng(6); drop = g.uniform(.8, 1.25, spokes)
    def at(f, i):
        i %= spokes; a = 2 * np.pi * (i + .25) / spokes; q = min(f / .62, 1) * 1.75; h = max(0, f - .62) / .38; w = r * 1.05 * math.sin(q) * (1 - .10 * h) + .25 * h * math.sin(3 * a)
        return c + [w * math.sin(a) + sway * h * h, r * 1.05 * math.cos(q) - 2.1 * h * drop[i], w * math.cos(a)]
    o = [tube([at(f, i) for f in np.linspace(.02, 1, 14)], .042, col, "spear", 5) for i in range(spokes)]
    for f in np.linspace(.16, 1, rings): o.append(tube(catmull([at(f, i) for i in range(spokes)], 5, closed=True).tolist() + [at(f, 0)], .04 if f < 1 else .09, col, "spear", 5, cap=False))
    return o
def boat(at, yaw=0., s=1.):
    """A small canoe pulled up on the sand."""
    t = np.linspace(-1, 1, 25); n = 11; V = []
    for q in t:
        w = 1.75 * (1 - abs(q) ** 2.4) + .05; dep = 2.3 * (1 - .35 * abs(q) ** 3); lift = 1.9 * abs(q) ** 3
        for a in np.linspace(-math.pi / 2, math.pi / 2, n): V.append((w * math.sin(a), lift + 2.5 - dep * math.cos(a) ** .8, 10.5 * q))
    V = np.array(V) * s; m = Mesh(V @ rot(Y, yaw).T + np.asarray(at, float) + [0, GROUND, 0], tris([[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(24) for j in range(n - 1)]), np.zeros(480, int) + ID["wood"], "prop"); m.A = V / s
    m.paint = lambda a: np.where(a[:, 1] > 1.75 + 1.9 * np.abs(a[:, 2] / 10.5) ** 3, ID["teal"], np.where(a[:, 1] > 1.55 + 1.9 * np.abs(a[:, 2] / 10.5) ** 3, ID["cream"], ID["wood"])); m.edges = [ID["cream"]]; return m
def ball(c, r):
    m = lathe([(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, math.pi, 20)], "gold", c, n=36); m.A = (m.V - c) / r
    m.paint = lambda a: np.where((np.hypot(a[:, 0] + .35, a[:, 1] - .30) < .24) | (np.hypot(a[:, 0] - .38, a[:, 1] + .10) < .17) | (np.hypot(a[:, 0] + .10, a[:, 1] + .48) < .13), ID["cream_d"], ID["white"]); m.edges = [ID["cream_d"]]; return m
def halo(im, cam, c, r, amt, col="#ffe9b0"):
    """Light spilling from a thing: painted over the finished picture."""
    q = cam.proj(np.asarray(c, float)[None])[0]; yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; g = np.exp(-((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (cam.f / q[2] * r) ** 2) * amt; g = cv2.resize(g, (W, H))[..., None]; return im + (1 - im) * g * np.array(bgr(col), np.float32) / 255
