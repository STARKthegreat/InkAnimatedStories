"""The principal cast and their word-timed performances."""

from inkedkit import *
from inkedkit import film


def whiskers(r, h):
    x, y, z = (r - h).T
    return (z > -0.06) & (y > -1.12) & (y < -0.24 - 0.14 * abs(x) + 0.57 * np.clip((0.62 - z) * 2, 0, 1))


def sash(a):
    x, y, z = a[:, :3].T
    u = abs(y - 0.93 * x - 3.65)
    return np.where(u < 0.56, ID["red"], np.where(u < 0.70, ID["gold"], ID["cream"]))


for name, cloth, hat in [
    ("priest", "cream", None),
    ("king", "red", None),
    ("guard", "blue", "gold"),
    ("greek", "blue", "steel"),
    ("prince", "red", "gold"),
]:
    sage = name == "priest"
    king = name == "king"
    shape = {
        "macrodetails/caucasian-male-young": 1,
        "nose/nose-scale-vert-incr": 0.9 if sage else 0.25,
        "head/head-rectangular": 0.7 if king else 0.2,
        "mouth/mouth-scale-horiz-incr": 0.4,
        "chin/chin-height-incr": 0.65 if sage else 0.1,
    }
    person(
        name,
        shape,
        prop=dict(
            head=(1.48 if king else 1.31, 1.43, 1.32), hand=1.24, torso=(1.24, 1.2) if king else (1.0, 1.0)
        ),
        face=dict(y=0.46, w=0.415, h=0.16, iris=0.11),
        style="old" if sage else "man",
        beard=whiskers if name in ("priest", "greek", "king") else None,
        colours=dict(
            skin="#ed8965",
            skin_d="#af4836",
            skin_l="#ffb085",
            palm="#f49976",
            hair="#eee1c6" if sage else "#301921",
            beard="#f8edcf" if sage else "#371b1a",
        ),
    )
    clothes = [
        trousers(cloth, leg=0.38),
        shoes("hide_d"),
        shirt(
            cloth,
            hem=-0.7,
            sleeve=0.51 if sage else 0.25,
            **(dict(paint=sash, edges=["red", "gold"]) if sage else {})
        ),
    ]
    if hat:
        clothes.append(cap(hat, line=0.85))
    look(
        name,
        name,
        top=None,
        skirt=dict(top=1.45, length=9.6 if sage or king else 5.5, col=cloth, style="plain", stripe=True),
        tufts=sage,
        clothes=clothes,
    )


def regalia(a, name):
    def point(phi, h, r=1.0):
        return a.p.at("head", (1.01 * r * math.sin(phi), h, 0.24 + 1.18 * r * math.cos(phi)))

    meshes = []
    if name in ("king", "priest"):
        ring = [point(q, 1.34) for q in np.linspace(0, 2 * math.pi, 37)]
        meshes.append(tube(ring, 0.18 if name == "king" else 0.074, "gold"))
        for q in np.linspace(-2.5, 2.5, 13):
            if name == "king":
                meshes.append(
                    tube(
                        [point(q, 1.38), point(q, 1.81, 1.06), point(q, 2.12, 1.11)],
                        [0.26, 0.17, 0.02],
                        "gold",
                    )
                )
            elif abs(q) > 0.1:
                d = math.copysign(0.33, q)
                meshes.append(
                    tube(
                        [point(q, 1.34), point(q + d * 0.5, 1.55, 1.04), point(q + d, 1.73, 1.08)],
                        [0.035, 0.14, 0.01],
                        "gold",
                    )
                )
    if name in ("prince", "greek", "guard"):
        path = [
            a.p.at("head", (0, 2.12 + 0.59 * math.cos(q), 0.16 + 1.6 * math.sin(q)))
            for q in np.linspace(-1.5, 1.05, 14)
        ]
        meshes.append(tube(path, 0.38, "red" if name != "guard" else "blue_d", flat=0.62))
        meshes.append(tube([a.p.at("head", (0, 1.68, 0)), path[7]], 0.21, "gold"))
    if name == "king":
        meshes.append(
            tube(
                [
                    a.p.at("neck01", (2.05 * math.sin(q), -0.33 - 0.72 * math.cos(q), 1.8 * math.cos(q)))
                    for q in np.linspace(-1.48, 1.48, 20)
                ],
                0.16,
                "gold",
            )
        )
    return meshes


from world import portrait_set


def act(n, t, c):
    T = start(n) + t
    u = t / dur(n)
    sin = math.sin

    def background(cam):
        return portrait_set(n, t, u, cam)

    name = {4: "guard", 7: "king", 14: "king", 22: "greek", 27: "prince", 29: "prince"}.get(n, "priest")
    # Distance and eye line, then the roll of the camera.
    z, y = {
        4: (25, 5),
        7: (22, 6),
        9: (22, 5),
        10: (16, 7),
        14: (16, 7),
        22: (22, 5),
        23: (15, 7),
        26: (17, 7),
        27: (32, 1),
        29: (17, 6),
        34: (13, 7.6),
    }[n]
    z -= 2.2 * ease(u)
    breath = 0.11 * sin(4.4 * t + 0.18 * n)
    yaw = 12
    pitch, turn, tilt = 0, 0, 3 * sin(4 * t)
    lean = 0
    e = dict(lid=0.23, look=(0.3, 0))
    right = left = (0.06, -0.86, 0.27)
    clench = False
    items = []
    if n in (4, 7):
        guard = n == 4
        lift = pop(t, 1.05 if guard else 1.24, 1.39 if guard else 1.53)
        yaw = 32 if guard else -14
        turn = (-30 if guard else 24) * ease(u, 0.25, 0.65)
        pitch = -10 * lift + 4 * sin(9 * t) * (1 - lift)
        lean = 7 - 15 * lift
        right = lerp(
            (-0.26, 0.72, 0.41) if guard else (-0.36, -0.23, 0.55 + 0.07 * sin(t * 17)),
            (0.37, 0.8, 0.28),
            lift,
        )
        left = lerp(left if guard else (-0.36, -0.23, 0.55 - 0.07 * sin(t * 17)), (0.42, 0.81, 0.28), lift)
        e.update(
            smile=lift + 0.24,
            teeth=lift,
            open=0.54 * lift if guard else say(T, 0.92) * lift,
            pop=0.34 + lift * 0.2,
            brow=0.07,
            look=(0.68 - lift * 0.6, 0.25),
        )
    elif n in (9, 10):
        shout = n == 10
        pulse = pop(t, 0.16, 0.44) if shout else ease(u, 0.22, 0.62)
        yaw = -18 if shout else 30
        turn = (21 if shout else -36) * pulse
        lean = 9 * pulse
        pitch = 6 * pulse + 3 * sin(10 * t)
        clench = True
        right = lerp(right, (-0.10, 0.38, 0.53) if shout else (0.02, -0.56, 0.53), pulse)
        left = (0.14, -0.57, 0.41)
        e.update(
            knit=0.55 + 0.45 * pulse,
            sneer=0.5,
            smile=-0.65,
            teeth=0.72,
            open=0.07 + ease(T, 18.4, 18.54) * (say(T, 0.96) - 0.07),
            look=(0.43 - 0.58 * pulse, 0),
            crease=0.7,
            stretch=0.05 * sin(14 * t),
        )
        if shout:
            z -= 1.6 * pop(t, 0.75, 1.0)
    elif n == 14:
        nod = ease(t, 0.34, 0.76)
        pitch = -8 + 12 * nod + 12 * spring(t - 0.45, 2.2, 2)
        turn = -19 * nod
        e.update(
            pop=0.9 * (1 - nod),
            round=1 - nod,
            open=0.65 * (1 - nod) + 0.15 * nod,
            smile=nod,
            teeth=nod,
            lid=0.12 + 0.38 * nod,
            arch=(0.1, 0),
            look=(-0.6, 0),
        )
    elif n == 22:
        yaw = -14
        turn = 35 * ease(u, 0.35, 0.73)
        pitch = 9 + 4 * sin(t * 7)
        right = (0.01, 0.50 + 0.05 * sin(10 * t), 0.12)
        grin = ease(u, 0.28, 0.6)
        e.update(
            sad=0.8,
            sweat=0.9,
            st=t,
            teeth=grin,
            smile=-0.42 + 1.15 * grin,
            look=(-0.55 + 1.3 * grin, 0.22),
            open=0.13,
        )
    elif n == 27:
        d = t * 34 + 0.5 * sin(t * 3)
        a = run(actor(name), d, x=d + 3.2 - 4 * u, yaw=-90, head=(0, 35 * sin(math.pi * u), 0))
        a.done()
        e.update(knit=0.85, open=0.46, teeth=0.45, pop=0.6, sweat=0.8, st=t)
    elif n == 29:
        yaw = -24
        bite = 0.5 - 0.5 * math.cos(8 * t)
        pitch = 12 * bite - 6
        right = (-0.34, -0.23 + 0.13 * bite, 0.64 - 0.18 * bite)
        e.update(
            smile=0.92,
            open=0.64 * (1 - bite),
            teeth=0.84,
            puff=bite,
            lid=0.25 + 0.62 * bite,
            look=(-0.32, -0.6),
        )
    else:
        smile = ease(t, 0.52, 1.19) if n == 34 else ease(u, 0.16, 0.62)
        yaw = 16 - 16 * smile if n == 34 else -16
        turn = 15 * smile if n != 34 else 0
        tilt = -9 * smile
        pitch = -7 * smile
        e.update(
            smile=1.05 * smile,
            teeth=0.87 * smile,
            lid=0.32 + 0.13 * smile,
            look=(0, 0),
            arch=(0.11 * smile, 0),
            smirk=0.45,
        )
        if n == 26:
            lean = 10 * smile
            right = (-0.11, 0.26 * smile, 0.52)
            e.update(open=say(T, 0.56))
        if n == 34:
            z -= 0.7 * smile
    blink = {34: 0.43, 22: 0.59, 9: 1.14, 7: 0.75, 14: 0.48}.get(n, -2)
    e["lid"] += 1.14 * (1 - ease(abs(t - blink), 0.046, 0.113))
    if n != 27:
        # Distribute weight through the hips and rib cage before the hands arrive.
        weight = 0.32 * sin(3 * t + 0.6 * n) + 0.11 * sin(5.3 * t)
        if n in (4, 7):
            weight += 0.37 * spring(t - (1.12 if n == 4 else 1.32), 2.2, 5.0)
            lean += 6 * sin(math.pi * ease(t, 0.68, 1.38))
        if n in (9, 10):
            weight += 0.32 * ease(t, 0.11, 0.51)
            pitch += 2.4 * sin(6.3 * t)
        tilt += 1.7 * sin(t * 3.3 + 0.5)
        left = np.array(left) + [0.022 * sin(4 * t), 0.031 * sin(3.5 * t + 0.2), 0.022 * math.cos(t)]
        right = np.array(right) + [0.018 * sin(3.1 * t), 0.028 * sin(4.1 * t - 0.4), 0.03 * sin(3 * t)]
        a = Act(actor(name), 0, 0, yaw)
        a.torso(
            weight,
            0.42 + breath,
            0.17 * sin(t * 3),
            hips=(0, 3 * weight, -3 * weight),
            chest=(lean, turn * 0.28, 4 * weight),
            head=(pitch, turn, tilt),
        ).stand(0.35)
        for side, target in [("L", left), ("R", right)]:
            if clench:
                a.fist(side, target, f=(0, 1, 0.25))
            elif side == "R" and n == 26:
                a.hand(side, target, f=(0, 1, 0), curl=(3, 74, 78, 81))
            elif side == "R" and n == 29:
                a.fist(side, target, f=(0, 1, 0))
            else:
                a.hand(side, target, f=(0, 1, 0.23) if target[1] > 0 else (0, -1, 0.3), curl=12)
        a.done()
    extra = regalia(a, name)
    if n == 29:
        h = a.p.P["wrist.R"]
        extra.append(
            tube(
                [
                    h + [0, -0.4, 0],
                    h + [0, 1, 0],
                    h + [0.36, 1.4, 0],
                    h + [0.6, 1.98, 0],
                    h + [0.75, 2.46, 0],
                ],
                [0.2, 0.21, 0.64, 0.79, 0.15],
                "clay",
            )
        )
    items.append(Fig(name, a, e, extra=extra, grade=(1.16, 0.77, 0.68) if n == 27 else None))
    cam = Cam((0.6 - u, y - 0.6, z), (0, y, 0), 42, roll=(1 - 2 * u) * (3 if n == 27 else 1.3))
    return dict(cam=cam, bg=background, items=items)
