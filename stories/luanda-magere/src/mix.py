"""Mix voiceover + ElevenLabs SFX for the v5 cut.
Every clip is first brought to one common loudness (the raw clips differ by about 40 dB), so a cue's gain means what it
says: dB relative to the voice. One-shots land their attack on the action frame; beds are ducked under speech.
The script then measures the result per cue and writes docs/mix_report.md."""
import os, re, subprocess, numpy as np, wave
from shots import SHOTS, END
HERE = os.path.dirname(os.path.abspath(__file__)); AUD = os.path.join(HERE, "..", "audio"); SFX = os.path.join(AUD, "sfx")
SR = 48000

def load(path, af=None):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

KW = "highpass=f=70,treble=g=4:f=1700:w=0.7"       # rough K-weighting: how loud it is to the ear, not to the meter
def win_rms(x, w=0.4, hop=0.1):
    n, h = int(w * SR), int(hop * SR); c = np.concatenate([[0], np.cumsum(x.astype(np.float64) ** 2)])
    i = np.arange(0, max(1, len(x) - n), h); return np.sqrt((c[np.minimum(i + n, len(x))] - c[i]) / n + 1e-12)
def todb(v): return 20 * np.log10(v + 1e-9)

def onset(x, k=0.35):
    env = np.abs(x); return int(np.argmax(env > env.max() * k)) / SR
def db(v): return 10 ** (v / 20)

_c = {}
def clip(name, kind):
    """kind 'hit': the loudest 0.4 s is set to 0 dB re voice; kind 'bed': the median level is."""
    if (name, kind) not in _c:
        p = os.path.join(SFX, name + ".mp3"); r = win_rms(load(p, KW)); lv = todb(r.max()) if kind == "hit" else todb(np.median(r[r > r.max() * 0.05]))
        _c[name, kind] = load(p) * db(VOICE - lv)
    return _c[name, kind]

def S(i): return SHOTS[i - 1].t0                    # shot i start (1-based, as in docs/shot_list.md)
def E(i): return SHOTS[i - 1].t1
def A(i, a): return S(i) + a                        # action time a inside shot i
def W(i, ph, d=0.0): return S(i) + SHOTS[i - 1].at(ph) + d

N = int(END * SR) + SR
vo = load(os.path.join(AUD, "voiceover.wav")); vk = win_rms(load(os.path.join(AUD, "voiceover.wav"), KW)); VOICE = todb(np.median(vk[vk > vk.max() * 0.15]))
bus_fx = np.zeros(N, np.float32); bus_bed = np.zeros(N, np.float32); CUES = []

def soft(x, t=0.55):                                 # tame peaks of very spiky clips after normalising
    a = np.abs(x); return np.where(a > t, np.sign(x) * (t + (0.8 - t) * np.tanh((a - t) / (0.8 - t))), x).astype(np.float32)

def place(bus, kind, name, at, gain_db, start=0.0, length=None, fade_in=0.01, fade_out=0.08, align=True):
    x = clip(name, kind)[int(start * SR):]
    if align: x = x[max(0, int((onset(x) - 0.12) * SR)):]          # start just before the attack, so trimming cannot remove it
    if kind == "bed" and not start:                                 # start a bed where the clip has already got going
        r = win_rms(x); x = x[int(np.argmax(r > np.median(r) * 0.8) * 0.1 * SR):]
    if length and len(x) < length * SR and kind == "bed": x = np.tile(x, int(length * SR / len(x)) + 1)
    if length: x = x[:int(length * SR)]
    x = soft(x * db(gain_db)); fi, fo = int(fade_in * SR), min(int(fade_out * SR), len(x) // 2)
    if fi: x[:fi] *= np.linspace(0, 1, fi)
    if fo: x[-fo:] *= np.linspace(1, 0, fo)
    i0 = int((at - (onset(x) if align else 0.0)) * SR)
    if i0 < 0: x = x[-i0:]; i0 = 0
    j = min(N, i0 + len(x)); bus[i0:j] += x[: j - i0]; CUES.append((kind, name, at, gain_db, i0, j))

def fx(name, at, g, **k): place(bus_fx, "hit", name, at, g, **k)
def bed(name, t0, t1, g, start=0.0, fi=0.3, fo=0.5): place(bus_bed, "bed", name, t0, g, start=start, length=t1 - t0, fade_in=fi, fade_out=fo, align=False)

# ---- one-shots on action frames (dB relative to the voice)
for a in (0.1, 0.72, 1.42): fx("clang", A(1, a), -4, length=1.3)
fx("crunch", A(3, 0.78), -5, length=2.0, fade_out=0.6)
for t in (A(7, 0.5), W(7, "the nandi spears", 0.45), W(7, "alone", 0.25)): fx("clang", t, -5, length=1.2)
fx("thud", W(20, "he falls", 0.52), -5, length=1.4)
fx("heartbeat", S(21), -6, length=E(21) - S(21) + 0.4, fade_out=0.4, align=False)
fx("slice", W(25, "to his shadow", -0.05), -6, length=0.9, fade_out=0.25)
for d in (0.1, 0.62): fx("drip", W(25, "bleeds", d), 0, length=0.6, fade_out=0.2)
fx("whoosh", E(31) - 0.12, -6, length=0.8)
fx("thud", W(32, "shadow", 0.08), -1, length=1.5)
fx("thud", W(33, "falls", 0.28), -4, length=1.5)
fx("rumble", S(34) + 0.2, -6, length=2.2, fade_in=0.2, fade_out=0.8, align=False)
for k in (1, 3, 5): fx("slice", A(37, 0.285 * k), -14, length=0.4, fade_out=0.15)
for i, x in enumerate(SHOTS, 1):
    if x.trans.startswith("WHIP"): fx("whoosh", x.t0, -10, length=1.0)

# ---- beds / ambiences
bed("drums", 0.0, S(10), -17, fi=0.05, fo=0.6)
bed("lowing", S(4), E(4) + 0.3, -12)
bed("hooves", S(5), E(5) + 0.3, -9, fi=0.15)
bed("run", S(6), E(6), -13, fi=0.1, fo=0.3)
bed("chant", S(9), E(9) + 0.2, -11, fi=0.12, fo=0.3)
bed("fire", S(12), E(12), -14, fi=0.2, fo=0.2)
bed("chant", S(17), E(17) + 0.1, -12, fi=0.12, fo=0.3)
bed("fire", S(18), E(26), -16, start=2.0, fi=0.2, fo=0.3)
bed("bubbling", S(18), E(19), -15, fi=0.2, fo=0.3)
bed("run", S(27), E(27), -9, fi=0.15, fo=0.2)
bed("drums", S(28), E(32), -14, start=2.0, fi=0.1, fo=0.9)
bed("run", S(29), W(30, "not aim"), -11, start=1.0, fi=0.1, fo=0.2)
bed("river", S(35) - 0.2, END, -12, fi=0.4, fo=1.2)

# ---- sidechain: beds drop ~5 dB under speech, one-shots ~2 dB
v = np.zeros(N, np.float32); v[:len(vo)] = vo[:N]
win = int(0.08 * SR); env = np.sqrt(np.convolve(v ** 2, np.ones(win) / win, mode="same"))
act = np.clip(env / (env.max() * 0.15), 0, 1); sm = int(0.12 * SR); act = np.convolve(act, np.ones(sm) / sm, mode="same")
B, F = bus_bed * (1 - 0.44 * act), bus_fx * (1 - 0.2 * act); n = int(END * SR); mix = (v + B + F)[:n]

def write(p, m):
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def meter(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; r = r[r.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", r)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", r)[1])
tmp, out = os.path.join(AUD, "_mix.tmp"), os.path.join(AUD, "final_mix.wav")
write(tmp, mix * 0.5); I0, _ = meter(tmp); G = -15.0 - (I0 + 6.02)
write(tmp, mix * 0.4)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "wav", "-i", tmp, "-af", "volume=%.2fdB,aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=false,aresample=48000" % (G + 7.96), "-ac", "2", "-c:a", "pcm_s16le", out], check=True); os.remove(tmp)
I, TP = meter(out)

# ---- report: what is really in the mix, cue by cue
def kw(x): 
    p = os.path.join(AUD, "_kw.tmp"); write(p, x * 0.5); y = load(p, KW) * 2; os.remove(p); return y
vK, bK, fK = kw(v[:n]), kw(B[:n]), kw(F[:n])
def lev(x, a, b): r = win_rms(x[a:b] if b - a > 0.45 * SR else np.pad(x[a:b], (0, int(0.45 * SR)))); return r
L = ["# Mix report", "", "Written by `src/mix.py`. Levels are measured in the finished buses, after ducking, in dB relative to the voice's median level.", "",
     "- Integrated loudness: **%.1f LUFS**, true peak **%.1f dBTP**, length %.2f s" % (I, TP, len(mix) / SR)]
sp = win_rms(vK); r = win_rms(bK + fK); m = sp > db(VOICE - 8); d = todb(sp[m]) - todb(r[m])
L += ["- While the narrator speaks, the voice is above everything else by a median of **%.1f dB** (5th percentile %.1f dB)" % (np.median(d), np.percentile(d, 5)), "", "| time | type | clip | level vs voice |", "|---|---|---|---|"]
for k, nm, at, g, a, b in sorted(CUES, key=lambda c: c[4]):
    q = lev(bK if k == "bed" else fK, a, min(b, n)); L.append("| %.2f s | %s | %s | %+.1f dB |" % (at, "bed" if k == "bed" else "hit", nm, (todb(np.median(q)) if k == "bed" else todb(q.max())) - VOICE))
open(os.path.join(HERE, "..", "docs", "mix_report.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
