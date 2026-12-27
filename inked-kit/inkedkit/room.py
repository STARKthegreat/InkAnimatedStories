"""Inside the hut at night: a round mud room lit by its fire. And the grass seen from straight above."""
import math, functools
import numpy as np, cv2
from .ink3d import *
from .draw import tube, lathe, shield, GROUND, ID, C, LUT
from . import bg
from .bg import Solid, dabs, lookup, raster_solids, bgr, W, H, scrub, bush
from . import mh

R0, WALL = 27., 25.
WARM, COOL = np.array(bgr("#ff9a4a"), np.float32) / 255, np.array(bgr("#2b2f66"), np.float32) / 255

class Room:
    """fire: position of the hearth. door: azimuth of the doorway (0 = -z side, the back wall). hang: pattern of the shield on the wall."""
    def __init__(s, fire=(9., GROUND + 2.2, 4.), door=.62, props=True, amb=.42, power=2.1, hang="luo"): s.fire, s.door, s.amb, s.pw = np.array(fire, float), door, amb, power; s.hang = hang; s.sol = s._build(props)
    def light(s, w, n, t=0.):
        d = s.fire + np.array([0, 1.6, 0]) - w; r = np.linalg.norm(d, axis=1); fl = 1 + .06 * math.sin(t * 17) + .05 * math.sin(t * 29 + 1); f = np.clip(np.einsum("ij,ij->i", n, d) / r, 0, 1) * .75 + .25; return np.clip(s.pw * fl * f * 1.9 / (1 + (r / 15.) ** 2), 0, 1.25)
    def tint(s, col, l): l = l[:, None]; q = np.clip(l * 1.05, 0, 1); q = q * q * (3 - 2 * q); return col * (COOL * (s.amb * 2.1) * (1 - q) + (WARM * .62 + .52) * q)
    def _build(s, props):
        n = 72; th = np.linspace(0, 2 * np.pi, n, endpoint=False); tx, tx2 = dabs(77, 4200, 1024, 20, 90, .22), dabs(78, 2600, 1024, 50, 190, .30); o = []
        def ring(rs, hs): V = np.array([(q * math.sin(a), GROUND + h, -q * math.cos(a)) for q, h in zip(rs, hs) for a in th]); Q = np.array([[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rs) - 1) for i in range(n)]); return V, np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
        inward = lambda w: mh.nrm(-w * [1, 0, 1])
        mud, band, blk = (np.array(bgr(v), np.float32) for v in ("#c07a4a", "#f0dcb6", "#6a2f2c"))
        def wall(a, w, nn):
            an, y = np.arctan2(w[:, 0], -w[:, 2]), w[:, 1] - GROUND; t = lookup(tx, an * 520, y * 40) - .5; t2 = lookup(tx2, an * 330 + 90, y * 22) - .5; c = mud + (t * 46 + t2 * 40)[:, None]; u = an * R0 / 4.2; tri = np.abs((u % 1) - .5) * 2
            b1 = (y > 9.2) & (y < 9.6) | (y > 12.4) & (y < 12.8); b2 = (y > 9.6) & (y < 12.4) & ((y - 9.6) / 2.8 < 1 - tri); b3 = (y > 9.6) & (y < 12.4) & ~b2 & ((y - 9.6) / 2.8 > 1 - tri + .22); c[b1] = band + t[b1, None] * 40; c[b2] = blk + t[b2, None] * 40; c[b3] = band * .92 + t[b3, None] * 40
            c = s.tint(c, s.light(w, inward(w), s.t)); dd = np.abs((an - s.door + np.pi) % (2 * np.pi) - np.pi) * R0; top = 14.5 - .35 * np.maximum(dd - 1.5, 0) ** 1.6; m = (dd < 4.1) & (y < top); e = np.clip(np.minimum(4.1 - dd, top - y) / .5, 0, 1)
            sky = np.array(bgr("#31478f"), np.float32) * np.clip(.65 + y / 30, 0, 1.1)[:, None]; sky[y < 5.2] = np.array(bgr("#16204a"), np.float32); mo = np.hypot((an - s.door) * R0 - 1.3, y - 11.2); sky[mo < 1.25] = np.array(bgr("#fff3cf"), np.float32); st = lookup(tx, an * 900, y * 90) > .985; sky[st & (y > 5.5)] = 190; c[m] = (sky * e[:, None] + np.array(bgr("#241a30"), np.float32) * (1 - e[:, None]))[m]; return c
        V, T = ring([R0, R0], [0, WALL]); A = np.zeros((len(V), 1)); sw = Solid(V, T, A, wall); o.append(sw)
        def floor(a, w, nn):
            t = lookup(tx, w[:, 0] * 30, w[:, 2] * 26) - .5; t2 = lookup(tx2, w[:, 0] * 14, w[:, 2] * 12) - .5; c = np.array(bgr("#a5623c"), np.float32) + (t * 34 + t2 * 44)[:, None]; return s.tint(c, s.light(w, np.tile([0, 1., 0], (len(w), 1)), s.t) * .95)
        g = np.linspace(-R0, R0, 9); V = np.array([(x, GROUND, z) for z in g for x in g]); Q = np.array([[j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i] for j in range(8) for i in range(8)]); o.append(Solid(V, np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), np.zeros((81, 1)), floor))
        def roof(a, w, nn):
            an, rr = np.arctan2(w[:, 0], -w[:, 2]), np.hypot(w[:, 0], w[:, 2]); t = lookup(tx, rr * 16, an * 700) - .5; c = np.array(bgr("#8a5a35"), np.float32) * .8 + (t * 60)[:, None]; k = np.abs((an * 26 / (2 * np.pi)) % 1 - .5) * rr * .24; c[k < .28] = np.array(bgr("#4a2a24"), np.float32); h = np.abs((rr % 6.) - 3); c[h < .22] = np.array(bgr("#4a2a24"), np.float32); return s.tint(c, s.light(w, np.tile([0, -1., 0], (len(w), 1)), s.t) * .8)
        V, T = ring([R0 + 1.5, 14, 1.], [WALL - .6, WALL + 13, WALL + 24]); o.append(Solid(V, T, np.zeros((len(V), 1)), roof))
        if props:
            def solid(m, col=None):
                def pt(a, w, nn, m=m): return s.tint(LUT[np.clip(np.round(a[:, 0]).astype(int), 0, len(LUT) - 1)].astype(np.float32) if col is None else np.tile(np.array(bgr(col), np.float32), (len(a), 1)), s.light(w, nn, s.t) * 1.05 + .05)
                A = np.zeros((len(m.V), 1)); A[m.T[:, 0], 0] = m.mat; A[m.T[:, 1], 0] = m.mat; A[m.T[:, 2], 0] = m.mat; return Solid(m.V, m.T, A, pt)
            def onwall(an, y, off=1.2): return np.array([(R0 - off) * math.sin(an), GROUND + y, -(R0 - off) * math.cos(an)])
            sh = shield(onwall(-.62, 15.5, .9), -onwall(-.62, 0, 0) * [1, 0, 1], (0, 1, 0), s.hang, 9.5, 2.6)
            def psh(a, w, nn, m=sh): return s.tint(LUT[m.paint(a)].astype(np.float32), s.light(w, nn, s.t) * 1.1 + .05)
            o.append(Solid(sh.V, sh.T, sh.A, psh))
            for q, an in enumerate((-.36, -.31)): o.append(solid(tube([onwall(an, 0, 2.2), onwall(an + .02, 19, .5)], .16, "wood", n=8), "#7a4a2a")); o.append(solid(tube([onwall(an + .02, 19, .5), onwall(an + .022, 20.2, .45), onwall(an + .024, 22, .4)], [.1, .42, .02], "steel", n=8, flat=.4), "#8fa0bf"))
            for an0, an1 in ((-.12, .30),): o.append(solid(tube([onwall(a, 16.6, 1.6) for a in np.linspace(an0, an1, 8)], .34, "wood", n=8), "#6a3c22"))
            for i, (an, k, c) in enumerate([(-.08, 1.0, "#8a3a2a"), (.02, .8, "#c98a4a"), (.11, 1.15, "#6e2f2c"), (.21, .7, "#d9b070"), (.275, .9, "#8a3a2a")]): o.append(solid(lathe([(0, 0), (.9 * k, .1 * k), (1.35 * k, 1.0 * k), (1.1 * k, 1.9 * k), (.55 * k, 2.3 * k), (.62 * k, 2.8 * k)], "clay", onwall(an, 16.95, 1.7), n=20), c))
        s.t = 0.; return o
    def render(s, cam, focus=20., blur=1., t=0., scale=1.):
        s.t = t; im, m, zb = raster_solids(cam, s.sol, scale); im = np.where(m[..., None], im, 10.)
        coc = lambda d: blur * 26. * abs(1 / max(d, 3.) - 1 / focus) * focus / 6 * scale; far = cv2.GaussianBlur(im, (0, 0), max(.5, coc(45.))); w = np.clip(np.abs(1 / np.clip(zb, 3, 90) - 1 / focus) * focus * 1.5, 0, 1)[..., None].astype(np.float32); w = cv2.GaussianBlur(w, (0, 0), 3)[..., None]; im = im * (1 - w) + far * w
        im = np.clip(cv2.resize(im.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) / 255, 0, 1); g = glow(cam, s.fire, t); return np.clip(im + g, 0, 1)
    def wall_plane(s, V, L):
        """Where a ray from the fire through each vertex meets the wall or the floor."""
        d = V - L; a = d[:, 0] ** 2 + d[:, 2] ** 2 + 1e-9; b = L[0] * d[:, 0] + L[2] * d[:, 2]; c = L[0] ** 2 + L[2] ** 2 - (R0 - .15) ** 2; k = (-b + np.sqrt(np.maximum(b * b - a * c, 0))) / a; return L + d * k[:, None]

def glow(cam, fire, t, r=9., k=.22):
    q = cam.proj(np.array([fire + np.array([0, 1.5, 0])]))[0]
    if q[2] < 1: return 0.
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8; rr = cam.f / q[2] * r; g = np.exp(-(((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / rr ** 2)) * k * (1 + .12 * math.sin(t * 19) + .08 * math.sin(t * 31)); return cv2.resize(g, (W, H))[..., None] * WARM

def flames(cv, cam, base, t, h=3.2, w=1.5, seed=0, W0=3.):
    """A drawn fire: three nested tongues of flame that change shape, on crossed logs."""
    q = cam.proj(np.asarray(base, float)[None])[0]; ppu = cam.f / q[2]; f = int(t * 15)
    for lay, (col, k) in enumerate((("#e8501f", 1.), ("#ff9a2c", .70), ("#ffe07a", .40))):
        r = np.random.default_rng(seed * 100 + f * 3 + lay); n = 5; P = [(-w * k, .1)]
        for i in range(n): u = -1 + 2 * (i + .5) / n; pk = h * k * (1 - .55 * abs(u) ** 1.5) * r.uniform(.72, 1.18); P += [(u * w * k + r.normal(0, .10), pk), ((u + 1 / n) * w * k, pk * r.uniform(.35, .55))]
        P[-1] = (w * k, .1); P += [(w * .6 * k, -.35), (0, -.5), (-w * .6 * k, -.35)]; A = catmull(np.array(P), 5, closed=True); A = q[:2] + A * [ppu, -ppu]; cv.poly(A, bgr(col))
        if lay == 0: cv.line(np.r_[A, A[:1]], W0, sm=0, t0=0, t1=0, boil=f)

def logs(base, n=5, seed=0, l=2.6):
    o = []; r = np.random.default_rng(seed)
    for i in range(n): a = i * math.pi * 2 / n + r.uniform(-.2, .2); d = np.array([math.cos(a), 0, math.sin(a)]); o.append(tube([np.asarray(base) + d * l + [0, .25, 0], np.asarray(base) - d * .3 + [0, .75, 0]], .28, "wood", n=9))
    for i in range(3): a = i * 2.1 + .9; c = np.asarray(base) + 2.9 * np.array([math.cos(a), 0, math.sin(a)]); o.append(stone_ball(c + [0, .35, 0], .95, seed + i))
    return o
def stone_ball(c, r, seed=0, col="stone", sq=(1.15, .72, 1.)):
    g = np.random.default_rng(seed); th, ph = np.linspace(0, 2 * np.pi, 20, endpoint=False), np.linspace(0, np.pi, 11); V, T = [], []; k = g.normal(0, 1, (4, 3))
    for p in ph:
        for t in th: d = np.array([math.sin(p) * math.cos(t), math.cos(p), math.sin(p) * math.sin(t)]); V.append(c + d * sq * r * (1 + .09 * sum(math.sin(2.2 * (d @ q)) for q in k)))
    for i in range(10):
        for j in range(20): a, b, e, f = i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j; T += [[a, b, e], [a, e, f]]
    T = np.array(T); T = T[(np.array(V)[T[:, 0]] != np.array(V)[T[:, 1]]).any(1)]; return Mesh(np.array(V), T, np.full(len(T), ID[col]), "prop")

# ---------------------------------------------------------------- the grass from above
class Meadow:
    """Looking straight down: dabs of ground, blades of grass combed by the wind."""
    def __init__(s, pal=None, seed=2):
        s.p = pal or dict(a="#d08a3c", b="#b05f2e", c="#e3aa57", d="#7a4038", shade="#3a2f55"); size = 1536; r = np.random.default_rng(seed); d1, d2 = dabs(seed + 50, 5200, 1024, 14, 80, .3), dabs(seed + 51, 2600, 1024, 60, 220, .34); a, b, c, d = (np.array(bgr(s.p[k]), np.float32) for k in "abcd"); yy, xx = np.mgrid[0:size, 0:size]
        v = lookup(d2, xx.ravel() / 1.5, yy.ravel() / 1.5).reshape(size, size)[..., None]; u = lookup(d1, xx.ravel() / 1.5, yy.ravel() / 1.5).reshape(size, size)[..., None]; im = a * (1 - np.clip(v * 1.4 - .5, 0, 1)) + b * np.clip(v * 1.4 - .5, 0, 1); im += (u - .5) * 46; im = cv2.GaussianBlur(im, (0, 0), .8)
        for i in range(5200):
            x, y = r.uniform(0, size, 2); l = r.uniform(16, 52); an = r.normal(-.9, .5); col = (c if r.random() < .62 else d if r.random() < .22 else b) * .75 + a * .25 + r.normal(0, 7); e = (x + math.cos(an) * l, y + math.sin(an) * l); th = int(r.integers(1, 3))
            for ox in (-size, 0, size):
                for oy in (-size, 0, size):
                    if -60 < x + ox < size + 60 and -60 < y + oy < size + 60: cv2.line(im, (int(x + ox), int(y + oy)), (int(e[0] + ox), int(e[1] + oy)), tuple(float(q) for q in col), th, cv2.LINE_AA)
        im = cv2.GaussianBlur(im, (0, 0), 1.); s.im = np.clip(im, 0, 255).astype(np.float32); s.size = size; s.ppu = 46.
    def render(s, cam, t=0.):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx, dy = (xx + .5 - W / 2 - cam.shift[0]) / cam.f, -(yy + .5 - H / 2 - cam.shift[1]) / cam.f; R = cam.R.astype(np.float32); D1 = dx * R[0, 1] + dy * R[1, 1] + R[2, 1]; T = (GROUND - cam.pos[1]) / np.minimum(D1, -1e-3); X_ = cam.pos[0] + (dx * R[0, 0] + dy * R[1, 0] + R[2, 0]) * T; Z_ = cam.pos[2] + (dx * R[0, 2] + dy * R[1, 2] + R[2, 2]) * T
        return cv2.remap(s.im, ((X_ * s.ppu) % s.size).astype(np.float32), ((Z_ * s.ppu) % s.size).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) / 255
