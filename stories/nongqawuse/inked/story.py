"""Nongqawuse: the story's title, cuts, captions and sound."""
import os, json
from inkedkit import *
from inkedkit import captions as _cap

HERE_ = os.path.dirname(os.path.abspath(__file__))
CUTS = [0, 2.5, 4.95, 6.1, 9.2, 11.18, 13.0, 16.42, 18.35, 20.7, 24.2, 26.2, 29.0, 31.0, 32.32, 33.6, 35.25, 38.2, 41.3, 44.66, 46.6, 47.8, 49.7, 51.55, 54.6, 57.15, 60.28, 62.9, 64.5, 67.28, 69.05, 72.05, 74.15, 75.92, 78.16, 80.86]
CAPY = {19: 1660}
NOTES = []                                                          # words on the picture besides the captions: none
story(HERE_, "Nongqawuse", cuts=[round(c * 30) / 30 for c in CUTS], whip={5, 7, 9, 14, 15, 21, 23, 29}, dissolve=set(),
      captions=[CAPY.get(n, 1475) for n in range(1, len(CUTS))], words="../audio/words.json", sound="../audio/final_mix.wav", font="../fonts/fredoka700.woff", notes=NOTES)

SMALL = {"the", "a", "an", "of", "on", "in", "to", "and", "is", "as", "he", "his", "but", "so", "by", "its", "for", "not", "be", "at", "out", "from", "was", "our", "you", "with", "their", "if", "when", "until", "one"}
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
