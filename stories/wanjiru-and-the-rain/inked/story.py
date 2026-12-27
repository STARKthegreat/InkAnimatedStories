"""How One Song Brought Wanjiru Back From the Earth, v3: the same voice, sound and cuts as v2, every shot redrawn in the inked look."""
import os
from inkedkit import *
from inkedkit import captions as _cap

CUTS = [0, 54, 107, 188, 225, 265, 342, 399, 467, 551, 621, 672, 768, 844, 889, 941, 991, 1036, 1125, 1170, 1239]      # first frame of every shot in v2, then the end
CAPY = {9: 1640, 12: 1690}                                                        # caption height for a shot, where 1475 would cover something
story(os.path.dirname(os.path.abspath(__file__)), "How One Song Brought Wanjiru Back From the Earth", cuts=[c / 30 for c in CUTS], whip={4, 6, 10, 11, 18}, dissolve={19, 20},
      captions=[CAPY.get(n, 1475) for n in range(1, 21)], words="audio/words.json", sound="../audio/final_mix.wav", font="../fonts/fredoka700.woff")

SMALL = {"the", "a", "an", "of", "on", "in", "to", "and", "is", "are", "as", "he", "her", "one", "but", "so", "who", "where", "she"}
def chunks():
    """Captions as in v2: a few words at a time, broken at phrases, never left hanging on a small word."""
    import json; W_ = json.load(open(STORY.words)); segs, cur = [], []
    for i, w in enumerate(W_):
        cur.append(w)
        if w["raw"].rstrip('"')[-1] in ".,!?" or i + 1 == len(W_) or W_[i + 1]["s"] - w["e"] > .3: segs.append(cur); cur = []
    out = []
    for g in segs:
        while g:
            k = min(3, len(g))
            if len(g) == 4: k = 2
            while k > 1 and k < len(g) and g[k - 1]["w"].lower() in SMALL: k -= 1
            out.append(g[:k]); g = g[k:]
    i = 0
    while i < len(out) - 1:                                     # a word that would only flash by joins the next caption
        if out[i + 1][0]["s"] - out[i][0]["s"] < .27 or (len(out[i]) == 2 and len(out[i + 1]) == 1 and out[i][-1]["w"].lower() in ("her", "bride")): out[i:i + 2] = [out[i] + out[i + 1]]
        i += 1
    r = []
    for i, c in enumerate(out): e = c[-1]["e"]; nx = out[i + 1][0]["s"] - .04 if i + 1 < len(out) else e + .6; r.append((c[0]["s"] - .04, min(nx, e + .5), " ".join(w["raw"].replace('"', "") for w in c).rstrip(",")))
    return r
_cap.chunks = chunks
import cast, shots                                               # the shots add themselves
