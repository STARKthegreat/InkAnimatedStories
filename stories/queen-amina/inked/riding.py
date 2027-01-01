"""Horses in a scene, what they wear, and the people who ride them. Units: 10 cm; the horse's own measures are in horse.py (rest pose, facing +z)."""
from inkedkit import *
from inkedkit import mh
from inkedkit.mh import euler
from things import *
import horse as hz
from horse import HorsePose, horse_walk, horse_run

for k, v in dict(qred="#b8322a", qred_d="#6e1a1c", qcream="#f0e2c4", qcream_d="#bfa27c", qblue="#2f4a86", qblue_d="#1a2850", qgold="#e2a63a", qgold_d="#96611c", qblack="#33283a", qblack_d="#1a1422", strap="#8c2a22", strap_d="#4a1416", brass="#e8b649", brass_d="#8f6420", steel="#c9d2d8", steel_d="#7d8896", hilt="#5c2f1e").items(): colour(k, v)
SETS = dict(red=("qred", "qcream", "qblue", "qgold"), blue=("qblue", "qcream", "qred", "qgold"), cream=("qcream", "qred", "qblack", "qgold"), black=("qblack", "qred", "qcream", "qgold"), gold=("qgold", "qred", "qcream", "qblack"))
def patch(u, v, cols, k=1.):
    """Patchwork: rows of triangles and lozenges in four colours, with stitched seams. u, v in units."""
    a, b, c, d = (ID[q] for q in cols); u, v = u / k, v / k; r = np.floor(v / 1.5).astype(int); f = (v / 1.5) % 1; g = ((u / 1.5) % 1); j = np.floor(u / 1.5).astype(int); o = np.full(len(u), a); t = (r % 3) == 0; tri = np.abs(g - .5) * 2 < (1 - f); o[t] = np.where(tri, b, a)[t]
    m = (r % 3) == 1; o[m] = np.where((np.abs(g - .5) + np.abs(f - .5)) < .40, np.where((np.abs(g - .5) + np.abs(f - .5)) < .18, d, c), b)[m]; s_ = (r % 3) == 2; o[s_] = np.where((j % 2) == 0, a, c)[s_]; return o

def housing(p, cols="red", hem=6.4, half=7.9, w=3.05, zc=-.35, flow=0., t=0., n=84, trim=("qgold", "qgold_d"), k=1., swing=0.):
    """The padded cloth that covers a horse. hem: how high its edge hangs; half: half its length. swing: the hanging part moves back (-) or forward."""
    n += 1; th = np.linspace(0, 2 * math.pi, n); s, c = np.sin(th), np.cos(th); q = 3.4; e = (np.abs(s) ** q + np.abs(c) ** q) ** (-1 / q); ox, oz = s * e * w, c * e * half; end = np.clip((np.abs(oz) - half * .80) / (half * .2), 0, 1); rows = [(r, 0.) for r in (.04, .25, .45, .62, .76, .87, .95, 1.)] + [(1., g) for g in (.12, .28, .46, .64, .82, 1.)]; V, A = [], []; per = np.r_[0, np.cumsum(np.hypot(np.diff(ox), np.diff(oz)))]; per *= 3 * k * round(per[-1] / (3 * k)) / per[-1]      # a whole number of patches, so they meet at the seam in front
    for i, (r, g) in enumerate(rows):
        y = 11.7 + 3.55 * (1 - r ** 3.4) ** .55 if g == 0 else 11.7 - (11.7 - hem - 1.3 * end) * g; rp = 1 + g * (.05 + .055 * np.sin(th * 13 + 1.5 * np.sin(th * 3) + t * 5 * flow)); x = ox * r * rp; z = zc + oz * r * (1 + .03 * g * np.sin(th * 13)) + g ** 1.4 * (swing - 1.1 * flow + .35 * flow * np.sin(t * 9 + th * 3)); V.append(np.c_[x, np.broadcast_to(y, (n,)) + .25 * flow * g * np.sin(t * 9 + th * 4), z]); A.append(np.c_[th, np.full(n, r * 3.2 + g * (11.7 - hem)), np.full(n, float(i))])
    V = np.array([p.at("body", v) for v in np.vstack(V)]); T = tris([[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(len(rows) - 1) for j in range(n - 1)]); m = Mesh(V, T, np.full(len(T), ID[SETS[cols][0]]), "cloth", two_sided=True); m.rest = np.vstack([np.c_[ox * r, np.full(n, 11.7 - 5 * g + 3 * (1 - r)), oz * r] for r, g in rows]); m.A = np.c_[np.vstack([np.c_[ox, oz] for _ in rows]), np.vstack(A)[:, 1], np.tile(per, len(rows))]; top = 3.2 + 11.7 - hem
    def paint(a): u, v = a[:, 3], a[:, 2]; i = patch(u, top - v, SETS[cols], k); f = top - v; i[f < .55] = ID[trim[0]]; i[(f > .55) & (f < .75)] = ID[trim[1]]; return i
    m.paint = paint; m.edges = [ID[c] for c in dict.fromkeys(list(SETS[cols]) + [trim[1]])]; m.cover = half > 6; return m

def _ring(c, ax, up, rx, ry, rad, col, n=22, name="prop"):
    """A strap: a loop round c, square to ax."""
    ax = nrm(np.asarray(ax, float)); u = nrm(np.asarray(up, float) - ax * np.dot(up, ax)); r = np.cross(u, ax); th = np.linspace(0, 2 * math.pi, n + 1); return tube([np.asarray(c) + r * rx * math.sin(q) + u * ry * math.cos(q) for q in th], rad, col, name, 7, cap=False)
def tack(p, strap="strap", rein=None, chest=True, plume=None, t=0., tass="qred"):
    """Bridle, reins to the point rein, a band across the chest with tassels. plume: a colour for the tuft between the ears."""
    h = lambda *v: p.at("head", v); d = p.Rg["head"]; o = []; ax = d @ nrm(np.array([0, -2.3, 2.4])); up = d @ nrm(np.array([0, 2.4, 2.3])); o.append(_ring(h(0, 15.72, 10.72), ax, up, .60, .80, .11, strap)); o.append(_ring(h(0, 17.35, 8.75), d @ nrm(np.array([0, -1., .55])), d @ np.array([0, .4, 1.]), .90, 1.34, .11, strap))
    for s in (-1, 1): o.append(tube([h(s * .60, 15.75, 10.6), h(s * .84, 16.6, 9.7), h(s * .90, 17.4, 8.8)], .10, strap, n=7)); o.append(ball(h(s * .66, 15.45, 10.75), .20, "brass", n=10)); o.append(ball(h(s * .92, 17.45, 8.75), .20, "brass", n=10))
    if rein is not None:
        for s in (-1, 1): a = h(s * .66, 15.45, 10.75); b = np.asarray(rein, float); m = p.at("neck", (s * 1.5, 14.8, 6.2)); o.append(tube(catmull(np.array([a, m, (m + b) / 2 - [0, .5, 0], b]), 6), .085, strap, n=7))
    if chest:
        P = [p.at("body", v) for v in ((-2.7, 13.0, .5), (-2.45, 12.0, 3.4), (-1.6, 11.2, 5.7), (0, 10.9, 6.65), (1.6, 11.2, 5.7), (2.45, 12.0, 3.4), (2.7, 13.0, .5))]; q = catmull(np.array(P), 6); o.append(tube(q, .16, strap, n=8))
        for i in range(4, len(q) - 4, 4): w = .12 * math.sin(t * 6 + i); o.append(loft([q[i] - [0, .1, 0], q[i] + V3(w * .4, -.7, 0), q[i] + V3(w, -1.5, 0)], [.10, .20, .26], [.10, .20, .26], tass, 9)); o.append(ball(q[i] - [0, .1, 0], .17, "brass", n=8))
    if plume:
        for j in range(5): a = (j - 2) * .28; b = h(0, 18.9, 7.9); u = d @ np.array([math.sin(a), 1., .25]); o.append(loft([b, b + u * .8, b + u * 1.7, b + u * 2.3 + d @ np.array([a * .5, -.15, .3])], [.08, .24, .30, .03], [.08, .16, .2, .03], plume, 8, up=d @ Z))
    return o
def saddle(p, cloth=None, col="hilt", hem=9.4):
    """A high wooden saddle: a tall pommel and a taller cantle, over a small cloth. Stirrups come with the rider."""
    f = lambda *v: p.at("body", v); R = p.Rg["body"]; o = []
    if cloth: o.append(housing(p, cloth, hem, 3.5, 2.95, -.9, n=60))
    b = loft([f(0, 14.95, -3.2), f(0, 14.85, -2.2), f(0, 14.75, -.8), f(0, 14.95, .6), f(0, 15.2, 1.2)], [1.5, 1.75, 1.45, 1.35, 1.0], [.30, .42, .45, .42, .30], col, 20, up=R @ Y); o.append(b)
    for z0, h, w, l in ((-3.1, 2.5, 1.55, -.55), (1.15, 2.1, .85, .40)): P = [f(0, 14.8, z0), f(0, 14.9 + h * .4, z0 + l * .4), f(0, 14.9 + h * .8, z0 + l * .8), f(0, 14.95 + h, z0 + l)]; m = loft(P, [w, w * .95, w * .66, .12], [.20, .18, .16, .10], "strap", 20, up=R @ Z); o.append(m); q = loft([P[1] + R @ V3(0, .1, 0), P[2]], [w * .5, w * .34], [.26, .24], "brass", 14, up=R @ Z); o.append(q)
    return o

class Horse:
    def __init__(s, p, coat=0, seed=0, lw=.95, blur=0., grade=None, eye=1., group=None, sdir=None, shadow=True, flow=0., t=0., extra=()): s.p, s.coat, s.seed, s.lw, s.blur, s.grade, s.eye, s.group, s.sdir, s.shadow, s.z, s.flow, s.t, s.extra = p, coat, seed, lw, blur, grade, eye, group, sdir, shadow, None, flow, t, list(extra)
    def prep(s, skirts):
        ex = [m for q in s.extra for m in (q if isinstance(q, list) else [q])]; s.ms = hz.horse_meshes(s.p, s.coat, s.seed) + ex
        if any(getattr(m, "cover", False) for m in ex):          # what the big cloth hides is left out, so a moving haunch never comes through it
            h = s.ms[0]; x, y, z = s.p.D["V"].T; hid = (y > 9.4) & (z < 3.4 - .5 * np.clip(y - 12, 0, 9)) & (z > -7.6); k = ~hid[h.T].all(1); h.T, h.mat, h.border = h.T[k], h.mat[k], False
        return s
    def pos(s): return s.p.P["body"]
    def head(s): return s.p.V[:4]
    def draw(s, cam, boil, k, sc=None, others=()):
        if sc is not None and sc.occ is not None: sc.occ = np.where(cv2.dilate((sc.ib >= 0).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0, 1e9, sc.occ)          # keep the edge of the cloth inked where a leg is behind it
        return hz.draw_horse(s.p, cam, s.coat, s.seed, boil, s.lw, s.eye, others, s.flow, s.t, ms=s.ms, scale=k, sc=sc, grade=s.grade, shadow_dir=s.sdir)

def mount(actor_, p, lean=0., side=0., head=(0, 0, 0), turn=0., rise=0., rein="L", slide=0.):
    """Somebody in the saddle. Returns the pose and the point where the reins are held; the free hand is left to the caller."""
    P = p.at("body", (0, 15.25, -1.0 + slide)); a = Act(actor_, P[0], P[2], 0, R=p.R0); a.o[1] = 0.; seat = P[1] + 1.02 + rise; bp = p.Rg["body"] @ Z; pit = -math.degrees(math.asin(np.clip(bp[1], -1, 1))); a.torso(0, a.hipy - seat, 0, (pit * .5 - 4, 0, 0), (lean + pit * .25, turn, side), (head[0], head[1], head[2]))
    for S, sx in (("L", 1), ("R", -1)): L = (a.Lt + a.Ls) * .80; w = p.at("body", (sx * 3.35, 16.3 - L, 1.7)); a.foot(S, w=w, yaw=14, pitch=-6, pole=(1.05, .3, 1.)); a.stir = getattr(a, "stir", []) + [w]
    h = p.at("body", (.45 if rein == "L" else -.45, 17.35, 2.1)); a.reinat = h
    if rein: a.grip(rein, h, p.R0 @ nrm(V3(.25, .5, 1)), (.5, .1, -1), pole=(1, -.5, -.6), world=True)
    return a
def stirrups(p, a):
    """Broad iron plates under the feet, on red straps."""
    o = []
    for w, sx in zip(a.stir, (1, -1)): c = w + p.R0 @ V3(0, -.95, .55); o.append(box(c, (1.15, .16, 2.3), "steel_d", p.R0)); o.append(tube([p.at("body", (sx * 2.6, 13.4, .2)), w + p.R0 @ V3(sx * .62, .9, .2), c + p.R0 @ V3(sx * .6, 0, 0)], .12, "strap", n=7))
    return o
def lance(a, S="R", at=(.50, -.30, .30), d=(.03, 1, .06), L=19., low=6., pole=(1, -.6, -.4), flag=None, t=0.):
    """A long spear in one hand. flag: colours for a pennon."""
    h, u = a.grip(S, at, d, (1, .2, .1), pole=pole); o = [spear(h - u * low, h + u * (L - low), 2.6)]
    if flag:
        b = h + u * (L - low - 2.9); s_ = nrm(np.cross(u, Y) if abs(u[1]) < .8 else a.F @ V3(-1 if S == "R" else 1, 0, -.6)); P = [b + s_ * q - Y * .12 * q + a.F @ V3(0, 0, .28 * math.sin(t * 9 - q * 1.3)) for q in np.linspace(0, 4.4, 9)]; f = loft(P, .05, np.linspace(.95, .30, 9), flag[0], 12, up=u); f.paint = lambda v: np.where((v[:, 1] % 1.6) < .55, ID[flag[1]], ID[flag[0]]); f.edges = [ID[c] for c in flag[:2]]; o.append(f)
    return o
def sword(h, d, f, L=8.6, k=1.):
    """A straight, broad, double-edged sword with a flat cross guard. h: the grip, d: along the blade, f: across its flat."""
    d, f = nrm(np.asarray(d, float)), nrm(np.asarray(f, float)); q = np.cross(d, f); h = np.asarray(h, float); b = loft([h + d * .75 * k, h + d * (L - 1.4) * k, h + d * (L - .5) * k, h + d * L * k], np.array([.40, .36, .26, .02]) * k, np.array([.075, .06, .05, .01]) * k, "steel", 14, up=f, name="blade"); b.paint = lambda a: np.where(np.abs(np.sin(a[:, 0] * 2 * math.pi)) < .34, ID["steel_d"], ID["steel"]); b.edges = [ID["steel_d"]]; return [b, loft([h + d * .62 * k, h + d * .82 * k], np.array([1.15, 1.05]) * k, np.array([.17, .15]) * k, "brass", 14, up=f), tube([h - d * .55 * k, h + d * .65 * k], .15 * k, "hilt", n=9), ball(h - d * .72 * k, .30 * k, "brass", n=12)]
def dagger(h, d, f, k=1.):
    """A short leaf-shaped knife with a bound handle."""
    d, f = nrm(np.asarray(d, float)), nrm(np.asarray(f, float)); q = np.cross(d, f); h = np.asarray(h, float); b = loft([h + d * .42 * k, h + d * 1.1 * k, h + d * 1.9 * k, h + d * 2.7 * k], np.array([.20, .30, .23, .01]) * k, np.array([.06, .07, .05, .01]) * k, "steel", 14, up=f, name="blade"); b.paint = lambda a: np.where(np.abs(np.sin(a[:, 0] * 2 * math.pi)) < .22, ID["steel_d"], ID["steel"]); b.edges = [ID["steel_d"]]; return [b, tube([h - d * .55 * k, h + d * .40 * k], .16 * k, "strap", n=9), loft([h + d * .36 * k, h + d * .50 * k], .42 * k, .15 * k, "brass", 12, up=f), ball(h - d * .62 * k, .24 * k, "brass", n=10)]
