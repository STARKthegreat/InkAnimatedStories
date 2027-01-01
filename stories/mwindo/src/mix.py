"""Final mix: voice, music bed ducked under the voice, and sound effects at the times of the words and cuts.
An effect that lands on speech is limited so it stays under the narrator.
usage: python3 src/mix.py     writes audio/final_mix.wav and docs/mix_report.txt (measured levels; nobody judged this mix by ear while it was made)"""
import numpy as np, subprocess, os, re, json
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio") + os.sep; ST = A + "../../"; SR = 48000; LEN = 66.74
MUSIC_DB, CEIL = -15.0, -9.0
def load(fn): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", fn, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def rms(x): return 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12)
def smooth(x, n): c = np.cumsum(np.pad(x.astype(np.float64), (n, 0))); y = (c[n:] - c[:-n]) / n; return np.roll(y, -n // 2)
W = json.load(open(A + "words.json")); key = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
def at(w, k=0): return [q["s"] for q in W if key(q["raw"]) == key(w)][k]
N = int(round(LEN * SR)); vo = load(A + "vo.wav")[:N]; vo = np.pad(vo, (0, N - len(vo))); env = smooth(np.abs(vo), 4800); talk = smooth(np.abs(vo), 2400) > .02
wanj, luan, roma, meka, emu, koit = (ST + s + "/audio/sfx/%s.mp3" for s in ("wanjiru-and-the-rain", "luanda-magere", "how-one-priest-cancelled-the-roman-empire", "mekatilili-wa-menza", "emu-war-1932", "koitalel-arap-samoei")); own = A + "sfx/%s.mp3"
bus, big = np.zeros(N, np.float32), np.zeros(N, np.float32); rows = []
def put(src, name, t, db, mx, skip=0., fade=.35, free=False, peak=True):
    """One effect with its loudest moment (or its start) at t. free: may stand level with the voice."""
    x = load(src % name)[int(skip * SR):]; x = x / (np.abs(x).max() + 1e-9) * .5; k = int(np.argmax(smooth(np.abs(x[:int(1.2 * SR)]), 480))) if peak else 0; st = int(t * SR) - k; a = max(st, 0); y = x[a - st:][:min(N - a, int(mx * SR))].copy()
    if len(y) < 10: return
    f = min(len(y), int(fade * SR)); y[-f:] *= np.linspace(1, 0, f); y *= 10 ** (db / 20); sp = talk[a:a + len(y)]; cut = 0.
    if sp.sum() > .05 * SR and not free: cut = max(0., rms(y[sp]) - rms(vo[a:a + len(y)][sp]) - CEIL); y *= 10 ** (-cut / 20)
    (big if free else bus)[a:a + len(y)] += y; rows.append((name, t, cut))
def bed(src, name, a, b, db, fi=.5, fo=.8, skip=0., upto=None):
    x = load(src % name); x = x[int(skip * SR):int(upto * SR) if upto else None]; x = x / (np.abs(x).max() + 1e-9) * .5; i, j = int(max(a, 0) * SR), min(int(b * SR), N); y = np.resize(x, j - i).astype(np.float32).copy(); p, q = int(fi * SR), int(fo * SR)
    if p: y[:p] *= np.linspace(0, 1, p)
    if q: y[-q:] *= np.linspace(1, 0, q)
    bus[i:j] += y * 10 ** (db / 20); rows.append((name + " (bed)", a, 0.))
C = [0, 2.2, 3.6, 5.45, 7.2, 9.0, 10.8, 12.62, 14.22, 16.2, 18.4, 20.48, 21.98, 22.98, 24.52, 26.74, 28.95, 30.68, 33.2, 35.26, 38.1, 40.02, 41.66, 42.62, 44.2, 45.55, 46.82, 48.2, 49.28, 50.62, 52.38, 53.94, 56.7, 57.8, 59.6, 61.84, 63.6, LEN]; cut = lambda n: C[n - 1]
bed(wanj, "birds", 0, cut(4), -16, .1, .4); put(roma, "chime", cut(1) + 1.0, -13, 1.3, fade=.6); bed(wanj, "crowd", .1, cut(3), -17, .1, .4); [put(luan, "thud", cut(2) + u, -17, .3) for u in (.12, .55, .98)]; put(wanj, "crowd", cut(3) + .9, -14, .9, fade=.4)
bed(emu, "wheat_wind", cut(4), cut(6), -9, .1, .5); put(luan, "thud", cut(4) + .15, -9, .6); [put(luan, "thud", cut(5) + u, d, .6, free=u > 1.2) for u, d in ((.86, -7), (1.24, -6), (1.50, -2))]; put(luan, "crunch", cut(5) + 1.5, -8, .8, fade=.4)
bed(wanj, "birds", cut(6), cut(10), -13, .3, .5); bed(luan, "drums", cut(7), cut(8) + .1, -12, .1, .4); put(wanj, "crowd", cut(9) + .2, -17, 1.6, fade=.6); put(luan, "snap", cut(10) + .42, -3, .7); put(luan, "thud", cut(10) + .42, -4, .6); put(luan, "rumble", cut(10) + .6, -11, 1.5, fade=.7); put(wanj, "chime", cut(11) + .9, -9, 1.3, fade=.6)
[put(luan, "whoosh", cut(12) + u, -9, .4) for u in (.12, .55, .98)]; [put(luan, "snap", cut(12) + u, -8, .4) for u in (.34, .78, 1.22)]; put(luan, "thud", cut(13) + .12, -9, .4)
[put(luan, "crunch", cut(14) + u, -10, .5) for u in (.25, .85)]; put(luan, "thud", cut(14) + 1.2, -8, .4); bed(wanj, "birds", cut(15), cut(16), -10, .1, .3); put(roma, "chime", cut(15) + 1.45, -10, 1.0, fade=.5)
put(luan, "thud", cut(16) + 1.15, -3, .6); put(luan, "heartbeat", cut(16) + 1.5, -12, .7); put(luan, "whoosh", cut(17) + .30, -10, .5); put(own, "splash", cut(17) + .92, 3, 3.6, free=True, fade=1.2); bed(luan, "river", cut(17), cut(18) + .3, -12, .3, .4)
bed(luan, "bubbling", cut(18), cut(19), -13, .2, .3); bed(luan, "river", cut(19), cut(24) + .4, -11, .4, .5); put(luan, "heartbeat", cut(18) + .3, -12, 1.8, fade=.5)
put(own, "knocks", cut(20) + .10, -4, .24, fade=.1); put(own, "knocks", cut(20) + .36, -4, .5, skip=2.4, fade=.3); put(own, "knocks", cut(20) + 2.26, 4, 1.2, skip=5.35, free=True, fade=.4)
put(wanj, "chime", cut(21) + .25, -10, 1.4, fade=.7); put(own, "splash", cut(21) + .55, -9, .5, fade=.3); put(roma, "whoosh_low", cut(22) + .15, -7, 1.3, fade=.5); bed(roma, "ocean", cut(22), cut(23) + .3, -8, .1, .4); put(luan, "slice", cut(24) + .52, -3, .8, fade=.3); put(roma, "chime", cut(24) + .95, -8, 1.2, fade=.6)
bed(emu, "wheat_wind", cut(25), cut(28), -8, .1, .4); put(luan, "rumble", cut(25) + .3, -9, 1.3, fade=.5); put(wanj, "thunder", cut(26) + .30, 3, 2.6, free=True, fade=1.0); bed(luan, "run", cut(27), cut(28), -8, .05, .1); put(roma, "tumble", cut(28) + .45, -9, .8, fade=.4)
bed(roma, "whoosh_low", cut(29), cut(31), -13, .3, .4); put(roma, "groan", cut(29) + .5, -16, 1.4, fade=.6); put(wanj, "chime", cut(30) + .9, -11, 1.3, fade=.6); bed(wanj, "birds", cut(31) + .4, cut(33), -15, .5, .4); put(wanj, "crowd", cut(32) + .35, -16, 1.6, fade=.7)
put(wanj, "chime", cut(33) + .45, -10, 1.0, fade=.5); bed(luan, "drums", cut(34), cut(35) + .1, -9, .05, .5); bed(wanj, "crowd", cut(34), cut(35), -13, .1, .4); bed(emu, "wheat_wind", cut(36), LEN, -10, .4, .05); put(luan, "heartbeat", cut(35) + 1.2, -11, 1.0, fade=.4); put(wanj, "chime", cut(37) + .3, -12, 1.3, fade=.7)
def music():
    """The track lasts 48 s with its fade and the film 67: a stretch in the middle is heard twice, joined where the two sound most alike."""
    x = load(A + "music.mp3"); a0, d = 37.5, 19.1; w = int(.5 * SR); e = lambda t: smooth(np.abs(x[int(t * SR):int(t * SR) + w]), 960)[::480]; b = max(np.arange(a0 - d - .6, a0 - d + .6, .01), key=lambda t: np.corrcoef(e(a0), e(t))[0, 1]); f = int(.12 * SR); i, j = int(a0 * SR), int(b * SR); k = np.linspace(0, 1, f); m_ = x[i:i + f] * np.cos(k * np.pi / 2) + x[j:j + f] * np.sin(k * np.pi / 2); y = np.r_[x[:i], m_, x[j + f:]][:N]; return np.pad(y, (0, N - len(y)))
mu = music(); mu *= 10 ** ((-17 - rms(mu)) / 20) if rms(mu) > -60 else 1; f = int(.25 * SR); mu[:f] *= np.linspace(0, 1, f); mu[-f:] *= np.linspace(1, 0, f); hush = np.interp(np.arange(N) / SR, [7.6, 8.0, 9.0, 9.4, 37.3, 37.5, 38.0, 38.2, 59.7, 60.1, 61.6, 62.0], [1, .35, .35, 1, 1, .2, .2, 1, 1, .4, .4, 1])
from scipy.ndimage import minimum_filter1d
def under(x, db):
    """Hold x at least db below the voice, moment by moment, while he is speaking."""
    n = int(.12 * SR); e = smooth(np.abs(x), n) + 1e-6; v = smooth(np.abs(vo), n); g_ = np.where(v > .012, np.minimum(1, v * 10 ** (db / 20) / e), 1.); return x * np.clip(smooth(minimum_filter1d(g_, int(.09 * SR)), int(.05 * SR)), 0, 1).astype(np.float32)
bus = under(bus, CEIL) + under(big, -3.5); md = 10 ** ((MUSIC_DB + 11) / 20) * (1 - .62 * np.clip(env / .04, 0, 1)) * hush; mu = under(mu * md, -12.) ; md = 1.; bg = mu + bus; out = (vo + bg).astype(np.float32); out.tofile("/tmp/m_mix.f32")
def lufs(args): return float(re.findall(r"\n\s+I:\s+(-?[0-9.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", *args, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
RAW = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/m_mix.f32"]; gain = -14 - lufs(RAW)
for _ in range(3):                                               # bring it to -14 LUFS; the limiter holds the loudest effects
    subprocess.run(["ffmpeg", "-v", "error", "-y", *RAW, "-af", "volume=%.2fdB,aresample=192000,alimiter=limit=.80:level=0:attack=2:release=60,aresample=48000" % gain, "-t", str(LEN), "-c:a", "pcm_s16le", A + "final_mix.wav"], check=True); gain += -14 - lufs(["-i", A + "final_mix.wav"])
g = ~talk; L = ["MIX REPORT (measured levels; nobody has judged the mix by ear)", "", "speaking %.1f s of %.1f s" % (talk.sum() / SR, N / SR), "voice while speaking: %.1f dB; music %.1f dB below it; effects %.1f dB below it" % (rms(vo[talk]), rms(vo[talk]) - rms((mu * md)[talk]), rms(vo[talk]) - rms(bus[talk])), "music in the pauses: %.1f dB; music while speaking: %.1f dB" % (rms((mu * md)[g]), rms((mu * md)[talk]))]
for q in W:                                                       # words the music and effects come close to, counting only the moments he is speaking
    a, b = int((q["s"] - .1) * SR), int(q["e"] * SR); k = np.arange(max(a, 0), min(b, N)); k = k[env[k] > .035]
    if len(k) > .06 * SR and rms(vo[k]) - rms(bg[k]) < 5: L.append("  word %-14s at %5.2f s: the voice is %.1f dB above everything else" % (q["raw"], q["s"], rms(vo[k]) - rms(bg[k])))
L.append("effects held down to stay under the voice: " + (", ".join("%s at %.1f s (%.1f dB)" % (n, t, c) for n, t, c in rows if c > .05) or "none"))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", A + "final_mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; L.append("final mix: %s LUFS, range %s LU, true peak %s dBFS, %.2f s" % (re.findall(r"\n\s+I:\s+(-?[0-9.]+) LUFS", r)[-1], re.findall(r"LRA:\s+([0-9.]+) LU", r)[-1], re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)[-1], len(load(A + "final_mix.wav")) / SR))
os.makedirs(A + "../docs", exist_ok=True); open(A + "../docs/mix_report.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
