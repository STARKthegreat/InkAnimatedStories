"""Shot list for 'The Emu War (1932)': 21 shots hung on the word times of the Arkadius take (88.1 s), 90 s total."""
import json, os
import numpy as np
from finish import *
from props import prop_part
import sets as SETS
from walk import walk_figure, emu_figure

FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, "..", "audio") + os.sep
WORDS = json.load(open(AUD + "words.json"))
TOTAL = 90.0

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
    e = keys[0][1]
    for k, ex in keys:
        if lt >= k: e = ex
    if e in ("neutral", "anger", "smug", "fear", "grief"):
        if (lt + blink_off) % blink_every < 0.1: return "blink"
    return e

def wt(i):
    """start time of word i (seconds)."""
    return WORDS[i]["s"]

# clause boundaries from the word indices (see docs/script.txt)
B = [0.0, wt(10), wt(16), wt(30), wt(43), wt(51), wt(62), wt(74), wt(89), wt(104), wt(120), wt(134), wt(147), wt(158), wt(181), wt(187),
     wt(203), wt(211), wt(224), wt(236), wt(243), wt(257), TOTAL]
B = [round(b, 3) for b in B]
N = len(B) - 1

SHOTS = []
class Shot:
    def __init__(self, n, t0, t1, set_, kind, who, expr, action, camera, fn, blur=0, fore=True, fx=None):
        self.n, self.t0, self.t1, self.set, self.kind = n, t0, t1, set_, kind
        self.who, self.expr, self.action, self.camera = who, expr, action, camera
        self.fn, self.blur, self.fore, self.fx = fn, blur, fore, fx or {}

def shot(i, set_, kind, who, expr, action, camera, blur=0, fore=True, fx=None):
    def deco(fn):
        SHOTS.append(Shot(len(SHOTS) + 1, B[i], B[i + 1], set_, kind, who, expr, action, camera, fn, blur, fore, fx)); return fn
    return deco

def figure(t, who, root, scale=1.0, pose=None, flipx=False, walk=0.0):
    """Soldier or farmer with separate legs that swing from the hips (walk = swing amplitude in radians)."""
    return walk_figure(who, root, scale, pose, flipx, phase=t * 6.0, amp=walk)

def peck(t, n=0):
    """Neck angle for feeding: head goes from raised to down in the wheat (radians)."""
    return 2.3 * (0.5 + 0.5 * math.sin(t * 3.0 + n))

def emu_at(t, x, y, s=0.5, flip=False, n=0, walk=True, neck=0.0):
    x = x + 4 * math.sin(t * 1.3 + n); y = y + bob(t, 1.5, 6, n)
    return [(p, M, 1.0) for p, M in emu_figure(x, y, s, flip, phase=t * 6.0 + n * 1.7, amp=0.32 if walk else 0.0, neck=neck)]

def emu_back(t, x, y, s=0.5, flip=False, n=0):
    y = y + bob(t, 1.2, 5, n)
    return [(p, M, 0.45) for p, M in emu_figure(x, y, s * 0.7, flip, phase=t * 6.0 + n, amp=0.3)]

def dust(t, x, y, s=1.0, k=0):
    return P(prop_part("crate") if False else _dust_part(k), x, y, s)

_dust_cache = {}
def _dust_part(k):
    from rig import part
    if k not in _dust_cache:
        def d(svg):
            rng = np.random.default_rng(900 + k)
            for j in range(7):
                c = ellipse_pts(rng.uniform(-70, 70), rng.uniform(-20, 20), rng.uniform(26, 46), rng.uniform(18, 30), 12, seed=j, lump=0.1)
                svg.add(fillp(jitter_poly(c, 900 + j + k * 9, 1.2), CREAM_D, 0.6))
        _dust_cache[k] = part("dust_%d" % k, 220, 140, (0, 0), d, pad=40)
    return _dust_cache[k]

def flash(t, x, y, s=1.0):
    from rig import part
    def d(svg):
        pts = [(0, -40), (30, -12), (90, -18), (40, 4), (70, 36), (20, 14), (-20, 36), (6, 6), (-40, -6)]
        svg.add(fillp(np.array(pts), GOLD_L), ink(pts + [pts[0]], w=3, seed=77, color=INK, closed=False))
    return P(part("flash", 200, 120, (0, 0), d, pad=40), x, y, s)

def crowd_walk(t, n=0):
    return []

# ---------------------------------------------------------------- shots
# 1: opening. The Major at the gun in the wheat.
@shot(0, "wheat", "WIDE", "the Major sets up a Lewis gun in the wheat", "neutral", "he crouches behind the gun and settles it on its bipod", "slow push-in from the wide")
def s1(t, lt, d):
    cam = camlerp((760, 1500, 0.9, 0), (760, 1560, 1.0, 0), lt / d)
    gun = prop_part("lewis")
    act = [P(gun, 700, 2080, 1.05)]
    act += figure(t, "maj", (560, 2230), 0.72, dict(expr=face(lt, [(0, "neutral"), (1.8, "smug")], 2.5), armR=(-40, 50, "grip"), armL=(20, 60, "open"), breathe=breath(t)))
    return cam, act

# 2: the enemy is birds. An emu rises out of the wheat and looks straight at us.
@shot(1, "wheat", "INSERT", "an emu rising out of the wheat", "-", "its head pops up from the crop and turns to look", "push-in on its head")
def s2(t, lt, d):
    cam = camlerp((760, 1260, 1.25, 0), (760, 1200, 1.45, 0), lt / d)
    rise = snapv(lt, 0.1, 0, 220)
    act = [emu_at(t, 700, 1500 + 200 - rise, 0.9, n=1, walk=False)]
    return cam, act

# 3: 1932 and the Depression. The farmer, sun-creased, looks over his ruined field.
@shot(2, "farm", "MED", "the veteran farmer looks over his crop", "grief", "he shades his eyes and looks across the wheat", "slow drift right")
def s3(t, lt, d):
    cam = camlerp((600, 1600, 1.0, 0), (760, 1600, 1.05, 0), lt / d)
    act = figure(t, "far", (560, 2300), 1.05, dict(expr=face(lt, [(0, "neutral"), (2.0, "grief")], 2.2), armR=(-130, 40, "open"), armL=(10, 30, "open"), breathe=breath(t)))
    return cam, act

# 4: veterans on marginal land. Close on the farmer's face.
@shot(3, "farm", "CU", "the farmer's weathered face", "grief", "he sighs and the lines in his face deepen", "push-in", blur=5)
def s4(t, lt, d):
    cam = camlerp((700, 1420, 1.45, 0), (700, 1350, 1.75, 0), lt / d)
    act = figure(t, "far", (700, 2600), 1.45, dict(expr=face(lt, [(0, "grief"), (1.0, "anger")], 1.4), armR=(-70 * ease(lt / d), 60, "fist"), armL=(6, 20, "open"), breathe=breath(t, 0.8, 0.015)))
    return cam, act

# 5: thousands of emus. A flock crosses the wheat.
@shot(4, "wheat", "WIDE", "a flock of emus crosses the wheat", "-", "the birds stride across the field, tall and unbothered", "drift left with the flock")
def s5(t, lt, d):
    cam = camlerp((960, 1600, 0.9, 0), (560, 1600, 0.92, 0), lt / d)
    act = [emu_at(t, lerp(1300, 200, lt / d) + k * 240, 2020 - (k % 2) * 90, 0.62, flip=True, n=k) for k in range(3)]
    act += [emu_back(t, lerp(1400, 300, lt / d) + k * 200, 1820, 0.5, n=k + 4) for k in range(2)]
    return cam, act

# 6: the farmers ask for help. The Major and the farmer face each other.
@shot(5, "farm", "MED", "the farmer asks the Major for help", "neutral / grief", "the farmer points at the field; the Major listens", "slow push-in on the pair")
def s6(t, lt, d):
    cam = camlerp((760, 1600, 1.0, 0), (760, 1560, 1.12, 0), lt / d)
    act = figure(t, "maj", (420, 2360), 1.0, dict(expr=face(lt, [(0, "neutral"), (2.0, "smug")], 2.2), armR=(-30, 30, "open"), armL=(10, 30, "open"), breathe=breath(t)), flipx=True)
    act += figure(t, "far", (1020, 2360), 1.0, dict(expr=face(lt, [(0, "grief")], 2.2), armR=(-130, 40, "point"), armL=(10, 30, "open"), breathe=breath(t)))
    return cam, act

# 7: the orders are simple. Close on the Major: smug, a little foolish.
@shot(6, "farm", "CU", "the Major", "smug", "he taps the orders, pleased and unbothered", "punch-in", blur=5)
def s7(t, lt, d):
    cam = camlerp((700, 1340, 1.25, 0), (700, 1300, 1.35, 0), lt / d)
    act = figure(t, "maj", (700, 2620), 1.5, dict(expr=face(lt, [(0, "smug"), (1.5, "joy")], 2.0), armR=(-12, 30, "fist"), armL=(12, 30, "open"), head_tilt=-4 + 2 * math.sin(lt * 2), breathe=breath(t, 0.7, 0.012)))
    return cam, act

# 8: one major, two Lewis guns, ten thousand rounds. An insert on the gun and the crate.
@shot(7, "farm", "INSERT", "the Lewis gun and the ammunition crate", "-", "the camera slides from the gun to the crate", "slide across the two props")
def s8(t, lt, d):
    cam = camlerp((560, 1980, 1.5, 0), (900, 1980, 1.5, 0), lt / d)
    act = [P(prop_part("lewis"), 560, 2060, 1.4), P(prop_part("crate"), 1020, 2110, 1.4)]
    return cam, act

# 9: the guns open fire. Muzzle flash and the emus scatter.
@shot(8, "wheat", "WIDE", "the guns open fire on the wheat", "-", "the gun flashes; the emus break and scatter", "quick whip-pan on the flash")
def s9(t, lt, d):
    cam = camlerp((760, 1560, 1.0, 0), (760, 1600, 1.05, 0), lt / d)
    act = [P(prop_part("lewis"), 480, 2080, 1.45)]
    act.append(flash(t, 660, 2040, 1.2 + 0.2 * math.sin(lt * 30)) if int(lt * 12) % 2 == 0 else None)
    act = [a for a in act if a]
    act += [emu_at(t, 1000 + lt * 180, 2060 - lt * 80 - (k % 2) * 60, 0.62, n=k) for k in range(4)]
    return cam, act, {"flash": 0.6 if int(lt * 12) % 3 == 0 else 0.0}

# 10: they wander away, the soldiers chase. The Major runs after them.
@shot(9, "wheat", "MED", "the Major chases the emus through the wheat", "anger", "he runs, the wheat flattening under his boots", "tracking shot following him")
def s10(t, lt, d):
    cam = camlerp((700, 1620, 1.0, 0), (860, 1620, 1.0, 0), lt / d)
    act = [emu_at(t, 1100 - lt * 120, 2060, 0.55, flip=True, n=2), emu_back(t, 1200 - lt * 120, 1900, 0.45, n=4)]
    act += figure(t, "maj", (560 + lt * 110, 2250), 0.9, dict(expr=face(lt, [(0, "anger")], 1.2), armR=(-30 + 50 * math.sin(lt * 9), 80, "fist"), armL=(30 - 50 * math.sin(lt * 9), 80, "open"), lean=10, breathe=breath(t, 2.4, 0.02)), walk=0.45)
    return cam, act

# 11: week after week. Dust from the gun, rounds spent.
@shot(10, "wheat", "INSERT", "dust rising from the spent rounds", "-", "dust puffs up over the field again and again", "slow push-in on the dust")
def s11(t, lt, d):
    cam = camlerp((760, 1800, 1.2, 0), (760, 1760, 1.35, 0), lt / d)
    act = []
    for k in range(4):
        ph = (lt * 0.7 + k * 0.25) % 1.0
        act.append(P(_dust_part(k), 360 + k * 220 + 50 * math.sin(lt * 2.0 + k), 2080 - 260 * ph, 1.2 + 0.7 * ph + 0.1 * math.sin(lt * 4 + k)))
    return cam, act

# 12: the emus keep moving, feeding as they go.
@shot(11, "wheat", "WIDE", "the emus feed across the field", "-", "the birds bob their heads and eat the crop", "slow drift")
def s12(t, lt, d):
    cam = camlerp((600, 1600, 0.94, 0), (900, 1600, 0.96, 0), lt / d)
    act = [emu_at(t, 300 + k * 320, 2000 + (k % 2) * 80 + 6 * math.sin(lt * 5 + k), 0.6, flip=(k % 2 == 0), n=k, neck=peck(t, k)) for k in range(3)]
    return cam, act

# 13: prices collapsed. The farmer's grief.
@shot(12, "farm", "CU", "the farmer", "grief", "he looks down at the broken crop in his hands", "slow push-in", blur=5)
def s13(t, lt, d):
    cam = camlerp((700, 1420, 1.5, 0), (700, 1370, 1.75, 0), lt / d)
    act = figure(t, "far", (700, 2600), 1.45, dict(expr=face(lt, [(0, "anger"), (1.8, "smug")], 1.5), armR=(-80, 60, "fist"), armL=(-10, 60, "open"), breathe=breath(t, 0.8, 0.015)))
    return cam, act

# 14: the wheat falls. The farms are lost, and the farmers lose more each week.
@shot(13, "farm", "WIDE", "the farmers watch their wheat fall", "grief", "the stalks topple; the farmers shake their heads", "drift across the ruined field")
def s14(t, lt, d):
    cam = camlerp((560, 1600, 0.95, 0), (900, 1600, 0.97, 0), lt / d)
    act = figure(t, "far", (500, 2360), 0.85, dict(expr=face(lt, [(0, "grief")], 1.6), armR=(-50, 60, "open"), armL=(-30, 60, "open")))
    act += figure(t, "far", (1000, 2360), 0.85, dict(expr=face(lt, [(0, "neutral"), (1.5, "grief")], 1.6), armR=(-130, 40, "open"), armL=(10, 30, "open")), flipx=True)
    return cam, act

# 15: the major files his report. Dry, typewriter, a ding.
@shot(14, "farm", "CU", "the Major at a typewriter's ring", "smug / dry", "he types the report and nods", "punch-in", blur=5)
def s15(t, lt, d):
    cam = camlerp((700, 1340, 1.2, 0), (700, 1300, 1.32, 0), lt / d)
    act = figure(t, "maj", (700, 2620), 1.5, dict(expr=face(lt, [(0, "neutral"), (1.5, "smug")], 2.0), armR=(-14, 40, "open"), armL=(12, 40, "open"), breathe=breath(t, 0.7, 0.012)))
    return cam, act

# 16: nine hundred and eighty-six birds dead, ten rounds per bird.
@shot(15, "farm", "MED", "the Major reads out the figures", "dry", "he holds up the report and taps the number", "push-in")
def s16(t, lt, d):
    cam = camlerp((760, 1500, 1.0, 0), (760, 1460, 1.12, 0), lt / d)
    act = figure(t, "maj", (700, 2320), 1.0, dict(expr=face(lt, [(0, "neutral"), (2.0, "smug")], 2.0), armR=(-70, 50, "point"), armL=(10, 30, "open"), breathe=breath(t)))
    return cam, act

# 17: he is recalled. The bugle, a flat look.
@shot(16, "farm", "MED", "the Major is recalled; a bugle sounds", "grief / flat", "the bugle sounds; he lowers his head and lowers his hand", "slow pull-back", fx={"bugle": True})
def s17(t, lt, d):
    cam = camlerp((700, 1500, 1.1, 0), (760, 1560, 1.0, 0), lt / d)
    act = figure(t, "maj", (700, 2320), 1.0, dict(expr=face(lt, [(0, "neutral"), (1.5, "grief")], 2.0), armR=(-10 + 20 * ease(lt), 20, "open"), armL=(10, 30, "open"), head_tilt=6 * ease(lt), breathe=breath(t)))
    return cam, act

# 18: the farms are still wrecked; the army goes home.
@shot(17, "farm", "WIDE", "the Major walks away from the wrecked farm", "neutral", "he walks off toward the horizon", "pull back and reveal the gun post")
def s18(t, lt, d):
    cam = camlerp((760, 1560, 0.85, 0), (760, 1520, 1.0, 0), lt / d)
    x = lerp(700, 880, ease(lt / d))
    act = [P(prop_part("crate"), 1100, 2120, 1.4)]
    act += figure(t, "maj", (x, 2300), 0.78, dict(expr="neutral", armR=(-6 + 8 * math.sin(lt * 6), 30, "open"), armL=(6 - 8 * math.sin(lt * 6), 30, "open"), breathe=breath(t)), walk=0.4)
    return cam, act

# 19: nobody can say how many birds died early on. A close blink.
@shot(18, "farm", "CU", "the Major, unsure", "neutral / blink", "he blinks and glances aside", "slow push-in", blur=5)
def s19(t, lt, d):
    cam = camlerp((700, 1340, 1.2, 0), (700, 1310, 1.32, 0), lt / d)
    act = figure(t, "maj", (700, 2620), 1.5, dict(expr=face(lt, [(0, "neutral"), (1.0, "blink")], 1.2), armR=(-10, 30, "open"), armL=(12, 30, "open"), breathe=breath(t, 0.7, 0.012)))
    return cam, act

# 20: the official count is the major's own. He points at himself.
@shot(19, "farm", "MED", "the Major taps his own chest", "smug", "he taps the report, then himself", "push-in")
def s20(t, lt, d):
    cam = camlerp((760, 1500, 1.0, 0), (760, 1460, 1.12, 0), lt / d)
    act = figure(t, "maj", (700, 2320), 1.0, dict(expr=face(lt, [(0, "smug"), (1.2, "smug")], 2.0), armR=(-40, 70, "point"), armL=(10, 30, "open"), breathe=breath(t)))
    return cam, act

# 21: so who won? The army's tally, the farmers' fields, the emus with the wheat.
@shot(20, "wheat", "WIDE", "the emus win the wheat; the farmers are beaten", "-", "the farmers look at the ruined field while the emus feed", "slow pull-back")
def s21(t, lt, d):
    cam = camlerp((760, 1560, 1.0, 0), (760, 1600, 0.85, 0), lt / d)
    act = [emu_at(t, 900 + k * 220, 2120 - (k % 2) * 60, 0.6, flip=(k % 2 == 1), n=k, walk=False, neck=peck(t, k)) for k in range(3)]
    act += figure(t, "far", (300, 2340), 0.85, dict(expr=face(lt, [(0, "grief")], 1.6), armR=(-40, 50, "open"), armL=(10, 30, "open")))
    return cam, act

# 22: the emus have the wheat. A close emu and the final sting.
@shot(21, "wheat", "CU", "an emu with its beak in the wheat", "-", "it pulls a stalk, chews, and looks at the camera", "final punch-in", blur=5)
def s22(t, lt, d):
    cam = camlerp((760, 1800, 1.2, 0), (760, 1760, 1.4, 0), lt / d)
    act = [emu_at(t, 560, 2160 - 40 * ease(lt / d), 1.1, n=0, walk=False, neck=1.9 + 0.4 * math.sin(t * 3.0))]
    return cam, act

assert len(SHOTS) == N, (len(SHOTS), N)
