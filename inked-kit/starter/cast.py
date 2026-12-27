"""Who is in the story. One person() for each body, one look() for each costume."""
from inkedkit import *

colour("teal", "#2f7f86"); colour("teal_d", "#1d5560"); colour("canvas", "#c99a4a")

def moustache(pen):
    """An extra mark on the face. Points are (across, up) from the head joint, on the face at rest; the skin carries them along.
    pen has line(points, width) and fill(points, colour), the expression e, the layout F, brow (left and right) and mouth, mouthw, lip."""
    y, w = pen.mouth + .15, pen.mouthw
    for s in (-1, 1): pen.fill([(0, y + .03), (.45 * w * s, y + .04), (.95 * w * s, y - .015), (1.2 * w * s, y - .075), (.8 * w * s, y - .04), (.3 * w * s, y - .01), (0, y)], "hair")

person("baraka", {"macrodetails/african-male-young": 1, "macrodetails/universal-male-young-averagemuscle-minweight": .8, "head/head-rectangular": .5, "head/head-scale-vert-incr": .5, "neck/neck-scale-vert-incr": .8,
                  "mouth/mouth-scale-horiz-incr": .4, "mouth/mouth-lowerlip-height-decr": .6, "mouth/mouth-lowerlip-volume-decr": .4, "cheek/*-cheek-bones-incr": .8, "nose/nose-scale-vert-incr": .5, "nose/nose-scale-horiz-incr": .5, "ears/*-ear-scale-incr": .8, "ears/*-ear-wing-incr": 1, "chin/chin-height-incr": .4},
       prop=dict(hand=1.36, foot=1.28, head=(1.30, 1.32, 1.24), legs=1.04, neck=.30), art=moustache,
       face=dict(y=.465, w=.42, h=.15, iris=.108, bg=.105), colours=dict(skin="#8a4c2b", skin_l="#b56a40", lip="#7a3a2c"))

def stripes(a): return np.where(np.sin(a[:, 1] * 5.2 + .25 * np.sin(a[:, 0] * 3)) > .15, ID["teal"], ID["cream"])
def kofia(a): return np.where(np.abs(((np.arctan2(a[:, 0], a[:, 2] - .4) * 3.2) % 1) - .5) + ((a[:, 1] * 1.9 + .3) % 1) * .5 < .42, ID["cream"], ID["red"])
look("baraka", "baraka", skirt=False, top=None, clothes=[
    trousers("canvas", leg=.68, tick="#6b4718"),
    shirt("cream", sleeve=.42, hem=-.35, paint=stripes, edges=["teal"], tick="#1d5560"),
    cap("red", line=.99, paint=kofia, edges=["cream"])])
