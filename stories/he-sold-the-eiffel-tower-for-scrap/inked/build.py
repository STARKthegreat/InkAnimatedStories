"""Build the vertical film from the original audio takes."""

from stage import *
import subprocess as sp

paper = stock()
caps = [p.splitlines() for p in (root / "audio/captions.srt").read_text().strip().split("\n\n")]
times = [int(p[1][3:5]) * 60 + float(p[1][6:12].replace(",", ".")) for p in caps] + [79]
shots = [
    1,
    3,
    4,
    6,
    7,
    8,
    11,
    14,
    16,
    17,
    19,
    21,
    22,
    23,
    25,
    26,
    27,
    29,
    31,
    32,
    33,
    34,
    35,
    37,
    38,
    40,
    41,
    43,
    45,
    47,
    49,
    50,
    51,
    52,
    54,
    57,
    59,
    62,
    64,
    66,
    69,
    70,
    72,
    73,
    75,
    76,
    79,
    80,
]


@lru_cache(None)
def font(size, cap=False):
    return ImageFont.truetype(str(root / "fonts/fredoka700.woff") if cap else "DejaVuSerif-Bold.ttf", size)


def label(draw, p, text, size, fill="#331f28", cap=False):
    while font(size, cap).getlength(text) > 975:
        size -= 2
    draw.text(
        p,
        text,
        font=font(size, cap),
        anchor="mm",
        fill=fill,
        stroke_width=8 if cap else 0,
        stroke_fill="#221623" if cap else None,
    )


def note(s, x, y, z, r, k=1):
    b = Set()
    box(b, 0, 0, 0, 5, 2, 0.19, green)
    box(b, 0, 0, 0.11, 4.67, 1.72, 0.06, cream)
    box(b, 0, 0, 0.16, 4.48, 1.53, 0.05, green)
    for d in [-1, 0, 1]:
        egg(b, 1.7 * d, 0, 0.21, 0.38, 0.58, 0.08, teal)
    box(b, 0.83, 0, 0.32, 0.68, 2.03, 0.12, light)
    s.put(b, (x, y, z), k, rz(r))


def desk(s):
    for j in range(-6, 7):
        box(s, 0, j * 2, -2, 30, 1.99, 1, [wood, "974929"][j % 2])
        for m in range(5):
            box(
                s,
                6 * sin(m + 4 * j),
                j * 2 + 0.8 * sin(m * 12 + j),
                -1.49,
                3 + cos(m + j),
                0.031,
                0.04,
                "653025",
            )


def sign(s, u):
    x = -2.5 + 4.6 * u
    y = -0.64 + 0.42 * sin(31 * u) + 0.2 * sin(52 * u)
    for j in range(1, int(u * 100) + 1):

        def p(v):
            return (-2.5 + 4.6 * v, -0.64 + 0.42 * sin(31 * v) + 0.2 * sin(52 * v), 0.23)

        s.beam(p((j - 1) / 100), p(j / 100), 0.064, teal)
    b = Set()
    rod(b, (0, 0, 0), (0.65, 1, 1), (0.025, 0.26), gold)
    rod(b, (0.65, 1, 1), (4, 6, 5), 0.26, ink)
    for j in [1, 1.35, 4.4]:
        rod(b, (j * 0.65, j, j * 0.85), (j * 0.65 + 0.09, j + 0.14, j * 0.85 + 0.11), 0.32, gold)
    rod(b, (2.9, 1.46, 1.52), (6.3, 1.18, 1.56), (1.5, 1.36), "e89462")
    rod(b, (5.6, 1.2, 1.56), (13, 1, 1.45), (1.86, 2.4), teal)
    egg(b, 3.35, 1.62, 1.88, 2.31, 1.55, 1.38, "e89462", -0.23)
    for j in range(3):
        egg(b, 2.33 + 0.54 * j, 1.95 - 0.59 * j, 2.34 - 0.28 * j, 1.45, 0.43, 0.48, "f6ae77", -0.44)
    egg(b, 2.01, 1.34, 2.73, 1.45, 0.56, 0.54, "ffbe88", 0.32)
    egg(b, 1.05, 1.12, 3.16, 0.37, 0.23, 0.09, "ffe0b6", 0.32)
    box(b, 5.7, 1.3, 2.2, 1, 4, 3.2, cream, 0.12)
    s.put(b, (x, y, 0.24), 1, rz(0.055 * sin(31 * u)))


def frame(f):
    t = f / 30
    i = bisect.bisect_right(times, t)
    j = bisect.bisect_right(shots, i) - 1
    n = shots[j]
    u = (t - times[n - 1]) / (times[shots[j + 1] - 1] - times[n - 1])
    v = ease(u)
    s = Set()
    labels = []
    night = False
    dist = 24 - 2 * v
    cx = 1.4 * sin(3 * u + n)
    cy = 0

    def title(y, a, size=62, c="#38242b"):
        labels.append(((540, y), a, size, c))

    if n in (3, 6, 16, 29, 31, 62, 69):
        street(s, t)
        tower(s, 0, -8, -3, 1)
        night = n in (62, 69)
        dist = {
            3: 36 - 7 * v,
            6: 32 - 4 * v,
            16: 15 + 5 * v,
            29: 30 + 6 * v,
            31: 23 - 7 * v,
            62: 35 - 6 * v,
            69: 31 - 14 * u,
        }[n]
        cx = 6 * sin((u - 0.5) * 2)
        cy = 2 if n != 16 else -2
        if n == 69:
            cy += 0.6 * sin(t * 20)
        if n == 16:
            for k in range(9):
                egg(s, 1.8 * sin(k * 7), 6 - 12 * ((u + 0.13 * k) % 1), 4, 0.08, 0.18, 0.06, wood, k + t)
    elif n in (4, 7, 34, 35, 38, 40, 45, 59):
        room(s)
        e = {4: 0.84, 7: -0.93, 34: 0.1, 35: 0.64, 38: 0.2, 40: 0.92, 45: 0.7, 59: -1, 66: -0.8}[n]
        if n == 34:
            dist = 40 - 5 * u
            cx = 9 * (v - 0.5)
            for k in range(5):
                dealer(s, (k - 2) * 3.54, 0, -2 * abs(k - 2), 0.76, t, k, 0.23 * sin(t + k), 0.22 * (2 - k))
        else:
            dist = (16 if n in (7, 40, 45) else 21) - v * 2
            dealer(
                s,
                0,
                -0.68 - (v if n == 59 else 0),
                3 * v if n == 35 else 0,
                1,
                t,
                int(n == 66),
                e * ease(3 * u),
                0.23 * sin(3 * u + n),
            )
        box(s, 0, -5, 3, 27, 2, 6, wood)
        if n == 40:
            for d in [-1, 1]:
                box(s, d * (6 - 3.4 * v), 1, 5, 1, 24, 1, ink)
    elif n in (51, 73, 75, 70):
        night = True
        room(s)
        if n == 51:
            # Steam engine and carriages pass in front of the skyline.
            for m in range(4):
                x = 12 - 26 * u + m * 6.3
                box(s, x, -2, 3, 6, 2.9, 2, teal)
                box(s, x, -0.52, 3, 6.32, 0.26, 2.3, ink)
                for k in [-2, 0, 2]:
                    box(s, x + k, -1.73, 4.1, 1.3, 1.33, 0.18, light)
                    egg(s, x + k, -3.7, 4, 0.82, 0.82, 0.29, ink)
                    box(s, x + k, -3.7, 4.35, 1.39, 0.12, 0.2, gold, 32 * u)
                if not m:
                    rod(s, (x - 2, -0.45, 3), (x - 2, 1.14, 3), (0.43, 0.73), ink)
                    for k in range(9):
                        egg(
                            s,
                            x - 2 + k * 0.85,
                            1.3 + k * 0.6 + 0.22 * sin(k + 9 * t),
                            3,
                            0.6 + k * 0.12,
                            0.56 + k * 0.11,
                            0.6,
                            cream,
                        )
            box(s, 0, -4.5, 3, 34, 0.31, 1, ink)
            box(s, 0, 1, -3, 20, 15, 0.5, "394769")
            egg(s, 2.3, 5, -2, 1.3, 1.3, 0.3, cream)
            for m in range(18):
                box(s, ((m * 3 - u * 33) % 48) - 24, -3, -1, 2.99, 6 + 3 * sin(m), 1, ink)
            for d in [-1, 1]:
                box(s, 0, 1 + d * 6, 0, 20, 1, 1, wood)
            box(s, 8 - 16 * u, 0, 1, 0.55, 18, 0.43, ink)
            title(466, "WIEN", 96, "#ffe9b5")
        else:
            box(s, 0, 1, -4, 30, 28, 0.5, "50627a")
            egg(s, 2, 5, -3, 1.5, 1.5, 0.36, cream)
            if n == 73:
                box(s, 0, -2, 0, 8, 1.7, 4, cream)
                egg(s, -2.8, -0.82, 0, 1.36, 0.52, 1.5, light)
                for r in [0, pi / 2]:
                    box(s, 0, 3, -2, 0.7, 2.4, 0.2, red, r)
            for m in range(-5, 6):
                box(s, m * 2.65, 13 * (1 - ease(u * 3)) if n == 70 else 0, 4, 0.36, 26, 0.5, ink)
            if n == 75:
                title(910, "1947", 202, "#ffdf99")
    elif n == 66:
        room(s)
        box(s, 0, -4, 0, 26, 1, 15, wood)
        egg(s, 0, -2.8, 0, 4, 0.82, 3, ink)
        rod(s, (0, -3, 0), (0, 1, 0), (2.9, 1.5), ink)
        egg(s, 0, -1, 2.35, 1.69, 1.69, 0.24, gold)
        for m in range(10):
            q = m * pi / 5 + 2 * sin(u * pi)
            egg(s, 1.2 * cos(q), -1 + 1.2 * sin(q), 2.57, 0.22, 0.22, 0.1, ink)
        egg(s, 0, -1, 2.63, 0.76, 0.76, 0.1, cream)
        for d in [-1, 1]:
            rod(s, (d, 0, 0), (d * 2.1, 2, 0), 0.22, gold)
            egg(s, d * 2.36, 1.98 + v * 3 + d * 0.35 * v, 0, 0.86, 1, 1, ink)
        s.beam((-2.5, 2.5 + v * 2.65, 0), (2.5, 2.5 + v * 3.35, 0), 0.74, ink)
        for m in range(35):
            egg(s, 3 + 0.19 * sin(m * 2), 2 + 3 * v - m * (5 + 3 * v) / 35, 0, 0.2, 0.2, 0.21, ink)
    elif n in (17, 32, 41):
        room(s)
        box(s, 0, -5, 0, 28, 1, 10, wood)
        rod(s, (0, -4.6, 0), (0, 2, 0), 0.22, gold)
        egg(s, 0, -4.32, 0, 2, 0.31, 1, ink)
        angle = 0.23 * cos(pi * v)
        box(s, 0, 1, 0, 7, 0.24, 0.39, gold, angle)
        for d in [-1, 1]:
            x = d * 3 * cos(angle)
            y = 1 + d * 3 * sin(angle)
            for a in [-1, 1]:
                rod(s, (x, y, 0), (x + a * 1.43, y - 3, 0), 0.045, gold)
            egg(s, x, y - 3, 0, 1.65, 0.29, 1.6, gold)
            if d < 0:
                tower(s, x, y - 2.8, 0, 0.23)
            else:
                for m in range(7):
                    rod(
                        s,
                        (x, y - 2.8 + 0.22 * m + 6 * (1 - ease(3 * u - m * 0.22)), 0),
                        (x, y - 2.6 + 0.22 * m + 6 * (1 - ease(3 * u - m * 0.22)), 0),
                        0.74,
                        gold,
                    )
    elif n in (8, 11, 27, 57):
        desk(s)
        if n in (8, 11):
            # A fan of aliases surrounding the calling card.
            for m in range(8):
                q = -0.74 + (m - 3.5) * 0.38 * v
                box(
                    s,
                    3.7 * sin(q),
                    3.7 * cos(q) - 2,
                    -1 + m * 0.18,
                    3.8,
                    6,
                    0.12,
                    teal if m % 2 else red,
                    -q,
                )
                egg(s, 4.96 * sin(q), 4.96 * cos(q) - 2, -0.91 + m * 0.18, 0.7, 0.7, 0.06, gold)
            box(s, 0, -0.65, 1, 7.3, 3.6, 0.18, cream)
            for h in [-2.2, 0.9]:
                box(s, 0, h, 1.13, 6.9, 0.06, 0.04, gold)
            title(965, "Victor Lustig" if n == 8 else "ALIAS", 72)
            title(1110, "COMTE" if n == 8 else "Nº " + str(1 + int(46 * ease(u * 1.6))), 56, "#a52e30")
        elif n == 27:
            box(s, 0, 0, 0, 7.6, 5, 0.4, teal)
            box(s, 0, 0, 0.3, 7.2, 4.6, 0.18, gold)
            box(s, 0, 0, 0.42, 7, 4.42, 0.1, teal)
            for d in [-1, 1]:
                for h in [-1, 1]:
                    egg(s, 3.17 * d, 1.84 * h, 0.56, 0.13, 0.13, 0.12, light)
            title(880, "MINISTÈRE", 76, "#ffdf93")
            title(1050, "DES POSTES", 54, "#ffdf93")
        else:
            box(s, 0, 0, 0, 9, 12, 0.21, cream)
            for h in range(21):
                for d in [-1, 1]:
                    box(s, d * 2, 3 - 0.38 * h, 0.17, 3.5 + 0.3 * sin(24 * h), 0.1, 0.03, wood)
            x = 2.15 * cos(pi * v)
            y = 1.15 - 3 * v
            egg(s, x, y, 0.48, 1.89, 1.89, 0.14, ink)
            egg(s, x, y, 0.6, 1.78, 1.78, 0.14, gold)
            egg(s, x, y, 0.74, 1.66, 1.66, 0.1, light)
            for h in range(-2, 3):
                box(s, x, y + 0.48 * h, 0.88, 2.82 - 0.19 * h * h, 0.18, 0.04, wood)
            s.beam((x + 1.23, y - 1.23, 0.83), (x + 4, y - 5, 0.83), 0.45, ink)
            title(406, "Le Matin", 96)
    elif n == 43:
        room(s)
        box(s, 0, -3, 0, 17, 2, 9, wood)
        box(s, 0, 0, 0, 6, 3, 0.2, cream, -0.13)
        note(s, 5 - 5 * v, -1, 2, 0.24)
        egg(s, 7.65 - 4 * v, -0.23, 2.4, 1.62, 1.03, 0.53, "e68e58")
        egg(s, 6.55 - 4 * v, 0.72, 2.51, 1.13, 0.34, 0.36, "ffb878", -0.29)
        box(s, 9 - 4 * v, -0.25, 2.4, 0.63, 2.3, 1.4, cream)
        for j in range(3):
            egg(s, 5.8 - 4 * v, -0.5 + j * 0.46, 2.56, 1.46, 0.28, 0.34, "eb955d", -0.14)
    elif n == 26:
        street(s, t)
        for j in range(-3, 4):
            box(s, j * 2.2, 0, 0, 2.18, 22, 2, "f6cb91")
            box(s, j * 2.2, 3, 1, 1.57, 4, 0.3, teal)
            box(s, j * 2.2, -4, 1, 1.75, 6, 0.31, wood)
        box(s, 0, 0, 2, 18, 1.8, 2, red)
        title(960, "HÔTEL DE CRILLON", 73, "#ffedba")
    elif n == 52:
        desk(s)
        box(s, 0, 0, -0.4, 8, 10, 1, ink)
        box(s, 0, 0, 0.15, 7.6, 9.5, 0.3, wood)
        for k in range(10):
            note(s, (-1) ** k * 1.64, k // 2 * 1.56 - 3, 0.55 + k * 0.14, 0.09 * sin(k), 0.62)
        box(s, 0, 10 * v, 3, 8, 10, 0.55, wood)
        for d in [-1, 1]:
            box(s, d * 2.6, 10 * v, 3.4, 0.66, 10, 0.4, gold)
    elif n in (37, 47, 50, 72):
        desk(s)
        for m in range(7):
            note(
                s,
                (1 - v) * 9 * sin(m) + 1.12 * sin(m * 7),
                m * 1.21 - 3.6,
                m * 0.26,
                0.16 * sin(m * 4 + t),
                1.18,
            )
        if n == 72:
            for d in [-1, 1]:
                box(s, d * 2, 0, 3, 0.66, 15, 0.6, ink)
    else:
        desk(s)
        cx = 0.3 * sin(4 * u)
        dist = 23 - v
        if n in (1, 19, 49):
            box(s, 0, 0, 0, 10, 5, 0.22, cream)
            for h in [-1.9, -1.29, 1.81]:
                box(s, 0, h, 0.14, 9, 0.05, 0.04, teal)
            sign(s, u)
            labels.append(((220, 831), "PARIS • 1925" if n != 19 else "MINISTÈRE", 37, "#493322"))
        elif n in (23, 25):
            for m in range(5 if n == 23 else 1):
                y = (m - 2) * 1.84 if n == 23 else 0
                x = (1 - ease(2 * u - 0.21 * m)) * 10 if n == 23 else 0
                box(s, x, y, m * 0.31, 6.6, 3.5, 0.18, cream)
                for d in [-1, 1]:
                    box(s, x + d * 1.64, y + 0.87, m * 0.31 + 0.13, 3.69, 0.059, 0.05, wood, d * 0.48)
                egg(s, x, y, m * 0.31 + 0.18, 0.48, 0.48, 0.1, red)
            if n == 25:
                title(1093, "CONFIDENTIEL", 53, "#992633")
        else:
            a, b = {
                8: ("CARTE DE VISITE", "Victor Lustig"),
                11: ("ALIAS", "Nº 47"),
                14: ("Le Matin", "PARIS • 1925"),
                17: ("ENTRETIEN", "FRANCS"),
                21: ("RÉPUBLIQUE", "FRANÇAISE"),
                22: ("MINISTÈRE", "PARIS"),
                27: ("MINISTÈRE", "POSTES"),
                32: ("7 000 t", "FER"),
                33: ("SECRET", "DÉFENSE"),
                41: ("OFFRE", "PRIVÉE"),
                54: ("Wiener Zeitung", "WIEN"),
                57: ("Le Matin", "PARIS"),
                64: ("VENTE", "Nº 2"),
                76: ("ACTE DE DÉCÈS", "1947"),
                79: ("PROFESSION", "Apprentice salesman"),
            }[n]
            for m in range(3):
                box(
                    s,
                    0.23 * (m - 2),
                    0,
                    -0.75 + 0.28 * m,
                    7.5,
                    9.6,
                    0.23,
                    cream,
                    0.08 * (m - 2) * sin(t * 2),
                )
            for m in range(12):
                for d in [-1, 1]:
                    box(
                        s,
                        1.77 * d,
                        -0.56 - 0.27 * m,
                        0.01,
                        2.5 + 0.64 * abs(sin(m * 6 + d)),
                        0.074,
                        0.08,
                        wood,
                    )
            title(579, a, 70 if len(a) < 13 else 54)
            title(790, b, 62 if len(b) < 14 else 40)
            if n in (22, 32, 64, 11, 33):
                yy = 5 - 7 * ease(u * 2)
                egg(s, 0, yy, 0.38, 1.51, 1.51, 0.23, red)
                egg(s, 0, yy, 0.58, 1.14, 1.14, 0.18, gold)
                box(s, 0, yy, 0.82, 1.2, 1.2, 0.12, red, 0.785)
            if n in (14, 17, 54, 57):
                tower(s, 0, -3.6, 0.42, 0.18)
            if n == 79:
                box(s, -3 + 3 * v, 0.48, 0.4, 6 * v, 0.065, 0.1, red)
    cam = Cam((cx, cy, dist), (0, cy, 0), 39, 1.6 * sin(n + u * 3))
    im = Image.fromarray(
        cv2.cvtColor(
            print_frame((s.draw(cam, t, night=night) * 255).astype("uint8"), paper), cv2.COLOR_BGR2RGB
        )
    )
    draw = ImageDraw.Draw(im)
    for args in labels:
        label(draw, *args)
    label(draw, (540, 1510), caps[i - 1][2], 88, "#ffdc39", True)
    return im
