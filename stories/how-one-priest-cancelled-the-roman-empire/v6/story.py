"""How One Priest Cancelled the Roman Empire, v6: the same voice, sound, captions and cuts as V5, every shot redrawn in the inked look."""
import os, sys
from inkedkit import *
from inkedkit import captions as _cap
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, "..", "v5"))
import timing                                                    # V5's word times, cuts and caption groups, untouched

CUTS = [0, 70, 120, 199, 254, 301, 360, 424, 454, 532, 624, 677, 717, 798, 838, 876, 929, 977, 1022, 1067, 1105, 1151, 1222, 1252, 1303, 1341, 1369, 1469, 1560, 1636, 1662, 1682, 1749, 1806, 1860]      # first frame of every shot in V5, then the end
CAPY = {32: 1730}                                                        # caption height for a shot, where 1530 would cover something
story(HERE, "How One Priest Cancelled the Roman Empire", cuts=[c / 30 for c in CUTS], whip={3, 4, 8, 11, 13, 15, 16, 17, 20, 24, 25, 27, 28, 29, 30, 32, 33},
      captions=[CAPY.get(n, 1530) for n in range(1, 35)], words="../audio/words.json", sound="../audio/final_mix_v2.wav", font="../fonts/fredoka700.woff")
_cap.chunks = lambda: [(q["s"], q["end"], q["text"]) for q in timing.CHUNKS]
TW = timing.TW                                                   # a time in the first voice take -> the same moment in this one: the sound effects were placed that way
import cast, shots                                               # the shots add themselves
