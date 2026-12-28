"""Preserve the word boundaries and original sound cue map without loading a 2D rig."""

import json
from pathlib import Path
import numpy as np

AUDIO = Path(__file__).resolve().parents[1] / "audio"
WORDS = json.loads((AUDIO / "words.json").read_text())
first = json.loads((AUDIO / "words_v1.json").read_text())


def seconds(words):
    return [0.0] + [w["s"] for w in words] + [62.0]


x, y = seconds(first), seconds(WORDS)


def TW(t):
    return float(np.interp(t, x, y))


TOTAL = 62.0
B_OLD = [
    0.0,
    2.45,
    4.2,
    6.7,
    8.45,
    9.9,
    11.7,
    13.95,
    14.97,
    17.6,
    20.48,
    22.22,
    23.35,
    26.23,
    27.55,
    28.7,
    30.3,
    32.0,
    33.5,
    34.83,
    36.14,
    37.7,
    40.38,
    41.38,
    42.96,
    44.27,
    45.27,
    48.44,
    51.48,
    54.1,
    54.94,
    55.68,
    58.08,
    60.12,
    62.0,
]
B = [round(TW(b), 3) for b in B_OLD[:-1]] + [TOTAL]
HOOK_END = round(TW(0.80), 3)
FUNC = {
    "the",
    "a",
    "an",
    "of",
    "on",
    "in",
    "to",
    "and",
    "his",
    "are",
    "is",
    "as",
    "with",
    "from",
    "he",
    "one",
    "so",
    "no",
    "was",
    "but",
    "what",
    "if",
}


def _split(seg):
    n = len(seg)
    if n <= 3:
        return [seg]
    sizes = {4: [2, 2], 5: [3, 2], 6: [3, 3], 7: [3, 2, 2], 8: [3, 3, 2], 9: [3, 3, 3]}.get(n) or (
        [3] * (n // 3) + ([n % 3] if n % 3 else [])
    )
    out, i = [], 0
    for sz in sizes:
        out.append(seg[i : i + sz])
        i += sz
    # never end a chunk on a function word: push it to the next chunk
    for k in list(range(len(out) - 1)) * 2:
        while len(out[k]) > 1 and out[k][-1]["w"].lower().strip(",.!?") in FUNC and len(out[k + 1]) < 3:
            out[k + 1].insert(0, out[k].pop())
    return [c for c in out if c]


def caption_chunks():
    segs, cur = [], []
    for i, w in enumerate(WORDS):
        cur.append(w)
        nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
        if w["w"][-1] in ".,!?" or nxt is None or nxt["s"] - w["e"] > 0.3:
            segs.append(cur)
            cur = []
    chunks = []
    for sg in segs:
        for c in _split(sg):
            chunks.append(dict(text=" ".join(x["w"].strip(",") for x in c), s=c[0]["s"], e=c[-1]["e"]))
    for i, c in enumerate(chunks):
        c["end"] = min(chunks[i + 1]["s"], c["e"] + 0.5) if i + 1 < len(chunks) else c["e"] + 0.6
    return chunks


CHUNKS = caption_chunks()
