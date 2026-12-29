"""The Emu War (1932), v3: the whole film staged again with the inked kit. Same narration as v2."""
import os
from inkedkit import *

HERE = os.path.dirname(os.path.abspath(__file__))
# every shot starts just before its first word: the numbers are word positions in audio/words.json
FIRST = [0, 10, 14, 23, 30, 36, 43, 47, 51, 56, 62, 69, 74, 80, 89, 93, 96, 104, 112, 120, 127, 134, 147, 158, 170, 181, 187, 198, 203, 211, 220, 224, 236, 243, 246, 251, 257]
_w = json.load(open(os.path.join(HERE, "audio", "words.json")))
CUTS = [0.] + [round(round((_w[i]["s"] - .07) * 30) / 30, 4) for i in FIRST[1:]] + [90.]
def said(i): """Film time at which word i is spoken."""; return _w[i]["s"]
CAPS = {18: 1350, 27: 1735}     # clear of the KILL ZONE sign and the report
story(HERE, "The Emu War", cuts=CUTS, whip={7, 16, 19, 25}, dissolve={26, 32}, captions=[CAPS.get(n, 1560) for n in range(1, len(CUTS))], words="audio/words.json", sound="../audio/final_mix.wav", font="fonts/fredoka700.woff")
import cast, shots1, shots2, shots3
