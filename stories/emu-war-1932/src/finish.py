"""Camera, set compositing and the old-cartoon finish. Captions reuse the shared Fredoka caption font."""
import os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from comp import *
from sets import SW, SH, LZ

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "fredoka700.woff")

def cam_matrix(cx, cy, z, rot=0.0):
    hw, hh = W / 2 / z, H / 2 / z
    cx, cy = min(max(cx, hw), SW - hw), min(max(cy, hh), SH - hh)
    return T(W / 2, H / 2) @ R(rot) @ S(z) @ T(-cx, -cy)

def draw_layer(canvas, L, cam, blur=0):
    M = cam_matrix(*cam) if L.depth >= 1.0 else cam_matrix(cam[0] * 0.5 + SW * 0.25, cam[1] * 0.5 + SH * 0.25, 1.0 + (cam[2] - 1.0) * 0.4)
    img = L.blurred(blur) if blur else L.img
    A = S(LZ) @ np.linalg.inv(M)
    tile = img.transform((W, H), Image.AFFINE, tuple(A[:2].ravel()), resample=Image.BILINEAR)
    canvas.alpha_composite(tile)

_fields = []
def _noise(seed, scale=90):
    r = np.random.default_rng(seed)
    small = r.normal(0, 1, (H // scale + 2, W // scale + 2)).astype(np.float32)
    im = Image.fromarray(((small - small.min()) / (np.ptp(small) + 1e-6) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    return (np.asarray(im, np.float32) / 255.0 - 0.5) * 2
_fields = [_noise(s) for s in range(4)]
_vig = None

def finish(img, frame):
    global _vig
    im = img.convert("RGB").filter(ImageFilter.GaussianBlur(0.8))
    im = im.filter(ImageFilter.UnsharpMask(radius=5, percent=60, threshold=0))
    a = np.asarray(im, np.float32)
    t = frame / 90.0; k = int(t) % 4; f = t - int(t)
    mott = _fields[k] * (1 - f) + _fields[(k + 1) % 4] * f
    a *= (1 + 0.035 * mott)[..., None]
    y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    ch = a - y[..., None]
    chi = Image.fromarray(np.clip(ch + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))
    ch = np.asarray(chi, np.float32) - 128
    ch[..., 0] = np.roll(ch[..., 0], 2, axis=1); ch[..., 2] = np.roll(ch[..., 2], -2, axis=1)
    a = y[..., None] + ch
    bright = np.clip(a - 200, 0, 255)
    a = a + np.asarray(Image.fromarray(bright.astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) * 0.35
    a = a * np.array([1.03, 1.0, 0.93])
    brown = np.array([34, 17, 10], np.float32)
    a = brown + a * (1 - brown / 255.0)
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
        _vig = (1 - 0.22 * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None].astype(np.float32)
    a *= _vig
    a += np.random.default_rng(frame).normal(0, 4.0, (H, W)).astype(np.float32)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

_font = None
def caption(img, text, age_frames, y=1440):
    global _font
    if _font is None: _font = ImageFont.truetype(FONT, 112)
    d = ImageDraw.Draw(img); text = text.upper(); font = _font
    bb = d.textbbox((0, 0), text, font=font, stroke_width=10)
    if bb[2] - bb[0] > W - 80:
        font = ImageFont.truetype(FONT, int(112 * (W - 80) / (bb[2] - bb[0])))
        bb = d.textbbox((0, 0), text, font=font, stroke_width=10)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]
    dim = age_frames < 3
    fill = (150, 135, 40) if dim else (255, 226, 26); stroke = (40, 22, 14) if not dim else (60, 40, 28)
    d.text((x + 6, y + 8), text, font=font, fill=(23, 11, 8), stroke_width=10, stroke_fill=(23, 11, 8))
    d.text((x, y), text, font=font, fill=fill, stroke_width=10, stroke_fill=stroke)
    return img
