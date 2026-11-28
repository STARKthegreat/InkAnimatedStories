import os
from comp import *
from props import *
cv = canvas((240, 232, 246, 255))
P = [("wan", (200, 1700), 0.9, dict(expr="neutral", armR=(-20, 80, "open"), armL=(10, 30, "open"))),
     ("war", (640, 1780), 0.9, dict(expr="anger", armR=(-110, 60, "fist"), armL=(10, 30, "open"), propR="spear", prop_rot=-90)),
     ("eld", (860, 1700), 0.95, dict(expr="smug", armR=(-10, 80, "grip"), propR="staff", prop_rot=-90, armL=(10, 30, "open"))),
     ("mum", (480, 1840), 0.62, dict(expr="grief", armR=(-70, 80, "open"), armL=(20, 60, "open")))]
for who, root, sc, pose in P:
    for p, M in char_layers(who, root, sc, pose): draw(cv, p, M)
cv.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "lineup.png"))
