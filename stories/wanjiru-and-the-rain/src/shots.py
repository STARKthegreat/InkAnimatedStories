"""Shot list for 'How One Song Brought Wanjiru Back From the Earth': 20 shots hung on word times."""
import json, os
import numpy as np
from finish import *
from props import *
import sets as SETS

FPS = 30
AUD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio") + os.sep
WORDS = json.load(open(AUD + "words.json"))
TOTAL = round(WORDS[-1]["e"] + 0.6, 2)       # the voice is not sped up; the video is as long as it needs to be
REF_LEN = 40.0                                # length of the reference take the shot list was first timed on
# the shot list was first timed on a reference take (words_melissa.json); TW maps any time on that take to the current take's words
_REF = json.load(open(AUD + "words_melissa.json"))
_xo = np.array([0.0] + [w["s"] for w in _REF] + [REF_LEN]); _xn = np.array([0.0] + [w["s"] for w in WORDS] + [TOTAL])
def TW(t): return float(np.interp(t, _xo, _xn))

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def camlerp(c0, c1, x): return tuple(lerp(a, b, ease(x)) for a, b in zip(c0, c1))
def P(p, x, y, s=1.0, rot=0.0, flip=False, sy=None):
    return (p, T(x, y) @ R(rot) @ S(s * (-1 if flip else 1), s if sy is None else sy) @ T(-p.pivot[0], -p.pivot[1]))
def BG(e): return (e[0], e[1], 1.0, True)
def breath(t, rate=0.9, amt=0.012): return amt * math.sin(t * rate * 2 * math.pi)
def bob(t, f=1.6, a=6, ph=0): return a * math.sin(t * f * 2 * math.pi + ph)
def snapv(lt, t0, a, b, k=10, w=16): return spring(lt, t0, a, b, k, w)
def shake(t, amt): return (amt * math.sin(t * 71), amt * math.cos(t * 53))

def face(lt, keys, blink_every=1.5, blink_off=0.4):
    """Expression from (time, expr) keys + automatic blinks."""
    e = keys[0][1]
    for k, ex in keys:
        if lt >= k: e = ex
    if e in ("neutral", "anger", "smug", "fear", "grief"):
        ph = (lt + blink_off) % blink_every
        if ph < 0.1: return "blink"
    return e

# word times -> clause boundaries (start of each clause's first word, nudged a hair earlier)
B_OLD = [0.0, 1.85, 3.35, 5.85, 7.15, 8.45, 10.75, 12.75, 14.95, 17.75, 19.95, 21.75, 24.85, 27.55, 28.95, 30.95, 32.55, 34.05, 36.85, 38.35, REF_LEN]
B = [round(TW(b), 3) for b in B_OLD[:-1]] + [TOTAL]

class Shot:
    def __init__(self, n, t0, t1, set_, kind, who, expr, action, camera, fn, blur=0, fore=True):
        self.n, self.t0, self.t1, self.set, self.kind = n, t0, t1, set_, kind
        self.who, self.expr, self.action, self.camera = who, expr, action, camera
        self.fn, self.blur, self.fore = fn, blur, fore

SHOTS = []
def shot(i, set_, kind, who, expr, action, camera, blur=0, fore=True):
    def deco(fn):
        SHOTS.append(Shot(len(SHOTS) + 1, B[i], B[i + 1], set_, kind, who, expr, action, camera, fn, blur, fore)); return fn
    return deco

# ---------------------------------------------------------------- scene constants
HX, HY = 760, 2080                # the hole in the earth (world coords)
HS = 1.1                          # hole scale
RX, RY = 210 * HS, 64 * HS
BODY_H = 498.0                    # feet-to-shoulder length of Wanjiru at scale 0.62 (see sink())

def hole_actors(scale=HS):
    hb, hf = hole("back"), hole("front")
    return (P(hb, HX, HY, scale), P(hf, HX, HY, scale))

def sink_entry(f, expr="fear", arms=None, s=0.62, extra=None):
    """Wanjiru sinking into the hole: f = fraction of her body (feet->shoulder) hidden below the front lip."""
    feet_y = HY + RY * (210 * 0 + 1.0) + 8 + f * BODY_H * (s / 0.62)
    arms = arms or dict(armR=(-150, 20, "open"), armL=(150, 20, "open"))
    pose = dict(expr=expr, **arms)
    if extra: pose.update(extra)
    return ("SINK", char_layers("wan", (HX, feet_y), s, pose), (HX, HY), RX, RY)

VPOS = [(290, 2240, "sing", 0), (1240, 2230, "clap", 3), (90, 2330, "sing", 1), (1420, 2320, "sing", 5), (470, 2350, "clap", 2), (1050, 2350, "sing", 4)]
def crowd(t, pose=None, n=4, s=1.25, dy=0, order=None, weep_phase=0):
    out = []
    for k, (x, y, po, var) in enumerate(VPOS[:n]):
        out.append(P(villager(var, pose or po), x, y + dy + bob(t, 1.9, 7, k * 1.3), s))
    return out

def vultures(t, n=3, y0=520):
    out = []
    for k in range(n):
        x = (200 + k * 420 + t * (46 + k * 18)) % 1800 - 150
        out.append(P(vulture(int(t * 7 + k) % 3), x, y0 + k * 130 + bob(t, 0.25, 26, k), 0.8 - k * 0.1) + (0.4,))
    return out

def motes(t, n=14, area=(0, 1500, 1500, 2400)):
    out = []; rng = np.random.default_rng(5)
    for k in range(n):
        x0, y0 = rng.uniform(area[0], area[2]), rng.uniform(area[1], area[3]); sp = rng.uniform(14, 40)
        out.append(P(mote_part(), x0 + 40 * math.sin(t * 0.8 + k), y0 - (t * sp) % 900, 1.0))
    return out

def mote_part():
    def d(svg): svg.add(fillp(ellipse_pts(8, 8, 5, 5, 8), CREAM, 0.9), ink(ellipse_pts(8, 8, 5, 5, 8), w=1.6, closed=True, seed=3, color=FINE, op=0.5))
    return part("mote", 16, 16, (8, 8), d, pad=8)

def chant_rings(t, x, y, t0, n=3):
    out = []
    for k in range(n):
        u = ((t - t0) * 1.1 + k / n) % 1.0
        out.append(P(ring("chant", k % 3), x, y - u * 120, 1.5 + u * 2.0) + (1.0,))
    return out

# 1 -------------------------------------------------------------------------
@shot(0, "village_dry", "WIDE", "Wanjiru waist-deep in the earth, villagers around her", "fear", "arms up, sinking slowly while the ring of villagers sings and claps", "push-in from wide")
def s1(t, lt, d):
    cam = camlerp((760, 1800, 0.84, 0), (760, 1720, 1.0, 0), lt / d)
    hb, hf = hole_actors()
    f = lerp(0.42, 0.55, ease(lt / d))
    act = [hb, sink_entry(f, face(lt, [(0, "fear"), (0.8, "shock")], 9), dict(armR=(-155 + 6 * math.sin(lt * 9), 20, "open"), armL=(155 - 6 * math.sin(lt * 9), 20, "open"))), hf]
    act += crowd(t) + vultures(t)
    act.append(P(dust_puff(int(t * 6) % 3), HX - 150 + bob(t, 1, 14), HY + 60, 0.8))
    return cam, act

# 2 -------------------------------------------------------------------------
@shot(1, "village_dry", "MED", "villagers singing; her mother among them, weeping", "joy / grief", "villagers clap and sing; the mother holds her face and rocks", "drift along the crowd", blur=0)
def s2(t, lt, d):
    cam = camlerp((520, 1950, 1.18, 0), (780, 1950, 1.28, 0), lt / d)
    act = [P(villager(1, "sing"), 200, 2300 + bob(t, 2.0, 8, 1), 1.5), P(villager(3, "clap"), 1060, 2280 + bob(t, 2.2, 8, 2), 1.5), P(villager(5, "sing"), 1330, 2310 + bob(t, 1.9, 8, 3), 1.5)]
    act += char_layers("mum", (640, 2330), 0.7, dict(expr=face(lt, [(0, "grief"), (0.8, "shock"), (1.2, "grief")], 9), armR=(-60 + 8 * math.sin(lt * 7), 100, "open"), armL=(30, 60, "open"), head_tilt=4 * math.sin(lt * 5), breathe=breath(t, 1.4, 0.02)))
    return cam, act + vultures(t)

# 3 -------------------------------------------------------------------------
@shot(2, "village_dry", "CU", "Wanjiru", "fear > grief > resigned", "her face; she blinks and breathes while the village sings behind", "slow push-in", blur=5)
def s3(t, lt, d):
    cam = camlerp((700, 1060, 1.55, 0), (700, 1010, 1.85, 0), lt / d)
    act = [BG(e) for e in crowd(t, n=4, s=1.5, dy=-200)]
    ex = face(lt, [(0, "fear"), (0.7, "grief"), (1.5, "neutral"), (2.1, "grief")], 1.3)
    act += char_layers("wan", (700, 2480), 1.5, dict(expr=ex, armR=(-5, 20, "open"), armL=(5, 20, "open"), breathe=breath(t, 0.9, 0.012), head_tilt=3 * math.sin(lt * 2.5)))
    return cam, act

# 4 -------------------------------------------------------------------------
@shot(3, "riverbed", "WIDE", "the dry riverbed; vultures", "-", "dust devils drift over the cracked bed while vultures circle", "slow drift right")
def s4(t, lt, d):
    cam = camlerp((700, 1600, 0.88, 0), (860, 1560, 0.94, 0), lt / d)
    act = vultures(t, 3, 470)
    for k in range(3):
        act.append(P(dust_puff(int(t * 5 + k) % 3), 300 + k * 430 + (t * 40) % 200, 1720 + k * 120, 1.1 + 0.2 * k, ))
    return cam, act

# 5 -------------------------------------------------------------------------
@shot(4, "riverbed", "INSERT", "cattle skeleton and a landing vulture", "-", "a vulture hops down beside the bleached ribs", "push-in on the skull", blur=0)
def s5(t, lt, d):
    cam = camlerp((1000, 2140, 1.4, 0), (1120, 2110, 1.6, 0)  , lt / d)
    act = [P(cattle_bones(), 700, 2230, 2.0)]
    u = ease(lt / 0.5)
    act.append(P(vulture(int(t * 8) % 3), lerp(1500, 1040, u), lerp(1500, 2090, u * u), 1.4))
    act.append(P(dust_puff(int(t * 5) % 3), 1040, 2200, 1.0))
    return cam, act

# 6 -------------------------------------------------------------------------
@shot(5, "village_dry", "CU", "the Elder", "smug > stern", "leans on his staff and speaks, giant brows working", "punch-in on 'sacrifice'", blur=5)
def s6(t, lt, d):
    sac = TW(10.1) - B[5]
    z = 1.05 + 0.12 * ease(lt / d) + (0.05 if 0 < lt - sac < 0.12 else 0)
    cam = (700, 1330, z, 0)
    act = [BG(P(villager(2, "stand"), 1180, 2350, 1.4)), BG(P(villager(1, "stand"), 260, 2380, 1.4))]
    ex = face(lt, [(0, "smug"), (0.6, "anger"), (sac - 0.1, "anger"), (sac + 0.5, "neutral")], 1.4)
    act += char_layers("eld", (700, 2540), 1.55, dict(expr=ex, armR=(-8, 70, "grip"), propR="whisk", prop_rot=-75, armL=(15, 40, "open"), head_tilt=-4 + 3 * math.sin(lt * 4), breathe=breath(t, 0.8, 0.012)))
    return cam, act

# 7 -------------------------------------------------------------------------
@shot(6, "village_dry", "MED", "her mother and Wanjiru", "grief / resigned", "the mother nods through tears, then turns away; Wanjiru watches her", "slow push-in on both")
def s7(t, lt, d):
    cam = camlerp((760, 1900, 1.1, 0), (780, 1850, 1.25, 0), lt / d)
    nod = 2.5 * math.sin(lt * 3.2) if lt < 1.4 else 0
    act = char_layers("wan", (1060, 2330), 0.78, dict(expr=face(lt, [(0, "neutral"), (1.1, "grief")], 1.2), armR=(-5, 30, "open"), armL=(5, 30, "open"), breathe=breath(t, 0.9, 0.012)), flipx=True)
    act += char_layers("mum", (540, 2360), 0.82, dict(expr=face(lt, [(0, "grief"), (1.4, "grief")], 9), armR=(-45, 100, "open"), armL=(30, 60, "open"), head_tilt=-6 + nod * 3, head_dy=nod, breathe=breath(t, 1.4, 0.02)))
    return cam, act + vultures(t)

# 8 -------------------------------------------------------------------------
@shot(7, "village_dry", "WIDE", "Wanjiru walks out; cracks spread and the earth opens", "neutral", "she walks to the middle; cracks race across the ground; the pit yawns open", "drift right with her")
def s8(t, lt, d):
    cam = camlerp((600, 1850, 0.9, 0), (780, 1830, 1.0, 0), lt / d)
    opens = TW(14.2) - B[7]
    x = lerp(400, HX, ease(lt / (opens + 0.2)))
    act = []
    stage = min(3, int(lt / (d / 3.4)))
    act.append(P(crackset(stage), HX, HY + 20, 1.5) + (1.0,))
    if lt > opens - 0.1:
        u = ease((lt - opens + 0.1) / 0.6)
        hb, hf = hole("back"), hole("front")
        act += [P(hb, HX, HY, HS * u), P(hf, HX, HY, HS * u)]
    walking = lt < opens + 0.15
    act += char_layers("wan", (x, 2250), 0.62, dict(expr=face(lt, [(0, "neutral"), (1.4, "fear")], 1.3), armR=(-8 + 10 * math.sin(lt * 8), 30, "open"), armL=(8 - 10 * math.sin(lt * 8), 30, "open"),
                                                  walk=(lt * 8.0 if walking else None)))
    act += crowd(t, n=4, s=1.15) + vultures(t)
    return cam, act

# 9 -------------------------------------------------------------------------
@shot(8, "village_dry", "MED", "Wanjiru sinks to her knees, her waist, her shoulders", "fear > shock", "the earth takes her in three beats while the village sings", "push-in as she sinks")
def s9(t, lt, d):
    cam = camlerp((760, 1950, 1.02, 0), (760, 1830, 1.4, 0), lt / d)
    f = float(np.interp(t, [B[8], TW(15.8), TW(16.4), TW(17.2), B[9]], [0.0, 0.28, 0.52, 0.84, 0.92]))
    hb, hf = hole_actors()
    ex = face(lt, [(0, "fear"), (0.9, "shock"), (2.0, "fear")], 9)
    act = [hb, sink_entry(f, ex, dict(armR=(lerp(-40, -155, ease(lt / 1.4)), 20, "open"), armL=(lerp(40, 155, ease(lt / 1.4)), 20, "open"))), hf]
    for k, tt in enumerate([TW(15.8), TW(16.4), TW(17.2)]):
        if 0 < t - tt < 0.35: act.append(P(dust_puff(k), HX + (k - 1) * 90, HY + 40, 0.9 + (t - tt)))
    act += crowd(t, n=2, s=1.3, dy=40)
    return cam, act

# 10 ------------------------------------------------------------------------
@shot(9, "village_dry", "INSERT", "first raindrops hitting the dust", "-", "one drop, then more; each lands in a crown of dust and a ring", "slow push-in on the ground", blur=3)
def s10(t, lt, d):
    cam = camlerp((760, 2200, 1.5, 0), (760, 2170, 1.7, 0), lt / d)
    act = []
    drops = [(17.95, 700, 2200), (18.25, 880, 2160), (18.5, 600, 2260), (18.7, 960, 2230), (18.85, 760, 2300), (19.0, 560, 2190), (19.1, 1010, 2290), (19.25, 820, 2210),
             (19.35, 660, 2150), (19.45, 930, 2320), (19.55, 740, 2250), (19.65, 1040, 2190), (19.75, 600, 2320), (19.85, 860, 2270)]
    drops = [(TW(tt), x, y) for tt, x, y in drops]
    for tt, x, y in drops:
        if t >= tt:
            k = int((t - tt) * 8)
            act.append(P(mud_splash_dot(), x, y, 1.6))
            if k < 3: act.append(P(drop_splash(k), x, y, 2.6))
    return cam, act, {"dim": ease((lt - 0.4) / 1.6) * 0.45}

def mud_splash_dot():
    def d(svg): svg.add(fillp(ellipse_pts(30, 12, 28, 9, 12), GOLD_D), ink(ellipse_pts(30, 12, 28, 9, 12), w=2.4, closed=True, seed=9, color=INK, op=0.6))
    return part("wet_dot", 60, 24, (30, 12), d, pad=10)

# 11 ------------------------------------------------------------------------
@shot(10, "village_storm", "WIDE", "the village in the storm: singing turns to weeping", "grief", "rain sheets down; lightning flashes; villagers cover their faces", "slow push-in", fore=True)
def s11(t, lt, d):
    cam = camlerp((760, 1850, 0.92, 0), (760, 1780, 1.04, 0), lt / d)
    hb, hf = hole_actors()
    act = [hb, sink_entry(0.9, "grief", dict(armR=(-20, 20, "open"), armL=(20, 20, "open"))), hf]
    act += crowd(t, pose="weep", n=4, s=1.3)
    f0 = TW(20.9)
    flash = 1.0 if f0 <= t < f0 + 0.1 else (0.5 if f0 + 0.1 <= t < f0 + 0.18 else 0.0)
    if f0 - 0.1 <= t < f0 + 0.4: act.append(P(lightning(0), 1150, 700, 2.2) + (0.5,))
    return cam, act, {"rain": 1.0, "flash": flash}

# 12 ------------------------------------------------------------------------
@shot(11, "village_storm", "CU", "the Warrior, the hole and the villagers blurred behind him", "grim > anger > grief", "rain streams down his face; his jaw works; he is the only one not singing", "slow push-in, rain in foreground", blur=5)
def s12(t, lt, d):
    cam = camlerp((700, 1360, 1.0, 0), (700, 1300, 1.2, 0), lt / d)
    act = [BG(e) for e in crowd(t, pose="weep", n=4, s=1.5, dy=-160)]
    ex = face(lt, [(0, "neutral"), (0.6, "grief"), (1.5, "anger"), (2.4, "grief")], 2.2)
    act += char_layers("war", (700, 2560), 1.3, dict(expr=ex, armR=(-3, 20, "fist"), armL=(3, 20, "fist"), breathe=breath(t, 1.2, 0.02), head_tilt=2 * math.sin(lt * 3)))
    return cam, act, {"rain": 1.0}

# 13 ------------------------------------------------------------------------
@shot(12, "village_storm", "WIDE", "the Warrior at the pit, arms raised, chanting", "anger / joy (chanting)", "arms up in the rain; rings of sound pulse out from his mouth; villagers kneel", "orbit-drift around him")
def s13(t, lt, d):
    cam = camlerp((960, 1800, 0.96, 0), (580, 1780, 1.06, 0), lt / d)
    hb, hf = hole_actors(0.8)
    hb = P(hole("back"), HX, HY + 60, 0.8); hf = P(hole("front"), HX, HY + 60, 0.8)
    act = [hb, hf]
    act += chant_rings(t, HX, 1420, B[12] + 0.3)
    act += [P(villager(k, "weep"), x, y + bob(t, 1.2, 4, k), 1.2) for k, (x, y) in enumerate([(190, 2250), (390, 2340), (1130, 2340), (1330, 2250)])]
    rise = snapv(lt, 0.2, 20, -150)
    ex = face(lt, [(0, "anger"), (0.6, "joy"), (1.4, "anger"), (2.0, "joy")], 9)
    act += char_layers("war", (HX, 2250), 0.78, dict(expr=ex, armR=(rise, 20, "open"), armL=(-rise, 20, "open"), head_tilt=-6 + 3 * math.sin(lt * 7), breathe=breath(t, 1.6, 0.025)))
    return cam, act, {"rain": 1.0}

# 14 ------------------------------------------------------------------------
@shot(13, "village_storm", "INSERT", "hands, then Wanjiru's head, rising out of the pit", "shock > joy", "two hands break the surface; she pulls herself up; mud sheets off her", "slow push-in, tilt up", blur=0)
def s14(t, lt, d):
    cam = camlerp((760, 2240, 1.5, 0), (760, 2060, 1.6, 0), lt / d)
    f = lerp(1.6, 1.05, ease(lt / (d * 0.85)))
    hb, hf = hole_actors()
    ex = face(lt, [(0, "shock"), (0.9, "shock"), (1.2, "joy")], 9)
    act = [hb, sink_entry(f, ex, dict(armR=(-165, 20, "open"), armL=(165, 20, "open"))), hf]
    for k in range(5):
        if (lt * 4 + k * 0.2) % 1 < 0.5: act.append(P(mud_splash(), HX - 160 + k * 80, HY + 50, 0.8))
    return cam, act, {"rain": 0.8}

# 15 ------------------------------------------------------------------------
@shot(14, "village_storm", "MED", "Wanjiru climbs out; the Warrior and her mother react", "shock > joy", "she steps out of the pit; the Warrior lowers his arms; the mother's hands fly to her mouth", "push-in", fore=True)
def s15(t, lt, d):
    cam = camlerp((780, 1930, 1.0, 0), (780, 1860, 1.18, 0), lt / d)
    f = lerp(1.0, 0.0, ease(lt / 1.2))
    hb, hf = hole_actors()
    ex = face(lt, [(0, "shock"), (0.9, "joy")], 9)
    arms = dict(armR=(lerp(-160, -20, ease(lt / 1.2)), 20, "open"), armL=(lerp(160, 20, ease(lt / 1.2)), 20, "open"))
    act = [hb]
    if f > 0.01:
        act.append(sink_entry(f, ex, arms))
    else:
        act += char_layers("wan", (HX, HY + RY + 8), 0.62, dict(expr=ex, **arms, breathe=breath(t, 1.4, 0.02)))
    act.append(hf)
    act += char_layers("war", (300, 2280), 0.78, dict(expr=face(lt, [(0, "shock"), (0.8, "joy")], 9), armR=(snapv(lt, 0.3, -150, -20), 20, "open"), armL=(snapv(lt, 0.3, 150, 20), 20, "open"), lean=snapv(lt, 0.3, -6, 0)))
    act += char_layers("mum", (1260, 2330), 0.72, dict(expr=face(lt, [(0, "grief"), (0.5, "shock"), (1.2, "joy")], 9), armR=(snapv(lt, 0.5, -20, -100), 120, "open"), armL=(20, 60, "open"), breathe=breath(t, 1.4, 0.02)), flipx=True)
    return cam, act, {"rain": 0.55}

# 16 ------------------------------------------------------------------------
@shot(15, "village_storm", "CU", "the Warrior turns; the Elder behind him recoils", "anger", "he swings to face the crowd, brows down, nostrils flared; the Elder flinches behind him", "punch-in as he turns", blur=5)
def s16(t, lt, d):
    cam = camlerp((700, 1320, 1.05, 0), (700, 1290, 1.3, 0), lt / d)
    turn = 0.4
    act = [BG(P(villager(2, "stand"), 1180, 2350, 1.4))]
    act += [BG(e) for e in char_layers("eld", (1180, 2420), 1.0, dict(expr=face(lt, [(0, "neutral"), (turn + 0.3, "shock")], 9), armR=(-8, 70, "grip"), propR="whisk", prop_rot=-75, lean=snapv(lt, turn + 0.3, 0, 8)), flipx=True)]
    ex = face(lt, [(0, "neutral"), (turn, "anger")], 9)
    act += char_layers("war", (620, 2560), 1.3, dict(expr=ex, armR=(-3, 20, "fist"), armL=(3, 20, "fist"), head_tilt=snapv(lt, turn, 8, -4), head_dx=snapv(lt, turn, 40, 0), breathe=breath(t, 2.0, 0.025)))
    return cam, act, {"rain": 0.45}

# 17 ------------------------------------------------------------------------
@shot(16, "village_storm", "MED", "the Warrior jabs a finger at the Elder", "anger / shock", "he stabs a finger at the Elder, who staggers back; the villagers shrink", "push-in on the Elder's recoil", fore=True)
def s17(t, lt, d):
    cam = camlerp((760, 1930, 1.05, 0), (840, 1880, 1.22, 0), lt / d)
    hit = TW(33.3) - B[16]
    act = [P(villager(1, "weep"), 1350, 2300 + bob(t, 1.4, 4), 1.15), P(villager(3, "weep"), 150, 2310 + bob(t, 1.4, 4, 1), 1.15)]
    jab = snapv(lt, hit - 0.15, -50, -18)
    act += char_layers("war", (460, 2330), 0.85, dict(expr=face(lt, [(0, "anger")], 9), armR=(jab, 20, "point"), armL=(10, 40, "fist"), lean=snapv(lt, hit - 0.15, -2, 5), breathe=breath(t, 2.0, 0.02)))
    rec = snapv(lt, hit, 0, 12)
    act += char_layers("eld", (1010 + snapv(lt, hit, 0, 60), 2380), 0.95, dict(expr=face(lt, [(0, "neutral"), (hit - 0.1, "shock")], 9), armR=(-8, 70, "grip"), propR="whisk", prop_rot=-75 + rec, armL=(snapv(lt, hit, 15, 120), 40, "open"), lean=rec), flipx=True)
    return cam, act, {"rain": 0.35}

# 18 ------------------------------------------------------------------------
@shot(17, "village_green", "WIDE", "the Warrior pays the bride price to the Elder while Wanjiru looks on", "smug / sour / joy", "goats and a calabash change hands; the Elder counts, the Warrior winces; Wanjiru grins", "drift left to right")
def s18(t, lt, d):
    cam = camlerp((520, 1900, 0.92, 0), (860, 1880, 1.0, 0), lt / d)
    act = []
    for k in range(2):
        gx = lerp(200 - k * 170, 700 - k * 150, ease(lt / 1.6))
        act.append(P(goat(), gx, 2370 + bob(t, 2.6, 6, k * 1.7), 1.25))
    act += char_layers("war", (560, 2270), 0.78, dict(expr=face(lt, [(0, "neutral"), (0.8, "anger"), (1.8, "grief")], 1.6), armR=(-30, 80, "grip"), propR="calabash", prop_rot=0, armL=(10, 30, "open"), head_tilt=-5, lean=3))
    act += char_layers("eld", (1000, 2320), 0.9, dict(expr=face(lt, [(0, "smug"), (1.2, "joy"), (2.0, "smug")], 9), armR=(-30 + 12 * math.sin(lt * 5), 80, "open"), armL=(10 + 8 * math.sin(lt * 5), 80, "open"), head_tilt=-4), flipx=True)
    act += char_layers("wan", (1280, 2300), 0.7, dict(expr=face(lt, [(0, "smug"), (1.0, "joy"), (2.0, "smug")], 9), armR=(-12, 30, "open"), armL=(10, 30, "open")), flipx=True)
    act += motes(t, 10)
    return cam, act

# 19 ------------------------------------------------------------------------
@shot(18, "village_dry", "MED", "memory: the village singing to give her away", "joy / grief", "villagers sing and clap in the dust as Wanjiru stands among them; push-in", "slow push-in")
def s19(t, lt, d):
    cam = camlerp((760, 1980, 1.1, 0), (760, 1930, 1.3, 0), lt / d)
    act = [P(villager(k, "sing"), x, 2330 + bob(t, 2.0, 8, k), 1.4) for k, x in enumerate([190, 420, 1110, 1340])]
    act += char_layers("wan", (760, 2330), 0.75, dict(expr="grief", armR=(-5, 30, "open"), armL=(5, 30, "open"), breathe=breath(t, 1.0, 0.012)))
    act += char_layers("eld", (1500, 2330), 0.7, dict(expr="joy", armR=(-120, 40, "open"), armL=(120, 40, "open")), flipx=True)
    return cam, act + vultures(t)

# 20 ------------------------------------------------------------------------
@shot(19, "village_green", "CU", "the Warrior and Wanjiru, together at last", "joy / smug", "they stand shoulder to shoulder; he sings, she smiles; slow blink; end", "final slow push-in", blur=6)
def s20(t, lt, d):
    cam = camlerp((700, 1290, 1.05, 0), (700, 1250, 1.28, 0), lt / d)
    act = [BG(e) for e in motes(t, 12, (0, 1400, 1500, 2300))]
    act += char_layers("war", (470, 2570), 1.2, dict(expr=face(lt, [(0, "joy"), (0.9, "smug"), (1.3, "joy")], 9), armR=(-5, 20, "open"), armL=(5, 20, "open"), head_tilt=-5, breathe=breath(t, 0.8, 0.015)))
    ex = face(lt, [(0, "smug"), (0.5, "joy"), (1.1, "blink"), (1.25, "smug")], 9)
    act += char_layers("wan", (940, 2600), 1.4, dict(expr=ex, armR=(-5, 20, "open"), armL=(5, 20, "open"), head_tilt=5, breathe=breath(t, 0.8, 0.012)), flipx=True)
    return cam, act

assert len(SHOTS) == len(B) - 1, (len(SHOTS), len(B))
