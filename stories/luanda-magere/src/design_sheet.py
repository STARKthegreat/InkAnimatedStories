"""Cast & set design sheet: locked palette, four leads with signature notes, expression strip, full-figure rig, cattle, six sets."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
from kit import *
from cast import *
import sets as SETS

OUT = sys.argv[1] if len(sys.argv) > 1 else "../docs/design_sheet.png"
FONT = os.path.join(os.path.dirname(__file__), "..", "fonts", "fredoka700.woff")
def F(n): return ImageFont.truetype(FONT, n)
PAPER = "#e9dcc0"
SW_, SH_ = 2400, 4190

sheet = Image.new("RGBA", (SW_, SH_), PAPER)
d = ImageDraw.Draw(sheet)
d.text((60, 40), "He Couldn't Be Killed Until He Got Married", font=F(76), fill=INK)
d.text((60, 135), "Luanda Magere (Luo legend)  ·  cast & set design  ·  locked palette", font=F(40), fill=FINE)

# ---- palette
pal = [("COBALT", COBALT, "night, hills, cool shadow"), ("SKIN", SKIN, "unified skin"), ("SKIN shadow", SKIN_D, "where form turns away"),
       ("SKIN light", SKIN_L, "cheekbone, brow, knuckle"), ("CREAM", CREAM, "ivory, feathers, sky glow"), ("GOLD", GOLD, "grass, sun, firelight"),
       ("CRIMSON", RED, "blood, hide, shield paint"), ("INK", INK, "sepia-black line"), ("FINE", FINE, "inner creases")]
x = 60
for name, col, note in pal:
    d.rounded_rectangle((x, 215, x + 230, 335), 14, fill=col, outline=INK, width=4)
    d.text((x + 4, 345), name, font=F(28), fill=INK); d.text((x + 4, 378), col, font=F(24), fill=FINE)
    d.text((x + 4, 406), note, font=ImageFont.truetype(FONT, 19), fill=FINE)
    x += 258

# ---- cast row (vector, drawn straight onto a transparent svg the size of the band)
band_y = 470; BH = 880
svg = Svg(SW_, BH)
luanda_bust(svg, 300, 430, 150, ex("fierce"), turn=0.0, stone=0.35)
bride_bust(svg, 900, 470, 132, ex("sly"), turn=0.15)
elder_bust(svg, 1500, 480, 130, ex("warn"), turn=-0.1)
warrior_bust(svg, 2100, 470, 132, ex("resolve"), turn=0.2)
sheet.alpha_composite(svg.raster(1.0), (0, band_y))
notes = [("LUANDA MAGERE", "lead · huge V-torso, stone jaw", "ostrich-plume crown, cowrie band,", "scar through right brow, fleece mantle"),
         ("THE BRIDE (Nandi)", "tall, long neck, sharp almond eyes", "stacked bead collars, lobe hoops,", "gold bead band, beaded hide cape"),
         ("LUO ELDER", "short, heavy, stooped", "cowhide cap, white goatee,", "deep folds, cobalt blanket"),
         ("NANDI WARRIOR", "lean, wiry, narrow face", "gold lion-mane ring, red cheek bars,", "crimson shuka knotted at shoulder")]
for i, (n, a, b, c) in enumerate(notes):
    x0 = 60 + i * 600
    d.text((x0, band_y + BH - 30), n, font=F(36), fill=RED_D)
    for j, t in enumerate((a, b, c)):
        d.text((x0, band_y + BH + 15 + j * 32), t, font=F(25), fill=INK)

# ---- expression strip
ey = band_y + BH + 150
d.text((60, ey), "Expression range (close-up rig)", font=F(40), fill=INK)
svg = Svg(SW_, 420)
labels = []
items = [(luanda_head, "fierce"), (luanda_head, "roar"), (luanda_head, "smug"), (luanda_head, "pain"), (luanda_head, "whisper"),
         (bride_head, "warm"), (bride_head, "fear"), (elder_head, "sad"), (warrior_head, "roar")]
for i, (fn, e) in enumerate(items):
    cx = 135 + i * 262
    kw = {"crown": False} if fn is luanda_head else {}
    fn(svg, cx, 215, 92, ex(e), turn=0.12 * ((i % 3) - 1), **kw)
    labels.append((cx, e))
sheet.alpha_composite(svg.raster(1.0), (0, ey + 50))
for cx, e in labels:
    d.text((cx - 45, ey + 470), e, font=F(28), fill=FINE)

# ---- full figures
from body import figure
from side import side, walk, run
from cattle import cow
fy = ey + 540
d.text((60, fy), "Full figures: front view and side view  ·  cattle: graze, gallop", font=F(40), fill=INK)
svg = Svg(SW_, 1010); G = 950
figure(svg, "luanda", 230, G, 92, "fierce", turn=0.15, stone=0.4, seed=10)
side(svg, "bride", 640, G, 88, "sly", seed=30, wind=.2, **walk("bride", 0.05))
figure(svg, "elder", 1000, G, 84, "warm", turn=0.1, hand_kind=("fist", "open"), hands=((-0.6, 2.0), (1.0, 0.3)), front="R", seed=20)
side(svg, "warrior", 1390, G, 88, "roar", seed=80, wind=.8, t=.3, **run("warrior", 0.42))
cow(svg, 1960, 470, 250, 1, 1, 0.3, graze=1.0); cow(svg, 1990, 930, 250, -1, 0, 0.3, run=True)
sheet.alpha_composite(svg.raster(1.0), (0, fy + 50))

# ---- sets
sy = fy + 1090
d.text((60, sy), "Sets (multiplane: sky · far · mid · foreground), repainted in strokes", font=F(40), fill=INK)
for i, (nm, lab) in enumerate([("battle", "Kano plain, golden hour"), ("village", "Luo homestead"), ("night", "The plain at night"), ("hut", "Hut, night"), ("river", "The Nyando at dawn"), ("ground", "Top-down grass")]):
    im = SETS.flat(nm).resize((365, 608)); x0 = 60 + i * 387
    sheet.paste(im.convert("RGB"), (x0, sy + 65)); d.rectangle((x0, sy + 65, x0 + 365, sy + 673), outline=INK, width=4); d.text((x0, sy + 685), lab, font=F(26), fill=INK)
sheet = sheet.crop((0, 0, SW_, sy + 740)); sheet.convert("RGB").save(OUT)
