import os, sys
from render import *
from PIL import ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
cols = 6; tw, th = 300, 533
rows = (len(SHOTS) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw + (cols + 1) * 12, rows * (th + 70) + 90), (232, 238, 236))
dr = ImageDraw.Draw(sheet); F = ImageFont.truetype(FONT, 36); f2 = ImageFont.truetype(FONT, 18)
dr.text((12, 22), "CONTACT SHEET - one still per shot (mid-shot, finished, captioned)", font=F, fill=(23, 11, 8))
for i, s in enumerate(SHOTS):
    tm = s.t0 + (s.t1 - s.t0) * 0.6
    im = frame(int(tm * FPS)).convert("RGB").resize((tw, th))
    x = 12 + (i % cols) * (tw + 12); y = 80 + (i // cols) * (th + 70)
    sheet.paste(im, (x, y))
    dr.text((x, y + th + 4), "%d  %s  %.1f-%.1fs" % (s.n, s.kind, s.t0, s.t1), font=f2, fill=(23, 11, 8))
    dr.text((x, y + th + 26), s.who[:40], font=f2, fill=(60, 40, 40)); print(i + 1, flush=True)
sheet.save(os.path.join(HERE, "..", "docs", "contact_sheet.png"))
