"""Renders the marathon cast: one row per character with every expression, plus a neutral portrait per character
for the design sheet. Writes docs/cast_sheet.png and docs/portrait_<who>.png."""
import os
from PIL import Image, ImageDraw, ImageFont
from cast_marathon import CHARACTERS, head_for, portrait

HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, "..", "docs")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
NAMES = {"hicks": "THOMAS HICKS - lead", "lucas": "CHARLES LUCAS - trainer", "lorz": "FRED LORZ - rival",
         "carvajal": "FELIX CARVAJAL - postman", "dog": "STRAY DOG"}
CELL = 300; LABEL_W = 420
rows = list(CHARACTERS.items())
width = LABEL_W + CELL * max(len(v) for _, v in rows) + 40
height = 140 + len(rows) * (CELL + 60)
sheet = Image.new("RGB", (width, height), (236, 230, 216))
dr = ImageDraw.Draw(sheet)
dr.text((40, 30), "MARATHON CAST - expressions (drawn, first pass)", font=ImageFont.truetype(FONT, 46), fill=(23, 11, 8))
for r, (who, exprs) in enumerate(rows):
    y = 140 + r * (CELL + 60)
    first, _, second = NAMES[who].partition(" - ")
    dr.text((40, y + CELL // 2 - 40), first, font=ImageFont.truetype(FONT, 30), fill=(23, 11, 8))
    if second: dr.text((40, y + CELL // 2 - 4), second, font=ImageFont.truetype(FONT, 26), fill=(23, 11, 8))
    for c, ex in enumerate(exprs):
        im = portrait(head_for(who, ex), 300 / 440)
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
        sheet.paste(bg.convert("RGB"), (LABEL_W + c * CELL, y))
        dr.text((LABEL_W + c * CELL + 10, y + CELL - 4), ex.upper(), font=ImageFont.truetype(FONT, 24), fill=(23, 11, 8))
    # neutral (or first) portrait for the design sheet
    base = "neutral" if "neutral" in exprs else exprs[0]
    portrait(head_for(who, base), 0.5).save(os.path.join(DOCS, "portrait_%s.png" % who))
sheet.save(os.path.join(DOCS, "cast_sheet.png"))
print("ok", sheet.size)
