import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter
from shots import *

_S = None
def SETS_():
    global _S
    if _S is None: _S = SETS.build_all()
    return _S

_blurcache = {}
def blurred_part(p, r):
    key = (id(p), r)
    if key not in _blurcache: _blurcache[key] = p.img.filter(ImageFilter.GaussianBlur(r * SC))
    return _blurcache[key]

def shot_at(t):
    for s in SHOTS:
        if s.t0 <= t < s.t1: return s
    return SHOTS[-1]

WHIP_OUT, WHIP_IN = 2, 3   # 5-frame whips straddling each cut

def compose(s, t, zoom_mul=1.0):
    lt = t - s.t0; d = s.t1 - s.t0
    res = s.fn(t, lt, d)
    cam, acts = res[0], res[1]; opts = res[2] if len(res) > 2 else {}
    cam = (cam[0], cam[1], cam[2] * zoom_mul, cam[3])
    layers = SETS_()[opts.get("set", s.set)]
    fore = layers[3] if (len(layers) == 4 and s.fore) else None
    base = layers[:3]
    cv = canvas((0, 0, 0, 255))
    norm = []
    for e in acts:
        if e[0] == "SINK": norm.append(e); continue
        norm.append((e[0], e[1], e[2] if len(e) > 2 else 1.0, e[3] if len(e) > 3 else False))
    back_acts = [e for e in norm if e[0] != "SINK" and e[2] < 1.0]
    mid_acts = [e for e in norm if e[0] == "SINK" or e[2] >= 1.0]
    for i, L in enumerate(base):
        draw_layer(cv, L, cam, blur=s.blur)
        if L.depth < 1.0 and (i + 1 == len(base) or base[i + 1].depth >= 1.0):
            for p, M, dep, bg in back_acts:
                draw(cv, p, cam_matrix(*cam, depth=dep) @ M)
    Mc = cam_matrix(*cam)
    for e in mid_acts:
        if e[0] == "SINK":
            draw_sunk(cv, e[1], Mc, e[2], e[3], e[4]); continue
        p, M, dep, bg = e
        if bg and s.blur: draw(cv, p, Mc @ M, img=blurred_part(p, s.blur))
        else: draw(cv, p, Mc @ M)
    if fore is not None: draw_layer(cv, fore, cam)
    dim = opts.get("dim", 0.0)
    if dim > 0.001:
        cv = Image.blend(cv, Image.new("RGBA", cv.size, tuple(int(c) for c in (46, 58, 156, 255))), min(dim, 1.0))
    rain = opts.get("rain", 0.0)
    if rain > 0.01:
        rt = rain_tile(); ox = (t * 260) % 560; oy = (t * 1500) % 880
        ov = canvas()
        for i in range(-1, 4):
            for j in range(-1, 3):
                draw(ov, rt, T(i * 560 - ox, j * 880 + oy) @ S(0.8))
        if rain < 0.99:
            a = np.asarray(ov).copy(); a[..., 3] = (a[..., 3] * rain).astype(np.uint8); ov = Image.fromarray(a)
        cv.alpha_composite(ov)
    fl = opts.get("flash", 0.0)
    if fl > 0.01:
        cv = Image.blend(cv, Image.new("RGBA", cv.size, (255, 255, 255, 255)), 0.55 * fl)
    return cv

def whip_fx(img, k, kind, direction=1):
    if k <= 0: return img
    a = np.asarray(img.convert("RGB"), np.float32); acc = np.zeros_like(a); n = 9
    if kind == "blur":
        span = int(140 * k)
        for i in range(n): acc += np.roll(a, int(direction * (i - n / 2) * span / n), axis=1)
        out = acc / n
    else:
        im = Image.fromarray(a.astype(np.uint8))
        for i in range(n):
            sc = 1 + 0.16 * k * i / n; w2, h2 = int(W * sc), int(H * sc)
            z = im.resize((w2, h2), Image.BILINEAR).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
            acc += np.asarray(z, np.float32)
        out = acc / n
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")

# ---------------------------------------------------------------- captions (phrase-aware chunks of 1 to 3 words)
FUNC = {"the", "a", "an", "of", "on", "in", "to", "and", "his", "are", "is", "as", "with", "from", "he", "one", "so", "no", "was", "but", "what", "if", "her"}
def _split(seg):
    n = len(seg)
    if n <= 3: return [seg]
    sizes = {4: [2, 2], 5: [3, 2], 6: [3, 3], 7: [3, 2, 2], 8: [3, 3, 2], 9: [3, 3, 3]}.get(n) or ([3] * (n // 3) + ([n % 3] if n % 3 else []))
    out, i = [], 0
    for sz in sizes: out.append(seg[i:i + sz]); i += sz
    for k in list(range(len(out) - 1)) * 2:
        while len(out[k]) > 1 and out[k][-1]["w"].lower().strip(",.!?") in FUNC and len(out[k + 1]) < 3:
            out[k + 1].insert(0, out[k].pop())
    return [c for c in out if c]

def caption_chunks():
    segs, cur = [], []
    for i, w in enumerate(WORDS):
        cur.append(w); nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
        if w["w"][-1] in ".,!?" or nxt is None or nxt["s"] - w["e"] > 0.3: segs.append(cur); cur = []
    chunks = []
    for sg in segs:
        for c in _split(sg): chunks.append(dict(text=" ".join(x["w"].strip(",") for x in c), s=c[0]["s"], e=c[-1]["e"]))
    for i, c in enumerate(chunks):
        c["end"] = min(chunks[i + 1]["s"], c["e"] + 0.5) if i + 1 < len(chunks) else c["e"] + 0.6
    return chunks
CHUNKS = caption_chunks()

def frame(fi, with_caption=True):
    t = fi / FPS; s = shot_at(t); zm = 1.0; k = 0.0; kind = "zoom"; direc = 1
    idx = SHOTS.index(s)
    if idx + 1 < len(SHOTS):
        fe = int(round(s.t1 * FPS)) - fi
        if 0 < fe <= WHIP_OUT:
            k = (WHIP_OUT - fe + 1) / (WHIP_OUT + 1); nxt = SHOTS[idx + 1]; kind = "zoom" if nxt.set == s.set else "blur"; zm = 1 + 0.15 * k
    if idx > 0:
        fs = fi - int(round(s.t0 * FPS))
        if 0 <= fs < WHIP_IN:
            k = 1 - fs / WHIP_IN; prv = SHOTS[idx - 1]; kind = "zoom" if prv.set == s.set else "blur"; zm = 1 + 0.15 * k; direc = -1
    raw = whip_fx(compose(s, t, zm), k, kind, direc)
    out = finish(raw, fi)
    if with_caption:
        for c in CHUNKS:
            if c["s"] <= t < c["end"]:
                caption(out, c["text"], int((t - c["s"]) * FPS)); break
    return out

def render_shot(i, outdir):
    s = SHOTS[i]; f0, f1 = int(round(s.t0 * FPS)), int(round(s.t1 * FPS))
    fn = os.path.join(outdir, "shot%02d.mp4" % (i + 1))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", fn], stdin=subprocess.PIPE)
    for fi in range(f0, f1): p.stdin.write(frame(fi).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    return fn

if __name__ == "__main__":
    outdir = sys.argv[1]; ids = [int(x) for x in sys.argv[2:]]
    os.makedirs(outdir, exist_ok=True)
    for i in ids: print(render_shot(i, outdir), flush=True)
