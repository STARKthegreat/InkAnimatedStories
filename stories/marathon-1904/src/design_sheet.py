"""Design sheet for 'He Drank Rat Poison for Gold' (1904 Olympic marathon).
Rebuilt from the style summary of the reference Short (vidIQ walkthrough, 2026-12-01).
Palette hexes are the reference's estimates, not sampled pixels: sample real frames before locking.
Cast drawings are NOT built yet: the cast section shows silhouette specs and marks each figure as pending."""
import os, textwrap
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")
FONT = os.path.join("/usr/share/fonts/truetype/dejavu", "DejaVuSans-Bold.ttf")
FONT_R = os.path.join("/usr/share/fonts/truetype/dejavu", "DejaVuSans.ttf")
W, H = 2160, 3900
INK = (23, 11, 8)
PAPER = (236, 230, 216)

def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def F(n, bold=True): return ImageFont.truetype(FONT if bold else FONT_R, n)

sheet = Image.new("RGB", (W, H), PAPER)
dr = ImageDraw.Draw(sheet)

def text(x, y, t, n=30, bold=True, col=INK): dr.text((x, y), t, font=F(n, bold), fill=col)

def header(y, t): text(60, y, t, 44); dr.line((60, y + 60, W - 60, y + 60), fill=INK, width=4)

# ---------------------------------------------------------------- title
text(60, 40, "HE DRANK RAT POISON FOR GOLD  -  DESIGN SHEET  (v2)", 58)
text(60, 120, "Rebuilt to match the reference Short's style. Approve the changes marked NEW.", 28, bold=False)

# ---------------------------------------------------------------- palette
header(190, "PALETTE   (NEW: midnight blue, slate teal, coral skin)")
text(60, 262, "Reference hexes are estimates from vidIQ, not sampled pixels. Sample real frames before locking.", 22, bold=False)
PAL = [("MIDNIGHT BLUE", "#1a3b8b", "sky + night, cast coats"),
       ("SLATE TEAL", "#3d6878", "trainer coats, vests (NEW)"),
       ("CRIMSON", "#c83228", "poison vial, finish tape"),
       ("TERRACOTTA", "#d84a38", "shirts, road dust accents"),
       ("SAND GOLD", "#e6b34a", "gold medal, wheat, dust"),
       ("CAPTION YELLOW", "#ffd836", "captions only (outline black)"),
       ("CORAL SKIN", "#e08080", "whole cast flesh (NEW, replaces salmon)"),
       ("CREAM", "#efe3cf", "singlets, bunting"),
       ("INK", "#170b08", "all line work (3 to 5 px at 1080 wide)")]
for i, (name, h, role) in enumerate(PAL):
    col = (i % 5) * 420 + 60; row = (i // 5) * 290 + 300
    dr.rounded_rectangle((col, row, col + 380, row + 170), 18, fill=hx(h), outline=INK, width=4)
    text(col, row + 190, name, 28)
    text(col, row + 228, h, 26, bold=False)
    for j, ln in enumerate(textwrap.wrap(role, 30)): text(col, row + 258 + j * 26, ln, 22, bold=False)

# ---------------------------------------------------------------- captions
header(950, "CAPTIONS   (NEW: 2 to 4 words, lower third)")
frame_x, frame_y, frame_w, frame_h = 60, 1060, 540, 960
dr.rectangle((frame_x, frame_y, frame_x + frame_w, frame_y + frame_h), fill=(90, 110, 150), outline=INK, width=4)
text(frame_x + 20, frame_y + 16, "9:16 frame (lower third)", 22, bold=False, col=(255, 255, 255))
cap_y = frame_y + int(frame_h * 0.72)
for k, line in enumerate(["HE DRANK", "RAT POISON"]):
    f = F(60)
    w = dr.textlength(line, font=f)
    x = frame_x + (frame_w - w) / 2; y = cap_y + k * 74
    dr.text((x, y), line, font=f, fill=(0, 0, 0), stroke_width=7, stroke_fill=(0, 0, 0))
    dr.text((x, y), line, font=f, fill=hx("#ffd836"))
text(660, 1080, "Caption rules", 34)
rules = ["Fill #ffd836, outline black, about 6 px at 1080 wide.",
         "Centre, about 20% above the bottom edge, clear of the frame sides.",
         "2 to 4 words per block, timed to the spoken word.",
         "Hold each block until the next one starts; no blank gaps.",
         "Reference: 2 to 4 words per block. Our Troy and Wanjiru captions used 1 to 3 words."]
for i, r in enumerate(rules): text(660, 1140 + i * 58, "- " + r, 26, bold=False)

# ---------------------------------------------------------------- pacing
header(2080, "PACING   (NEW: 0.8 to 1.5 s per shot)")
text(60, 2160, "88 s at 0.8 to 1.5 s per shot needs 59 to 110 shots. The earlier estimate of 45 to 55 was wrong.", 26, bold=False)
text(60, 2200, "Plan: about 60 shots at roughly 1.5 s each, using the reference's five beats.", 26, bold=False)
beats = [("THE LINE-UP", 0, 15), ("THE CHAOS", 15, 38), ("THE DETOUR", 38, 52), ("THE CRASH", 52, 70), ("THE FINISH", 70, 88)]
bx, by, bw, bh = 60, 2280, 2040, 110
total = 88.0
for i, (name, a, b) in enumerate(beats):
    x0 = bx + bw * a / total; x1 = bx + bw * b / total
    col = [hx("#1a3b8b"), hx("#c83228"), hx("#3d6878"), hx("#e6b34a"), hx("#d84a38")][i]
    dr.rectangle((x0, by, x1, by + bh), fill=col, outline=INK, width=4)
    text(x0 + 10, by + 40, name, 22, col=(255, 255, 255) if i in (0, 1, 2, 4) else INK)
    text(x0 + 10, by + bh + 14, "%d-%d s" % (a, b), 22, bold=False)

# ---------------------------------------------------------------- cast
header(2560, "CAST   (drawn: neutral portraits; expressions in docs/cast_sheet.png)")
KEY = ["hicks", "lucas", "lorz", "carvajal", "dog"]
CAST = [("THOMAS HICKS", "lead, wiry, pear-shaped head, wild hair tufts, drooping walrus moustache; 6 expressions"),
        ("CHARLES LUCAS", "trainer, towering skull, straw boater, cobalt coat with gold vest; 5 expressions"),
        ("FRED LORZ", "rival, huge square lantern jaw, slicked pompadour, striped singlet; 5 expressions"),
        ("FELIX CARVAJAL", "postman, round lumpy face, tilted beret, trousers chopped at the knee; 5 expressions"),
        ("STRAY DOG", "barbed fur outline, heavy jaw, pointed ear, snapping teeth")]
for i, (name, spec) in enumerate(CAST):
    col = (i % 3) * 700 + 60; row = (i // 3) * 360 + 2640
    dr.rounded_rectangle((col, row, col + 640, row + 300), 18, fill=(255, 255, 255), outline=INK, width=4)
    portrait = Image.open(os.path.join(DOCS, "portrait_%s.png" % KEY[i])).convert("RGBA")
    portrait = portrait.resize((int(portrait.width * 260 / portrait.height), 260))
    sheet.paste(portrait, (col + 20, row + 20), portrait)
    dr.rectangle((col + 20, row + 20, col + 20 + portrait.width, row + 280), outline=INK, width=3)
    text(col + 230, row + 26, name, 28)
    for j, ln in enumerate(textwrap.wrap(spec, 34)[:5]): dr.text((col + 230, row + 80 + j * 26), ln, font=F(20, False), fill=INK)

# ---------------------------------------------------------------- sets & sound
header(3360, "SETS AND SOUND")
SETS = ["FRANCIS FIELD START LINE: stone masonry, bunting, crimson finish tape, moody diagonal track shadow",
        "ST LOUIS DIRT ROAD: blazing dirt, branching cracks, dust billows, fence posts, weeds",
        "ROADSIDE ORCHARD: diagonal light through cool leaves, crimson apples, gnarled bark ticks",
        "MANAGER'S ROADSTER: bevelled 1904 touring car, brass glint, exhaust puffs",
        "SOUND: low drone building tension in the crowd and dust; calm string motif for the finish; dog barks, coins, pistol shot on beat"]
for i, s in enumerate(SETS):
    for j, ln in enumerate(textwrap.wrap("- " + s, 95)): text(60, 3440 + i * 70 + j * 30, ln if j == 0 else "  " + ln, 24, bold=False)

sheet = sheet.crop((0, 0, W, 3840))
sheet.save(os.path.join(DOCS, "design_sheet.png"))
print("ok", sheet.size)
