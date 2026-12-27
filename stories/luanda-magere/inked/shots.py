"""Test shots 7 and 31 in the inked look. python3 shots.py {7|31} OUT first last [scale] renders frames at 30 fps."""
import sys, os, math, re, functools
import numpy as np, cv2
import draw
from draw import *
from bg import *
FPS = 30
def ease(x, a=0., b=1.): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def lerp(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def spring(t, f=2.6, d=4.): return 0. if t < 0 else math.exp(-d * t) * math.sin(2 * math.pi * f * t)

SHAKE = json_ = None
def shake(name, t, t0=1.0):
    """Handheld camera motion recorded from a real camera (Camera Shakify, data CC0)."""
    global SHAKE
    if SHAKE is None: import json; SHAKE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "shake.json")))
    s = SHAKE[name]; f = (t + t0) * s["fps"]; o = []
    for ch in ("location", "rotation_euler"):
        for i in range(3): k = np.array(s["ch"].get(f"{ch}{i}", [[0, 0]]), float); o.append(np.interp(f % k[-1, 0] if k[-1, 0] else 0, k[:, 0], k[:, 1]))
    return np.array(o[:3]), np.array(o[3:])

# ---------------------------------------------------------------- the walk
def walk(b, dist, step=7.4, heavy=1.0, drop=.85, face=1, width=1.05, arms=True, z0=0., clench=66):
    """A heavy walk toward +z, `dist` units in. Feet are pinned to the ground while they carry weight."""
    p = Pose(b); cyc = 2 * step; ph = dist / cyc; h = b.head; stance = .62; ank = h["foot.L"][1]; ball = b.V0[np.unique(b.quads0)][:, 1].min() + .25
    bob = .30 * heavy * math.cos(4 * math.pi * (ph - .10)); sway = .42 * heavy * math.sin(2 * math.pi * (ph + .16)); yaw = 9 * math.sin(2 * math.pi * (ph - .02)); hp = (sway, -drop - bob * .5, dist + z0)
    hips = euler(4, -yaw, 3.2 * math.sin(2 * math.pi * (ph + .16))); chest = euler(7 + 1.5 * math.cos(4 * math.pi * ph), yaw * 1.25, -2.6 * math.sin(2 * math.pi * (ph + .16))); p.torso(hp, hips, chest, euler(2 - 1.2 * math.cos(4 * math.pi * (ph - .06)), yaw * .15, 0))
    for side, off in (("L", 0.), ("R", .5)):
        q = ph + off; k = math.floor(q); u = q - k; sx = 1 if side == "L" else -1; land = lambda k: (k - off) * cyc + step * .56 + z0          # where the heel lands
        if u < stance:
            z = land(k); s = u / stance; pitch = -18 * (1 - ease(s, 0, .16)) + 46 * ease(s, .62, 1) ** 1.3; lift = 0.
        else:
            s = (u - stance) / (1 - stance); e = ease(s) * .75 + s * .25; z = land(k) + cyc * e; pitch = 46 * (1 - ease(s, 0, .5)) - 18 * ease(s, .55, 1); lift = 1.05 * math.sin(math.pi * min(1, s * 1.05)) ** 1.2
        # roll over the ball of the foot when the heel is up, over the heel when the toes are up
        R = euler(pitch, sx * 9, 0); piv = np.array([0, ball - ank, 2.0]) if pitch > 0 else np.array([0, ball - ank, -.35]); fz = euler(0, sx * 9, 0); a = np.array([sx * width, ank, z]) + fz @ piv - R @ piv; a[1] += lift; p.leg(side, a, (sx * .22, 0, 1), R); tb = mh.slerp(R.T @ fz, .92) if pitch > 0 else np.eye(3)
        for q_ in b.order:                                      # the toes stay flat while the heel comes up
            if q_.startswith("toe") and q_.endswith("-1." + side): p.G[q_] = R @ tb
        if arms:
            sw = math.sin(2 * math.pi * (q - .02 + .5)); sh = np.array(hp) + chest @ np.array([sx * 2.5, 5.6, -.2]); hand = sh + chest @ np.array([sx * 2.15, -5.05 + .45 * abs(sw), .8 + 2.5 * sw]); p.arm(side, hand, (sx * .9, -.1, -1), p.hand_R(side, chest @ nrm([-.05 * sx, -1, .34 + .28 * sw]), chest @ np.array([sx, .1, .25]))); p.fingers(side, (clench, clench + 2, clench + 5, clench + 8), 0, (42, 30))
    p.ph = ph; return p

@functools.lru_cache(None)
def ctx(): return dict(L=Actor("luanda"), N=Actor("warrior"))

def shards(at, d, t, n=5, seed=0):
    """Pieces of a shattered spear, thrown by the impact."""
    r = np.random.default_rng(seed); o = []
    for i in range(n):
        v = np.array([r.uniform(-9, 9), r.uniform(3, 13), r.uniform(4, 16)]); L = r.uniform(.9, 2.6); w = r.uniform(-900, 900); ax = nrm(r.normal(0, 1, 3)); c = np.asarray(at) + v * t + np.array([0, -24, 0]) * t * t; q = rot(ax, w * t) @ nrm(d); o.append((c - q * L / 2, c + q * L / 2, i))
    return o

def stick(a, b, blade=False):
    if blade: return spear_mesh(a, b, blade=min(2.4, np.linalg.norm(b - a) * .8))
    a, b = np.asarray(a, float), np.asarray(b, float); d = nrm(b - a); e = nrm(np.cross(d, Y if abs(d[1]) < .9 else X)); f = np.cross(d, e); V, T = [], []; n = 9; rr = np.random.default_rng(int(abs(a[0] * 100)) % 97)
    for i, t in enumerate((0, .5, 1)):
        for k in range(n): an = 2 * math.pi * k / n; V.append(a + (b - a) * t + (e * math.cos(an) + f * math.sin(an)) * .085 + d * (rr.uniform(-.22, .22) if i != 1 else 0))
    for i in range(2):
        for k in range(n): A, B, Cc, E = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k; T += [[A, B, Cc], [A, Cc, E]]
    return Mesh(np.array(V), np.array(T), np.full(len(T), ID["wood"]), "spear")

def burst(cv, q, t, ppu, W0, seed=1):
    """Impact flash: drawn star, then chips."""
    r = np.random.default_rng(seed)
    if t < .10:
        R = ppu * (1.0 + 9 * t); a0 = r.uniform(0, 1); P = [q[:2] + R * (1. if i % 2 == 0 else .36) * r.uniform(.75, 1.25) * np.array([math.cos(a0 + i * math.pi / 9), math.sin(a0 + i * math.pi / 9)]) for i in range(18)]; P = np.array(P); cv.poly(P, C["white"]); cv.line(np.r_[P, P[:1]], W0 * .9, sm=0, t0=0, t1=0, seed=seed)
        P2 = q[:2] + (P - q[:2]) * .5; cv.poly(P2, C["gold"])
    for i in range(22):
        v = r.uniform(3, 15) * ppu; a = r.uniform(0, 6.28); p = q[:2] + v * np.array([math.cos(a), math.sin(a)]) * t + np.array([0, 13 * ppu * t * t]); s = ppu * r.uniform(.05, .13) * max(0, 1 - t / .75)
        if s > .6 and t > .03: th = r.uniform(0, 6) + np.array([0, 2.0, 4.1]) + t * 9; T = p + s * np.c_[np.cos(th), np.sin(th)] * 1.6; cv.poly(T, C["white"] if i % 3 else C["gold"]); cv.line(np.r_[T, T[:1]], W0 * .35, sm=0, t0=0, t1=0)

def dust(b, cam, puffs, col="#f0b98a"):
    """Soft painted dust: (x, z, age, seed)."""
    m = np.zeros((H, W), np.float32)
    for x, z, age, sd in puffs:
        if not 0 < age < .9: continue
        r = np.random.default_rng(sd)
        for i in range(7):
            P = np.array([[x + r.normal(0, .9) * (1 + 2 * age), GROUND + .25 + r.uniform(0, 1.3) * age * 1.8, z + r.normal(0, .8) * (1 + age)]]); q = cam.proj(P)[0]
            if q[2] < 4: continue
            R = cam.f / q[2] * (.5 + 1.5 * age) * r.uniform(.6, 1.2); l = np.zeros_like(m); cv2.ellipse(m, ((float(q[0]), float(q[1])), (float(2 * R), float(1.3 * R)), float(r.uniform(-20, 20))), float(.42 * (1 - age / .9)), -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 13)[..., None]; return b * (1 - m) + np.array(bgr(col), np.float32) / 255 * m

def finish(im, f, cap=None):
    """Light finish only: a touch of paper grain and a gentle edge fall-off. No yellow wash."""
    if not hasattr(finish, "v"):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx - W / 2) / (W * .72), (yy - H / 2) / (H * .66)); finish.v = (1 - .20 * np.clip(r - .5, 0, 1) ** 1.5)[..., None]; finish.p = (cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1) * .022)[..., None]
    im = np.clip(im * finish.v + finish.p * (.35 + im * (1 - im) * 2), 0, 1); return (im * 255 + .5).astype(np.uint8)

# ---------------------------------------------------------------- shot 7: "Luanda walks into the Nandi spears alone,"
def line_man(b, x, z, t, tgt, back, seed, side=1):
    """A Nandi spearman with his back to us: spear levelled at Luanda, giving ground as he comes."""
    r = np.random.default_rng(seed); p = Pose(b); br = .10 * math.sin(2 * math.pi * (t * 1.1 + r.random())); rec = back; T = rot(Y, 180)
    hp = np.array([x, -1.35 - .35 * rec + br * .4, z + 1.5 * rec]); hips = T @ euler(10 - 6 * rec, -28 * side, 0); chest = T @ euler(15 - 16 * rec, -40 * side, 0); aim = nrm(tgt - (hp + [0, 6, 0])); yaw = math.degrees(math.atan2(-aim[0], -aim[2])); head = T @ euler(3 - 5 * rec, yaw, 4 * rec)
    p.torso(hp, hips, chest, head); c = hp + np.array([-.9 * side, 3.7 + br, -.6]) ; d = nrm(tgt - c + [0, .4 * math.sin(t * 7 + seed), 0]); mid = c + chest @ np.array([0, 0, .9]); back_hand = mid - d * 2.6 + [0, -.2, 0]; front_hand = mid + d * 2.2
    RS, LS = ("R", "L")
    p.grip("R", back_hand, d, chest @ np.array([-1, .5, -.2]), chest @ np.array([-1, -.35, -.8]), flip=-1); p.grip("L", front_hand, d, chest @ np.array([.5, -.9, .3]), chest @ np.array([.7, -1, 0]), flip=1)
    ay = b.head["foot.L"][1]; p.leg("L", (x + T[0, 0] * 1.5 + .3 * side, ay, z - 2.7 + .5 * rec), T @ np.array([.3, 0, 1]), T @ euler(0, 8, 0)); p.leg("R", (x - T[0, 0] * 1.9 + .3 * side, ay, z + 2.6 + .4 * rec), T @ np.array([-.6, 0, 1]), T @ euler(0, -48, 0)); p.solve(); return p, spear_mesh(mid - d * 5.6, mid + d * 8.0)

HIT = .92
def shot7(f, k=2):
    t = f / FPS; c = ctx(); A = c["L"]; b = A.D["b"]; v = 9.6; d0 = 3.4; dist = d0 + v * t; loc, ro = shake("WALK_TO_THE_STORE", t)
    hit = t - HIT; p = walk(b, dist, z0=-20.); jolt = spring(hit, 2.2, 6.) if hit > 0 else 0.
    p.G["neck03"] = p.G["neck03"] @ euler(-5 * jolt, 0, 0); p.solve()
    chest = p.at("spine01", (-.75, -1.1, 1.75)); hz = p.root[2]
    # camera backs away in front of him, through the Nandi line
    up = ease(t, 1.0, 2.3); gap = 26.5 - 1.5 * ease(t, 0, 2.5); cam = Cam(np.array([.9 - .9 * ease(t, 0, 2.4), -5.9 + 7.4 * up, hz + gap]) + loc * np.array([.55, .55, .3]) * 1.6, np.array([.15, .75 + .4 * up, hz]) + loc * .5, 44, roll=1.2 * (1 - up) + math.degrees(ro[2]) * .25)
    bgp = c.setdefault("P7", Plain(DUSK, seed=4, sun_az=(.17, .115), shade=lambda x, z: 5 * np.sin(x * .05 + 1) + (z - 14) * .55))
    im = bgp.render(cam, focus=gap, blur=.85, t=t); sun = (-6.5, 14.)
    feet = [(p.P["foot." + s][0], p.P["foot." + s][2] + .5, 1.35 / (1 + .8 * max(0, p.P["foot." + s][1] + 7.4))) for s in "LR"]; im = contact(im, cam, feet + [(p.root[0], p.root[2], 1.5)], stretch=(2.5, 6.0), dark=.5, blur=5)
    puffs = []
    for s, off in (("L", 0.), ("R", .5)):
        for n in range(-1, 5): dl = (n - off) * 14.8; puffs.append(((1 if s == "L" else -1) * 1.05, dl + 7.4 * .56 - 20 + .5, (dist - dl) / v, 10 + n * 2 + (s == "R")))
    im = dust(im, cam, puffs)
    draw.SWAY[:] = [.22 * math.sin(2 * math.pi * (p.ph - .1)) , -.16 + .15 * math.cos(4 * math.pi * (p.ph - .2)) - .5 * jolt]
    sk = c.setdefault("sk7", Skirt(b, 2.7, 4.3, "hide"))
    if c.get("last7") != f - 1:                              # warm up the cloth so any frame can start a batch
        sk.prev = None
        for g in range(max(0, f - 5), f): q = walk(b, d0 + v * g / FPS, z0=-20.).solve(); sk.V = q.verts(); sk.step(q)
    c["last7"] = f; ex = []
    d = nrm(np.array([-.42, .05, -1.])); tip = chest
    if hit < 0: tp = tip - d * 165 * -hit; ex.append(spear_mesh(tp - d * 13.5, tp))
    elif hit < .9: ex += [stick(a, bb, blade=i == 0) for a, bb, i in shards(chest + [0, 0, .5], d, hit + .02, 6, 3)]
    blink = ease(hit, 0, .05) * (1 - ease(hit, .12, .22)); cv = render(A, p, cam, dict(lid=.36 + .3 * blink, knit=1.0 + .2 * blink, brow=-.035, look=(0, -.1), smile=-.45), sk, ex, boil=(f // 3) * .9, scale=k); ppu = cam.f / cam.proj(chest[None])[0, 2]
    if 0 <= hit < .75: burst(cv, cam.proj(chest[None])[0], hit, ppu, 4.2, 4)
    im = over(im, cv.out())
    # the line of spearmen we back through
    B = c["N"]; nb = B.D["b"]
    for x, z, side, sd in ((4.7, 16.2, -1, 2), (-4.5, 12.6, 1, 1)):
        dz = cam.pos[2] - z
        if dz < 5.5: continue
        q, sp = line_man(nb, x, z, t, chest + [0, 0, .8], ease(hz + 14 - z, 0, 9) , sd, side); draw.SWAY[:] = [.04 * math.sin(t * 5 + sd), 0]; im = contact(im, cam, [(q.P['foot.' + e][0], q.P['foot.' + e][2], 1.3) for e in 'LR'], stretch=(2., 4.), dark=.5, blur=9); s2 = Skirt(nb, 2.75, 3.95, "red", folds=11, seed=sd); cv = render(B, q, cam, {}, s2, [sp], boil=(f // 3) * .9 + sd, scale=k, lw=.86); im = over(im, cv.out(), blur=max(0, (15 - dz) * 1.15))
    return finish(im, f)

G31 = [1, (-1, -.2, .2)]
# ---------------------------------------------------------------- shot 31: "They aim at the ground beside him."
def shot31(f, k=2):
    t = f / FPS; c = ctx(); A = c["N"]; b = A.D["b"]; p = Pose(b); loc, ro = shake("INVESTIGATION", t); w = ease(t, .10, .75); hold = spring(t - .62, 1.6, 4.) * .5; look = ease(t, .30, .46); br = .06 * math.sin(2 * math.pi * t * 1.3); push = ease(t, 0, 1.6); go = ease(t, 1.33, 1.62) ** 1.5
    hp = np.array([-.25 * w, -1.25 - .30 * w, -.6 * w]); p.torso(hp, euler(6, -20 - 8 * w, 0), euler(10 - 3 * w + br * 6 + 9 * go, -30 - 22 * w - 4 * hold + 44 * go, -5 * w + 3 * go), euler(3 + 9 * look, 6 - 2 * w, 5 * w))
    hand = lerp((-3.3, 7.2, 1.8), (-3.9, 9.0, -1.2), w) + [0, br, -.5 * hold]; tip = lerp((-1.6, 4.0, 11.4), (.7, 4.3, 10.2), w) + [0, br * .6 - .3 * hold, 0]; tgt = hand + (tip - hand) * 2; d = nrm(tip - hand); p.grip("R", hand, d, G31[1], (-1, -.75, -.35), flip=G31[0])
    if go > 0: mv = np.array([1.9, -1.0, 6.6]) * go; p.arms.clear(); hand = hand + mv; tip = tip + mv * [.6, 1.1, .9]; d = nrm(tip - hand); p.grip("R", hand, d, G31[1], (-1, -.75, -.35), flip=G31[0])
    lh = lerp((2.5, 3.3, 4.2), (2.0, 5.1, 5.9), w) + [0, br, 0] + np.array([1.2, -2.4, -2.6]) * go; ld = nrm(lerp((.25, -.35, 1), (.12, -.02, 1), w)); p.arm("L", lh, (1, -.6, -.1), p.hand_R("L", ld, (.25, 1, .1))); p.fingers("L", (4, 26, 40, 48), 6, (-6, 4))
    ay = b.head["foot.L"][1]; p.leg("L", (2.0, ay, 3.0), (.3, 0, 1), euler(0, 6, 0)).leg("R", (-2.3, ay, -3.4), (-.6, 0, 1), euler(0, -52, 0)); p.solve(); sp = spear_mesh(hand - d * 6.5, tip, blade=3.1, bw=.50)
    cam = Cam(np.array([2.6 - .4 * push, 7.9 - .2 * push, 18.4 - 1.5 * push]) + loc * .5, np.array([-.55, 6.2, 0]) + loc * .2, 47 - 1.5 * push, roll=-3.5 + math.degrees(ro[2]) * .25)
    im = c.setdefault("P31", Plain(GOLDEN, seed=9, trees=12)).render(cam, focus=17., blur=1.25, t=t)
    draw.SWAY[:] = [-.05 * w + .06 * hold + .015 * math.sin(t * 7), -.10 * w + .05 * math.sin(t * 5)]; sk = Skirt(b, 2.75, 3.95, "red", folds=11, seed=3)
    grit = ease(t, .62, .74); ex = dict(lid=float(lerp(.05, .34, look)), knit=.35 + .75 * w, brow=.02 - .045 * w, look=(.1 + .45 * look, .2 - 1.0 * look), wide=.95 + .1 * grit, smile=-.4, teeth=.8 * grit)
    return finish(over(im, render(A, p, cam, ex, sk, [sp], boil=(f // 3) * .9, scale=k).out()), f)

if __name__ == "__main__":
    n, out, a, b_ = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); k = int(sys.argv[5]) if len(sys.argv) > 5 else 2; st = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(out, exist_ok=True); fn = {7: shot7, 31: shot31}[n]
    for f in range(a, b_, st): cv2.imwrite(f"{out}/f{f:04d}.png", fn(f, k), [cv2.IMWRITE_PNG_COMPRESSION, 2])
