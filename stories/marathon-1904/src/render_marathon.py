"""First marathon draft, silent: 60 shots from docs/shot_list.md, one still per shot with a slow push-in,
captions from the script (3 words at a time, timed inside each line), no narration yet.
Writes video/marathon_draft_silent.mp4 (1080x1920, 30 fps)."""
import os, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import shot_stills as S
from props_marathon import prop, props_for
from sets import SW, SH

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
DOCS = os.path.join(ROOT, "docs"); VID = os.path.join(ROOT, "video")
os.makedirs(VID, exist_ok=True)
FPS, W, H = 30, S.W, S.H
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 66)

# ---- shot timing and framing from the approved list
rows = []
for line in open(os.path.join(DOCS, "shot_list.md")):
    m = re.match(r"\| (\d+) \| (\d\d):(\d\d\.\d)-(\d\d):(\d\d\.\d) \| (\w+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", line)
    if m:
        t0 = int(m.group(2)) * 60 + float(m.group(3)); t1 = int(m.group(4)) * 60 + float(m.group(5))
        rows.append(dict(n=int(m.group(1)), t0=t0, t1=t1, frame=m.group(6), who=m.group(7).strip(),
                         expr=m.group(8).strip(), action=m.group(9).strip()))
assert len(rows) == 60, len(rows)
rows[-1]["t1"] = max(rows[-1]["t1"], 88.0)

# ---- captions: each script line split into chunks of up to 3 words, timed inside its line's shots
lines = [l.strip() for l in open(os.path.join(DOCS, "script.txt")) if l.strip()]
start = next(i for i, l in enumerate(lines) if l.startswith("Two trainers"))
end = next(i for i, l in enumerate(lines) if l.startswith("UNCONFIRMED"))
SCRIPT = lines[start:end]
TARGET = S.TARGET
caps = []; k = 0
for li, text in enumerate(SCRIPT):
    shots = rows[k:k + TARGET[li]]; k += TARGET[li]
    a, b = shots[0]["t0"], shots[-1]["t1"]
    words = text.split()
    chunks = [words[i:i + 3] for i in range(0, len(words), 3)]
    if len(chunks) > 1 and len(chunks[-1]) == 1:
        chunks[-2] += chunks[-1]; chunks.pop()
    dt = (b - a) / len(chunks)
    for c, ch in enumerate(chunks):
        caps.append((a + c * dt, a + (c + 1) * dt - 0.05, " ".join(ch)))

def caption_at(t):
    for s, e, txt in caps:
        if s <= t < e: return txt
    return None

# ---- layers cached once
def full_set(nm):
    canvas = Image.new("RGBA", (SW, SH), (0, 0, 0, 255))
    for L in sorted(S.SETS[nm], key=lambda L: L.depth):
        canvas.alpha_composite(L.img.resize((SW, SH)).convert("RGBA"))
    return canvas.resize((W, H))   # full frame: no black bars at the push-in crop
SETS = {nm: full_set(nm) for nm in ("field", "road", "orchard", "roadster")}
PORTRAIT = {}
def portrait_img(who, expr, h):
    key = (who, expr, h)
    if key not in PORTRAIT:
        p = S.portrait(S.head_for(who, S.pick_expr(who, expr)), 1.0)
        PORTRAIT[key] = p.resize((int(p.width * h / p.height), h))
    return PORTRAIT[key]

def frame_for(row, t):
    """Compose one frame of a shot at time t (seconds)."""
    set_name = S.SET_OF_SHOT[row["n"] - 1]
    base = SETS[set_name]
    # slow push-in across the shot
    prog = min(max((t - row["t0"]) / max(row["t1"] - row["t0"], 0.01), 0.0), 1.0)
    z = 1.0 + 0.06 * prog
    cw, ch = int(W / z), int(H / z)
    img = base.crop(((base.width - cw) // 2, (base.height - ch) // 2, (base.width + cw) // 2, (base.height + ch) // 2)).resize((W, H)).convert("RGBA")
    chars = S.who_chars(row["who"])
    frame = row["frame"]
    bob = 6 * np.sin(2 * np.pi * (t - row["t0"]) * 0.8)
    if chars and frame in S.FRAME_H and S.FRAME_H[frame]:
        h = S.FRAME_H[frame]
        slots = [W * 0.5] if len(chars) == 1 else [W * 0.32, W * 0.68]
        if chars == ["crowd"]:
            h = int(h * 1.5); slots = [W * 0.3]
        for who, cx in zip(chars[:2], slots):
            p = portrait_img(who, row["expr"] if who == chars[0] else "-", int(h))
            img.alpha_composite(p, (int(cx - p.width / 2), int(H * 0.82 - p.height + bob)))
    for k2, name in enumerate(S.props_for(row["who"] + " " + row["action"])):
        p = prop(name)
        scale = 3.2 if frame == "INSERT" else (2.4 if frame == "CU" else 1.7)
        p = p.resize((int(p.width * scale), int(p.height * scale)))
        img.alpha_composite(p, (int(W * 0.7 - p.width / 2) + k2 * 40, int(H * 0.72 - p.height / 2)))
    if frame == "INSERT":
        img = img.crop((int(W * 0.25), int(H * 0.2), int(W * 0.75), int(H * 0.6))).resize((W, H))
    # caption
    txt = caption_at(t)
    if txt:
        d = ImageDraw.Draw(img)
        tw = d.textlength(txt, font=FONT)
        x = (W - tw) / 2; y = int(H * 0.8)
        d.text((x, y), txt, font=FONT, fill=(255, 216, 54, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255))
    return img.convert("RGB")

def main():
    out = os.path.join(VID, "marathon_draft_silent.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    total = int(round(88.0 * FPS))
    for f in range(total):
        t = f / FPS
        row = next(r for r in rows if r["t0"] <= t < r["t1"]) if any(r["t0"] <= t < r["t1"] for r in rows) else rows[-1]
        p.stdin.write(frame_for(row, t).tobytes())
    p.stdin.close(); p.wait()
    print("ok", out, total, "frames")

if __name__ == "__main__":
    main()
