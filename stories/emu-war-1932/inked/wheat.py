"""A field of ripe wheat: inked rows that stand in depth between the people, sway in the wind and can be trampled."""
import math, functools, os, tempfile
import numpy as np, cv2
from inkedkit import *
from inkedkit.ink3d import pen

PPU, TILE, TOP = 80, 2560, 12.5                                 # pixels per unit; tile width; units of height in the picture
@functools.lru_cache(None)
def _strip(seed, stubble=False):
    """One tileable row, premultiplied BGRA, and smaller copies for the distance."""
    path = os.path.join(tempfile.gettempdir(), f"emu_wheat_v2_{seed}_{int(stubble)}.npz")          # drawn once per machine
    if os.path.exists(path):
        try: q = np.load(path); return [q[k] for k in q.files]
        except Exception: pass
    r = np.random.default_rng(seed + 50); h = int(TOP * PPU); im = np.zeros((h, TILE + 800, 3), np.uint8); a = np.zeros((h, TILE + 800), np.uint8); S = [bgr(c) for c in ("#d9a43a", "#c98f2c", "#e6b94f", "#b97d26")]; E = [bgr(c) for c in ("#eec25a", "#e0ab3e", "#f6d57c")]; ink = (14, 26, 52)
    xs = np.sort(r.uniform(0, TILE, 190 if not stubble else 120)); r.shuffle(xs)
    for x in xs:
        H_ = r.uniform(7.2, 9.6) * PPU * (1 if not stubble else r.uniform(.12, .30)); lean = r.uniform(-.7, .7) * PPU; col = S[int(r.integers(4))]; ec = E[int(r.integers(3))]; sd = int(r.integers(9999))
        for ox in (0, TILE):
            X = x + ox + 200
            if X > TILE + 760: continue
            P = np.array([[X + lean * u * u, h - H_ * u] for u in np.linspace(0, 1, 9)])
            for c, w in ((ink, 15), (col, 9.5)): pen(im, P, w, sd, c, 4, .8, 1, .15); pen(a, P, w, sd, 255, 4, .8, 1, .15)
            if stubble: continue
            if sd % 3 == 0:                                      # a leaf
                q = P[3 + sd % 3]; s = 1 if sd % 2 else -1; L = np.array([q, q + [s * 30, -34], q + [s * 74, -30], q + [s * 104, 14]])
                for c, w in ((ink, 17), (col, 11)): pen(im, L, w, sd, c, 60, .5, 1, .1); pen(a, L, w, sd, 255, 60, .5, 1, .1)
            t = P[-1]; d = nrm(P[-1] - P[-2]); d = nrm(d + [np.sign(lean) * .25, .10]); n = np.array([-d[1], d[0]]); ln = r.uniform(86, 122)
            for k in range(7):                                    # beard, then plump grains in pairs
                b = t + d * ln * (.35 + .11 * k); s = 1 if k % 2 else -1; A = np.array([b, b + d * 46 + n * s * 15, b + d * 92 + n * s * 22]); pen(im, A, 3.6, sd + k, bgr('#c08a34'), 50, .4, 1, .1); pen(a, A, 3.6, sd + k, 200, 50, .4, 1, .1)
            for k in range(6):
                for s in (-1, 1): c0 = t + d * ln * (k + .3) / 6.2 + n * s * 9.5; ax = (15.5, 9.5); an = math.degrees(math.atan2(d[1], d[0])) + s * -20; [cv2.ellipse(q, ((float(c0[0]), float(c0[1])), (2 * (ax[0] + g), 2 * (ax[1] + g)), an), c, -1, cv2.LINE_AA) for q, c, g in ((im, ink, 2.6), (a, 255, 2.6), (im, ec, -.4))]
            c0 = t + d * ln * 1.03; [cv2.ellipse(q, ((float(c0[0]), float(c0[1])), (2 * (15 + g), 2 * (9 + g)), math.degrees(math.atan2(d[1], d[0]))), c, -1, cv2.LINE_AA) for q, c, g in ((im, ink, 2.6), (a, 255, 2.6), (im, ec, -.4))]
    im, a = im[:, 200:200 + TILE], a[:, 200:200 + TILE]; f = np.linspace(0, 1, h)[:, None, None]; im = im * (1 - .42 * f ** 1.6) + np.array(bgr("#6b3a2a")) * .42 * f ** 1.6 * (a[..., None] > 0); o = np.dstack([im * (a[..., None] / 255.), a]).clip(0, 255).astype(np.uint8); L = [o]
    for i in range(4):                                            # farther off, the ink thins and the gold takes over
        n = cv2.resize(L[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA).astype(np.float32); al = n[..., 3:] / 255; f = np.linspace(0, 1, len(n))[:, None, None]; g = np.array(bgr("#f0c050"), np.float32) * (1 - f) + np.array(bgr("#b5732a"), np.float32) * f; n[..., :3] = n[..., :3] * .72 + g * al * .28; L.append(n.clip(0, 255).astype(np.uint8))
    t_ = path[:-4] + f".{os.getpid()}.npz"; np.savez(t_, *L); os.replace(t_, path); return L

class _Layer:                                                    # what the kit's put() needs
    def __init__(s, im, box): s.im = im; s.sc = type("S", (), dict(box=box))
    def out(s): return s.im
class Row:
    """One row of wheat at depth z. tall(x) -> 0..1 flattens it (x in world units). haze: how far it fades into the distance colour."""
    shadow = False; group = None; blur = 0
    def __init__(s, z, t=0., seed=0, tall=None, wind=1., haze=0., hcol="#f0c878", dark=0., k=1., stubble=False, soft=0., grade=None): s.zz, s.t, s.seed, s.tall, s.wind, s.haze, s.hcol, s.dark, s.k, s.stubble, s.blur, s.grade, s.z, s.ms = z, t, seed, tall, wind, haze, hcol, dark, k, stubble, soft, grade, None, []
    def prep(s, skirts): return s
    def pos(s): return np.array([0., 0, s.zz])
    def head(s): return np.zeros((1, 3))
    def draw(s, cam, boil, k, sc=None, others=()):
        s.z = None; cz = s.zz - cam.pos[2]; xs = np.array([[0., 0], [W, 0], [0, H], [W, H]]); hi = TOP * s.k
        # rows of the picture that this plane can cover
        q = cam.proj(np.array([[cam.pos[0] + cz * m, GROUND + y, s.zz] for m in (-.9, 0, .9) for y in (0, hi)])); d = (s.zz - cam.pos[2]) * cam.R[2][2]
        if d < 1.2: return None
        y0, y1 = int(max(0, q[:, 1].min() - 30)), int(min(H, q[:, 1].max() + 30))
        if y1 - y0 < 3: return None
        ds = 2 if s.blur > 1.5 else 1; yy, xx = np.mgrid[y0:y1:ds, 0:W:ds].astype(np.float32); dx, dy = (xx - W / 2 - cam.shift[0]) / cam.f, -(yy - H / 2 - cam.shift[1]) / cam.f; R = cam.R.astype(np.float32); D = dx[..., None] * R[0] + dy[..., None] * R[1] + R[2]; T = cz / np.where(np.abs(D[..., 2]) < 1e-5, 1e-5, D[..., 2])
        X_ = cam.pos[0] + D[..., 0] * T; h = cam.pos[1] + D[..., 1] * T - GROUND; h = np.where(T > 0, h, -5) / s.k; g = np.clip(h / 9.5, 0, 1.3)
        t = s.t; h0 = h; flat = None; w = s.wind * g * g * (.42 * np.sin(X_ * .16 - t * 2.3 + s.zz * .21) + .20 * np.sin(X_ * .43 - t * 3.7 + s.zz * .5 + 1.3) + .25)
        if s.tall is not None: m = np.clip(s.tall((X_ - w), t), .02, 1).astype(np.float32); flat = np.clip((.40 - m) / .06, 0, 1); h = h / m; w = w + (1 - m) * g * 2.2
        L = _strip(s.seed % 3, s.stubble); ppu = cam.f / max(d, .1) * s.k / ds; lv = int(np.clip(math.floor(math.log2(PPU / max(ppu, 1)) + .3), 0, 4)); I = L[lv]; q_ = 2. ** -lv
        u = ((((X_ - w) / s.k * PPU + s.seed * 911.) % TILE) * q_).astype(np.float32); v = ((TOP - h) * PPU * q_).astype(np.float32); v = np.where((h < 0) | (h > TOP), -9, v).astype(np.float32); o = cv2.remap(I, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255
        if flat is not None and flat.any():                       # beaten right down: broken stubble instead of squashed ears
            J = _strip(0, True)[lv]; v2 = np.where((h0 < 0) | (h0 > TOP), -9, (TOP - h0) * PPU * q_).astype(np.float32); u2 = ((((X_) / s.k * PPU + s.seed * 911.) % TILE) * q_).astype(np.float32); o = o * (1 - flat[..., None]) + cv2.remap(J, u2, v2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255 * flat[..., None]
        if s.haze or s.dark or s.grade: c = o[..., :3]; al = o[..., 3:]; c = c * (1 - s.haze) + np.array(bgr(s.hcol), np.float32) / 255 * al * s.haze; c = c * (1 - s.dark); c = c * np.array((s.grade or (1, 1, 1))[::-1], np.float32); o[..., :3] = c
        if ds > 1: o = cv2.resize(o, (W, y1 - y0), interpolation=cv2.INTER_LINEAR)
        return _Layer(np.ascontiguousarray(o), (0, y0, W, y1))

def field(t, near=20., far=-190., cam=None, tall=None, wind=1., hcol="#f3cd80", step=3.2, seed=0, focus=None, soft=1.6, grade=None, skip=None, first=0., dark=0., stubble=False, k=1.):
    """Rows from near the lens to far away, thinning out with distance. tall(x, z, t) -> 0..1. skip(z): leave this row out."""
    o = []; z = near; i = seed
    while z > far:
        d = abs((cam.pos[2] if cam is not None else 40) - z); f = lambda x, t, z=z: tall(x, z, t)
        if d > 1.5 and not (skip and skip(z)):
            b = 0. if focus is None else min(7., soft * abs(1 / max(d, 2.5) - 1 / focus) * focus * 2.6); o.append(Row(z, t, i, None if tall is None else f, wind, haze=float(np.clip((d - 35) / 190, 0, .75)), hcol=hcol, soft=b if b > .8 else 0., grade=grade, dark=dark, k=k, stubble=stubble))
        z -= step * max(1., (d / 34.) ** 1.35); i += 1
    return o
