"""Mix for the marathon: narration, a ragtime bed ducked under the voice, and effects on their picture moments.
Writes ../audio/final_mix.wav and ../docs/mix_report.txt (objective levels: the mix is not judged by ear here).
Run from the top of the repo: python3 stories/marathon-1904/inked/mix.py"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "..", "inked-kit"), HERE]
import story
from inkedkit.film import start
A = os.path.join(HERE, "..", "audio") + os.sep; SR = 48000; TOTAL = 99.0; N = int(TOTAL * SR); MUSIC_DB = -9.0; CEILING = -8.0
said = story.said
def load(fn): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", fn, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def rms(x): return 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12)
vo = load(A + "vo.wav"); vp = np.pad(vo, (0, max(0, N - len(vo))))[:N]; vlev = rms(vp[np.abs(vp) > .02])
env = np.convolve(np.abs(vp), np.ones(4800) / 4800, "same"); duck_m = 10 ** (MUSIC_DB / 20) * (1 - .55 * np.clip(env / .04, 0, 1)); duck_s = 1 - .3 * np.clip(env / .05, 0, 1); speech = np.convolve(np.abs(vp), np.ones(2400) / 2400, "same") > .02
mu = load(A + "music.mp3")[:N]; mu = np.pad(mu, (0, N - len(mu))); mu[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR)); mu[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))
mix = np.zeros(N, np.float32); rep = []; FX = {}
def fx(n):
    if n not in FX: FX[n] = load(A + "sfx/%s.mp3" % n)
    return FX[n]
def put(name, t, db, mx=3., early=False, src=0., fin=0., fout=.3, peak=True):
    """Lay an effect down. With `peak`, its loudest moment lands on t."""
    x = fx(name)[int(src * SR):]; pk = int(np.argmax(np.convolve(np.abs(x[:int(mx * SR)]), np.ones(480) / 480, "same"))) if peak else 0; pk = min(pk, int(.12 * SR)) if early else pk
    st = int(t * SR) - pk; a = max(st, 0); y = x[a - st:][:min(N - a, int(mx * SR))].copy(); r = min(len(y), int(fout * SR)); y[-r:] *= np.linspace(1, 0, r); q = min(len(y), int(fin * SR))
    if q: y[:q] *= np.linspace(0, 1, q)
    y *= 10 ** (db / 20); sp = speech[a:a + len(y)]; lim = 0.
    if sp.sum() > SR * .05:
        rel = rms((y * duck_s[a:a + len(y)])[sp]) - rms(vp[a:a + len(y)][sp])
        if rel > CEILING: lim = rel - CEILING; y *= 10 ** (-lim / 20)
    mix[a:a + len(y)] += y; rep.append((name, t, lim))
def bed(name, t0, t1, db, src=0., fin=.4, fout=.6): put(name, t0, db, t1 - t0, src=src, fin=fin, fout=fout, peak=False)
S = start; flash = S(10) + .13
bed("cheer", 0., S(3) + .5, -11, 0, .05, .8)
put("pistol", flash, -2, 2.4, early=True); bed("cheer", flash + .15, S(11) + .4, -11, 2.)
bed("car", S(11), S(14) + .1, -9)
bed("dogs", S(18), S(21) + .2, -8, 0, .15)
put("scissors", S(23) + .95, -8, .9, early=True)
for c in (said(110) + .10, S(24) + 1.42): put("scissors", c, -6, .8, early=True)
bed("car", S(31), said(161), -10, 4.); put("backfire", said(161) - .06, -4, 2.2, early=True)
bed("cheer", S(35), S(37) + .75, -8, 1.); bed("boo", S(37) + .75, S(39) + .3, -8, .6, .3)
put("vial", said(209) + .05, -6, 1.6, early=True); put("vial", S(50) + .35, -8, 1.4, early=True); put("vial", S(52) + .2, -9, 1.2, early=True, src=1.)
bed("cheer", S(55), S(57) + .3, -9, 2., .5); put("cheer", S(56) + .5, -8, 1.6); bed("cheer", S(59) + .6, S(60) + .4, -12, 3.); bed("cheer", S(61), TOTAL, -9, 4., .5, 1.2)
out = np.clip(vp + mix * duck_s + mu * duck_m, -1, 1).astype(np.float32)
AF = "acompressor=threshold=-16dB:ratio=2:attack=8:release=160,loudnorm=I=-14.3:TP=-1.5:LRA=11"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", AF, "-ar", "48000", "-c:a", "pcm_s16le", A + "final_mix.wav"], input=out.tobytes(), check=True)
L = ["MIX REPORT (objective levels; not judged by ear)", "", "voice while speaking:   %6.1f dB" % rms(vp[speech]), "music while speaking:   %6.1f dB (voice %.1f dB above)" % (rms((mu * duck_m)[speech]), rms(vp[speech]) - rms((mu * duck_m)[speech])), "music between words:    %6.1f dB" % rms((mu * duck_m)[~speech])]
L.append("effects: " + ", ".join("%s@%.1fs%s" % (n, t, " (-%.1f dB to stay under the voice)" % l if l > .05 else "") for n, t, l in rep))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", A + "final_mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
L.append("final mix: %.2f s, integrated %s LUFS, true peak %s dBFS" % (len(load(A + "final_mix.wav")) / SR, re.findall(r"\n\s+I:\s+(-?[0-9.]+) LUFS", r)[-1], re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)[-1]))
open(os.path.join(HERE, "..", "docs", "mix_report.txt"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
