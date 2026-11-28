import os
os.environ.setdefault("CEL_CACHE", "0")
from finish import *
from props import *
import sets
from PIL import ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, "..", "docs")
SWD, SHD = 2160, 4600
sheet = Image.new("RGBA", (SWD, SHD), (236, 228, 244, 255)); dr = ImageDraw.Draw(sheet)
F = lambda n: ImageFont.truetype(FONT, n)
INKC = (23, 11, 8)
def label(x, y, t, n=44, col=INKC): dr.text((x, y), t, font=F(n), fill=col)
def put(p, x, y, sc, cv=sheet): draw(cv, p, T(x, y) @ S(sc) @ T(-p.pivot[0], -p.pivot[1]))

label(60, 40, "HOW ONE SONG BROUGHT WANJIRU BACK FROM THE EARTH  -  DESIGN SHEET (v2)", 50)
label(60, 130, "LOCKED PALETTE   periwinkle blue / orange-red skin / pale lilac / ochre + green (green held back for the world after the rain)", 32)
sw = [("PERIWINKLE", COBALT), ("INDIGO SHADE", COBALT_D), ("SKY TINT", COBALT_L), ("SKIN", SKIN), ("SKIN SHADE", SKIN_D), ("SKIN LIGHT", SKIN_L), ("PALE LILAC", CREAM), ("LILAC SHADE", CREAM_D),
      ("OCHRE", GOLD), ("OCHRE SHADE", GOLD_D), ("GREEN", GREEN), ("GREEN SHADE", GREEN_D), ("INK", INK), ("FINE INK", FINE)]
for i, (n, c) in enumerate(sw):
    x = 60 + i * 148
    dr.rounded_rectangle((x, 200, x + 128, 320), 14, fill=c, outline=INKC, width=4); label(x, 330, n, 18); label(x, 354, c, 18)
label(60, 400, "CAST  -  slim / huge / short & hunched / wide & round", 40)
cv = Image.new("RGBA", (SWD, 1500), (0, 0, 0, 0))
for who, root, sc, pose in [("wan", (250, 1400), 0.98, dict(expr="neutral", armR=(-20, 80, "open"), armL=(10, 30, "open"))),
                            ("war", (760, 1440), 0.84, dict(expr="anger", armR=(-12, 20, "grip"), propR="spear", prop_rot=-90, armL=(20, 50, "grip"))),
                            ("mum", (1330, 1420), 0.8, dict(expr="grief", armR=(-30, 80, "open"), armL=(20, 60, "open"))),
                            ("eld", (1760, 1400), 0.95, dict(expr="smug", armR=(-8, 70, "grip"), propR="whisk", prop_rot=-75, armL=(10, 30, "open")))]:
    for p, M in char_layers(who, root, sc, pose): draw(cv, p, M)
sheet.alpha_composite(cv, (0, 430))
label(120, 1900, "WANJIRU - huge bead ear discs, beaded headband", 28); label(560, 1930, "WARRIOR - square jaw, feather headdress", 28)
label(1130, 1930, "MOTHER - knotted green headwrap", 28); label(1580, 1900, "ELDER - giant pale brows, fly whisk", 28)
label(2000, 2000, "", 20)
# extras
label(60, 1990, "EXTRAS  -  same line, fewer marks, one feature each: ear discs / knotted wrap / giant brows / feather band / child / huge nose", 30)
for i in range(6):
    put(villager(i, "sing" if i % 2 == 0 else "weep"), 160 + i * 340, 2500, 0.95)
# expressions
label(60, 2570, "EXPRESSIONS  -  neutral / blink / anger / joy / smug / shock / fear / grief", 40)
for r, (fn, sc) in enumerate([(wanjiru_head, 0.46), (warrior_head, 0.4), (elder_head, 0.46), (mother_head, 0.4)]):
    for c, e in enumerate(EXPR_LIST):
        put(fn(e), 130 + c * 262, 2840 + r * 250, sc)
label(60, 3860, "HANDS (lit / shade)  &  PROPS  &  EFFECTS", 40)
for k, (pose, lit, rng_) in enumerate([("open", True, None), ("fist", False, None), ("grip", True, None), ("point", False, GOLD)]):
    put(hand_part("sheet_hand%d" % k, pose, lit, 1.9, ring=rng_), 130 + k * 190, 4010, 1.0)
put(prop_part("spear"), 1080, 3990, 0.7); put(prop_part("whisk"), 1300, 3990, 0.8); put(prop_part("shield"), 1640, 4010, 0.6); put(prop_part("calabash"), 1800, 4030, 1.2); put(goat(), 2000, 4120, 0.7)
put(cattle_bones(), 380, 4440, 0.55); put(hole("back"), 800, 4380, 0.55); put(hole("front"), 800, 4380, 0.55)
for k in range(3): put(vulture(k), 1220 + k * 150, 4220, 0.9)
put(crackset(2), 1400, 4400, 0.5); put(drop_splash(2), 1600, 4440, 0.9); put(ring("chant", 0), 1900, 4400, 0.5); put(lightning(0), 2080, 4300, 0.5)
sheet.save(os.path.join(DOCS, "design_sheet_cast.png"))

# ---- sets page
S_ = sets.build_all()
page = Image.new("RGBA", (2160, 1130), (236, 228, 244, 255)); dp = ImageDraw.Draw(page)
dp.text((60, 36), "SETS  -  drought, storm, green: one village seen three times", font=F(52), fill=INKC)
def thumb(layers, extra=None, cam=(750, 1450, 0.78, 0)):
    cv = canvas((0, 0, 0, 255))
    for L in layers[:3]: draw_layer(cv, L, cam)
    Mc = cam_matrix(*cam)
    if extra: extra(cv, Mc)
    if len(layers) == 4: draw_layer(cv, layers[3], cam)
    return finish(cv, 0).resize((500, 889))
def dry_x(cv, Mc):
    hb = hole("back"); draw(cv, hb, Mc @ T(760, 2060) @ S(1.1) @ T(-hb.pivot[0], -hb.pivot[1]))
    lay = char_layers("wan", (760, 2060 + 230), 0.62, dict(expr="fear", armR=(-150, 20, "open"), armL=(150, 20, "open")))
    draw_sunk(cv, lay, Mc, (760, 2060), 210 * 1.1, 64 * 1.1)
    hf = hole("front"); draw(cv, hf, Mc @ T(760, 2060) @ S(1.1) @ T(-hf.pivot[0], -hf.pivot[1]))
    for k, x in enumerate([300, 470, 1040, 1230]):
        draw(cv, villager(k, "sing"), Mc @ T(x, 2150 + (k % 2) * 60) @ S(0.75) @ T(-150, -430))
def river_x(cv, Mc):
    b = cattle_bones(); draw(cv, b, Mc @ T(700, 2250) @ S(1.1) @ T(-b.pivot[0], -b.pivot[1]))
    for k in range(3): v = vulture(k); draw(cv, v, Mc @ T(300 + k * 330, 700 + 80 * (k % 2)) @ S(1.3) @ T(0, 0))
def storm_x(cv, Mc):
    for k, x in enumerate([300, 520, 1000, 1200]):
        draw(cv, villager(k, "weep"), Mc @ T(x, 2200) @ S(0.75) @ T(-150, -430))
    for p, M in char_layers("war", (760, 2330), 0.7, dict(expr="anger", armR=(-150, 20, "open"), armL=(150, 20, "open"))): draw(cv, p, Mc @ M)
    rt = rain_tile()
    for i in range(3):
        for j in range(3): draw(cv, rt, T(i * 560 - 20, j * 880 - 40) @ S(0.8))
def green_x(cv, Mc):
    for p, M in char_layers("war", (560, 2250), 0.62, dict(expr="smug", armR=(-20, 80, "fist"), armL=(15, 30, "open"))): draw(cv, p, Mc @ M)
    for p, M in char_layers("wan", (900, 2250), 0.62, dict(expr="joy", armR=(-20, 80, "open"), armL=(15, 30, "open"))): draw(cv, p, Mc @ M)
    g = goat(); draw(cv, g, Mc @ T(300, 2330) @ S(0.8) @ T(-g.pivot[0], -g.pivot[1]))
items = [("DRY VILLAGE - the earth opens", S_["village_dry"], dry_x), ("DRY RIVERBED - the cattle are bones", S_["riverbed"], river_x),
         ("STORM - the rain comes", S_["village_storm"], storm_x), ("GREEN VILLAGE - the world after", S_["village_green"], green_x)]
for i, (n, L, x_) in enumerate(items):
    X = 60 + i * 520
    page.paste(thumb(L, x_), (X, 150)); dp.text((X, 1060), n, font=F(28), fill=INKC)
page.save(os.path.join(DOCS, "design_sheet_sets.png")); print("ok")
