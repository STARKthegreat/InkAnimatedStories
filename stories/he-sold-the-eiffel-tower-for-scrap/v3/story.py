"""He Sold the Eiffel Tower for Scrap, v3: the same voice, sound, caption words and cuts as v2, every shot redrawn in the inked look."""
import os, sys, functools
from inkedkit import *
from inkedkit import captions as _cap
HERE = os.path.dirname(os.path.abspath(__file__)); SRT = os.path.join(HERE, "..", "audio", "captions.srt")
_b = [p.splitlines() for p in open(SRT, encoding="utf8").read().strip().split("\n\n")]; _s = lambda q: int(q[3:5]) * 60 + float(q[6:12].replace(",", "."))
CAPS = [(_s(p[1][:12]), p[2]) for p in _b]; TIMES = [t for t, _ in CAPS] + [79.]
NUM = [1, 3, 4, 6, 7, 8, 11, 14, 16, 17, 19, 21, 22, 23, 25, 26, 27, 29, 31, 32, 33, 34, 35, 37, 38, 40, 41, 43, 45, 47, 49, 50, 51, 52, 54, 57, 59, 62, 64, 66, 69, 70, 72, 73, 75, 76, 79]      # v2's shots: the number of the caption each one starts on
CUTS = [round(TIMES[n - 1] * 30) for n in NUM] + [2370]
CAPY = {1: 1700, 11: 1690}                                                        # caption height for a shot, where 1510 would cover something
story(HERE, "He Sold the Eiffel Tower for Scrap", cuts=[c / 30 for c in CUTS], whip={2, 8, 16, 19, 33, 38, 41}, captions=[CAPY.get(n, 1510) for n in range(1, 48)], sound="audio/mix.m4a", font="../fonts/fredoka700.woff")
_cap.chunks = lambda: [(round(t * 30) / 30, round(TIMES[i + 1] * 30) / 30, w) for i, (t, w) in enumerate(CAPS)]
def cap(i, n):
    """Seconds into shot n at which caption i starts."""
    return TIMES[i - 1] - start(n)
if not os.environ.get("CASTONLY"): import cast, shots            # the shots add themselves
else: import cast
