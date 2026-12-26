"""Render frames / key stills.
  python3 render.py stills OUT.png            contact sheet: one key still per shot
  python3 render.py frames OUTDIR i0 i1       frames i0..i1-1 as PNG (finished + captioned)
"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from engine import *
from shots import SHOTS, END
import sets as SETS

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "..", "audio", "words.json")))
CHUNKS = caption_chunks(WORDS)

def shot_index(t):
    for i, s in enumerate(SHOTS):
        if s.t0 <= t < s.t1: return i
    return len(SHOTS) - 1

def compose(s, t):
    lt = t - s.t0
    spec = s.fn(lt)
    cam = clamp_cam(spec["cam"])
    blur = spec.get("blur", 0)
    frame = Image.new("RGBA", (W, H), (23, 11, 8, 255))
    layers = set_layers(s.set)
    has_chars = bool(spec.get("chars"))
    def put(img, M):
        frame.alpha_composite(warp(img, M))
    back_done = False
    def do_back():
        if spec.get("back"):
            ov = overlay(spec["back"])
            if ov is not None:
                if blur > 0: ov = ov.filter(ImageFilter.GaussianBlur(blur * 0.4))
                put(ov, cam_matrix(cam, spec.get("back_depth", 0.95)))
    for L in layers:
        if L.depth > 1.0:
            continue
        r = blur * (1.0 - 0.35 * L.depth) if L.depth < 0.99 else blur * 0.3
        M = cam_matrix(cam, L.depth)
        if L.depth < 0.99 and (spec.get("bgx") or spec.get("bgy")): M = T(spec.get("bgx", 0) * (0.4 + L.depth), spec.get("bgy", 0) * (0.4 + L.depth)) @ M
        if L.depth < 0.1: M = T(55 * math.sin(t * 0.15) - 55 * math.sin(s.t0 * 0.15) * 0, 0) @ M      # slow cloud drift
        put(blurred(L, r), M)
        li = layers.index(L)
        if (s.set in ("battle", "village", "night", "river") and li == 1) or (s.set == "hut" and li == 0):
            ov = overlay(life(s.set, t))
            if ov is not None:
                if blur > 0: ov = ov.filter(ImageFilter.GaussianBlur(blur * (0.8 if s.set != "hut" else 0.4)))
                Ml = cam_matrix(cam, 0.3 if s.set != "hut" else 0.85)
                if spec.get("bgx") or spec.get("bgy"): Ml = T(spec.get("bgx", 0) * 0.7, spec.get("bgy", 0) * 0.7) @ Ml
                put(ov, Ml)
    do_back()
    for c in spec.get("chars", []):
        img = char_img(c["key"], c["draw"])
        if c.get("stone", 0) > 0: img = stone_grade(img, c["stone"])
        if c.get("grade"): img = tint(img, **c["grade"])
        pv = np.array(c["pivot"], float)
        br = 0.0 if c.get("still") else 0.006 * math.sin(c.get("breath", lt) * 2.1)
        P = T(pv[0] + c["dx"], pv[1] + c["dy"]) @ Rm(c["rot"]) @ Sm(c["sc"], c["sc"] * (1 + br)) @ T(-pv[0], -pv[1])
        Mc = np.linalg.inv(P) @ cam_matrix(cam, 1.0)
        im = warp(img, Mc)
        frame.alpha_composite(rim_light(im, spec.get("rim_set", s.set)) if c.get("rim", True) else im)
        if spec.get("fx_char") and c is spec["chars"][0]:
            ov = overlay(spec["fx_char"])
            if ov is not None: put(ov, np.linalg.inv(P) @ cam_matrix(cam, 1.0))
    if spec.get("fx"):
        ov = overlay(spec["fx"])
        if ov is not None: put(ov, cam_matrix(cam, 1.0))
    for L in layers:
        if L.depth <= 1.0: continue
        M = cam_matrix(cam, L.depth)
        k = 0.018 * math.sin(t * 1.9) + 0.008 * math.sin(t * 4.3)          # wind: grass tips sway, roots stay put
        M = np.array([[1, k, -k * SH], [0, 1, 0], [0, 0, 1.0]]) @ M
        put(blurred(L, max(blur * 0.8, L.blur)), M)
    if spec.get("grade_all"): frame = tint(frame, **spec["grade_all"])
    fo = spec.get("fade_out")
    if fo and lt > fo[0]:
        k = min(1, (lt - fo[0]) / (fo[1] - fo[0]))
        frame = Image.blend(frame, Image.new("RGBA", (W, H), (23, 11, 8, 255)), k)
    return frame

def frame_at(fi, captions=True):
    t = fi / FPS
    i = shot_index(t); s = SHOTS[i]
    img = compose(s, t)
    # dissolve into a shot whose transition says so
    if "dissolve" in s.trans and t - s.t0 < 6 / FPS and i > 0:
        k = (t - s.t0) / (6 / FPS)
        img = Image.blend(compose(SHOTS[i - 1], t), img, k)
    # whip pans straddling cuts into a WHIP shot (2 frames out, 3 frames in)
    blurpx = 0
    if i + 1 < len(SHOTS) and SHOTS[i + 1].trans.startswith("WHIP"):
        f_to = (SHOTS[i + 1].t0 - t) * FPS
        if f_to <= 2.01: blurpx = {2: 70, 1: 160}.get(int(round(f_to)), 160)
    if s.trans.startswith("WHIP"):
        f_in = (t - s.t0) * FPS
        if f_in < 3: blurpx = [170, 90, 35][int(f_in)]
    if blurpx:
        img = motion_blur_x(img, blurpx)
    out = finish(img, fi)
    if captions: out = burn_caption(out, t, CHUNKS, y=getattr(s, "cap_y", 1475))
    return out

KEY = [1.2, 0.9, 1.9, 0.9, 1.7, 0.6, 0.7, 0.6, 0.6, 1.0, 1.9, 1.0, 0.5, 1.2, 2.4, 1.2, 1.0, 1.0]

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        out = sys.argv[2]
        th_w, th_h = 300, 533; cols = 7
        rows = math.ceil(len(SHOTS) / cols)
        F = lambda n: ImageFont.truetype(FONT, n)
        sheet = Image.new("RGB", (cols * (th_w + 30) + 30, rows * (th_h + 170) + 130), "#e9dcc0")
        d = ImageDraw.Draw(sheet)
        d.text((30, 30), "He Couldn't Be Killed Until He Got Married  ·  shot list contact sheet (one key still per shot)", font=F(40), fill="#170b08")
        os.makedirs(os.path.join(HERE, "..", "docs", "stills"), exist_ok=True)
        for i, s in enumerate(SHOTS):
            t = s.t0 + (s.t1 - s.t0) * 0.62
            im = frame_at(int(round(t * FPS)))
            im.save(os.path.join(HERE, "..", "docs", "stills", "shot%02d.png" % (i + 1)))
            r, c = divmod(i, cols)
            x, y = 30 + c * (th_w + 30), 110 + r * (th_h + 170)
            sheet.paste(im.resize((th_w, th_h), Image.LANCZOS), (x, y))
            d.rectangle((x, y, x + th_w, y + th_h), outline="#170b08", width=3)
            d.text((x, y + th_h + 8), "%02d  %s  %.2f-%.2fs" % (i + 1, s.framing, s.t0, s.t1), font=F(22), fill="#4d140a")
            words = s.words if len(s.words) < 40 else s.words[:38] + "..."
            d.text((x, y + th_h + 38), words, font=F(20), fill="#170b08")
            d.text((x, y + th_h + 66), s.trans, font=F(18), fill="#6e1610")
            print("still", i + 1, flush=True)
        sheet.save(out, quality=90)
    elif mode == "frames":
        od, a, b = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        os.makedirs(od, exist_ok=True)
        for fi in range(a, b):
            frame_at(fi).save(os.path.join(od, "f%05d.png" % fi), compress_level=1)
            if fi % 30 == 0: print("frame", fi, flush=True)
