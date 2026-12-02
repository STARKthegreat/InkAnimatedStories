"""Mix voiceover + ElevenLabs SFX for the v4 cut.
One-shots are aligned so their attack (first strong transient) lands on the action frame; beds/ambiences are faded
and ducked under the voice by a sidechain envelope. Cue times come from the shot list, so they follow any re-timing."""
import os, subprocess, numpy as np, wave
from shots import SHOTS, END
HERE = os.path.dirname(os.path.abspath(__file__)); AUD = os.path.join(HERE, "..", "audio"); SFX = os.path.join(AUD, "sfx")
SR = 48000

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def onset(x, k=0.35):
    env = np.abs(x); return int(np.argmax(env > env.max() * k)) / SR

def db(v): return 10 ** (v / 20)

def S(i): return SHOTS[i - 1].t0                    # shot i start (1-based, as in docs/shot_list.md)
def E(i): return SHOTS[i - 1].t1
def A(i, a):
    """Action time `a` inside shot i, in that shot's native timing (reused shots are time-scaled)."""
    x = SHOTS[i - 1]; nat = getattr(x, "nat", None)
    return x.t0 + (a * (x.t1 - x.t0) / nat if nat else a)

N = int(END * SR) + SR
vo = load(os.path.join(AUD, "voiceover.wav"))
bus_fx = np.zeros(N, np.float32); bus_bed = np.zeros(N, np.float32)

def place(bus, name, at, gain_db, start=0.0, length=None, fade_in=0.01, fade_out=0.08, align=True):
    x = load(os.path.join(SFX, name + ".mp3"))[int(start * SR):]
    if length: x = x[:int(length * SR)]
    if len(x) < 10: return
    fi, fo = int(fade_in * SR), min(int(fade_out * SR), len(x) // 2)
    if fi: x[:fi] *= np.linspace(0, 1, fi)
    if fo: x[-fo:] *= np.linspace(1, 0, fo)
    i0 = int((at - (onset(x) if align else 0.0)) * SR)
    if i0 < 0: x = x[-i0:]; i0 = 0
    j = min(N, i0 + len(x)); bus[i0:j] += x[: j - i0] * db(gain_db)

def fx(name, at, g, **k): place(bus_fx, name, at, g, **k)
def bed(name, t0, t1, g, start=0.0, fi=0.3, fo=0.5): place(bus_bed, name, t0, g, start=start, length=t1 - t0, fade_in=fi, fade_out=fo, align=False)

# ---- one-shots on action frames
for a in (0.1, 0.72, 1.42): fx("clang", A(1, a), -7, length=1.3)
fx("crunch", A(3, 0.78), -7, length=2.0, fade_out=0.6)
for a in (0.55, 1.15, 1.8): fx("clang", A(7, a), -8, length=1.2)
fx("heartbeat", S(20), -6, length=E(20) - S(20) + 0.4, fade_out=0.4, align=False)
fx("slice", A(23, 0.25), -8, length=1.0, fade_out=0.25)
fx("drip", A(23, 0.93), -9, length=1.0, fade_out=0.3, align=False)
fx("drip", A(23, 1.68), -8, length=0.8, fade_out=0.2, align=False)
for a in (0.3, 0.9): fx("whoosh", A(27, a), -14, length=0.8)
fx("whoosh", A(29, 0.7), -12, length=0.8)
fx("thud", A(29, 0.95), -5, length=1.6)
fx("rumble", A(30, 1.5), -6, length=2.4, fade_in=0.3, fade_out=0.8, align=False)
for i, x in enumerate(SHOTS, 1):
    if x.trans.startswith("WHIP"): fx("whoosh", x.t0, -10, length=1.0)

# ---- beds / ambiences
bed("drums", 0.0, S(10), -18, fi=0.05, fo=0.6)
bed("lowing", S(4), E(4) + 0.3, -15)
bed("hooves", S(5), E(5) + 0.4, -11, fi=0.15)
bed("chant", S(9), E(9) + 0.2, -13, fi=0.15, fo=0.3)
bed("fire", S(12), E(12), -15, fi=0.2, fo=0.2)
bed("fire", S(17), E(24), -16, start=6.0, fi=0.2, fo=0.3)
bed("bubbling", S(17), E(18), -13, fi=0.2, fo=0.3)
bed("run", S(25), E(25), -12, fi=0.15, fo=0.2)
bed("drums", S(26), E(30), -16, start=2.0, fi=0.1, fo=0.9)
bed("river", S(31) - 0.2, END, -15, fi=0.4, fo=1.4)

# ---- sidechain: beds drop ~7 dB under speech, one-shots ~3 dB
v = np.zeros(N, np.float32); v[:len(vo)] = vo[:N]
win = int(0.08 * SR)
env = np.sqrt(np.convolve(v ** 2, np.ones(win) / win, mode="same"))
act = np.clip(env / (env.max() * 0.15), 0, 1)
sm = int(0.12 * SR); act = np.convolve(act, np.ones(sm) / sm, mode="same")
mix = (v + bus_bed * (1 - 0.55 * act) + bus_fx * (1 - 0.3 * act))[: int(END * SR)]
peak = np.abs(mix).max()
if peak > 0.86: mix *= 0.86 / peak
out = os.path.join(AUD, "final_mix.wav")
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes()); w.close()
print("mix %s peak %.2f dur %.2f" % (out, peak, len(mix) / SR))
