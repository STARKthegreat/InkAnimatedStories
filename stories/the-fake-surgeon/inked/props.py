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
