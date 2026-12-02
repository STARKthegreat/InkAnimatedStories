"""Thumbnails of the four marathon sets, to check them at a glance. Writes docs/sets_sheet.png."""
import os
from PIL import Image, ImageDraw, ImageFont
from sets import build_all, SW, SH, LZ
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, "..", "docs")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TW, TH = 380, 633
sets = build_all()
sheet = Image.new("RGB", (len(sets) * (TW + 30) + 30, TH + 120), (236, 230, 216))
dr = ImageDraw.Draw(sheet)
for i, (name, layers) in enumerate(sets.items()):
    canvas = Image.new("RGBA", (SW * 1, SH * 1), (0, 0, 0, 255))
    for L in sorted(layers, key=lambda L: L.depth):
        canvas.alpha_composite(L.img.resize((SW, SH)).convert("RGBA"))
    thumb = canvas.convert("RGB").resize((TW, TH))
    x = 30 + i * (TW + 30)
    sheet.paste(thumb, (x, 80))
    dr.text((x, 40), name.upper(), font=ImageFont.truetype(FONT, 30), fill=(23, 11, 8))
sheet.save(os.path.join(DOCS, "sets_sheet.png"))
print("ok", sheet.size)
