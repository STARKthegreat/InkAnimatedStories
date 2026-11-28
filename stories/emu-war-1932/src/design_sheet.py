import os
os.environ.setdefault("CEL_CACHE", "0")
from finish import *
from props import prop_part
import sets
from PIL import ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, "..", "docs")
SWD, SHD = 2160, 3900
sheet = Image.new("RGBA", (SWD, SHD), (232, 238, 236, 255)); dr = ImageDraw.Draw(sheet)
F = lambda n: ImageFont.truetype(FONT, n)
INKC = (23, 11, 8)
def label(x, y, t, n=44, col=INKC): dr.text((x, y), t, font=F(n), fill=col)
def put(p, x, y, sc, cv=sheet): draw(cv, p, T(x, y) @ S(sc) @ T(-p.pivot[0], -p.pivot[1]))

label(60, 40, "THE EMU WAR (1932)  -  DESIGN SHEET", 60)
label(60, 128, "LOCKED PALETTE   teal blue / salmon skin / cream / mustard / brick red  (green-olive only for the dry scrub)", 30)
sw = [("TEAL BLUE", COBALT), ("TEAL SHADE", COBALT_D), ("SKY TINT", SKY), ("SALMON", SKIN), ("SKIN SHADE", SKIN_D), ("SKIN LIGHT", SKIN_L),
      ("CREAM", CREAM), ("CREAM SHADE", CREAM_D), ("MUSTARD", GOLD), ("MUSTARD SHADE", GOLD_D), ("BRICK", RED), ("BRICK SHADE", RED_D), ("DRY SCRUB", GREEN), ("INK", INK)]
for i, (n, c) in enumerate(sw):
    x = 60 + i * 146
    dr.rounded_rectangle((x, 180, x + 126, 300), 14, fill=c, outline=INKC, width=4); label(x, 310, n, 18); label(x, 334, c, 18)

label(60, 400, "CAST   -   the Major (historical, caricatured) / the veteran farmer / the emu", 40)
cv = Image.new("RGBA", (SWD, 1200), (0, 0, 0, 0))
for who, root, sc, pose in [("maj", (400, 1180), 0.95, dict(expr="smug", armR=(-40, 60, "point"), armL=(10, 30, "fist"))),
                            ("far", (900, 1200), 0.95, dict(expr="grief", armR=(-20, 40, "open"), armL=(10, 30, "open")))]:
    for p, M in char_layers(who, root, sc, pose): draw(cv, p, M)
e = emu_part(); draw(cv, e, T(1560, 1120) @ S(0.72) @ T(-e.pivot[0], -e.pivot[1]))
ch = emu_chick(); put(ch, 1900, 1140, 1.4, cv)
sheet.alpha_composite(cv, (0, 440))
label(120, 1672, "MAJOR MEREDITH - cream helmet, moustache", 24)
label(820, 1672, "FARMER - wide hat, sun creases", 24)
label(1380, 1672, "EMU - blue neck, shaggy body", 24)

label(60, 1790, "EXPRESSIONS  -  Major (top) and Farmer (bottom): neutral / blink / anger / joy / smug / shock / fear / grief", 32)
ex = EXPR_LIST
for r, (fn, sc) in enumerate([(major_head, 0.5), (farmer_head, 0.5)]):
    for c, expv in enumerate(ex):
        put(fn(expv), 130 + c * 255, 2050 + r * 290, sc)

label(60, 2520, "PROPS   -   Lewis gun on its tripod, ammunition crate", 36)
put(prop_part("lewis"), 480, 2640, 1.1); put(prop_part("crate"), 1000, 2660, 1.2)

label(60, 2800, "SETS   -   the wheat field (the emus' territory) and the veteran's farm with the gun post", 36)
S_ = sets.build_all()
def thumb(layers, extra=None, cam=(750, 1250, 0.82)):
    cvs = canvas((0, 0, 0, 255))
    for L in layers[:3]: draw_layer(cvs, L, cam)
    if extra: extra(cvs)
    if len(layers) == 4: draw_layer(cvs, layers[3], cam)
    return finish(cvs, 0).resize((400, 712))
page = Image.new("RGBA", (SWD, 800), (232, 238, 236, 255))
page.paste(thumb(S_["wheat"]), (60, 40)); page.paste(thumb(S_["farm"]), (520, 40))
ImageDraw.Draw(page).text((60, 760), "WHEAT FIELD", font=F(30), fill=INKC)
ImageDraw.Draw(page).text((520, 760), "FARM AND GUN POST", font=F(30), fill=INKC)
sheet.alpha_composite(page, (0, 2880))
sheet.save(os.path.join(DOCS, "design_sheet.png")); print("ok")
