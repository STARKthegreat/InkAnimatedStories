"""Camera, set compositing, old-cartoon finish, captions."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from comp import *
from sets import SW, SH, LZ

import os
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "fredoka700.woff")

def clamp_cam(cx, cy, z):
    z = max(z, 0.74)
    hw, hh = W / 2 / z, H / 2 / z
    return min(max(cx, hw), SW - hw), min(max(cy, hh), SH - hh), z

def cam_matrix(cx, cy, z, rot=0.0, depth=1.0):
    cx, cy, z = clamp_cam(cx, cy, z)
    cxe = SW / 2 + (cx - SW / 2) * depth; cye = SH / 2 + (cy - SH / 2) * depth
    ze = max(1 + (z - 1) * depth, 0.74) if depth < 1 else z * (1 + (depth - 1) * 0.25)
    cxe, cye, ze = clamp_cam(cxe, cye, ze) if depth <= 1 else (cxe, cye, ze)
    return T(W / 2, H / 2) @ R(rot) @ S(ze) @ T(-cxe, -cye)

def draw_img(canvas, img, M, img_scale):
    A = S(img_scale) @ np.linalg.inv(M)
    tile = img.transform((W, H), Image.AFFINE, tuple(A[:2].ravel()), resample=Image.BILINEAR)
    canvas.alpha_composite(tile)

def draw_layer(canvas, L, cam, blur=0):
    M = cam_matrix(*cam, depth=L.depth)
    draw_img(canvas, L.blurred(blur) if blur else L.img, M, LZ)

# ---------------------------------------------------------------- finish
_rng = np.random.default_rng(5)
_mott = None
def _noise_field(h, w, seed, scale):
    r = np.random.default_rng(seed)
    small = r.normal(0, 1, (h // scale + 2, w // scale + 2)).astype(np.float32)
    im = Image.fromarray(((small - small.min()) / (np.ptp(small) + 1e-6) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return (np.asarray(im, np.float32) / 255.0 - 0.5) * 2

_fields = [_noise_field(H, W, s, 90) for s in range(4)]
_vig = None

def finish(img, frame):
    global _vig
    im = img.convert("RGB")
    im = im.filter(ImageFilter.GaussianBlur(0.8))                      # soften ink ~1px
    im = im.filter(ImageFilter.UnsharpMask(radius=5, percent=60, threshold=0))  # faint pale rim
    a = np.asarray(im, np.float32)
    # slow, slight mottling of flat fills
    t = frame / 90.0; k = int(t) % 4; f = t - int(t)
    mott = _fields[k] * (1 - f) + _fields[(k + 1) % 4] * f
    a *= (1 + 0.035 * mott)[..., None]
    # chroma blurred more than luma, shifted 2px off-register
    y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    ch = a - y[..., None]
    chi = Image.fromarray(np.clip(ch + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))
    ch = np.asarray(chi, np.float32) - 128
    ch[..., 0] = np.roll(ch[..., 0], 2, axis=1); ch[..., 2] = np.roll(ch[..., 2], -2, axis=1)
    a = y[..., None] + ch
    # gentle bloom
    bright = np.clip(a - 200, 0, 255)
    bl = np.asarray(Image.fromarray(bright.astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32)
    a = a + bl * 0.35
    # warm tone, blacks lifted to deep brown
    a = a * np.array([1.03, 1.0, 0.93])
    brown = np.array([34, 17, 10], np.float32)
    a = brown + a * (1 - brown / 255.0)
    # vignette
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
        _vig = (1 - 0.22 * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None].astype(np.float32)
    a *= _vig
    # fine grain in brightness only
    g = np.random.default_rng(frame).normal(0, 4.0, (H, W)).astype(np.float32)
    a += g[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------------------------------------------------------------- captions
_font = None
def caption(img, text, age_frames, y=1440):
    """Bold rounded yellow, dark outline; arrives dim for 3 frames then full."""
    global _font
    if _font is None:
        _font = ImageFont.truetype(FONT, 112)
    d = ImageDraw.Draw(img)
    text = text.upper()
    font = _font
    bb = d.textbbox((0, 0), text, font=font, stroke_width=10)
    if bb[2] - bb[0] > W - 80:
        font = ImageFont.truetype(FONT, int(112 * (W - 80) / (bb[2] - bb[0])))
        bb = d.textbbox((0, 0), text, font=font, stroke_width=10)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]
    dim = age_frames < 3
    fill = (150, 135, 40) if dim else (255, 226, 26)
    stroke = (40, 22, 14) if not dim else (60, 40, 28)
    # soft drop shadow
    d.text((x + 6, y + 8), text, font=font, fill=(23, 11, 8), stroke_width=10, stroke_fill=(23, 11, 8))
    d.text((x, y), text, font=font, fill=fill, stroke_width=10, stroke_fill=stroke)
    return img
