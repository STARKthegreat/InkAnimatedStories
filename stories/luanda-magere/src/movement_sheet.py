"""Movement sheet: the run cycle, walks and actions of the side-view figures, and the profile heads.  python3 movement_sheet.py [OUT]"""
import sys
from side import *
W_, H_ = 2300, 2180
s = Svg(W_, H_); s.add('<rect width="%d" height="%d" fill="#e9dcc0"/>' % (W_, H_))
for i in range(6): side(s, "warrior", 200 + i * 362, 640, 62, "roar", **run("warrior", i / 12), wind=.8, t=i * .07, seed=80)
low = dict(feet=((1.2, 0), (-.2, 0)), pitch=(-.35, .3), hip=(0, .45), lean=-.34, neck=.2, hands=((1.5, .2), (-1.1, 1.1)), elbow=(1, -1), kinds=("open", "open"))
for i, p in enumerate((0, .16, .3)): side(s, "luanda", 170 + i * 330, 1380, 64, "fierce", **walk("luanda", p), wind=.15, t=i * .2, seed=10)
side(s, "bride", 1190, 1380, 64, "sly", **walk("bride", .04), wind=.2, seed=30)
side(s, "bride", 1580, 1380, 64, "fear", **run("bride", .42), wind=1.0, hike=.55, look_back=True, t=.3, seed=30)
side(s, "elder", 1880, 1380, 64, "warn", hands=((1.8, -.6), (.4, 2.0)), kinds=("point", "fist"), hand_ang=(-1.1, None), neck=-.2, seed=20)
side(s, "warrior", 2150, 1380, 64, "shock", **low, wind=.4, seed=80)
for i, (w, e) in enumerate([("luanda", "fierce"), ("luanda", "roar"), ("bride", "warm"), ("bride", "whisper"), ("elder", "warn"), ("warrior", "roar"), ("warrior", "fear")]):
    head_side(s, w, (190 + i * 322, 2010), 140, 0, ex(e), -1 if i % 2 else 1, seed=i)
s.raster(1.0).convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "../docs/movement_sheet.png")
