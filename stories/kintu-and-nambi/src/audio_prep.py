"""Set the pauses of the voice take, normalise its loudness and work out each word's time in the film.
A pause is set by the word before it (GAPS), so the picture gets the beats it needs. No speed-up.
The film opens on the second sentence of the take (FIRST), without its "Then": Death and the chicken are heard inside three seconds.
usage: python3 src/audio_prep.py          reads audio/takes/arkadius_1.mp3 and audio/words_raw.json, writes audio/vo.wav and audio/words.json"""
import numpy as np, wave, subprocess, re, json, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio"); SR = 48000
FIRST = ("Death", "chicken.")
GAPS = {"set.": .467, "Then": .24, "home,": .26, "chicken.": .38, "Buganda,": .12, "man,": .16, "cow.": .40, "sky,": .14, "him.": .42, "tests.": .36, "village.": .34, "dew.": .34, "same.": .34, "one.": .46, "go,": .14, "warning:": .26, "now,": .20, "anything.": .40, "brother,": .20, "Walumbe.": .40, "Walumbe": .30, "Death.": .60, "down,": .18, "hen.": .36, "it.": .36, "back,": .24, "moment.": .52, "down.": .46, "since.": .56, "small.": .42, "reckless,": .24}
LEAD, TAIL = .12, 1.30                                           # before the first word; after the last one, room for the loop
def take(fn, out): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(A, "takes", fn), "-ac", "1", "-ar", str(SR), out], check=True); return np.frombuffer(wave.open(out).readframes(10 ** 9), np.int16).astype(np.float32)
x = take("arkadius_1.mp3", "/tmp/k_a.wav").clip(-32768, 32767); D = len(x) / SR
w_ = wave.open("/tmp/k_raw.wav", "wb"); w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes(x.astype(np.int16).tobytes()); w_.close()
raw = json.load(open(os.path.join(A, "words_raw.json")))
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", "/tmp/k_raw.wav", "-af", "silencedetect=n=-36dB:d=0.10", "-f", "null", "-"], capture_output=True, text=True).stderr
sil = list(zip([float(v) for v in re.findall(r"silence_start: ([0-9.]+)", log)], [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", log)]))
on = np.convolve(np.abs(x), np.ones(480) / 480, "same") > 250; a0 = np.argmax(on) / SR - .02; z0 = D - np.argmax(on[::-1]) / SR + .12
parts, pieces, pos, out, marks = [], [], max(0, a0), LEAD, []    # parts: (first word, raw start, raw end, pause after); marks: (raw start, raw end, film start)
def add(a, b):
    global out
    q = x[int(a * SR):int(b * SR)].copy(); f = int(.006 * SR); q[:f] *= np.linspace(0, 1, f); q[-f:] *= np.linspace(1, 0, f); pieces.append(q); marks.append((a, b, out)); out += len(q) / SR
def quiet(s): global out; pieces.append(np.zeros(int(s * SR), np.float32)); out += int(s * SR) / SR
pieces.append(np.zeros(int(LEAD * SR), np.float32)); PAD = .05; first = 0
for i, w in enumerate(raw[:-1]):
    k = 1 + sum(q["raw"] == w["raw"] for q in raw[:i]); g = GAPS.get(w["raw"] if k == 1 else "%s#%d" % (w["raw"], k))
    if g is None: continue
    nx = raw[i + 1]["s"]; c = [(s, e) for s, e in sil if s > w["s"] and s < nx + .12 and e > w["s"] + .1]
    if not c: print("no pause found after", w["raw"], w["s"]); continue
    s, e = max(c, key=lambda q: q[1] - q[0]); w["e"] = s + .02; raw[i + 1]["s"] = max(e, nx if nx < e + .3 else e) if nx > e else e
    parts.append((first, i, pos, s + PAD, max(0, g - 2 * PAD))); pos = e - PAD; first = i + 1
parts.append((first, len(raw) - 1, pos, z0, TAIL - .12)); raw[-1]["e"] = min(raw[-1]["e"], z0 - .1)
i, j = (next(n for n, p in enumerate(parts) if w in [q["raw"] for q in raw[p[0]:p[1] + 1]]) for w in FIRST); parts = parts[i:j + 1] + [p for n, p in enumerate(parts) if not i - 1 <= n <= j]
for u, v, a, b, g in parts: add(a, b); quiet(g)
raw = [q for u, v, *_ in parts for q in raw[u:v + 1]]
def m(t): a, b, o = min(marks, key=lambda q: max(q[0] - t, t - q[1], 0)); return o + min(max(0, t - a), b - a)
y = np.concatenate(pieces); w_ = wave.open("/tmp/k_cut.wav", "wb"); w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes(y.clip(-32768, 32767).astype(np.int16).tobytes()); w_.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/k_cut.wav", "-af", "loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", str(SR), os.path.join(A, "vo.wav")], check=True)
W = [dict(w=q["raw"].strip(".,:"), raw=q["raw"], s=round(m(q["s"]), 3), e=round(m(q["e"]), 3)) for q in raw]
for a, b in zip(W, W[1:]): assert b["s"] >= a["s"], (a, b)
json.dump(W, open(os.path.join(A, "words.json"), "w"), indent=0); print("raw %.2f, film %.2f s, %d words" % (D, len(y) / SR, len(W))); print("  ".join("%s %.2f" % (q["raw"], q["s"]) for q in W))
