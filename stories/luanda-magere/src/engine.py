"""Frame compositor: multiplane camera, cached character rasters, per-frame FX overlay, vintage cel finish, captions."""
import os, math, json, functools
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
from kit import *
import sets as SETS
from sets import W, H, SW, SH

FPS = 30
FONT = os.path.join(os.path.dirname(__file__), "..", "fonts", "fredoka700.woff")

# ------------------------------------------------------------------ affine helpers
def T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.0]])
def Rm(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
def Sm(sx, sy=None): sy = sx if sy is None else sy; return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1.0]])

def cam_matrix(cam, depth):
    """Frame pixel -> set pixel for a layer at `depth`. cam = dict(x, y, z, r)."""
    d = depth
    zd = 1 + (cam["z"] - 1) * d
    return T(SW / 2 + cam["x"] * d, SH / 2 + cam["y"] * d) @ Rm(cam.get("r", 0) * min(d, 1)) @ Sm(1 / zd) @ T(-W / 2, -H / 2)

def clamp_cam(cam, depths=(0.3, 0.55, 0.75, 0.85, 1.0, 1.35, 1.4)):
    """Keep every layer's frame window inside the set canvas (no void at edges)."""
    c = dict(cam)
    for _ in range(2):
        for d in depths:
            zd = 1 + (c["z"] - 1) * d
            hw = W / 2 / zd * 1.04 + abs(math.sin(c.get("r", 0))) * H / 2 / zd; hh = H / 2 / zd * 1.04 + abs(math.sin(c.get("r", 0))) * W / 2 / zd
            mx = (SW / 2 - hw) / max(d, 1e-3); my = (SH / 2 - hh) / max(d, 1e-3)
            c["x"] = max(-mx, min(mx, c["x"])); c["y"] = max(-my, min(my, c["y"]))
    return c

def warp(img, M, size=(W, H), resample=Image.BILINEAR):
    a = M[0]; b = M[1]
    return img.transform(size, Image.AFFINE, (a[0], a[1], a[2], b[0], b[1], b[2]), resample=resample)

# ------------------------------------------------------------------ caches
_sets = {}
def set_layers(name):
    if name not in _sets: _sets[name] = SETS.SETS[name]()
    return _sets[name]

_blur = {}
def blurred(L, r):
    if r <= 0.05: return L.img
    k = (L.name, round(r, 1))
    if k not in _blur:
        _blur[k] = L.img.filter(ImageFilter.GaussianBlur(r))
    return _blur[k]

_chars = {}
def char_img(key, drawfn):
    """Rasterise a character drawing (set-coordinate canvas) once per distinct pose key."""
    if key in _chars: return _chars[key]
    svg = Svg(SW, SH); drawfn(svg)
    img = svg.raster(1.0)
    if len(_chars) > 60: _chars.pop(next(iter(_chars)))
    _chars[key] = img
    return img

def overlay(drawfn):
    svg = Svg(SW, SH); drawfn(svg)
    if not svg.els: return None
    return svg.raster(1.0)

# ------------------------------------------------------------------ grading
def tint(img, mul=(1, 1, 1), add=(0, 0, 0)):
    a = np.asarray(img).astype(np.float32)
    a[..., :3] = a[..., :3] * np.array(mul, np.float32) + np.array(add, np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

def stone_grade(img, amt):
    """Turn a character raster to river-rock grey: luminance remapped to a cobalt-cream stone ramp; ink stays dark."""
    if amt <= 0: return img
    a = np.asarray(img).astype(np.float32)
    lum = (a[..., 0] * 0.3 + a[..., 1] * 0.55 + a[..., 2] * 0.15) / 255.0
    dark = np.array([int(COBALT_D[i:i + 2], 16) for i in (1, 3, 5)], np.float32) * 0.55 + 20
    lite = np.array([int(hexmix(CREAM, COBALT_L, 0.35)[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    t = np.clip((lum - 0.05) * 1.6, 0, 1)[..., None]
    rock = dark * (1 - t) + lite * t
    a[..., :3] = a[..., :3] * (1 - amt) + rock * amt
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

# ------------------------------------------------------------------ finish
_rng_grain = np.random.default_rng(7)
_mottle = None
def finish(frame, fi):
    global _mottle
    img = frame.convert("RGB")
    # ~1px ink softening, then a gentle pale-rim unsharp so lines stay crisp but organic
    img = img.filter(ImageFilter.GaussianBlur(0.55)).filter(ImageFilter.UnsharpMask(radius=2.2, percent=45, threshold=2))
    # soft colour blur + 1px channel offset, luminance kept crisp
    ycc = img.convert("YCbCr"); y, cb, cr_ = ycc.split()
    cb = cb.filter(ImageFilter.GaussianBlur(1.3)); cr_ = cr_.filter(ImageFilter.GaussianBlur(1.3))
    img = Image.merge("YCbCr", (y, cb, cr_)).convert("RGB")
    a = np.asarray(img).astype(np.float32)
    a[..., 0] = np.roll(a[..., 0], 1, axis=1); a[..., 2] = np.roll(a[..., 2], -1, axis=1)
    # organic fill mottling (slow-drifting low-frequency noise)
    if _mottle is None:
        n = np.random.default_rng(3).normal(0, 1, (H // 40 + 2, W // 40 + 2)).astype(np.float32)
        _mottle = np.asarray(Image.fromarray(((n * 30) + 128).clip(0, 255).astype(np.uint8)).resize((W + 80, H + 80), Image.BICUBIC)).astype(np.float32) / 128.0 - 1
    ox = int(20 + 18 * math.sin(fi * 0.013)); oy = int(20 + 18 * math.cos(fi * 0.011))
    a *= (1 + 0.035 * _mottle[oy:oy + H, ox:ox + W])[..., None]
    # warm film tone, lifted darks toward sepia ink
    a = a * np.array([1.02, 1.0, 0.95], np.float32)
    lift = np.array([23, 11, 8], np.float32)
    a = lift + a * (1 - lift / 255.0)
    # vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if not hasattr(finish, "vig"):
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2)
        finish.vig = (1 - 0.28 * np.clip(r - 0.45, 0, 1) ** 1.4)[..., None].astype(np.float32)
    a *= finish.vig
    # fine luminance grain
    g = _rng_grain.normal(0, 4.2, (H, W)).astype(np.float32)[..., None]
    a += g
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")

def motion_blur_x(img, px):
    if abs(px) < 1: return img
    a = np.asarray(img).astype(np.float32); acc = np.zeros_like(a); n = 9
    for k in range(n):
        acc += np.roll(a, int(px * (k / (n - 1) - 0.5)), axis=1)
    return Image.fromarray((acc / n).astype(np.uint8), img.mode)

# ------------------------------------------------------------------ captions
def caption_chunks(words):
    """1-3 word chunks, breaking after punctuation, synced to word start times."""
    chunks = []; cur = []
    for i, w in enumerate(words):
        cur.append(w)
        end_punct = w["raw"].rstrip('"').endswith((".", ",", ":", "?", "!")) or w["raw"].endswith("...")
        if end_punct or len(cur) == 3 or (len(cur) == 2 and i + 1 < len(words) and len(words[i + 1]["w"]) > 6):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    out = []
    for i, c in enumerate(chunks):
        text = " ".join(x["raw"].replace('"', "").replace("...", "") for x in c).strip()
        text = text.rstrip(",:")
        t0 = c[0]["s"] - 0.04
        t1 = chunks[i + 1][0]["s"] - 0.04 if i + 1 < len(chunks) else c[-1]["e"] + 1.0
        if t1 - c[-1]["e"] > 0.7: t1 = c[-1]["e"] + 0.5
        out.append((t0, t1, text))
    return out

_capimg = {}
def caption_img(text):
    if text in _capimg: return _capimg[text]
    f = ImageFont.truetype(FONT, 84)
    bb = f.getbbox(text, stroke_width=10)
    im = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((20 - bb[0] + 5, 25 - bb[1] + 7), text, font=f, fill=(23, 11, 8, 170), stroke_width=10, stroke_fill=(23, 11, 8, 170))   # drop shadow
    d.text((20 - bb[0], 25 - bb[1]), text, font=f, fill="#ffe21a", stroke_width=10, stroke_fill="#170b08")
    _capimg[text] = im
    return im

def burn_caption(frame, t, chunks, y=1475):
    for t0, t1, text in chunks:
        if t0 <= t < t1:
            im = caption_img(text)
            k = min(1.0, (t - t0) * FPS / 3.0)          # 3-frame pop-in
            sc = 0.82 + 0.18 * (1 - (1 - k) ** 2) + 0.04 * math.sin(k * math.pi)
            w2, h2 = int(im.width * sc), int(im.height * sc)
            im2 = im.resize((w2, h2), Image.LANCZOS)
            if k < 1:
                al = np.asarray(im2).copy(); al[..., 3] = (al[..., 3] * k).astype(np.uint8); im2 = Image.fromarray(al)
            frame.paste(im2, (W // 2 - w2 // 2, y - h2 // 2), im2)
            break
    return frame
