"""Seeing through his eyes: his own arms in the picture, and the black rims of his round glasses round it."""
from stagecraft import *
from story import said as word, spoken

class Mine(Who):
    """His own body as he sees it: only the arms (and the chest, if asked) are drawn, always nearest to us."""
    def __init__(s, a, cam, t, extra=(), chest=False, look="demara", **k):
        super().__init__(look, a, {}, t, hatted=False, specs=False, shod=False, extra=extra, **k); s.eye, s.chest, s.n = cam, chest, len(extra); s.z = k.get("z", 1.); s.sdir = nrm(-cam.R[2] + V3(0, .5, 0) - .5 * cam.R[0])
    def prep(s, skirts):
        super().prep(skirts); p = s.p; keep = s.ms[len(s.ms) - s.n:] if s.n else []; away = s.eye.pos - s.eye.R[2] * 3 + s.eye.R[0] * .02
        seg = []
        for S in "LR": u, e, w = (p.P[b + "." + S] for b in ("upperarm01", "lowerarm01", "wrist")); f = nrm(w - e); seg += [(lerp(u, e, .45), e), (e, w), (w, w + f * 1.2)]; hand = [p.P[b] for b in p.P if b.startswith("finger") and b.endswith("." + S)]; seg += [(w, q) for q in hand]
        for m in s.ms:
            if any(m is k for k in keep): continue
            d = np.full(len(m.V), 1e9)
            for A, B in seg: u = np.clip(((m.V - A) @ (B - A)) / max(1e-6, (B - A) @ (B - A)), 0, 1)[:, None]; d = np.minimum(d, np.linalg.norm(m.V - (A + u * (B - A)), axis=1))
            hide = d > 1.25
            if m is s.ms[0]: hide |= m.A[:, 5] + m.A[:, 6] < .5
            if s.chest: hide &= m.V[:, 1] > p.P["head"][1] - 1.6
            m.V = np.where(hide[:, None], away, m.V)
            if m is s.ms[0]: s.V = m.V
        s.sm = []; return s

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
def rims(im, t, blink_=0., amp=1.):
    """The round black rims at the corners of what he sees. They ride on his breath. blink_: how far his lids are shut."""
    ox, oy = 9 * math.sin(t * 2.6) * amp, 12 * math.sin(t * 5.2) * amp; x, y = _xx - W / 2 - ox, _yy - H / 2 - oy; e = np.minimum(np.hypot(x - 360, y), np.hypot(x + 360, y)) - 800
    out = np.clip(e / 34, 0, 1)[..., None]; im = im * (1 - out) + (cv2.GaussianBlur(im, (0, 0), 9) * .62) * out                 # past the lens: soft and dim
    rim = np.clip(e + 1, 0, 1) * np.clip(39 - e, 0, 1); im = im * (1 - rim[..., None]) + np.array((.105, .07, .085), np.float32) * rim[..., None]
    shine = np.exp(-((e - 12) / 4.) ** 2) * np.clip((-x - y * .4) / 500, 0, 1) * (y < 0); im = im + (shine * .55)[..., None]
    if blink_ > 0: lid = np.clip((blink_ * H * .56 - np.minimum(_yy + 60 * np.cos((_xx - W / 2) / W * 3), H - _yy + 40 * np.cos((_xx - W / 2) / W * 3))) / 6, 0, 1)[..., None]; im = im * (1 - lid) + np.array((.10, .09, .16), np.float32) * lid
    return im.astype(np.float32)
def seen(t, more=None, blink_=0., amp=1.): return lambda im, cam: rims(more(im, cam) if more else im, t, blink_, amp)

def body(cam, t, down=1.5, back=1.3, lean=20, look="demara"):
    """His body, standing so that his eyes are where the camera is."""
    f = cam.R[2] * [1, 0, 1]; f = nrm(f) if np.linalg.norm(f) > .15 else nrm(cam.R[1] * [1, 0, 1]); yaw = math.degrees(math.atan2(f[0], f[2])); mk = lambda x, z, l: Act(actor(look), x, z, yaw, lift=l); a = mk(0, 0, 0); tw = dict(hips=(0, 0, 0), chest=(lean + 1.5 * math.sin(t * 2.6), 0, 0), head=(20, 0, 0)); a.torso(0, 0, 0, **tw); a.stand(); a.done(); d = cam.pos - f * back - V3(0, down, 0) - a.p.P["head"]
    a = mk(d[0], d[2], d[1]); a.torso(0, 0, 0, **tw); a.stand(); return a
class View:
    """Places and directions as he sees them: right, up, away."""
    def __init__(s, cam): s.cam = cam
    def at(s, x, y, z): return s.cam.pos + s.cam.R.T @ V3(x, y, z)
    def to(s, x, y, z): return s.cam.R.T @ V3(x, y, z)
    def hand(s, a, S, p, f, n, pole=(1, -.8, -.3), **k):
        """His hand at p; its fingers point along f and the BACK of the hand faces n, all as he sees them."""
        m = V3(1 if S == "L" else -1, 1, 1); return a.hand(S, (0, 0, 0), pole, tuple(a.F.T @ s.to(*f) * m), tuple(a.F.T @ s.to(*n) * m), w=s.at(*p), **k)
