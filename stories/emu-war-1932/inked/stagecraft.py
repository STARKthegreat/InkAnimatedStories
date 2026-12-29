"""Shared staging: cameras, the gun nest, people at the gun, falling cartridges."""
from sets import *
from emu import *
import story as _S

def said(i, n): """Seconds into shot n at which word i is spoken."""; return _S.said(i) - start(n)
def cam_(pos, look, fov, t, roll=0., hand=.35, name="INVESTIGATION"):
    """A camera held by a person."""
    l, _ = shake(name, t); return Cam(np.asarray(pos, float) + l * hand, np.asarray(look, float) + l * hand * .4, fov, roll=roll)
def swing(f0, n0, f1, n1, s):
    """A hand turning from one way of holding itself to another: finger direction and back of the hand, always the short way round."""
    from inkedkit.mh import frame, slerp
    A, B = (frame(nrm(np.asarray(f, float)), nrm(np.asarray(n, float))) for f, n in ((f0, n0), (f1, n1))); R = A @ slerp(A.T @ B, float(s)) @ A.T; return tuple(R @ nrm(np.asarray(v, float)) for v in (f0, n0))
def scene(cam, place, items, t, focus=26., blur=1., **k): return dict(cam=cam, bg=lambda c: place.render(c, focus=focus, blur=blur, t=t), items=items, **k)
def clearing(*cs):
    """Trampled patches: (x, z, radius across, radius in depth, how flat)."""
    def f(x, z, t):
        h = np.ones_like(x)
        for cx, cz, rx, rz, a in cs: h = h * (1 - a * np.clip(1.6 - 1.25 * np.sqrt(((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2), 0, 1))
        return h
    return f
def nest(at, aim, recoil=0., crates=2, spin=0., yaw=12, group=None):
    """The gun on a stack of ammunition crates."""
    f = nrm(np.asarray(aim, float) * [1, 0, 1]); b = np.asarray(at, float) + f * 5.6; o = []
    for i in range(crates): o.append(Obj(crate((b[0], at[1] - 2.95 - 2.7 * (i + 1), b[2]), math.degrees(math.atan2(f[0], f[2])) + yaw * (1 - i)), group=group))
    return o + [Obj(lewis(at, aim, recoil, spin=spin), group=group, sdir=np.array([-.5, 1, .6]))]
def at_gun(name, at, aim, recoil=0., back=5.6, side=.2, bend=16, head=(0, 0, 0), drop=.4, stag=1.6):
    """Someone standing behind the gun with both hands on it."""
    f = nrm(np.asarray(aim, float) * [1, 0, 1]); r = np.cross(Y, f); P = np.asarray(at, float) - f * (back + recoil) + r * side; yaw = math.degrees(math.atan2(f[0], f[2])); a = Act(actor(name), P[0], P[2], yaw)
    a.torso(0, drop, -.3 * recoil, (4, 0, 0), (bend - 4 * recoil, 0, 0), head); a.stand(.5, stag); g = lambda p: gun_at(np.asarray(at, float) - nrm(aim) * recoil, aim, p)
    a.fist("R", (0, 0, 0), (.9, -.5, -.6), (0, -.1, 1), (1, .1, 0), w=g(GRIP + [.0, .35, -1.3])).fist("L", (0, 0, 0), (.9, -.7, -.2), (.2, .3, 1), (.4, -1, 0), w=g(FORE + [.25, -.45, -1.6])); return a.done() and a or a
def burst_at(t, rate=9.): """0..1 kick of a gun firing `rate` times a second."""; u = (t * rate) % 1; return (1 - u) ** 2
def casings(o, d, t, rate=9., t0=0., t1=99., n=40, k=.5, floor=None, seed=0):
    """Spent cartridges thrown from the gun."""
    r = np.random.default_rng(seed); M = []
    for i in range(int(rate * (min(t, t1) - t0)) + 1 if t > t0 else 0):
        v = np.asarray(d, float) * r.uniform(.8, 1.3) + r.normal(0, 1.2, 3); s = r.uniform(-900, 900); ax = nrm(r.normal(0, 1, 3)); u = t - t0 - i / rate
        if not 0 <= u < 1.0: continue
        P = np.asarray(o) + v * u + np.array([0, -28, 0]) * u * u
        if floor is not None and P[1] < floor: continue
        M += round303(P, rot(ax, s * u) @ Y, k)[:1]
    return M
KNOW = dict(lid=.42, smirk=.55, smile=.35, arch=(0, .7))          # a self-satisfied face
RAGE = dict(knit=1., brow=-.03, teeth=.95, wide=1.2, smile=-.65, crease=.6, sneer=.4)
WOE = dict(knit=-.9, brow=.05, smile=-.7, lid=.34, crease=.3)
FEAR = dict(pop=(.9, .75), brow=.10, knit=-.8, smile=-.4)
