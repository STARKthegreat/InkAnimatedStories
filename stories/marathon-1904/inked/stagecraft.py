"""Shared staging: cameras, faces, walking and falling helpers, dust."""
from beast import *
from props import *
from garb import _eye3
import story as _S

def said(i, n): """Seconds into shot n at which word i is spoken."""; return _S.said(i) - start(n)
def V3(*a): return np.array(a, float)
def cam_(pos, look, fov, t, roll=0., hand=.32, name="INVESTIGATION"):
    """A camera held by a person."""
    l, _ = shake(name, t); return Cam(np.asarray(pos, float) + l * hand, np.asarray(look, float) + l * hand * .4, fov, roll=roll)
def swing(f0, n0, f1, n1, s):
    """A hand turning from one way of holding itself to another, always the short way round."""
    from inkedkit.mh import frame, slerp
    A, B = (frame(nrm(np.asarray(f, float)), nrm(np.asarray(n, float))) for f, n in ((f0, n0), (f1, n1))); R = A @ slerp(A.T @ B, float(s)) @ A.T; return tuple(R @ nrm(np.asarray(v, float)) for v in (f0, n0))
SUN = (-.45, .80, .45)
def scene(cam, place, items, t, focus=26., blur=1., mood="calm", energy=1., light=SUN, **k): return dict(cam=cam, bg=lambda c: place.render(c, focus=focus, blur=blur, t=t, mood=mood, energy=energy), items=items, light=light, **k)
KNOW = dict(lid=.42, smirk=.55, smile=.35, arch=(0, .7))
RAGE = dict(knit=1., brow=-.03, teeth=.95, wide=1.2, smile=-.65, crease=.6, sneer=.4)
WOE = dict(knit=-.9, brow=.05, smile=-.7, lid=.34, crease=.3)
FEAR = dict(pop=(.9, .75), brow=.10, knit=-.8, smile=-.5, open=.35, sweat=1.)
PAIN = dict(knit=.9, brow=-.02, squint=(.35, .35), teeth=.9, wide=1.15, smile=-.7, crease=.7, sweat=1.)
JOY = dict(smile=.8, teeth=.85, open=.25, wide=1.2, lid=.28, arch=(.3, .3))
SPENT = dict(lid=.62, knit=-.7, brow=.03, smile=-.45, open=.18, low=.6, crease=.5, sweat=1.)
PUFF = dict(knit=.5, brow=.0, smile=-.35, open=.10, sweat=1., lid=.25)
COUGH = lambda t: dict(knit=.9, brow=-.02, lid=.82, smile=-.55, crease=.6, open=.55 * abs(math.sin(t * 9)) ** .6, puff=.5 * (1 - abs(math.sin(t * 9))), sweat=1.)
def breathe(t, seed=0., deep=1.): w = 2 * math.pi * (t * .8 + seed); return .10 * deep * math.sin(w), 1.6 * deep * math.sin(w)
def rest_arms(a, t=0., seed=0., S="LR"):
    for q in S: a.hand(q, (.26, -.90, .06 + .03 * math.sin(t * 2 + seed)), (.9, -.2, -1), (.05, -1, .15), (1, .1, .2), (14, 20, 26, 32), 3, (18, 8))
    return a
def face_on(a, ex, name, t, place, d=17., fov=30., push=2., off=(0, 0), side=0., up=.4, T=2., **k):
    """A close-up that slowly pushes in on somebody's face."""
    h = a.p.P["head"] if a.p.P else None; u = ease(t, 0, T); c = h + V3(side, up, d - push * u); return cam_(c, h + V3(off[0], off[1] + .35, 0), fov, t)
def veins(p, amt=1., col="#c8202c"):
    """Red threads running in from the corners of the eyes."""
    hs = prep(p.b.kind)["hs"]; F = PEOPLE[p.b.kind]["face"]
    def f(cv, cam, W0, ppu):
        for s in (-1, 1):
            e = _eye3(p.b.kind, s); w = F["w"] * hs * .5
            for i in range(9):
                r = np.random.default_rng(i + 20 * (s > 0)); sg = -1 if i % 2 else 1; x0 = sg * w * r.uniform(.80, .96); y0 = r.uniform(-.5, .5) * F["h"] * hs * .55; P = [(x0 * (1 - .34 * u), y0 * (1 - .3 * u) + .016 * hs * math.sin(9 * u + i)) for u in np.linspace(0, amt, 6)]; q = cam.proj(np.array([p.at("head", e + V3(a, b, .035 * hs)) for a, b in P]))
                if cv.sc.visible(q[:1] - [0, 0, .25], .5)[0]: cv.line(q[:, :2], W0 * .42, bgr(col), sm=0, seed=i)
    return f
def furrow(x, z0, z1, w=.8, y=.03):
    """A line scraped in the ground."""
    n = max(2, int(abs(z1 - z0) / .5)); u = np.linspace(z0, z1, n); j = .16 * np.sin(u * 2.3 + x) + .08 * np.sin(u * 5.1); V = np.vstack([np.c_[x - w + j, np.full(n, G + y), u], np.c_[x + w + j * .6, np.full(n, G + y), u]]); T = np.array([q for i in range(n - 1) for q in ([i, i + n, i + 1], [i + 1, i + n, i + n + 1])]); return Mesh(V, np.vstack([T, T[:, ::-1]]), np.full(2 * len(T), ID["rut"]), "ring")
colour("rut", "#8a4a34")
def pack(names, dist, z, spread=8., t=0., step=12.5, x0=0., seed=0, yaw=0., phase=0.):
    """Runners coming on, each with his own stride."""
    o = []
    for i, n in enumerate(names): r = np.random.default_rng(seed + i); x = x0 + (i - (len(names) - 1) / 2) * spread; o.append(Who(n, run(actor(n), dist, x + r.uniform(-.6, .6), z - r.uniform(0, 5) * (i % 2), yaw, step * r.uniform(.95, 1.05), 15, phase=phase + r.random()), PUFF, t))
    return o
class Billow:
    """One bank of dust: soft, see-through puffs with a lit top, laid into the picture at its own depth."""
    ms = (); shadow = False; group = None; blur = 0
    def __init__(s, puffs, col="#e6cd9c", dark="#b88f5e", a=.80): s.p, s.col, s.dark, s.a = puffs, col, dark, a; s.at = np.mean([q[0] for q in puffs], 0); s.z = None
    def prep(s, skirts): return s
    def pos(s): return s.at
    def draw(s, cam, boil, k, sc=None, others=()):
        k2 = .5; h, w = int(H * k2), int(W * k2); A, L = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); hit = False
        for p, r, al, sd in sorted(s.p, key=lambda q: np.dot(q[0] - cam.pos, -cam.R[2])):
            c = cam.proj(np.asarray(p, float)[None])[0]
            if c[2] < 4: continue
            R = cam.f / c[2] * r * k2; x, y = c[0] * k2, c[1] * k2
            if x + 1.6 * R < 1 or x - 1.6 * R > w - 2 or y + 1.6 * R < 1 or y - 1.6 * R > h - 2 or R < 1: continue
            hit = True; x0, x1, y0, y1 = max(0, int(x - 1.7 * R)), min(w, int(x + 1.7 * R) + 1), max(0, int(y - 1.7 * R)), min(h, int(y + 1.7 * R) + 1); m, l = np.zeros((y1 - y0, x1 - x0), np.float32), np.zeros((y1 - y0, x1 - x0), np.float32); q = np.random.default_rng(sd)
            for i in range(7): t = i * .9 + q.uniform(0, .5); e = .52 * (i > 0); cx, cy, rr = x - x0 + R * e * math.cos(t), y - y0 + R * .7 * e * math.sin(t), R * q.uniform(.42, .70); cv2.circle(m, (int(cx * 8), int(cy * 8)), int(rr * 8), 1., -1, cv2.LINE_AA, 3); cv2.circle(l, (int((cx - .10 * R) * 8), int((cy - .20 * R) * 8)), int(rr * .86 * 8), 1., -1, cv2.LINE_AA, 3)
            b = max(.8, R * .055); m, l = cv2.GaussianBlur(m, (0, 0), b), cv2.GaussianBlur(l, (0, 0), b * 1.6); m = m * al; G_ = A[y0:y1, x0:x1]; L[y0:y1, x0:x1] = L[y0:y1, x0:x1] * (1 - m) + l * m; G_[:] = G_ * (1 - m) + m
        if not hit: return None
        s.A, s.L = cv2.resize(A, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * s.a, cv2.resize(L, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * s.a; return s
import inkedkit.film as _film
_put = _film.put
def put_any(im, cv, *a, **k):
    """The kit's own compositor, taught about dust."""
    if not isinstance(cv, Billow): return _put(im, cv, *a, **k)
    A, L = cv.A, np.minimum(cv.L, cv.A); return im * (1 - A) + (rgb(cv.dark) * (A - L) + rgb(cv.col) * L) / 255
_film.put = put_any
def clouds_of_dust(t, src, rate=9., v=(0, 3.4, -4), r=1.6, life=1.1, seed=0, spread=1.5, grow=1.9, a=.80, col="#e6cd9c", dark="#b88f5e", banks=3):
    """Dust rolling up from a moving place: src(time) gives where."""
    P = []
    for i in range(int((t + life) * rate) + 1):
        t0 = i / rate - life; u = t - t0
        if not 0 <= u < life: continue
        q = np.random.default_rng(seed + i); k = u / life; p0 = np.asarray(src(t0), float)
        if p0[1] < -50: continue
        p = p0 + np.r_[q.normal(0, spread), abs(q.normal(0, .3)), q.normal(0, .6)] + np.asarray(v, float) * u * q.uniform(.6, 1.3); s_ = r * 1.25 * q.uniform(.7, 1.3) * (.40 + grow * k); p[1] = max(p[1], G + s_ * .35); P.append((p, s_, min(1, k * 6) * (1 - k) ** .8, seed + i))
    if not P: return []
    P.sort(key=lambda q: q[0][2]); n = max(1, len(P) // banks); return [Billow(P[i:i + n], col, dark, a) for i in range(0, len(P), n)]
def ready(name, x, z, yaw, t, seed=0, lean=22, low=1.2, front="L"):
    """On his marks: one foot forward, arms cocked, rocking."""
    b = math.sin(t * 6 + seed); a = Act(actor(name), x, z, yaw); a.torso(.10 * b, low + .15 * b, .5, (10, 6 * (front == "L") - 3, 0), (lean + 2 * b, 0, 0), (-lean * .55, 0, 0)); o = "R" if front == "L" else "L"; a.foot(front, .1, 2.6, 6).foot(o, .1, -2.6, 8, pitch=34); a.fist(o, (.18, -.45, .52), (.6, -.4, -1), (0, .5, 1), (1, 0, 0)).fist(front, (.30, -.62, -.42), (.6, -.1, -1), (0, -.3, 1), (1, 0, 0)); return a
def held_up(name, x, z, yaw, t, dist, sag=2.6, loll=12, walk_=True, feet="drag"):
    """Hicks hanging between two people: head down, legs trailing."""
    a = Act(actor(name), x, z, yaw); b = math.sin(t * 7.5); a.torso(.25 * b, sag + .15 * b, .6, (14, 0, 4 * b), (22 + 2 * b, 0, 5 * b), (16 + 6 * b, 8 * b, loll * b * .5 + loll * .5)); return a

def supine(name, x, z, yaw, t, chest=0., head=(0, 0, 0), knees=(0., 0.)):
    """Flat on his back, head away from where he faces."""
    a = Act(actor(name), x, z, yaw); a.torso(0, a.hipy - GROUND - 1.35, 0, (-88, 0, 0), (-84 + chest, 0, 0), (-66 + head[0], head[1], head[2]))
    for S, s, k in (("L", 1, knees[0]), ("R", -1, knees[1])): a.foot(S, w=a.p.root + a.F @ V3(1.5 * s, -.5 + .2 * k, (a.Lt + a.Ls) * (1 - .36 * k) - .4), pitch=0, pole=(.25, 1, .1))
    return a
def kneel(name, x, z, yaw, t, k=1., torso=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), side=0.): a = Act(actor(name), x, z, yaw); a.sink(k); a.torso(side, 0, 0, torso, chest, head); a.stand(.35 * k); return a

def held(a, S, P, axis, back=(0, 0, 1), curl=(48, 54, 58, 62), thumb=(28, 18), pole=(1, -.5, -.3)):
    """A fist round something whose long side runs along `axis` (both in the world)."""
    s = 1 if S == "L" else -1; ax = nrm(np.asarray(axis, float)); bk = np.asarray(back, float); f = nrm(np.cross(ax, bk) * s); n = nrm(np.cross(f, ax) * s); n = n if np.dot(n, bk) > 0 else -n; m = V3(s, 1, 1); a.hand(S, (0, 0, 0), pole, a.F.T @ f * m, a.F.T @ n * m, curl, 3, thumb, w=np.asarray(P, float) - f * 1.75 - n * .15); return a

def snap(a): """What a figure is doing, before it is solved."""; p = a.p; return dict(root=p.root.copy(), G=dict(p.G), arms=dict(p.arms), legs=dict(p.legs), fing=dict(p.fing), hc=(p.hips, p.chest))
def blend(a, old, u):
    """Ease a figure out of an earlier pose (a snap) and into the one it has now. u: 0 old, 1 new."""
    from inkedkit.mh import slerp
    if u >= 1: return a
    p = a.p; mix = lambda A, B: A @ slerp(A.T @ B, float(u)); p.root = lerp(old["root"], p.root, u); p.hips, p.chest = mix(old["hc"][0], p.hips), mix(old["hc"][1], p.chest)
    for k in p.G:
        if k in old["G"]: p.G[k] = mix(old["G"][k], p.G[k])
    for d in ("arms", "legs"):
        for S, (t, pole, R) in list(getattr(p, d).items()):
            if S in old[d]: t0, q0, R0 = old[d][S]; getattr(p, d)[S] = (lerp(t0, t, u), lerp(nrm(q0), nrm(pole), u), mix(R0, R) if R is not None and R0 is not None else R)
    for S, (c, sp, th) in list(p.fing.items()):
        if S in old["fing"]:
            c0, s0, t0 = old["fing"][S]; f4 = lambda v: np.asarray(v if hasattr(v, "__len__") else (v,) * 4, float); p.fing[S] = (tuple(lerp(f4(c0), f4(c), u)), lerp(s0, sp, u), tuple(lerp(np.asarray(t0, float), np.asarray(th, float), u)))
    return a
