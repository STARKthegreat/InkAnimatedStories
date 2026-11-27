import numpy as np, subprocess, sys, os
os.environ["CEL_CACHE"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
from shots import SHOTS, TW, HOOK_END
os.chdir(os.path.join(HERE, '..', 'audio'))
SR = 48000
def load(fn):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", fn, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()
vo = load("vo.wav"); N = int(62.0 * SR) + SR // 2
ev = [("whoosh", HOOK_END, -15)]
for a, b in zip(SHOTS, SHOTS[1:]):
    if a.set != b.set:
        ev.append(("whoosh_low", b.t0, -14))
# story effects, first-take times mapped onto the new take
for name, t, db in [("knock", 0.61, -6), ("knock", 0.95, -9), ("knock_back", 3.41, -5), ("chime", 9.95, -15), ("cheer", 13.1, -9), ("cheer", 27.7, -10),
                    ("spear", 21.75, -8), ("groan", 22.45, -5), ("serpent", 24.7, -8), ("sting", 25.7, -10), ("fire", 28.8, -8),
                    ("bonk", 31.5, -5), ("chime", 32.7, -13), ("chop", 33.64, -5), ("bonk", 34.12, -10), ("tumble", 35.2, -7), ("tumble", 36.6, -12),
                    ("feast", 43.0, -8), ("sting", 44.6, -12), ("fire", 45.6, -13), ("chime", 51.07, -10), ("poof", 54.6, -8), ("poof", 55.45, -6),
                    ("crumble", 55.78, -11), ("crumble", 56.52, -11), ("crumble", 57.26, -11), ("chime", 59.7, -15)]:
    ev.append((name, TW(t), db))
mix = np.zeros(N, np.float32); cache = {}
for name, t, db in ev:
    if name not in cache:
        x = load("sfx/%s.mp3" % name); pk = int(np.argmax(np.convolve(np.abs(x), np.ones(480) / 480, 'same')))
        if name in ("cheer", "feast", "fire", "serpent", "tumble", "crumble"): pk = min(pk, int(0.15 * SR))
        cache[name] = (x, pk)
    x, pk = cache[name]
    st = int(t * SR) - pk; a = max(st, 0); x2 = x[a - st:][:min(N - a, int(1.6 * SR))]
    f = np.ones(len(x2), np.float32); r = min(len(x2), int(0.3 * SR)); f[-r:] = np.linspace(1, 0, r)
    mix[a:a + len(x2)] += x2 * f * 10 ** (db / 20)
oc = load("sfx/ocean.mp3")
for s in SHOTS:
    if s.set == "beach":
        a, b = int(s.t0 * SR), int(s.t1 * SR); mix[a:b] += np.resize(oc, b - a) * 10 ** (-15 / 20)
# music bed: fade in, end on its button near the final word, ducked hard under the voice
mu = load("music.mp3")[:N]; mu = np.pad(mu, (0, N - len(mu)))
mu[:int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR))
mu[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))
vp = np.pad(vo, (0, N - len(vo)))
env = np.convolve(np.abs(vp), np.ones(4800) / 4800, 'same')
duck_m = 10 ** (-20 / 20) * (1 - 0.55 * np.clip(env / 0.04, 0, 1))
duck_s = 1 - 0.3 * np.clip(env / 0.05, 0, 1)
out = vp + mix * duck_s + mu * duck_m
print(len(ev), "events =", round(len(ev) / 6.2, 1), "per 10s")
out.astype(np.float32).tofile("/tmp/mix_v2.f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/mix_v2.f32", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "pcm_s16le", "final_mix_v2.wav"], check=True)
