"""Set the pauses of the voice take, normalise its loudness and work out each word's time in the film.
A pause is set by the word before it (GAPS), so the picture gets the beats it needs. No speed-up.
usage: python3 src/audio_prep.py          reads audio/takes/arkadius_1.mp3 and audio/words_raw.json, writes audio/vo.wav and audio/words.json"""
import numpy as np, wave, subprocess, re, json, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio"); SR = 48000
GAPS = {"days.": .34, "him.": .50, "coast,": .14, "Liyongo:": .26, "giant,": .16, "poet.": .42, "chains.": .38, "song,": .18, "inside.": .34, "bread,": .16, "it.": .44, "danced,": .16, "free.": .52, "him.#2": .34, "trusted.": .34,
        "son.": .52, "Father,": .34, "of?": .72, "feeling,": .16, "secret.": .44, "quiet.": .56, "didn't.": .52, "fingers.": .36, "needle.": .30, "navel.": .62, "slept.": .44, "up,": .20, "bow,": .16, "well,": .16, "shoot.": .44, "again.": .76, "princess.": .40, "you?": .52, "hurts.": .34}
LEAD, TAIL = .12, 1.20                                           # before the first word; after the last one, room for the loop
def take(fn, out): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(A, "takes", fn), "-ac", "1", "-ar", str(SR), out], check=True); return np.frombuffer(wave.open(out).readframes(10 ** 9), np.int16).astype(np.float32)
x = take("arkadius_1.mp3", "/tmp/l_a.wav").clip(-32768, 32767); D = len(x) / SR
w_ = wave.open("/tmp/l_raw.wav", "wb"); w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes(x.astype(np.int16).tobytes()); w_.close()
raw = json.load(open(os.path.join(A, "words_raw.json")))
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", "/tmp/l_raw.wav", "-af", "silencedetect=n=-36dB:d=0.10", "-f", "null", "-"], capture_output=True, text=True).stderr
sil = list(zip([float(v) for v in re.findall(r"silence_start: ([0-9.]+)", log)], [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", log)]))
on = np.convolve(np.abs(x), np.ones(480) / 480, "same") > 250; a0 = np.argmax(on) / SR - .02; z0 = D - np.argmax(on[::-1]) / SR + .12
pieces, pos, out, marks = [], max(0, a0), LEAD, []               # marks: (raw start, raw end, film start)
def add(a, b):
    global out
    q = x[int(a * SR):int(b * SR)].copy(); f = int(.006 * SR); q[:f] *= np.linspace(0, 1, f); q[-f:] *= np.linspace(1, 0, f); pieces.append(q); marks.append((a, b, out)); out += len(q) / SR
def quiet(s): global out; pieces.append(np.zeros(int(s * SR), np.float32)); out += int(s * SR) / SR
pieces.append(np.zeros(int(LEAD * SR), np.float32)); PAD = .05
for i, w in enumerate(raw[:-1]):
    k = 1 + sum(q["raw"] == w["raw"] for q in raw[:i]); g = GAPS.get(w["raw"] if k == 1 else "%s#%d" % (w["raw"], k))
    if g is None: continue
    nx = raw[i + 1]["s"]; c = [(s, e) for s, e in sil if s > w["s"] and s < nx + .12 and e > w["s"] + .1]
    if not c: print("no pause found after", w["raw"], w["s"]); continue
    s, e = max(c, key=lambda q: q[1] - q[0]); w["e"] = s + .02; raw[i + 1]["s"] = max(e, nx if nx < e + .3 else e) if nx > e else e
    add(pos, s + PAD); quiet(max(0, g - 2 * PAD)); pos = e - PAD
add(pos, z0); raw[-1]["e"] = min(raw[-1]["e"], z0 - .1); quiet(TAIL - .12)
def m(t):
    for a, b, o in marks:
        if t <= b: return o + max(0, t - a)
    return marks[-1][2] + t - marks[-1][0]
y = np.concatenate(pieces); w_ = wave.open("/tmp/l_cut.wav", "wb"); w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes(y.clip(-32768, 32767).astype(np.int16).tobytes()); w_.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/l_cut.wav", "-af", "loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", str(SR), os.path.join(A, "vo.wav")], check=True)
W = [dict(w=q["raw"].strip(".,:?"), raw=q["raw"], s=round(m(q["s"]), 3), e=round(m(q["e"]), 3)) for q in raw]
for a, b in zip(W, W[1:]): assert b["s"] >= a["s"], (a, b)
json.dump(W, open(os.path.join(A, "words.json"), "w"), indent=0); print("raw %.2f, film %.2f s, %d words" % (D, len(y) / SR, len(W))); print("  ".join("%s %.2f" % (q["raw"], q["s"]) for q in W))
