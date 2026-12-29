"""Paris, 1925. V5 miniature stage and ink pass."""

import sys, os
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [
    str(root.parents[1] / "inked-kit"),
    str(root.parent / "how-one-priest-cancelled-the-roman-empire/v5"),
]
from world import Set, ry, rz, np, cv2, pi, sin, cos
from inkedkit.ink3d import Cam
from finish5 import stock, print_frame
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import bisect

cv2.setNumThreads(1)
ink = "271c2b"
wood = "854029"
gold = "efab45"
light = "ffdf94"
cream = "fff0cf"
red = "ab2736"
teal = "205055"
green = "77ad86"


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def rx(q):
    return np.array([[1, 0, 0], [0, cos(q), -sin(q)], [0, sin(q), cos(q)]])


def box(s, x, y, z, w, h, d, c, r=0):
    s.box((x, y, z), (w, h, d), c, rz(r))


def egg(s, x, y, z, w, h, d, c, r=0):
    s.oval((x, y, z), (w, h, d), c, rz(r))


def rod(s, a, b, r, c):
    s.pole(a, b, r, c, 8)


def room(s):
    box(s, 0, 0, -11, 70, 44, 1, "286063")
    for i in range(-12, 13):
        box(s, i * 2, 0, -10, 0.09, 30, 0.3, "43817a")
        for y in (-5, 0, 5, 10):
            box(s, i * 2, y, -9.8, 0.55, 0.55, 0.18, "b58a4d", 0.785)
    for y in (-4, -3.5, 9, 10):
        box(s, 0, y, -9, 62, 0.25, 0.6, gold)
    for i in [-1, 1]:
        for j in range(7):
            egg(s, i * (7 + j * 0.7), 4, -7, 0.7, 16, 0.69, [red, "792132"][j % 2], i * 0.14)
        egg(s, i * 4, 4, -6, 1, 1.25, 0.8, light)
        for y in (2.8, 5.2):
            box(s, i * 4, y, -6, 1.6, 0.22, 1.3, gold)


def tower(s, x, y, z, k):
    a = Set()
    for side in range(4):
        b = Set()
        for sign in (-1, 1):
            for j in range(18):

                def pt(h, d):
                    w = 0.14 + 3.2 * (1 - h / 18) ** 3 + 0.025 * (18 - h)
                    return (sign * (w + d * (0.13 + 0.042 * (18 - h))), h, w)

                for d in (-0.5, 0.5):
                    b.beam(pt(j, d), pt(j + 1, d), 0.112, ink)
                    b.beam(pt(j, d), pt(j + 1, -d), 0.063, wood)
                b.beam(pt(j, -0.5), pt(j, 0.5), 0.09, gold)
        for j in range(21):

            def arc(q):
                return (3.45 * cos(q * pi / 21), 3.3 * sin(pi * q / 21), 2.9)

            b.beam(arc(j), arc(j + 1), 0.21, ink)
        a.put(b, R=ry(side * pi / 2))
    for h, w in [(3.6, 6), (7, 3.3), (17.6, 1.3)]:
        box(a, 0, h, 0, w, 0.4, w, ink)
        box(a, 0, h + 0.21, 0, w, 0.08, w, gold)
    rod(a, (0, 18, 0), (0, 19, 0), 0.065, ink)
    s.put(a, (x, y, z), k, ry(0.23))


def street(s, t):
    for j in range(-6, 7):
        x = j * 4.6
        h = 8 + sin(25 * j) * 2
        box(s, x, -9, -16, 4.56, h * 2, 4, "e8a86c" if j % 2 else "fac785")
        box(s, x, h - 8.4, -16, 4.7, 1.4, 4.1, "41405a")
        box(s, x + 1, h - 7.5, -16, 0.6, 2, 1, wood)
        for m in range(3):
            for y in range(3):
                box(s, x + 1.36 * (m - 1), h - 10.45 - y * 2.5, -13.9, 0.8, 1.57, 0.18, teal)
    for i in [-1, 1]:
        for j in range(5):
            x = i * (5.7 + j * 0.88)
            z = -5 + j
            rod(s, (x, -9, z), (x, -2, z), 0.18, wood)
            egg(s, x, -2 + sin(j), z, 1.45, 1.9, 1.1, ["984433", "ce642e", "e59731"][j % 3])
    for j in range(5):
        x = 5 * sin(0.5 * t + j * 0.32)
        y = 5 + j * 0.55
        for d in [-1, 1]:
            box(s, x + d * 0.25, y, -7, 0.62, 0.09, 0.1, ink, d * 0.46 * sin(9 * t + j))


def dealer(s, x, y, z, k, t, j, emotion, angle=0):
    a = Set()
    h = Set()
    skin = ["ef9a63", "bd7048", "f9ba87", "aa5939", "db8758"][j]
    coat = [teal, wood, "37476c", "673246", "596644"][j]
    rod(a, (0, -6, 0), (0, -1.55, 0), (2, 2.35), coat)
    egg(a, 0, -1.9, 0, 2.68, 1, 1.52, coat)
    rod(a, (0, -2, 0), (0, 0.4, 0), 0.91, skin)
    for d in [-1, 1]:
        box(a, d * 0.52, -2.55, 2.19, 0.9, 2.7, 0.22, cream, d * -0.29)
        box(a, d * 1.19, -3.04, 2.24, 0.66, 3.94, 0.21, "327176" if not j else ink, -d * 0.4)
        egg(a, d * 0.46, -2.16, 2.52, 0.57, 0.37, 0.26, red, d * 0.21)
        egg(h, 1.6 * d, 1, 0, 0.44, 0.64, 0.36, skin)
        egg(h, 1.66 * d, 1, 0.34, 0.18, 0.28, 0.09, "bd573c")
    egg(a, 0, -2.18, 2.69, 0.31, 0.31, 0.28, gold)
    egg(a, 1.67, -3.87, 1.64, 0.39, 0.39, 0.2, gold)
    egg(h, 0, 1, 0, 1.74, 2.32, 1.62, skin)
    egg(h, 0, -0.03, 0.46, 1.39, 1.31, 1.28, skin)
    egg(h, 0, 2.29, -0.39, 1.86, 1.45, 1.6, ink)
    blink = 1 - 0.97 * max(0, cos(3 * t + 2 * j)) ** 80
    for d in [-1, 1]:
        egg(h, d * 1.45, 1.98, 0.62, 0.26, 0.95, 0.48, ink, d * -0.27)
        egg(h, d * 0.67, 1.28, 1.52, 0.55, 0.55 * blink, 0.24, cream)
        xx = d * 0.67 + 0.19 * sin(t * 3 + j)
        egg(h, xx, 1.24 + 0.12 * emotion, 1.76, 0.22, 0.31 * blink, 0.1, ink)
        egg(h, xx - 0.06, 1.33, 1.86, 0.052, 0.066 * blink, 0.046, cream)
        egg(h, d * 0.7, 1.94 + 0.24 * emotion, 1.5, 0.65, 0.14, 0.17, ink, -d * emotion * 0.4)
        egg(h, d * 0.55, 0.17, 1.88, 0.71, 0.25, 0.21, ink, d * (0.15 + 0.25 * emotion))
        if j == 0 or j == 2:
            for m in range(20):

                def p(q):
                    return (d * 0.71 + 0.624 * cos(q * pi / 10), 1.23 + 0.616 * sin(q * pi / 10), 1.93)

                h.beam(p(m), p(m + 1), 0.054, gold)
    egg(h, 0, 0.72, 1.89, 0.42, 0.51, 0.56, "e78354")
    egg(h, 0, -0.33, 1.69, 0.45, 0.08 + 0.32 * abs(emotion), 0.23, ink)
    if emotion > 0.25:
        egg(h, 0, -0.22, 1.88, 0.34, 0.09, 0.07, cream)
    egg(h, 0, 2.8, 0, 2.44, 0.16, 2.05, ink)
    rod(h, (0, 2.85, 0), (0, 4.24, 0), (1.8, 1.46), coat)
    rod(h, (0, 2.91, 0), (0, 3.27, 0), 1.81, ink)
    a.put(
        h,
        (0, 0.14 * sin(t * 4 + j), 0.58),
        1,
        ry(0.16 * sin(3 * t + j)) @ rz(0.08 * sin(t * 3) + emotion * 0.13),
    )
    s.put(a, (x, y, z), k, ry(angle))
