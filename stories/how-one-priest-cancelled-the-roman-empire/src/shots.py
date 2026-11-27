"""Shot list: every clause is a shot hung on word times. Each shot returns camera + actors per frame."""
import json, math
import numpy as np
from finish import *
from props import *
import sets as SETS
from sets import flag

FPS = 30
import os
AUD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio") + os.sep
WORDS = json.load(open(AUD + "words.json"))
TOTAL = 62.0
_V1 = json.load(open(AUD + "words_v1.json"))
_xo = np.array([0.0] + [w["s"] for w in _V1] + [62.0]); _xn = np.array([0.0] + [w["s"] for w in WORDS] + [TOTAL])
def TW(t):
    """Map a time on the first voice take to the same moment on the current take."""
    return float(np.interp(t, _xo, _xn))

def ws(i): return WORDS[i]["s"]
def find(word, after=0.0):
    for w in WORDS:
        if w["s"] >= after - 1e-6 and w["w"].strip(".,!?\"").lower() == word.lower():
            return w["s"]
    raise KeyError(word)

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def camlerp(c0, c1, x): return tuple(lerp(a, b, ease(x)) for a, b in zip(c0, c1))
def P(p, x, y, s=1.0, rot=0.0, flip=False, sy=None):
    return (p, T(x, y) @ R(rot) @ S(s * (-1 if flip else 1), s if sy is None else sy) @ T(-p.pivot[0], -p.pivot[1]))

def face(lt, keys, blink_every=1.3, blink_off=0.4):
    """Expression from (time, expr) keys + auto blinks, so faces change every ~0.3-0.8s."""
    e = keys[0][1]
    for k, ex in keys:
        if lt >= k: e = ex
    if e in ("neutral", "anger", "smug", "fear", "sad", "open"):
        ph = (lt + blink_off) % blink_every
        if ph < 0.1: return "blink"
    return e

def breath(t, rate=0.9, amt=0.012): return amt * math.sin(t * rate * 2 * math.pi)
def bob(t, f=1.6, a=6, ph=0): return a * math.sin(t * f * 2 * math.pi + ph)
def snapv(lt, t0, a, b, k=10, w=16): return spring(lt, t0, a, b, k, w)
def shake(t, amt): return (amt * math.sin(t * 71) , amt * math.cos(t * 53))

# ---------------------------------------------------------------- background life helpers
def gulls(t, base=(0, 0), n=2):
    out = []
    for k in range(n):
        x = (base[0] + 200 + k * 380 + t * (60 + k * 25)) % 1700 - 100
        y = base[1] + 420 + k * 140 + bob(t, 0.3, 30, k)
        g = gull(int(t * 8 + k) % 3)
        out.append(P(g, x, y, 0.8 - k * 0.15) + (0.4,))
    return out

def waves(t, y=1060, night=False):
    w = waves_strip(night); off = (t * 25) % 1500
    return [P(w, -off, y, 1.0) + (0.45,), P(w, 1500 - off, y, 1.0) + (0.45,)]

def flags(t):
    out = []
    for k, x in enumerate([190, 1300]):
        f = flag(int(t * 10 + k * 3) % 8)
        out.append(P(f, x, 560 + k * 0, 1.2))
    return out

def flames_row(t, xs, y, s=1.6):
    return [P(flame((int(t * 12) + k * 3) % 8), x, y, s * (1 + 0.06 * math.sin(t * 9 + k))) for k, x in enumerate(xs)]

def embers(t, n=14, area=(0, 1000, 1500, 1900)):
    out = []
    rng = np.random.default_rng(3)
    for k in range(n):
        x0 = rng.uniform(area[0], area[2]); sp = rng.uniform(80, 160); ph = rng.uniform(0, 10)
        y = area[3] - ((t + ph) * sp) % (area[3] - area[1])
        x = x0 + 30 * math.sin(t * 2 + k)
        out.append(P(ember(k), x, y, 1.2))
    return out

def motes(t, n=12):
    out = []; rng = np.random.default_rng(9)
    for k in range(n):
        u = rng.uniform(0, 1); y = 600 + ((t * 20 + rng.uniform(0, 1100)) % 1100)
        x = lerp(1150, 900, (y - 600) / 1100) + lerp(-60, 60, u) + 10 * math.sin(t + k)
        out.append(P(mote(), x, y, 1.0))
    return out

def crowd(t, xs, y, s, kind="trojan", pose_fn=None):
    out = []
    for k, x in enumerate(xs):
        pose = pose_fn(k) if pose_fn else ("cheer" if k % 2 else "stand")
        out.append(P(soldier(kind, k % 4, pose), x, y + bob(t, 1.8, 8, k), s))
    return out

def BG(e): return (e[0], e[1], 1.0, True)

def HP(cx, cy, hx=820, hy=1760, hs=1.3):
    """Horse drawing coords -> world coords for a horse placed at (hx, hy) scale hs."""
    return (hx + (cx + 60 - 510) * hs, hy + (cy + 60 - 1160) * hs)

def horse_M(x, y, s): hp = horse(); return T(x, y) @ S(s) @ T(-hp.pivot[0], -hp.pivot[1])

# ---------------------------------------------------------------- shot definitions
class Shot:
    def __init__(self, n, t0, t1, set_, kind, who, expr, action, camera, fn, blur=0, fore=True):
        self.n, self.t0, self.t1, self.set, self.kind = n, t0, t1, set_, kind
        self.who, self.expr, self.action, self.camera = who, expr, action, camera
        self.fn, self.blur, self.fore = fn, blur, fore

SHOTS = []
def shot(t0, t1, set_, kind, who, expr, action, camera, blur=0, fore=True):
    def deco(fn):
        SHOTS.append(Shot(len(SHOTS) + 1, t0, t1, set_, kind, who, expr, action, camera, fn, blur, fore)); return fn
    return deco

W_ = {w: find(w) for w in []}
T_ = lambda w, after=0: find(w, after)

# boundaries (start of each clause's first word, nudged a hair earlier)
B_OLD = [0.0, 2.45, 4.2, 6.7, 8.45, 9.9, 11.7, 13.95, 14.97, 17.6, 20.48, 22.22, 23.35, 26.23, 27.55, 28.7, 30.3, 32.0, 33.5, 34.83,
     36.14, 37.7, 40.38, 41.38, 42.96, 44.27, 45.27, 48.44, 51.48, 54.1, 54.94, 55.68, 58.08, 60.12, 62.0]
B = [round(TW(b), 3) for b in B_OLD[:-1]] + [TOTAL]
HOOK_END = round(TW(0.80), 3)
SUBCUTS = [HOOK_END]     # in-shot whip: extreme close-up hook -> wide

# 1 ---------------------------------------------------------------
@shot(B[0], B[1], "beach", "ECU>WIDE", "Laocoön's knuckles on the horse's leg, then the whole scene", "neutral > anger", "knuckles rap the wood in extreme close-up; whip wide for knocks two and three", "ECU hook, zoom-whip out to wide, slow push-in")
def s1(t, lt, d):
    kn = [TW(0.61), TW(0.95), TW(1.15)]
    hit = any(0 <= lt - x < 0.12 for x in kn)
    act = []
    if lt < HOOK_END:
        # extreme close-up: big fist against one plank leg
        jol = 10 * math.exp(-max(lt - kn[0], 0) * 14) * (lt >= kn[0])
        cam = (470 + jol * 0.3, 1300, 1.75 + 0.06 * lt, 0)
        act.append(P(horse(), 820 + jol, 1760, 1.3))
        sw = 12 * math.exp(-abs(lt - kn[0]) * 12)
        act += char_layers("lao", (120, 2800), 1.5, dict(expr=face(lt, [(0, "anger")], 9), armR=(-150 + sw, 10, "fist"), armL=(10, 30, "open"), head_tilt=-4))
        if lt >= kn[0]:
            act.append(P(burst(0), 440, 1380, 0.9 + (lt - kn[0]) * 2))
            act.append(P(burst(1), 440, 1380, 0.5 + (lt - kn[0]) * 3))
        return cam, act
    cam = camlerp((740, 1560, 0.84, 0), (640, 1640, 0.98, 0), (lt - HOOK_END) / (d - HOOK_END))
    act = [P(horse(), 820, 1760, 1.3)]
    k = min([abs(lt - x) for x in kn])
    swing = -100 + 22 * math.exp(-k * 14) * (1 if hit else -0.3)
    ex = face(lt, [(0, "anger"), (1.3, "smug"), (1.9, "neutral")])
    act += char_layers("lao", (360, 2250), 0.72, dict(expr=ex, armR=(swing, 70, "fist"), armL=(12, 30, "open"), breathe=breath(t)))
    for x in kn[1:]:
        if 0 <= lt - x < 0.18:
            act.append(P(burst(int(x * 10) % 3), 470, 1420, 0.6 + (lt - x) * 2))
    return cam, act + gulls(t) + waves(t)

# 2 ---------------------------------------------------------------
@shot(B[1], B[2], "beach", "INSERT", "horse belly + Laocoön peeking", "shock", "planks jolt as something knocks back from inside", "punch-in on the belly", blur=3)
def s2(t, lt, d):
    kn = [TW(3.41) - B[1], TW(3.62) - B[1], TW(3.84) - B[1]]
    jolt = sum(18 * math.exp(-(lt - x) * 12) * math.cos((lt - x) * 40) for x in kn if lt >= x)
    z = 1.9 + 0.15 * ease(lt / d) + (0.06 if any(0 <= lt - x < 0.08 for x in kn) else 0)
    cam = (800, 1120, z, 0)
    act = [P(horse(), 820 + jolt * 0.3, 1760 + jolt * 0.2, 1.3, rot=math.radians(jolt * 0.04))]
    for x in kn:
        if 0 <= lt - x < 0.2:
            act.append(P(burst(int(x * 10) % 3), 880, 1060, 0.7 + (lt - x) * 2))
    ex = face(lt, [(0, "neutral"), (kn[0], "shock"), (kn[2] + 0.2, "fear")])
    lean = snapv(lt, kn[0], 0, -14)
    act += char_layers("lao", (560, 1960), 0.72, dict(expr=ex, lean=lean, armR=(snapv(lt, kn[0], -60, 30), 40, "open"), armL=(15, 30, "open")))
    return cam, act

# 3 ---------------------------------------------------------------
@shot(B[2], B[3], "walls", "WIDE", "walls of Troy, weary guards", "tired", "guards slump on the battlements, flags snap", "tilt down from sky to the gate")
def s3(t, lt, d):
    cam = camlerp((750, 1000, 0.82, 0), (750, 1450, 0.85, 0), lt / d)
    act = flags(t)
    for k, x in enumerate([330, 470, 1000, 1120]):
        p = soldier("trojan", k % 4, "stand")
        act.append(P(p, x, 905 + bob(t, 0.5, 4, k), 0.38, rot=math.radians(4 * math.sin(t * 0.8 + k))))
    act += crowd(t, [240, 1240], 2200, 0.85, pose_fn=lambda k: "stand")
    return cam, act

# 4 ---------------------------------------------------------------
@shot(B[3], B[4], "beach", "MED", "Trojan guard, empty camp, sea", "shock > joy", "guard shades his eyes, sees no Greeks, throws up his arms", "drift right across the empty sea")
def s4(t, lt, d):
    cam = camlerp((560, 1450, 1.05, 0), (700, 1420, 1.1, 0), lt / d)
    turn = TW(8.30) - B[3]
    pose = "stand" if lt < turn else "cheer"
    p = soldier("trojan", 2, pose)
    y = 2050 + (0 if lt < turn else -abs(math.sin((lt - turn) * 9)) * 30)
    act = [P(p, 380, y, 1.25)]
    act += gulls(t) + waves(t)
    return cam, act

# 5 ---------------------------------------------------------------
@shot(B[4], B[5], "beach", "INSERT", "horse's wheel + two gawping guards", "shock", "guards stare up at the wheel taller than them", "low push along the platform", blur=0)
def s5(t, lt, d):
    cam = camlerp((640, 2000, 1.35, 0), (760, 1980, 1.45, 0), lt / d)
    act = [P(horse(), 820, 1760, 1.3)]
    for k, x in enumerate([470, 1050]):
        p = soldier("trojan", k + 1, "cheer" if (lt + k * 0.3) % 0.8 < 0.4 else "stand")
        act.append(P(p, x, 2150 + bob(t, 2, 4, k), 0.6, flip=(k == 1)))
    return cam, act

# 6 ---------------------------------------------------------------
@shot(B[5], B[6], "beach", "WIDE", "the whole horse, tiny guards", "awe", "horse towers; guards lean back to look up", "tilt up from hooves to head")
def s6(t, lt, d):
    cam = camlerp((760, 1900, 1.15, 0), (770, 1200, 0.80, 0), lt / d)
    act = [P(horse(), 820, 1760, 1.3)]
    for k, x in enumerate([420, 1150]):
        act.append(P(soldier("trojan", k, "stand"), x, 2200, 0.45, rot=math.radians(-12 if k == 0 else 12), flip=(k == 1)))
    return cam, act + gulls(t) + waves(t)

# 7 ---------------------------------------------------------------
@shot(B[6], B[7], "beach", "CU", "Priam", "smug > joy", "rubs hands, then both arms fly up on 'A trophy!'", "push-in on his face", blur=4)
def s7(t, lt, d):
    cam = camlerp((750, 1350, 1.1, 0), (750, 1300, 1.25, 0), lt / d)
    tro = TW(13.06) - B[6]
    ex = face(lt, [(0, "smug"), (0.45, "neutral"), (0.8, "smug"), (tro, "joy")])
    up = lt >= tro - 0.05
    aR = snapv(lt, tro - 0.05, -10, -150) if up else -10 + 6 * math.sin(lt * 12)
    aL = snapv(lt, tro - 0.05, 10, 150) if up else 10 - 6 * math.sin(lt * 12)
    act = [BG(P(horse(), 980, 1760, 1.3))]
    act += char_layers("pri", (700, 2250), 1.15, dict(expr=ex, armR=(aR, 40 if up else 110, "open"), armL=(aL, 40 if up else 110, "open"),
                                                      breathe=breath(t), head_tilt=-6 if up else 3 * math.sin(lt * 5)))
    return cam, act

# 8 ---------------------------------------------------------------
@shot(B[7], B[8], "beach", "WIDE", "Priam + guards + horse", "anger (bellowing)", "Priam jabs a finger at the gate, guards shove the horse", "fast drift left with the horse")
def s8(t, lt, d):
    cam = camlerp((820, 1500, 0.82, 0), (700, 1520, 0.86, 0), lt / d)
    hx = 860 - lt * 60
    act = [P(horse(), hx, 1760, 1.3)]
    act += crowd(t, [hx + 420, hx + 520, hx + 330], 1900, 0.45, pose_fn=lambda k: "cheer")
    act += char_layers("pri", (300, 2250), 0.6, dict(expr=face(lt, [(0, "anger"), (0.5, "joy")]), armR=(snapv(lt, 0.05, -30, -100), 0, "point"), armL=(15, 40, "fist")), flipx=False)
    return cam, act + gulls(t)

# 9 ---------------------------------------------------------------
@shot(B[8], B[9], "beach", "MED", "Laocoön, Priam celebrating behind", "anger", "Laocoön glares, fists clenched, chest heaving", "slow push-in")
def s9(t, lt, d):
    cam = camlerp((700, 1700, 1.0, 0), (640, 1700, 1.15, 0), lt / d)
    act = [P(horse(), 900, 1760, 1.3)]
    act += char_layers("pri", (1150, 1950), 0.42, dict(expr=face(lt, [(0, "joy"), (0.7, "smug"), (1.4, "joy")]), armR=(-140 + 20 * math.sin(t * 7), 40, "open"), armL=(140, 40, "open")), flipx=True)
    nm = TW(16.18) - B[8]
    ex = face(lt, [(0, "anger"), (0.5, "neutral"), (nm, "anger"), (nm + 0.8, "smug"), (nm + 1.2, "anger")])
    act += char_layers("lao", (560, 2400), 0.9, dict(expr=ex, armR=(-5, 60, "fist"), armL=(5, 60, "fist"), breathe=breath(t, 1.6, 0.02), lean=-3))
    return cam, act + waves(t)

# 10 --------------------------------------------------------------
@shot(B[9], B[10], "beach", "CU", "Laocoön", "anger (shouting)", "fist up, head thrust forward, chest heaving", "punch-in on 'fear', handheld shake", blur=5)
def s10(t, lt, d):
    fe = TW(18.48) - B[9]
    z = 1.2 + (0.12 if lt > fe else 0) * ease((lt - fe) * 6)
    sx, sy = shake(t, 6 if lt > fe else 2)
    cam = (760 + sx, 1300 + sy, z, 0)
    ex = face(lt, [(0, "neutral"), (0.3, "anger"), (fe - 0.15, "anger"), (1.6, "shock"), (1.8, "anger")], blink_every=9)
    fist = snapv(lt, 0.25, 10, -150)
    act = [BG(P(horse(), 1100, 1760, 1.3))]
    act += char_layers("lao", (640, 2450), 1.35, dict(expr=ex, armR=(fist, 60, "fist"), armL=(10, 50, "fist"), breathe=breath(t, 1.8, 0.025), lean=snapv(lt, 0.25, 0, 6), head_tilt=4 * math.sin(lt * 9)))
    return cam, act

# 11 --------------------------------------------------------------
@shot(B[10], B[11], "beach", "WIDE", "Laocoön throws, Priam in the back", "anger > smug", "wind-up, hurls the spear, it arcs into the horse", "whip-pan following the spear")
def s11(t, lt, d):
    th = TW(21.34) - B[10]
    cam = camlerp((560, 1650, 0.9, 0), (760, 1350, 0.92, 0), (lt - th + 0.2) / 0.6)
    act = [P(horse(), 1000, 1760, 1.3)]
    act += char_layers("pri", (1300, 2000), 0.4, dict(expr=face(lt, [(0, "joy"), (th + 0.3, "shock")]), armR=(-20, 40, "open"), armL=(20, 40, "open")), flipx=True)
    wind = lt < th
    aR = (lerp(-40, 70, ease(lt / th)) if wind else snapv(lt, th, 70, -110, 12, 18))
    hasp = wind
    act += char_layers("lao", (330, 2250), 0.72, dict(expr=face(lt, [(0, "anger"), (th + 0.5, "smug")]), armR=(aR, 30 if wind else 10, "grip" if wind else "open"),
                                                     propR="spear" if hasp else None, prop_rot=-90, armL=(snapv(lt, th, -20, 30), 40, "open"), lean=-6 if wind else snapv(lt, th, -6, 8)))
    if not wind:
        u = min((lt - th) / 0.45, 1.0)
        sx, sy = lerp(330, 431, u), lerp(1330, 927, u) - 220 * math.sin(math.pi * u)
        act.append(P(prop_part("spear"), sx, sy, 0.85, rot=math.radians(lerp(-20, 12, u))))
    return cam, act

# 12 --------------------------------------------------------------
@shot(B[11], B[12], "beach", "INSERT", "spear quivering in the horse's side", "-", "spear vibrates, planks shudder, the horse groans", "slow push with tremor", blur=0)
def s12(t, lt, d):
    sx, sy = shake(t, 5 * math.exp(-lt * 1.5))
    cam = (640 + sx, 1000 + sy, 1.8 + 0.12 * ease(lt / d), 0)
    vib = 8 * math.exp(-lt * 3) * math.sin(lt * 60)
    act = [P(horse(), 900, 1760, 1.3, rot=math.radians(0.6 * math.sin(lt * 20) * math.exp(-lt * 2)))]
    act.append(P(prop_part("spear"), 331, 927, 0.85, rot=math.radians(12 + vib)))
    for k in range(3):
        if (lt * 3 + k * 0.33) % 1 < 0.5:
            act.append(P(burst(k), 690 + k * 40, 980 - k * 30, 0.35))
    return cam, act

# 13 --------------------------------------------------------------
@shot(B[12], B[13], "beach", "WIDE", "two serpents + Laocoön", "shock > fear", "serpents burst from the waves and lunge; he recoils, hands flying up", "fast pull-back, then shake on the lunge")
def s13(t, lt, d):
    rise = TW(24.61) - B[12]; crush = TW(25.7) - B[12]
    z = lerp(1.15, 0.85, ease(lt / 1.0)) + (0.15 * ease((lt - crush) * 4) if lt > crush else 0)
    sx, sy = shake(t, 9 if lt > crush else 0)
    cam = (740 + sx, 1500 + sy, z, 0)
    act = [P(horse(), 1000, 1760, 1.3)] + waves(t)
    up = ease((lt - rise + 0.6) / 0.8)
    for k, (x, fl) in enumerate([(260, False), (1250, True)]):
        pose = 1 if lt > crush else 0
        lunge = ease((lt - crush) * 4) if lt > crush else 0
        p = serpent(pose)
        sy_ = lerp(2350, 1500, up) + 80 * lunge
        act.append(P(p, x + (150 if not fl else -150) * lunge, sy_, 0.72, flip=fl) + (1.0,))
        if 0 < lt - (rise - 0.6) < 1.0:
            act.append(P(splash(int((lt - rise + 0.6) * 10)), x + (40 if not fl else -40), 1330, 1.4))
    ex = face(lt, [(0, "neutral"), (rise - 0.3, "shock"), (crush, "fear")], blink_every=9)
    rec = snapv(lt, rise - 0.3, 0, -12)
    act += char_layers("lao", (740, 2300), 0.72, dict(expr=ex, lean=rec, armR=(snapv(lt, rise - 0.3, -10, -150), 20, "open"), armL=(snapv(lt, rise - 0.3, 10, 150), 20, "open")))
    return cam, act

# 14 --------------------------------------------------------------
@shot(B[13], B[14], "walls", "CU", "Priam, Trojan crowd behind", "shock > smug", "Priam gasps, then nods knowingly, a silent chuckle", "push-in", blur=5)
def s14(t, lt, d):
    cam = camlerp((760, 1500, 1.15, 0), (760, 1460, 1.28, 0), lt / d)
    act = [BG(e) for e in crowd(t, [200, 420, 1080, 1300], 2150, 0.75, pose_fn=lambda k: "cheer" if k % 2 else "stand")]
    ex = face(lt, [(0, "shock"), (0.5, "smug"), (0.9, "joy")])
    act += char_layers("pri", (760, 2450), 1.2, dict(expr=ex, armR=(-20, 110, "point"), armL=(20, 60, "open"), head_tilt=-8 * ease((lt - 0.5) * 3) + 3 * math.sin(lt * 10), breathe=breath(t, 2.5, 0.02)))
    return cam, act

# 15 --------------------------------------------------------------
@shot(B[14], B[15], "walls", "WIDE", "horse rolling through the gate, crowd", "joy", "crowd cheers as the horse squeezes through", "drift left with the horse")
def s15(t, lt, d):
    cam = camlerp((900, 1500, 0.82, 0), (760, 1480, 0.86, 0), lt / d)
    act = flags(t)
    hx = lerp(1200, 780, ease(lt / d))
    act.append(P(horse(), hx, 1900 + 4 * math.sin(lt * 25), 1.05))
    act += crowd(t, [120, 300, 1250, 1400], 2250, 0.8, pose_fn=lambda k: "cheer")
    return cam, act

# 16 --------------------------------------------------------------
@shot(B[15], B[16], "night", "INSERT", "the horse's head against the flames", "-", "Troy burns; embers swirl round the horse's head", "slow push-in with heat shimmer")
def s16(t, lt, d):
    cam = camlerp((1000, 1450, 1.1, 0), (1060, 1380, 1.25, 0), lt / d)
    act = flames_row(t, [100, 400, 700, 1000, 1300], 1830, 2.0)
    hp = horse(night=True)
    act.append(P(hp, 700, 2300, 1.15))
    act += embers(t, 18, (0, 800, 1500, 1900))
    return cam, act

# 17 --------------------------------------------------------------
@shot(B[16], B[17], "beach", "MED", "Laocoön ducks, serpents bonk heads", "fear > smug", "he crouches; the serpents miss and smack into each other", "rewind whip, then hold and bump on impact")
def s17(t, lt, d):
    hit = TW(31.5) - B[16]
    sx, sy = shake(t, 10 if 0 < lt - hit < 0.4 else 0)
    cam = (740 + sx, 1600 + sy, 0.98 + 0.05 * ease(lt / d), 0)
    act = [P(horse(), 1150, 1760, 1.3)] + waves(t)
    u = ease(lt / hit)
    for k, (x0, x1, fl) in enumerate([(200, 560, False), (1300, 940, True)]):
        x = lerp(x0, x1, u) if lt < hit else x1 + (-60 if not fl else 60) * ease((lt - hit) * 3)
        act.append(P(serpent(1), x - (120 if not fl else -120), 2150, 0.62, flip=fl, rot=math.radians((0 if lt < hit else 20 * (1 if fl else -1) * ease((lt - hit) * 3)))))
    if lt > hit - 0.05:
        act.append(P(burst(1), 760, 1380, 0.9 + (lt - hit)))
        act.append(P(burst(2), 760, 1380, 0.5 + (lt - hit) * 2))
    crouch = lt < hit + 0.25
    ex = face(lt, [(0, "fear"), (hit + 0.25, "shock"), (hit + 0.6, "smug")], blink_every=9)
    act += char_layers("lao", (760, 2300), 0.72, dict(expr=ex, lean=snapv(lt, 0.1, 0, -14) if crouch else snapv(lt, hit + 0.25, -14, 0), head_tilt=-10 if crouch else 0,
                                                     armR=(-170 if crouch else -10, 120 if crouch else 30, "open"), armL=(170 if crouch else 10, 120 if crouch else 30, "open")))
    return cam, act

# 18 --------------------------------------------------------------
@shot(B[17], B[18], "beach", "INSERT", "Laocoön's hand seizing the axe", "joy (fierce grin)", "hand snaps shut on the haft, axe swings up, blade glints", "punch-in on the grab", blur=4)
def s18(t, lt, d):
    g = TW(32.66) - B[17]
    cam = (760, 1450, 1.2 + 0.15 * ease((lt - g) * 4) if lt > g else 1.2, 0)
    up = snapv(lt, g, 20, -120)
    act = [BG(P(horse(), 1100, 1760, 1.3))]
    ex = face(lt, [(0, "anger"), (g, "joy"), (g + 0.6, "smug")])
    act += char_layers("lao", (560, 2500), 1.25, dict(expr=ex, armR=(up, 60, "grip"), propR="axe", prop_rot=0, armL=(10, 40, "open"), breathe=breath(t)))
    if lt > g + 0.3:
        act.append(P(burst(0), 900, 950, 0.4))
    return cam, act

# 19 --------------------------------------------------------------
@shot(B[18], B[19], "beach", "WIDE", "Laocoön chopping the horse's belly", "anger > joy", "winds the axe up behind his head, snaps down twice; chips burst; the door swings open", "orbit-drift, bump on each strike")
def s19(t, lt, d):
    chops = [TW(33.64) - B[18], TW(34.12) - B[18]]
    open_ = lt > TW(34.46) - B[18]
    strike = any(0 <= lt - c < 0.2 for c in chops)
    bump = 0.05 if any(0 <= lt - c < 0.06 for c in chops) else 0
    sx, sy = shake(t, 7 if strike else 0)
    cam = camlerp((640, 1560, 0.95, 0), (820, 1560, 1.0, 0), lt / d)
    cam = (cam[0] + sx, cam[1] + sy, cam[2] + bump, 0)
    act = [P(horse(door=open_), 900, 1760, 1.3)]
    pose = "chop_down" if strike else "chop_up"
    last = max([c for c in chops if lt >= c], default=None)
    over = 0 if last is None else 14 * math.exp(-(lt - last) * 10) * math.cos((lt - last) * 30)   # overshoot on the snap
    lean = 10 if strike else -6
    act += char_layers("lao", (690, 1660), 0.72, dict(expr=face(lt, [(0, "anger"), (chops[1] + 0.3, "joy")], 9), armR=(over, pose, "grip"),
                                                     propR="axe", prop_rot=0, armL=(-30, 60, "grip"), lean=lean + over * 0.2))
    for c in chops:
        if 0 < lt - c < 0.7:
            u = (lt - c) / 0.7
            for k in range(9):
                a = -2.6 + k * 0.42
                act.append(P(chip(k), 887 + math.cos(a) * 380 * u, 1180 + math.sin(a) * 300 * u + 700 * u * u, 1.5, rot=u * 9 + k))
            if u < 0.25:
                act.append(P(burst(2), 887, 1180, 1.0 + u * 2))
    return cam, act + gulls(t)

# 20 --------------------------------------------------------------
@shot(B[19], B[20], "beach", "MED", "Odysseus tumbles out", "shock > smug (sheepish)", "falls from the door, lands, sits up with a sheepish grin and a little wave", "tilt down following the fall")
def s20(t, lt, d):
    cam = camlerp((850, 1500, 1.2, 0), (800, 1850, 1.2, 0), lt / 0.7)
    act = [P(horse(door=True), 900, 1760, 1.3)]
    land = 0.55
    if lt < land:
        u = lt / land; x = lerp(887, 820, u); y = lerp(1500, 2280, u * u); rot = lerp(-60, -10, u)
    else:
        x, y, rot = 820, 2280 + snapv(lt, land, 40, 0) * 0.5, snapv(lt, land, -10, 0)
    ex = face(lt, [(0, "shock"), (land + 0.3, "smug"), (land + 0.8, "blink"), (land + 0.9, "smug")], blink_every=9)
    act += char_layers("ody", (x, y), 0.85, dict(expr=ex, lean=rot, armR=(-150 if lt < land else snapv(lt, land + 0.4, -10, -130), 30, "open"), armL=(150, 30, "open")))
    if land < lt < land + 0.3:
        act.append(P(burst(2), x, y - 30, 0.8))
    return cam, act

# 21 --------------------------------------------------------------
@shot(B[20], B[21], "beach", "WIDE", "Greeks pouring out, Laocoön with axe", "smug", "a stream of soldiers tumbles out and piles up", "pull back to reveal the pile")
def s21(t, lt, d):
    cam = camlerp((860, 1700, 1.0, 0), (800, 1640, 0.86, 0), lt / d)
    act = [P(horse(door=True), 900, 1760, 1.3)]
    for k in range(7):
        st = k * 0.2
        if lt < st: continue
        u = min((lt - st) / 0.6, 1)
        x = lerp(887, 500 + k * 95, u); y = lerp(1500, 2200 - (k % 3) * 40, u) - 200 * math.sin(math.pi * u) * (1 - u * 0.3)
        act.append(P(soldier("greek", k % 4, "tumble" if u < 1 else ("crouch" if k % 2 else "stand")), x, y, 0.55, rot=(1 - u) * (3 + k)))
    act += char_layers("lao", (1250, 2300), 0.72, dict(expr=face(lt, [(0, "smug"), (0.6, "joy"), (1.1, "smug")]), armR=(-160, 100, "grip"), propR="axe", prop_rot=90, armL=(10, 30, "open")), flipx=True)
    return cam, act

# 22 --------------------------------------------------------------
@shot(B[21], B[22], "beach", "MED", "Odysseus embarrassed, soldiers in a heap, Laocoön smirking", "fear/blink > smug", "Odysseus shrinks and scratches his helmet; Laocoön chuckles silently", "slow orbit right")
def s22(t, lt, d):
    cam = camlerp((700, 1800, 1.05, 0), (820, 1780, 1.12, 0), lt / d)
    act = [P(horse(door=True), 900, 1760, 1.3)]
    for k in range(5):
        act.append(P(soldier("greek", k % 4, "crouch" if k % 2 else "stand"), 420 + k * 90, 2000 + bob(t, 1.2, 4, k), 0.45))
    ky = [(0, "fear"), (0.55, "blink"), (0.7, "fear"), (1.3, "smug"), (1.8, "fear"), (2.3, "shock")]
    act += char_layers("ody", (640, 2330), 0.85, dict(expr=face(lt, ky, 9), armR=(-160, 140, "open"), armL=(20, 40, "fist"), lean=-6, head_tilt=-8 + 4 * math.sin(lt * 6)))
    chuckle = 3 * abs(math.sin(lt * 14)) if 0.8 < lt < 1.6 else 0
    act += char_layers("lao", (1150, 2330), 0.66, dict(expr=face(lt, [(0, "smug"), (0.8, "joy"), (1.6, "smug")]), armR=(-160, 100, "grip"), propR="axe", prop_rot=90, armL=(10, 30, "open"), head_dy=-chuckle, head_tilt=-6), flipx=True)
    return cam, act

# 23 --------------------------------------------------------------
@shot(B[22], B[23], "beach", "CU", "Laocoön", "smug", "chin up, head cocked, axe resting on his shoulder", "push-in", blur=5)
def s23(t, lt, d):
    cam = camlerp((760, 1350, 1.15, 0), (740, 1320, 1.28, 0), lt / d)
    act = [BG(P(horse(door=True), 1150, 1760, 1.3))]
    act += char_layers("lao", (700, 2450), 1.3, dict(expr=face(lt, [(0, "smug"), (0.45, "joy"), (0.8, "smug")]), armR=(-160, 110, "grip"), propR="axe", prop_rot=90, armL=(10, 30, "open"), head_tilt=-8, head_dy=-3 * abs(math.sin(lt * 12))))
    return cam, act

# 24 --------------------------------------------------------------
@shot(B[23], B[24], "beach", "INSERT", "Greek boat sailing away, Odysseus slumped at the rail", "fear (glum)", "boat bobs off toward the horizon", "slow drift with the boat")
def s24(t, lt, d):
    cam = camlerp((900, 1250, 1.3, 0), (980, 1230, 1.36, 0), lt / d)
    bx = lerp(820, 1020, lt / d); by = 1190 + bob(t, 0.6, 8)
    act = waves(t, 1060) + waves(t + 20, 1180)
    act += char_layers("ody", (bx + 30, by + 40), 0.34, dict(expr=face(lt, [(0, "fear"), (0.6, "neutral"), (1.1, "fear")]), armR=(-20, 80, "open"), armL=(20, 80, "open"), lean=10))
    act.append(P(boat(), bx, by, 0.8, rot=math.radians(3 * math.sin(t * 1.2))))
    return cam, act + gulls(t)

# 25 --------------------------------------------------------------
@shot(B[24], B[25], "hall", "WIDE", "the feast: Priam, Laocoön, guards", "joy", "Priam raises his goblet, guards cheer", "drift along the table", fore=False)
def s25(t, lt, d):
    cam = camlerp((700, 1800, 1.0, 0), (800, 1780, 1.05, 0), lt / d)
    act = flames_row(t, [450, 1000], 880, 0.25) + motes(t)
    act += crowd(t, [130, 1380], 1950, 0.7, pose_fn=lambda k: "cheer")
    act += char_layers("pri", (520, 2150), 0.8, dict(expr=face(lt, [(0, "joy"), (0.6, "smug"), (1.0, "joy")]), armR=(snapv(lt, 0.15, -30, -130), 40, "grip"), propR="goblet", prop_rot=-90, armL=(20, 40, "open")))
    act += char_layers("lao", (1080, 2150), 0.62, dict(expr=face(lt, [(0, "smug"), (0.7, "joy")]), armR=(-20, 80, "open"), armL=(10, 40, "open")), flipx=True)
    act.append(P(food_table(), 750, 2250, 1.4))
    return cam, act

# 26 --------------------------------------------------------------
@shot(B[25], B[26], "hall", "CU", "Laocoön leaning into camera", "smug", "leans in, one finger raised: 'now the twist'", "punch-in", blur=5, fore=False)
def s26(t, lt, d):
    cam = (760, 1350, 1.2 + 0.12 * ease(lt / 0.3), 0)
    act = [BG(e) for e in flames_row(t, [450, 1000], 880, 0.25)]
    act += char_layers("lao", (700, 2500), 1.35, dict(expr=face(lt, [(0, "neutral"), (0.25, "smug"), (0.7, "joy")]), armR=(snapv(lt, 0.1, -10, -150), 60, "point"), armL=(10, 30, "open"), lean=snapv(lt, 0.05, 0, 8)))
    return cam, act

# 27 --------------------------------------------------------------
@shot(B[26], B[27], "night", "WIDE", "Aeneas fleeing the burning gate", "-", "the prince runs out of the flames, cloak streaming", "pan with him right to left")
def s27(t, lt, d):
    cam = camlerp((960, 1700, 0.95, 0), (560, 1720, 1.0, 0), lt / d)
    act = flames_row(t, [100, 400, 1050, 1350], 1830, 1.9) + embers(t, 16)
    ax = lerp(1150, 350, ease((lt - 0.3) / (d - 0.4)))
    act.append(P(aeneas(), ax, 2350 - abs(math.sin(lt * 9)) * 30, 1.25, rot=math.radians(-6)))
    return cam, act

# 28 --------------------------------------------------------------
@shot(B[27], B[28], "italy_sea", "MAP", "Aeneas's boat on the map", "-", "boat sails the dotted route to Italy; Rome's spot glints", "follow the boat, punch-in on 'Rome'", fore=False)
def s28(t, lt, d):
    path = cr([(1330, 2270), (1100, 2150), (760, 2000), (520, 1600), (520, 1200), (700, 930)])
    rome = TW(51.07) - B[27]
    u = min(ease(lt / (rome - 0.1)), 1.0)
    i = int(u * (len(path) - 1)); bx, by = path[i]
    z = 0.9 if lt < rome else 0.9 + 0.5 * ease((lt - rome) * 4)
    cam = (lerp(1000, 760, u), lerp(2000, 950, u), z, 0)
    act = [P(boat(), bx, by + bob(t, 1, 6), 0.45, rot=math.radians(4 * math.sin(t * 2)))]
    if lt > rome:
        act.append((sparkle_part(), T(760, 900) @ S(1 + 0.3 * math.sin(lt * 20)) @ T(-60, -60)))
    return cam, act

def sparkle_part():
    def d(svg):
        svg.add(sparkle(60, 60, 60)); svg.add(ink(ellipse_pts(60, 60, 50, 50, 16), w=3, closed=True, seed=3, color=GOLD))
    return part("sparkle_big", 120, 120, (60, 60), d, pad=20)

# 29 --------------------------------------------------------------
@shot(B[28], B[29], "hall", "MED", "Aeneas feasting, Priam laughing beside him", "joy", "Aeneas, alive and well, gnaws a roast leg; Priam slaps the table", "slow push-in", fore=False)
def s29(t, lt, d):
    cam = camlerp((760, 1700, 1.05, 0), (760, 1660, 1.16, 0), lt / d)
    act = flames_row(t, [450, 1000], 880, 0.25) + motes(t)
    act.append(P(aeneas(oar=False), 1020, 2150 + bob(t, 2.2, 6), 1.2))
    act += char_layers("pri", (500, 2200), 0.85, dict(expr=face(lt, [(0, "joy"), (0.7, "smug"), (1.3, "joy"), (2.0, "smug")]), armR=(-40 + 30 * abs(math.sin(lt * 6)), 90, "open"), armL=(20, 40, "fist"), head_dy=-4 * abs(math.sin(lt * 12))))
    act.append(P(food_table(), 760, 2300, 1.4))
    return cam, act

# 30 --------------------------------------------------------------
@shot(B[29], B[30], "italy_rome", "WIDE", "the seven hills of Rome", "-", "every temple vanishes in a puff", "push-in on the hills", fore=False)
def s30(t, lt, d):
    cam = camlerp((760, 1350, 0.82, 0), (760, 1300, 0.9, 0), lt / d)
    act = []
    for k in range(3):
        c = cloud_part(k); act.append(P(c, (300 + k * 450 + t * 30) % 1700 - 100, 300 + k * 120, 1.0))
    cue = TW(54.55) - B[29]
    for k in range(7):
        x = -100 + k * 250 + 80; y = 1150 + (k % 3) * 80 - 130
        ck = cue + (k % 4) * 0.05
        if ck <= lt < ck + 0.4:
            act.append(P(poof(k % 2), x, y, 0.8 + (lt - ck) * 1.2))
    return cam, act, {"set": "italy_rome" if lt < cue + 0.05 else "italy_rome_empty"}

# 31 --------------------------------------------------------------
@shot(B[30], B[31], "italy_rome", "CU", "Julius Caesar", "smug > shock", "Caesar preens, then gapes as he puffs out of existence", "push-in", blur=5, fore=False)
def s31(t, lt, d):
    cam = camlerp((760, 1500, 1.1, 0), (760, 1480, 1.22, 0), lt / d)
    gone = 0.5
    act = []
    if lt < gone + 0.1:
        act.append(P(caesar("smug" if lt < 0.25 else "shock"), 760, 2350, 2.1, rot=math.radians(-6 if lt >= 0.25 else 0)))
    if lt > gone:
        act.append(P(poof(0), 760, 1650, 1.6 + (lt - gone) * 1.5))
    return cam, act

# 32 --------------------------------------------------------------
@shot(B[31], B[32], "italy_rome", "INSERT", "three stone tablets: VENI VIDI VICI / IVLIVS / AVGVSTVS", "-", "each tablet cracks and crumbles on its word", "drift down the row", blur=5, fore=False)
def s32(t, lt, d):
    cues = [TW(55.72) - B[31], TW(56.48) - B[31], TW(57.21) - B[31]]
    words = ["VENI VIDI VICI", "IVLIVS", "AVGVSTVS"]
    ys = [1150, 1480, 1810]
    cam = camlerp((760, 1250, 1.0, 0), (760, 1700, 1.0, 0), lt / d)
    act = []
    for k, (c, w, y) in enumerate(zip(cues, words, ys)):
        if lt < c:
            act.append(P(tablet(w), 760, y, 1.5))
        elif lt < c + 0.15:
            act.append(P(tablet(w, cracked=True), 760, y + 3 * math.sin(lt * 80), 1.5))
        else:
            u = lt - c - 0.15
            act.append(P(tablet(w, half=0), 760 - 40 * u, y + 900 * u * u, 1.5, rot=-u * 1.2))
            act.append(P(tablet(w, half=1), 760 + 40 * u, y + 900 * u * u, 1.5, rot=u * 1.0))
    return cam, act

# 33 --------------------------------------------------------------
@shot(B[32], B[33], "beach", "WIDE", "Laocoön, the opened horse, a sulking Greek", "smug", "leans on his axe beside the open horse; a gull lands on its head", "slow pull-back")
def s33(t, lt, d):
    cam = camlerp((760, 1600, 1.05, 0), (760, 1520, 0.86, 0), lt / d)
    act = [P(horse(door=True), 900, 1760, 1.3)]
    act.append(P(soldier("greek", 3, "crouch"), 1250, 2150, 0.45, flip=True))
    act += char_layers("lao", (480, 2300), 0.74, dict(expr=face(lt, [(0, "smug"), (0.8, "joy"), (1.4, "smug")]), armR=(-20, 0, "grip"), propR="axe", prop_rot=20, armL=(-30, 120, "open"), lean=-4, breathe=breath(t)))
    return cam, act + gulls(t) + waves(t)

# 34 --------------------------------------------------------------
@shot(B[33], B[34], "beach", "CU", "Laocoön", "blink > smug", "a slow blink, then a satisfied smile straight to camera", "final slow push-in", blur=6)
def s34(t, lt, d):
    cam = camlerp((760, 1350, 1.15, 0), (760, 1320, 1.32, 0), lt / d)
    act = [BG(P(horse(door=True), 1150, 1760, 1.3))]
    ex = face(lt, [(0, "neutral"), (0.35, "blink"), (0.55, "smug"), (1.2, "joy"), (1.7, "smug")], blink_every=9)
    act += char_layers("lao", (700, 2450), 1.3, dict(expr=ex, armR=(-20, 40, "open"), armL=(20, 40, "open"), head_tilt=-6, breathe=breath(t, 0.6, 0.015)))
    return cam, act

assert len(SHOTS) == len(B) - 1, (len(SHOTS), len(B))
