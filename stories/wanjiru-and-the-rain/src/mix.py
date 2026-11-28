"""Final mix: voice + music bed (ducked under the voice) + sound effects timed to the word times.
Effects that land on top of speech are limited so they never reach within 8 dB of the narrator.
Writes audio/final_mix.wav and docs/mix_report.txt (objective levels: the mix cannot be judged by ear in this environment)."""
import numpy as np, subprocess, sys, os, re
os.environ["CEL_CACHE"] = "0"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
from shots import SHOTS, TW, B, TOTAL
A = os.path.join(HERE, "..", "audio") + os.sep
SR = 48000
MUSIC_DB = -15.0          # music bed level before ducking (v1 was -19)
EFFECT_CEILING_DB = -8.0  # an effect over speech is limited to this level relative to the narrator

def load(fn):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", fn, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12)

vo = load(A + "vo.wav"); N = int(TOTAL * SR) + SR // 2
vp = np.pad(vo, (0, N - len(vo)))
env = np.convolve(np.abs(vp), np.ones(4800) / 4800, "same")
duck_m = 10 ** (MUSIC_DB / 20) * (1 - 0.55 * np.clip(env / 0.04, 0, 1)); duck_s = 1 - 0.3 * np.clip(env / 0.05, 0, 1)
speech = np.convolve(np.abs(vp), np.ones(2400) / 2400, "same") > 0.02          # 50 ms windows where the narrator is speaking

ev = []   # (file, time, dB, max_seconds)
for a, b in zip(SHOTS, SHOTS[1:]):
    if a.set != b.set: ev.append(("whoosh_low", b.t0, -14, 1.0))
ev += [("crowd", 0.1, -12, 3.0), ("crowd", 3.1, -20, 2.4),
       ("vulture", B[4] + 0.2, -10, 2.2),
       ("earth_crack", TW(14.2), -7, 2.4), ("earth_sink", TW(15.8), -9, 2.0), ("earth_sink", TW(17.2), -11, 1.6),
       ("raindrops", TW(18.0), -8, 3.0),
       ("thunder", TW(20.9), -6, 3.5),
       ("chant", B[12] + 0.2, -12, 2.8),
       ("mud", B[13] + 0.3, -8, 1.8), ("chime", TW(30.9), -12, 1.6),
       ("sting", TW(33.3), -11, 1.2), ("goat", B[17] + 0.9, -10, 2.0), ("chime", B[19] + 0.4, -16, 1.6)]
mix = np.zeros(N, np.float32); cache = {}; report_rows = []
def put(name, x, t, db, mx, pk_early=False):
    pk = int(np.argmax(np.convolve(np.abs(x), np.ones(480) / 480, "same")))
    if pk_early: pk = min(pk, int(0.12 * SR))
    st = int(t * SR) - pk; a = max(st, 0); y = x[a - st:][:min(N - a, int(mx * SR))].copy()
    f = np.ones(len(y), np.float32); r = min(len(y), int(0.3 * SR)); f[-r:] = np.linspace(1, 0, r)
    y = y * f * 10 ** (db / 20)
    sp = speech[a:a + len(y)]; limited = 0.0
    if sp.sum() > SR * 0.05:                      # the effect overlaps speech: keep it clearly under the narrator
        rel = rms_db((y * duck_s[a:a + len(y)])[sp]) - rms_db(vp[a:a + len(y)][sp])
        if rel > EFFECT_CEILING_DB:
            limited = rel - EFFECT_CEILING_DB; y = y * 10 ** (-limited / 20)
    mix[a:a + len(y)] += y
    report_rows.append((name, t, limited))
for name, t, db, mx in ev:
    if name not in cache:
        cache[name] = load(A + "sfx/%s.mp3" % name)
        if name == "chant": cache[name] = cache[name][int(0.5 * SR):]    # the first half-second contains a stray "Oh."
    put(name, cache[name], t, db, mx, pk_early=name in ("crowd", "earth_crack", "earth_sink", "raindrops", "chant", "mud", "vulture"))
def bed_(name, t0, t1, db, fin=0.6, fout=1.0):
    x = load(A + "sfx/%s.mp3" % name); a, b = int(t0 * SR), min(int(t1 * SR), N)
    seg = np.resize(x, b - a).astype(np.float32); n_in, n_out = int(fin * SR), int(fout * SR)
    seg[:n_in] *= np.linspace(0, 1, n_in); seg[-n_out:] *= np.linspace(1, 0, n_out)
    mix[a:b] += seg * 10 ** (db / 20)
bed_("rain_loop", B[10] - 0.2, B[17] + 0.8, -19, 0.8, 1.6)
bed_("birds", B[17] - 0.2, TOTAL, -17, 0.8, 1.2)
mu = load(A + "music.mp3")[:N]; mu = np.pad(mu, (0, N - len(mu)))
mu[:int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR))
mu_end = int(40.0 * SR); mu[mu_end - int(0.3 * SR):mu_end] *= np.linspace(1, 0, int(0.3 * SR))   # the track ends on its own button; just soften the tail
bed = mix * duck_s + mu * duck_m
out = vp + bed
print(len(ev), "events + 2 beds =", round(len(ev) / (TOTAL / 10), 1), "per 10s")
out.astype(np.float32).tofile("/tmp/mix_w.f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/mix_w.f32", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "pcm_s16le", A + "final_mix.wav"], check=True)

# ---------------------------------------------------------------- objective checks
gap = ~speech
lines = ["MIX REPORT (objective levels; the mix has not been judged by ear)", ""]
lines.append("speech windows: %.1f s of %.1f s" % (speech.sum() / SR, N / SR))
lines.append("voice RMS while speaking:            %6.1f dB" % rms_db(vp[speech]))
lines.append("music + effects RMS while speaking:  %6.1f dB   (voice is %.1f dB above the bed)" % (rms_db(bed[speech]), rms_db(vp[speech]) - rms_db(bed[speech])))
lines.append("   of which music:                   %6.1f dB   (voice %.1f dB above)" % (rms_db((mu * duck_m)[speech]), rms_db(vp[speech]) - rms_db((mu * duck_m)[speech])))
lines.append("   of which effects/beds:            %6.1f dB   (voice %.1f dB above)" % (rms_db((mix * duck_s)[speech]), rms_db(vp[speech]) - rms_db((mix * duck_s)[speech])))
lines.append("music RMS in the gaps between words: %6.1f dB   (the bed comes up %.1f dB between words)" % (rms_db((mu * duck_m)[gap]), rms_db((mu * duck_m)[gap]) - rms_db((mu * duck_m)[speech])))
lim = [(n, t, l) for n, t, l in report_rows if l > 0.05]
lines.append("effects limited to stay %.0f dB under the narrator: %s" % (-EFFECT_CEILING_DB, ", ".join("%s@%.1fs (-%.1f dB)" % x for x in lim) if lim else "none needed"))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", A + "final_mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"\n\s+I:\s+(-?[0-9.]+) LUFS", r); LRA = re.findall(r"LRA:\s+([0-9.]+) LU", r); TP = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)
lines.append("final mix: integrated %s LUFS, loudness range %s LU, true peak %s dBFS" % (I[-1] if I else "?", LRA[-1] if LRA else "?", TP[-1] if TP else "?"))
open(os.path.join(HERE, "..", "docs", "mix_report.txt"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
