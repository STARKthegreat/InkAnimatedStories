"""Kintu and Nambi: the story's title, cuts, captions and sound."""
import os, json
from inkedkit import *
from inkedkit import captions as _cap

HERE_ = os.path.dirname(os.path.abspath(__file__))
CUTS = [0, 1.73, 3.89, 6.11, 8.02, 11.48, 13.14, 15.49, 16.66, 19.43, 20.38, 22.04, 24.44, 26.38, 27.96, 29.02, 30.17, 31.8, 33.01, 33.98, 36.27, 39.01, 41.42, 42.53, 44.96, 46.99, 48.06, 49.56, 51.75, 53.03, 55.86, 57.22, 59.5, 60.96, 63.96]
CAPY = {}
story(HERE_, "Kintu and Nambi", cuts=[round(c * 30) / 30 for c in CUTS], whip=set(), dissolve=set(),
      captions=[CAPY.get(n, 1475) for n in range(1, len(CUTS))], words="../audio/words.json", sound="../audio/final_mix.wav", font="../fonts/fredoka700.woff")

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
