"""Crowds: a cow or a person is drawn once in ink from each side, then stood on the land as often as the picture needs."""
import os, functools, tempfile
from inkedkit import *
from inkedkit.film import *
from inkedkit.cow import CowPose, cow_walk
from inkedkit.cow import COATS
from sets import G_, V3, MOODS
_Cam0 = Cam
STORE = os.path.join(tempfile.gettempdir(), "nq_cards"); os.makedirs(STORE, exist_ok=True)

class Beast(Cow):
    """An Nguni cow: the kit's body with the horns of the herds of the south, a lyre that opens wide."""
    def __init__(s, p, coat=0, horn=.62, **k): super().__init__(p, coat, **k); s.horn = horn
    def prep(s, skirts):
        super().prep(skirts); s.ms = [m for m in s.ms if m.mat[0] != ID["hornc"]]
        for sg in (-1, 1):
            t = np.linspace(0, 1, 26); m = tube(np.array([s.tip(sg, u) for u in t]), .50 * (1 - t) ** .60 + .04, "hornc", "horn", 16); m.A = np.c_[np.interp(np.arange(len(m.V)) // 16, np.arange(26), t), np.zeros(len(m.V)), np.zeros(len(m.V))]; m.paint = lambda a: np.where(a[:, 0] > .80, ID["umb_d"], ID["tusk"]); m.edges = [ID["umb_d"]]; s.ms.append(m)
        return s
    def tip(s, sg=1, t=1.): L = s.horn; return s.p.at("head", (sg * (.55 + L * (5.0 * math.sin(t * 2.1) - .9 * t ** 3)), 12.70 + L * (.8 * t + 7.6 * t ** 1.8), 7.65 - 1.2 * t + .9 * t * t))
    def head(s): return np.array([s.tip(-1), s.tip(1), s.p.V[0], s.p.V[1]])

def _shoot(name, make, el):
    """Draw one thing by itself: its picture, where its feet are, and how many dots make one unit."""
    f = os.path.join(STORE, name + ".npz")
    if os.path.exists(f):
        try: q = np.load(f); return q["a"], q["o"], float(q["k"])
        except Exception: pass
    e = math.radians(el); d = 110.; c = np.array([0, G_ + 6.5, 0]); cam = _Cam0(c + d * np.array([0, math.sin(e), math.cos(e)]), c, 36); it = make(); it.prep({}); cv = it.draw(cam, 0., 1); l = cv.out(); x0, y0, x1, y1 = cv.sc.box; o = cam.proj(np.array([[0, G_, 0.]]))[0][:2] - [x0, y0]; k = cam.f / d; tmp = f"{f}.{os.getpid()}.npz"; np.savez(tmp, a=(np.clip(l, 0, 1) * 255).astype(np.uint8), o=o, k=k); os.replace(tmp, f); return _shoot(name, make, el)
@functools.lru_cache(None)
def cowcard(coat, yaw, pose, el=8):
    def make():
        if pose == "look": p = CowPose((0, 0, 0), yaw, neck=-4, head=2, tail=.3)
        elif pose == "graze": p = CowPose((0, 0, 0), yaw, neck=52, head=30, tail=-.5)
        else: q = cow_walk(int(pose) * (3.6 / .68) / 6, 0, 0, 0); r = rot(Y, yaw); sh = np.array([0, 0, int(pose) * (3.6 / .68) / 6]); p = cow_walk(int(pose) * (3.6 / .68) / 6, *(-(r @ sh))[[0, 2]], yaw)
        return Beast(p, coat, seed=coat)
    return _shoot(f"cow_{coat}_{yaw}_{pose}_{el}", make, el)
@functools.lru_cache(None)
def mancard(look, yaw, pose, el=8, down_=0):
    def make():
        a = Act(actor(look), 0, 0, yaw)
        if isinstance(pose, int): Lg = 14.8; ds = pose / 8 * Lg; r = rot(Y, yaw) @ np.array([0, 0, ds]); a = walk(actor(look), ds, -r[0], -r[2], yaw, step=7.4 * (actor(look).D["b"].head["root"][1] * 0 + 1), lean=3, clench=34, head=(down_, 0, 0))
        else:
            a.torso(0, 0, 0, (0, 0, 0), (3, 0, 0), (-4 + down_, 0, 0)); a.stand(.14, .1)
            if pose == "point": a.hand("R", (-.10, .02, .98), (1, -.4, -.2), (0, .05, 1), (0, 1, 0), 40); a.hand("L", (.25, -.84, .08), curl=26)
            elif pose == "up": a.hand("R", (.25, .95, .20), (1, -.2, -.2), (0, 1, .1), (0, 0, 1), 10, 8); a.hand("L", (.25, .95, .20), (1, -.2, -.2), (0, 1, .1), (0, 0, 1), 10, 8)
            elif pose == "chest": a.hand("L", (-.18, -.34, .42), (1, -.6, -.2), (-.8, .25, .3), (.2, -.2, 1), 14, 3); a.hand("R", (.25, -.84, .08), curl=26)
            else: a.hand("L", (.25, -.84, .08), curl=26).hand("R", (.25, -.84, .08), curl=26)
        a.done(); return Fig(look, a, dict(lid=.27))
    return _shoot(f"man_{look}_{yaw}_{pose}_{el}_{down_}", make, el)

_G = {}
def ghost(c, col="#fff3cf"):
    """Only the outline of a card, in light."""
    key = (id(c[0]), col)
    if key not in _G:
        a = c[0][..., 3]; pad = cv2.copyMakeBorder(a, 8, 8, 8, 8, cv2.BORDER_CONSTANT); e = cv2.dilate(pad, np.ones((5, 5), np.uint8)).astype(np.float32) - cv2.erode(pad, np.ones((5, 5), np.uint8)); e = np.clip(e / 255 + .8 * cv2.GaussianBlur(e / 255, (0, 0), 5), 0, 1); _G[key] = ((np.concatenate([np.array(bgr(col), np.float32)[None, None] / 255 * e[..., None], e[..., None]], -1) * 255).astype(np.uint8), c[1] + 8, c[2])
    return _G[key]
def cards(im, cam, L, haze="#dfe0c8", far=700., amt=.75, blur=None, light=(1., 1., 1.), shadow=.34, focus=None):
    """Stand cards on the land, far ones first. L: (card, point, size, mirrored, strength 0..1, extra)."""
    im = np.ascontiguousarray(im).astype(np.float32); hz = np.array(bgr(haze), np.float32) / 255; lt = np.array(light, np.float32)[::-1]
    if not L: return im
    P = cam.proj(np.array([q[1] for q in L], float))
    for i in np.argsort(-P[:, 2]):
        c, p, sz, fl, al = L[i][:5]; x, y, d = P[i]
        if d < 7 or al <= .01: continue
        a, o, k = c; s = cam.f / d * sz / k; h0, w0 = a.shape[:2]; w, h = int(round(w0 * s)), int(round(h0 * s))
        if w < 2 or h < 2 or w > 2600: continue
        ox, oy = (w0 - o[0] if fl else o[0]) * s, o[1] * s; X0, Y0 = int(round(x - ox)), int(round(y - oy)); u0, v0, u1, v1 = max(0, X0), max(0, Y0), min(W, X0 + w), min(H, Y0 + h)
        if u1 <= u0 or v1 <= v0: continue
        b = cv2.resize(a[:, ::-1] if fl else a, (w, h), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR).astype(np.float32) / 255
        if blur or focus: bl = blur(d) if blur else 26 * abs(1 / d - 1 / focus) * focus / 6; b = cv2.GaussianBlur(b, (0, 0), bl) if bl > .5 else b
        if shadow > 0 and h > 9: sw = int(max(2, w * .40)); cv2.ellipse(m := np.zeros((max(3, int(h * .26)), w + sw), np.float32), (w // 2, m.shape[0] // 2), (int(w * .42), max(1, int(m.shape[0] * .30))), 0, 0, 360, 1., -1, cv2.LINE_AA); sx, sy = X0 - 0, int(y - m.shape[0] / 2); s0, t0, s1, t1 = max(0, sx), max(0, sy), min(W, sx + m.shape[1]), min(H, sy + m.shape[0]); (s1 > s0 and t1 > t0) and im[t0:t1, s0:s1].__imul__(1 - shadow * al * m[t0 - sy:t1 - sy, s0 - sx:s1 - sx, None])
        b = b[v0 - Y0:v1 - Y0, u0 - X0:u1 - X0]; f = min(amt, d / far); A = b[..., 3:] * al; R = im[v0:v1, u0:u1]; R[:] = R * (1 - A) + (b[..., :3] * lt * (1 - f) + hz * f * b[..., 3:]) * al
    return im
YAWS = tuple(range(0, 360, 30))
def near_yaw(y): return int(round((y % 360) / 30) % 12) * 30
CO = (0, 1, 2, 3, 4, 5)
def herd(P, t=0., pose=None, el=8, face=None):
    """P: (x, y, z, yaw, seed) for each cow. pose: a function of the seed, or None for a mix of grazing and looking up."""
    return [(cowcard(CO[sd % 6], near_yaw(yw if face is None else face), (pose(sd) if pose else ("graze" if (sd * 7) % 5 < 2 else "look")), el), V3(x, y, z), 1., False, 1.) for x, y, z, yw, sd in P]
def scatter(n, box, seed=1, gap=9., h=None, yaw=lambda x, z, r: r.uniform(0, 360), keep=None, tries=30000):
    """Places for a crowd, never on top of each other. box: (x0, x1, z0, z1)."""
    r = np.random.default_rng(seed); o = []; cell = {}; k = 0
    while len(o) < n and k < tries:
        k += 1; x, z = r.uniform(*box[:2]), r.uniform(*box[2:])
        if keep and not keep(x, z): continue
        i, j = int(x // gap), int(z // gap)
        if any((x - a) ** 2 + (z - b) ** 2 < gap * gap for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in cell.get((i + u, j + v), ())): continue
        cell.setdefault((i, j), []).append((x, z)); o.append((x, G_ + (float(h(x, z)) if h else 0.), z, yaw(x, z, r), int(r.integers(0, 9999))))
    return o
