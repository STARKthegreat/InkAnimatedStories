"""Final mix: voice, music bed ducked under the voice, and sound effects at the times of the words and cuts.
An effect that lands on speech is limited so it stays under the narrator.
usage: python3 src/mix.py     writes audio/final_mix.wav and docs/mix_report.txt (measured levels; nobody judged this mix by ear while it was made)"""
import numpy as np, subprocess, os, re, json
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio") + os.sep; ST = A + "../../"; SR = 48000; LEN = 67.35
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
C = [0, 3.42, 5.5, 7.45, 9.4, 11.3, 13.45, 14.8, 15.8, 18.55, 20.85, 23.15, 24.25, 26.05, 27.45, 28.48, 30.95, 32.78, 34.18, 35.65, 36.55, 38.0, 40.18, 41.78, 43.1, 44.1, 46.45, 48.38, 49.78, 51.3, 52.38, 54.1, 55.95, 57.48, 59.02, 60.86, 62.32, 63.48, 65.08, LEN]; cut = lambda n: C[n - 1]
fumo = ST + "fumo-liyongo/audio/sfx/%s.mp3"; troy = roma; kn = ST + "mwindo/audio/sfx/%s.mp3"
def find(name): return next(d for d in (luan, wanj, roma, meka, emu, koit, fumo, kn) if os.path.exists(d % name))
hoof = find("hooves"); stam = find("stampede"); cheer = find("cheer"); drip = find("drip"); knock = find("knock")
bed(stam, "stampede", 0, cut(2) + .1, -7, .02, .5); bed(hoof, "hooves", 0, cut(2), -9, .02, .4); put(luan, "clang", cut(1) + .10, -14, .9, fade=.6)
put(wanj, "chime", cut(2) + 1.35, -15, 1.0, fade=.6); bed(emu, "wheat_wind", cut(3), cut(4), -12, .2, .3); bed(emu, "wheat_wind", cut(4), cut(5) + .2, -11, .2, .3); bed(wanj, "birds", cut(5), cut(7) + .2, -13, .3, .5); bed(wanj, "crowd", cut(6), cut(7), -13, .2, .3); bed(hoof, "hooves", cut(6), cut(7), -17, .2, .3)
put(luan, "thud", cut(7) + .31, -4, .5); put(luan, "whoosh", cut(7) + .18, -10, .4); put(luan, "heartbeat", cut(8) + .05, -10, 1.0, fade=.3); put(wanj, "chime", cut(8) + .44, -12, .8, fade=.5); [put(luan, "whoosh", cut(9) + u, -15, .35) for u in (.45, 1.05)]
bed(emu, "wheat_wind", cut(10), cut(11) + .1, -10, .3, .3); put(luan, "thud", cut(10) + .1, -10, .5); put(cheer, "cheer", cut(11) + .25, -8, 2.0, fade=.7, peak=False); bed(wanj, "crowd", cut(11), cut(12), -9, .1, .3)
bed(hoof, "hooves", cut(12), cut(13), -14, .1, .2); put(luan, "drums", cut(13), -9, 1.9, fade=.6, peak=False); bed(wanj, "crowd", cut(14), cut(16), -15, .2, .3); put(wanj, "chime", cut(15) + .52, -11, .9, fade=.5)
[put(luan, "thud", cut(16) + .26 + .095 * i, -13 + .25 * i, .35, fade=.2) for i in range(0, 15, 2)]; bed(emu, "wheat_wind", cut(17), cut(18), -12, .2, .2)
put(find("door"), "door", cut(18) - .05, -10, .9, fade=.4) ; bed(stam, "stampede", cut(18), cut(20) + .1, -7, .1, .5); bed(hoof, "hooves", cut(18), cut(20), -8, .05, .3); put(luan, "thud", cut(20) + .30, -10, .5); bed(wanj, "crowd", cut(21), cut(22), -15, .2, .3)
bed(find("tumble"), "tumble", cut(22) + .1, cut(23), -11, .1, .5); bed(hoof, "hooves", cut(23), cut(24), -13, .1, .3); put(luan, "crunch", cut(24) + .76, -8, .5, fade=.3); put(knock, "knock", cut(24) + .80, -8, .5, fade=.3)
for i in range(6): T = cut(26) + .14 + .335 * i + .20; put(luan, "thud", T, 1.0, .5, free=True); put(wanj, "earth_sink", T - .1, -9, .7, free=True, fade=.4); put(luan, "drums", T, -4, .33, free=True, fade=.15, peak=False)
bed(emu, "wheat_wind", cut(27), cut(29), -8, .4, .5); put(luan, "heartbeat", cut(28) + .3, -11, 1.2, fade=.5); bed(wanj, "crowd", cut(29), cut(30), -15, .2, .3)
put(luan, "heartbeat", cut(31) + .9, -10, .8, fade=.4)
bed(wanj, "birds", cut(32), cut(35), -12, .3, .4); bed(emu, "wheat_wind", cut(33), cut(36), -11, .4, .4); bed(hoof, "hooves", cut(35), cut(36), -11, .2, .4)
put(drip, "drip", cut(37) + .52, -3, .8, free=True, fade=.4); put(luan, "heartbeat", cut(36) + .4, -10, 2.2, fade=.5); put(luan, "whoosh", cut(38) + .10, -6, .6); bed(emu, "wheat_wind", cut(38), cut(39) + 1.0, -6, .1, .5)
bed(stam, "stampede", cut(39) + .5, LEN, -8, .8, .02); bed(hoof, "hooves", cut(39) + .6, LEN, -9, .6, .02); bed(luan, "drums", cut(39), LEN, -14, .4, .1)
def music():
    """The track lasts 48 s with its fade and the film 67: a stretch in the middle is heard twice, joined where the two sound most alike."""
    x = load(A + "music.mp3"); a0, d = 41.0, 19.6; w = int(.5 * SR); e = lambda t: smooth(np.abs(x[int(t * SR):int(t * SR) + w]), 960)[::480]; b = max(np.arange(a0 - d - .6, a0 - d + .6, .01), key=lambda t: np.corrcoef(e(a0), e(t))[0, 1]); f = int(.12 * SR); i, j = int(a0 * SR), int(b * SR); k = np.linspace(0, 1, f); m_ = x[i:i + f] * np.cos(k * np.pi / 2) + x[j:j + f] * np.sin(k * np.pi / 2); y = np.r_[x[:i], m_, x[j + f:]][:N]; return np.pad(y, (0, N - len(y)))
mu = music(); mu *= 10 ** ((-17 - rms(mu)) / 20) if rms(mu) > -60 else 1; f = int(.25 * SR); mu[:f] *= np.linspace(0, 1, f); mu[-f:] *= np.linspace(1, 0, f); hush = np.interp(np.arange(N) / SR, [14.7, 15.0, 15.7, 16.0, 44.0, 44.2, 46.3, 46.8, 60.8, 61.2, 63.3, 63.7], [1, .45, .45, 1, 1, .75, .75, 1, 1, .4, .4, 1])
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
