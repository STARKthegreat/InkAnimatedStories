"""Surface detail in model space, with cloud banks and distant ridges on the horizon."""

import numpy as np
import cv2
from numba import njit
from math import sin, cos


def paper():
    rng = np.random.default_rng(719)
    tex = np.zeros((1024, 1024), np.float32)
    for n, a in [(10, 0.55), (28, 0.32), (69, 0.21), (170, 0.15), (390, 0.08)]:
        tex += (
            cv2.resize(
                rng.standard_normal((n, n), dtype=np.float32), (1024, 1024), interpolation=cv2.INTER_CUBIC
            )
            * a
        )
    return tex


@njit(cache=True)
def glaze(im, ids, z, R, pos, f, t, night, sea, tex):
    h, w = ids.shape
    for j in range(h):
        v = (h / 2 - j) / f
        for i in range(w):
            u = (i - w / 2) / f
            dx = u * R[0, 0] + v * R[1, 0] + R[2, 0]
            dy = u * R[0, 1] + v * R[1, 1] + R[2, 1]
            dz = u * R[0, 2] + v * R[1, 2] + R[2, 2]
            b, g, r = im[j, i]
            if ids[j, i] >= 0:
                if r < 0.16:
                    continue
                a = z[j, i]
                x = pos[0] + dx * a
                y = pos[1] + dy * a
                q = pos[2] + dz * a
                dry = tex[int(y * 77 + q * 16) & 1023, int(x * 26 + q * 11) & 1023]
                stain = tex[int(y * 18 + q * 9) & 1023, int(x * 10 + q * 7) & 1023]
                tone = 1 + dry * 0.046 + stain * 0.085
                if r > g * 1.22 and g > b * 1.24:
                    grain = tex[int(y * 530 + dry * 9) & 1023, int((x + q) * 18) & 1023]
                    tone += 0.056 * grain
                    if grain < -0.92 and dry > 0.04:
                        tone -= 0.13
                if dry < -0.72 and stain < -0.12:
                    tone -= 0.085
                b *= tone
                g *= tone
                r *= tone
            elif dy < -0.0001:
                a = (-8.33 - pos[1]) / dy
                x = pos[0] + a * dx
                q = pos[2] + a * dz
                if sea or q < -79:
                    # Fine crests fade towards the horizon.
                    n = tex[int(q * 95 + t * 36) & 1023, int(x * 13 + t * 28) & 1023]
                    m = tex[int(q * 27 + t * 9) & 1023, int(x * 7) & 1023]
                    glint = abs(dx + 0.14) < 0.024 + 0.13 * abs(dy) + 0.02 * n
                    v1 = min(1.0, 90 / max(a, 0.1))
                    b = 0.59 + 0.095 * m
                    g = 0.43 + 0.12 * m
                    r = 0.19 + 0.08 * m
                    if n > 0.84 or (glint and n > 0.06):
                        b, g, r = 0.81, 0.82, 0.76
                    if glint and n > 0.28:
                        b, g, r = 0.75, 0.91, 1.0
                    b = 0.61 + (b - 0.61) * v1
                    g = 0.48 + (g - 0.48) * v1
                    r = 0.32 + (r - 0.32) * v1
                else:
                    m = tex[int(q * 58) & 1023, int(x * 12) & 1023]
                    n = tex[int(q * 260) & 1023, int(x * 53) & 1023]
                    k = 0.055 * m + 0.045 * n
                    if n < -0.79:
                        k -= 0.12
                    b += k
                    g += k
                    r += k
            else:
                n = tex[int(dy * 2300 + 70) & 1023, int(dx * 683 - 3 * t) & 1023]
                m = tex[int(dy * 4310 + 40) & 1023, int(dx * 1609 - 5 * t) & 1023]
                alpha = max(0.0, min(0.68, (n + 0.22 * m - 0.27) * 1.6))
                if night:
                    b += 0.12 * alpha
                    g += 0.03 * alpha
                    r += 0.18 * alpha
                else:
                    b += (0.81 - b) * alpha
                    g += (0.89 - g) * alpha
                    r += (1 - r) * alpha
                for level in range(2):
                    ridge = (
                        0.05
                        + 0.027 * sin(34 * dx + level * 5)
                        + 0.019 * sin(15 * dx)
                        + 0.008 * sin(86 * dx + level)
                        - level * 0.038
                    )
                    if dy < ridge:
                        b = 0.54 - level * 0.06
                        g = 0.45 - level * 0.09
                        r = 0.61 - level * 0.13
                        if night:
                            b *= 0.66
                            g *= 0.42
                            r *= 0.49
                if (dx + 0.14) ** 2 + (dy - 0.20) ** 2 < 0.003:
                    b, g, r = 0.79, 0.95, 1.0
            im[j, i, 0] = min(1.0, max(0.0, b))
            im[j, i, 1] = min(1.0, max(0.0, g))
            im[j, i, 2] = min(1.0, max(0.0, r))
