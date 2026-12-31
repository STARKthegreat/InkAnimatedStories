"""Sango: the story's title, cuts, captions and sound."""
import os, json
from inkedkit import *
from inkedkit import captions as _cap

HERE_ = os.path.dirname(os.path.abspath(__file__))
CUTS = [0, 2.87, 4.72, 7.18, 8.94, 10.42, 12.48, 13.93, 16.55, 18.42, 20.5, 23.15, 25.55, 28.0, 29.98, 32.12, 33.28, 35.0, 36.75, 38.2, 39.28, 40.84, 42.6, 45.45, 46.93, 49.0, 50.55, 51.75, 53.5, 55.2, 57.0, 58.2, 60.3, 61.55, 62.95, 64.45, 66.72, 68.27, 70.6, 72.75, 74.7]
CAPY = {}
NOTES = []                                                          # words on the picture besides the captions: none, the voice asks viewers to cover their ears
story(HERE_, "Sango", cuts=[round(c * 30) / 30 for c in CUTS], whip={6, 9, 12, 14, 21, 33, 34}, dissolve=set(),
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
