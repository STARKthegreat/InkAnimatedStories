"""Shot list v6 for 'He Couldn't Be Killed Until He Got Married'.
Every cut is anchored to the first word of its line, and key actions inside a shot are anchored to words too, so
nothing is time-stretched. Figures are posed on twos (15 poses a second) under a 30 fps camera, like a drawn cel film.
Set coordinates: frame centre at rest = (750, 1250); the horizon is near y = 1392."""
import json, math, os
import numpy as np
from kit import *
from cast import *
from props import *
from cattle import cow
from body import figure, HIDE, HIDE_D
from side import side, run, walk, speed, poses, act_ease, mix
import kit
import sets as SETS

_A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio")
WORDS = json.load(open(os.path.join(_A, "words.json")))
END = round(WORDS[-1]["e"] + 1.6, 2)
_ws = [w["w"].lower().strip('",.:;!?') for w in WORDS]

def find(phrase, after=0.0):
    ph = phrase.lower().split()
    for i in range(len(_ws) - len(ph) + 1):
        if WORDS[i]["s"] >= after - 1e-3 and _ws[i:i + len(ph)] == ph: return WORDS[i]["s"]
    raise KeyError(phrase)

WARM = dict(mul=(1.06, 0.93, 0.8))
NIGHT = dict(mul=(0.66, 0.72, 1.0), add=(4, 6, 20))
FIRELIT = dict(mul=(1.02, 0.84, 0.82), add=(4, 2, 10))
DAWN = dict(mul=(0.98, 0.96, 1.02))

# ------------------------------------------------------------------ helpers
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

def char(fnname, cx, cy, S, e, ename, turn=0.0, light=-1, **kw):
    fn = {"luanda": luanda_bust, "bride": bride_bust, "elder": elder_bust, "warrior": warrior_bust, "luanda_head": luanda_head, "bride_head": bride_head}[fnname]
    turn = rq(turn)
    key = (fnname, cx, cy, S, ename, turn, light, tuple(sorted(kw.items())))
    return key, (lambda svg: fn(svg, cx, cy, S, e, turn=turn, light=light, **kw))

def C(key_draw, dx=0, dy=0, rot=0.0, sc=1.0, pivot=(750, 1250), grade=None, stone=0.0, breath=0.0):
    return dict(key=key_draw[0], draw=key_draw[1], dx=dx, dy=dy, rot=rot, sc=sc, pivot=pivot, grade=grade, stone=stone, breath=breath)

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

def s4(lt):
    rise = ease(lt / 0.55); st = ease((lt - 0.9) / 1.2)
    def fx(svg):
        fist_arm(svg, 780, lerp(2700, 1250, rise), 1.9, -math.pi / 2 - 0.12, clench=1.0 if lt > 0.75 else 0.0, stone=st, seed=90)
        if 0.75 <= lt < 1.2: sparks(svg, 800, 1000, (lt - 0.75) / 0.45, seed=91, n=10, R=120, col=CREAM)
    sx, sy = shake(lt, [0.78], 8)
    cam = dict(x=sx, y=sy, z=1.0 + 0.05 * ease(lt / 2.4), r=0.03 * math.sin(lt * 0.8))
    return dict(cam=cam, blur=9, chars=[], fx=fx)

def s10(lt):
    op = 0.1 + 0.22 * abs(math.sin(lt * 14))
    e, en, tc = pick(lt, [(0, "whisper", {"open": rq(op, 0.05)})], blink=(1.6, 0.9))
    en += "%.2f" % rq(op, 0.05)
    fl = 0.5 + 0.5 * math.sin(lt * 19) * math.sin(lt * 4.1)
    cam = dict(x=0, y=0, z=1.0 + 0.05 * ease(lt / 1.2), r=0.0)
    return dict(cam=cam, blur=7, chars=[C(char("luanda", 780, 1120, 520, e, en, turn=-0.25, light=1, crown=False), grade=dict(mul=(1.06 + 0.05 * fl, 0.92 + 0.03 * fl, 0.78)))])

def s11(lt):
    e, en, tc = pick(lt, [(0, "neutral", {"look": (-0.4, 0.1)}), (0.55, "sly", {"look": (0.8, 0.0)}), (1.35, "sly", {"look": (0.8, 0.4), "lid": 0.5})], blink=(2.2, 0.5))
    fl = math.sin(lt * 15) * 0.5 + 0.5
    def back(svg):
        luanda_shadow(svg, 1150 + 6 * math.sin(lt * 9), 1450, 95, rot=0.05, col=hexmix(COBALT_D, INK, 0.2), op=0.55 + 0.1 * fl)
    cam = dict(x=lerp(-30, 30, ease(lt / 1.9)), y=0, z=1.02, r=0.0)
    return dict(cam=cam, blur=3, back=back, chars=[C(char("bride", 650, 1150, 320, e, en, turn=0.25, light=-1), rot=spring(lt, tc, 0.02), grade=dict(mul=(1.05 + 0.04 * fl, 0.9, 0.78)))])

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

def s18(lt):
    e, en, tc = pick(lt, [(0, "sad", {"look": (-0.3, 0.5)}), (0.9, "sad", {"look": (0.2, 0.1), "lid": 0.4})], blink=(2.5, 0.2))
    def fx(svg):
        y = 1150 + 30 + lt * 110
        svg.add(sparkle(706 + 0.27 * 320 * 0 - 75, y, 9, color="#fffaf0"))
        P = np.array([(631, y - 10), (639, y + 10), (631, y + 20), (623, y + 10)])
        svg.add(fillp(cr(P, closed=True), hexmix(CREAM, COBALT_L, 0.4), 0.85))
    cam = dict(x=0, y=0, z=1.02 + 0.06 * ease(lt / 1.5), r=0.0)
    return dict(cam=cam, blur=7, chars=[C(char("bride", 760, 1150, 320, e, en, turn=-0.1, light=-1), grade=DAWN, breath=lt)], fx=fx)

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

# ================================================================== v5 staging
def act(name, lt, fn, grade=None, rim=True, **k):
    """A full-figure performance, redrawn on twos."""
    q = round(int(lt * 15 + 1e-6) / 15, 4)
    def draw(svg):
        kit.BOIL[0] = (int(round(q * 15)) // 2 % 4) * 1.7            # re-traced line: the ink breathes a little on fours
        try: fn(svg, q)
        finally: kit.BOIL[0] = 0.0
    return dict(key=(name, q), draw=draw, dx=0, dy=0, rot=0.0, sc=1.0, pivot=(750, 1250), grade=grade, stone=0.0, rim=rim, still=True, **k)

def cast_shadow(*spec, col=None, op=0.42):
    """Long evening shadows on the ground: spec = (x, y, u, length in u, half width in u), falling away from the low sun at left."""
    def f(svg, t=0):
        for x, y, u, L, w in spec:
            c = col or hexmix(COBALT_D, VIOLET, 0.4)
            svg.add(fillp(ellipse_pts(x + 0.2 * u, y + 0.02 * u, 1.35 * u * max(w, 0.7), 0.24 * u, 20), c, op),
                    fillp(cr([(x - w * u * .7, y - 4), (x + L * .4 * u, y + 0.22 * u), (x + L * .8 * u, y + 0.62 * u), (x + L * u, y + 0.95 * u), (x + L * .92 * u, y + 1.2 * u), (x + L * .6 * u, y + 0.95 * u), (x + w * u * .4, y + 0.3 * u)], closed=True), c, op))
    return f

def item_spear(up=5.2, down=3.4, w=0.13, tilt=0.06, blade=1.0, rel=None):
    """Spear held in the fist. rel = fixed angle in radians (screen), otherwise near vertical."""
    def f(svg, p, a, u):
        d = np.array([math.sin(tilt), -math.cos(tilt)]) if rel is None else np.array([math.cos(rel), math.sin(rel)])
        spear(svg, np.array(p) - d * down * u, np.array(p) + d * up * u, w=w * u, seed=5, blade=blade * u / 95)
    return f

def bind(items, u): return {k: (lambda s, p, a, f=f: f(s, p, a, u)) for k, f in items.items()}

def item_shield(who="luo", s=1.0, dx=0.0): return lambda svg, p, a, u: SETS.shield(svg, p[0] + dx * u, p[1] + 0.1 * u, s * u / 100, 0.05, seed=31, who=who, outline_=True)

def item_whisk(t):
    def f(svg, p, a, u):
        d = np.array([math.sin(0.5 * math.sin(t * 9)), -1.0]); q = np.array(p) + d * 0.7 * u
        svg.add(ink([np.array(p) - d * 0.4 * u, q], w=0.13 * u, seed=7, color=WOOD, taper=0.02))
        for k in range(16): svg.add(ink([q, q + [(k - 8) * 0.05 * u - 0.5 * u * math.cos(t * 9), -0.45 * u], q + [(k - 8) * 0.1 * u - 1.0 * u * math.cos(t * 9), -0.3 * u + abs(k - 8) * 0.05 * u]], w=0.055 * u, seed=8 + k, color=CREAM if k % 3 else CREAM_D, taper=0.5))
    return f

def tuft_stream(svg, lt, v, y0, y1, n, seed, cols=(GOLD_D, "#7d4d16", GOLD_L), s=1.0):
    """Grass at foot level rushing past at the figure's true ground speed, so running feet grip instead of sliding."""
    rng = np.random.default_rng(seed); W_ = 1700
    for i in range(n):
        y = rng.uniform(y0, y1); k = 0.7 + 0.8 * (y - y0) / max(1, y1 - y0); x = (rng.uniform(0, W_) - v * lt * k) % W_ - 100
        for j in range(5): a = rng.normal(0, 0.3); L = 46 * k * s; svg.add(ink([(x + j * 4, y), (x + j * 4 + a * L, y - L)], w=5 * k * s, seed=i * 7 + j, color=cols[(i + j) % len(cols)], taper=0.5, wob=0.1))

def motes(svg, lt, seed, n=16, col=GOLD_L):
    rng = np.random.default_rng(seed)
    for i in range(n): svg.add(sparkle(rng.uniform(230, 1270) + 14 * math.sin(lt * 2 + i), rng.uniform(500, 2150) - lt * rng.uniform(30, 90), rng.uniform(4, 9) * (0.6 + 0.4 * math.sin(lt * 5 + i)), color=col))

def villagers(svg, t, u, y, xs, seed=0):
    """A clapping, jumping crowd turned towards the middle: crouch, spring, hang, land."""
    for i, x in enumerate(xs):
        ph = (t * 1.05 + i * 0.19) % 1.0; who = ("warrior", "bride")[i % 2]; op = rq(0.2 + 0.4 * abs(math.sin(ph * 12)), 0.1)
        up = math.sin(math.pi * (ph - .3) / .45) if .3 < ph < .75 else 0.0; cr_ = .42 * math.exp(-((ph - .18) / .09) ** 2) + .3 * math.exp(-((ph - .84) / .07) ** 2); cl = .5 * abs(math.cos(2 * math.pi * ph))
        side(svg, who, x, y, u, "warm", dict(open=op), feet=((-.18, -.62 * up), (.2, -.56 * up)), pitch=(.75 * up, .65 * up), hip=(-.15 * cr_, cr_ - .62 * up), lean=.04 + .3 * cr_, neck=-.12 + .1 * cr_, hands=((1.35, .35 - cl), (1.2, .25 + cl)), hand_ang=(-.5, -.3), kinds=("flat", "flat"),
             facing=1 if x < 750 else -1, crown=False, collars=False, seed=seed + i * 50, wind=.25 * up, t=t, cloth_c=[(COBALT, COBALT_D), (CREAM, hexmix(CREAM, VIOLET, .42)), (HIDE, HIDE_D), (GOLD, GOLD_D)][i % 4])

def v5_hero(lt, S):
    t = ease((lt - 0.55) * 3)
    def d(svg, q):
        e = ("fierce", dict(look=(0.2, -0.2))) if q < 0.75 else ("smug", dict(look=(-0.2, 0.0)))
        figure(svg, "luanda", 750, 2330, 160, e[0], e[1], turn=0.12, stone=0.4, feet=((-0.85, 0), (0.95, 0)), hands=((-0.75, 2.2), (0.95, 1.75)), front="both", head_tilt=-0.05 * ease((q - 0.7) * 4) + spring(q, 0.75, 0.03),
               lean=0.0, items=bind({"R": item_spear(4.6, 4.6), "L": item_shield(s=1.5, dx=-0.15)}, 160), seed=10)
    cam = dict(x=0, y=lerp(250, -130, ease(lt / (S.d * 0.8))), z=1.12, r=0.0)
    return dict(cam=cam, bgy=-150, blur=2, chars=[act("hsh", 0, cast_shadow((750, 2330, 160, 6, 1.2)), rim=False), act("hero", lt, d)])

def v5_plains(lt, S):
    H = [(420, 1640, 150, 1, 0, 0.0), (1030, 1660, 160, -1, 1, 1.0), (760, 1720, 175, 1, 3, 1.0), (330, 1850, 215, 1, 2, 1.0), (1120, 1900, 235, -1, 4, 0.0), (690, 2010, 265, 1, 1, 0.0)]
    def d(svg, q):
        for i, (x, y, h, f, c, g) in enumerate(H): cow(svg, x + (0 if g else f * q * h * 0.42), y, h, f, seed=20 + i, phase=0.0 if g else q * 1.05 + i * .3, graze=g * (0.92 + 0.08 * math.sin(q * 5 + i)), coat=c)
    def herd(svg, q):
        side(svg, "elder", 1010, 1625, 34, "neutral", facing=-1, hands=((1.1, .7), (1.0, 1.0)), neck=.04 * math.sin(q * 2), items=bind({1: lambda s, p, a, u: shaft(s, (p[0] + 4, p[1] + 2.6 * u), (p[0] - 4, p[1] - 2.2 * u), 5, 3)}, 34), t=q, seed=60)
    sh = cast_shadow(*[(x + (0 if g else f * lt * h * 0.42), y, h * 0.42, 3.0, 1.1) for x, y, h, f, c, g in H], (1010, 1625, 34, 5, 1))
    cam = dict(x=lerp(-90, 60, ease(lt / S.d)), y=130, z=1.02 + 0.05 * ease(lt / S.d), r=0.0)
    return dict(cam=cam, blur=0, chars=[act("plsh", lt, sh, rim=False), act("plh", lt, herd), act("pl", lt, d)])

def v5_raid(lt, S):
    v = speed("warrior", "run") * 82 * 1.75
    def d(svg, q):
        for i, (x, y, h, c) in enumerate([(1010, 1700, 190, 3), (640, 1735, 200, 0), (1190, 1840, 235, 1), (800, 1880, 250, 4), (1010, 1990, 280, 2)]): cow(svg, x + 60 * math.sin(q * 1.6 + i * 2) + 70 * q, y, h, 1, seed=30 + i, phase=q * 1.75 + i * 0.23, run=True, coat=c)
    def r(svg, q):
        for i, (x, y, u) in enumerate(((200, 1830, 66), (430, 2020, 82))):
            p = run("warrior", q * 1.75 + i * 0.4, arms=False); b = .16 * math.sin(4 * math.pi * (q * 1.75 + i * .4))
            side(svg, "warrior", x + 90 * q, y, u, "roar", dict(open=rq(.7 + .3 * math.sin(q * 11 + i), .1)), **p, hands=((-.35, -2.55 + b), (1.5, .5 - b)), elbow=(-1, 1), items=bind({0: item_spear(4.4, 3.2, rel=-0.1 + .05 * b)}, u), wind=.85, t=q + i, seed=70 + i * 9)
    def fx(svg):
        tuft_stream(svg, lt, v, 2040, 2330, 24, 5, s=1.3)
        for k in range(9): dust(svg, 1260 - ((lt * v + k * 170) % 1500), 1880 + (k % 3) * 70, ((lt * 1.3 + k * 0.21) % 1.0), seed=330 + k, n=7, R=150, col=hexmix(CREAM_D, GOLD, 0.4))
    sx, sy = shake(lt, [k * 0.29 for k in range(9)], 5)
    cam = dict(x=lerp(-150, 130, lt / S.d) + sx, y=150 + sy, z=1.05, r=0.012 * math.sin(lt * 7))
    return dict(cam=cam, bgx=lerp(-60, 60, lt / S.d), blur=1.5, chars=[act("rdsh", lt, cast_shadow(*[(x + 70 * lt, y, h * .42, 3, 1.1) for x, y, h in ((1010, 1700, 190), (640, 1735, 200), (1190, 1840, 235), (800, 1880, 250), (1010, 1990, 280))]), rim=False), act("rd", lt, d), act("rdw", lt, r)], fx=fx)

def runaway(svg, q, x, y, u, i, back=True):
    """Flat-out sprint away from him; every few steps one of them throws a look over the shoulder."""
    look = back and (i == 1 or (q + i * .35) % 1.5 < .75)
    side(svg, "warrior", x, y, u, "shock" if i % 2 else "fear", dict(look=(0.5, 0)) if look else {}, **run("warrior", q * 1.8 + i * 0.37), look_back=look, wind=1.0, t=q + i, seed=80 + i * 9)

def v5_flee(lt, S):
    def far(svg, q): figure(svg, "luanda", 395, 1650, 46, "smug", turn=0.3, feet=((-0.8, 0), (0.8, 0)), hands=((-0.45, 3.02), (0.45, 3.02)), elbow=(1, 1), front="none", seed=11)
    def d(svg, q):
        for i, (x, y, u, v) in enumerate(((640, 1800, 72, 90), (560, 1960, 96, 160), (930, 2110, 116, 120))): runaway(svg, q, x + v * q, y, u, i)
    def fx(svg):
        tuft_stream(svg, lt, 600, 2140, 2360, 20, 6, s=1.4)
        SETS.shield(svg, 1120 - lt * 420, 2050, 0.9, 1.2 + lt * 3, seed=3, who="nandi", outline_=True)
        for k in range(5): dust(svg, 760 + k * 90 - ((lt * 500 + k * 130) % 700), 1990 + (k % 2) * 110, ((lt * 1.6 + k * 0.23) % 1.0), seed=340 + k, n=7, R=130, col=hexmix(CREAM_D, GOLD, 0.4))
    cam = dict(x=lerp(-40, 110, lt / S.d), y=130, z=1.04, r=0.0)
    return dict(cam=cam, bgx=lerp(0, 90, lt / S.d), blur=1, chars=[act("flsh", lt, cast_shadow((395, 1650, 46, 9, 1.2)), rim=False), act("flfar", lt, far), act("fl", lt, d)], fx=fx)

def v5_walk(lt, S):
    u, f, am = 122, 0.74, .6; v = speed("luanda", "walk", am) * u * f; X = lambda t: 690 + v * (t - S.d / 2); Y = 2190; hits = [0.5, S.at("the nandi spears") + 0.45, S.at("alone") + 0.25]
    def d(svg, q):
        fl = sum(spring(q, h, 0.07, 16, 9) for h in hits); p = walk("luanda", q * f + 0.1, am); p["lean"] += .02 - fl; p["bob"] += fl * 1.4
        side(svg, "luanda", X(q), Y, u, "fierce" if q < hits[-1] else "smug", **p, stone=0.4, wind=.22, t=q, seed=10)
    def line(svg, q):
        ready = dict(hands=((.3, 1.4), (1.2, .9)), lean=.0, hip=(0, .12), feet=((-.55, 0), (.6, 0)), neck=.0)
        cock = dict(hands=((-1.5, -.7), (2.0, .1)), lean=-.22, hip=(-.3, .2), feet=((-.85, 0), (.75, 0)), neck=.1)
        loose = dict(hands=((2.2, .5), (-.4, 1.6)), lean=.42, hip=(.45, .35), feet=((-.95, 0), (.95, 0)), neck=-.2)
        for i, (x, y, k) in enumerate(((1395, 1720, 62), (1290, 1665, 52), (1190, 1630, 45))):
            h = hits[i]; p = poses(q, [(0, 1, ready), (h - .95, .4, cock), (h - .42, .16, loose), (h + .35, .5, ready)]); armed = q < h - .36
            its = {1: item_shield("nandi", 0.85)}
            if armed: its[0] = item_spear(3.4, 2.6, rel=-.05 if q > h - .75 else -1.3)
            side(svg, "warrior", x, y, k, "roar" if h - .6 < q < h + .2 else ("fierce" if q < h else "shock"), facing=-1, **p, elbow=(-1, 1), items=bind(its, k), wind=.15, t=q, seed=90 + i)
    def fx(svg):
        for k, th in enumerate(hits):
            hit = np.array([X(th) + 0.6 * u, Y - 5.6 * u + k * 60]); st = np.array([1340 - k * 90, 1500 - k * 40]); dd = (hit - st) / np.hypot(*(hit - st))
            if th - 0.32 < lt < th: tip = hit - dd * (th - lt) * 2200; spear(svg, tip - dd * 520, tip, w=11, seed=360 + k)
            elif th <= lt < th + 0.75:
                w = lt - th; c = hit + np.array([260 + 90 * k, -420]) * w + np.array([0, 1300]) * w * w; a = math.atan2(dd[1], dd[0]) + w * 10 * (1 if k % 2 else -1); e = np.array([math.cos(a), math.sin(a)]); spear(svg, c - e * 260, c + e * 260, w=11, seed=360 + k)
            sparks(svg, hit[0], hit[1], (lt - th) / 0.45, seed=370 + k, n=16, R=190)
    sx, sy = shake(lt, hits, 9)
    cam = dict(x=lerp(-140, 70, lt / S.d) + sx, y=90 + sy, z=1.03, r=0.0)
    return dict(cam=cam, bgx=-60, blur=1, chars=[act("wksh", lt, lambda s, q: cast_shadow((X(q), Y, u, 6, 1.1), (1395, 1720, 62, 4, .8), (1290, 1665, 52, 4, .8), (1190, 1630, 45, 4, .8))(s), rim=False), act("wkl", lt, line), act("wk", lt, d)], fx=fx)

def v5_unscathed(lt, S):
    b = [0.35, 0.72, 1.05]
    def d(svg, q):
        s = 0.35 * math.sin(max(0, q - 0.2) * 17) * (1 if q < 1.2 else 0); up = ease(q * 4) * (1 - ease((q - 1.25) * 4))
        figure(svg, "luanda", 730, 2920, 232, "neutral" if q < 0.5 else "smug", dict(look=(0.7, 0.35) if q < 1.0 else (0, 0)), turn=0.3 if q < 1.0 else 0.05, stone=0.35, front="L", head_tilt=0.07 * up,
               hands=((lerp(-0.4, 2.5, up) + s * up, lerp(2.6, 0.12, up) + 0.2 * abs(s) * up), (0.4, 2.9)), elbow=(1, 1), hand_kind=("flat", "fist"), hand_ang=(-0.25 if up > .4 else None, None), seed=10)
    def fx(svg):
        for i, t0 in enumerate(b): dust(svg, 1120, 1330, (lt - t0) / 0.6, seed=385 + i, n=6, R=130, col=CREAM)
        for k in range(3): y = 500 + k * 330 + lt * 700 + 500 * lt * lt; a = 0.8 + k + lt * 6; x = 290 + k * 470; shaft(svg, (x - 120 * math.cos(a), y - 120 * math.sin(a)), (x + 120 * math.cos(a), y + 120 * math.sin(a)), 9, 381 + k)
    return dict(cam=dict(x=20, y=0, z=1.0 + 0.07 * ease(lt / S.d), r=0.0), bgx=-120, blur=8, chars=[act("un", lt, d)], fx=fx)

def v5_sing(lt, S):
    def back(svg, q): villagers(svg, q, 84, 1830, (330, 1190, 560, 960), seed=100)
    def d(svg, q):
        ph = q * 2.1; j = abs(math.sin(math.pi * ph)); op = rq(0.25 + 0.5 * abs(math.sin(q * 9)), 0.1)
        figure(svg, "elder", 750, 2190 - 40 * j, 142, "warm", dict(open=op), turn=0.12 * math.sin(q * 5), head_tilt=0.07 * math.sin(q * 9), hands=((-0.9, -1.5 + 0.3 * j), (1.1, 0.4 - 0.4 * j)), elbow=(-1, 1), hand_kind=("fist", "open"), front="both", feet=((-0.6, 0.25 * j), (0.6, 0.12 * j)), items=bind({"L": item_whisk(q)}, 142), sway=0.2 * math.sin(q * 6), seed=20)
    return dict(cam=dict(x=0, y=70 + 8 * math.sin(lt * 13), z=1.02 + 0.06 * ease(lt / S.d), r=0.0), blur=2, chars=[act("sgsh", lt, cast_shadow((330, 1830, 84, 4, .8), (1190, 1830, 84, 4, .8), (560, 1830, 84, 4, .8), (960, 1830, 84, 4, .8), (750, 2190, 142, 4, 1.1)), rim=False), act("sgb", lt, back), act("sg", lt, d)], fx=lambda s: motes(s, lt, 390))

def v5_whisper(lt, S):
    def d(svg, q):
        op = rq(0.08 + 0.2 * abs(math.sin(q * 12)), 0.04); k = act_ease((q - .55) / .3)
        side(svg, "warrior", 900, 2850, 212, "neutral" if q < 0.4 else ("fear" if q < .75 else "shock"), dict(open=.0 if q < .75 else .2, look=(-.6, .1) if q < .75 else (.5, 0)), lean=.02 - .06 * k, neck=.1 - .16 * k, light=1, t=q, seed=95)
        side(svg, "warrior", 420, 2900, 212, "whisper", dict(open=op, look=(.7, 0)), lean=.2, neck=.02 + .03 * math.sin(q * 9), hands=((2.0, -.95), (.2, 2.8)), kinds=("flat", "fist"), hand_ang=(-1.15, None), light=1, t=q, seed=99, cloth_c=(HIDE, HIDE_D))
    return dict(cam=dict(x=lerp(25, -10, ease(lt / S.d)), y=10, z=1.03 + 0.05 * ease(lt / S.d), r=0.0), blur=6, chars=[act("wh", lt, d, grade=NIGHT)])

def v5_debris(lt, S):
    def d(svg, q):
        rng = np.random.default_rng(401)
        for k in range(7): x, y, a = rng.uniform(270, 1230), rng.uniform(600, 2050), rng.uniform(0, math.pi); shaft(svg, (x - 170 * math.cos(a), y - 170 * math.sin(a)), (x + 150 * math.cos(a), y + 150 * math.sin(a)), 13, 401 + k)
        for x, y, r, s in ((420, 960, 0.5, 1.35), (1030, 1240, -0.7, 1.45), (560, 1720, 1.9, 1.35)):
            svg.add(fillp(ellipse_pts(x + 22, y + 26, 84 * s, 178 * s, 24, rot=r), COBALT_D, 0.35)); SETS.shield(svg, x, y, s, r, seed=12, who="nandi", outline_=True)
        spear(svg, (900, 2060), (640, 1390), w=16, seed=14); feather(svg, (780, 860), (930, 700), 26, 15)
    def fx(svg):
        for k, (x0, v) in enumerate(((-900, 1500), (-1500, 1500), (-2150, 1450))): man_shadow(svg, x0 + v * lt, 2150 - k * 330, 118, rot=1.15, skew=0.1, sway=0.5 * math.sin(lt * 16 + k), op=0.55)
        for k in range(3): dust(svg, 400 + k * 330, 1400 + 160 * k, ((lt * 0.6 + k * 0.33) % 1.0), seed=420 + k, n=8, R=200, col=GOLD_L)
    return dict(cam=dict(x=lerp(-70, 70, ease(lt / S.d)), y=0, z=1.05 + 0.05 * ease(lt / S.d), r=0.05 * ease(lt / S.d)), blur=0, chars=[act("db", 0, d, rim=False)], fx=fx)

def v5_council(lt, S):
    ti = S.at("tactics") - 0.25
    def back(svg, q):
        up = ease((q - ti) * 5)
        figure(svg, "elder", 760, 1860, 106, "neutral" if q < ti else "sly", dict(look=(0.1, 0.4) if q < ti else (0.0, 0.0), open=0.15 if q > ti else 0.0), turn=0.0, cloth_c=(RED, RED_D), hands=((-0.22, 2.52), (lerp(.25, 0.85, up), lerp(2.45, -1.0, up))), elbow=(1, -1 if up > .3 else 1), hand_kind=("fist", "point"), front="both", head_tilt=spring(q, ti, 0.05), light=-1, seed=21)
    def front_(svg, q):
        n = 0.05 * math.sin(q * 6)
        side(svg, "warrior", 330, 2040, 118, "resolve", dict(look=(0.4, 0.1)), lean=0.1 + n, neck=n, light=1, hands=((1.95, .85), (.4, 2.6)), items=bind({0: item_spear(4.4, 3.8)}, 118), t=q, seed=96)
        side(svg, "elder", 1200, 2090, 122, "whisper" if q < ti else "warm", dict(open=0.0 if q > ti else 0.15), facing=-1, lean=n, neck=-.06 - n, cloth_c=(hexmix(HIDE, RED_D, .3), HIDE_D), hands=((1.6, .55 + n * 5), (.7, 1.7)), kinds=("open", "fist"), t=q, seed=22)
    def fx(svg):
        svg.add('<circle cx="760" cy="1990" r="430" fill="%s" fill-opacity="%.3f"/>' % (GOLD, 0.10 + 0.02 * math.sin(lt * 17))); SETS.fire(svg, 760, 2090, 1.55, lt + 2, seed=430)
    return dict(cam=dict(x=10, y=lerp(120, 60, ease(lt / S.d)), z=1.06 + 0.1 * ease(lt / S.d), r=0.0), blur=2.5, chars=[act("cnb", lt, back, grade=FIRELIT), act("cnf", lt, front_, grade=FIRELIT)], fx=fx, rim_dir=((0.0, -1.0), (255, 190, 120), 0.0))

def v5_gift(lt, S):
    u, f, am = 124, 0.76, .52; v = speed("bride", "walk", am) * u * f; X = lambda t: 720 + v * (t - S.d * .6); Y = 2200
    def crowd(svg, q):
        for i, (x, who) in enumerate(((1150, "warrior"), (1310, "bride"))): side(svg, who, x, 1770, 70, "neutral" if q < 0.8 else "shock", dict(open=0.0 if q < 0.8 else 0.3), facing=-1, crown=False, collars=False, lean=.02 + .08 * act_ease((q - .7) / .4), neck=0.04 * math.sin(q * 3 + i) - .08 * act_ease((q - .7) / .4), cloth_c=[(COBALT, COBALT_D), (CREAM, hexmix(CREAM, VIOLET, .42))][i], t=q, seed=120 + i * 9)
    def d(svg, q):
        w2 = walk("warrior", q * f + .3, am, arms=False); s = math.cos(2 * math.pi * (q * f + .3))
        side(svg, "warrior", X(q) - 430, Y - 40, 118, "neutral", **w2, hands=((1.75, .95), (.9 * s, 2.7)), items=bind({0: item_spear(4.4, 3.6, tilt=.05 + .03 * s)}, 118), wind=.15, t=q, seed=97)
        side(svg, "bride", X(q), Y, u, "neutral" if q < 1.1 else "sly", **{**walk("bride", q * f, am), "neck": -.06}, kinds=("open", "open"), wind=.22, t=q, seed=30)
    return dict(cam=dict(x=lerp(-200, 40, lt / S.d), y=110, z=1.03, r=0.0), blur=1.5, chars=[act("gfsh", lt, lambda s, q: cast_shadow((X(q), Y, u, 5, .9), (X(q) - 400, Y - 40, 118, 5, .8), (1150, 1770, 70, 4, .8), (1310, 1770, 70, 4, .8))(s), rim=False), act("gfc", lt, crowd), act("gf", lt, d)], fx=lambda s: motes(s, lt, 110))

def v5_bride_cu(lt, S):
    e, en, tc = pick(lt, [(0, "sly", {"look": (0.5, 0)}), (0.28, "warm", {"look": (0.0, 0)})], blink=(9, 0))
    return dict(cam=dict(x=0, y=0, z=1.02 + 0.1 * ease(lt / S.d), r=0.0), blur=7, chars=[C(char("bride", 760, 1170, 320, e, en, turn=0.22 - 0.2 * rq(ease(lt * 3), .1)), rot=spring(lt, tc, 0.025))], fx=lambda s: motes(s, lt, 112))

def v5_warn(lt, S):
    def d(svg, q):
        op = rq(0.15 + 0.4 * abs(math.sin(q * 13)), 0.1); k = act_ease((q - .85) / .35); j = .16 * math.sin(q * 15)
        side(svg, "luanda", 1080, 2560, 172, "smug" if q < 1.0 else "neutral", dict(lid=0.55, look=(.4, 0)), look_back=q < 1.0, lean=-.04 - .04 * k, neck=-.1 * k, hands=((1.1, 1.5), (1.25, 1.2)), elbow=(1, 1), hand_ang=(-.35, -.2), stone=0.2, t=q, wind=.06, seed=12)
        side(svg, "elder", 390, 2470, 176, "warn", dict(open=op), lean=.08 + .3 * j * .4, neck=-.28 + .2 * j, hands=((1.95, -.75 + j), (.5, 1.9)), kinds=("point", "fist"), hand_ang=(-1.1 + 1.6 * j, None), items=bind({1: item_whisk(0.35)}, 176), wind=.08, t=q, seed=23)
    return dict(cam=dict(x=-10, y=40, z=1.0 + 0.06 * ease(lt / S.d), r=0.0), blur=4, chars=[act("wn", lt, d)])

def v5_plead(lt, S):
    te = S.at("your enemy")
    def d(svg, q):
        op = rq(0.12 + 0.42 * abs(math.sin(q * 11)), 0.1); g = ease((q - te + .2) * 5); b = 0.12 * math.sin(q * 8)
        figure(svg, "elder", 740, 2830, 262, "warn", dict(open=op, look=(0.2, -0.1), brow=0.07), turn=0.12, lean=0.04, head_tilt=0.05 * math.sin(q * 5), hands=((lerp(-0.45, 0.6, g), lerp(0.55, 1.1, g) + b), (lerp(0.45, -0.6, g), lerp(0.55, 1.1, g) + b)), elbow=(1, 1), hand_kind=("open", "open") if g < .5 else ("fist", "fist"), hand_ang=((-2.0, -1.14) if g < .5 else (None, None)), front="both", seed=24)
    return dict(cam=dict(x=0, y=0, z=1.0 + 0.09 * ease(lt / S.d), r=0.0), bgx=130, blur=8, chars=[act("pd", lt, d)])

def v5_wed(lt, S):
    def back(svg, q): villagers(svg, q + 0.2, 78, 1790, (225, 1310, 345, 1185), seed=140)
    def d(svg, q):
        up = act_ease((q - 0.2) / .42); hx, hy = 762, lerp(1960, 1350, up); b = .03 * math.sin(q * 6)
        side(svg, "luanda", 1045, 2230, 124, "smug" if q < 0.4 else "warm", facing=-1, hands=(("abs", hx + 10, hy), (.3, 2.6)), lean=.05 - .05 * up + b, neck=-.12 * up, stone=0.2, wind=.12, t=q, seed=13)
        side(svg, "bride", 480, 2210, 118, "warm", hands=(("abs", hx - 20, hy + 10), (.2, 2.5)), kinds=("fist", "open"), lean=.05 - .04 * up - b, neck=-.12 * up, wind=.15, t=q, seed=31)
    def fx(svg):
        rng = np.random.default_rng(9)
        for i in range(34): x, y = rng.uniform(230, 1280), rng.uniform(300, 1900) + lt * 260; a = lt * 6 + i; svg.add(fillp(ellipse_pts(x + 24 * math.sin(lt * 5 + i), y, 13, 6 + 4 * math.sin(a), 8, rot=a), [CREAM, RED, GOLD_L][i % 3]))
    return dict(cam=dict(x=0, y=70, z=1.0 + 0.09 * ease(lt / S.d), r=0.0), blur=2, chars=[act("wdsh", lt, cast_shadow((1010, 2230, 124, 4, 1.1), (500, 2210, 118, 5, .9)), rim=False), act("wdb", lt, back), act("wd", lt, d)], fx=fx)

def v5_cook(lt, S):
    ts = S.at("she sings"); PX, PY = 965, 2110
    def d(svg, q):
        a = q * 6.5; hx, hy = PX - 60 + 62 * math.cos(a), PY - 340 + 16 * math.sin(a); op = 0.0 if q < ts else rq(0.15 + 0.45 * abs(math.sin(q * 8)), 0.1); k = act_ease((q - ts) / .4)
        ladle = lambda s, p, an, u: s.add(ink([(p[0] + 8, p[1] - 0.5 * u), (PX + (p[0] - PX) * 0.45, PY - 160)], w=0.12 * u, seed=4, color=WOOD, taper=0.02))
        side(svg, "bride", 500, 2560, 168, "warm", dict(open=op, low=.4, lid=.5 if q < ts else .4), lean=.1 + .035 * math.cos(a) - .06 * k, neck=.14 - .26 * k + .05 * math.sin(q * 7) * k, light=1, hands=(("abs", hx, hy), (.9, 1.6)), kinds=("fist", "open"), items=bind({0: ladle}, 168), wind=.05, t=q, seed=32)
    def fx(svg):
        SETS.fire(svg, PX, PY + 95, 1.5, lt + 1, seed=440); cook_pot(svg, PX, PY, 1.55, lt, seed=441)
    fl = 0.03 * math.sin(lt * 17)
    return dict(cam=dict(x=30, y=40, z=1.03 + 0.05 * ease(lt / S.d), r=0.0), blur=3, chars=[act("ck", lt, d, grade=dict(mul=(1.06 + fl, 0.92 + fl, 0.8)))], fx=fx)

def v5_sick(lt, S):
    tf = S.at("he falls") + 0.1
    def d(svg, q):
        w = math.sin(q * 3.2) * (1 - ease((q - tf) * 4)); k = min(1.0, max(0.0, (q - tf) / 0.42)); k = k * k; k2 = act_ease((q - tf - 0.36) / 0.45); c = ease(q * 1.6)
        side(svg, "luanda", 590, 2190, 128, "weak" if q < tf - 0.2 else "pain", dict(lid=0.6), crown=False, lean=.1 + .1 * w - .12 * k + .42 * k2, bend=.12 + .16 * k2, neck=.12 + .1 * w + .22 * k2, hip=(.18 * w + .15 * k, .1 + 1.95 * k),
             feet=((-.55 + .2 * w - 1.1 * k, 0), (.55 - 1.9 * k, 0)), pitch=(1.45 * k, 1.45 * k), hands=((lerp(.2, .95, c), lerp(2.7, .75, c)), (.5 + .5 * k2, lerp(2.5, 2.2, k))), kinds=("open", "open"), hand_ang=(2.6, None), light=1, wind=.1, t=q, seed=14)
    def fx(svg):
        SETS.fire(svg, 1185, 2215, 1.15, lt + 3, seed=142)
        for i, t0 in enumerate((tf + 0.42, tf + 0.47)): dust(svg, 590 + i * 120, 2190, (lt - t0) / 0.7, seed=50 + i, n=8, R=190, col="#c99a6a")
        rng = np.random.default_rng(6); 
        for i in range(5): y = (lt * 260 + i * 60) % 300; svg.add('<ellipse cx="%.1f" cy="%.1f" rx="5" ry="8" fill="#fff6e8" fill-opacity="%.2f"/>' % (520 + i * 40, 1240 + y + 240 * ease((lt - tf) / .42), 0.8 * (1 - y / 300)))
    sx, sy = shake(lt, [tf + 0.42], 15)
    return dict(cam=dict(x=sx, y=70 + sy + 60 * ease((lt - tf) * 2), z=1.02 + 0.08 * ease((lt - tf) * 1.5), r=0.05 * math.sin(lt * 1.9)), blur=3, chars=[act("sk", lt, d, grade=WARM)], fx=fx)

def v5_bedside(lt, S):
    def her(svg, q):
        dab = math.sin(q * 5); cl = act_ease((q - 0.2) / 0.6)
        side(svg, "bride", 720, 2172, 134, "neutral" if q < 1.1 else "resolve", dict(lid=.5), facing=-1, lean=.16 + .22 * cl, bend=.22 * cl, neck=.12 + .1 * cl, hip=(0, 2.55), feet=((-1.3, 0), (-1.1, 0)), pitch=(1.4, 1.4), light=1, hands=(("abs", 625 + 10 * dab, 1945), ("abs", 560, 1990)), kinds=("flat", "flat"), hand_ang=(.75, .6), t=q, seed=33)
    def him(svg, q):
        op = rq(0.08 + 0.2 * abs(math.sin(q * 13)), 0.04) if q > 0.9 else 0.0
        side(svg, "luanda", 1130, 2050, 104, "weak" if q < 0.9 else "whisper", dict(open=op), crown=False, light=1, neck=.12 * act_ease((q - .8) / .5) + .02 * math.sin(q * 3), t=q, seed=15)
    q = round(int(lt * 15) / 15, 4)
    h = act("bdhim", lt, him, grade=WARM); h.update(rot=-math.pi / 2 + 0.06, pivot=(1130, 2050), dx=85, dy=80)
    def mat(svg, q):
        P = cr([(250, 2120), (1290, 2080), (1330, 2230), (230, 2270)], closed=True); svg.add(fillp(P, "#b98a5a"), *dash_rows((240, 2090, 1320, 2260), 80, gap=20, dash=11, slant=8, w=3, color="#5e3522", op=0.6), ink(np.vstack([P, P[:1]]), w=4, seed=81, taper=0.02))
        svg.add(fillp(cr([(250, 2080), (420, 2076), (400, 2150), (270, 2152)], closed=True), WOOD_D), ink(cr([(250, 2080), (420, 2076), (400, 2150), (270, 2152)], closed=True), w=4, seed=82, closed=True))
    def fx(svg):
        r = 9 * math.sin(lt * 2.4); bl = cr([(640, 2010 - r * .3), (760, 1948 - r), (930, 1968 - r * .5), (1130, 1985), (1330, 1975), (1360, 2200), (1000, 2226), (690, 2222), (616, 2130)], closed=True); svg.add(fillp(bl, COBALT)); c = svg.clip(pathd(bl))
        svg.clipped(c, [fillp(np.array([(560, 2130), (1400, 2090), (1400, 2300), (560, 2300)]), COBALT_D, 0.9)] + dash_rows((600, 1930, 1380, 2230), 143, gap=24, dash=9, slant=60, w=2.6, color=COBALT_L, op=0.45) + [ink([(720 + j * 34, 1930), (700 + j * 34, 2240)], w=13 - 2 * j, seed=144 + j, color=[RED, CREAM, RED][j], taper=0.02) for j in range(3)] + [fine([(880 + k * 130, 1960), (900 + k * 130, 2080), (870 + k * 130, 2220)], w=3, seed=147 + k) for k in range(3)])
        svg.add(ink(np.vstack([bl, bl[:1]]), w=4.6, seed=149, taper=0.02)); SETS.fire(svg, 1190, 2420, 1.5, lt + 3, seed=142)
    return dict(cam=dict(x=lerp(-150, -190, ease(lt / S.d)), y=lerp(170, 150, ease(lt / S.d)), z=1.0 + 0.1 * ease(lt / S.d), r=0.0), blur=3, chars=[act("bdmat", 0, mat, grade=WARM, rim=False), act("bdher", lt, her, grade=WARM), h], fx=fx)

def v5_knife(lt, S):
    tk, tb = S.at("a knife"), S.at("bleeds"); t0 = S.at("to his shadow") - 0.1; cut = ease((lt - t0) / 0.75); path = [(400, 1290), (500, 1350), (610, 1390), (720, 1400)]; C_ = cr(path)
    tip = C_[min(len(C_) - 1, int(len(C_) * cut))] + (np.array([70, 170]) * ease((lt - t0 - 0.8) * 2) if cut >= 1 else 0)
    def wall(svg): luanda_shadow(svg, 610, 1300 + 3 * math.sin(lt * 9), 152, rot=0.02 + 0.006 * math.sin(lt * 13), col="#2a1838", op=0.78)
    def his(svg, q):
        r = act_ease((q - tb) / .3); side(svg, "luanda", 330, 2330, 112, "pain" if q < tb else "shock", crown=False, light=1, hip=(0, 2.1), feet=((-1.6, 0), (-1.4, 0)), pitch=(1.4, 1.4), hands=((lerp(1.0, .7, r), lerp(1.6, .9, r)), (1.0, 1.8)), kinds=("open", "fist"), lean=.24 - .34 * r, bend=.15, neck=.1 - .4 * r, t=q, seed=16)
    def her(svg, q):
        r = ease((q - tk + 0.35) * 3); tp = np.array(tip) if q >= t0 - 0.05 else np.array([lerp(780, 470, ease((q - tk) / max(0.2, t0 - tk))), lerp(1700, 1180, r)])
        hd = tp + np.array([95, 118]); X0 = 1015; kn = lambda s, p, a, u: knife(s, p + np.array([-26, 32]), np.array([2 * X0 - tp[0], tp[1]]), seed=152); m = act_ease((q - tk + .1) / .4); b_ = act_ease((q - tb) / .3)
        side(svg, "bride", X0, 2470, 158, "resolve" if q < tb else "shock", facing=-1, lean=.06 + .14 * m - .16 * b_, neck=-.16 - .12 * b_, feet=((-.5, 0), (.55, 0)), hands=(("abs", hd[0], hd[1]), (.6, 1.7)), items=bind({0: kn}, 158), wind=.1, t=q, seed=34)
    def back(svg):
        wall(svg)
        if cut > 0: svg.add(ink(C_[:max(2, int(len(C_) * cut))], w=9, seed=150, color=RED_D, taper=0.3))
        sp_ = 0.3 * ease((lt - t0 - 0.7) / 0.8) + 0.7 * ease((lt - tb) / 0.45); blood(svg, path, sp_, seed=151, w=44)
        if sp_ > 0.35:
            k = ease((sp_ - 0.35) / 0.65)
            for i, (x, L, w) in enumerate(((425, 170, 11), (470, 300, 16), (525, 240, 13), (575, 400, 20), (635, 280, 14), (690, 200, 11))):
                y0 = 1392; D = cr([(x - w * 1.5, y0 - 30), (x - w * .7, y0 + L * k * .5), (x - w, y0 + L * k), (x, y0 + L * k + w * 1.5), (x + w, y0 + L * k), (x + w * .7, y0 + L * k * .5), (x + w * 1.5, y0 - 30)], closed=True); svg.add(fillp(D, RED), ink(D, w=2.6, seed=160 + i, color=RED_D, closed=True), sparkle(x - w * .3, y0 + L * k * .8, 6, color="#ffd9c8"))
    z = 1.02 + 0.55 * ease((lt - tb + 0.05) / 0.22); sx, sy = shake(lt, [tb], 9); k = ease((lt - tb + 0.05) / 0.22)
    return dict(cam=dict(x=lerp(0, -95, k) + sx, y=lerp(60, 150, k) + sy, z=z, r=0.0), blur=0.6, back=back, back_depth=0.55, chars=[act("knh", lt, his, grade=WARM), act("knb", lt, her, grade=WARM)])

def v5_nightrun(lt, S):
    v = speed("bride", "run") * 118 * 1.5
    def d(svg, q): side(svg, "bride", 690 + 60 * math.sin(q * 1.2), 2180, 118, "fear" if q < 0.85 else "resolve", dict(look=(.4, 0)), look_back=.15 < q < .7, light=1, wind=1.0, t=q, hike=.55, seed=35, **run("bride", q * 1.5))
    def fx(svg):
        tuft_stream(svg, lt, v, 2130, 2380, 40, 7, cols=("#17224f", "#2b3c80", "#6f84c8"), s=1.7)
        for k in range(4): dust(svg, 590 - ((lt * v + k * 210) % 640), 2185, ((lt * 2 + k * .27) % 1.0), seed=350 + k, n=5, R=90, col="#7f93d4")
    return dict(cam=dict(x=lerp(-90, 40, lt / S.d), y=100, z=1.03, r=0.012 * math.sin(lt * 9)), bgx=lerp(-120, 120, lt / S.d), blur=1.5, chars=[act("nrsh", 0, cast_shadow((640, 2185, 118, -4, .9), col="#0b112e", op=0.5), rim=False), act("nr", lt, d, grade=NIGHT)], fx=fx)

def v5_tells(lt, S):
    def d(svg, q):
        op = rq(0.1 + 0.25 * abs(math.sin(q * 14)), 0.05); k = act_ease((q - .28) / .3); k2 = act_ease((q - .62) / .4)
        side(svg, "warrior", 1060, 2860, 214, "resolve" if q < 0.3 else ("shock" if q < 0.62 else "sly"), {} if q < 0.62 else dict(smile=0.7), facing=-1, lean=-.03 - .1 * k + .16 * k2, neck=-.1 * k + .14 * k2, t=q, seed=98)
        side(svg, "bride", 420, 2850, 206, "whisper", dict(open=op), lean=0.14, neck=.03 * math.sin(q * 8), light=1, hands=((1.75, -.75), (.2, 2.5)), kinds=("flat", "open"), hand_ang=(-1.15, None), t=q, seed=36)
    fl = 0.04 * math.sin(lt * 17)
    return dict(cam=dict(x=0, y=0, z=1.04 + 0.1 * ease(lt / S.d), r=0.0), blur=6, chars=[act("tl", lt, d, grade=dict(mul=(0.98 + fl, 0.82 + fl, 0.86), add=(4, 2, 12)))])

def v5_charge(lt, S):
    def d(svg, q):
        for i, (x, y, u, v) in enumerate(((820, 1770, 74, 60), (430, 1900, 96, 90), (800, 2130, 128, 70))):
            ph = q * 1.8 + i * 0.31; b = .16 * math.sin(4 * math.pi * ph)
            side(svg, "warrior", x + v * q, y, u, "roar", dict(open=rq(.7 + .3 * math.sin(q * 13 + i), .1)), **run("warrior", ph, arms=False), hands=((-.35, -2.55 + b), (1.45, .7 - b)), elbow=(-1, 1), items=bind({0: item_spear(3.6, 3.0, rel=-0.1 + 0.05 * math.sin(q * 12 + i)), 1: item_shield("nandi", 0.95)}, u), wind=1.0, t=q + i, seed=80 + i * 9)
    def fx(svg):
        tuft_stream(svg, lt, 620, 2130, 2360, 22, 6, s=1.5)
        for k in range(6): dust(svg, 900 - ((lt * 600 + k * 190) % 1000), 1930 + (k % 3) * 90, ((lt * 1.7 + k * 0.19) % 1.0), seed=346 + k, n=7, R=130, col=hexmix(CREAM_D, GOLD, 0.4))
    sx, sy = shake(lt, [0, .28, .56, .84], 7)
    return dict(cam=dict(x=sx + lerp(-60, 60, lt / S.d), y=110 + sy, z=1.05 + 0.08 * lt / S.d, r=-0.02), bgx=lerp(-60, 60, lt / S.d), blur=2, chars=[act("ch", lt, d)], fx=fx)

def shadow_on_plain(svg, x, y, u, sway=0.0, op=0.62):
    """Luanda's own long shadow thrown across the grass away from the sun: head, plumes and shoulders readable."""
    svg.add('<g transform="translate(%.1f %.1f) skewX(62) scale(1 0.42)">' % (x, y)); svg.add('<g transform="scale(1 -1)">'); man_shadow(svg, 0, 0, u * 1.05, rot=0.0, skew=0.0, op=op, sway=sway); svg.add('</g></g>')

def v5_turns(lt, S):
    """The Nandi flee again; one man stops, looks back, and his eyes drop to the shadow."""
    ts = S.at("not aim") - 0.1
    def lua(svg, q): side(svg, "luanda", 400, 1700, 62, "roar" if q < .8 else "smug", feet=((-.7, 0), (.75, 0)), hands=((1.7, -1.7 - .2 * math.sin(q * 9)), (.4, 2.4)), neck=-.12, items=bind({0: item_spear(3.6, 3.2)}, 62), wind=.15, t=q, seed=11)
    def sh(svg, q): shadow_on_plain(svg, 430, 1705, 62, 0.1 * math.sin(q * 4))
    def run_(svg, q):
        for i, (x, y, u, v) in enumerate(((930, 1760, 70, 430), (1040, 1880, 88, 520))): runaway(svg, q, x + v * q, y, u, i)
    def d(svg, q):
        X1 = 640 + 330 * ts
        if q < ts: side(svg, "warrior", 640 + 330 * q, 2160, 134, "fear", **run("warrior", q * 1.8 + .37), items=bind({1: item_spear(3.8, 3.4, rel=-.12)}, 134), wind=1.0, t=q, seed=89)
        elif q < ts + .2:                                            # skids to a stop, weight thrown back
            k = (q - ts) / .2; side(svg, "warrior", X1 + 90 * ease(k), 2160, 134, "shock", feet=((1.2, 0), (-.2, 0)), pitch=(-.35, .3), hip=(0, .45), lean=-.34, neck=.2, hands=((1.5, .2), (-1.1, 1.1)), elbow=(1, -1), kinds=("open", "fist"), items=bind({1: item_spear(3.8, 3.4, rel=-.5)}, 134), wind=.7 - k, t=q, seed=89)
        else:
            low = dict(feet=((-.75, 0), (.95, 0)), hip=(.1, .5), lean=.3, neck=.05, hands=((2.0, .8), (.9, 1.6))); see = dict(feet=((-.6, 0), (.8, 0)), hip=(0, .12), lean=.06, neck=.16, hands=((1.9, .7), (.6, 2.0)))
            side(svg, "warrior", X1 + 90, 2160, 134, "resolve" if q < ts + 0.75 else "sly", dict(look=(.2, .7), lid=.32), facing=-1, **poses(q, [(0, 1, low), (ts + .3, .5, see)]), items=bind({0: item_spear(3.8, 3.4)}, 134), wind=.35 * math.exp(-(q - ts - .2) * 4), t=q, seed=89)
    def fx(svg):
        dust(svg, 640 + 330 * ts + 170, 2170, (lt - ts) / 0.7, seed=61, n=9, R=210, col=hexmix(CREAM_D, GOLD, 0.4))
    return dict(cam=dict(x=lerp(-40, 60, ease(lt / S.d)), y=130, z=1.03 + 0.04 * ease(lt / S.d), r=0.0), blur=0.8, chars=[act("tnsh", lt, sh, rim=False), act("tnl", lt, lua), act("tnr", lt, run_), act("tn", lt, d)], fx=fx)

def v5_aim(lt, S):
    def d(svg, q):
        k = act_ease(q / 0.75); j = 0.02 * math.sin(q * 30) * min(1, max(0, k))
        side(svg, "warrior", 780, 2800, 214, "resolve" if q < 0.8 else "fierce", dict(look=(.3, .5), lid=0.32), facing=-1, lean=.02 - .2 * k, neck=.16 + .12 * k, hands=((lerp(.2, -1.45, k), lerp(-.2, -.75, k) + j), (lerp(1.6, 2.6, k), .35 + j)), elbow=(-1, 1), kinds=("fist", "open"), hand_ang=(None, .3), items=bind({0: item_spear(4.2, 2.2, rel=.2 + .16 * k + j)}, 214), t=q, wind=.06, seed=89)
    return dict(cam=dict(x=-20, y=0, z=0.98 + 0.12 * ease(lt / S.d), r=0.02), bgx=-90, blur=7, chars=[act("am", lt, d)])

def v5_strike(lt, S):
    r = s15(max(0.0, lt - (S.at("shadow") + 0.08 - 0.95))); return r

def v5_falls(lt, S):
    tf = S.at("falls") - 0.12
    def d(svg, q):
        k = min(1.0, max(0.0, (q - tf) / 0.38)) ** 2; k2 = act_ease((q - tf - 0.4) / 0.5); hj = act_ease(q / .22) * (1 - k)
        side(svg, "luanda", 690, 2170, 132, "shock" if q < 0.5 else "pain", dict(lid=0.1 if q < .5 else .55), stone=0.4 + 0.6 * max(0, min(1, k2)), lean=(-.3 + .09 * math.sin(q * 8)) * hj - .1 * k + .5 * k2, bend=-.18 * hj + .3 * k2, neck=-.3 * hj + .34 * k2, hip=(.15 * k + .2 * hj, .12 * hj + 2.0 * k),
             feet=((-.6 - .5 * ease((q - .35) * 4) - .5 * k, 0), (.65 - .45 * ease((q - .6) * 4) - 1.5 * k, 0)), pitch=(1.45 * k, 1.45 * k), hands=((lerp(.2, .9, min(1, q * 5)), lerp(2.4, .85, min(1, q * 5))), (lerp(1.9, .9, k), lerp(-.3, 2.2, k))), kinds=("open", "open"), hand_ang=(2.6, None), wind=.35 * (hj + k * (1 - k) * 4), t=q, seed=10)
    def sh(svg, q): shadow_on_plain(svg, 760, 2170, 100, 0.0, 0.5 * (1 - 0.6 * ease((q - tf) / .4)))
    def fx(svg):
        a = -1.4 + 1.35 * ease((lt - 0.3) / 0.75); p = np.array([1010, 2150]); e = np.array([math.cos(a), math.sin(a)]); spear(svg, p, p + e * 830, w=15, seed=5)
        for i in range(2): dust(svg, 700 + i * 130, 2180, (lt - tf - 0.38) / 0.8, seed=52 + i, n=10, R=240, col=hexmix(CREAM_D, GOLD, 0.4))
    sx, sy = shake(lt, [0.05, tf + 0.38], 17)
    return dict(cam=dict(x=sx, y=90 + sy + 50 * ease((lt - tf) * 2), z=1.03 + 0.08 * ease(lt / S.d), r=-0.04 * ease((lt - tf) * 2)), blur=1.5, chars=[act("fash", lt, sh, rim=False), act("fa", lt, d)], fx=fx)

def v5_stone_cu(lt, S): return s16(1.38 + lt * 1.05)

def ripples(svg, lt, n=30):
    rng = np.random.default_rng(200)
    for i in range(n):
        x = (rng.uniform(0, SETS.SW) + lt * 34 * rng.uniform(0.5, 1.5)) % SETS.SW; y = 1375 + 330 * rng.random() ** 0.8
        if 380 < x < 990 and y > 1450: continue
        svg.add(ink([(x, y), (x + 30 + 60 * (y - 1375) / 330, y)], w=1.6 + 2.6 * (y - 1375) / 330, seed=201 + i, color="#fff3da" if abs(x - 400) < 180 else "#dfe6fa", op=0.75 * (0.5 + 0.5 * math.sin(lt * 4 + i)), taper=0.45))

def mist(svg, lt):
    for i in range(2): yy = 1395 + i * 120; ox = lt * (18 + 9 * i); svg.add(fillp(cr([(-80 + ox, yy), (420 + ox, yy - 20), (980 + ox, yy + 4), (1580, yy - 6), (1580, yy + 24), (900 + ox, yy + 36), (380 + ox, yy + 22), (-80, yy + 28)], closed=True), "#fff4ea", 0.09))

def v5_river(lt, S):
    def fx(svg): ripples(svg, lt); mist(svg, lt)
    return dict(cam=dict(x=lerp(-60, -20, ease(lt / S.d)), y=lerp(-20, 110, ease(lt / S.d)), z=1.0 + 0.1 * ease(lt / S.d), r=0.0), blur=0, chars=[], fx=fx)

def v5_stone(lt, S):
    def fx(svg):
        ripples(svg, lt)
        for i, (x, y) in enumerate(((560, 1478), (690, 1452), (476, 1560))): svg.add(sparkle(x, y, 9 + 7 * math.sin(lt * 5 + i * 2), color="#fffaf0"))
    return dict(cam=dict(x=lerp(40, -100, ease(lt / S.d)), y=330, z=1.5 + 0.35 * ease(lt / S.d), r=0.0), blur=0, chars=[], fx=fx)

def v5_sharpen(lt, S):
    """Tellings say warriors came to sharpen their blades on the stone: spears against stone, long after."""
    def d(svg, q):
        k = math.sin(q * 11); X0 = 1150; dv = np.array([-0.925, -0.38]); T = np.array([745, 1515]) + dv * 38 * k; mm = lambda p: np.array([2 * X0 - p[0], p[1]]); sp = lambda s, h, a, u: spear(s, mm(T - dv * 640), mm(T), w=12, seed=5, blade=0.8); h1, h2 = T - dv * 255, T - dv * 390
        side(svg, "warrior", X0, 1900, 98, "resolve", dict(lid=.5), facing=-1, crown=False, cloth_c=(COBALT, COBALT_D), hip=(-.1 + .12 * k, 1.75), feet=((-1.3, 0), (1.2, 0)), pitch=(1.0, 0), lean=.26 + .07 * k, bend=.12, neck=.12, hands=(("abs", *h2), ("abs", *h1)), items=bind({1: sp}, 92), t=q, seed=130)
    def fx(svg):
        ripples(svg, lt, 20)
        for j in range(8):
            t0 = j * 0.285 + 0.14; sparks(svg, 800 + 12 * (j % 3), 1535, (lt - t0) / 0.3, seed=500 + j, n=10, R=110)
    return dict(cam=dict(x=170, y=lerp(300, 330, lt / S.d), z=1.42 + 0.08 * ease(lt / S.d), r=0.0), blur=0, chars=[act("ssh", 0, cast_shadow((1150, 1905, 98, 3, 1)), rim=False), act("ss", lt, d, grade=DAWN)], fx=fx)

def v5_end(lt, S):
    def d(svg, q):
        k = act_ease((q - 1.05) / .7)
        side(svg, "bride", 330, 1960, 106, "sad", dict(lid=.55) if q < 1.3 else dict(lid=0.95), lean=.05 + .1 * k, bend=.12 * k, neck=.08 + .3 * k, hands=(("abs", 520, 1560), (.15, 2.5)), kinds=("flat", "open"), hand_ang=(.15, None), wind=.12 + .05 * math.sin(q * 2), t=q, seed=37)
    def fx(svg):
        ripples(svg, lt); mist(svg, lt + 3); y = 1165 + 150 * max(0, lt - 0.5); svg.add('<ellipse cx="368" cy="%.1f" rx="4.5" ry="7.5" fill="#f4f8ff" fill-opacity="%.2f"/>' % (y, 0.95 if 0.5 < lt < 1.2 else 0)) if False else None
    return dict(cam=dict(x=lerp(-190, -160, ease(lt / S.d)), y=lerp(150, 120, ease(lt / S.d)), z=1.26 - 0.16 * ease(lt / S.d), r=0.0), blur=0, chars=[act("ensh", 0, cast_shadow((345, 1965, 106, 3, .9)), rim=False), act("en", lt, d, grade=DAWN)], fx=fx, fade_out=(S.d - 0.85, S.d - 0.1))

def close(fn): return lambda lt, S: fn(lt)

# ================================================================== the list
class Shot:
    def __init__(self, t0, set_, fn, framing, subject, face, action, camera, words, cap_y):
        self.t0, self.t1, self.set, self._fn = t0, None, set_, fn
        self.framing, self.subject, self.face, self.action, self.camera, self.words, self.cap_y, self.trans = framing, subject, face, action, camera, words, cap_y, "cut"
    @property
    def d(self): return self.t1 - self.t0
    def at(self, phrase): return find(phrase, self.t0 - 0.05) - self.t0
    def fn(self, lt): return self._fn(lt, self)

LO, MID = 1640, 1475
_L = [
    (None, "battle", close(s1), "MCU", "Luanda, chest up, at sundown", "fierce > smug", "three spears glance off him; sparks", "push-in, impact shakes", "Spears bounce off his body.", MID),
    ("this is luanda", "battle", v5_hero, "FULL, LOW", "Luanda head to foot with okumba shield and spear", "fierce > smug", "chin lifts, weight planted", "tilt up from his feet", "This is Luanda Magere,", LO),
    ("the luo warrior", "battle", close(s4), "INSERT", "his fist", "-", "fist clenches; stone cracks run down the arm", "slow push", "the Luo warrior whose flesh is stone.", MID),
    ("on the plains", "battle", v5_plains, "WIDE", "zebu cattle grazing, a herder, the Nandi escarpment behind", "-", "cattle graze and amble", "slow pan", "On the plains by Lake Victoria,", LO),
    ("the luo and the nandi", "battle", v5_raid, "WIDE, TRACKING", "a stampede with Nandi raiders running behind it", "roar", "cattle gallop, raiders sprint", "pan with the herd, shake", "the Luo and the Nandi raid each other's cattle.", LO),
    ("and every raid", "battle", v5_flee, "FULL, TRACKING", "Nandi raiders fleeing; Luanda small and unmoved behind", "fear, shock", "sprint, looking back; a shield is dropped", "track with them", "And every raid ends the same way.", LO),
    ("luanda walks into", "battle", v5_walk, "FULL, TRACKING", "Luanda walks into a line of spearmen", "fierce > smug", "walks on as three thrown spears burst off his chest", "low track", "Luanda walks into the Nandi spears alone,", LO),
    ("and walks out", "battle", v5_unscathed, "MCU", "Luanda brushes the dust off his shoulder", "bored > smug", "two flicks of the hand, then looks at us", "push-in", "and walks out without a scratch.", MID),
    ("his people sing", "village", v5_sing, "FULL, GROUP", "Luo elder with a fly-whisk, villagers dancing", "joy", "jumping, clapping, singing", "bounce with the beat", "His people sing his name.", LO),
    ("his enemies whisper", "night", v5_whisper, "TWO-SHOT", "one Nandi warrior whispers to another", "whisper; calm > fear", "hand cupped to an ear; eyes dart", "slow push", "His enemies whisper it.", MID),
    ("the nandi lose", "ground", v5_debris, "TOP-DOWN INSERT", "dropped Nandi shields and broken spears", "-", "shadows of running men cross the grass", "drift and roll", "The Nandi lose battle after battle.", MID),
    ("so their elders", "night", v5_council, "FULL, GROUP", "Nandi elders in council round a fire", "grave > sly", "one raises a finger: an idea", "push-in", "So their elders change tactics.", LO),
    ("if they cannot", "village", v5_gift, "FULL, TRACKING", "the bride walks into the Luo homestead with an escort", "neutral > sly", "walks; villagers stare", "track with her", "If they cannot beat him, they will send him a gift:", LO),
    ("a beautiful bride", "village", v5_bride_cu, "CU", "the bride", "sly > warm", "turns to us and smiles", "push-in", "a beautiful bride.", MID),
    ("the luo elders warn", "village", v5_warn, "TWO-SHOT", "the short elder scolds the giant", "warning; smug", "wags a finger up at him; Luanda looks back at him, then turns away", "slow push", "The Luo elders warn him:", MID),
    ("never trust", "village", v5_plead, "CU", "the elder pleads", "pleading", "open hands close into fists", "push-in", "never trust a gift from your enemy.", MID),
    ("he marries", "village", v5_wed, "FULL TWO-SHOT", "Luanda and the bride, crowd behind", "smug > warm", "they raise their joined hands; petals fall", "push-in", "He marries her anyway.", LO),
    ("she cooks", "hut", v5_cook, "MS", "the bride at the cooking pot", "warm, singing", "stirs the pot, then sings", "slow push", "She cooks for him. She sings for him.", MID),
    ("and she watches", "hut", close(n_watch), "ECU", "her eyes", "sly", "eyes slide sideways", "punch-in", "And she watches.", MID),
    ("then one season", "hut", v5_sick, "FULL", "Luanda staggers", "weak > pain", "hand to his chest, knees buckle, he drops", "sway, shake on impact", "Then one season, he falls sick.", LO),
    ("fever burns", "hut", close(n_fever), "ECU", "Luanda in fever", "pain", "glowing cracks pulse across his skin", "tremor", "Fever burns through the stone.", MID),
    ("he calls her", "hut", v5_bedside, "MS TWO-SHOT", "he lies under a blanket; she kneels and leans in", "weak, whispering; attentive", "her hand on his chest, she bends to listen", "push-in", "He calls her close and whispers his secret:", 1700),
    ("my body cannot", "hut", close(s10), "ECU", "his face", "whisper", "lips move, eyes on her", "creep-in", "\"My body cannot be cut.", MID),
    ("treat my shadow", "hut", close(s11), "CU (reaction)", "the bride; his shadow on the wall", "neutral > sly", "eyes flick to the shadow", "drift", "Treat my shadow, not my body.\"", MID),
    ("she takes a knife", "hut", v5_knife, "FULL > INSERT", "she cuts his shadow on the wall while he kneels", "resolve > shock", "the blade crosses the shadow; it seeps, then pours", "punch-in on 'bleeds'", "She takes a knife to his shadow on the wall. And the shadow bleeds.", 1700),
    ("now she knows", "hut", close(n_knows), "CU", "the bride", "sly > resolve", "looks straight at us", "push-in", "Now she knows.", MID),
    ("that night", "night", v5_nightrun, "FULL, TRACKING", "the bride runs across the moonlit plain", "fear > resolve", "looks back once, then runs on", "track with her", "That night, she runs home to the Nandi,", LO),
    ("and tells", "night", v5_tells, "TWO-SHOT", "she whispers to a Nandi warrior", "whisper; shock > sly", "his eyes widen, then he smiles", "push-in", "and tells.", MID),
    ("at the next battle", "battle", v5_charge, "FULL, TRACKING", "the Nandi charge", "roar", "three men sprint with raised spears", "shake", "At the next battle,", LO),
    ("the nandi do not aim", "battle", v5_turns, "FULL", "they flee again; one man stops and turns", "fear > resolve > sly", "skids, looks at Luanda, then down at his shadow", "slow push", "the Nandi do not aim at Luanda.", LO),
    ("they aim at the ground", "battle", v5_aim, "MCU", "the warrior winds up to throw", "resolve > fierce", "spear arm draws back, eyes on the ground", "push-in", "They aim at the ground beside him.", MID),
    ("a spear finds", "ground", v5_strike, "TOP-DOWN INSERT", "the spear strikes the shadow", "-", "crimson splash, dust", "snap zoom, shake", "A spear finds his shadow on the grass.", MID),
    ("the stone warrior", "battle", v5_falls, "FULL", "Luanda is hit through his shadow", "shock > pain", "clutches his chest, drops to his knees", "shake, tilt", "The stone warrior falls,", LO),
    ("and becomes stone", "battle", close(None), "CU", "his face", "eyes close", "skin greys and cracks", "hold", "and becomes stone.", MID),
    ("they say he still", "river", v5_river, "WIDE", "the stone by the river at dawn", "-", "ripples, mist, reeds", "crane down", "They say he still lies by the river:", LO),
    ("a rock in the shape", "river", v5_stone, "DETAIL", "the stone: a sleeping face half seen", "-", "light glints along it", "push-in", "a rock in the shape of a man.", LO),
    ("beaten not by", "river", v5_sharpen, "MS", "a later warrior sharpens his spear on the stone", "resolve", "strokes the blade; sparks", "slow push", "Beaten not by spears,", LO),
    ("but by a secret", "river", v5_end, "FULL", "the bride, her hand on the stone", "grief", "bows her head", "pull back, fade", "but by a secret.", LO),
]
SHOTS = []; _t = 0.0
for ph, st, fn, *rest in _L:
    t0 = 0.0 if ph is None else find(ph, _t) - 0.12
    if ph == "and becomes stone": fn = v5_stone_cu
    SHOTS.append(Shot(t0, st, fn, *rest)); _t = t0 + 0.2
for k, x in enumerate(SHOTS):
    x.t1 = SHOTS[k + 1].t0 if k + 1 < len(SHOTS) else END; prev = SHOTS[k - 1].set if k else None
    x.trans = "cold open" if k == 0 else ("6-frame dissolve" if x.set == "river" and prev != "river" else ("WHIP" if x.set != prev and x.set != "ground" and prev != "ground" else "cut"))
