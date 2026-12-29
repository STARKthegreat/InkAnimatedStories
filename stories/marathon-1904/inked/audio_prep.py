"""Trim pauses, fit the voice take to a target length, loudness-normalise, and remap word times.
usage: audio_prep.py RAW_MP3 WORDS_RAW_JSON TARGET_SECONDS"""
import numpy as np, wave, subprocess, re, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "audio")
raw_mp3, words_raw, target = sys.argv[1], sys.argv[2], float(sys.argv[3])
tmp = "/tmp/vo_raw.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw_mp3, "-ac", "1", "-ar", "44100", tmp], check=True)
w = wave.open(tmp); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
out = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "silencedetect=n=-38dB:d=0.16", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(v) for v in re.findall(r"silence_start: ([0-9.]+)", out)]; en = [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", out)]
keep = 0.08; segs = []; cur = 0; iv = []
for s, e in zip(st, en):
    if e - s > 2 * keep + 0.02 and s > 0.05:
        a, b = s + keep, e - keep; segs.append(x[int(cur * sr):int(a * sr)]); iv.append((a, b)); cur = b
segs.append(x[int(cur * sr):]); y = np.concatenate(segs); L = len(y) / sr
tempo = max(1.0, L / target) if target > 0 else 1.0   # target 0 = no speed-up
print("raw %.2f  trimmed %.2f  tempo %.3f" % (len(x) / sr, L, tempo))
wo = wave.open("/tmp/vo_trim.wav", "wb"); wo.setnchannels(1); wo.setsampwidth(2); wo.setframerate(sr); wo.writeframes(y.astype(np.int16).tobytes()); wo.close()
af = "loudnorm=I=-15:TP=-1.5:LRA=9" if tempo == 1.0 else "atempo=%f,loudnorm=I=-15:TP=-1.5:LRA=9" % tempo
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/vo_trim.wav", "-af", af, "-ar", "48000", os.path.join(A, "vo.wav")], check=True)
raw = json.load(open(words_raw)); raw = raw.get("words", raw) if isinstance(raw, dict) else raw
def m(t): return (t - sum(min(max(t - a, 0), b - a) for a, b in iv)) / tempo
FIX = {}
W = []; tag = False
for wd in raw:
    if wd.get("type") != "word": continue
    t = wd["text"]
    if t.startswith("["): tag = not t.endswith("]"); continue
    if tag:
        if t.endswith("]"): tag = False
        continue
    raw = FIX.get(t, t).strip("\"“”"); W.append(dict(w=raw, raw="St.\u00a0" if raw == "St." else raw, s=round(m(wd["start"]), 3), e=round(m(wd["end"]), 3)))
k = [w["w"] for w in W].index("St."); W[k - 2]["raw"] += ","  # captions break here, so "in St. Louis" stays together (the comma is not printed)
json.dump(W, open(os.path.join(A, "words.json"), "w"), indent=0)
print(len(W), "words, last ends %.2f" % W[-1]["e"])
