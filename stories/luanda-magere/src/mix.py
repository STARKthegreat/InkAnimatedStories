"""Mix voiceover + ElevenLabs SFX. Each one-shot is aligned so its attack (first strong transient) lands on the
action frame; beds and ambiences are faded and ducked under the voice with a sidechain envelope."""
import os, subprocess, numpy as np, wave
from shots import END, RT
HERE = os.path.dirname(os.path.abspath(__file__)); AUD = os.path.join(HERE, "..", "audio"); SFX = os.path.join(AUD, "sfx")
SR = 48000

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def onset(x, k=0.35):
    env = np.abs(x); thr = env.max() * k
    i = int(np.argmax(env > thr)); return i / SR

def db(v): return 10 ** (v / 20)

N = int(END * SR) + SR
vo = load(os.path.join(AUD, "voiceover.wav"))
bus_fx = np.zeros(N, np.float32); bus_bed = np.zeros(N, np.float32)

def place(bus, name, at, gain_db, start=0.0, length=None, fade_in=0.01, fade_out=0.08, align=True):
    x = load(os.path.join(SFX, name + ".mp3"))
    s0 = int(start * SR); x = x[s0:]
    if length: x = x[:int(length * SR)]
    if len(x) == 0: return
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi: x[:fi] *= np.linspace(0, 1, fi)
    if fo: x[-fo:] *= np.linspace(1, 0, fo)
    off = onset(x) if align else 0.0
    i0 = int((at - off) * SR)
    if i0 < 0: x = x[-i0:]; i0 = 0
    j = min(N, i0 + len(x)); bus[i0:j] += x[: j - i0] * db(gain_db)

CUES = []
def cue(kind, name, at, *rest, **k):
    """Cue times are written on the v1 timeline and mapped through RT to the v2 cut."""
    if "length" in k and k.get("abs_len") is None:
        k["length"] = max(0.05, RT(at + k["length"]) - RT(at)) if k["length"] > 1.5 else k["length"]
    k.pop("abs_len", None)
    CUES.append(((kind, name, RT(at)) + rest, k))
# one-shots, timed to the action frames in shots.py
cue("fx", "clang", 0.1, -7, length=1.2); cue("fx", "clang", 0.72, -6, length=1.4); cue("fx", "clang", 1.42, -7, length=1.4)
cue("fx", "crunch", 5.30 + 0.78 + 0.0, -7, length=2.2, fade_out=0.6)
cue("fx", "whoosh", 14.52, -9, length=1.0); cue("fx", "whoosh", 21.05, -9, length=1.0); cue("fx", "whoosh", 23.16, -9, length=1.0)
cue("fx", "whoosh", 24.45 + 0.75, -12, length=0.8)
cue("fx", "slice", 18.72 + 0.25, -8, length=1.0, fade_out=0.25)
cue("fx", "drip", 19.65, -8, length=1.2, fade_out=0.3, align=False)
cue("fx", "drip", 20.40, -9, length=0.6, fade_out=0.2, align=False)
cue("fx", "thud", 24.45 + 0.95, -5, length=1.6)
cue("fx", "rumble", 28.0, -6, length=2.4, fade_in=0.3, fade_out=0.8, align=False)
# beds / ambiences
cue("bed", "drums", 0.0, -17, length=14.52, fade_in=0.05, fade_out=0.4, align=False)
cue("bed", "drums", 23.16, -16, start=2.0, length=29.26 - 23.16, fade_in=0.15, fade_out=0.9, align=False)
cue("bed", "fire", 14.52, -15, length=21.05 - 14.52, fade_in=0.1, fade_out=0.15, align=False)
cue("bed", "run", 21.05, -12, length=23.16 - 21.05, fade_in=0.1, fade_out=0.15, align=False)
cue("bed", "river", 29.06, -15, length=END - RT(29.06), abs_len=True, fade_in=0.4, fade_out=1.2, align=False)

for a, k in CUES:
    place(bus_fx if a[0] == "fx" else bus_bed, *a[1:], **k)

# sidechain duck: beds drop ~7 dB under speech, one-shots ~3 dB
v = np.zeros(N, np.float32); v[:len(vo)] = vo[:N]
win = int(0.08 * SR)
env = np.sqrt(np.convolve(v ** 2, np.ones(win) / win, mode="same"))
act = np.clip(env / (env.max() * 0.15), 0, 1)
sm = int(0.12 * SR); act = np.convolve(act, np.ones(sm) / sm, mode="same")
mix = v + bus_bed * (1 - 0.55 * act) + bus_fx * (1 - 0.3 * act)
mix = mix[: int(END * SR)]
peak = np.abs(mix).max()
if peak > 0.97: mix *= 0.97 / peak
out = os.path.join(AUD, "final_mix.wav")
st = np.stack([mix, mix], 1)
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
print("mix", out, "peak %.2f" % peak, "dur %.2f" % (len(mix) / SR))
