"""Fumo Liyongo: the story's title, cuts, captions and sound."""
import os, json
from inkedkit import *
from inkedkit import captions as _cap

HERE_ = os.path.dirname(os.path.abspath(__file__))
CUTS = [0, 1.72, 3.44, 4.77, 7.14, 8.66, 11.06, 12.0, 13.5, 15.74, 17.2, 19.34, 21.38, 22.65, 24.1, 25.64, 27.52, 29.1, 31.34, 32.82, 34.24, 36.87, 39.1, 41.68, 44.06, 45.14, 46.96, 48.95, 50.31, 51.93, 53.1, 54.28, 55.73, 56.92, 59.37, 61.6, 64.12, 65.84, 68.37, 71.19]
CAPY = {}
NOTES = [(41.74, 44.0, "Double tap", 225)]                        # the viewer's part, on the picture as well as in the voice
story(HERE_, "Fumo Liyongo", cuts=[round(c * 30) / 30 for c in CUTS], whip=set(), dissolve=set(),
      captions=[CAPY.get(n, 1475) for n in range(1, len(CUTS))], words="../audio/words.json", sound="../audio/final_mix.wav", font="../fonts/fredoka700.woff", notes=NOTES)

SMALL = {"the", "a", "an", "of", "on", "in", "to", "and", "is", "as", "he", "his", "but", "so", "by", "its", "for", "not", "be", "at", "out", "her", "she", "wa", "from", "was", "our", "you", "with", "their", "if"}
def chunks():
    """A few words at a time, broken at phrases, never left hanging on a small word."""
    W_ = json.load(open(STORY.words)); segs, cur, out, r = [], [], [], []
    for i, w in enumerate(W_):
        cur.append(w)
        if w["raw"][-1] in ".,:?" or i + 1 == len(W_): segs.append(cur); cur = []
    for g in segs:
        while g:
            k = min(3, len(g))
            if len(g) == 4: k = 2
            while k > 1 and k < len(g) and g[k - 1]["w"].lower() in SMALL: k -= 1
            out.append(g[:k]); g = g[k:]
    i = 0
    while i < len(out) - 1:                                     # a word that would only flash by joins the next caption
        if out[i + 1][0]["s"] - out[i][0]["s"] < .27 and len(out[i]) + len(out[i + 1]) < 5: out[i:i + 2] = [out[i] + out[i + 1]]
        else: i += 1
    for i, c in enumerate(out): e = c[-1]["e"]; nx = out[i + 1][0]["s"] - .04 if i + 1 < len(out) else e + .6; r.append((c[0]["s"] - .04, min(nx, e + .5), " ".join(w["raw"] for w in c).rstrip(",:")))
    return r
_cap.chunks = chunks
import cast
try: import shots                                                # the shots add themselves
except ModuleNotFoundError as e:
    if e.name != "shots": raise
