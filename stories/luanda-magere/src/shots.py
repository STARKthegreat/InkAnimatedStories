"""Shot list for 'He Couldn't Be Killed Until He Got Married'. Times are seconds on the final voiceover
(audio/voiceover.wav, word timings in audio/words.json). Set coords: frame centre at rest = (750, 1250)."""
import math
import numpy as np
from kit import *
from cast import *
from props import *
import sets as SETS

import json as _json, os as _os
_A = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "audio")
END_V1 = 34.8

def _retime_map():
    """v1 (34.8 s cut) -> v2 timeline, anchored on matching words (the removed arrows line collapses)."""
    old = _json.load(open(_os.path.join(_A, "words_v1.json"))); new = _json.load(open(_os.path.join(_A, "words.json")))
    old = [w for w in old if not (2.1 < w["s"] < 4.0)]          # "Arrows snap against his chest." removed in v2
    assert len(old) == len(new), (len(old), len(new))
    xs, ys = [0.0], [0.0]
    for a, b in zip(old, new):
        for ta, tb in ((a["s"], b["s"]), (a["e"], b["e"])):
            if ta > xs[-1] + 1e-3 and tb > ys[-1]: xs.append(ta); ys.append(tb)
    xs.append(END_V1); ys.append(new[-1]["e"] + 0.9)
    return lambda t: float(np.interp(t, xs, ys))

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def spring(lt, tc, amp, freq=11.0, damp=6.0):
    if lt < tc: return 0.0
    u = lt - tc; return amp * math.exp(-damp * u) * math.sin(freq * u)
def shake(lt, hits, amp=14.0, seed=0):
    x = y = 0.0
    for h in hits:
        if lt >= h:
            u = lt - h; k = amp * math.exp(-u * 9)
            x += k * math.sin(u * 61 + seed); y += k * math.cos(u * 47 + seed * 2)
    return x, y
def pick(lt, seq, blink=(2.3, 0.0)):
    """seq = [(t, expr_name, overrides)], last entry with t <= lt wins; periodic 3-frame blinks."""
    cur = seq[0]
    for s in seq:
        if lt >= s[0]: cur = s
    e = ex(cur[1], **(cur[2] if len(cur) > 2 else {}))
    name = cur[1]
    if blink and ((lt + blink[1]) % blink[0]) < 0.1 and e["lid"] < 0.7:
        e["lid"] = 1.0; name += "-b"
    return e, name + repr(cur[2] if len(cur) > 2 else {}), cur[0]

def rq(x, q=0.02): return round(x / q) * q

class Shot:
    def __init__(self, t0, t1, set_, framing, subject, face, action, camera, trans, fn, words=""):
        self.t0, self.t1, self.set, self.fn = t0, t1, set_, fn
        self.framing, self.subject, self.face, self.action, self.camera, self.trans, self.words = framing, subject, face, action, camera, trans, words

def char(fnname, cx, cy, S, e, ename, turn=0.0, light=-1, **kw):
    fn = {"luanda": luanda_bust, "bride": bride_bust, "elder": elder_bust, "warrior": warrior_bust, "luanda_head": luanda_head, "bride_head": bride_head}[fnname]
    turn = rq(turn)
    key = (fnname, cx, cy, S, ename, turn, light, tuple(sorted(kw.items())))
    return key, (lambda svg: fn(svg, cx, cy, S, e, turn=turn, light=light, **kw))

def C(key_draw, dx=0, dy=0, rot=0.0, sc=1.0, pivot=(750, 1250), grade=None, stone=0.0, breath=0.0):
    return dict(key=key_draw[0], draw=key_draw[1], dx=dx, dy=dy, rot=rot, sc=sc, pivot=pivot, grade=grade, stone=stone, breath=breath)

WARM = dict(mul=(1.06, 0.93, 0.8))
NIGHT = dict(mul=(0.62, 0.68, 0.98), add=(4, 6, 22))
DAWN = dict(mul=(0.98, 0.96, 1.02))

# ------------------------------------------------------------------ 1  hook: spears bounce
def s1(lt):
    e, en, tc = pick(lt, [(0, "fierce"), (1.62, "smug")], blink=(9, 4.5))
    hits = [0.1, 0.72, 1.42]
    sx, sy = shake(lt, hits, 16)
    def fx(svg):
        for k, (th, start, hit, out) in enumerate([(0.1, (1900, 500), (900, 1560), (1.4, -1.2)), (0.72, (-500, 1250), (560, 1700), (-1.9, -1.0)), (1.42, (2000, 1450), (980, 1760), (1.2, -1.4))]):
            start = np.array(start, float); hit = np.array(hit, float); d = (hit - start) / np.hypot(*(hit - start))
            if lt < th:
                p = th - lt; tip = hit - d * p * 2600
                if p < 0.5 or k == 0: spear(svg, tip - d * 1000, tip, w=16, seed=10 + k)
            else:
                u = lt - th; o = np.array(out) / np.hypot(*out); ang = u * 7 * (1 if k else -1)
                c = hit + o * u * 1300 + np.array([0, 900 * u * u]) - d * 300
                dd = np.array([math.cos(math.atan2(d[1], d[0]) + ang), math.sin(math.atan2(d[1], d[0]) + ang)])
                if u < 0.8: spear(svg, c - dd * 500, c + dd * 500, w=16, seed=10 + k)
                sparks(svg, hit[0], hit[1], u / 0.5, seed=30 + k, n=16, R=190)
    cam = dict(x=sx, y=40 + sy - 30 * ease(lt / 2), z=1.0 + 0.08 * ease(lt / 2.0), r=0.0)
    return dict(cam=cam, bgx=0, blur=7, chars=[C(char("luanda", 750, 1150, 330, e, en, turn=0.05, stone=0.25), rot=spring(lt, tc, 0.02), dy=-8 * ease((lt - 1.6) * 3))], fx=fx)

# ------------------------------------------------------------------ 2  insert: arrows snap on the chest
def s2(lt):
    hits = [0.55, 1.5]
    sx, sy = shake(lt, hits, 12, 3)
    def fx(svg):
        for k, (th, ang, hit) in enumerate([(0.55, math.pi - 0.25, (720, 1500)), (1.5, math.pi + 0.18, (930, 1650))]):
            d = np.array([math.cos(ang), math.sin(ang)]); hit = np.array(hit, float)
            if lt < th:
                tip = hit - d * (th - lt) * 3400
                arrow(svg, tip - d * 480, tip, seed=50 + k)
            else:
                u = lt - th
                if u < 0.9: broken_arrow(svg, hit + np.array([140, -60]) * u * 3, ang, 30 + 400 * u, u * 9, seed=60 + k)
                sparks(svg, hit[0], hit[1], u / 0.45, seed=70 + k, n=14, R=160)
                dust(svg, hit[0], hit[1], u / 0.8, seed=80 + k)
    cam = dict(x=sx, y=sy, z=1.0 + 0.06 * ease(lt / 2), r=0.0)
    e = ex("fierce")
    return dict(cam=cam, blur=8, chars=[C(char("luanda", 760, 210, 700, e, "fierce", stone=0.85))], fx=fx)

# ------------------------------------------------------------------ 3  hero tilt-up: "Luanda Magere"
def s3(lt):
    e, en, tc = pick(lt, [(0, "fierce", {"look": (0.2, -0.1)}), (0.55, "smug", {"look": (-0.2, 0.0)})], blink=(5, 0.4))
    cam = dict(x=-20 + 30 * ease(lt / 1.3), y=lerp(300, 40, ease(lt / 1.1)), z=1.06, r=0.03 * ease(lt / 1.3))
    return dict(cam=cam, bgy=-220, blur=2.5, chars=[C(char("luanda", 750, 1130, 290, e, en, turn=-0.1, stone=0.2), rot=-0.04 * ease((lt - 0.5) * 3) + spring(lt, tc, 0.02))])

# ------------------------------------------------------------------ 4  insert: fist turns to stone
def s4(lt):
    rise = ease(lt / 0.55); st = ease((lt - 0.9) / 1.2)
    def fx(svg):
        fist_arm(svg, 780, lerp(2700, 1250, rise), 1.9, -math.pi / 2 - 0.12, clench=1.0 if lt > 0.75 else 0.0, stone=st, seed=90)
        if 0.75 <= lt < 1.2: sparks(svg, 800, 1000, (lt - 0.75) / 0.45, seed=91, n=10, R=120, col=CREAM)
    sx, sy = shake(lt, [0.78], 8)
    cam = dict(x=sx, y=sy, z=1.0 + 0.05 * ease(lt / 2.4), r=0.03 * math.sin(lt * 0.8))
    return dict(cam=cam, blur=9, chars=[], fx=fx)

# ------------------------------------------------------------------ 5  Nandi warrior reaction: "lose battle after battle"
def s5(lt):
    e, en, tc = pick(lt, [(0, "resolve", {"look": (0.5, 0)}), (0.62, "pain", {"look": (-0.4, 0.2)}), (1.4, "fierce")], blink=(2.0, 0.3))
    def back(svg):
        for i in range(3): dust(svg, 400 + i * 350, 1550 - i * 40, ((lt + i * 0.6) % 1.8) / 1.8, seed=100 + i, n=8, R=160, col=hexmix(CREAM_D, GOLD, 0.4))
    def fx(svg):   # broken spear shaft he grips
        shaft(svg, (380, 2350), (560, 1780), 18, 101)
        svg.add(ink([(560, 1780), (575, 1755), (552, 1765)], w=3, seed=102))
    cam = dict(x=lerp(-60, 40, ease(lt / 2.15)), y=0, z=1.03, r=0.0)
    return dict(cam=cam, bgx=-190, blur=9, back=back, chars=[C(char("warrior", 740, 1180, 280, e, en, turn=0.15), rot=spring(lt, tc, 0.025))], fx=fx)

# ------------------------------------------------------------------ 6  the bride arrives
def s6(lt):
    e, en, tc = pick(lt, [(0, "neutral", {"look": (-0.6, 0)}), (0.7, "sly", {"look": (0.0, 0)}), (1.5, "warm", {"look": (0.2, 0)})], blink=(2.4, 1.0))
    walk = ease(lt / 0.9)
    bob = 10 * abs(math.sin(lt * 7)) * (1 - walk)
    def fx(svg):
        rng = np.random.default_rng(110)
        for i in range(14):   # golden motes catching the sun
            x = rng.uniform(250, 1250); y = (rng.uniform(500, 2200) - lt * 40 * rng.uniform(0.5, 1.5)); svg.add(sparkle(x, y, rng.uniform(4, 9) * (0.6 + 0.4 * math.sin(lt * 5 + i)), color=GOLD_L))
    cam = dict(x=0, y=0, z=1.0 + 0.07 * ease(lt / 2.35), r=0.0)
    return dict(cam=cam, bgx=170, blur=7, chars=[C(char("bride", 760, 1180, 250, e, en, turn=0.15 - 0.15 * walk), dx=lerp(260, 0, walk), dy=-bob, rot=spring(lt, tc, 0.02))], fx=fx)

# ------------------------------------------------------------------ 7  elder warns
def s7(lt):
    op = 0.25 + 0.35 * (math.sin(lt * 21) > 0)
    e, en, tc = pick(lt, [(0, "warn", {"open": op, "look": (0.4, 0)})], blink=(1.8, 0.6))
    en += "%.2f" % op
    def fx(svg):
        a = -math.pi / 2 - 0.12 + 0.2 * math.sin(lt * 13)
        point_hand(svg, (1090, 1760), a, 0.6, seed=120, arm_len=900, sleeve=COBALT)
    cam = dict(x=10, y=0, z=1.02 + 0.05 * ease(lt / 1.15), r=0.0)
    return dict(cam=cam, bgx=-240, blur=9, chars=[C(char("elder", 720, 1180, 270, e, en, turn=0.12))], fx=fx)

# ------------------------------------------------------------------ 8  two-shot: he marries her anyway
def s8(lt):
    e1, n1, t1 = pick(lt, [(0, "smug", {"look": (-0.6, 0)}), (0.5, "warm", {"look": (-0.5, 0)})], blink=(3, 0.7))
    e2, n2, t2 = pick(lt, [(0, "warm", {"look": (0.6, -0.1)})], blink=(3, 1.6))
    def fx(svg):
        rng = np.random.default_rng(130)
        for i in range(16):
            x = rng.uniform(250, 1250); y = rng.uniform(500, 2100) - lt * 60
            svg.add(sparkle(x, y, rng.uniform(4, 8), color=GOLD_L))
    tw = ease(lt / 0.8)
    cam = dict(x=lerp(-40, 40, ease(lt / 1.1)), y=0, z=1.0 + 0.1 * ease(lt / 1.1), r=0.0)
    return dict(cam=cam, bgx=80, blur=6, chars=[C(char("luanda", 960, 1230, 205, e1, n1, turn=-0.1 - 0.22 * tw, stone=0.1), rot=-0.03 + spring(lt, t1, 0.02), pivot=(960, 1700)),
                                       C(char("bride", 520, 1360, 172, e2, n2, turn=0.12 + 0.24 * tw), rot=0.02 + 0.02 * tw, pivot=(520, 1800))], fx=fx)

# ------------------------------------------------------------------ 9  he falls sick (hut, lying by the fire)
def s9(lt):
    e, en, tc = pick(lt, [(0, "weak", {"lid": 0.7})], blink=(1.0, 0.3))
    fl = 0.5 + 0.5 * math.sin(lt * 17) * math.sin(lt * 5.3)
    def back(svg):
        svg.add(fillp(cr([(380, 1950), (1250, 1900), (1300, 2150), (420, 2200)], closed=True), CREAM_D), ink(cr([(380, 1950), (1250, 1900), (1300, 2150), (420, 2200)], closed=True), w=3.4, seed=140, closed=True))
    def fx(svg):
        bl = cr([(985, 1560), (1100, 1530 - 8 * math.sin(lt * 2.1)), (1300, 1545), (1600, 1530), (1600, 2000), (1000, 2010), (960, 1800)], closed=True)
        svg.add(fillp(bl, COBALT))
        cid = svg.clip(pathd(bl))
        svg.clipped(cid, [fillp(np.array([(900, 1800), (1700, 1760), (1700, 2100), (900, 2100)]), COBALT_D, 0.9)] +
                    dash_rows((960, 1520, 1600, 2010), 143, gap=18, dash=7, slant=60, color=COBALT_L, op=0.45) +
                    [ink([(1060 + j * 26, 1540), (1110 + j * 26, 2010)], w=10 - 2 * j, seed=144 + j, color=[RED, CREAM, RED][j], taper=0.02, wob=0.5) for j in range(3)] +
                    [fine([(1180, 1560), (1240, 1760), (1220, 1990)], w=2.6, seed=147), fine([(1420, 1550), (1450, 1990)], w=2.6, seed=148)])
        svg.add(ink(bl, w=4, seed=149, closed=True))
        for i in range(3): svg.add(sparkle(800 + i * 30, 1640 + i * 22, 5, color=CREAM))
        SETS.fire(svg, 1180, 2330, 1.6, lt + 3, seed=142)
    cam = dict(x=110, y=lerp(280, 330, ease(lt / 1.1)), z=1.3 + 0.05 * ease(lt / 1.1), r=0.0)
    g = dict(mul=(1.05 + 0.04 * fl, 0.9 + 0.03 * fl, 0.78))
    return dict(cam=cam, blur=2.5, back=back, chars=[C(char("luanda", 770, 1750, 165, e, en, turn=0.0, light=1, crown=False), rot=-1.5, pivot=(770, 1750), grade=g, dy=-60, dx=60, breath=lt)], fx=fx)

# ------------------------------------------------------------------ 10  ECU whisper
def s10(lt):
    op = 0.1 + 0.22 * abs(math.sin(lt * 14))
    e, en, tc = pick(lt, [(0, "whisper", {"open": rq(op, 0.05)})], blink=(1.6, 0.9))
    en += "%.2f" % rq(op, 0.05)
    fl = 0.5 + 0.5 * math.sin(lt * 19) * math.sin(lt * 4.1)
    cam = dict(x=0, y=0, z=1.0 + 0.05 * ease(lt / 1.2), r=0.0)
    return dict(cam=cam, blur=7, chars=[C(char("luanda", 780, 1120, 520, e, en, turn=-0.25, light=1, crown=False), grade=dict(mul=(1.06 + 0.05 * fl, 0.92 + 0.03 * fl, 0.78)))])

# ------------------------------------------------------------------ 11  bride listens; his shadow on the wall
def s11(lt):
    e, en, tc = pick(lt, [(0, "neutral", {"look": (-0.4, 0.1)}), (0.55, "sly", {"look": (0.8, 0.0)}), (1.35, "sly", {"look": (0.8, 0.4), "lid": 0.5})], blink=(2.2, 0.5))
    fl = math.sin(lt * 15) * 0.5 + 0.5
    def back(svg):
        luanda_shadow(svg, 1150 + 6 * math.sin(lt * 9), 1450, 95, rot=0.05, col=hexmix(COBALT_D, INK, 0.2), op=0.55 + 0.1 * fl)
    cam = dict(x=lerp(-30, 30, ease(lt / 1.9)), y=0, z=1.02, r=0.0)
    return dict(cam=cam, blur=3, back=back, chars=[C(char("bride", 650, 1150, 320, e, en, turn=0.25, light=-1), rot=spring(lt, tc, 0.02), grade=dict(mul=(1.05 + 0.04 * fl, 0.9, 0.78)))])

# ------------------------------------------------------------------ 12  insert: she cuts the shadow; it bleeds
def s12(lt):
    cut = ease((lt - 0.2) / 0.6)
    path = [(470, 1210), (600, 1255), (740, 1290), (860, 1300)]
    def back(svg):
        luanda_shadow(svg, 700, 1250, 130, rot=0.02, col=hexmix(COBALT_D, INK, 0.25), op=0.8)
    def fx(svg):
        C_ = cr(path); m = max(2, int(len(C_) * cut))
        if cut > 0: svg.add(ink(C_[:m], w=7, seed=150, color=RED_D, taper=0.3))
        seep = 0.35 * ease((lt - 0.85) / 0.6) + 0.65 * ease((lt - 1.62) / 0.4)     # slow seep, then gush on "bleeds"
        blood(svg, path, seep, seed=151, w=38)
        if seep > 0.4:
            k = ease((seep - 0.4) / 0.6)
            P = cr([(560, 1300), (620, 1312 + 70 * k), (680, 1330 + 170 * k), (720, 1345 + 120 * k), (760, 1335 + 240 * k), (800, 1330 + 150 * k), (860, 1318 + 60 * k), (880, 1305), (760, 1294)], closed=True)
            svg.add(fillp(P, RED, 0.85), ink(P, w=2.4, seed=156, closed=True, color=RED_D))
        tip = C_[min(m, len(C_) - 1)] if cut < 1 else np.array(path[-1], float) + np.array([90, -70]) * ease((lt - 0.85) * 2)
        d_ = np.array([-0.72, 0.69]); F_ = tip - d_ * 260
        knife(svg, F_ - d_ * 80, tip, seed=152)
        grip_fist(svg, F_, math.atan2(d_[1], d_[0]), 0.52, seed=153, arm_side=1, arm_len=1100)
    z = 1.0 + 0.16 * ease((lt - 1.62) / 0.25)
    sx, sy = shake(lt, [1.62], 7)
    cam = dict(x=sx + 20, y=sy - 10 + 70 * ease((lt - 1.62) / 0.25), z=z, r=0.0)
    return dict(cam=cam, blur=0, back=back, chars=[], fx=fx, grade_all=dict(mul=(1.04, 0.95, 0.88)))

# ------------------------------------------------------------------ 13  night run home
def s13(lt):
    p = min(1.0, ease(lt / 2.1) * 0.7 + lt / 2.1 * 0.3)
    x, y, s = lerp(640, 1120, p), lerp(2330, 1520, p), lerp(2.4, 0.45, p ** 0.7)
    def fx(svg):
        runner(svg, x, y, s, lt * 2.6, seed=160)
        fl = ease((lt - 1.6) / 0.4)
        if fl > 0: svg.add('<circle cx="1180" cy="1350" r="%.1f" fill="%s" fill-opacity="0.35"/>' % (40 + 50 * fl, GOLD), sparkle(1180, 1345, 10 + 25 * fl, color=GOLD_L))
    cam = dict(x=lerp(-60, 150, ease(lt / 2.1)), y=lerp(250, 80, ease(lt / 2.1)), z=1.05, r=0.0)
    return dict(cam=cam, blur=0, chars=[], fx=fx)

# ------------------------------------------------------------------ 14  next battle: Nandi warrior roars, spear up
def s14(lt):
    e, en, tc = pick(lt, [(0, "resolve"), (0.22, "roar")], blink=None)
    def fx(svg):
        up = ease(lt / 0.4)
        tail, tip = np.array([900, 2500 - 120 * up]), np.array([1260, 560 - 160 * up])
        spear(svg, tail, tip, w=18, seed=170)
        g_ = tail + (tip - tail) * 0.3
        grip_fist(svg, g_, math.atan2(*(tip - tail)[::-1]), 0.46, seed=171, arm_side=1)
    sx, sy = shake(lt, [0.22], 10)
    cam = dict(x=sx, y=sy, z=1.0 + 0.1 * ease(lt / 1.3), r=0.0)
    return dict(cam=cam, bgx=-120, blur=7, chars=[C(char("warrior", 760, 1200, 300, e, en, turn=-0.1), rot=spring(lt, tc, 0.03), dy=-12 * ease(lt * 4))], fx=fx)

# ------------------------------------------------------------------ 15  top-down: the spear finds his shadow
def s15(lt):
    th = 0.95
    sway = 0.06 * math.sin(lt * 3)
    def fx(svg):
        hit = np.array(man_shadow(svg, 980, 2150, 150, rot=-0.42, skew=0.25, sway=sway * 4))
        d = np.array([-0.45, 0.89]); d /= np.hypot(*d)
        if lt < th:
            tip = hit - d * (th - lt) * 3000
        else:
            tip = hit + d * 30
        spear(svg, tip - d * 1200, tip, w=20, seed=180)
        if lt >= th:
            u = lt - th
            g = ease(u / 0.7); rng = np.random.default_rng(181)
            spikes = []
            for j in range(18):   # splatter: irregular star-blob with thrown droplets
                a = j / 18 * 2 * math.pi; r = (40 + 120 * g) * (0.55 + 0.6 * rng.random()) * (1.4 if j % 5 == 0 else 1.0)
                spikes.append((hit[0] + math.cos(a) * r, hit[1] + 10 + math.sin(a) * r * 0.75))
            P = cr(spikes, closed=True)
            svg.add(fillp(P, RED, 0.92), ink(np.vstack([P, P[:1]]), w=3, seed=182, color=RED_D))
            for j in range(10):
                a = rng.uniform(0, 2 * math.pi); d_ = (120 + 200 * rng.random()) * g
                svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (hit[0] + math.cos(a) * d_, hit[1] + math.sin(a) * d_ * 0.75, rng.uniform(5, 14) * g, RED))
            dust(svg, hit[0], hit[1], u / 0.7, seed=183, n=9, R=200, col=GOLD_L)
            sparks(svg, hit[0], hit[1], u / 0.4, seed=184, n=10, R=150)
    z = 1.0 + 0.12 * ease((lt - th) / 0.2)
    sx, sy = shake(lt, [th], 18)
    cam = dict(x=sx, y=sy + 120 * ease((lt - th) / 0.2), z=z, r=0.0)
    return dict(cam=cam, blur=0, chars=[], fx=fx)

# ------------------------------------------------------------------ 16  he falls, and becomes stone
def s16(lt):
    e, en, tc = pick(lt, [(0, "pain"), (0.85, "weak", {"lid": 0.85}), (1.5, "blink")], blink=None)
    fall = ease((lt - 0.85) / 0.9)
    st = ease((lt - 1.55) / 1.0)
    def fx(svg):
        if st > 0:
            rng = np.random.default_rng(190)
            for i in range(int(18 * st)):
                x = rng.uniform(520, 1000); y = rng.uniform(850, 1900)
                svg.add(*crack(x, y, 191 + i, length=110, ang=rng.uniform(40, 140), depth=2, w=3, color=INK, op=0.85))
    cam = dict(x=0, y=lerp(0, 170, fall), z=1.12 + 0.05 * ease(lt / 2.7), r=-0.06 + 0.03 * fall)
    return dict(cam=cam, bgx=150, blur=8, chars=[C(char("luanda", 760, 1150, 300, e, en, turn=0.05, stone=0.4), rot=0.32 * fall + spring(lt, tc, 0.02), dy=260 * fall, pivot=(760, 2100), stone=st)],
                fx_char=fx, grade_all=dict(mul=(1 - 0.12 * st, 1 - 0.08 * st, 1 + 0.02 * st)))

ROCK = [(250, 1705), (262, 1630), (300, 1585), (350, 1572), (395, 1590), (420, 1620), (470, 1600), (540, 1560), (640, 1545), (800, 1550), (950, 1530), (1090, 1555), (1190, 1620), (1235, 1705)]
def rock_shadow(svg, op):
    """Luanda's shadow (plume crown at the head end) lying along the rock: the story's motif, made literal."""
    if op <= 0.01: return
    cid = svg.clip(pathd(cr(ROCK, closed=True)))
    svg.add('<g clip-path="url(#%s)"><g transform="translate(0 1640) scale(1 0.42) translate(0 -1640)">' % cid)
    man_shadow(svg, 1200, 1640, 118, rot=-math.pi / 2, col=hexmix(COBALT_D, VIOLET, 0.35), op=op)
    svg.add('</g></g>')

# ------------------------------------------------------------------ 17  Sondu river rock, dawn
def s17(lt):
    def fx(svg):
        rng = np.random.default_rng(200)
        for i in range(30):
            x = (rng.uniform(0, SETS.SW) + lt * 40 * rng.uniform(0.5, 1.5)) % SETS.SW; y = rng.uniform(1720, 2300)
            svg.add(ink([(x, y), (x + 40 + rng.uniform(0, 40), y)], w=2.4, seed=201 + i, color=CREAM, op=0.6 * (0.5 + 0.5 * math.sin(lt * 4 + i)), taper=0.45))
        for i in range(2):   # mist bands
            yy = 1480 + i * 70
            svg.add(fillp(cr([(-50 + lt * 30, yy), (700 + lt * 30, yy - 25), (1550, yy), (1550, yy + 40), (700 + lt * 30, yy + 55), (-50, yy + 35)], closed=True), CREAM, 0.28))
    cam = dict(x=lerp(-40, 0, ease(lt / 1.9)), y=lerp(140, 100, ease(lt / 1.9)), z=1.0 + 0.06 * ease(lt / 1.9), r=0.0)
    def back(svg): rock_shadow(svg, 0.6 * ease((lt - 0.5) / 1.2))
    return dict(cam=cam, blur=0, chars=[], fx=fx, back=back, fore_sway=lt)

# ------------------------------------------------------------------ 18  the bride at dawn (grief)
def s18(lt):
    e, en, tc = pick(lt, [(0, "sad", {"look": (-0.3, 0.5)}), (0.9, "sad", {"look": (0.2, 0.1), "lid": 0.4})], blink=(2.5, 0.2))
    def fx(svg):
        y = 1150 + 30 + lt * 110
        svg.add(sparkle(706 + 0.27 * 320 * 0 - 75, y, 9, color="#fffaf0"))
        P = np.array([(631, y - 10), (639, y + 10), (631, y + 20), (623, y + 10)])
        svg.add(fillp(cr(P, closed=True), hexmix(CREAM, COBALT_L, 0.4), 0.85))
    cam = dict(x=0, y=0, z=1.02 + 0.06 * ease(lt / 1.5), r=0.0)
    return dict(cam=cam, blur=7, chars=[C(char("bride", 760, 1150, 320, e, en, turn=-0.1, light=-1), grade=DAWN, breath=lt)], fx=fx)

# ------------------------------------------------------------------ 19  detail: his cowrie band on the rock
def s19(lt):
    def fx(svg):
        rock_shadow(svg, 0.42)
        svg.add(*dots((250, 1540, 760, 1705), 420, 217, r=1.3, color=FINE, op=0.5))
        svg.add(*crack(300, 1630, 218, length=40, ang=70, w=1.6), *crack(470, 1615, 219, length=50, ang=100, w=1.6), *crack(640, 1580, 220, length=45, ang=85, w=1.6))
        for i in range(5):
            x0 = 260 + i * 100 + 12 * math.sin(lt * 2 + i)
            svg.add(ink([(x0, 1708 + 3 * math.sin(lt * 3 + i)), (x0 + 60, 1704)], w=2.4, seed=221 + i, color=CREAM, op=0.9, taper=0.45))
        band = cr([(360, 1585), (430, 1600), (500, 1592)]); band2 = band + [0, 22]
        poly = np.vstack([band, band2[::-1]])
        svg.add(fillp(poly, RED), fillp(np.vstack([band[len(band) // 2:], band2[len(band) // 2:][::-1]]), RED_D, 0.9), ink(np.vstack([poly, poly[:1]]), w=2.4, seed=210))
        for j in range(5):
            p = band[int(j * (len(band) - 1) / 4)] + [0, 11]
            cowrie(svg, p[0], p[1], 7, math.pi / 2, 211 + j, k=0.5)
            if (j + int(lt * 3)) % 4 == 0: svg.add(sparkle(p[0] + 2, p[1] - 3, 5 + 2 * math.sin(lt * 8), color="#fffaf0"))
        shaft(svg, (520, 1640), (610, 1500), 7, 215)
        spear(svg, (560, 1700), (620, 1560), w=6, seed=216, blade=0.25)
    z = 2.3 + 0.15 * ease(lt / 2.2)
    cam = dict(x=-310, y=345, z=z, r=0.0)
    return dict(cam=cam, blur=0, chars=[], fx=fx, fade_out=(1.4, 2.18))


SHOTS = [
    Shot(0.00, 2.05, "battle", "MCU", "Luanda, chest-up, golden hour", "fierce, unblinking > smug half-smile on 'body'", "spear from left glances off his shoulder (spark), second spear from right glances off his chest", "push-in 1.00>1.08, impact shakes", "cold open", s1, "Spears bounce off his body."),
    Shot(2.05, 4.02, "battle", "INSERT", "Luanda's chest (cowrie necklace, crimson sash, stone-speckled skin)", "n/a", "two arrows hit and snap in half, splinters + sparks + dust", "push-in, impact shakes", "cut", s2, "Arrows snap against his chest."),
    Shot(4.02, 5.30, "battle", "LOW-ANGLE MCU", "Luanda hero framing, plume crown against the sky", "fierce > smug, chin lifts", "head lifts, chin-up pose snap with overshoot", "tilt up from chest to face", "cut", s3, "Luanda Magere,"),
    Shot(5.30, 7.78, "battle", "INSERT", "Luanda's forearm with ivory armlets, fist", "n/a", "arm rises into frame, fist clenches, stone cracks spread across the skin", "slow push + roll drift", "cut", s4, "the Luo warrior whose flesh is stone."),
    Shot(7.78, 9.94, "battle", "CU (reaction)", "Nandi warrior, broken spear shaft in hand, battle dust behind", "resolve > pained frustration > teeth-gritted anger", "jaw sets, eyes drop then snap back", "lateral drift L>R", "cut", s5, "The Nandi lose battle after battle."),
    Shot(9.94, 12.25, "battle", "MS", "The bride walks into frame, collars catching the light", "neutral > sly > warm smile on 'beautiful'", "walks in from right, settles, golden motes drift", "slow push-in", "cut", s6, "So they send a gift: a beautiful bride."),
    Shot(12.25, 13.40, "battle", "CU (reaction)", "Luo elder", "warning, mouth working", "wags a pointed finger", "push-in", "cut", s7, "The elders warn him."),
    Shot(13.40, 14.52, "battle", "TWO-SHOT", "Luanda and the bride side by side", "Luanda smug > warm; bride warm, eyes on him", "he leans toward her, motes drift", "drift L>R", "cut", s8, "He marries her anyway."),
    Shot(14.52, 15.62, "hut", "MS (high)", "Luanda lying on a hide by the fire, crown off", "weak, heavy lids, sweat beads", "slow breathing, fire flickers across him", "push down/in", "WHIP (5 fr) to hut", s9, "He falls sick."),
    Shot(15.62, 16.82, "hut", "ECU", "Luanda's face in firelight", "whisper, eyes sliding to her", "lips move in a whisper", "creep-in", "cut", s10, "He whispers his secret:"),
    Shot(16.82, 18.72, "hut", "CU (reaction)", "The bride listening; his firelit shadow on the wall behind her", "neutral > sly; eyes flick to the shadow on 'shadow'", "eye shift, slight head turn", "drift", "cut", s11, "\"Treat my shadow, not my body.\""),
    Shot(18.72, 21.05, "hut", "INSERT", "Luanda's shadow on the mud wall; her hand with a knife", "n/a", "knife slices across the shadow's shoulder; the cut bleeds crimson and drips", "hold > punch-in on 'bleeds'", "cut", s12, "She cuts into his shadow. It bleeds."),
    Shot(21.05, 23.16, "night", "WIDE", "The bride running across the moonlit plain toward a distant Nandi fire", "n/a (silhouette)", "runs away from camera, cape flapping; the distant fire flares on 'tells'", "pan + rise following her", "WHIP to night", s13, "That night, she runs home and tells."),
    Shot(23.16, 24.45, "battle", "CU", "Nandi warrior, spear raised", "resolve > roar", "lifts spear overhead, roars", "punch-in, shake", "WHIP to battle", s14, "Next battle,"),
    Shot(24.45, 26.50, "ground", "TOP-DOWN INSERT", "Luanda's long shadow on the gold grass", "n/a", "spear plunges into the shadow's back; crimson spreads, dust bursts", "snap zoom + shake on impact", "cut", s15, "a Nandi spear finds his shadow on the grass."),
    Shot(26.50, 29.26, "battle", "CU", "Luanda", "pain > eyes closing", "tilts and falls; his skin greys into stone, cracks spread", "follows the fall down, then holds", "cut", s16, "The stone warrior falls, and becomes stone."),
    Shot(29.26, 31.12, "river", "WIDE", "The fallen-man rock in the Sondu river at dawn", "n/a", "ripples glint, mist drifts, reeds sway", "slow push-in", "6-frame dissolve", s17, "He still lies by the river at Sondu."),
    Shot(31.12, 32.62, "river", "CU (reaction)", "The bride at dawn", "grief, a tear runs", "eyes lower, then lift toward the rock", "slow push", "cut", s18, "Beaten not by spears,"),
    Shot(32.62, END_V1, "river", "DETAIL", "Luanda's cowrie band and a broken spear on the rock", "n/a", "water laps, light glints on the cowries", "slow push, fade to black", "cut", s19, "but by a secret."),
]




# ====================================================================== v4: new beats for the 67 s cut
def _cows(svg, lt, n, x0, y0, spread, run=0.0, seed=300, s0=1.0, facing=1):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = x0 + rng.uniform(-spread, spread) + run * lt * 320 * facing; y = y0 + rng.uniform(-60, 90)
        sc = s0 * (0.75 + (y - y0 + 60) / 300)
        cow(svg, x, y, sc, facing=facing if rng.random() < 0.85 or run else -facing, seed=seed + i,
            phase=(lt * (2.6 if run else 0.25) + rng.uniform(0, 1)), patch=CREAM if i % 3 else None)

def n_plains(lt):
    def fx(svg): _cows(svg, lt, 7, 760, 1760, 430, seed=300, s0=1.9)
    cam = dict(x=lerp(-120, 0, ease(lt / 1.8)), y=lerp(160, 120, ease(lt / 1.8)), z=1.0 + 0.04 * ease(lt / 1.8), r=0.0)
    return dict(cam=cam, blur=0, chars=[], fx=fx)

def n_raid(lt):
    def fx(svg):
        _cows(svg, lt, 6, 1150, 1800, 300, run=1.0, seed=320, s0=2.1, facing=-1)
        for k in range(4): dust(svg, 1250 - lt * 320 + k * 90, 1830, ((lt * 1.4 + k * 0.25) % 1.0), seed=330 + k, n=8, R=150, col=hexmix(CREAM_D, GOLD, 0.4))
        for k in range(2): runner(svg, 1450 + k * 160 - lt * 300, 2000 + k * 30, 1.7, lt * 2.4 + k * 0.4, seed=340 + k, facing=-1, col=hexmix(COBALT_D, INK, 0.2), rim=GOLD_L)
    sx, sy = shake(lt, [0.0], 6)
    cam = dict(x=lerp(120, -120, ease(lt / 2.1)) + sx, y=160 + sy, z=1.05, r=0.0)
    return dict(cam=cam, blur=0, chars=[], fx=fx)

def n_walk(lt):
    wx = lerp(360, 700, lt / 2.5)
    hits = [0.55, 1.15, 1.8]
    def fx(svg):
        walker(svg, wx, 2200, 2.9, lt * 1.1, seed=350)
        for k, th in enumerate(hits):
            hit = np.array([wx + 80, 2200 - 170 * 2.9 + k * 50]); start = np.array([1700, 1250 + k * 90])
            d = (hit - start) / np.hypot(*(hit - start))
            if lt < th:
                tip = hit - d * (th - lt) * 2400
                if th - lt < 0.6: spear(svg, tip - d * 700, tip, w=11, seed=360 + k)
            else:
                u = lt - th
                if u < 0.7:
                    c = hit + np.array([220, -380]) * u + np.array([0, 1200]) * u * u
                    a = math.atan2(d[1], d[0]) + u * 9 * (1 if k % 2 else -1); dd = np.array([math.cos(a), math.sin(a)])
                    spear(svg, c - dd * 350, c + dd * 350, w=11, seed=360 + k)
                sparks(svg, hit[0], hit[1], u / 0.45, seed=370 + k, n=14, R=170)
    sx, sy = shake(lt, hits, 7)
    cam = dict(x=lerp(-200, -40, lt / 2.5) + sx, y=260 + sy, z=1.0, r=0.0)
    return dict(cam=cam, bgy=-120, blur=0, chars=[], fx=fx, rim_set="battle")

def n_smug(lt):
    e, en, tc = pick(lt, [(0, "fierce", {"look": (0.4, 0)}), (0.45, "smug", {"look": (-0.3, 0)})], blink=(4, 1.2))
    def fx(svg):
        rng = np.random.default_rng(380)
        for k in range(3):
            y = 600 + k * 300 + lt * 900 + 300 * lt * lt; x = 300 + k * 330
            a = 0.8 + k + lt * 5
            shaft(svg, (x - 140 * math.cos(a), y - 140 * math.sin(a)), (x + 140 * math.cos(a), y + 140 * math.sin(a)), 9, 381 + k)
        dust(svg, 760, 2250, (lt % 1.6) / 1.6, seed=385, n=9, R=260, col=hexmix(CREAM_D, GOLD, 0.4))
    cam = dict(x=0, y=0, z=1.05 + 0.06 * ease(lt / 1.7), r=0.0)
    return dict(cam=cam, bgx=-150, blur=8, chars=[C(char("luanda", 760, 1180, 370, e, en, turn=0.15, stone=0.3), rot=-0.03 * ease((lt - 0.45) * 3) + spring(lt, tc, 0.025))], fx=fx)

def n_sing(lt):
    op = rq(0.2 + 0.45 * abs(math.sin(lt * 9)), 0.1)
    e, en, tc = pick(lt, [(0, "warm", {"open": op, "low": 0.5})], blink=None)
    en += "%.1f" % op
    def fx(svg):
        rng = np.random.default_rng(390)
        for i in range(14):
            x = rng.uniform(250, 1250); y = rng.uniform(500, 2100) - lt * 70
            svg.add(sparkle(x, y, rng.uniform(4, 9) * (0.6 + 0.4 * math.sin(lt * 6 + i)), color=GOLD_L))
    cam = dict(x=0, y=0, z=1.04 + 0.04 * ease(lt / 1.3), r=0.0)
    return dict(cam=cam, bgx=120, blur=9, chars=[C(char("elder", 740, 1180, 280, e, en, turn=0.1), rot=0.03 * math.sin(lt * 4.5), dy=-8 * abs(math.sin(lt * 4.5)))], fx=fx)

def n_whisper(lt):
    op = rq(0.05 + 0.18 * abs(math.sin(lt * 12)), 0.05)
    e, en, tc = pick(lt, [(0, "fear", {"open": op, "look": (-0.7, 0.1)})], blink=(1.5, 0.4))
    en += "%.2f" % op
    cam = dict(x=lerp(30, -30, ease(lt / 1.4)), y=0, z=1.06, r=0.0)
    return dict(cam=cam, blur=7, chars=[C(char("warrior", 740, 1180, 300, e, en, turn=-0.2), grade=NIGHT, dx=-12 * ease(lt / 1.4))], rim_set="night")

def n_debris(lt):
    def fx(svg):
        rng = np.random.default_rng(400)
        for k in range(6):
            x, y = rng.uniform(250, 1250), rng.uniform(700, 2000); a = rng.uniform(0, math.pi)
            shaft(svg, (x - 170 * math.cos(a), y - 170 * math.sin(a)), (x + 170 * math.cos(a), y + 170 * math.sin(a)), 12, 401 + k)
        for k in range(3):   # dropped narrow Nandi shields, painted crimson/cream
            x, y = 380 + k * 330, 1100 + (k % 2) * 520; r = rng.uniform(-0.6, 0.6)
            S_ = ellipse_pts(x, y, 70, 190, 24, rot=r)
            svg.add(fillp(S_, CREAM), fillp(ellipse_pts(x, y, 34, 150, 20, rot=r), RED), fillp(ellipse_pts(x, y, 12, 60, 14, rot=r), INK), ink(np.vstack([S_, S_[:1]]), w=4, seed=410 + k))
        for k in range(3): dust(svg, 400 + k * 300, 1500, ((lt * 0.5 + k * 0.33) % 1.0), seed=420 + k, n=8, R=200, col=GOLD_L)
    cam = dict(x=lerp(-60, 60, ease(lt / 2.1)), y=0, z=1.02 + 0.05 * ease(lt / 2.1), r=0.04 * ease(lt / 2.1))
    return dict(cam=cam, blur=0, chars=[], fx=fx)

def n_elders(lt):
    def fx(svg):
        fx_, fy = 760, 1720
        svg.add('<circle cx="%d" cy="%d" r="260" fill="%s" fill-opacity="0.18"/>' % (fx_, fy - 40, GOLD))
        SETS.fire(svg, fx_, fy, 0.9, lt + 2, seed=430)
        for k, (dx, dy, s_, f_) in enumerate([(-300, 40, 1.25, 1), (300, 40, 1.25, -1), (-170, -60, 0.95, 1), (170, -60, 0.95, -1)]):
            x, y = fx_ + dx, fy + dy; col = hexmix(COBALT_D, INK, 0.3)
            B = cr([(x - 70 * s_, y), (x - 60 * s_, y - 120 * s_), (x - 20 * s_, y - 160 * s_), (x + 25 * s_, y - 160 * s_), (x + 60 * s_, y - 110 * s_), (x + 75 * s_, y)], closed=True)
            svg.add(fillp(B, col), '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x + f_ * 6 * s_, y - 190 * s_, 30 * s_, col))
            svg.add(ink([(x + f_ * 58 * s_, y - 110 * s_), (x + f_ * 72 * s_, y - 10 * s_)], w=4 * s_, seed=431 + k, color=GOLD_L, taper=0.3))
            svg.add(ink([(x + f_ * 30 * s_, y - 210 * s_), (x + f_ * 36 * s_, y - 180 * s_)], w=3.5 * s_, seed=435 + k, color=GOLD_L, taper=0.3))
            hb = 0.04 * math.sin(lt * 3 + k)   # heads nod as they plot
            svg.add(ink([(x + f_ * 38 * s_, y - 140 * s_), (x + f_ * (110 + 30 * hb * 20) * s_, y - 70 * s_)], w=9 * s_, seed=439 + k, color=col, taper=0.1))
    cam = dict(x=0, y=lerp(380, 330, ease(lt / 1.7)), z=1.18 + 0.1 * ease(lt / 1.7), r=0.0)
    return dict(cam=cam, blur=0, chars=[], fx=fx)

def n_gift(lt):
    e, en, tc = pick(lt, [(0, "smug", {"look": (-0.7, 0.0)}), (0.7, "smug", {"look": (0.3, -0.1)})], blink=(3, 0.2))
    shake_no = 0.05 * math.sin(lt * 11) * math.exp(-lt * 1.6)
    cam = dict(x=0, y=0, z=1.08, r=0.0)
    return dict(cam=cam, bgx=-60, blur=9, chars=[C(char("luanda", 780, 1200, 340, e, en, turn=-0.15 + rq(shake_no * 3, 0.05), stone=0.2), rot=shake_no * 0.4 + spring(lt, tc, 0.02))])

def n_cook(lt):
    op = rq(0.1 + 0.4 * abs(math.sin(lt * 8)) * (lt > 0.95), 0.1)
    e, en, tc = pick(lt, [(0, "warm", {"look": (0.5, 0.4), "open": op})], blink=(2.0, 0.6))
    en += "%.1f" % op
    fl = 0.5 + 0.5 * math.sin(lt * 17) * math.sin(lt * 5.3)
    def fx(svg):
        SETS.fire(svg, 960, 2060, 1.0, lt + 1, seed=440)
        cook_pot(svg, 960, 2010, 1.25, lt, seed=441)
    cam = dict(x=40, y=60, z=1.06 + 0.04 * ease(lt / 2), r=0.0)
    return dict(cam=cam, blur=3, chars=[C(char("bride", 640, 1180, 270, e, en, turn=0.25, light=1), grade=dict(mul=(1.06 + 0.04 * fl, 0.9, 0.78)), rot=0.02 * math.sin(lt * 4))], fx=fx)

def n_watch(lt):
    e, en, tc = pick(lt, [(0, "sly", {"look": (0.0, 0.0)}), (0.3, "sly", {"look": (-0.8, 0.15), "lid": 0.55})], blink=None)
    cam = dict(x=0, y=0, z=1.02 + 0.12 * ease(lt / 1.0), r=0.0)
    return dict(cam=cam, blur=8, chars=[C(char("bride", 760, 1080, 470, e, en, turn=0.1, light=1), grade=WARM, rot=spring(lt, tc, 0.015))])

def n_fever(lt):
    e, en, tc = pick(lt, [(0, "pain", {"lid": 0.7}), (0.9, "pain", {"lid": 0.85, "open": 0.4})], blink=None)
    pulse = 0.5 + 0.5 * math.sin(lt * 7)
    def fx(svg):
        rng = np.random.default_rng(450)
        for i in range(int(12 * ease(lt / 1.2) + 3)):
            x = rng.uniform(480, 1060); y = rng.uniform(560, 1500)
            svg.add(*crack(x, y, 451 + i, length=110, ang=rng.uniform(30, 150), depth=2, w=3.2, color=hexmix(RED, GOLD_L, 0.4), op=0.45 + 0.4 * pulse))
        for i in range(6):
            y = 640 + i * 40 + ((lt * 120 + i * 37) % 200)
            svg.add(sparkle(560 + i * 85, y, 6, color="#fff6e8"))
    sx, sy = shake(lt, [0.0, 0.9], 4)
    cam = dict(x=sx, y=sy, z=1.04 + 0.05 * ease(lt / 1.7), r=0.0)
    return dict(cam=cam, blur=8, chars=[C(char("luanda", 780, 1120, 460, e, en, turn=-0.15, light=1, crown=False, stone=0.5), grade=dict(mul=(1.12 + 0.08 * pulse, 0.84, 0.74)))], fx_char=fx)

def n_knows(lt):
    e, en, tc = pick(lt, [(0, "sly", {"look": (-0.5, 0.2)}), (0.25, "resolve", {"look": (0.0, 0.0)})], blink=None)
    cam = dict(x=0, y=0, z=1.0 + 0.14 * ease(lt / 0.9), r=0.0)
    return dict(cam=cam, blur=8, chars=[C(char("bride", 760, 1120, 380, e, en, turn=0.0, light=1), grade=WARM, rot=spring(lt, tc, 0.02))])

def n_aim(lt):
    e, en, tc = pick(lt, [(0, "fierce", {"look": (0.6, 0)}), (0.7, "neutral", {"look": (-0.7, 0.3)}), (1.3, "fear", {"look": (0.2, 0.6)})], blink=(5, 0.2))
    def back(svg):
        for k, th in enumerate((0.3, 0.9)):
            u = lt - th
            if 0 <= u < 0.8:
                c = np.array([1500 - u * 1500, 900 + u * 900]); d = np.array([-0.8, 0.6])
                spear(svg, c - d * 400, c + d * 400, w=10, seed=460 + k)
    cam = dict(x=0, y=0, z=1.06, r=0.0)
    return dict(cam=cam, bgx=100, blur=7, back=back, chars=[C(char("luanda", 760, 1180, 330, e, en, turn=0.05, stone=0.25), rot=spring(lt, tc, 0.025))])

def n_ground(lt):
    sway = 0.06 * math.sin(lt * 3)
    def fx(svg):
        hit = np.array(man_shadow(svg, 980, 2150, 150, rot=-0.42, skew=0.25, sway=sway * 4))
        for k, (ang, d0) in enumerate([(-2.2, 560), (-0.9, 600), (2.4, 620), (0.6, 580)]):
            d = np.array([math.cos(ang), math.sin(ang)]); r = d0 - 260 * ease(lt / 1.6) + 15 * math.sin(lt * 5 + k)
            tip = hit + np.array([(k - 1.5) * 60, (k % 2) * 80]) + d * r
            spear(svg, tip + d * 1100, tip, w=18, seed=470 + k)
    cam = dict(x=0, y=60, z=1.0 + 0.08 * ease(lt / 1.6), r=0.0)
    return dict(cam=cam, blur=0, chars=[], fx=fx)

def n_rockman(lt):
    def fx(svg):
        rock_shadow(svg, 0.6)
        for i in range(5):
            x0 = 300 + i * 190 + 15 * math.sin(lt * 2 + i)
            svg.add(ink([(x0, 1708 + 3 * math.sin(lt * 3 + i)), (x0 + 70, 1704)], w=2.6, seed=480 + i, color=CREAM, op=0.9, taper=0.45))
    cam = dict(x=lerp(260, -240, ease(lt / 1.55)), y=330, z=1.55, r=0.0)
    return dict(cam=cam, blur=0, chars=[], fx=fx)


def _find(phrase, after=0.0):
    ws = [w["w"].lower().strip('",.:;!?') for w in WORDS]; ph = phrase.lower().split()
    for i in range(len(ws) - len(ph) + 1):
        if WORDS[i]["s"] >= after - 1e-3 and ws[i:i + len(ph)] == ph: return WORDS[i]["s"]
    raise KeyError(phrase)

WORDS = _json.load(open(_os.path.join(_A, "words.json")))
END = round(WORDS[-1]["e"] + 1.0, 2)

# (start phrase, set, fn, native length or None, framing, subject, face, action, camera, words)
_V4 = [
    (None, "battle", s1, 2.05, "MCU", "Luanda, chest-up, golden hour", "fierce > smug", "spears glance off his shoulder and chest in sparks", "push-in, impact shakes", "Spears bounce off his body."),
    ("this is luanda", "battle", s3, 1.28, "LOW-ANGLE MCU", "Luanda against the sky, plume crown", "fierce > smug, chin lifts", "head lifts with overshoot", "tilt up, horizon pushed low", "This is Luanda Magere,"),
    ("the luo warrior", "battle", s4, 2.48, "INSERT", "his forearm and fist", "-", "fist clenches; stone cracks spread", "slow push + roll", "the Luo warrior whose flesh is stone."),
    ("on the plains", "battle", n_plains, None, "WIDE", "the plains: long-horned cattle grazing", "-", "cattle graze and amble, birds cross", "slow pan + push", "On the plains by Lake Victoria,"),
    ("the luo and the nandi", "battle", n_raid, None, "WIDE", "a raid: cattle stampede, raiders chasing", "-", "herd and runners race right to left in dust", "fast pan with the herd", "the Luo and the Nandi raid each other's cattle."),
    ("and every raid", "battle", s5, 2.16, "CU (reaction)", "Nandi warrior with a broken spear", "resolve > frustration > anger", "jaw sets", "lateral drift", "And every raid ends the same way."),
    ("luanda walks into", "battle", n_walk, None, "WIDE, BACKLIT", "Luanda walking alone into the Nandi line, full figure", "-", "three spears hit him and ricochet in sparks", "low tracking shot", "Luanda walks into the Nandi spears alone,"),
    ("and walks out", "battle", n_smug, None, "CU", "Luanda unscathed, broken shafts falling", "fierce > smug", "chin lift, dust settles", "push-in", "and walks out without a scratch."),
    ("his people sing", "battle", n_sing, None, "CU (reaction)", "Luo elder singing his name", "joy, singing", "head bobs to the song", "push-in", "His people sing his name."),
    ("his enemies whisper", "night", n_whisper, None, "CU (reaction)", "Nandi warrior at dusk", "fear, whispering", "eyes dart sideways", "drift", "His enemies whisper it."),
    ("the nandi lose", "ground", n_debris, None, "TOP-DOWN INSERT", "broken spears and dropped Nandi shields on the grass", "-", "dust drifts across the debris", "drift + roll", "The Nandi lose battle after battle."),
    ("so their elders", "night", n_elders, None, "WIDE", "Nandi elders in council around a night fire", "-", "fire flickers, heads lean in", "push-in", "So their elders change tactics."),
    ("if they cannot", "battle", s6, 2.31, "MS", "the bride walks into frame", "neutral > sly > warm", "walks in, collars catch the light", "slow push-in", "If they cannot beat him, they will send him a gift: a beautiful bride."),
    ("the luo elders warn", "battle", s7, 1.15, "CU (reaction)", "Luo elder warns", "warning", "wags a pointed finger", "push-in", "The Luo elders warn him:"),
    ("never trust", "battle", n_gift, None, "CU", "Luanda waves the warning off", "smug, looks away", "small head shake", "hold", "never trust a gift from your enemy."),
    ("he marries", "battle", s8, 1.12, "TWO-SHOT", "Luanda and the bride", "smug/warm", "heads turn toward each other", "push-in", "He marries her anyway."),
    ("she cooks", "hut", n_cook, None, "MS", "the bride by the cooking pot, singing", "warm, singing", "steam rises, fire flickers", "slow push", "She cooks for him. She sings for him."),
    ("and she watches", "hut", n_watch, None, "ECU", "the bride's eyes", "sly", "eyes slide sideways", "punch-in", "And she watches."),
    ("then one season", "hut", s9, 1.10, "MS (high)", "Luanda lying sick under a blanket", "weak", "slow breathing, firelight", "push down/in", "Then one season, he falls sick."),
    ("fever burns", "hut", n_fever, None, "ECU", "Luanda in fever", "pain", "glowing cracks pulse across his skin, sweat", "creep-in, tremor", "Fever burns through the stone."),
    ("he calls her", "hut", s10, 1.20, "ECU", "Luanda's face in firelight", "whisper", "lips move", "creep-in", "He calls her close and whispers his secret:"),
    ("my body cannot", "hut", s11, 1.90, "CU (reaction)", "the bride listening; his shadow on the wall", "neutral > sly", "eyes flick to the shadow", "drift", "\"My body cannot be cut. Treat my shadow, not my body.\""),
    ("she takes a knife", "hut", s12, 2.33, "INSERT", "his shadow on the wall; her knife", "-", "the cut seeps, then gushes on 'bleeds'", "punch-in on 'bleeds'", "She takes a knife to his shadow on the wall. And the shadow bleeds."),
    ("now she knows", "hut", n_knows, None, "CU", "the bride", "sly > resolve", "looks straight at us", "push-in", "Now she knows."),
    ("that night", "night", s13, 2.11, "WIDE", "the bride runs to the Nandi fire", "-", "runs from the foreground; the fire flares on 'tells'", "pan + rise", "That night, she runs home to the Nandi, and tells."),
    ("at the next battle", "battle", s14, 1.29, "CU", "Nandi warrior, spear raised", "roar", "lifts spear, roars", "punch-in", "At the next battle,"),
    ("the nandi do not aim", "battle", n_aim, None, "MCU", "Luanda; spears fly past behind him", "fierce > puzzled > fear", "looks around, then down", "hold", "the Nandi do not aim at Luanda."),
    ("they aim at the ground", "ground", n_ground, None, "TOP-DOWN INSERT", "four spears close in on his shadow", "-", "spear points creep toward the shadow", "slow push", "They aim at the ground beside him."),
    ("a spear finds", "ground", s15, 2.05, "TOP-DOWN INSERT", "a spear strikes the shadow", "-", "crimson splash, dust", "snap zoom + shake", "A spear finds his shadow on the grass."),
    ("the stone warrior", "battle", s16, 2.76, "CU (Dutch)", "Luanda falls and turns to stone", "pain > eyes close", "tilts and falls; skin greys, cracks spread", "follow down, Dutch angle", "The stone warrior falls, and becomes stone."),
    ("they say he still", "river", s17, 1.86, "WIDE", "the Sondu river rock at dawn; his shadow fades in on it", "-", "ripples, mist, reeds sway", "slow push", "They say he still lies by the river at Sondu:"),
    ("a rock in the shape", "river", n_rockman, None, "TRACKING", "along the rock from feet to plume crown", "-", "water laps, shadow lies on the stone", "lateral track", "a rock in the shape of a man."),
    ("beaten not by", "river", s18, 1.50, "CU (reaction)", "the bride at dawn", "grief, a tear", "eyes lower then lift", "slow push", "Beaten not by spears,"),
    ("but by a secret", "river", s19, 2.18, "DETAIL", "his cowrie band and a broken spear on the rock", "-", "glints, fade to black", "slow push, fade", "but by a secret."),
]

SHOTS = []
_t = 0.0
for k, (ph, st, fn, nat, fr, subj, face, act, camx, words) in enumerate(_V4):
    t0 = 0.0 if ph is None else _find(ph, _t) - 0.12
    SHOTS.append(Shot(t0, None, st, fr, subj, face, act, camx, "", fn, words)); SHOTS[-1].nat = nat; _t = t0 + 0.2
for k, x in enumerate(SHOTS):
    x.t1 = SHOTS[k + 1].t0 if k + 1 < len(SHOTS) else END
    if x.nat:
        kk = x.nat / (x.t1 - x.t0)
        x.fn = (lambda f, kk: (lambda lt: f(lt * kk)))(x.fn, kk)
    prev = SHOTS[k - 1].set if k else None
    x.trans = "cold open" if k == 0 else ("6-frame dissolve" if x.set == "river" and prev != "river" else ("WHIP" if x.set != prev else "cut"))
    if x.words.startswith("That night"): x.cap_y = 760
# fade the very end over the tail
