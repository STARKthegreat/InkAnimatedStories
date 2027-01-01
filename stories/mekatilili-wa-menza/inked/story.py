"""Mekatilili wa Menza, the walk back: the story's title, cuts, captions and sound."""
import os, json
from inkedkit import *
from inkedkit import captions as _cap

HERE_ = os.path.dirname(os.path.abspath(__file__))
CUTS = [0, 1.39, 3.68, 5.97, 8.54, 12.08, 13.48, 15.37, 17.3, 18.98, 21.1, 22.22, 23.88, 26.12, 28.07, 29.75, 32.15, 32.79, 33.67, 35.96, 37.74, 39.06, 41.68, 43.64, 44.89, 45.91, 47.09, 47.81, 49.19, 51.53, 54.64, 56.94, 58.26, 60.32]
CAPY = {}
NOTES = [(56.98, 99, "Never lock up a woman", 165, 64), (56.98, 99, "who knows her way home.", 248, 64)]     # the line to share; the first version of the film is without it
story(HERE_, "Mekatilili wa Menza, the walk back", cuts=[round(c * 30) / 30 for c in CUTS], whip={17, 18}, dissolve=set(),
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
