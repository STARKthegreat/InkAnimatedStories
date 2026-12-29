"""He Drank Rat Poison for Gold (the 1904 Olympic marathon), staged with the inked kit."""
import os
from inkedkit import *

HERE = os.path.dirname(os.path.abspath(__file__))
# every shot starts just before its first word: the numbers are word positions in audio/words.json
FIRST = [0, 6, 11, 15, 19, 24, 30, 34, 38, 42, 46, 54, 57, 60, 64, 71, 75, 79, 83, 90, 95, 99, 105, 110, 117, 120, 128, 131, 136, 140, 144, 150, 156, 158, 166, 170, 175, 180, 186, 192, 197, 200, 205, 208, 216, 221, 224, 227, 234, 239, 245, 248, 253, 258, 266, 277, 280, 284, 287, 293, 300, 304]
_w = json.load(open(os.path.join(HERE, "audio", "words.json")))
CUTS = [0.] + [round(round((_w[i]["s"] - .07) * 30) / 30, 4) for i in FIRST[1:]] + [99.]
def said(i): """Film time at which word i is spoken."""; return _w[i]["s"]
CAPS = {5: 1780, 44: 1770}  # below the mouth in 5, below the skull label in 44
story(HERE, "He Drank Rat Poison for Gold", cuts=CUTS, whip={11, 18, 25, 29, 39}, dissolve={28, 49}, captions=[CAPS.get(n, 1560) for n in range(1, len(CUTS))], words="audio/words.json", sound="../audio/final_mix.wav", font="fonts/fredoka700.woff")
import cast
import importlib.util
for m in ("shots1", "shots2", "shots3", "shots4"):
    if os.path.exists(os.path.join(HERE, m + ".py")): __import__(m)
