"""First-pass contact sheet: one still per shot of docs/shot_list.md, staged automatically.
Set from the shot's description; named characters placed by framing (CU, MED, WIDE) with the expression from the list.
Rough layout check only: hand staging comes after this. Writes docs/shot_contact_sheet.png."""
import os, re
from PIL import Image, ImageDraw, ImageFont
from sets import build_all, SW, SH
from cast_marathon import head_for, portrait, CHARACTERS
from props_marathon import prop, props_for
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, "..", "docs")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 1080, 1920
TW, TH = 216, 384
COLS = 6

SETS = build_all()
def set_image(name):
    canvas = Image.new("RGBA", (SW, SH), (0, 0, 0, 255))
    for L in sorted(SETS[name], key=lambda L: L.depth):
        canvas.alpha_composite(L.img.resize((SW, SH)).convert("RGBA"))
    return canvas.resize((W, int(SH * W / SW)))

CHAR_KEYS = [("hicks", "hicks"), ("lucas", "lucas"), ("trainer", "lucas"), ("lorz", "lorz"), ("carvajal", "carvajal"),
             ("postman", "carvajal"), ("dog", "dog"), ("dogs", "dog"), ("doctor", "doctor"), ("doctors", "doctor"), ("runners", "runner"), ("runner", "runner"), ("crowd", "crowd")]
def who_chars(text):
    t = text.lower(); out = []
    for key, who in CHAR_KEYS:
        if re.search(r"\b%s\b" % key, t) and who not in out: out.append(who)
    # "two trainers" is the trainer plus a second trainer
    if re.search(r"\btwo trainers\b", t) and "trainer2" not in out: out.append("trainer2")
    return out

# the set for each script line (see docs/script.txt); each line's shots all use it
LINE_SET = ["field", "field", "field", "field", "field",      # 1-5: the line-up and the start
            "road", "road", "road", "road", "road", "road",   # 6-11: dust, water, dogs, Carvajal arrives
            "orchard", "road",                                # 12: the apples and the nap; 13: Lorz quits
            "roadster", "roadster", "field",                  # 14-15: the car; 16: officials boo him
            "field", "road", "field", "road", "road",         # 17-21: Hicks falls; the poison; staggering
            "road", "field", "field", "field", "field"]          # 22-26: the brandy; the finish; the trophy
TARGET = [2, 3, 1, 2, 2, 3, 2, 2, 3, 2, 2, 3, 2, 3, 3, 2, 2, 2, 1, 3, 2, 4, 2, 2, 2, 3]
SET_OF_SHOT = [LINE_SET[i] for i, c in enumerate(TARGET) for _ in range(c)]

def pick_set(text):
    t = text.lower()
    if re.search(r"roadster|car\b|bonnet|touring", t): return "roadster"
    if re.search(r"orchard|apple|asleep|grass|trees?", t): return "orchard"
    if re.search(r"road|dust|dogs|fence|trousers|sprint", t): return "road"
    return "field"

def pick_expr(who, expr):
    states = CHARACTERS[who]
    first = re.split(r",| then |/", expr)[0].strip()
    if who == "dog":
        return "snarl" if first in ("anger", "fear", "shock", "grief", "-", "") else "friendly"
    return first if first in states else states[0]

FRAME_H = {"CU": 1250, "MED": 820, "WIDE": 580, "INSERT": 0}
def stage(frame, text, expr, set_name, props=()):
    img = set_image(set_name).copy()
    chars = who_chars(text)
    if chars and frame in FRAME_H and FRAME_H[frame]:
        h = FRAME_H[frame]
        slots = [W * 0.5] if len(chars) == 1 else [W * 0.32, W * 0.68]
        if chars == ["crowd"]:
            # the crowd is a wide strip: bigger, and set to the left so a prop can sit on the right
            h = int(h * 1.5); slots = [W * 0.3]
        for who, cx in zip(chars[:2], slots):
            p = portrait(head_for(who, pick_expr(who, expr)), 1.0)
            scale = h / p.height
            p = p.resize((int(p.width * scale), int(p.height * scale)))
            img.alpha_composite(p, (int(cx - p.width / 2), int(H * 0.82 - p.height)))
    # props sit beside the hands, larger in insert shots
    for k, name in enumerate(props):
        p = prop(name)
        scale = 3.2 if frame == "INSERT" else (2.4 if frame == "CU" else 1.7)
        p = p.resize((int(p.width * scale), int(p.height * scale)))
        x = int(W * 0.7 - p.width / 2) + k * 40
        y = int(H * 0.72 - p.height / 2)
        img.alpha_composite(p, (x, y))
    if frame == "INSERT":
        img = img.crop((int(W * 0.25), int(H * 0.2), int(W * 0.75), int(H * 0.6))).resize((W, H))
    return img.crop((0, 0, W, H)) if img.height >= H else img

def main():
    rows = []
    for line in open(os.path.join(DOCS, "shot_list.md")):
        m = re.match(r"\| (\d+) \| \S+-\S+ \| (\w+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", line)
        if m:
            rows.append((int(m.group(1)), m.group(2), m.group(3).strip(), m.group(4).strip(), m.group(5).strip()))

    sheet_rows = (len(rows) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * (TW + 12) + 12, sheet_rows * (TH + 34) + 60), (236, 230, 216))
    dr = ImageDraw.Draw(sheet)
    dr.text((12, 14), "HE DRANK RAT POISON FOR GOLD - contact sheet (first pass, auto-staged)", font=ImageFont.truetype(FONT, 26), fill=(23, 11, 8))
    assert len(rows) == len(SET_OF_SHOT), (len(rows), len(SET_OF_SHOT))
    for i, (n, frame, who, expr, action) in enumerate(rows):
        still = stage(frame, who, expr, SET_OF_SHOT[i], props_for(who + " " + action)).convert("RGB").resize((TW, TH))
        x = 12 + (i % COLS) * (TW + 12); y = 60 + (i // COLS) * (TH + 34)
        sheet.paste(still, (x, y))
        dr.text((x, y + TH + 6), "%d  %s" % (n, frame), font=ImageFont.truetype(FONT, 16), fill=(23, 11, 8))
    sheet.save(os.path.join(DOCS, "shot_contact_sheet.png"))
    print("ok", len(rows), sheet.size)

if __name__ == "__main__":
    main()
