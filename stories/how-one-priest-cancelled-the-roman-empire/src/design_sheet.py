import os
os.environ["CEL_CACHE"] = "0"
from finish import *
from props import *
import sets
from PIL import ImageDraw, ImageFont

SWD, SHD = 2160, 4300
sheet = Image.new("RGBA", (SWD, SHD), (240, 226, 196, 255))
dr = ImageDraw.Draw(sheet)
F = lambda n: ImageFont.truetype(FONT, n)
def label(x, y, t, n=44, col=(23, 11, 8)):
    dr.text((x, y), t, font=F(n), fill=col)

def put(p, x, y, sc, cv=sheet):
    draw(cv, p, T(x, y) @ S(sc) @ T(-p.pivot[0], -p.pivot[1]))

label(60, 40, "HOW ONE PRIEST CANCELLED THE ROMAN EMPIRE  -  DESIGN SHEET", 64)
# ---- palette
label(60, 140, "LOCKED PALETTE  (5 colours + skin tones + ink)", 40)
sw = [("COBALT", COBALT), ("SKIN", SKIN), ("SKIN SHADE", SKIN_D), ("SKIN LIGHT", SKIN_L), ("CREAM", CREAM), ("GOLD", GOLD), ("RED", RED),
      ("INK", INK), ("FINE INK", FINE), ("EYE LILAC", LILAC), ("SKY (cobalt tint)", SKY), ("NIGHT LIT", NIGHT_LIT)]
for i, (n, c) in enumerate(sw):
    x = 60 + i * 172
    dr.rounded_rectangle((x, 200, x + 150, 330), 14, fill=c, outline=(23, 11, 8), width=4)
    label(x, 340, n, 22); label(x, 368, c, 22)

# ---- cast lineup
label(60, 430, "CAST  -  three builds: tall-thin / huge / short", 40)
cv = Image.new("RGBA", (SWD, 1250), (0, 0, 0, 0))
for who, root, sc, pose in [("lao", (330, 1200), 0.98, dict(expr="neutral", armR=(-20, 80, "point"), armL=(10, 30, "open"))),
                            ("pri", (900, 1215), 1.0, dict(expr="smug", armR=(-40, 110, "open"), propR="goblet", armL=(10, 40, "fist"))),
                            ("ody", (1430, 1215), 1.0, dict(expr="smug", armR=(-20, 120, "fist"), armL=(15, 40, "open")))]:
    for p, M in char_layers(who, root, sc, pose): draw(cv, p, M)
for k, (p, x, sc) in enumerate([(soldier("trojan", 0), 1700, 0.95), (soldier("greek", 1, "cheer"), 1870, 0.95), (aeneas(), 2050, 0.75)]):
    put(p, x, 1215, sc, cv)
sheet.alpha_composite(cv, (0, 470))
label(120, 1700, "LAOCOON - hook nose, wild pale beard, laurel", 28)
label(640, 1740, "PRIAM - jowls, black moustache, gold teeth, tiny crown", 28)
label(1250, 1700, "ODYSSEUS - crest helmet, black beard", 28)
label(1560, 1650, "EXTRAS: guard / Greek / Aeneas", 28)

# ---- expressions
label(60, 1790, "EXPRESSIONS  -  neutral / blink / anger / joy / smug / shock / fear", 40)
ex = ["neutral", "blink", "anger", "joy", "smug", "shock", "fear"]
for r, (fn, sc) in enumerate([(laocoon_head, 0.62), (priam_head, 0.58), (odysseus_head, 0.62)]):
    for c, e in enumerate(ex):
        put(fn(e), 160 + c * 300, 2140 + r * 340, sc)

# ---- hands + props
label(60, 2900, "HANDS (lit / shade, ring on Priam)  &  PROPS", 40)
for k, (pose, lit, ring) in enumerate([("open", True, GOLD), ("fist", False, None), ("grip", True, None), ("point", False, None)]):
    put(hand_part("sheet_hand%d" % k, pose, lit, 1.9, ring=ring), 140 + k * 230, 3060, 1.0)
put(prop_part("spear"), 1100, 3020, 0.7); put(prop_part("axe"), 1550, 3060, 0.9); put(prop_part("goblet"), 1900, 3080, 1.2)
put(horse(), 520, 4000, 0.62); put(horse(door=True), 1250, 4000, 0.62)
put(serpent(0), 1560, 4000, 0.4); put(serpent(1), 1720, 4000, 0.4)
put(caesar(), 2060, 4000, 0.45)
label(160, 4050, "THE HORSE   -   and after the axe", 28); label(1650, 4050, "SERPENTS   /   CAESAR (caricature)", 28)
sheet.save("../docs/design_sheet_cast.png")

# ---- sets page
S_ = sets.build_all()
page = Image.new("RGBA", (2160, 2600), (240, 226, 196, 255)); dp = ImageDraw.Draw(page)
dp.text((60, 40), "SETS  -  depth layers, two flat light tones, hard diagonal splits", font=F(52), fill=(23, 11, 8))
def thumb(layers, extra=None, cam=(750, 1450, 0.78, 0)):
    cv = canvas((0, 0, 0, 255))
    for L in layers: draw_layer(cv, L, cam)
    if extra: extra(cv, cam_matrix(*cam))
    return finish(cv, 0).resize((470, 836))
def beach_x(cv, M):
    hp = horse(); draw(cv, hp, M @ T(820, 1700) @ S(1.25) @ T(-hp.pivot[0], -hp.pivot[1]))
def walls_x(cv, M):
    for k in range(5):
        p = soldier("trojan", k % 4, "cheer" if k % 2 else "stand"); draw(cv, p, M @ T(250 + k * 250, 2150) @ S(1.0) @ T(-p.pivot[0], -p.pivot[1]))
def night_x(cv, M):
    for k, x in enumerate([200, 600, 1000, 1300]):
        f = flame(k); draw(cv, f, M @ T(x, 1830) @ S(1.6) @ T(-f.pivot[0], -f.pivot[1]))
    hp = horse(night=True); draw(cv, hp, M @ T(700, 2250) @ S(0.9) @ T(-hp.pivot[0], -hp.pivot[1]))
def hall_x(cv, M):
    ft = food_table(); draw(cv, ft, M @ T(750, 2150) @ S(1.4) @ T(-ft.pivot[0], -ft.pivot[1]))
def sea_x(cv, M):
    b = boat(); draw(cv, b, M @ T(700, 1700) @ S(0.8) @ T(-b.pivot[0], -b.pivot[1]))
def rome_x(cv, M):
    c = caesar(); draw(cv, c, M @ T(750, 2300) @ S(1.4) @ T(-c.pivot[0], -c.pivot[1]))
items = [("BEACH - day", S_["beach"], beach_x), ("WALLS OF TROY - day", S_["walls"], walls_x), ("TROY BURNS - night", S_["night"], night_x),
         ("FEAST HALL - interior, window shaft", S_["hall"], hall_x), ("THE VOYAGE - map", [S_["italy"]["sea"]], sea_x), ("ROME - seven hills", [S_["italy"]["rome"]], rome_x)]
for i, (n, L, x_) in enumerate(items):
    col, row = i % 4, i // 4
    X, Y = 60 + col * 520, 150 + row * 1220
    page.paste(thumb(L, x_), (X, Y))
    dp.text((X, Y + 850), n, font=F(30), fill=(23, 11, 8))
page.save("../docs/design_sheet_sets.png")
print("ok")
