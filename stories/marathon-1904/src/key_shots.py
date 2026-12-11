"""Larger stills of the key shots (the start line, the poisoning, the finish) for hand review.
Uses shot_stills' staging. Writes docs/key_shots.png (20 stills, 540 x 960 each)."""
import os, re
from PIL import Image, ImageDraw, ImageFont
import shot_stills as S
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, "..", "docs")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KEY = list(range(1, 10)) + list(range(37, 43)) + list(range(56, 61))
rows = []
for line in open(os.path.join(DOCS, "shot_list.md")):
    m = re.match(r"\| (\d+) \| \S+-\S+ \| (\w+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", line)
    if m:
        rows.append((int(m.group(1)), m.group(2), m.group(3).strip(), m.group(4).strip(), m.group(5).strip()))
byn = {r[0]: r for r in rows}
W2, H2, COLS = 540, 960, 5
out = Image.new("RGB", (COLS * (W2 + 12) + 12, ((len(KEY) + COLS - 1) // COLS) * (H2 + 40) + 50), (236, 230, 216))
dr = ImageDraw.Draw(out)
dr.text((12, 12), "KEY SHOTS - hand staging review (auto-staged)", font=ImageFont.truetype(FONT, 26), fill=(23, 11, 8))
for i, n in enumerate(KEY):
    _, frame, who, expr, action = byn[n]
    idx = n - 1
    still = S.stage(frame, who, expr, S.SET_OF_SHOT[idx], S.props_for(who + " " + action)).convert("RGB").resize((W2, H2))
    x = 12 + (i % COLS) * (W2 + 12); y = 50 + (i // COLS) * (H2 + 40)
    out.paste(still, (x, y))
    dr.text((x, y + H2 + 6), "%d  %s  %s" % (n, frame, action[:48]), font=ImageFont.truetype(FONT, 17), fill=(23, 11, 8))
out.save(os.path.join(DOCS, "key_shots.png"))
print("ok", out.size)
