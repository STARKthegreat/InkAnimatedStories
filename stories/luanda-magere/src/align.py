"""Remap ElevenLabs Scribe word times (raw take) through the edit map -> audio/words.json."""
import json, sys, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio")
raw = json.load(open(os.path.join(A, "words_raw.json"))); W = raw["words"] if isinstance(raw, dict) else raw
m = json.load(open(os.path.join(A, "voiceover.wav.map.json")))
def remap(t):
    sh = 0
    for a, b in m["cuts"]:
        if t >= b: sh += b - a
        elif t > a: return None
    return (t - sh) / m["tempo"]
FIX_RAW = {("river", 75.12): "river:"}      # punctuation lost with the cut words, needed for caption breaks
out = []
for w in W:
    if w.get("type", "word") != "word" or w["text"].startswith("[") or w["text"].endswith("]"): continue
    s, e = remap(w["start"]), remap(w["end"])
    if s is None: continue
    w = dict(w, text=FIX_RAW.get((w["text"], w["start"]), w["text"]))
    out.append({"w": w["text"].strip('".:'), "raw": w["text"], "s": round(s, 3), "e": round(e if e is not None else s + 0.2, 3)})
json.dump(out, open(os.path.join(A, "words.json"), "w"), indent=0)
print(len(out), "words; last ends %.2f" % out[-1]["e"])
