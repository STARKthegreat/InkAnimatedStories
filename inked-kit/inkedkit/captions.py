"""Captions of one to three words, timed to the narrator."""
import math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .film import STORY, FPS, W

def chunks():
    """(start, end, text) from the story's words, breaking after punctuation."""
    words = json.load(open(STORY.words)) if STORY.words else []; group = []; cur = []
    for i, w in enumerate(words):
        cur.append(w); stop = w["raw"].rstrip('"').endswith((".", ",", ":", "?", "!"))
        if stop or len(cur) == 3 or (len(cur) == 2 and i + 1 < len(words) and len(words[i + 1]["w"]) > 6): group.append(cur); cur = []
    if cur: group.append(cur)
    out = []
    for i, c in enumerate(group):
        text = " ".join(x["raw"].replace('"', "").replace("...", "") for x in c).strip().rstrip(",:"); t0 = c[0]["s"] - .04; t1 = group[i + 1][0]["s"] - .04 if i + 1 < len(group) else c[-1]["e"] + 1.
        out.append((t0, c[-1]["e"] + .5 if t1 - c[-1]["e"] > .7 else t1, text))
    return out

_im = {}
def picture(text, size=84, fill=None):
    k = (text, size, fill)
    if k not in _im:
        f = ImageFont.truetype(STORY.font, size) if STORY.font else ImageFont.load_default(size); b = f.getbbox(text, stroke_width=10); im = Image.new("RGBA", (int(b[2] - b[0] + 40), int(b[3] - b[1] + 50)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((20 - b[0] + 5, 25 - b[1] + 7), text, font=f, fill=(23, 11, 8, 170), stroke_width=10, stroke_fill=(23, 11, 8, 170)); d.text((20 - b[0], 25 - b[1]), text, font=f, fill=fill or STORY.fill, stroke_width=10, stroke_fill=STORY.stroke); _im[k] = im
    return _im[k]

def burn(frame, t, ch, y):
    """Put the caption for time t on a PIL frame, with a three-frame pop, and any note the story shows then."""
    for t0, t1, text, h, *size in STORY.notes: put(frame, t, [(t0, t1, text)], h, *(size or [76]), "#ffffff")
    return put(frame, t, ch, y)
def put(frame, t, ch, y, size=84, fill=None):
    for t0, t1, text in ch:
        if t0 <= t < t1:
            im = picture(text, size, fill); k = min(1., (t - t0) * FPS / 3.); s = .82 + .18 * (1 - (1 - k) ** 2) + .04 * math.sin(k * math.pi); w, h = int(im.width * s), int(im.height * s); im = im.resize((w, h), Image.LANCZOS)
            if k < 1: a = np.asarray(im).copy(); a[..., 3] = (a[..., 3] * k).astype(np.uint8); im = Image.fromarray(a)
            frame.paste(im, (W // 2 - w // 2, y - h // 2), im); break
    return frame
