"""Final mix: voice, music bed ducked under the voice, and sound effects at the times of the words and cuts.
An effect that lands on speech is limited so it stays under the narrator.
usage: python3 src/mix.py     writes audio/final_mix.wav and docs/mix_report.txt (measured levels; nobody judged this mix by ear while it was made)"""
import numpy as np, subprocess, os, re, json
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio") + os.sep; ST = A + "../../"; SR = 48000; LEN = 74.68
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
C = [0, 2.87, 4.72, 7.18, 8.94, 10.42, 12.48, 13.93, 16.55, 18.42, 20.5, 23.15, 25.55, 28.0, 29.98, 32.12, 33.28, 35.0, 36.75, 38.2, 39.28, 40.84, 42.6, 45.45, 46.93, 49.0, 50.55, 51.75, 53.5, 55.2, 57.0, 58.2, 60.3, 61.55, 62.95, 64.45, 66.72, 68.27, 70.6, 72.75, LEN]; cut = lambda n: C[n - 1]
fumo = ST + "fumo-liyongo/audio/sfx/%s.mp3"; troy = roma; kn = ST + "mwindo/audio/sfx/%s.mp3"
def find(name): return next(d for d in (luan, wanj, roma, meka, emu, koit, fumo, kn) if os.path.exists(d % name))
def thunder(t, db, mx=2.4, free=False, **k):
    """free: a strike close by, its crack at t, then the whole roll dying away. Otherwise thunder far off, a swell from t. Both are left whole: a thunderclap cut short sounds like a scratch."""
    x = load(own % (("strike", "strike_2")[len([q for q in rows if q[0].startswith("strike")]) % 2] if free else "thunder_roll")); name = "strike" if free else "roll"; x = x / (np.abs(x).max() + 1e-9) * .5; k0 = int(np.argmax(np.abs(x) > .16)); x = x[max(0, k0 - int((.012 if free else .35) * SR)):]; a = int((t - (.012 if free else .35)) * SR)
    if a < 0: x, a = x[-a:], 0
    y = x[:N - a].copy(); n0 = int(.008 * SR); y[:n0] *= np.linspace(0, 1, n0); y *= np.exp(-np.maximum(0, np.arange(len(y)) / SR - mx) * 1.1) * 10 ** (db / 20); (big if free else bus)[a:a + len(y)] += y; rows.append((name, t, 0.))
bed(own, "rain_thunder", 0, cut(4) + .1, 0, .02, .8, skip=18.4); thunder(.36, -9, 2.0); thunder(cut(1) + .62, -7, 1.6, free=True); put(luan, "whoosh", cut(4) + .10, -14, .5); put(luan, "thud", cut(4) + .62, -5, .6, fade=.4); [put(luan, "whoosh", cut(n) - .08, -15, .5, fade=.35) for n in (6, 9, 12, 14, 21, 33, 34)]; thunder(cut(1) + 1.86, -6, 1.6, free=True); thunder(cut(2) + .07, 1, 3.4, free=True); bed(luan, "fire", cut(2) + .2, cut(4) + .1, -5, .3, .4); put(luan, "heartbeat", cut(3) + .4, -9, 1.6, fade=.4); put(wanj, "chime", cut(4) + .95, -14, .9, fade=.5)
bed(wanj, "birds", cut(5), cut(6) + .1, -12, .3, .3); put(luan, "drums", cut(6), -8, 2.1, fade=.5, peak=False); put(find("cheer"), "cheer", cut(6) + .1, -10, 1.9, fade=.5, peak=False); bed(find("stampede"), "stampede", cut(6), cut(7) + .1, -11, .1, .3); bed(wanj, "crowd", cut(7), cut(9), -14, .2, .4)
put(luan, "whoosh", cut(8) + .85, -5, .6); bed(luan, "fire", cut(8) + .80, cut(8) + 2.4, -1, .08, .5); put(wanj, "chime", cut(9) + .98, -12, .9, fade=.5); bed(own, "rain_thunder", cut(10) + .5, cut(11) + .1, -12, .3, .3, skip=12.); thunder(cut(10) + 1.02, -13, .9, fade=.4); [put(luan, "whoosh", cut(11) + u, -17, .25, fade=.1) for u in (.40, .58, .76, .94)]
bed(wanj, "crowd", cut(12), cut(13), -15, .2, .3); put(luan, "heartbeat", cut(13) + .8, -11, 1.5, fade=.4); bed(emu, "wheat_wind", cut(14), cut(19) + .1, -8, .4, .15); thunder(cut(15) + .3, -17, 1.8); thunder(cut(16) + .62, -11, 1.4); bed(own, "rain_thunder", cut(16), cut(21), -6, .6, 1.4, skip=5.)
S = cut(19) + .45; thunder(S, 2, 3.4, free=True); put(luan, "thud", S, 0, .9, free=True, fade=.5); put(luan, "crunch", S + .05, -4, .8, free=True, fade=.4); bed(luan, "fire", S + .15, cut(24) + .5, -1, .5, .9); put(find("cheer"), "cheer", cut(20), -14, .7, fade=.3, peak=False); bed(emu, "wheat_wind", cut(21), cut(24), -10, .2, .6); put(luan, "heartbeat", cut(23) + .3, -7, 2.4, fade=.6)
put(luan, "thud", cut(24) + .55, -10, .5); bed(emu, "wheat_wind", cut(24), cut(30), -7, .8, .6); bed(luan, "fire", cut(30), cut(32), -12, .4, .4); thunder(cut(30) + .80, -11, 1.6); thunder(cut(31) + .48, -9, 1.0); thunder(cut(32) + .82, 0, 2.6, free=True); bed(own, "rain_thunder", cut(32), cut(33) + .2, 0, .4, .4, skip=26.5)
bed(luan, "drums", cut(33), cut(36), -5, .03, .5); bed(wanj, "crowd", cut(33), cut(36), -12, .2, .4); thunder(cut(35) + .95, -10, 1.0); bed(own, "rain_thunder", cut(36) + .3, cut(39) + .4, -2, .9, .9, skip=36.); put(luan, "heartbeat", cut(36) + .5, -11, 1.8, fade=.5); thunder(cut(37) + .98, -9, 1.0); [thunder(cut(38) + u, d_, 1.4, free=True) for u, d_ in ((.42, -8), (1.02, -8), (1.62, -3))]
bed(wanj, "birds", cut(39), LEN, -13, .4, .3); put(wanj, "chime", cut(40) + 1.0, -13, .9, fade=.5)
def music():
    """The track lasts 48 s with its fade and the film 74.7: a stretch in the middle is heard twice, joined where the two sound most alike."""
    x = load(A + "music.mp3"); a0, d = 41.0, 27.0; w = int(.5 * SR); e = lambda t: smooth(np.abs(x[int(t * SR):int(t * SR) + w]), 960)[::480]; b = max(np.arange(a0 - d - .6, a0 - d + .6, .01), key=lambda t: np.corrcoef(e(a0), e(t))[0, 1]); f = int(.12 * SR); i, j = int(a0 * SR), int(b * SR); k = np.linspace(0, 1, f); m_ = x[i:i + f] * np.cos(k * np.pi / 2) + x[j:j + f] * np.sin(k * np.pi / 2); y = np.r_[x[:i], m_, x[j + f:]][:N]; return np.pad(y, (0, N - len(y)))
mu = music(); mu *= 10 ** ((-17 - rms(mu)) / 20) if rms(mu) > -60 else 1; f = int(.25 * SR); mu[:f] *= np.linspace(0, 1, f); mu[-f:] *= np.linspace(1, 0, f); hush = np.interp(np.arange(N) / SR, [35.6, 35.9, 38.2, 38.8, 42.4, 43.0, 45.3, 46.0], [1, .12, .12, 1, 1, .5, .5, 1])
def under(x, db):
    """Hold x about db below the voice while he is speaking. Slow on purpose: a level that follows every syllable chops thunder and rain into scratches."""
    n = int(.45 * SR); e = smooth(np.abs(x), n) + 1e-6; v = smooth(np.abs(vo), n); w = np.clip((v - .004) / .012, 0, 1); g_ = 1 - w * (1 - np.minimum(1, v * 10 ** (db / 20) / e)); return x * np.clip(smooth(g_, int(.35 * SR)), 0, 1).astype(np.float32)
b1, b2 = under(bus, CEIL), under(big, -2.5); np.stack([vo, b1, b2]).astype(np.float32).tofile("/tmp/m_stems.f32"); bus = b1 + b2; md = 10 ** ((MUSIC_DB + 11) / 20) * (1 - .62 * np.clip(env / .04, 0, 1)) * hush; mu = under(mu * md, -12.) ; md = 1.; bg = mu + bus; (vo + bg).astype(np.float32).tofile("/tmp/m_mix.f32")
def lufs(args): return float(re.findall(r"\n\s+I:\s+(-?[0-9.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", *args, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
from scipy.ndimage import maximum_filter1d, minimum_filter1d
from scipy.signal import resample_poly
RAW = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/m_mix.f32"]; gain = -14.6 - lufs(RAW); LIM = .79
def limit(x):
    """Turn loud moments down smoothly, starting before they arrive. A fast limiter grates on thunder: it bends each slow wave."""
    pk = np.abs(resample_poly(x, 4, 1)).reshape(-1, 4).max(1); w = int(.18 * SR); g_ = np.minimum(1, LIM / np.maximum(maximum_filter1d(pk, int(.004 * SR)), 1e-6)); g_ = minimum_filter1d(g_, w); k = np.hanning(w); k /= k.sum()
    from scipy.signal import fftconvolve
    return x * np.minimum(1, fftconvolve(np.pad(g_, w, mode="edge"), k, "same")[w:-w]), g_
for _ in range(4):                                               # bring it to about -14.6 LUFS. The voice has its own fast limiter; the whole mix only the smooth one
    G_ = 10 ** (gain / 20); (vo * G_).astype(np.float32).tofile("/tmp/m_vo.f32"); v_ = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/m_vo.f32", "-af", "aresample=192000,alimiter=limit=.74:level=0:attack=3:release=70,aresample=48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); v_ = np.pad(v_, (0, max(0, N - len(v_))))[:N]
    y, g_ = limit(v_ + bg * G_); y.astype(np.float32).tofile("/tmp/m_lim.f32"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/m_lim.f32", "-t", str(LEN), "-c:a", "pcm_s16le", A + "final_mix.wav"], check=True); gain += -14.6 - lufs(["-i", A + "final_mix.wav"])
g = ~talk; L = ["MIX REPORT (measured levels; nobody has judged the mix by ear)", "", "speaking %.1f s of %.1f s" % (talk.sum() / SR, N / SR), "voice while speaking: %.1f dB; music %.1f dB below it; effects %.1f dB below it" % (rms(vo[talk]), rms(vo[talk]) - rms((mu * md)[talk]), rms(vo[talk]) - rms(bus[talk])), "music in the pauses: %.1f dB; music while speaking: %.1f dB" % (rms((mu * md)[g]), rms((mu * md)[talk]))]
for q in W:                                                       # words the music and effects come close to, counting only the moments he is speaking
    a, b = int((q["s"] - .1) * SR), int(q["e"] * SR); k = np.arange(max(a, 0), min(b, N)); k = k[env[k] > .035]
    if len(k) > .06 * SR and rms(vo[k]) - rms(bg[k]) < 5: L.append("  word %-14s at %5.2f s: the voice is %.1f dB above everything else" % (q["raw"], q["s"], rms(vo[k]) - rms(bg[k])))
L.append("effects held down to stay under the voice: " + (", ".join("%s at %.1f s (%.1f dB)" % (n, t, c) for n, t, c in rows if c > .05) or "none"))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", A + "final_mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; L.append("smooth limiter: at most %.1f dB, over 1 dB for %.0f%% of the film" % (-20 * np.log10(g_.min()), 100 * (g_ < .89).mean())); L.append("final mix: %s LUFS, range %s LU, true peak %s dBFS, %.2f s" % (re.findall(r"\n\s+I:\s+(-?[0-9.]+) LUFS", r)[-1], re.findall(r"LRA:\s+([0-9.]+) LU", r)[-1], re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)[-1], len(load(A + "final_mix.wav")) / SR))
os.makedirs(A + "../docs", exist_ok=True); open(A + "../docs/mix_report.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
