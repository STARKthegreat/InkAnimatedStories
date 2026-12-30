"""Kintu and Nambi: the story's title, cuts, captions and sound."""
import os, json
from inkedkit import *
from inkedkit import captions as _cap

HERE_ = os.path.dirname(os.path.abspath(__file__))
CUTS = [0, 1.8, 3.6, 5.24, 7.52, 10.98, 12.64, 14.99, 16.16, 18.93, 19.88, 21.54, 23.94, 25.88, 27.46, 28.52, 29.67, 31.3, 32.51, 33.48, 35.77, 38.51, 40.92, 42.03, 44.46, 46.49, 47.56, 49.06, 51.24, 52.53, 55.36, 56.72, 59.0, 60.46, 63.46]
CAPY = {}
NOTES = [(44.80, 47.42, "Double tap to stop her", 225), (49.12, 50.60, "Too late.", 225),     # the viewer's part: a like is the only way to hold Nambi back
         (59.64, 99, "Not everything you left behind", 165, 64), (59.64, 99, "is worth going back for.", 248, 64)]      # the line to share
story(HERE_, "Kintu and Nambi", cuts=[round(c * 30) / 30 for c in CUTS], whip=set(), dissolve=set(),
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
