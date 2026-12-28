"""Acting timed to the approved narration. The wrist carries each held tool."""

from players import *
import timing
import world as w
from math import cos, sin, pi

V = np.array


def palm(a):
    """Use the reachable grip after arm and wrist constraints have been solved."""
    a.done()
    joints = a.p.P
    return np.mean([joints[f"finger{i}-{j}.R"] for i in (2, 3, 4, 5) for j in (1, 2, 3)], axis=0)


def tool(at, d, kind):
    d = nrm(np.array(d, float))
    tip = at + 4.4 * d
    shaft = tube([at - 2.4 * d, tip], 0.17, "wood")
    if kind == "axe":
        edge = nrm(np.cross(d, [0, 0, -1.0]))
        if edge[0] < 0:
            edge = -edge
        blade = tube(
            [tip - d * 0.5 - edge * 0.52, tip - d * 0.5 + edge * 0.5, tip - d * 0.5 + edge * 1.88],
            [0.51, 0.61, 1.45],
            "steel",
            flat=0.32,
        )
        return [shaft, blade, tube([tip - d * 1.25, tip - d * 0.96], 0.23, "gold")]
    if kind == "cup":
        return [
            tube(
                [at - d, at - d * 0.76, at - d * 0.57, at + d, at + d * 1.6, at + 2.4 * d],
                [1, 0.92, 0.21, 0.21, 1.14, 1.37],
                "gold",
            )
        ]
    return [
        tube([at - 7 * d, at + 7 * d], 0.13, "wood"),
        tube([at + 6 * d, at + 7 * d, at + 9 * d], [0.16, 0.58, 0.02], "steel"),
        tube([at - 7 * d, at - 5 * d], [0.42, 0.12], "red"),
    ]


def perform(n, t, u, s, front, items):
    T = start(n) + t

    def view(p, q, f=42, r=0):
        return Cam(p, q, f, roll=r)

    def figure(name, a, e, extra=(), key=None):
        a.done()
        items.append(Fig(name, a, e, extra=regalia(a, name) + list(extra), sk=key or name))

    e = dict(lid=0.23, look=(0.42, 0.06), knit=0.53, smile=-0.18)
    if n in (1, 2):
        hits = [timing.TW(x) for x in (0.61, 0.95, 1.15)]
        beat = min(abs(T - x) for x in hits)
        knock = 1 - ease(beat, 0.01, 0.14)
        brace = sum(ease(T, x - 0.18, x - 0.09) * (1 - ease(T, x - 0.09, x)) for x in hits)
        answer = timing.TW(3.41)
        recoil = pop(T, answer - 0.03, answer + 0.18)
        shiver = sum(spring(T - timing.TW(x), 6, 14) for x in (3.41, 3.62, 3.84))
        w.horse(s, t, 14 + 0.38 * shiver, -6, 1.05)
        a = Act(actor("priest"), -3, 1, 66 - 44 * recoil)
        a.torso(
            0,
            0.4,
            0,
            chest=(6 * knock - 16 * recoil - 4 * brace, 5 * brace, 2 * sin(T * 3)),
            head=(-9 - 9 * recoil + 3 * sin(T * 4), -18 * recoil, 4 * shiver),
        ).stand(0.45, 1)
        a.fist(
            "R",
            (0.08, 0.13 + 0.12 * recoil, 0.49 - 0.09 * brace + 0.3 * knock - 0.22 * recoil),
            f=(0, 1, 0.15),
        )
        a.hand("L", (0.22, -0.78 + 1.22 * recoil, 0.24 + 0.18 * recoil), curl=28 - 19 * recoil)
        e.update(
            open=0.74 * recoil, pop=recoil, knit=0.83 * (1 - recoil), brow=0.1 * recoil, look=(0.48, 0.32)
        )
        figure("priest", a, e)
        if n == 1 and t < timing.HOOK_END:
            return view((3, 5, 20), (-2, 5, 1), 39, -3 + knock * 2)
        if n == 1:
            return view((9 - 7 * u, 4, 54 - 6 * u), (2, 4, -1), 44)
        return view((-1 + shiver, 6, 27 - 4 * u), (-4.4, 7, -2), 43, 2 * shiver)
    if n == 8:
        w.city(s, t, -42)
        w.horse(s, t, -8 + 8 * u, -16, 0.76, -0.4, 8 * u)
        a = Act(actor("king"), 4, 3, -48)
        push = pop(t, 0.05, 0.34)
        a.torso(chest=(10 * push, 0, 0), head=(-5 + 4 * sin(t * 5), 9 + 7 * push, -3 * push)).stand(0.65)
        a.hand("R", (0.06, 0.18, 0.34 + 0.56 * push), f=(0, 0.24, 1), curl=(6, 75, 76, 78))
        a.hand("L", (0.25, -0.62, 0.24))
        figure("king", a, dict(knit=0.93, open=say(T), teeth=0.67, look=(-0.6, 0)))
        return view((3 - 5 * u, 3, 49), (0, 7, -5), 47)
    if n == 11:
        launch = timing.TW(21.75) - start(n)
        wind = ease(t, 0, launch - 0.19)
        throw = ease(t, launch - 0.21, launch + 0.08)
        flight = max(0, t - launch)
        f = min(1, flight / 0.47)
        w.horse(s, t, 26, -9, 1, 0.12)
        a = Act(actor("priest"), -6, 0, 68)
        a.torso(
            0,
            0.54,
            -wind + throw * 2,
            chest=(-13 * wind + 33 * throw, -37 * wind + 54 * throw, 0),
            head=(-8, -7, 0),
        ).stand(0.5, 2)
        point, d = a.grip(
            "R",
            (0.23, 0.32 + 0.22 * wind, -0.51 * wind + 1.05 * throw),
            (0, 0.33 - 0.18 * throw, 1),
            (1, 0.1, 0),
        )
        release = palm(a).copy()
        if flight > 0:
            a.hand("R", (0.23, 0.54, 0.62), f=(0, 0.08, 1), curl=10)
        a.hand("L", (0.15, 0.1 - 0.76 * throw, 0.69 - 0.38 * throw))
        a.done()
        if flight <= 0:
            extra = tool(palm(a), d, "spear")
        else:
            q = lerp(release, (16, 10.8, -1), f) + [0, 6 * f * (1 - f), 0]
            extra = []
            items.append(Obj(tool(q, lerp(d, [1, 0.34 - 0.41 * f, -0.1], ease(f, 0, 0.32)), "spear")))
        figure("priest", a, dict(knit=1, teeth=1, open=0.41, look=(0.6, 0.2)), extra)
        return view((1 + ease(f, 0, 1) * 15, 5, 38 - 14 * f), (-3 + 21 * f, 4 + 7 * f, -1), 49, -3 + 6 * f)
    if n in (13, 17):
        miss = n == 17
        up = 1 if miss else ease(t, 0.16, 1.35)
        lunge = ease(t, 0.48, 0.99) if miss else ease(t, 1.69, 2.17)
        bonk = spring(t - 0.99, 2.8, 3) if miss else 0
        for sign in (-1, 1):
            base = w.snake(s, t, sign, lunge, up ** (1 + 0.24 * sign), bonk)
            if sign < 0:
                root = base
            for j in range(16):
                phase = (j * 0.347 + t * 1.36) % 1
                spread = 2 + 4 * phase
                height = 4 * phase * (1 - phase) * (1.6 + 1.1 * sin(7 * j)) * (1 if miss else 2 - up)
                s.oval(
                    (sign * 14 + spread * cos(j * 5), w.G + height, -14 + spread * sin(j * 5)),
                    (0.26, 0.47, 0.25),
                    "eff2cf",
                    w.rz(phase * 2 + sign * j),
                    6,
                )
        if not miss and lunge > 0:
            # The last coil comes between the priest and the camera.
            # The tail advances from the left serpent, then curls behind the right hip.
            prev = root
            for i in range(1, 37):
                q = i / 36
                u0 = q * lunge
                theta = pi * min(1.0, max(0.0, (u0 - 0.26) / 0.61))
                path = V(
                    [-5.7 * cos(theta), -0.4 + 4 * u0, 3.8 + 3.6 * sin(theta) - 42 * max(0.0, u0 - 0.87)]
                )
                pt = lerp(root, path, ease(u0, -0.03, 0.29))
                radius = 1.32 - 0.21 * q - 0.96 * ease(q, 0.76, 1.0)
                front.pole(prev, pt, radius, "20686b" if i % 6 else "e39c30")
                prev = pt
        duck = ease(t, 0.29, 0.86) * (1 - ease(t, 1.28, 1.65)) if miss else 0.21 * lunge
        a = Act(actor("priest"), 0, 3, 14 - 22 * up)
        a.sink(0.93 * duck).torso(
            0, 0.25, 0, chest=(37 * duck - 8 * up, 0, 0), head=(-18 + 30 * duck, 23 * sin(6 * t), bonk * 12)
        ).stand(0.7)
        for side in "LR":
            a.hand(
                side,
                (
                    0.42 + 0.06 * sin(5 * t),
                    0.49 * up + 0.08 * sin(5 * t + (side == "R")) - 0.43 * duck,
                    0.36,
                ),
                f=(0, 1, 0.2),
                curl=12,
            )
        e.update(pop=up, sad=up, open=0.58 * up, knit=0, look=(sin(6 * t) * 0.6, 0.54), sweat=0.73, st=t)
        figure("priest", a, e)
        if miss and 0.99 < t < 1.39:
            w.puff(front, 0, 11, 4, (t - 0.99) * 2.5)
        return view((2 * sin(t * 2), 3 + bonk, 49 + 10 * up - 10 * lunge), (0, 4, 0), 45, 3 * bonk)
    if n in (18, 19, 33):
        reveal = ease(t, 0.81, 1.28) if n == 19 else float(n == 33)
        w.horse(s, t, 5, -10, 1, door=reveal)
        lift = ease(t, 0.47, 0.92) if n == 18 else 1
        swing = 0
        brace = 0
        if n == 19:
            for hit in (timing.TW(33.64) - start(n), timing.TW(34.12) - start(n)):
                brace += ease(t, hit - 0.32, hit - 0.18) * (1 - ease(t, hit - 0.18, hit))
                swing += ease(t, hit - 0.19, hit) * (1 - ease(t, hit + 0.05, hit + 0.31))
                for j in range(13):
                    dt = t - hit
                    if 0 < dt < 0.58:
                        s.box(
                            (4 + dt * (j - 6) * 3, 8 + dt * 13 * sin(j) - 20 * dt**2, -1 + dt * 9),
                            (0.35, 0.93, 0.39),
                            "f7b647",
                            w.rz(j + dt * 14),
                        )
        a = Act(actor("priest"), -4, 1, 64 if n != 33 else 20)
        a.torso(
            0,
            0.34,
            0.76 * swing,
            chest=(14 * swing - 8 * lift - 6 * brace + 2 * sin(3 * t), -12 + 22 * swing, 0),
            head=(-6 + 9 * swing, -32 if n == 33 else 0, -6),
        ).stand(0.52, 1.4)
        theta = 0.04 if n == 33 else -0.84 * lift + 1.91 * swing
        grip = (
            (0.26, -0.56, 0.51)
            if n == 33
            else (0.18, -0.53 + lift * 1.16 - 0.48 * swing, 0.35 + 0.43 * swing)
        )
        p, d = a.grip("R", grip, (0, cos(theta), sin(theta)), (1, 0, 0))
        a.hand("L", (0.22, -0.61 + 0.24 * swing, 0.26 + 0.16 * brace))
        e.update(knit=1 - reveal, smile=reveal, open=0.24, teeth=0.93)
        figure("priest", a, e, tool(palm(a), d, "axe"))
        if n == 18:
            return view((5, 5, 21), p + [0, 1.45, 0], 42, -4 + 7 * u)
        if n == 19:
            return view((8 - 12 * u, 4, 36), (0, 5, -2), 43, 2 * swing)
        return view((15 - 12 * u, 8, 87 + 16 * u), (9, 12, -3), 50)
    if n in (20, 21):
        w.horse(s, t, 0, -10, 1, door=1)
        fall = ease(t, 0.03, 0.79)
        drop = 1 - (1 - fall) ** 0.67
        angle = 2 * pi * fall
        if n == 21:
            angle = 1.35 * pi + pi * 0.61 * fall
        a = Act(
            actor("greek"),
            -1 + 2 * u,
            2 + u * 4,
            22 - 40 * fall,
            lift=10 * (1 - drop) + 0.7 * sin(12 * t) ** 2 * (1 - ease(t, 0.8, 1.45)),
        )
        a.sink(0.53 + 0.32 * sin(pi * fall)).torso(
            0, 0.3, 0, hips=(0, 0, 0), chest=(14, 0, 0), head=(-12, 14, 0)
        ).stand(0.5)
        for side, d in [("R", 1), ("L", -1)]:
            a.hand(side, (0.52, 0.27 + 0.37 * sin(t * 11 * d), 0.22), f=(0, 1, 0.3), curl=8)
        a.done()
        # Rotate the entire solved skeleton about its centre of mass during the fall.
        m = w.rz(angle)
        pivot = a.p.P["root"].copy()
        for bone in a.p.P:
            a.p.P[bone] = pivot + m @ (a.p.P[bone] - pivot)
            a.p.Rg[bone] = m @ a.p.Rg[bone]
        e.update(
            pop=1 - fall, sad=fall, teeth=fall, open=0.7 - 0.55 * fall, smile=fall, knit=0, sweat=fall, st=t
        )
        items.append(Fig("greek", a, e, extra=regalia(a, "greek")))
        if n == 21:
            for j in range(4):
                v = ease(t, j * 0.18, 0.68 + j * 0.18)
                if v > 0:
                    w.soldier(
                        s,
                        (-1) ** j * (3 + 5 * v),
                        -1,
                        9 * (1 - v) - 4 * v,
                        0.7,
                        t + j,
                        turn=(1 - v) * 5 + (-1) ** j * 1.1,
                        greek=True,
                        variant=j,
                    )
        return view(
            (4 - 6 * u, 6 - 4 * fall, 55 - 13 * fall + 12 * (n == 21)),
            (0, 10 - 10 * fall, -1),
            44,
            -4 + 6 * fall,
        )
    if n == 24:
        # A deck-level camera pulls back to disclose the sail and the retreating oars.
        bob = 0.37 * sin(t * 4)
        w.ship(s, t, -3, 0, 0)
        a = Act(actor("greek"), 1, 4, 14, lift=4.25 + bob)
        a.sink(0.62).torso(
            chest=(26 + 3 * sin(4 * t), 0, 0), head=(24 + 6 * sin(4 * t - 0.6), -25, 8)
        ).stand(0.3)
        for side in "LR":
            a.hand(side, (0.06, -0.68, 0.5))
        figure("greek", a, dict(lid=0.61, sad=1, look=(-0.5, -0.63), smile=-0.91))
        front.box((1, -3.82 + bob, 6), (27, 0.64, 0.48), "894325", w.rz(0.055 * sin(t * 3)))
        return view((4 + 39 * u, 6 + 15 * u, 32 + 50 * u), (1 - 4 * u, 5, 2), 43, 2 * sin(t * 3))
    if n == 25:
        w.hall(s, t)
        a = Act(actor("king"), 0, 0, -10)
        lift = pop(t, 0.13, 0.69)
        a.torso(chest=(4 - 11 * lift, 0, 0), head=(-7 * lift, 19, 4 * sin(t * 7))).stand(0.54)
        p, d = a.grip("R", (0.19, -0.25 + 0.95 * lift, 0.49), (0, 1, 0.1), (1, 0, 0))
        a.hand("L", (0.34, 0.2 * lift, 0.5), curl=10)
        figure(
            "king",
            a,
            dict(smile=1, open=0.54 + 0.24 * sin(17 * t), teeth=0.9, lid=0.46),
            tool(palm(a), d, "cup"),
        )
        front.box((0, 0.02, 5), (27, 0.62, 5), "86402a")
        for j in range(-4, 5):
            front.oval((j * 2.4, 0.45, 5), (1.48, 0.25, 1.2), "eeae49")
            for k in range(4):
                front.oval(
                    (j * 2.4 + 0.5 * cos(k * 3), 0.98 + 0.25 * sin(k * 2), 5 + sin(k)),
                    (0.58, 0.62, 0.58),
                    "832342" if j % 2 else "ed9624",
                )
        return view((-5 + 6 * u, 6, 34 - 4 * u), (-0.6, 5.6, 0), 45)
    if n == 31:
        # A stone bust in a ceremonial toga disappears from its plinth.
        w.temple(s, 0, w.G, -24, 1.65)
        vanish = ease(t, 0.29, 0.45)
        if vanish < 1:
            bust = w.Set()
            bust.oval((0, 0, 0), (4.9, 2.75, 2.5), "f5ddae")
            bust.pole((0, 1, 0), (0, 4, 0), 1.45, "e7c99b")
            bust.oval((0, 5.65, 0), (2.62, 3.48, 2.26), "fff0cf")
            for j in range(19):
                q = j * 2 * pi / 19
                bust.oval(
                    (2.55 * sin(q), 7 + 0.28 * cos(q), 2.14 * cos(q)),
                    (0.61, 0.32, 0.49),
                    "e6ac24",
                    w.rz(0.55),
                )
            for j in (-1, 1):
                bust.oval((j * 1.1, 5.8, 2.04), (0.66, 0.37, 0.31), "f1dba2")
                bust.oval((j * 0.93, 5.8, 2.31), (0.23, 0.28, 0.15), "694238")
                bust.box((j * 1.09, 6.26, 2.1), (1.45, 0.21, 0.43), "a27750", w.rz(j * 0.17))
            bust.oval((0, 5, 2.32), (0.37, 0.74, 0.62), "e2be93")
            bust.oval((0, 4.1, 2.06), (0.52, 0.15 + 0.4 * u, 0.17), "6a3930")
            bust.box((0, 0.45, 2), (1.38, 6.65, 1.75), "b72b2b", w.rz(0.95))
            s.put(bust, (0, 0, 0), 1 - vanish, w.ry(0.52 - u))
        s.box((0, -5, 0), (7, 6, 6), "f7cf98")
        w.puff(s, 0, 4, 4, (t - 0.27) * 2.45)
        return view((2 - 4 * u, 4, 24 - 3 * u), (0, 4, 0), 42)
    raise ValueError(n)
