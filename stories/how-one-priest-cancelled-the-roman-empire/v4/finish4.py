"""Print the cels on a warm, mottled paper field, keeping ink and type crisp."""

import cv2, numpy as np
from numba import njit
import subprocess as sp

cv2.setNumThreads(1)


def stock():
    rng = np.random.default_rng(425)
    p = np.zeros((1920, 1080), np.float32)
    for size, weight in [(245, 0.025), (82, 0.017), (32, 0.012), (11, 0.009), (4, 0.007)]:
        grid = rng.standard_normal((1920 // size, 1080 // size), dtype=np.float32)
        p += cv2.resize(grid, (1080, 1920), interpolation=cv2.INTER_CUBIC) * weight
    return p


@njit(cache=True)
def print_frame(im, p):
    for y in range(1920):
        height = y / 1920.0
        for x in range(1080):
            b, g, r = im[y, x]
            if r > 205 and g > 185 and b < 75:
                continue
            # More amber in direct light, violet in the shaded corners.
            light = (1.0 - x / 1080.0) * 0.045 + 0.023 - 0.068 * height
            a = (r + g + b) / 765.0
            grain = p[y, x] * min(1.0, a * 2.2)
            strength = max(0.0, min(1.0, (a - 0.18) * 2.1))
            im[y, x, 2] = min(255, max(0, r * (1 + light + grain) + strength * (5 + 5 * (1 - height))))
            im[y, x, 1] = min(255, max(0, g * (0.97 + light + grain) - strength * (5 + 10 * (1 - height))))
            im[y, x, 0] = min(
                255, max(0, b * (0.95 + light + grain) - strength * (3 + 5 * (1 - height)) + 4)
            )
    return im


def master(source, dest):
    cap = cv2.VideoCapture(str(source))
    paper = stock()
    enc = sp.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-s",
            "1080x1920",
            "-r",
            "30",
            "-i",
            "-",
            "-i",
            str(source),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:a",
            "copy",
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "21",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        stdin=sp.PIPE,
    )
    try:
        for i in range(1860):
            ok, im = cap.read()
            if not ok:
                raise RuntimeError(f"Missing frame {i}")
            enc.stdin.write(print_frame(im, paper).tobytes())
    finally:
        cap.release()
        enc.stdin.close()
    if enc.wait():
        raise RuntimeError("Encoding failed")
