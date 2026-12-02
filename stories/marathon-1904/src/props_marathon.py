"""Props for 'He Drank Rat Poison for Gold', drawn with the cel kit: starter's pistol, strychnine vial, brandy bottle,
raw egg, scissors, apple and gold trophy. Each prop is a small transparent picture with its own pivot, sized to the frame."""
import numpy as np
from kit import *

PAD = 20
LEAF = hexmix(GREEN, GOLD, 0.5)   # the orchard olive, mixed from the palette
def _raster(W, H, fn):
    svg = Svg(W + 2 * PAD, H + 2 * PAD)
    svg.add('<g transform="translate(%d %d)">' % (PAD, PAD)); fn(svg); svg.add('</g>')
    return svg.raster(1.0)

def pistol(svg):
    blob(svg, np.array([(10, 40), (150, 36), (160, 56), (10, 60)], float), INK, 701, line=3.0)     # barrel
    blob(svg, np.array([(120, 56), (150, 56), (140, 110), (104, 100)], float), GOLD_D, 702, line=3.0)  # grip
    svg.add(fillp(ellipse_pts(40, 48, 6, 6, 8), GOLD))                                              # muzzle ring

def vial(svg):
    glass = [(70, 6), (100, 6), (106, 26), (106, 150), (64, 150), (64, 26)]
    blob(svg, np.array(glass, float), SKY, 710, line=3.0)
    svg.add(fillp(np.array([(66, 90), (104, 90), (104, 148), (66, 148)], float), RED))              # crimson liquid
    blob(svg, np.array(ellipse_pts(85, 46, 15, 14, 12), float), CREAM, 711, line=2.6)              # skull medallion
    svg.add(fillp(ellipse_pts(80, 46, 3, 3, 6), INK), fillp(ellipse_pts(90, 46, 3, 3, 6), INK))

def brandy(svg):
    blob(svg, np.array([(50, 60), (50, 150), (110, 150), (110, 60), (96, 60), (96, 20), (64, 20), (64, 60)], float), RED_D, 720, line=3.0)
    blob(svg, np.array([(56, 96), (104, 96), (104, 130), (56, 130)], float), CREAM, 721, line=2.0)  # label

def egg(svg):
    blob(svg, np.array(ellipse_pts(80, 90, 52, 62, 18), float), CREAM, 730, line=3.0)
    svg.add(ink([(60, 70), (76, 88), (68, 104), (88, 118)], w=3.0, seed=731, color=INK))           # crack

def scissors(svg):
    svg.add(ink([(20, 40), (130, 130)], w=6.0, seed=740, color=INK), ink([(20, 130), (130, 40)], w=6.0, seed=741, color=INK))
    svg.add(fillp(ellipse_pts(20, 40, 14, 14, 10), GOLD), fillp(ellipse_pts(20, 130, 14, 14, 10), GOLD))

def apple(svg):
    blob(svg, np.array(ellipse_pts(70, 84, 50, 50, 16), float), RED, 750, line=3.0)
    svg.add(ink([(70, 36), (74, 18)], w=3.0, seed=751, color=INK), fillp(ellipse_pts(84, 26, 12, 6, 8), LEAF))

def trophy(svg):
    blob(svg, np.array([(40, 30), (120, 30), (110, 90), (50, 90)], float), GOLD, 760, line=3.0,
         shade_poly=halfplane((80, 60), 240), shade_col=GOLD_D)
    svg.add(ink([(40, 40), (14, 40), (20, 70), (46, 74)], w=3.0, seed=761, color=INK), ink([(120, 40), (146, 40), (140, 70), (114, 74)], w=3.0, seed=762, color=INK))
    blob(svg, np.array([(66, 90), (94, 90), (94, 124), (66, 124)], float), GOLD_D, 763, line=3.0)
    blob(svg, np.array([(44, 124), (116, 124), (116, 140), (44, 140)], float), GOLD, 764, line=3.0)

PROPS = {"pistol": (176, 120, pistol), "vial": (170, 160, vial), "brandy": (170, 160, brandy), "egg": (160, 180, egg),
         "scissors": (150, 170, scissors), "apple": (150, 160, apple), "trophy": (160, 160, trophy)}

_cache = {}
def prop(name):
    if name not in _cache:
        W, H, fn = PROPS[name]
        _cache[name] = _raster(W, H, fn)
    return _cache[name]

KEYWORDS = [("pistol", r"pistol|starter"), ("vial", r"vial|strychnine|rat.poison|poison"), ("brandy", r"brandy"),
            ("egg", r"\begg\b|egg white"), ("scissors", r"scissors|trousers"), ("apple", r"apple"), ("trophy", r"trophy|medal")]
import re
def props_for(text):
    t = text.lower()
    return [name for name, pat in KEYWORDS if re.search(pat, t)]
