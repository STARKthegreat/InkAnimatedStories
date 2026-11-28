"""Mix for The Emu War: narration + music bed (ducked under the voice) + wheat-wind bed + sound effects on their word times.
Writes audio/final_mix.wav and docs/mix_report.txt (objective levels: the mix is not judged by ear here)."""
import numpy as np, subprocess, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "audio") + os.sep
SR = 48000; TOTAL = 90.0; N = int(TOTAL * SR)
WORDS = __import__("json").load(open(A + "words.json"))
def wt(i): return WORDS[i]["s"]
def load(fn):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", fn, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12)
MUSIC_DB = -15.0; EFFECT_CEILING_DB = -8.0

vo = load(A + "vo.wav"); vp = np.pad(vo, (0, max(0, N - len(vo))))[:N]
env = np.convolve(np.abs(vp), np.ones(4800) / 4800, "same")
duck_m = 10 ** (MUSIC_DB / 20) * (1 - 0.55 * np.clip(env / 0.04, 0, 1))
duck_s = 1 - 0.3 * np.clip(env / 0.05, 0, 1)
speech = np.convolve(np.abs(vp), np.ones(2400) / 2400, "same") > 0.02

mu = load(A + "music.mp3")[:N]; mu = np.pad(mu, (0, N - len(mu)))
mu[:int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR)); mu[N - int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))

mix = np.zeros(N, np.float32); report = []
def put(name, t, db, pk_early=False, mx=3.0):
    x = load(A + "sfx/%s.mp3" % name)
    pk = int(np.argmax(np.convolve(np.abs(x), np.ones(480) / 480, "same")))
    if pk_early: pk = min(pk, int(0.12 * SR))
    st = int(t * SR) - pk; a = max(st, 0); y = x[a - st:][:min(N - a, int(mx * SR))].copy()
    f = np.ones(len(y), np.float32); r = min(len(y), int(0.3 * SR)); f[-r:] = np.linspace(1, 0, r)
    y = y * f * 10 ** (db / 20)
    sp = speech[a:a + len(y)]; limited = 0.0
    if sp.sum() > SR * 0.05:
        rel = rms_db((y * duck_s[a:a + len(y)])[sp]) - rms_db(vp[a:a + len(y)][sp])
        if rel > EFFECT_CEILING_DB: limited = rel - EFFECT_CEILING_DB; y = y * 10 ** (-limited / 20)
    mix[a:a + len(y)] += y; report.append((name, t, limited))

def bed(name, t0, t1, db, fin=0.6, fout=1.0):
    x = load(A + "sfx/%s.mp3" % name); a, b = int(t0 * SR), min(int(t1 * SR), N)
    seg = np.resize(x, b - a).astype(np.float32); n_in, n_out = int(fin * SR), int(fout * SR)
    seg[:n_in] *= np.linspace(0, 1, n_in); seg[-n_out:] *= np.linspace(1, 0, n_out)
    mix[a:b] += seg * 10 ** (db / 20)

bed("wheat_wind", 0.0, TOTAL, -22, 1.0, 1.5)
# sound effects on their words
put("emu_boom", wt(13) + 0.2, -8)
put("stampede", wt(51) + 0.1, -9, pk_early=True, mx=3.0)
put("machinegun", wt(89), -7, pk_early=True, mx=2.0)
put("machinegun", wt(96) + 0.4, -12, pk_early=True, mx=2.0)
put("stampede", wt(104), -11, pk_early=True, mx=2.5)
put("typewriter", wt(181), -10, mx=3.0)
put("bugle", wt(210), -8, mx=3.0)
put("sting", wt(243), -10, mx=2.0)
put("sting", wt(257), -12, mx=2.0)

out = vp + mix * duck_s + mu * duck_m
res = np.clip(out, -1, 1).astype(np.float32); res.tofile("/tmp/emu_mix.f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/emu_mix.f32", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "pcm_s16le", A + "final_mix.wav"], check=True)

gap = ~speech
L = ["MIX REPORT (objective levels; not judged by ear)", ""]
L.append("voice RMS while speaking: %6.1f dB" % rms_db(vp[speech]))
L.append("music RMS while speaking: %6.1f dB (voice %.1f dB above)" % (rms_db((mu * duck_m)[speech]), rms_db(vp[speech]) - rms_db((mu * duck_m)[speech])))
L.append("music RMS between words:  %6.1f dB" % rms_db((mu * duck_m)[gap]))
lim = [(n, t, l) for n, t, l in report if l > 0.05]
L.append("effects limited to stay 8 dB under the narrator: %s" % (", ".join("%s@%.1fs (-%.1f dB)" % x for x in lim) if lim else "none needed"))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", A + "final_mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"\n\s+I:\s+(-?[0-9.]+) LUFS", r); TP = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)
L.append("final mix: integrated %s LUFS, true peak %s dBFS" % (I[-1] if I else "?", TP[-1] if TP else "?"))
open(os.path.join(HERE, "..", "docs", "mix_report.txt"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
