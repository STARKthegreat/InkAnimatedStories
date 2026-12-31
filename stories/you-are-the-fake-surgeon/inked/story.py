"""You're the Only Surgeon on Board. You're Not a Doctor. The fake surgeon's story, seen by the fake surgeon."""
import os, re, sys
from inkedkit import *

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "..", "the-fake-surgeon", "inked"))     # the people, places, props and shots of the first film
_w = json.load(open(os.path.join(HERE, "..", "audio", "words.json")))
# the shot list is the one place that says which words each shot covers, and which shot of the first film it comes from
ROWS = [m for m in (re.match(r"\| (\d+) \| [\d.]+-[\d.]+ \| (.*?) \| (.*?) \|", l) for l in open(os.path.join(HERE, "..", "docs", "shot_list.md"))) if m]
FIRST = [0]
for m in ROWS[:-2]: FIRST.append(FIRST[-1] + len(m[2].split()))
CUTS = [0.] + [round(round((_w[i]["s"] - .07) * 30) / 30, 4) for i in FIRST[1:]]; CUTS += [round(round((_w[-1]["e"] + 1.1) * 30) / 30 + k, 4) for k in (0., 3.)]          # the last question, then the silent card
def said(i): """Film time at which word i is spoken."""; return _w[i]["s"]
def spoken(i): """Film time at which word i has been spoken."""; return _w[i]["e"]
CAPS = {3: 1740, 4: 1760, 16: 1740, 40: 1740, 43: 1740, 45: 1760, 6: 1770, 46: 1790, 48: 1760}
story(HERE, "You're the Only Surgeon on Board. You're Not a Doctor.", cuts=CUTS, captions=[CAPS.get(n, 1560) for n in range(1, len(CUTS))], words="../audio/words.json", sound="../audio/final_mix.wav", font="fonts/fredoka700.woff")
import cast
for m in ("reuse", "shots", "crew", "ward", "ending"):
    if os.path.exists(os.path.join(HERE, m + ".py")): __import__(m)
