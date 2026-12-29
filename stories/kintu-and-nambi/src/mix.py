"""Final mix: voice, music bed ducked under the voice, and sound effects at the times of the words and cuts.
An effect that lands on speech is limited so it stays under the narrator.
usage: python3 src/mix.py     writes audio/final_mix.wav and docs/mix_report.txt (measured levels; nobody judged this mix by ear while it was made)"""
import numpy as np, subprocess, os, re, json
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio") + os.sep; ST = A + "../../"; SR = 48000; LEN = 63.96
MUSIC_DB, CEIL = -15.0, -9.0
def load(fn): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", fn, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def rms(x): return 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12)
def smooth(x, n): c = np.cumsum(np.pad(x.astype(np.float64), (n, 0))); y = (c[n:] - c[:-n]) / n; return np.roll(y, -n // 2)
W = json.load(open(A + "words.json")); key = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
def at(w, k=0): return [q["s"] for q in W if key(q["raw"]) == key(w)][k]
N = int(round(LEN * SR)); vo = load(A + "vo.wav")[:N]; vo = np.pad(vo, (0, N - len(vo))); env = smooth(np.abs(vo), 4800); talk = smooth(np.abs(vo), 2400) > .02
wanj, luan, roma, meka = (ST + s + "/audio/sfx/%s.mp3" for s in ("wanjiru-and-the-rain", "luanda-magere", "how-one-priest-cancelled-the-roman-empire", "mekatilili-wa-menza")); own = A + "sfx/%s.mp3"
bus, big = np.zeros(N, np.float32), np.zeros(N, np.float32); rows = []
def put(src, name, t, db, mx, skip=0., fade=.35, free=False, peak=True):
    """One effect with its loudest moment (or its start) at t. free: may stand level with the voice."""
    x = load(src % name)[int(skip * SR):]; x = x / (np.abs(x).max() + 1e-9) * .5; k = int(np.argmax(smooth(np.abs(x[:int(1.2 * SR)]), 480))) if peak else 0; st = int(t * SR) - k; a = max(st, 0); y = x[a - st:][:min(N - a, int(mx * SR))].copy()
    if len(y) < 10: return
    f = min(len(y), int(fade * SR)); y[-f:] *= np.linspace(1, 0, f); y *= 10 ** (db / 20); sp = talk[a:a + len(y)]; cut = 0.
    if sp.sum() > .05 * SR and not free: cut = max(0., rms(y[sp]) - rms(vo[a:a + len(y)][sp]) - CEIL); y *= 10 ** (-cut / 20)
    (big if free else bus)[a:a + len(y)] += y; rows.append((name, t, cut))
def bed(src, name, a, b, db, fi=.5, fo=.8):
    x = load(src % name); x = x / (np.abs(x).max() + 1e-9) * .5; i, j = int(max(a, 0) * SR), min(int(b * SR), N); y = np.resize(x, j - i).astype(np.float32).copy(); p, q = int(fi * SR), int(fo * SR)
    if p: y[:p] *= np.linspace(0, 1, p)
    if q: y[-q:] *= np.linspace(1, 0, q)
    bus[i:j] += y * 10 ** (db / 20); rows.append((name + " (bed)", a, 0.))
C = [0, 1.73, 3.89, 6.11, 8.02, 11.48, 13.14, 15.49, 16.66, 19.43, 20.38, 22.04, 24.44, 26.38, 27.96, 29.02, 30.17, 31.8, 33.01, 33.98, 36.27, 39.01, 41.42, 42.53, 44.96, 46.99, 48.06, 49.56, 51.75, 53.03, 55.86, 57.22, 59.5, 60.96, LEN]; cut = lambda n: C[n - 1]
put(roma, "cheer", cut(1) + .30, -10, 1.4, fade=.6); put(wanj, "thunder", cut(2) + .82, -3, 1.9, free=True, fade=.9)
put(own, "death", cut(3) + .30, 0, 3.0, free=True, fade=1.2); put(meka, "hen", cut(4) + .55, 2, 1.2, free=True, fade=.4)
bed(wanj, "birds", cut(5), cut(8) + .6, -12, .4, .5); put(luan, "lowing", cut(6) + .45, -7, 1.3, fade=.5); put(roma, "chime", cut(7) + .25, -6, 2.2, fade=.8); put(luan, "whoosh", cut(8) + .10, -12, .5)
put(luan, "thud", cut(9) + 1.45, -8, .7); put(roma, "poof", cut(10) + .10, -8, .8); bed(luan, "run", cut(11), cut(12), -19, .1, .2); put(roma, "tumble", cut(11) + .35, -9, 1.2, fade=.5)
bed(luan, "drip", cut(12), cut(13), -3, .05, .2); put(wanj, "chime", cut(12) + 1.85, -10, 1.2, fade=.6); bed(luan, "lowing", cut(13), cut(15), -12, .1, .3)
bed(own, "bee", cut(15) - .15, cut(16) + .16, 1, .05, .03); put(roma, "chime", cut(16) + .18, -5, 1.4, fade=.6); put(luan, "lowing", cut(16) + .55, -10, .9, fade=.4)
bed(wanj, "birds", cut(17), cut(18), -14, .2, .3); bed(luan, "run", cut(17), cut(18), -19, .1, .2); put(luan, "whoosh", cut(18) + .15, -11, .5); put(wanj, "thunder", cut(20) + 1.42, -2, 2.2, free=True, fade=1.0)
bed(luan, "heartbeat", cut(21) + .9, cut(23), -7, .3, .3); put(own, "death", cut(22) + 1.40, 3, 3.2, free=True, fade=1.4)
bed(wanj, "birds", cut(23), cut(26), -13, .2, .3); bed(meka, "hen", cut(24), cut(25), -15, .1, .2); put(wanj, "poof", cut(24) + .88, -7, .8); put(luan, "whoosh", cut(26), -10, .6); bed(luan, "run", cut(26), cut(27), -13, .05, .1); put(meka, "hen", cut(26) + .55, -9, .8, fade=.3)
put(luan, "whoosh", cut(27) + .5, -14, .5); put(own, "death", cut(27) + 1.15, 1, 3.4, free=True, fade=1.5); bed(luan, "heartbeat", cut(28), cut(29), -9, .2, .2)
bed(luan, "rumble", cut(29), cut(30) + 1.0, -8, .1, .8); put(wanj, "earth_sink", cut(29) + .3, -5, 1.6, fade=.7)
bed(meka, "hen", cut(32), cut(33), -11, .1, .2); bed(wanj, "birds", cut(31), cut(33), -18, .3, .3); bed(own, "death", cut(33) + .1, cut(34) + .2, -9, .3, .5); bed(meka, "hen", cut(34) + .4, LEN, -19, .3, .4)
def music():
    """The track lasts 54 s before it fades and the film 64: a playful stretch in the middle is heard twice, joined where the two sound most alike."""
    x = load(A + "music.mp3"); a0, d = 33.0, 10.4; w = int(.5 * SR); e = lambda t: smooth(np.abs(x[int(t * SR):int(t * SR) + w]), 960)[::480]; b = max(np.arange(a0 - d - .6, a0 - d + .6, .01), key=lambda t: np.corrcoef(e(a0), e(t))[0, 1]); f = int(.12 * SR); i, j = int(a0 * SR), int(b * SR); k = np.linspace(0, 1, f); m_ = x[i:i + f] * np.cos(k * np.pi / 2) + x[j:j + f] * np.sin(k * np.pi / 2); y = np.r_[x[:i], m_, x[j + f:]][:N]; return np.pad(y, (0, N - len(y)))
mu = music(); mu *= 10 ** ((-17 - rms(mu)) / 20) if rms(mu) > -60 else 1; f = int(.25 * SR); mu[:f] *= np.linspace(0, 1, f); mu[-f:] *= np.linspace(1, 0, f); hush = np.interp(np.arange(N) / SR, [40.1, 40.5, 41.3, 41.6], [1, .25, .25, 1])
from scipy.ndimage import minimum_filter1d
def under(x, db):
    """Hold x at least db below the voice, moment by moment, while he is speaking."""
    n = int(.12 * SR); e = smooth(np.abs(x), n) + 1e-6; v = smooth(np.abs(vo), n); g_ = np.where(v > .012, np.minimum(1, v * 10 ** (db / 20) / e), 1.); return x * np.clip(smooth(minimum_filter1d(g_, int(.09 * SR)), int(.05 * SR)), 0, 1).astype(np.float32)
bus = under(bus, CEIL) + under(big, -3.5); md = 10 ** ((MUSIC_DB + 11) / 20) * (1 - .62 * np.clip(env / .04, 0, 1)) * hush; mu = under(mu * md, -12.) ; md = 1.; bg = mu + bus; out = (vo + bg).astype(np.float32); out.tofile("/tmp/m_mix.f32")
def lufs(args): return float(re.findall(r"\n\s+I:\s+(-?[0-9.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", *args, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
RAW = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/m_mix.f32"]; gain = -14 - lufs(RAW)
for _ in range(3):                                               # bring it to -14 LUFS; the limiter holds the thunder and Death's boom
    subprocess.run(["ffmpeg", "-v", "error", "-y", *RAW, "-af", "volume=%.2fdB,aresample=192000,alimiter=limit=.80:level=0:attack=2:release=60,aresample=48000" % gain, "-t", str(LEN), "-c:a", "pcm_s16le", A + "final_mix.wav"], check=True); gain += -14 - lufs(["-i", A + "final_mix.wav"])
g = ~talk; L = ["MIX REPORT (measured levels; nobody has judged the mix by ear)", "", "speaking %.1f s of %.1f s" % (talk.sum() / SR, N / SR), "voice while speaking: %.1f dB; music %.1f dB below it; effects %.1f dB below it" % (rms(vo[talk]), rms(vo[talk]) - rms((mu * md)[talk]), rms(vo[talk]) - rms(bus[talk])), "music in the pauses: %.1f dB; music while speaking: %.1f dB" % (rms((mu * md)[g]), rms((mu * md)[talk]))]
for q in W:                                                       # words the music and effects come close to, counting only the moments he is speaking
    a, b = int((q["s"] - .1) * SR), int(q["e"] * SR); k = np.arange(max(a, 0), min(b, N)); k = k[env[k] > .035]
    if len(k) > .06 * SR and rms(vo[k]) - rms(bg[k]) < 5: L.append("  word %-14s at %5.2f s: the voice is %.1f dB above everything else" % (q["raw"], q["s"], rms(vo[k]) - rms(bg[k])))
L.append("effects held down to stay under the voice: " + (", ".join("%s at %.1f s (%.1f dB)" % (n, t, c) for n, t, c in rows if c > .05) or "none"))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", A + "final_mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; L.append("final mix: %s LUFS, range %s LU, true peak %s dBFS, %.2f s" % (re.findall(r"\n\s+I:\s+(-?[0-9.]+) LUFS", r)[-1], re.findall(r"LRA:\s+([0-9.]+) LU", r)[-1], re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)[-1], len(load(A + "final_mix.wav")) / SR))
os.makedirs(A + "../docs", exist_ok=True); open(A + "../docs/mix_report.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
