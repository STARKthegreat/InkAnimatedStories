"""The Best Doctor on This Ship Isn't a Doctor (Ferdinand Demara, 1951), staged with the inked kit."""
import os, re
from inkedkit import *

HERE = os.path.dirname(os.path.abspath(__file__))
_w = json.load(open(os.path.join(HERE, "..", "audio", "words.json")))
# the shot list is the one place that says which words each shot covers
_rows = [m for m in (re.match(r"\| (\d+) \| [\d.]+-[\d.]+ \| (.*?) \|", l) for l in open(os.path.join(HERE, "..", "docs", "shot_list.md"))) if m]
FIRST = [0]
for m in _rows[:-1]: FIRST.append(FIRST[-1] + len(m[2].split()))
CUTS = [0.] + [round(round((_w[i]["s"] - .07) * 30) / 30, 4) for i in FIRST[1:]] + [round(round((_w[-1]["e"] + 1.1) * 30) / 30, 4)]
def said(i): """Film time at which word i is spoken."""; return _w[i]["s"]
CAPS = {3: 1740, 4: 1760, 14: 1740, 35: 1740, 38: 1740, 40: 1760}
story(HERE, "The Best Doctor on This Ship Isn't a Doctor", cuts=CUTS, captions=[CAPS.get(n, 1560) for n in range(1, len(CUTS))], words="../audio/words.json", sound="../audio/final_mix.wav", font="fonts/fredoka700.woff")
import cast
for m in ("shots1", "shots2", "shots3"):
    if os.path.exists(os.path.join(HERE, m + ".py")): __import__(m)
