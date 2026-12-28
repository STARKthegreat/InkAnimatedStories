"""A miniature Aegean stage. Units are decimetres, Y up."""

import math, numpy as np, cv2
from math import sin, cos, pi
from inkedkit.ink3d import raster
from numba import njit

G = -8.33


def rgb(h):
    return np.array(list(bytes.fromhex(h))[::-1], float)


def rz(t):
    return np.array([[cos(t), -sin(t), 0], [sin(t), cos(t), 0], [0, 0, 1]])


def ry(t):
    return np.array([[cos(t), 0, sin(t)], [0, 1, 0], [-sin(t), 0, cos(t)]])


cube = np.array([[x, y, z] for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)])
faces = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def tris(f):
    return np.vstack((f[:, [0, 1, 2]], f[:, [0, 2, 3]]))


ct = tris(faces)


def rings(m, n):
    i = np.arange(n * (m - 1))
    j = i + 1 - (i % n == n - 1) * n
    return tris(np.stack([i, j, j + n, i + n], 1))


def unit(n):
    q = np.arange(n) * 2 * pi / n
    return np.c_[np.cos(q), np.sin(q)]


class Set:
    def __init__(self):
        self.parts = []

    def add(self, v, t, c):
        self.parts.append((np.asarray(v, float), np.asarray(t, int), c))

    def put(self, obj, p=(0, 0, 0), scale=1, R=None):
        for v, f, c in obj.parts:
            a = v * scale
            self.add((a @ R.T if R is not None else a) + p, f, c)

    def box(self, p, d, c, R=None):
        a = cube * d
        self.add((a @ R.T if R is not None else a) + p, ct, c)

    def oval(self, p, d, c, R=None, n=12):
        u = unit(n)
        t = np.linspace(-pi / 2, pi / 2, 9)
        a = np.array([[x * cos(q), sin(q), z * cos(q)] for q in t for x, z in u]) * d
        self.add((a @ R.T if R is not None else a) + p, rings(len(t), n), c)

    def pole(self, a, b, r, c, n=10):
        a, b = np.array(a), np.array(b)
        v = b - a
        v = v / max(1e-8, np.linalg.norm(v))
        h = np.cross(v, [0, 1, 0] if abs(v[1]) < 0.9 else [1, 0, 0])
        h /= np.linalg.norm(h)
        q = unit(n) @ np.array([h, np.cross(v, h)])
        r, s = np.broadcast_to(r, (2,))
        self.add(np.vstack([np.tile(a, (n, 1)), a + q * r, b + q * s, np.tile(b, (n, 1))]), rings(4, n), c)

    def beam(self, a, b, w, c):
        v = np.subtract(b, a)
        l = np.linalg.norm(v)
        v = v / l
        u = np.cross(v, [0, 0, 1] if abs(v[2]) < 0.9 else [1, 0, 0])
        u /= np.linalg.norm(u)
        self.box(np.add(a, b) / 2, (l, w, w), c, np.array([v, u, np.cross(v, u)]).T)

    def draw(self, cam, t, night=False, sea=False, soft=False, front=False):
        w, h = 720, 1280
        z = np.full((h, w), 1e6)
        ids = np.full((h, w), -1, np.int64)
        if self.parts:
            vs, ts, cs = zip(*self.parts)
            v = np.vstack(vs)
            tri = np.vstack([a + b for a, b in zip(ts, np.cumsum([0] + [len(q) for q in vs]))])
            p = cam.proj(v)
            p[:, :2] *= w / 1080
            raster(p, tri, 0.15, z, ids, 0)
            a, b, d = v[tri].transpose(1, 0, 2)
            norm = np.cross(b - a, d - a)
            norm /= np.maximum(1e-7, np.linalg.norm(norm, axis=1)[:, None])
            norm *= np.sign(((cam.pos - a) * norm).sum(1))[:, None]
            light = norm @ np.array([-0.64, 0.68, 0.36])
            tint = np.where(light > 0.23, 1.04, np.where(light > -0.22, 0.88, 0.68))
            labels = np.repeat(np.arange(len(cs)), [len(q) for q in ts])
            colors = np.array([rgb(c) for c in cs])[labels] * tint[:, None]
            if night:
                colors *= np.where((colors[:, 2] > 186)[:, None], [0.71, 0.81, 1.13], [0.91, 0.56, 0.65])
        else:
            labels = np.zeros(1, int)
            colors = np.zeros((1, 3))
        im = paint(ids, z, labels, colors, cam.R, cam.pos, cam.f * w / 1080, t, night, sea)
        if soft:
            im = cv2.GaussianBlur(im, (9, 9), 2.3)
        im = cv2.resize(im, (1080, 1920))
        if front:
            return im, cv2.resize((ids >= 0).astype(np.float32), (1080, 1920))[:, :, None]
        return im


@njit(cache=True)
def paint(ids, z, labels, colors, R, pos, f, t, night, sea):
    h, w = ids.shape
    im = np.empty((h, w, 3), np.float32)
    for j in range(h):
        for i in range(w):
            q = ids[j, i]
            if q >= 0:
                b, g, r = colors[q]
                edge = False
                for x, y in (
                    (max(0, i - 1), j),
                    (i, max(0, j - 1)),
                    (min(w - 1, i + 1), j),
                    (i, min(h - 1, j + 1)),
                ):
                    m = ids[y, x]
                    if m != q and (
                        m < 0
                        or labels[m] != labels[q]
                        or abs(z[y, x] - z[j, i]) > 1.2
                        or abs(colors[m, 2] - r) > 48
                    ):
                        edge = True
                if edge:
                    b, g, r = 34.0, 20.0, 32.0
                haze = min(0.5, max(0.0, (z[j, i] - 48) / 245))
                b += haze * (115 - b)
                g += haze * ((63 if night else 141) - g)
                r += haze * ((77 if night else 240) - r)
            else:
                u = (i - w / 2) / f
                v = (h / 2 - j) / f
                dy = u * R[0, 1] + v * R[1, 1] + R[2, 1]
                if dy < -0.0001 and pos[1] > G:
                    k = (G - pos[1]) / dy
                    X = pos[0] + k * (u * R[0, 0] + v * R[1, 0] + R[2, 0])
                    Z = pos[2] + k * (u * R[0, 2] + v * R[1, 2] + R[2, 2])
                    wave = sin(Z * 1.7 + sin(0.37 * X + t * 2) + t * 3) + 0.5 * sin(Z * 4 + 0.3 * X - t * 2)
                    if sea or Z < -80 + sin(X * 0.36 + t):
                        b, g, r = 157.0, 122.0, 60.0
                        if wave > 1.2 or (not sea and Z > -82):
                            b, g, r = 195.0, 205.0, 224.0
                        elif wave < -0.95:
                            b, g, r = 117.0, 74.0, 38.0
                    else:
                        a = sin(0.36 * X + 0.74 * Z) + sin(0.65 * Z) + 0.3 * sin(2 * X + 5 * Z)
                        b, g, r = 119.0 + a * 6, 175.0 + a * 6, 231.0 + a * 5
                        if night:
                            b, g, r = 82.0 + a * 3, 57.0 + a * 6, 114.0 + a * 9
                else:
                    a = min(1.0, max(0.0, dy * 1.65))
                    b, g, r = 145.0 + 14 * a, 189.0 - 83 * a, 255.0 - 102 * a
                    if night:
                        b, g, r = 113.0 - 32 * a, 60.0 - 30 * a, 113.0 - 87 * a
                    if (u + 0.14) ** 2 + (dy - 0.20) ** 2 < 0.003:
                        b, g, r = 192.0, 238.0, 255.0
            im[j, i, 0] = min(255.0, b) / 255
            im[j, i, 1] = min(255.0, g) / 255
            im[j, i, 2] = min(255.0, r) / 255
    return im


def city(s, t, z=-34):
    for k in range(-6, 7):
        x = k * 11
        if k == 0:
            continue
        ht = 32 if abs(k) == 1 else 23 + 2 * sin(k * 4)
        s.box((x, G + ht / 2, z), (11, ht, 8), "db8954")
        for y in np.arange(G + 2, ht + G, 4):
            s.box((x, y, z + 4), (10.94, 0.12, 0.09), "9c503c")
            s.box((x + 2 * sin(y), y - 2, z + 4), (0.11, 4, 0.09), "9c503c")
        for d in (-4, 0, 4):
            s.box((x + d, G + ht + 1, z), (2, 2.2, 8), "f1b670")
            s.box((x + d, G + ht - 4, z + 4), (0.7, 2.6, 0.3), "412032")
        s.box((x, G + ht - 1, z), (11.3, 1, 8.7), "f0b468")
        if abs(k) == 1:
            s.pole((x, G + ht, z), (x, G + ht + 10, z), 0.16, "70372c")
            for j in range(8):
                s.box(
                    (
                        x + j + 0.5,
                        G + ht + 8 - 0.1 * j + 0.4 * sin(j * 0.72 - t * 6),
                        z + sin(j * 0.6 - t * 5),
                    ),
                    (1.1, 3 - 0.17 * j, 1.1),
                    "be2c26",
                )
    s.box((0, 14, z), (11, 5, 8), "dda368")
    s.box((0, 1, z - 1), (11, 21, 1), "52232a")
    for i in range(-4, 5):
        s.box((i * 1.2, 1, z), (1.14, 20, 0.4), "984327")
    for y in (-6, 3, 10):
        s.box((0, y, z + 1), (11, 0.65, 0.5), "502831")


def fire(s, t, x, z, h):
    for j in range(9):
        f = (j * 0.38 + t * 1.38) % 1
        w = h * (1 - f) * 0.18
        s.oval(
            (x + h * 0.13 * sin(j * 4 + f * 3), G + h * f, z + j * 0.14),
            (w, w * 2.2, w),
            "ffbe34" if j % 2 else "ed4820",
            rz(0.32 * sin(j + 4 * t)),
            7,
        )
    for j in range(10):
        f = (j * 0.42 + t * 0.5) % 1
        s.oval((x + h * 0.27 * sin(j + f * 2), G + h * (0.5 + f), z + 1), (0.1, 0.24, 0.12), "ffe380", n=5)


def hall(s, t):
    s.box((0, 6, -23), (80, 44, 1), "8f3942")
    for x in range(-24, 25, 8):
        s.pole((x, G, -19), (x, 26, -19), 1.5, "f7cc91", 12)
        for y in (-7, 16, 18):
            s.box((x, y, -19), (4, 1.2, 4), "eaae39")
        s.pole((x + 4, 1, -20), (x + 4, 6, -20), 0.3, "472633")
        s.oval((x + 4, 7, -20), (1, 1.9 + 0.3 * sin(t * 11), 1), "ffc64e")
        s.oval((x + 4, 6.8, -19.3), (0.6, 1, 0.5), "fff2af")


def horse(s, t, x=0, z=-10, scale=1, turn=0, travel=0, door=0):
    a = Set()
    for side in (-1, 1):
        for d in (-9, 9):
            a.box((d, 10, side * 4), (3.3, 14, 2.3), "ab5629")
            for h in (6, 13):
                a.box((d, h, side * 4), (3.55, 0.9, 2.5), "502938")
            a.pole((d, 3, side * 6), (d, 3, side * 7), 3, "743626", 24)
            for j in range(4):
                a.box((d, 3, side * 7.1), (5.2, 0.5, 0.32), "ecab51", rz(j * pi / 4 - travel / 3))
            a.pole((d, 3, side * 7), (d, 3, side * 7.6), 0.85, "efbc5d")
    a.box((0, 4, 0), (29, 2, 12), "763d28")
    a.box((0, 15, 0), (27, 3, 12), "864422")
    a.box((0, 21, -5.9), (26, 13, 1), "824027")
    for j in range(8):
        y = 15 + j * 1.7
        w = 13 + 1.4 * sin(j * pi / 7)
        c = ["d98539", "e39b45", "cb7632"][j % 3]
        a.box((0, y, 0), (2 * w, 1.68, 11.6), "442127")
        for d in (-1, 1):
            a.box((d * (w + 4) * 0.5, y, 6), (w - 4, 1.65, 0.8), c)
            a.pole((d * (w - 1), y, 6.4), (d * (w - 1), y, 6.62), 0.23, "522532")
            a.box((d * 8, y + 0.28, 6.415), (3 + sin(j), 0.052, 0.05), "9f4729")
        if j >= 6:
            a.box((0, y, 6), (8, 1.65, 0.8), c)
        else:
            q = door * 1.68
            a.box((-4 + 4 * cos(q), y, 6 + 4 * sin(q)), (8, 1.65, 0.8), c, ry(-q))
    for x1 in (-9, 9):
        a.box((x1, 21, 6.55), (1.12, 14, 0.48), "74342c")
    a.box((0, 28, 0), (26, 1, 12), "ac5129")
    for j in range(8):
        a.box((10 + j * 0.63, 28 + j * 1.62, 0), (9 - j * 0.33, 1.65, 7), "d58436" if j % 2 else "b9622c")
        a.box((5 + j * 0.73, 29 + j * 1.6, 0), (3, 1.4, 7.1), "762731", rz(-0.42))
    a.box((17.6, 40, 0), (13, 6.7, 7.6), "edaa56", rz(-0.32))
    a.box((23, 38, 0), (4, 5.5, 7.9), "a34f30", rz(-0.32))
    for sign in (-1, 1):
        a.pole((14, 42, sign * 2.5), (13, 47, sign * 3), [1.6, 0.12], "cf7334")
        for r, c, zz in [
            (1.8, "40202a", 3.85),
            (1.45, "fff1af", 4.05),
            (0.86, "301725", 4.25),
            (0.26, "fff9db", 4.45),
        ]:
            a.oval((16 + (r < 1) * 0.32, 40.6 + (r < 0.35) * 0.26, sign * zz), (r, r, 0.23), c)
        a.box((20, 39, sign * 4), (1.05, 7, 0.29), "98252a", rz(-0.32))
        a.oval((23.5, 38.3, sign * 4), (0.68, 0.48, 0.19), "402126")
    for j in range(5):
        a.beam((-13, 26, j - 2), (-18, 20, j - 2), 1.4, "853628")
        a.beam((-18, 20, j - 2), (-20 + sin(t * 3 + j * 0.3), 12, j - 2), 1.3, "853628")
    s.put(a, (x, G, z), scale, ry(turn))


def portrait_set(n, t, u, cam):
    s = Set()
    if n in (26, 29):
        hall(s, t)
    elif n == 27:
        city(s, t, -35)
        for j in range(-6, 7):
            fire(s, t, j * 7 + ((t * 11) % 7), -13, 15 + 6 * cos(j))
    elif n in (4, 14):
        city(s, t, -61)
    else:
        horse(s, t, 5, -24, 1, -0.22, door=float(n >= 22))
    return s.draw(cam, t, night=n == 27, soft=True)


def ship(s, t, x, z, heading, size=1):
    a = Set()
    for i in range(-8, 9):
        h = (i / 8) ** 4
        a.box((2 * i, 1.1 + 3 * h, 0), (2.2, 3.9, 10 - 8 * h), "ac4925" if i % 2 else "c65e30")
        a.box((2 * i, 3 + 3 * h, 0), (2.2, 0.5, 10.25 - 8 * h), "f6bf52")
        if abs(i) < 6:
            a.beam((2 * i, 2, 3), (2 * i - 2 * sin(t * 5), -0.6, 8 + cos(t * 5)), 0.24, "712a20")
    for j in (-1, 1):
        a.beam((j * 16, 4, 0), (j * 19, 10, 0), 1.1, "854329")
        a.oval((j * 19, 10, 0), (1, 1, 1), "efb344")
    a.pole((0, 2, 0), (0, 25, 0), 0.48, "8f482c")
    a.beam((-11, 21, 0), (11, 21, 0), 0.48, "6d3228")
    for i in range(-10, 11):
        vs = []
        for j in range(12):
            q = j / 11
            for d in [-0.51, 0.51]:
                vs.append(
                    [
                        i + d,
                        21 - 14 * q + 0.008 * i * i,
                        0.65 + (3 + 0.48 * sin(4 * t + i * 0.3)) * sin(pi * q),
                    ]
                )
        a.add(
            vs,
            tris(np.array([[j, j + 1, j + 3, j + 2] for j in range(0, 22, 2)])),
            "c43529" if (i + 1) % 5 < 2 else "ffebbb",
        )
    for j in (-1, 1):
        a.beam((j * 17, 5, 0), (0, 24, 0), 0.13, "6a3429")
    a.box((2, 24, 0), (4, 1.6, 0.3), "c82b22", rz(0.08 * sin(7 * t)))
    s.put(a, (x, G + 0.37 * sin(t * 4), z), size, ry(heading) @ rz(0.055 * sin(t * 3)))


def temple(s, x, y, z, size=1):
    a = Set()
    for j in range(3):
        a.box((0, j * 0.7, 0), (17 - j, 0.72, 12 - j), "f9d4a0")
    for j in range(-2, 3):
        for k in (-1, 1):
            a.pole((3 * j, 1, k * 4), (3 * j, 10, k * 4), (0.94, 0.71), "fff0c7")
            a.box((3 * j, 9.7, k * 4), (2, 1, 2), "edab61")
    a.box((0, 10.6, 0), (16, 1.3, 11), "fff2cb")
    for j in (-1, 1):
        a.box((4 * j, 12.9, 0), (9, 0.8, 12), "ba4328", rz(-0.4 * j))
    a.add([(-8, 11, 5), (8, 11, 5), (0, 14.4, 5)], [[0, 1, 2]], "f4ae62")
    a.oval((0, 12.4, 5.15), (0.88, 0.88, 0.2), "ffedab")
    s.put(a, (x, y, z), size, ry(0.24))


def puff(s, x, y, z, u):
    if 0 < u < 1:
        for j in range(13):
            r = sin(pi * u) * (1.8 + cos(j))
            s.oval(
                (x + 7 * cos(j * 5) * u, y + 7 * sin(j * 5) * u + u * 3, z + j * 0.18),
                (r, r, r),
                "ffe6b5",
                n=7,
            )


def legend(s, n, t, u):
    if n == 28 or n == 30:
        arrive = max(0, min(1, (u - 0.35) * 1.8)) if n == 28 else 1
        if n == 28:
            ship(s, t, -4 + 9 * u, -10 - 29 * u, 0.91, 0.57)
            for j in range(int(19 * u)):
                s.oval((-5 + j * 0.5, G + 0.12, -4 - j * 1.6), (0.36, 0.11, 0.36), "fff2a8")
        for j in range(-3, 4):
            x = j * 13
            z = -72 + 4 * cos(j * 2)
            y = G + 9 + 3 * cos(4 * j)
            s.oval((x, G - 2, z), (17, y - G + 2, 18), "b38a47", n=18)
            vanish = (u - 0.2 - abs(j) * 0.08) * 2 if n == 30 else -1
            if vanish < 0.15:
                temple(s, x, y - 0.6, z, 1 if j == 0 else 0.62)
            puff(s, x, y + 4, z + 5, vanish)
    if n == 32:
        for j, (word, cue) in enumerate([("VENI VIDI VICI", 0.126), ("IVLIVS", 0.95), ("AVGVSTVS", 1.61)]):
            h = 8 - 6 * j
            f = max(t - cue, 0)
            tablet = Set()
            tablet.box((0, 0, 0), (14, 4.6, 1.5), "e6c198")
            for k in (-1, 1):
                tablet.box((0, k * 1.89, 0.77), (13.5, 0.13, 0.12), "99653c")
            glyphs = {
                "V": "062946",
                "E": "4000064646 0343",
                "N": "06004640",
                "I": "0040 2026 0646",
                "D": "06003041553606",
                "C": "40010646",
                "L": "000646",
                "S": "400003434606",
                "A": "06204046 0343",
                "G": "400006464323",
                "T": "0040 2026",
                "U": "00064640",
            }
            glyphs.update(V="002640", A="062046 1333", E="40000646 0333", D="06003041453606")
            sc = 11.7 / (len(word) * 6)
            for i, ch in enumerate(word):
                for run in glyphs.get(ch, "").split():
                    pts = [
                        ((i * 6 + int(x) + 1) * sc - 5.85, (3 - int(y)) * 0.36, 0.82)
                        for x, y in zip(run[::2], run[1::2])
                    ]
                    for a, b in zip(pts, pts[1:]):
                        tablet.beam(a, b, 0.115, "4a2530")
            if f < 0.12:
                s.put(tablet, (0, h, 0))
            elif f < 1:
                for k in range(9):
                    s.box(
                        (
                            (k - 4) * (1.56 + f),
                            h - 29 * (f - 0.1) ** 2 * (1 + 0.2 * cos(k)),
                            k * 0.21 + 3 * f,
                        ),
                        (1.45, 4.45, 1.4),
                        "d6aa79",
                        rz(sin(k * 7) * f * 5),
                    )
                puff(s, 0, h, 4, f * 2)


def snake(s, t, sign, reach, up, bonk):
    # A travelling S curve, narrowing at the throat and swelling into the jaw.
    a = Set()
    p = []
    for j in range(34):
        f = j / 33
        p.append(
            [
                14
                - 9 * f
                + 3 * sin(2 * pi * f + t * 3) * sin(pi * f)
                + 4 * (1 - reach) * f
                - 1.7 * reach * f,
                G - 2 + up * (22 * f + 3 * sin(pi * f)) - 3 * reach * f + bonk * 2 * f,
                -15 + 15 * f + 1.8 * sin(3 * pi * f + t * 5) * sin(pi * f),
            ]
        )
    p = np.array(p)
    p[:, 0] += max(0, 1 - up) * 4
    for j in range(33):
        r = 2.3 - 0.98 * j / 33
        a.pole(p[j], p[j + 1], (r, r - 0.03), "20686b" if j % 5 else "e39c30", 12)
        a.pole(p[j] + [0, 0, 0.78 * r], p[j + 1] + [0, 0, 0.78 * r], r * 0.42, "edb953", 8)
    head = Set()
    head.oval((-0.8, 0.4, 0), (2.9, 1.52, 1.86), "237873")
    head.oval((-2.35, 0.03, 0), (1.75, 0.85, 1.57), "398d7a")
    head.oval((-1.9, -0.62, 0), (2.07, 0.35, 1.38), "6c1821")
    jaw = 1.05 + 0.4 * sin(t * 8)
    head.oval((-1.6, -jaw, 0), (2.48, 0.46, 1.35), "efaf49", rz(0.24))
    for d in (-1, 1):
        head.pole((-3.32, -0.36, d * 0.91), (-3.2, -1.73, d * 0.84), (0.29, 0.01), "fff0c6")
        head.oval((-1.45, 0.87, d * 1.57), (0.82, 0.71, 0.31), "ffce42")
        head.oval((-1.68, 0.92, d * 1.83), (0.16, 0.58, 0.14), "21152c")
        head.oval((-1.8, 1.13, d * 1.94), (0.11, 0.11, 0.1), "fffedd")
        head.beam((-2.33, 1.26, d * 1.74), (-0.47, 1.86, d * 1.62), 0.24, "133449")
    a.put(head, p[-1], 1, rz(0.2 * reach - 0.38 * bonk))
    s.put(a, scale=(sign, 1, 1))
    return p[14]*[sign,1,1]


def soldier(s, x, z, y, scale, t, turn=0, greek=False):
    a = Set()
    # Articulated distant guards, with crests and shields.
    skin = "dc8058"
    cloth = "8c2927" if greek else "244b82"
    a.pole((0, -1, 0), (0, 4.9, 0), (2.2, 2.6), cloth)
    a.pole((0, -2, 0), (0, 0.5, 0), (2.9, 2.1), "ad622e")
    a.pole((0, 4.4, 0), (0, 5.7, 0), 1.04, skin)
    a.pole((0, 0.08, 0), (0, 0.58, 0), 2.48, "462135")
    a.pole((0, 4.33, 0), (0, 4.68, 0), 2.64, "f6bb50")
    for i in range(-2, 3):
        a.box((i * 0.9, -1, 2.43 - 0.16 * i * i), (0.78, 2, 0.23), "a84629", rz(i * 0.13))
    a.oval((0, 6.2, 0), (1.72, 2.22, 1.61), skin)
    a.oval((0, 7.35, 0), (1.95, 1.42, 1.9), "edb34d")
    a.oval((0, 8.8, 0), (0.52, 0.88, 2), "c72f25")
    for i in (-1, 1):
        a.oval((i * 0.64, 6.31, 1.48), (0.42, 0.38, 0.17), "fff1c8")
        a.oval((i * 0.64 + 0.11 * sin(t * 3), 6.31, 1.63), (0.19, 0.27, 0.12), "28172a")
        a.oval((i * 1.54, 5.9, 0.6), (0.3, 0.56, 0.41), skin)
        a.box((i * 0.68, 6.77, 1.59), (0.86, 0.13, 0.09), "412224", rz(i * 0.21))
        a.oval((i * 2.02, 4.35, 0), (1.11, 0.88, 1.37), "dd8b31")
        k = sin(t * 7) * i
        a.pole((i, -1, 0), (1.2 * i, -4.7, 0.85 * k), 0.81, skin)
        a.pole((1.2 * i, -4.7, 0.85 * k), (i * 1.46, -7.84, 1.7 * k), 0.61, skin)
        a.oval((i * 1.46, -7.84, 1.7 * k + 0.46), (0.75, 0.49, 1.31), "502835")
        a.pole((2 * i, 4.2, 0), (3.6 * i, 1.8 + k, 0), 0.72, skin)
        a.pole((3.6 * i, 1.8 + k, 0), (3.4 * i, 3 + 2 * k, 1.8), 0.59, skin)
    a.oval((0, 6, 1.7), (0.27, 0.45, 0.3), "c86342")
    a.oval((0, 5.39, 1.49), (0.51, 0.16, 0.2), "552833")
    a.oval((2.7, 2, 2.24), (2.64, 2.64, 0.42), "6b2c23")
    a.oval((2.7, 2, 2.3), (2.4, 2.4, 0.51), "dd8537")
    a.oval((2.7, 2, 2.76), (0.86, 0.86, 0.23), "ffe298")
    a.pole((-3.4, -7.9, 1.8), (-3.4, 9.6, 1.8), 0.15, "693727")
    a.pole((-3.4, 9.6, 1.8), (-3.4, 11.5, 1.8), (0.49, 0.01), "c4c0b6")
    s.put(a, (x, y, z), scale, rz(turn) @ ry(0.48 * sin(t * 2)))
