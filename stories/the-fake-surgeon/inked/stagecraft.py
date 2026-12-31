"""Shared staging: a camera that never stands still, faces, held tools, the snap-zoom."""
from props import *
import story as _S
def said(i, n): """Seconds into shot n at which word i is spoken."""; return _S.said(i) - start(n)
def V3(*a): return np.array(a, float)
CALM = dict(lid=.36, smile=.32, smirk=.15, brow=.02)
PANIC = dict(pop=(1., 1.), brow=.14, knit=-.9, smile=-.6, open=.75, teeth=.5, sweat=1., pupil=.55)
JOY = dict(smile=.8, teeth=.85, open=.25, wide=1.2, lid=.28, arch=(.3, .3))
def mix(A, B, u):
    """Halfway between two faces."""
    f = lambda e, k: np.asarray(e.get(k, 1. if k in ("wide", "pupil") else 0.), float); return {k: (lambda v: tuple(v) if v.ndim else float(v))(f(A, k) * (1 - u) + f(B, k) * u) for k in {**A, **B}}
def blink(ex, t, *at):
    """Shuts the eyes for a moment at each time given."""
    b = max([max(0., 1 - abs(t - q) / .075) for q in at] + [0.]); return dict(ex, lid=max(ex.get("lid", .1), 1.05 * b), pop=tuple((1 - b) * v for v in ex["pop"]) if "pop" in ex and b > .4 else ex.get("pop", (0., 0.)))
def cam_(pos, look, fov, t, roll=0., hand=.42, sway=1., name="INVESTIGATION"):
    """Held by a person, aboard a ship: small shakes, and a slow lean with the sea."""
    l, r = shake(name, t); return Cam(np.asarray(pos, float) + l * hand + [.22 * sway * math.sin(t * 1.55), .12 * sway * math.sin(t * 1.25 + .7), 0], np.asarray(look, float) + l * hand * .4, fov, roll=roll + 1.5 * sway * math.sin(t * 1.55 + .3))
def path(t, *ks):
    """A smooth way through keyframes (time, value...): the camera never stops between them."""
    T = np.array([k[0] for k in ks], float); P = np.array([k[1:] for k in ks], float); t = float(np.clip(t, T[0], T[-1])); i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); m = lambda j: (P[min(j + 1, len(T) - 1)] - P[max(j - 1, 0)]) / (T[min(j + 1, len(T) - 1)] - T[max(j - 1, 0)]); h = T[i + 1] - T[i]; u = (t - T[i]) / h
    return (2 * u ** 3 - 3 * u ** 2 + 1) * P[i] + (u ** 3 - 2 * u ** 2 + u) * h * m(i) + (-2 * u ** 3 + 3 * u ** 2) * P[i + 1] + (u ** 3 - u ** 2) * h * m(i + 1)
def scene(cam, place, items, t, focus=24., blur=1., out=None, dark=0., post=None, bg=None, **k):
    """A shot in a place. Lamps among the items glow by themselves."""
    lamps = [i for i in items if isinstance(i, Obj) and i.shade == 0.]
    def after(im, cam):
        for l in lamps: im = halo(im, cam, l.at)
        return post(im, cam) if post else im
    return dict(cam=cam, bg=bg or (lambda c: place.render(c, t=t, focus=focus, blur=blur, out=out, dark=dark)), items=items, post=after, **k)
def rest_arms(a, t=0., seed=0., S="LR"):
    for q in S: a.hand(q, (.26, -.90, .06 + .03 * math.sin(t * 2 + seed)), (.9, -.2, -1), (.05, -1, .15), (1, .1, .2), (14, 20, 26, 32), 3, (18, 8))
    return a
def held(a, S, P, axis, back=(0, 0, 1), curl=(60, 66, 70, 74), thumb=(38, 26), pole=(1, -.5, -.3)):
    """A fist closed round something at P, thumb towards `axis`, back of the hand towards `back` (all in the world)."""
    ax = nrm(np.asarray(axis, float)); bk = a.F.T @ np.asarray(back, float) * [1 if S == "L" else -1, 1, 1]; n = np.asarray(back, float); n = nrm(n - ax * np.dot(n, ax)); d = np.cross(n, ax) * (1 if S == "L" else -1); a.grip(S, np.asarray(P, float) + d * .62 + n * .12, ax, bk, pole, flip=1 if S == "L" else -1, world=True, curl=curl, thumb=thumb); return a
def supine(name, x, y, z, yaw, t, chest=0., head=(0, 0, 0), knees=(0., 0.)):
    """Flat on his back at height y, his head away from where he faces."""
    a = Act(actor(name), x, z, yaw, lift=y - G); a.torso(0, a.hipy - G - 1.35, 0, (-88, 0, 0), (-84 + chest, 0, 0), (-66 + head[0], head[1], head[2]))
    for S, s, k in (("L", 1, knees[0]), ("R", -1, knees[1])): a.foot(S, w=a.p.root + a.F @ V3(1.5 * s, -.5 + .2 * k, (a.Lt + a.Ls) * (1 - .36 * k) - .4), pitch=0, pole=(.25, 1, .1))
    return a
class Zoom:
    """The snap-zoom on a shock: jumps in about four frames, overshoots, shakes, settles, then keeps creeping. u: seconds since the hit."""
    def __init__(s, u):
        k = float(np.clip(u / .11, 0, 1)); s.k = k * k * (3 - 2 * k); s.pop = float(np.clip(u / .08, 0, 1)); on = u > 0; s.over = math.exp(-u * 7) * math.sin(u * 26) * .16 if on else 0.; s.sh = math.exp(-u * 4.5) if on else 0.; s.u = max(u, 0.)
    def dist(s, far, near, creep=.9): return (far * (1 - s.k) + (near - creep * max(s.u - .11, 0)) * s.k) * (1 - s.over)
    def jolt(s, t): return V3(.42 * s.sh * math.sin(t * 71), .42 * s.sh * math.cos(t * 63), 0)
def burst_bg(im, t, k, cy=.46, a="#dc2928", b="#fdb833"):
    """Spinning comic rays over the background. k: 0 none, 1 all."""
    if k <= 0: return im
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); an = np.arctan2(yy - H * cy, xx - W / 2) + t * .55; w = np.sin(an * 17) * .5 + np.sin(an * 31 + 2. * math.floor(t * 12)) * .3; m = (1 / (1 + np.exp(-w * 14)))[..., None]; r = rgb(a) / 255 * (1 - m) + rgb(b) / 255 * m; r = r * (1.12 - .30 * np.clip(np.hypot(yy - H * cy, xx - W / 2) / 1100, 0, 1))[..., None]; return (im * (1 - k) + r * k).astype(np.float32)
def smear(im, dx, dy=0):
    """Motion blur along the camera's rush."""
    n = int(max(abs(dx), abs(dy)))
    if n < 4: return im
    n = n | 1; K = np.zeros((n, n), np.float32); cv2.line(K, (int(n / 2 - dx / 2), int(n / 2 - dy / 2)), (int(n / 2 + dx / 2), int(n / 2 + dy / 2)), 1., 1); return cv2.filter2D(im.astype(np.float32), -1, K / K.sum())

# ---------------------------------------------------------------- moving the camera, posing people
def orb(t, T, a, b, da, db, ya=0., yb=0., ha=.4, hb=.4, fov=38., ra=0., rb=0., hand=.42, sway=1.):
    """Travels round a subject for the whole shot: looks from point a to point b, distance da to db, yaw and roll in degrees, height above the subject. Never stops."""
    u = np.clip(t / T, 0, 1); e = .45 * u + .55 * ease(u); L = lambda p, q: p + (q - p) * e; f = lerp(a, b, e); y = math.radians(L(ya, yb)); d = L(da, db); return cam_(f + V3(math.sin(y) * d, L(ha, hb), math.cos(y) * d), f, fov, t, L(ra, rb), hand, sway)
SHOCK = dict(pop=(1., 1.), brow=.16, knit=-.5, open=.8, round=.5, sweat=1., pupil=.5)
SMUG = dict(lid=.44, smirk=.55, smile=.40, arch=(0, .6))
GRIN = dict(smile=.75, teeth=.9, open=.08, wide=1.2, lid=.12, knit=-.25)
WORRY = dict(knit=-.85, brow=.07, smile=-.45, lid=.12, sweat=1.)
SOLEMN = dict(knit=.30, lid=.30, smile=-.12, brow=.0)
def pose(name, x, z, yaw, t, seed=0., lean=(4, 0, 0), head=(0, 0, 0), sway=1., drop=0., lift=0.):
    """Standing, alive: weight moving from foot to foot, breath in the chest."""
    a = Act(actor(name), x, z, yaw, lift=lift); w = t * 2.6 + seed; a.torso(.16 * sway * math.sin(w), drop + .08 * abs(math.sin(w)), 0, (0, 2 * sway * math.sin(w * .8), 0), (lean[0] + 1.3 * math.sin(w * 1.7), lean[1] + 2 * sway * math.sin(w * .7), lean[2] + 1.2 * sway * math.sin(w)), (head[0] - 1.3 * math.sin(w * 1.7 - .5), head[1] + 2.5 * sway * math.sin(w * .6 + 1), head[2] + 2 * sway * math.sin(w * .9))); a.stand(); return a
def palm(a, S, to, tilt=0., spread=12, curl=(6, 9, 13, 18)): """Open hand, palm to us, fingers up."""; return a.hand(S, to, (1, -.8, -.3), (-.12 + tilt, 1, .08), (.2, .1, -1), curl, spread, (6, 2))
def thumb_up(a, S, to, pole=(1, -.6, -.4)): return a.hand(S, to, pole, (-.55, 0, .85), (.85, .05, .55), (78, 84, 86, 88), 0, (-34, -12))
def salute(a, S="R", u=1.):
    """Hand to the brow, u from hanging to there."""
    p = lerp((.26, -.88, .10), (.12, .52, .34), u); return a.hand(S, tuple(p), (1, -.2 - .3 * (1 - u), -.1), tuple(lerp((.05, -1, .15), (-.80, .52, .25), u)), tuple(lerp((1, .1, .2), (.42, .55, .62), u)), (4, 5, 6, 8), 1, (4, 0))
def chin_hand(a, S="R"): return a.hand(S, (-.16, .06, .60), (.8, -1, -.2), (-.35, .85, -.2), (.2, .1, 1), (52, 58, 62, 66), 3, (14, 8))
def hip(a, S): return a.hand(S, (.42, -.74, .02), (1.2, .1, -.8), (-.8, -.45, .5), (.3, .3, .8), (30, 36, 40, 46), 4, (12, 6))
def sit(name, x, z, yaw, t, h=4.8, lean=-6, head=(0, 0, 0), seed=0., feet=True):
    """Sitting on something h high, knees forward."""
    a = Act(actor(name), x, z, yaw); a.torso(.08 * math.sin(t * 2.3 + seed), a.hipy - (G + h + 1.25), 0, (lean, 0, 0), (lean + 6 + 1.3 * math.sin(t * 4 + seed), 2 * math.sin(t * 1.9 + seed), 0), (head[0], head[1], head[2] + 2 * math.sin(t * 2.1 + seed)))
    if feet: a.foot("L", .5, a.Lt * .98, 10, pole=(.25, 1, 1)).foot("R", .5, a.Lt * .98, 10, pole=(.25, 1, 1))
    return a
def hang(a, S, k, t=0.):
    """A lower leg hanging from the edge of a seat; k swings it up, 0 to 1."""
    s = 1 if S == "L" else -1; hip_ = a.p.root + a.F @ V3(s * 1.0, -.2, .3); kn = hip_ + a.F @ V3(s * .25, 0, a.Lt); an = kn + a.F @ V3(0, -math.cos(k * 1.35) * a.Ls, math.sin(k * 1.35) * a.Ls); return a.foot(S, w=an, pitch=-50 * k, pole=(.1, 1, .6))
def pale(u):
    """The blood leaves his face: only skin colours fade."""
    def f(c): c = np.asarray(c, np.float32); m = np.clip((c[..., 2:3] - c[..., 0:1] - 45) / 30, 0, 1) * np.clip((c[..., 2:3] - 120) / 50, 0, 1); return c + (np.array((226, 236, 232), np.float32) - c) * m * u * .85
    return f
def wall_shadow(im, cam, ms, flat, a=.55, blur=5):
    """The shadow of meshes on a wall. flat(V) puts each point on the wall."""
    from inkedkit.ink3d import Scene
    sc = Scene(cam, 1)
    for m in ms: sc.add(Mesh(flat(m.V), m.T, m.mat, "s"))
    k = cv2.GaussianBlur((sc.ib >= 0).astype(np.float32), (0, 0), blur)[..., None] * a; return im * (1 - k) + im * np.array((.52, .36, .34), np.float32) * k
def bits(t, at, n=20, col="gold_b", v=9., seed=0, up=6., grav=26., size=.22, spread=1.):
    """Small things that fly off from a point."""
    r = np.random.default_rng(seed); o = []
    if t <= 0: return o
    for i in range(n): d = r.normal(0, 1, 3) * [spread, .6, .7] + [0, 0, .9]; p = np.asarray(at, float) + nrm(d) * v * r.uniform(.5, 1.1) * t + V3(0, up * t * r.uniform(.6, 1.2) - grav * t * t / 2, 0); o.append(lathe([(0, -.4), (1, -.3), (1, .3), (0, .4)], col, (0, 0, 0), "ring", 12)); m = o[-1]; m.V = m.V * size @ euler(t * 700 * r.uniform(.4, 1), i * 40, t * 500).T + p
    return o
