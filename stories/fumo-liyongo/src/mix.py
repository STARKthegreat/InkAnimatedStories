"""Final mix: voice, music bed ducked under the voice, and sound effects at the times of the words and cuts.
An effect that lands on speech is limited so it stays under the narrator.
usage: python3 src/mix.py     writes audio/final_mix.wav and docs/mix_report.txt (measured levels; nobody judged this mix by ear while it was made)"""
import numpy as np, subprocess, os, re, json
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio") + os.sep; ST = A + "../../"; SR = 48000; LEN = 71.19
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
C = [0, 1.72, 3.44, 4.77, 7.14, 8.66, 11.06, 12.0, 13.5, 15.74, 17.2, 19.34, 21.38, 22.65, 24.1, 25.64, 27.52, 29.1, 31.34, 32.82, 34.24, 36.87, 39.1, 41.68, 44.06, 45.14, 46.96, 48.95, 50.31, 51.93, 53.1, 54.28, 55.73, 56.92, 59.37, 61.6, 64.12, 65.84, 68.37, LEN]; cut = lambda n: C[n - 1]
bed(emu, "wheat_wind", 0, cut(3), -8, .05, .4); put(luan, "whoosh", cut(2) + .12, -14, .5); put(wanj, "vulture", cut(2) + .60, -9, 1.1, fade=.4); bed(wanj, "crowd", cut(3), cut(5), -20, .1, .3); put(luan, "whoosh", cut(4) + 1.28, -9, .5); put(roma, "tumble", cut(4) + 1.60, -9, .9, fade=.4); bed(luan, "run", cut(4) + 1.3, cut(5), -12, .05, .1)
bed(roma, "ocean", cut(5), cut(6) + .5, -9, .3, .6); bed(wanj, "birds", cut(5), cut(7), -18, .3, .4); put(roma, "chime", cut(6) + .10, -13, 1.6, fade=.8); put(luan, "thud", cut(7) + .30, -6, .5); put(luan, "thud", cut(7) + .80, -7, .5); put(wanj, "chime", cut(8) + .5, -13, 1.3, fade=.7)
put(luan, "rumble", cut(9) + .4, -12, 1.6, fade=.8); put(own, "chain", cut(10) + .48, 0, 1.3, skip=4.8, free=True, fade=.4); bed(luan, "drip", cut(10), cut(11), -9, .1, .2); put(wanj, "chime", cut(11) + .3, -13, 1.6, fade=.8); put(wanj, "chime", cut(12) + 1.25, -9, 1.0, fade=.5)
put(luan, "thud", cut(13) + .25, -14, .4); put(luan, "thud", cut(13) + .78, -14, .4); put(luan, "crunch", cut(14) + .62, -11, .6); bed(luan, "drums", cut(15), cut(16) + .2, -5, .04, .3); bed(wanj, "crowd", cut(15), cut(16), -13, .1, .2)
bed(own, "chain", cut(16), cut(16) + .92, 11, .03, .05, upto=4.4); put(own, "chain", cut(16) + 1.0, 4, 1.4, skip=4.8, free=True, fade=.5); put(luan, "whoosh", cut(17) + .10, -8, .5); put(luan, "thud", cut(17) + .55, -6, .5); put(wanj, "crowd", cut(17) + .3, -14, 1.2, fade=.4)
put(luan, "rumble", cut(18) + .5, -13, 1.8, fade=.8); put(roma, "chime", cut(19) + .15, -13, 1.2, fade=.6); put(roma, "whoosh_low", cut(20) + .1, -10, 1.0, fade=.4); bed(luan, "heartbeat", cut(23) + .3, cut(24), -9, .3, .3)
put(luan, "thud", cut(24) + .10, -6, .3, free=False); put(luan, "thud", cut(24) + .34, -6, .3); put(roma, "whoosh_low", cut(25) + .2, -11, .8, fade=.4); [put(luan, "snap", cut(26) + u, -6, .5) for u in (.30, .72, 1.14)]
put(roma, "chime", cut(27) + 1.2, -9, 1.0, fade=.5); put(wanj, "chime", cut(28) + .35, -7, 1.2, fade=.6); put(roma, "bonk", cut(29) + .72, -15, .4); bed(luan, "heartbeat", cut(30), cut(32), -5, .1, .2); put(luan, "slice", cut(30) + .74, -5, .7, fade=.3); put(luan, "thud", cut(31) + .84, -3, .6, free=True)
put(luan, "rumble", cut(32) + .3, -5, 1.6, fade=.6); put(roma, "knock", cut(33) + .42, -8, .5); bed(own, "bow", cut(34) + .70, cut(35) + .15, 10, .1, .15, upto=3.4); bed(emu, "wheat_wind", cut(35), cut(36) + .3, -7, .4, .6)
put(wanj, "chime", cut(36) + .8, -13, 1.2, fade=.6); put(luan, "whoosh", cut(38) + .35, -13, .4); put(luan, "whoosh", cut(38) + .95, -13, .4); bed(emu, "wheat_wind", cut(39), LEN, -8, .4, .05); bed(roma, "ocean", cut(39), LEN, -17, .5, .3)
def music():
    """The track lasts 48 s with its fade and the film 71: a stretch in the middle is heard twice, joined where the two sound most alike."""
    x = load(A + "music.mp3"); a0, d = 39.5, 23.6; w = int(.5 * SR); e = lambda t: smooth(np.abs(x[int(t * SR):int(t * SR) + w]), 960)[::480]; b = max(np.arange(a0 - d - .6, a0 - d + .6, .01), key=lambda t: np.corrcoef(e(a0), e(t))[0, 1]); f = int(.12 * SR); i, j = int(a0 * SR), int(b * SR); k = np.linspace(0, 1, f); m_ = x[i:i + f] * np.cos(k * np.pi / 2) + x[j:j + f] * np.sin(k * np.pi / 2); y = np.r_[x[:i], m_, x[j + f:]][:N]; return np.pad(y, (0, N - len(y)))
mu = music(); mu *= 10 ** ((-17 - rms(mu)) / 20) if rms(mu) > -60 else 1; f = int(.25 * SR); mu[:f] *= np.linspace(0, 1, f); mu[-f:] *= np.linspace(1, 0, f); hush = np.interp(np.arange(N) / SR, [43.0, 43.4, 45.0, 45.5, 52.9, 53.2, 54.2, 54.6], [1, .3, .3, 1, 1, .15, .15, 1])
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
