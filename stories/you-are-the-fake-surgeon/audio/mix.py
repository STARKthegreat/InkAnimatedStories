"""Mix for you are the fake surgeon: narration, three pieces of music that follow the story, ducked under the voice, and effects on the words they belong to.
Writes final_mix.wav and ../docs/mix_report.txt (objective levels: the mix is not judged by ear here).
Run from the top of the repo: python3 stories/you-are-the-fake-surgeon/audio/mix.py"""
import json, os, re, subprocess, sys
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)) + os.sep; HERE = A; SR = 48000; W = json.load(open(A + "words.json"))
ASKED = round((W[-1]["e"] + 1.1) * 30) / 30; TOTAL = ASKED + 3.;   # the last question, then three seconds for the card "This actually happened in 1951"
N = int(TOTAL * SR); OUT = "final_mix.wav"; MUSIC_DB = -10.0; CEILING = -8.0
SKIP = {"shocked": .09, "snap": .85, "vial": 1.15, "horn": .2, "morse": .2}   # seconds of near-silence at the start of the files
def said(word, n=1, end=False):
    """When the narrator says a word for the nth time."""
    q = [w for w in W if re.sub(r"[^a-z']", "", w["w"].lower()) == word]; return q[n - 1]["e" if end else "s"]
def load(fn): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", fn, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def rms(x): return 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12)
vo = load(A + "vo.wav"); vp = np.pad(vo, (0, max(0, N - len(vo))))[:N]; vlev = rms(vp[np.abs(vp) > .02])
env = np.convolve(np.abs(vp), np.ones(4800) / 4800, "same"); duck_m = 10 ** (MUSIC_DB / 20) * (1 - .55 * np.clip(env / .04, 0, 1)); duck_s = 1 - .3 * np.clip(env / .05, 0, 1); speech = np.convolve(np.abs(vp), np.ones(2400) / 2400, "same") > .02
mu = np.zeros(N, np.float32)
def score(name, t0, t1, db=0., src=0., fin=.05, fout=.3, even=0.):
    """Lay a piece of music from t0 to t1, brought to -14 dB so the three pieces match. `even` (0 to 1) lifts its quiet stretches."""
    m = load(A + "music/%s.mp3" % name)
    if even:
        k = 3 * SR; c = np.concatenate([np.full(k // 2, m[0] ** 2), m.astype(np.float64) ** 2, np.zeros(k)]).cumsum(); lev = 10 * np.log10((c[k:k + len(m)] - c[:len(m)]) / k + 1e-9)
        m = m * 10 ** (np.clip((np.percentile(lev, 80) - lev) * even, -6, 16) / 20).astype(np.float32); m = np.tanh(m / .5) * .5
    m = m * 10 ** ((-14 + db - rms(m[np.abs(m) > .005])) / 20); m = m[int(src * SR):][:int((t1 - t0) * SR)].copy()
    if len(m) < int((t1 - t0) * SR) - SR // 10: print("!! %s is %.1f s short" % (name, t1 - t0 - len(m) / SR))
    a, b = int(fin * SR), int(fout * SR); m[:a] *= np.linspace(0, 1, a); m[-b:] *= np.linspace(1, 0, b); q = int(t0 * SR); m = m[:N - q]; mu[q:q + len(m)] += m
LIVE = said("died", end=True) + .02; TURN = said("that's") - .4; ASK = said("do", 3, end=True) + .05; SHUT = said("shut") - .12
score("1_tense", 0, ASK, fin=.02, fout=.12, db=2, even=.8)                  # until the question: then nothing but a heartbeat
score("1_tense", SHUT, LIVE + .05, src=22., fin=.08, fout=.25, db=2, even=.8)   # back in as the cabin door shuts, until they live
score("2_joy", LIVE, TURN + .5, db=6, fin=.02, fout=.7)      # everyone lives, and you are famous
score("3_ending", TURN, ASKED, fin=.3, fout=1.)              # "and that's the problem" to the last question
for w, n in (("life", 1), ("school", 1), ("fake", 1)):   # the music holds its breath for the shocked sound
    a = int(said(w, n, end=True) * SR); k = int(.08 * SR); e = a + int(1.05 * SR); mu[a:a + k] *= np.linspace(1, .12, k); mu[a + k:e] *= .12; mu[e:e + k] *= np.linspace(.12, 1, k)
if "--no-music" in sys.argv: mu = mu * 0; OUT = "preview_no_music.wav"
mix = np.zeros(N, np.float32); rep = []; FX = {}
def fx(n):
    """An effect, starting where its sound starts, with its loudest quarter second at -18 dB, so the levels below compare."""
    if n not in FX:
        x = load(A + "sfx/%s.mp3" % n)[int(SKIP.get(n, 0) * SR):]; k = SR // 4
        FX[n] = x * 10 ** ((-18 - max(rms(x[i:i + k]) for i in range(0, max(1, len(x) - k), k // 4))) / 20)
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
    mix[a:a + len(y)] += y; k = SR // 10; rep.append((name, t, max(rms(y[i:i + k] * duck_s[a + i:a + i + len(y[i:i + k])]) for i in range(0, max(1, len(y) - k), k))))
def bed(name, t0, t1, db, src=0., fin=.4, fout=.6): put(name, t0, db, t1 - t0, src=src, fin=fin, fout=fout, peak=False)
def shock(word, n=1, big=0.):
    """The user's shocked sound, whole, in the beat after an outrageous line."""
    put("shocked", said(word, n, end=True) + .03, 5 + big, 1.2, fout=.08, peak=False)
shock("life", 1, 1); shock("school"); put("chime", said("officer", end=True) + .05, -2, 1.2, early=True); put("bonk", said("guess", end=True) + .08, 4, .8, early=True)
shock("fake", big=1)
bed("heartbeat", said("so") - .05, said("your", 3) - .1, -6)                                                     # keep your face calm
bed("ocean", said("now") - .05, said("your", 6), -9); bed("horn", said("now") + .1, said("your", 6) - .1, -5, fin=.1, fout=1.)
put("knock", said("first") + .05, -5, 1., early=True)
put("vial", said("painkiller"), -5, .8); put("snap", said("pull") + .18, 1, .6); put("chime", said("confident") - .05, -6, 1., early=True)   # the syringe, the tooth, the swagger
bed("ocean", said("then"), said("every"), -8); bed("heartbeat", said("every"), ASK, -3); bed("heartbeat", ASK - .05, SHUT + .05, 5, fin=.05, fout=.1)   # the question, alone with a heartbeat
put("thud", said("shut") + .12, -1, 1.2); put("thud", said("textbook"), -4, 1.)                                  # the door, the book
bed("pages", said("read") - .1, said("then", 2) + .05, 6, fin=.05, fout=.2); bed("heartbeat", said("then", 2), said("they") + .1, -3)
put("vial", said("knife"), -5, .8)
put("chime", said("died", end=True) + .02, 2, 2., early=True); bed("cheer_big", said("died", end=True) - .05, said("newspapers"), 3, fin=.1, fout=1.2)   # everyone lives
bed("typewriter", said("newspapers") - .15, said("problem"), -5, fin=.05); bed("morse", said("message") - .3, said("surgeon", 2) - .2, -6, fin=.05)
put("whoosh", said("throws") + .1, -4, 1., early=True); put("snap", said("confess") + .1, -6, .6)
bed("heartbeat", said("table") - .2, ASKED, -4, fout=.1); put("thud", ASKED + .10, 5, 1.2); put("snap", ASKED + .10, -2, .6)   # the stamp lands
bed("heartbeat", ASKED + .7, TOTAL, 0, fin=.2, fout=.5); bed("ocean", ASKED - .1, TOTAL, -6, fin=.1, fout=.6)
out = np.clip(vp + mix * duck_s + mu * duck_m, -1, 1).astype(np.float32)
AF = "acompressor=threshold=-16dB:ratio=2:attack=8:release=160,loudnorm=I=-14.3:TP=-1.5:LRA=11"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", AF, "-ar", "48000", "-c:a", "pcm_s16le", A + OUT], input=out.tobytes(), check=True)
L = ["MIX REPORT (objective levels; not judged by ear)", "", "voice while speaking:   %6.1f dB" % rms(vp[speech]), "music while speaking:   %6.1f dB (voice %.1f dB above)" % (rms((mu * duck_m)[speech]), rms(vp[speech]) - rms((mu * duck_m)[speech])), "music between words:    %6.1f dB" % rms((mu * duck_m)[~speech])]
L.append("effects: " + ", ".join("%s@%.1fs%s" % (n, t, " (-%.1f dB to stay under the voice)" % l if l > .05 else "") for n, t, l in rep))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", A + OUT, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
L.append("final mix: %.2f s, integrated %s LUFS, true peak %s dBFS" % (len(load(A + OUT)) / SR, re.findall(r"\n\s+I:\s+(-?[0-9.]+) LUFS", r)[-1], re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)[-1]))
open(os.path.join(A, "..", "docs", "mix_report.txt"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
