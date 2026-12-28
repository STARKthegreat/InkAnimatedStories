"""Mama Tausi, the film maker's one character. She belongs to this site: no film lead is copied here."""
import math
import numpy as np
from inkedkit import *
from inkedkit.people import lr

# Colours that the site lets people change. The numbers are only stand-ins: the site swaps them when it draws.
colour("dress", "#1f7a6c"); colour("dress2", "#f2b632"); colour("wrap", "#d9482b"); colour("wrap2", "#f6dfae"); colour("trim", "#7b2140")
colour("dress_t", "#123f39"); colour("wrap_t", "#6b1f14"); colour("skin_t", "#3a1a10"); colour("cheek_t", "#5a2416")      # pen ticks on each of them

def cheeks(pen):
    """Full cheeks: one short line on each."""
    for s in (-1, 1): pen.line([(.70 * s, .10), (.755 * s, .0), (.74 * s, -.12)], .4, t=8)
def paint_tausi(D, A):
    """Hair and skin from the kit, plus the strap of her sandals."""
    id = paint_person(D, A); R = A[:, :3]; h = D["b"].head; leg = A[:, 7:9].max(1) > .5; y = R[:, 1] - GROUND
    for S in "LR": f = h["foot." + S]; z = R[:, 2] - f[2] - .10 * np.abs(R[:, 0] - f[0]); id[leg & (R[:, 0] * (1 if S == "L" else -1) > 0) & (z > .62) & (z < 1.12) & (y > .10) & (y < 1.4)] = ID["trim"]
    return id

person("tausi", {"macrodetails/african-female-young": .75, "macrodetails/african-female-old": .25, "macrodetails/universal-female-young-averagemuscle-maxweight": 1.25, "stomach/stomach-pregnant-incr": .28, "torso/measure-waist-circ-incr": .5,
                 "head/head-round": .9, "head/head-fat-incr": .8, "chin/chin-height-decr": .5, "chin/chin-width-incr": .5, "neck/neck-double-incr": .8, "neck/neck-scale-horiz-incr": .4,
                 "cheek/*-cheek-volume-incr": 1, "nose/nose-scale-horiz-incr": .9, "nose/nose-volume-incr": .5, "nose/nose-scale-vert-decr": .3,
                 "mouth/mouth-scale-horiz-incr": .55, "mouth/mouth-lowerlip-height-decr": .5, "mouth/mouth-lowerlip-volume-decr": .3, "hip/hip-scale-horiz-incr": .5},
       prop=dict(hand=1.32, foot=1.20, head=(1.34, 1.24, 1.26), legs=.80, sink=.10, torso=(1.08, 1.06)), size=1.12, style="woman", art=cheeks, hair=1.02, paint=paint_tausi, edges=["hair", "trim"],
       face=dict(x=.345, y=.455, w=.41, h=.152, iris=.108, cant=.00, peak=0., ny=.035, nw=.245, bg=.115, bt=.060),
       colours=dict(skin="#7d4527", skin_l="#a8643c", palm="#c08a68", lipf="#8a3a35"),
       ticks=[("arms", 46, 20, .14, "#3a1a10"), ("hands", 20, 60, .10, "#3a1a10"), ("legs", 40, 70, .15, "#3a1a10"), ("face", 8, 80, .04, "#5a2416"), ("hair", 60, 80, .10, "#4a2f35")])

def spots(u, v, su, sv, r):
    """A staggered print of rounds."""
    q = np.floor(v / sv); a = (u / su + .5 * (q % 2)) % 1 - .5; b = (v / sv) % 1 - .5; return np.hypot(a * su, b * sv) < r
def bodice(a):
    th = np.arctan2(a[:, 0], a[:, 2] + .2) * 2.6; return np.where(spots(th, a[:, 1], 1.75, 1.45, .36), ID["dress2"], ID["dress"])
def wrapcloth(a):
    d = a[:, 1] * 1.0 + .55 * a[:, 0] + .22 * np.sin(a[:, 0] * 2.2 + a[:, 2]); return np.where(np.abs((d / .62) % 1 - .5) < .17, ID["wrap2"], ID["wrap"])

BELTS["mama"] = (.55, "trim", "stitch")
look("tausi", "tausi", top=None, wrap="dress", skirt=dict(clear=1.75, folds=7, rows=22, hem=.05, style="mama", flare=.10, col="dress"),
     clothes=[shirt("dress", sleeve=.40, hem=.50, neck=.55, off=.20, paint=bodice, edges=["dress2"], tick="#123f39", folds=40, drape=14),
              grown(lambda r: (r.head > .5) & (r.hy > .70 + .02 * r.noise + .42 * r.hz), "wrap", off=lambda r: .16 + .34 * np.clip((r.hy - .9) / .7, 0, 1), paint=wrapcloth, edges=["wrap2"], smooth=True, folds=14, tick="#6b1f14", drape=26, name="cap")])

def lobe(p, base, tip, w, flat, col="wrap", n=14, puff=1.):
    """One soft leaf of tied cloth, fixed to the head."""
    b, t = np.asarray(base, float), np.asarray(tip, float); d = nrm(t - b); L = np.linalg.norm(t - b); up = nrm(np.cross(d, [0, 0, 1.])); f = np.cross(up, d); V, T = [], []
    rows, m = 13, 18
    for i in range(rows):
        s = i / (rows - 1); r = w * math.sin(math.pi * min(1, .10 + .86 * s ** .8)) ** .75
        for k in range(m): q = 2 * math.pi * k / m; V.append(b + d * L * s + up * r * math.cos(q) + f * r * flat * math.sin(q) + np.array([0, 0, .12]) * math.sin(math.pi * s))
    for i in range(rows - 1):
        for k in range(m): T.append([i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k])
    V = np.array(V); W_ = np.array([p.at("head", v) for v in V]); o = Mesh(W_, tris(T), np.full(2 * len(T), ID[col]), "bow"); o.A = V; return o
def knot(p):
    """The bow at the front of her headwrap."""
    A = lobe(p, (.05, 1.62, .55), (1.25, 2.42, .18), .46, .45); B = lobe(p, (-.05, 1.62, .55), (-1.12, 2.58, .16), .48, .45); K = lobe(p, (-.30, 1.62, .66), (.32, 1.66, .66), .23, .9)
    for m, s in ((A, 1), (B, -1)):
        m.paint = lambda a, s=s: np.where(np.abs((np.abs(a[:, 0]) * 1.1 + a[:, 1] * .35) / .60 % 1 - .5) < .17, ID["wrap2"], ID["wrap"]); m.edges = [ID["wrap2"]]; m.spec = {}
    return [A, B, K] + [stud(p, s) for s in (-1, 1)]
def stud(p, s):
    """A round gold earring."""
    r = .135; m = lathe([(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, math.pi, 9)], "gold", (s * EAR[0], EAR[1], EAR[2]), "bow", n=14); m.V = np.array([p.at("head", v) for v in m.V]); return m
EAR = (1.36, -.04, .12)

class Mama(Fig):
    """Her figure in a scene: bow, earrings and the print on her skirt included."""
    def __init__(s, act, ex=None, extra=(), **k): super().__init__("tausi", act, ex, extra=tuple(extra) + tuple(knot(act.p)), **k)
    def prep(s, skirts):
        super().prep(skirts); sk = s.skirt; m = next(q for q in s.ms if q.name == "skirt"); f = np.repeat(np.linspace(0, 1, sk.rows), sk.nth); u = np.tile(sk.th, sk.rows); m.A = np.c_[np.sin(u), np.cos(u), f]; m.edges = [ID["dress2"]]; m.spec = {}
        m.paint = lambda a: np.where(spots(np.arctan2(a[:, 0], a[:, 1]) * 2.75, a[:, 2] * sk.len + .55, 17.28 / 9, 1.45, .42), ID["dress2"], ID["dress"]); return s
