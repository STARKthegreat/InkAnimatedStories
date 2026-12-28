"""Blocking, camera moves and sound cues for the action sequences."""

from players import *
import world as w


def scene3d(n, t, c):
    u = t / dur(n)
    T = start(n) + t
    s = w.Set()
    front = w.Set()
    items = []
    night = n == 16
    sea = n in (13, 17, 24, 28, 30)

    def view(pos, target, angle=42, roll=0):
        return Cam(pos, target, angle, roll)

    if n in (3, 5, 6, 15):
        w.roadside(s, t, -9 if n == 5 else 0, -19 if n == 3 else 11)
    if n == 3:
        w.city(s, t)
        for i in [-1, 1]:
            w.soldier(s, 10 * i, -30, 26.2, 0.32, t, variant=1 + i)
            w.soldier(s, 5 * i, -26, w.G + 4.1, 0.5, t, variant=2 + i)
        cam = view((-10 + 13 * u, 21 - 18 * u, 39 - 18 * u), (0, 22 - 23 * u, -33))
    elif n in (5, 6, 15, 16):
        travel = -7 + 13 * u if n == 15 else 0
        if n in (15, 16):
            w.city(s, t, -51)
        w.horse(s, t, x=travel, z=-6, turn=0.22 if n != 15 else -0.53, travel=travel)
        if n != 16:
            s.oval((travel + 1, w.G - 0.05, -5), (17, 0.08, 9), "bb7950", n=20)
            for i in range(2 if n == 5 else 4):
                x = travel + ([-13, -5][i] if n == 5 else -12 + 7 * i)
                z = 2 if n == 5 else 7
                scale = 0.45 if n == 5 else 0.63
                w.soldier(
                    s, x, z, w.G + 8.32 * scale, scale, t, variant=i, travel=travel if n == 15 else None
                )
                s.oval((x + 1, w.G, z), (3, 0.06, 1), "a46b4b")
        if n == 5:
            cam = view((-19 + 5 * u, -5, 35 - 3 * u), (-9, -3, 0))
        if n == 6:
            cam = view((22 - 18 * u, -2 + 15 * u, 110 - 7 * u), (3.5, 10 + 6 * u, -6), 46, -3 + 4 * u)
        if n == 15:
            cam = view((45 - 14 * u, 10, 98), (travel, 13, -6), 46)
        if n == 16:
            cam = view((26 - 9 * u, 10 + 6 * u, 31 - 6 * u), (15, 29, -10), 43, 5 * u)
            for j in range(-4, 5):
                w.fire(s, t, j * 7, -23, 42 + 7 * math.sin(j))
            for j in range(6):
                w.fire(s, t, j * 6, 3, 24 + 6 * math.sin(j))
    elif n == 12:
        w.horse(s, t, z=-8)
        k = math.sin(47 * t) * math.exp(-3 * t)
        s.pole((0.3, 10, -1.3), (-8, 9 + 1.8 * k, 9), 0.14, "572525")
        for j in range(4):
            s.box((-7.5, 9 + 1.8 * k, 8.5 + j * 0.18), (0.37, 1.1, 0.14), "bd2a29")
        cam = view((-11 + 5 * u, 6, 24 - 2 * u), (-3.6, 10, 2), 38, 2 * k)
    elif n in (28, 30, 32):
        w.legend(s, n, t, u)
        if n == 28:
            v = ease(u, 0.4, 1)
            cam = view((15 - 12 * u, 15 + 11 * v, 26 - 43 * v), (0, 1 + 7 * v, -12 - 56 * v), 42)
        elif n == 30:
            cam = view((-6 + 9 * u, 13, 2 - 16 * u), (0, 7, -72))
        else:
            cam = view((-2 + 4 * u, 6 - 8 * u, 31), (0, 5 - 7 * u, 0), 46, -2 + 4 * u)
    else:
        from action import perform

        cam = perform(n, t, u, s, front, items)
    if n in (13, 17):
        s.oval((0, w.G - 0.58, 4), (13, 0.64, 9), "eac280", n=26)

    def background(cam):
        return s.draw(cam, T, night=night, sea=sea)

    def overlay(im, cam):
        fg, a = front.draw(cam, T, front=True)
        return im * (1 - a) + fg * a

    shot = dict(cam=cam, bg=background, items=items)
    if front.parts:
        shot["post"] = overlay
    if items and not sea:
        shot.update(light=(-0.55, 0.9, 0.38), shadow=dict(blur=5, dark=0.29, col="#582638"))
    return shot
