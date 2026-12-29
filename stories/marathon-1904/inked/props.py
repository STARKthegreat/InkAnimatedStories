"""Everything that is held, driven, spilled or swallowed."""
from sets import *

for n, c in dict(steel="#aebccb", steel_d="#66758a", gunm="#4b4f60", gunm_l="#7d8496", grip_="#7a4326", grip_d="#4c2818", glass_="#b9dccd", glass_d="#7fae9c", poison="#e6efcf", labelc="#f5ead0", bott="#5b2a16", bott_l="#8a4420", brandy="#c9762a", eggs="#f7ecd8", eggs_d="#d8c2a0", yolk="#f3a41f", white_="#f2f1df", applec="#7fb534", apple_d="#4f8a2a", leafc="#3f8a36", leaf_l="#79b843", bark="#7a5236", bark_d="#523322",
                 carr="#c22b28", carr_d="#821a22", tyre="#3a3440", tyre_d="#221d28", brassc="#e3aa3c", brass_d="#a06f22", seatc="#6b3a24", barr="#a5683a", barr_d="#74432a", water="#7cc3e6", ghost="#e9f3f2", ghost_d="#a9c8cf", straww="#d9bd62", weed="#8f9a3e", weed_l="#c2b657", weed_d="#5e6e30", tapec="#fffdf6", smokec="#6a6672", dusty="#dfc090").items(): colour(n, c)

def put(ms, at=(0, 0, 0), R=np.eye(3), k=1.): return [moved(m, R, at, k) for m in ms]
def along(d, up=Y): """Turn so that local +y runs along d."""; y = nrm(np.asarray(d, float)); u = np.asarray(up, float) if abs(np.dot(nrm(np.asarray(up, float)), y)) < .95 else Z; x = nrm(np.cross(y, u)); return np.stack([x, y, np.cross(x, y)], 1)
def aim(f, up=Y): """Turn so that local +z runs along f and +y stays near `up`."""; z = nrm(np.asarray(f, float)); x = nrm(np.cross(np.asarray(up, float), z)); return np.stack([x, np.cross(z, x), z], 1)
def pistol(at, f, up=Y, k=1.):
    """A starter's revolver. Its grip is at the origin, the barrel points along f."""
    ms = [tube([(0, .75, -.5), (0, .78, .6), (0, .78, 1.0)], [.30, .36, .30], "gunm", "horn", 12), lathe([(0, -.42), (.46, -.40), (.50, 0), (.46, .40), (0, .42)], "gunm_l", (0, 0, 0), "horn", 18, R=rot(X, 90)), tube([(0, .92, .9), (0, .92, 3.5)], [.20, .20], "gunm", "horn", 12), tube([(0, .92, 3.45), (0, .92, 3.72)], [.27, .27], "gunm_l", "horn", 12), tube([(0, .60, -.45), (0, -.1, -.85), (0, -1.1, -1.15), (0, -1.55, -1.1)], [.34, .36, .44, .40], "grip_", "horn", 12, flat=.75), tube([(0, .35, .1), (0, -.2, .35), (0, -.25, .85), (0, .45, 1.0)], .07, "gunm", "ring", 8), tube([(0, .30, .35), (0, -.05, .5)], .07, "gunm_l", "ring", 8), tube([(0, .9, -.5), (0, 1.35, -.85)], [.14, .09], "gunm_l", "ring", 8), tube([(0, 1.1, 3.5), (0, 1.32, 3.5)], [.07, .04], "gunm_l", "ring", 6)]; ms[1].V = ms[1].V * 1.0 + [0, .72, .25]
    return put(ms, at, aim(f, up), k)
def muzzle(at, f, up=Y, k=1.): return np.asarray(at, float) + aim(f, up) @ np.array([0, .92, 3.9]) * k
def star(at, cam, r, seed=0, cols=("sun_", "flame", "ember2")):
    """A flat, spiky burst of fire facing the camera."""
    o = []; R = cam.R
    for j, (c, s) in enumerate(zip(cols[::-1], (1., .68, .36))):
        rn = np.random.default_rng(seed + j); n = 18; th = np.linspace(0, 2 * np.pi, n, endpoint=False) + rn.uniform(0, .3); rr = np.where(np.arange(n) % 2 == 0, rn.uniform(.8, 1.25, n), rn.uniform(.40, .55, n)) * r * s; V = np.vstack([np.asarray(at, float)[None], np.asarray(at, float) + (np.cos(th) * rr)[:, None] * R[0] + (np.sin(th) * rr)[:, None] * R[1]]) - R[2] * .05 * (j + 1); T = np.array([[0, i + 1, (i + 1) % n + 1] for i in range(n)]); o.append(Mesh(V, np.vstack([T, T[:, ::-1]]), np.full(2 * n, ID[c]), "ring"))
    return o
colour("sun_", "#fffbe0"); colour("flame", "#ffd23e"); colour("ember2", "#f0701e")
def scissors(at, f, side, open_=30., k=1.):
    """Shears: pivot at the origin, blades along f, opening in the plane of f and side."""
    z = nrm(np.asarray(f, float)); x = nrm(np.asarray(side, float) - z * np.dot(side, z)); R = np.stack([x, np.cross(z, x), z], 1); o = []
    for s in (-1, 1):
        Q = rot(Y, s * open_ / 2); b = np.array([(-.10 * s, 0, -.3), (.40 * s, 0, .2), (.36 * s, 0, 2.6), (0, 0, 4.9), (-.12 * s, 0, 2.4)]); V = np.vstack([b + [0, .10 * s + .05, 0], b + [0, .10 * s - .05, 0]]); T = [[0, i, i + 1] for i in (1, 2, 3)] + [[5, 5 + i + 1, 5 + i] for i in (1, 2, 3)] + [t for i in range(5) for t in ([i, i + 5, (i + 1) % 5], [(i + 1) % 5, i + 5, (i + 1) % 5 + 5])]; T = np.array(T); T = np.vstack([T, T[:, ::-1]]); m = Mesh(V @ Q.T, T, np.full(len(T), ID["steel"]), "horn"); th = np.linspace(0, 2 * np.pi, 25)
        o += [m, tube(np.array([(-.05 * s, .1 * s, -.2), (-.35 * s, .1 * s, -1.3), (-.62 * s, .1 * s, -2.0)]) @ Q.T, .17, "steel_d", "horn", 10), tube(np.c_[-.95 * s + .78 * np.cos(th), np.full(25, .1 * s), -2.75 + .95 * np.sin(th)] @ Q.T, .17, "steel_d", "horn", 9, cap=False)]
    o.append(lathe([(0, -.2), (.24, -.2), (.24, .2), (0, .24)], "brassc", (0, 0, 0), "ring", 14)); return put(o, at, R, k)
def label_paint(base, face, lo, hi, wide, art):
    """Paint for a round glass: a paper label on its front with something drawn on it. A = local x, y, z."""
    def p(a):
        x, y, z = a.T; id = np.full(len(a), ID[base]); an = np.arctan2(x, z); m = (y > lo) & (y < hi) & (np.abs(an) < wide); id[m] = ID[face]; u, v = an[m] / wide, (y[m] - lo) / (hi - lo) * 2 - 1; q = id[m]; art(u, v, q); id[m] = q; return id
    return p
def skull(u, v, q):
    b = (np.abs(u) > .88) | (np.abs(v) > .90); q[b] = ID["scarlet"]; v = v - .12; h = (u / .50) ** 2 + ((v - .12) / .46) ** 2 < 1; j = (np.abs(u) < .27) & (v > -.52) & (v < -.10); q[h | j] = ID["ink_b"]; e = ((np.abs(u) - .21) / .13) ** 2 + ((v - .08) / .15) ** 2 < 1; q[e] = ID["labelc"]; q[(np.abs(u) < .05) & (v > -.20) & (v < -.10)] = ID["labelc"]; q[j & (np.abs(((u / .14) % 1) - .5) > .40) & (v < -.26)] = ID["labelc"]
    for s in (-1, 1): q[(np.abs(v + .62 - s * .34 * u) < .055) & (np.abs(u) < .62)] = ID["ink_b"]
def grapes(u, v, q):
    b = (np.abs(u) > .90) | (np.abs(v) > .90); q[b] = ID["brassc"]
    for i, (x, y) in enumerate(((-.3, .3), (0, .34), (.3, .3), (-.16, .02), (.16, .02), (0, -.28))): q[((u - x) / .17) ** 2 + ((v - y) / .20) ** 2 < 1] = ID["plum"]
    q[(np.abs(v + .62) < .06) & (np.abs(u) < .6)] = ID["ink_b"]
def vial(at, up=Y, face=Z, k=1., cork=True, fill=1.):
    """The strychnine: a small corked bottle with a skull on its label."""
    prof = [(0, 0), (.80, .02), (.90, .14), (.90, 2.35), (.80, 2.62), (.45, 2.85), (.42, 3.25), (.54, 3.30), (.54, 3.48), (.30, 3.50)]; b = lathe(prof, "glass_", (0, 0, 0), "horn", 40); b.A = b.V.copy(); base = label_paint("glass_", "labelc", .45, 2.15, .95, skull); lv = 2.55 * fill
    def p(a): id = base(a); m = (id == ID["glass_"]) & (a[:, 1] < lv); id[m] = ID["poison"]; return id
    b.paint = p; b.edges = [ID[c] for c in ("labelc", "scarlet", "ink_b", "poison")]; o = [b]
    if cork: o.append(lathe([(0, 3.35), (.36, 3.35), (.43, 3.95), (.36, 4.02), (0, 4.03)], "bark", (0, 0, 0), "ring", 16))
    y = nrm(np.asarray(up, float)); z = nrm(np.asarray(face, float) - y * np.dot(face, y)); return put(o, at, np.stack([np.cross(y, z), y, z], 1), k)
def bottle(at, up=Y, face=Z, k=1.):
    """French brandy."""
    b = lathe([(0, 0), (1.05, .03), (1.18, .2), (1.18, 3.2), (1.05, 3.75), (.62, 4.3), (.42, 4.7), (.40, 5.9), (.52, 5.95), (.52, 6.25), (.34, 6.28)], "bott", (0, 0, 0), "horn", 40); b.A = b.V.copy(); b.paint = label_paint("bott", "labelc", .8, 2.9, .95, grapes); b.edges = [ID[c] for c in ("labelc", "brassc", "ink_b", "plum")]; y = nrm(np.asarray(up, float)); z = nrm(np.asarray(face, float) - y * np.dot(face, y)); return put([b], at, np.stack([np.cross(y, z), y, z], 1), k)
def egg(at, k=1., up=Y): return put([lathe([(0, -.95), (.40, -.86), (.70, -.52), (.80, -.05), (.70, .45), (.44, .88), (.20, 1.06), (0, 1.10)], "eggs", (0, 0, 0), "horn", 26)], at, along(up), k)
def shell(at, up, k=1.): """Half an eggshell with a jagged rim."""; m = lathe([(0, -.95), (.40, -.86), (.70, -.52), (.80, -.05), (.79, .10), (.70, .05), (.60, -.45), (.30, -.76), (0, -.82)], "eggs", (0, 0, 0), "horn", 26); r = np.hypot(m.V[:, 0], m.V[:, 2]); a = np.arctan2(m.V[:, 0], m.V[:, 2]); q = m.V[:, 1] > -.1; m.V[q, 1] += .16 * np.sign(np.sin(a[q] * 7)); return put([m], at, along(up), k)
def drip(P, r, col="white_", bulb=1.5):
    """Something thick running down: thin above, a drop at the end."""
    P = catmull(np.asarray(P, float), 5); u = np.linspace(0, 1, len(P)); return tube(P, r * (.75 + (bulb - .75) * np.exp(-((u - .93) / .09) ** 2)), col, "ring", 10)
def apple(at, k=1., leaf=True, bite=False, up=Y):
    b = lathe([(0, -.72), (.22, -.82), (.62, -.70), (.92, -.20), (.98, .22), (.80, .66), (.42, .80), (.12, .66), (0, .58)], "applec", (0, 0, 0), "horn", 30); b.A = b.V.copy(); b.paint = lambda a: np.where((a[:, 0] + .4 * a[:, 1] > .62 + .1 * np.sin(a[:, 1] * 9)), ID["apple_d"], ID["applec"]) if not bite else np.where(np.hypot(a[:, 0] - .75, np.hypot(a[:, 1] - .15, a[:, 2] - .55)) < .72 + .05 * np.sin(a[:, 1] * 22), ID["labelc"], ID["applec"]); b.edges = [ID["apple_d"], ID["labelc"]]; o = [b, tube([(0, .55, 0), (.05, .95, 0), (.16, 1.22, 0)], .07, "bark_d", "ring", 8)]
    if leaf: o.append(leaf_((.06, .98, 0), (.9, .35, .25), .95))
    return put(o, at, along(up), k)
def leaf_(at, d, l, w=.28, col="leaf_l"):
    """A leaf that starts at its stem."""
    d = nrm(np.asarray(d, float)); s = nrm(np.cross(d, [.2, 1, .3])); at = np.asarray(at, float); u = np.linspace(0, 1, 7); hw = w * l * np.sin(np.pi * u ** .8) + .01; c = at + np.outer(u * l, d) + np.outer(-.25 * l * u ** 2, Y); V = np.vstack([c + s * hw[:, None], c, c - s * hw[:, None]]); V[7:14] -= [0, .05 * l, 0]; T = [t for j in range(2) for i in range(6) for t in ([j * 7 + i, j * 7 + i + 1, (j + 1) * 7 + i], [j * 7 + i + 1, (j + 1) * 7 + i + 1, (j + 1) * 7 + i])]; T = np.array(T); return Mesh(V, np.vstack([T, T[:, ::-1]]), np.full(2 * len(T), ID[col]), "ring")
def blob(c, r, col, seed=0, n=22, lump=.12, sq=(1, 1, 1), name="horn"):
    """A lumpy ball: treetops, smoke, dust."""
    q = np.random.default_rng(seed); K = q.normal(0, 2.4, (5, 3)); ph = q.uniform(0, 6.3, 5); m = n // 2 + 1; V, T = [], []
    for j in range(m + 1): f = math.pi * j / m; V += [(math.sin(f) * math.sin(a), math.cos(f), math.sin(f) * math.cos(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    V = np.array(V); V = V * (1 + lump * np.sin(V @ K.T + ph).sum(1) / 2)[:, None] * r * np.asarray(sq, float) + np.asarray(c, float); T = tris([[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(m) for i in range(n)]); return Mesh(V, T, np.full(len(T), ID[col]), name)
def tree(x, z, h=34., seed=0, apples=9, r=13.):
    """An apple tree. The branches run up into the crown, and each apple hangs from it."""
    q = np.random.default_rng(seed); b = np.array([x, G, z]); o = [tube(b + np.array([(0, -.5, 0), (.4, h * .22, 0), (-.2, h * .42, .3), (.3, h * .66, 0)]), [2.0, 1.45, 1.25, .8], "bark", "horn", 14)]
    for s, a in ((-1, .9), (1, 1.05)): o.append(tube(b + np.array([(0, h * .34, .2), (s * r * .32, h * .50, .6), (s * r * .58, h * .68, 0)]), [1.0, .75, .4], "bark", "horn", 10))
    for i, (dx, dy, dz, k) in enumerate(((0, .80, -2, 1.), (-.62, .68, 0, .74), (.64, .70, 0, .76), (-.28, .96, -1, .70), (.34, .98, -1, .66), (.05, .66, 3.5, .60))): o.append(blob(b + [dx * r, h * dy, dz], r * .74 * k, "leafc" if i % 2 == 0 else "leaf_l", seed * 9 + i, 26, .16, (1.05, .84, .95)))
    for i in range(apples): a = q.uniform(-1, 1); p = b + [a * r * .95, h * (.52 + .20 * q.random() * (1 - abs(a))), r * .52 + 2.4 + q.uniform(-.5, 1.)]; o += [apple(p, 1.15, True)[j] for j in (0, 1)]
    return o
def tuft(x, z, h=3.2, seed=0, n=9, t=0., wind=.3, cols=("weed", "weed_l", "weed_d"), y=0.):
    """One clump of tall weeds: flat blades, all one mesh each."""
    q = np.random.default_rng(seed); V, T, M = [], [], []
    for i in range(n):
        a = q.uniform(-1, 1); l = h * q.uniform(.6, 1.15); w = .20 * q.uniform(.7, 1.4) * h / 3.2; b = np.array([x + a * h * .30, G - .1 + y, z + q.uniform(-.4, .4)]); s = a * .8 + q.normal(0, .18) + wind * .35 * math.sin(t * 3.2 + x * .3 + i * .5); k = len(V)
        for u in (0, .35, .7, 1.): p = b + np.array([s * l * u * u * .8, l * u * (1 - .12 * abs(s) * u), .25 * l * u * u * q.uniform(-.3, .6)]); hw = w * (1 - u ** 1.7) + .01; V += [p - [hw, 0, 0], p + [hw, 0, 0]]
        T += [t_ for j in range(3) for t_ in ([k + 2 * j, k + 2 * j + 1, k + 2 * j + 3], [k + 2 * j, k + 2 * j + 3, k + 2 * j + 2])]; M += [ID[cols[i % len(cols)]]] * 6
    T, M = np.array(T), np.array(M); return Mesh(np.array(V), np.vstack([T, T[:, ::-1]]), np.r_[M, M], "ring")
def weeds(pts, t=0., h=3.2, seed=0, wind=.3, n=9): """Clumps at (x, z) places, drawn back to front."""; return [Obj([tuft(x, z, h * (.8 + .5 * rnd(np.array([x * 1.3 + z]))[0]), seed + i, n, t, wind)], lw=.75, shade=.5) for i, (x, z) in enumerate(pts)]
def barrel(x, z, k=1., yaw=0., tilt=0.):
    """The water barrel on its trestle, with a brass tap in front."""
    b = lathe([(0, 0), (3.0, 0), (3.1, .1), (3.55, 1.8), (3.7, 3.4), (3.55, 5.0), (3.1, 6.7), (2.8, 6.7), (2.8, 6.3), (0, 6.3)], "barr", (0, 0, 0), "horn", 44); b.A = np.c_[np.arctan2(b.V[:, 0], b.V[:, 2]), b.V[:, 1]]
    def p(a): v = a[:, 1]; hoop = (np.abs(v - .9) < .28) | (np.abs(v - 2.4) < .22) | (np.abs(v - 4.4) < .22) | (np.abs(v - 5.9) < .28); st = np.abs(((a[:, 0] / (2 * np.pi) * 18) % 1) - .5) > .465; return np.where(hoop, ID["steel_d"], np.where(st, ID["barr_d"], ID["barr"]))
    b.paint = p; b.edges = [ID["steel_d"]]; o = [b] + [q for q in tap((0, 1.15, 3.2))]; stand = [box((0, -1.0, 0), (7.6, .8, 7.6), "bark")] + [box((sx * 3.1, -3.2, sz * 3.1), (.9, 4.2, .9), "bark_d") for sx in (-1, 1) for sz in (-1, 1)]; return put(o + stand, (x, G + 5.35 * k, z), euler(tilt, yaw, 0), k)
def tap(at, k=1.):
    o = [tube([(0, 0, 0), (0, 0, 1.3), (0, -.12, 1.75), (0, -.75, 1.95)], [.34, .34, .36, .30], "brassc", "horn", 14), tube([(0, .2, 1.1), (0, .95, 1.1)], [.20, .16], "brassc", "horn", 10), tube([(-.75, 1.0, 1.1), (.75, 1.0, 1.1)], [.19, .19], "brassc", "horn", 10), lathe([(0, -.1), (.55, -.1), (.55, .12), (0, .12)], "brass_d", (0, 0, 0), "horn", 18, R=rot(X, 90))]; return put(o, at, np.eye(3), k)
def drop(at, r=.3): m = lathe([(0, -1), (.55, -.84), (.86, -.4), (.82, .05), (.5, .55), (.2, 1.0), (0, 1.35)], "water", (0, 0, 0), "ring", 16); return moved(m, np.eye(3), at, r)
def discus(at, n=Z, k=1.): return put([lathe([(0, -.16), (.9, -.20), (1.25, -.05), (1.25, .05), (.9, .20), (0, .16)], "bark_d", (0, 0, 0), "horn", 30), lathe([(0, .19), (.45, .22), (.45, .16)], "brassc", (0, 0, 0), "ring", 20)], at, along(n), k)
def cup(at, k=1., up=Y): """The trophy: a big two-handled gold cup."""; o = [lathe([(0, 0), (1.5, 0), (1.5, .5), (1.15, .75), (.45, 1.1), (.32, 1.9), (.55, 2.25), (1.35, 2.9), (1.85, 4.1), (1.95, 5.6), (2.15, 5.75), (2.0, 5.9), (1.75, 5.7), (1.6, 4.3), (0, 3.2)], "sash", (0, 0, 0), "horn", 40)] + [tube(np.array([(s * 1.8, 5.1, 0), (s * 2.9, 5.3, 0), (s * 3.05, 4.2, 0), (s * 2.3, 3.35, 0), (s * 1.45, 3.1, 0)]), .22, "sash_d", "horn", 10) for s in (-1, 1)]; return put(o, at, along(up), k)
def medal(at, k=1., f=Z): """A gold medal hanging on a red ribbon."""; R = aim(f); m = lathe([(0, -.12), (.80, -.12), (.86, 0), (.80, .12), (.62, .12), (.60, .06), (0, .08)], "sash", (0, 0, 0), "horn", 30, R=rot(X, 90)); return put([m], at, R, k)
def tape(a, b, sag=.2, t=0., flut=.15): u = np.linspace(0, 1, 28); a, b = np.asarray(a, float), np.asarray(b, float); P = a + np.outer(u, b - a) - np.outer(sag * 4 * u * (1 - u), Y) + np.outer(flut * np.sin(u * 14 + t * 11), Z); V = np.vstack([P + [0, .34, 0], P - [0, .34, 0]]); T = [q for i in range(27) for q in ([i, i + 28, i + 1], [i + 1, i + 28, i + 29])]; T = np.array(T); return Mesh(V, np.vstack([T, T[:, ::-1]]), np.full(2 * len(T), ID["tapec"]), "ring")
def ribbon(P, w=.34, n=None, col="tapec"): P = catmull(np.asarray(P, float), 6); k = len(P); n = np.asarray(n if n is not None else Y, float); V = np.vstack([P + n * w, P - n * w]); T = np.array([q for i in range(k - 1) for q in ([i, i + k, i + 1], [i + 1, i + k, i + k + 1])]); return Mesh(V, np.vstack([T, T[:, ::-1]]), np.full(2 * len(T), ID[col]), "ring")
def post(x, z, h=17., col="tapec"): return [tube([(x, G, z), (x, G + h, z)], .42, col, "horn", 12), blob((x, G + h + .5, z), .75, "scarlet", 0, 14, 0)]
def ghostm(at, t=0., k=1., seed=0, face=1.):
    """Someone in Hicks's head: a sheet with holes for eyes."""
    n = 34; th = np.linspace(0, 2 * np.pi, n, endpoint=False); V, Q = [], []; prof = [(.02, 8.), (1.1, 7.75), (1.75, 7.0), (1.95, 5.9), (1.8, 4.9), (2.15, 3.6), (2.5, 2.2), (2.9, .9), (3.1, 0)]
    for r, y in prof: s = np.clip(1 - y / 6, 0, 1); rr = r * (1 + .10 * s * np.sin(th * 6 + t * 5 + seed)); V.append(np.c_[np.sin(th) * rr + .5 * s * math.sin(t * 3 + seed + y * .4), y + .45 * s * np.sin(th * 6 + t * 5 + seed), np.cos(th) * rr - 1.1 * s])
    m = len(prof); Q = [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(m - 1) for i in range(n)]; V = np.vstack(V); b = Mesh(V, tris(Q), np.full(2 * len(Q), ID["ghost"]), "horn"); b.A = np.vstack([np.c_[np.sin(th) * r, np.full(n, y), np.cos(th) * r] for r, y in prof])
    def p(a): x, y, z = a.T; e = ((np.abs(x) - .68) / .36) ** 2 + ((y - 6.35) / .62) ** 2 < 1; mo = (x / .48) ** 2 + ((y - 4.75) / (.35 + .45 * face)) ** 2 < 1; return np.where((e | mo) & (z > 0), ID["ink_b"], np.where(y < .7, ID["ghost_d"], ID["ghost"]))
    b.paint = p; b.edges = [ID["ink_b"], ID["ghost_d"]]; o = [b] + [tube([(s * 1.6, 5.0, .5), (s * 2.9, 5.4 + .4 * math.sin(t * 4 + s), 1.6), (s * 3.6, 6.4 + .5 * math.sin(t * 4 + s), 2.1), (s * 3.8, 6.9 + .5 * math.sin(t * 4 + s), 2.0)], [.7, .62, .42, .16], "ghost", "horn", 12) for s in (-1, 1)]; return put(o, at, np.eye(3), k)

# ---------------------------------------------------------------- the motor car
WHL = [(s * 6.6, 3.1, z) for z in (9.8, -9.2) for s in (1, -1)]
def car(x=0., z=0., yaw=0., dist=0., rock=0., pitch=0., bonnet=0., steer=0., y=0.):
    """A 1904 roadster. Seats at SEAT_L and SEAT_R; use car_at() to find a point on it."""
    R0, at = euler(0, yaw, 0), np.array([x, G + y, z]); R = R0 @ euler(pitch, 0, rock); o = []; body_ = []
    for i, (wx, wy, wz) in enumerate(WHL):
        th = np.linspace(0, 2 * np.pi, 41); q = [tube(np.c_[np.zeros(41), 2.75 * np.sin(th), 2.75 * np.cos(th)], .42, "tyre", "horn", 10, cap=False), tube(np.c_[np.zeros(41), 2.25 * np.sin(th), 2.25 * np.cos(th)], .20, "sash", "ring", 8, cap=False), lathe([(0, -.7), (.62, -.7), (.62, .7), (0, .8)], "brassc", (0, 0, 0), "horn", 16, R=rot(Z, 90))] + [tube([(0, 0, 0), (0, 2.2 * math.sin(a), 2.2 * math.cos(a))], .13, "sash", "ring", 6) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)]; o += put(q, np.array([wx, wy, wz]), euler(0, steer if wz > 0 else 0, 0) @ rot(X, math.degrees(dist / 3.1)))
    b = body_; b += [box((0, 3.9, 0), (10.6, .9, 27.), "carr_d"), box((0, 6.3, 7.6), (8.2, 4.4, 9.6), "carr", taper=.92), box((0, 6.2, 12.75), (7.6, 4.4, .8), "brassc"), box((0, 6.2, 13.2), (6.2, 3.3, .3), "gunm"), box((0, 7.4, 2.3), (9.6, 6.2, .9), "carr_d", rot(X, -12))]
    b += [box((0, 6.2, -5.6), (10.8, 4.0, 9.6), "carr"), box((0, 10.4, -9.9), (10.6, 5.2, 1.6), "seatc", rot(X, -8)), box((0, 8.4, -6.2), (9.8, 1.0, 6.4), "seatc")] + [box((s * 5.1, 9.2, -7.2), (.9, 2.4, 6.2), "carr") for s in (-1, 1)]
    for s in (-1, 1):
        for zc in (9.8, -9.2): th = np.radians(np.linspace(18, 165, 9)); b.append(tube(np.c_[np.full(9, s * 6.6), 3.1 + 3.75 * np.sin(th), zc + 3.75 * np.cos(th)], .95, "carr_d", "horn", 12, flat=.18))
        b += [box((s * 6.3, 2.9, .2), (2.2, .4, 9.), "carr_d"), lathe([(0, -.9), (.5, -.85), (1.05, .3), (1.1, .7), (.85, .7), (0, .55)], "brassc", (0, 0, 0), "horn", 22, R=rot(X, 90))]; b[-1].V = b[-1].V + [s * 3.7, 8.7, 13.6]
    th = np.linspace(0, 2 * np.pi, 33); w = [tube(np.c_[1.75 * np.cos(th), 1.75 * np.sin(th), np.zeros(33)], .17, "grip_", "horn", 8, cap=False), tube([(0, 0, 0), (0, 0, 4.6)], .16, "brassc", "ring", 8)] + [tube([(0, 0, 0), (1.7 * math.cos(a), 1.7 * math.sin(a), 0)], .11, "brassc", "ring", 6) for a in (0, 2.09, 4.19)]; b += put(w, WHEELP, rot(X, 42) @ rot(Z, steer * 2))
    b += [tube([(0, 2.6, 9.8), (0, 2.6, 9.9)], .1, "gunm", "ring", 5), tube([(-6.6, 3.1, 9.8), (6.6, 3.1, 9.8)], .28, "gunm", "horn", 8), tube([(-6.6, 3.1, -9.2), (6.6, 3.1, -9.2)], .28, "gunm", "horn", 8), tube([(5.9, 8.6, 1.2), (6.4, 9.6, 1.8), (6.4, 10.2, 3.2)], [.5, .22, .22], "brassc", "horn", 10), lathe([(.2, -.6), (.3, .2), (.95, 1.1), (.75, 1.1), (0, .2)], "brassc", (0, 0, 0), "horn", 18, R=rot(X, 90))]; b[-1].V = b[-1].V + [6.4, 10.2, 3.7]
    if bonnet > 0: b.append(box(np.array([0, 8.6, 3.]) + rot(X, -58 * bonnet) @ np.array([0, .3, 4.7]), (8., .35, 9.4), "carr", rot(X, -58 * bonnet))); b.append(box((0, 7.4, 7.6), (5.4, 2.8, 6.8), "gunm"))
    o = put(o, at, R0) + put(b, at, R); return o
WHEELP = np.array([2.5, 11.6, -.6]); SEAT_L, SEAT_R = np.array([2.5, 8.9, -6.6]), np.array([-2.5, 8.9, -6.6])
def car_at(p, x=0., z=0., yaw=0., rock=0., pitch=0., y=0.): return np.array([x, G + y, z]) + euler(0, yaw, 0) @ euler(pitch, 0, rock) @ np.asarray(p, float)
def smoke(at, t, n=9, rate=6., v=(0, 9, -3), r=1.8, col="smokec", seed=0, life=1.3, grow=2.2, lw=.8):
    """Round puffs that swell and drift, each a drawn thing."""
    o = []
    for i in range(int(t * rate) + 1):
        u = t - i / rate
        if not 0 <= u < life: continue
        q = np.random.default_rng(seed + i); k = u / life; s = r * (.35 + grow * k) * (1 - max(0, k - .72) / .28) ** .6
        if s > .08: o.append(Obj([blob(np.asarray(at, float) + (np.asarray(v, float) + q.normal(0, 1.4, 3)) * u, s, col, seed + i, 18, .14)], lw=lw, shadow=False))
    return o
