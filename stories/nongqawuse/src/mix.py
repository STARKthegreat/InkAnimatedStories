"""Final mix: voice, music bed ducked under the voice, and sound effects at the times of the words and cuts.
An effect that lands on speech is limited so it stays under the narrator.
usage: python3 src/mix.py     writes audio/final_mix.wav and docs/mix_report.txt (measured levels; nobody judged this mix by ear while it was made)"""
import numpy as np, subprocess, os, re, json
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio") + os.sep; ST = A + "../../"; SR = 48000; LEN = 80.86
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
C = [0, 2.5, 4.95, 6.1, 9.2, 11.18, 13.0, 16.42, 18.35, 20.7, 24.2, 26.2, 29.0, 31.0, 32.32, 33.6, 35.25, 38.2, 41.3, 44.66, 46.6, 47.8, 49.7, 51.55, 54.6, 57.15, 60.28, 62.9, 64.5, 67.28, 69.05, 72.05, 74.15, 75.92, 78.16, LEN]; cut = lambda n: C[n - 1]
fumo = ST + "fumo-liyongo/audio/sfx/%s.mp3"; troy = roma; kn = ST + "mwindo/audio/sfx/%s.mp3"
wind = lambda n, m, db=-10, fi=.3, fo=.4: bed(emu, "wheat_wind", cut(n), cut(m) + .1, db, fi, fo)
# the herd, the crowd, and gone
bed(emu, "stampede", 0, cut(2) + .2, -6, .05, .5); bed(luan, "lowing", 0, cut(3) + .2, -5, .05, .3); [put(luan, "whoosh", t, d, .45, fade=.25) for t, d in ((.42, -9), (.74, -8), (1.02, -8), (1.36, -9))]; put(luan, "thud", 1.95, -5, .7, fade=.4); bed(wanj, "crowd", cut(2), cut(3) + .1, -7, .5, .2); put(troy, "whoosh_low", cut(3) + .30, -4, 1.1, fade=.5); put(wanj, "chime", cut(3) + .35, -11, 1., fade=.6)
wind(4, 5, -7); put(luan, "lowing", cut(4) + .2, -8, 1.6, fade=.6, peak=False); put(luan, "thud", cut(4) + 1.45, -7, .7, fade=.4); put(luan, "heartbeat", cut(4) + 1.6, -10, 1.4, fade=.4)
# the land and the fighting, the ship
bed(troy, "ocean", cut(5), cut(6) + .3, -5, .2, .5); wind(5, 6, -8); bed(wanj, "birds", cut(6), cut(7), -12, .2, .3); bed(wanj, "crowd", cut(6), cut(7), -15, .2, .3); put(luan, "drums", cut(7), -6, 3.4, fade=.6, peak=False); [put(meka, "stamp", cut(7) + t, -10, .6, fade=.3) for t in (.15, 1.0, 1.9)]; put(luan, "lowing", cut(8) + .1, -7, 1.8, fade=.5, peak=False); bed(troy, "ocean", cut(9), cut(10) + .1, -4, .2, .3); put(troy, "groan", cut(9) + .5, -10, 1.6, fade=.5)
bed(luan, "lowing", cut(10), cut(11) + .1, -8, .2, .2); bed(emu, "stampede", cut(10), cut(11), -14, .3, .3); put(troy, "whoosh_low", cut(11) + .25, -5, 1.0, fade=.5); wind(11, 12, -6, .2)
# the strangers
bed(wanj, "birds", cut(12), cut(13), -11, .2, .3); wind(12, 13, -12); bed(luan, "river", cut(13), cut(16), -8, .3, .4); put(luan, "heartbeat", cut(13) + .2, -8, 1.8, fade=.4); put(troy, "whoosh_low", cut(14), -8, 1.0, fade=.5); put(luan, "thud", cut(15) + .45, -7, .6, fade=.4)
put(troy, "whoosh_low", cut(16) + .2, -5, 1.2, fade=.6); [put(wanj, "chime", cut(16) + t, -11, 1.0, fade=.6) for t in (.35, 1.0)]; bed(luan, "lowing", cut(17), cut(18), -9, .3, .5); bed(wanj, "crowd", cut(17), cut(18), -13, .3, .5); put(wanj, "chime", cut(17) + .8, -12, 1., fade=.6)
# the choice
wind(18, 20, -7, .5, .3); put(luan, "heartbeat", cut(19) + .3, -8, 2.6, fade=.5); put(luan, "thud", cut(20), -4, .8, fade=.5); put(luan, "heartbeat", cut(20) + .6, -8, 1.3, fade=.3); put(luan, "heartbeat", cut(21) + .1, -6, 1.1, fade=.2); put(luan, "heartbeat", cut(22) + .1, -6, 1.6, fade=.3)
bed(luan, "run", cut(23), cut(24) + .2, -14, .2, .4); bed(wanj, "crowd", cut(23), cut(24) + .2, -9, .2, .5); bed(troy, "ocean", cut(24), cut(26), -8, .5, .5); put(luan, "heartbeat", cut(24) + .5, -8, 2.4, fade=.6); put(troy, "whoosh_low", cut(25) + 1.0, -9, 1.3, fade=.6); bed(wanj, "birds", cut(25) + .3, cut(26), -13, .6, .4)
# afterwards
wind(26, 27, -3, .4, .4); put(meka, "door", cut(27), -13, .7, fade=.4); put(luan, "thud", cut(27) + .75, -7, .5, fade=.3); wind(28, 29, -6, .2, .3); [put(meka, "stamp", cut(28) + t, -16, .4, fade=.2) for t in (.1, .55, 1.0, 1.4)]; [put(kn, "knocks", cut(29) + t, -8, .8, fade=.3) for t in (.15, 1.0, 1.85)]; put(luan, "whoosh", cut(29), -14, .5)
wind(30, 32, -8, .4, .4); bed(wanj, "crowd", cut(31), cut(32), -10, .5, .4); put(troy, "whoosh_low", cut(31) + .6, -8, 1.4, fade=.6); put(luan, "lowing", cut(32) + .1, -9, 1.8, fade=.6, peak=False); put(luan, "heartbeat", cut(33) + .2, -7, 1.5, fade=.4); bed(troy, "ocean", cut(34), cut(35) + .3, -8, .4, .5); wind(34, 35, -8); put(kn, "knocks", cut(35) + .1, -8, .8, fade=.3); put(kn, "knocks", cut(35) + 1.15, -9, .8, fade=.3); bed(luan, "lowing", cut(35) + 1.1, LEN, -9, .5, .2); bed(emu, "stampede", cut(35) + 1.6, LEN, -13, .6, .05)
def music():
    """The track lasts 40 s with its fade and the film 80.9: it is heard twice and a bit, joined where the two sides sound most alike."""
    x = load(A + "music.mp3"); w = int(.5 * SR); e = lambda t: smooth(np.abs(x[int(t * SR):int(t * SR) + w]), 960)[::480]; f = int(.15 * SR); y = x[:0]; st = 3.0; want = LEN
    for out, lo, hi in ((34.5, 2.5, 5.5), (34.5, None, None), (None, None, None)):
        i = int(st * SR)
        if out is None: seg = x[i:]
        else: seg = x[i:int(out * SR) + f]
        if len(y): k = np.linspace(0, 1, f); y = np.r_[y[:-f], y[-f:] * np.cos(k * np.pi / 2) + seg[:f] * np.sin(k * np.pi / 2), seg[f:]]
        else: y = seg.copy()
        if out is None: break
        if lo is None: c = len(x) / SR - (want - len(y) / SR) - f / SR; lo, hi = c - .5, c + .5
        st = float(max(np.arange(lo, hi, .01), key=lambda t: np.corrcoef(e(out), e(t))[0, 1]))
    y = y[:N]; return np.pad(y, (0, N - len(y)))
mu = music(); mu *= 10 ** ((-17 - rms(mu)) / 20) if rms(mu) > -60 else 1; f = int(.25 * SR); mu[:f] *= np.linspace(0, 1, f); mu[-f:] *= np.linspace(1, 0, f); hush = np.interp(np.arange(N) / SR, [24.0, 24.5, 26.0, 26.6, 44.4, 44.8, 48.6, 49.6, 57.0, 57.5, 59.8, 60.6, 77.4, 77.8, 78.3, 78.8], [1, .35, .35, 1, 1, .45, .45, 1, 1, .3, .3, 1, 1, .5, .5, 1])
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
