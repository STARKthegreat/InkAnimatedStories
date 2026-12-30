"""Koitalel arap Samoei and the fake truce: the story's title, cuts, captions and sound."""
import os, json
from inkedkit import *
from inkedkit import captions as _cap

HERE_ = os.path.dirname(os.path.abspath(__file__))
CUTS = [0, 1.26, 2.93, 4.96, 6.68, 8.22, 9.20, 10.50, 11.48, 12.97, 15.30, 17.92, 19.46, 21.98, 23.36, 25.28, 27.03, 28.54, 29.44, 30.64, 31.30, 33.27, 34.42, 35.70, 38.54, 40.96, 42.56, 44.9]
CAPY = {1: 1700, 20: 1730}
NOTES = [(40.99, 99, "When they can't beat you,", 165, 64), (40.99, 99, "they offer you peace.", 248, 64)]     # the line to share; the first version of the film is without it
story(HERE_, "Koitalel arap Samoei and the fake truce", cuts=[round(c * 30) / 30 for c in CUTS], whip={3, 12}, dissolve={25},
      captions=[CAPY.get(n, 1475) for n in range(1, len(CUTS))], words="../audio/words.json", sound="../audio/final_mix.wav", font="../fonts/fredoka700.woff", notes=NOTES)

SMALL = {"the", "a", "an", "of", "on", "in", "to", "and", "is", "as", "he", "his", "but", "so", "by", "its", "arap", "for", "not", "be", "at", "out"}
def chunks():
    """A few words at a time, broken at phrases, never left hanging on a small word."""
    W_ = json.load(open(STORY.words)); segs, cur, out, r = [], [], [], []
    for i, w in enumerate(W_):
        cur.append(w)
        if w["raw"][-1] in ".,:" or i + 1 == len(W_): segs.append(cur); cur = []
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
    for i, c in enumerate(out): e = c[-1]["e"]; nx = out[i + 1][0]["s"] - .04 if i + 1 < len(out) else e + .6; r.append((c[0]["s"] - .04, min(nx, e + .5), " ".join(w["raw"] for w in c).replace("...", "").rstrip(",:")))
    return r
_cap.chunks = chunks
import cast
try: import shots                                                # the shots add themselves
except ModuleNotFoundError as e:
    if e.name != "shots": raise
