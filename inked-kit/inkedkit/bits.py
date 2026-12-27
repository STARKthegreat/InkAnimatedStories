"""Small shared things: camera shake, spears that bounce or break, impact flashes, dust, blood."""
import math, os, json
import numpy as np, cv2
from .draw import *
from .bg import *
from .acting import ease, lerp, spring

SHAKE = None
def shake(name, t, t0=1.0):
    """Handheld camera motion recorded from a real camera (Camera Shakify, data CC0)."""
    global SHAKE
    if SHAKE is None: SHAKE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "shake.json")))
    s = SHAKE[name]; f = (t + t0) * s["fps"]; o = []
    for ch in ("location", "rotation_euler"):
        for i in range(3): k = np.array(s["ch"].get(f"{ch}{i}", [[0, 0]]), float); o.append(np.interp(f % k[-1, 0] if k[-1, 0] else 0, k[:, 0], k[:, 1]))
    return np.array(o[:3]), np.array(o[3:])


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
        r = np.random.default_rng(abs(int(sd)) + 7)
        for i in range(7):
            P = np.array([[x + r.normal(0, .9) * (1 + 2 * age), GROUND + .25 + r.uniform(0, 1.3) * age * 1.8, z + r.normal(0, .8) * (1 + age)]]); q = cam.proj(P)[0]
            if q[2] < 4: continue
            R = cam.f / q[2] * (.5 + 1.5 * age) * r.uniform(.6, 1.2); l = np.zeros_like(m); cv2.ellipse(m, ((float(q[0]), float(q[1])), (float(2 * R), float(1.3 * R)), float(r.uniform(-20, 20))), float(.42 * (1 - age / .9)), -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 13)[..., None]; return b * (1 - m) + np.array(bgr(col), np.float32) / 255 * m


def bouncer(t, th, hit, d, out, spin=7., speed=170., L=13.5, seed=0, first=False):
    """A spear that flies in along d, meets `hit` at time th and tumbles away along `out`."""
    hit, d, out = np.asarray(hit, float), nrm(d), nrm(out); u = t - th
    if u < 0:
        if u < -.35: return []
        tip = hit + d * speed * u; return spear_mesh(tip - d * L, tip)
    if u > .75: return []
    c = hit - d * L * .35 + out * 30 * u + np.array([0, -26, 0]) * u * u; ax = nrm(np.cross(d, out) + [0, .01, 0]); q = rot(ax, math.degrees(spin * u)) @ d; return spear_mesh(c - q * L * .5, c + q * L * .5)

def flash(points, t, scale=1.):
    """after= hook: drawn stars and chips at each (time, 3D point, seed)."""
    def f(cv, cam, W0, ppu):
        for th, p, sd in points:
            u = t - th
            if 0 <= u < .75: burst(cv, cam.proj(np.asarray(p, float)[None])[0], u, ppu * scale, W0, sd)
    return f

def jitter(t, hits, amp=.25, f=11.):
    """Camera knock after each hit."""
    o = np.zeros(3)
    for i, h in enumerate(hits):
        u = t - h
        if u >= 0: o += amp * math.exp(-9 * u) * np.array([math.sin(u * f * 6.3 + i), math.cos(u * f * 5.1 + 2 * i), 0])
    return o

def blob(c, r, seed, n=26, rough=.35):
    """Rough splash outline."""
    g = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, n, endpoint=False); k = 1 + rough * g.normal(0, 1, n) * np.where(np.arange(n) % 3 == 0, 1.5, .4); return catmull(np.c_[np.cos(a), np.sin(a)] * (r * np.clip(k, .45, 2.3))[:, None], 5, closed=True) + c

def finish(im, f, cap=None):
    """Light finish only: a touch of paper grain and a gentle edge fall-off. No yellow wash."""
    if not hasattr(finish, "v"):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx - W / 2) / (W * .72), (yy - H / 2) / (H * .66)); finish.v = (1 - .20 * np.clip(r - .5, 0, 1) ** 1.5)[..., None]; finish.p = (cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1) * .022)[..., None]
    im = np.clip(im * finish.v + finish.p * (.35 + im * (1 - im) * 2), 0, 1); return (im * 255 + .5).astype(np.uint8)

