"""Trim pauses, fit the voice take to a target length, loudness-normalise, and remap word times.
usage: audio_prep.py RAW_MP3 WORDS_RAW_JSON TARGET_SECONDS"""
import numpy as np, wave, subprocess, re, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE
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
    raw = FIX.get(t, t).strip("\"“”"); W.append(dict(w=raw, raw=raw, s=round(m(wd["start"]), 3), e=round(m(wd["end"]), 3)))
json.dump(W, open(os.path.join(A, "words.json"), "w"), indent=0)
print(len(W), "words, last ends %.2f" % W[-1]["e"])

# Beats: silence added after a line so the sound that answers it can be heard. (last word, which time it is said, seconds)
BEATS = [("life", 2, 1.05), ("school", 1, 1.05), ("officer", 1, .2), ("guesses", 1, .4), ("book", 1, 1.05), ("died", 1, 1.2), ("fake", 1, 1.05)]
wv = wave.open(os.path.join(A, "vo.wav")); r2 = wv.getframerate(); v = np.frombuffer(wv.readframes(wv.getnframes()), np.int16).copy(); add = 0.
norm = lambda t: re.sub(r"[^a-z']", "", t.lower())
for word, n, gap in BEATS:
    i = [k for k, w in enumerate(W) if norm(w["w"]) == word][n - 1]; t = W[i + 1]["s"]; h = r2 // 50
    c = min(range(int((t - .22) * r2), int((t + .1) * r2), h // 4), key=lambda a: np.abs(v[a:a + h].astype(np.float32)).mean()) + h // 2   # the quietest spot between the two words
    print("beat after %-8s at %.2f s, level there %.0f of 32767" % (word, c / r2, np.abs(v[c - h // 2:c + h // 2].astype(np.float32)).mean()))
    v = np.concatenate([v[:c], np.zeros(int(gap * r2), np.int16), v[c:]]); W[i]["e"] = round(min(W[i]["e"], c / r2), 3)
    for w in W[i + 1:]: w["s"] = round(w["s"] + gap, 3); w["e"] = round(w["e"] + gap, 3)
wo = wave.open(os.path.join(A, "vo.wav"), "wb"); wo.setnchannels(1); wo.setsampwidth(2); wo.setframerate(r2); wo.writeframes(v.tobytes()); wo.close()
json.dump(W, open(os.path.join(A, "words.json"), "w"), indent=0); print("with beats: %.2f s, last word ends %.2f" % (len(v) / r2, W[-1]["e"]))
