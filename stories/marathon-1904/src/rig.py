"""Cut-out rig parts: each part is its own transparent layer at 2x with a pivot and named anchors."""
import os, math, json
import numpy as np
from PIL import Image
from kit import *

SC = 2.0
CACHE = os.path.join(os.path.dirname(__file__), "cache")
os.makedirs(CACHE, exist_ok=True)

class Part:
    def __init__(self, img, pivot, anchors):
        self.img = img; self.pivot = pivot; self.anchors = anchors

_mem = {}
def part(name, W, H, pivot, drawfn, anchors=None, pad=60, scale=SC, force=False):
    """Draw once, cache PNG. Canvas is padded on every side so rotation never clips."""
    key = name
    if key in _mem and not force:
        return _mem[key]
    fn = os.path.join(CACHE, name + ".png"); meta = fn + ".json"
    if os.environ.get("CEL_CACHE") == "1" and os.path.exists(fn) and os.path.exists(meta) and not force:
        img = Image.open(fn).convert("RGBA"); m = json.load(open(meta))
        p = Part(img, tuple(m["pivot"]), {k: tuple(v) for k, v in m["anchors"].items()})
    else:
        svg = Svg(W + 2 * pad, H + 2 * pad)
        svg.add('<g transform="translate(%d %d)">' % (pad, pad))
        anchors_out = drawfn(svg) or {}
        svg.add('</g>')
        anchors_all = dict(anchors or {}); anchors_all.update(anchors_out)
        anchors_all = {k: (v[0] + pad, v[1] + pad, v[2] if len(v) > 2 else 0.0) for k, v in anchors_all.items()}
        img = svg.raster(scale)
        tmp = "%s.%d.tmp.png" % (fn, os.getpid()); img.save(tmp); os.replace(tmp, fn)
        pv = (pivot[0] + pad, pivot[1] + pad)
        tmpm = "%s.%d.tmp" % (meta, os.getpid()); json.dump({"pivot": pv, "anchors": anchors_all}, open(tmpm, "w")); os.replace(tmpm, meta)
        p = Part(img, pv, anchors_all)
    _mem[key] = p
    return p

# ------------------------------------------------------------------ affine helpers (3x3)
def T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.0]])
def R(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
def S(sx, sy=None): sy = sx if sy is None else sy; return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1.0]])

def place(M, p, at=(0, 0), rot=0.0, sx=1.0, sy=1.0):
    """World matrix of part p whose pivot lands at `at` (in parent space M)."""
    return M @ T(*at) @ R(rot) @ S(sx, sy) @ T(-p.pivot[0], -p.pivot[1])

def anchor(Mpart, p, name):
    a = p.anchors[name]; v = Mpart @ np.array([a[0], a[1], 1.0])
    return v[:2], a[2]

# ------------------------------------------------------------------ generic limb
def capsule(p0, p1, w0, w1, bulge=0.0, n=14):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0; L = np.hypot(*d) + 1e-9; u = d / L; nrm = np.array([-u[1], u[0]])
    t = np.linspace(0, 1, n)
    wid = (w0 + (w1 - w0) * t) / 2 * (1 + bulge * np.sin(np.pi * t))
    left = p0 + np.outer(t * L, u) + np.outer(wid, nrm)
    right = p0 + np.outer(t * L, u) - np.outer(wid, nrm)
    capA = [p0 - u * w0 * 0.35]; capB = [p1 + u * w1 * 0.3]
    return np.vstack([capA, left, capB, right[::-1]])

def limb(svg, sh, L1, L2, bend, upper_w, fore_w, sleeve, sleeve_shade, skin_fore=True, cuff=None, seed=0,
         sleeve_len=1.0, fore_col=SKIN, direction=90):
    """Arm hanging along `direction` degrees from shoulder, forearm bent by `bend` (deg, + = forward/right)."""
    a1 = math.radians(direction); a2 = math.radians(direction - bend)
    el = (sh[0] + math.cos(a1) * L1, sh[1] + math.sin(a1) * L1)
    wr = (el[0] + math.cos(a2) * L2, el[1] + math.sin(a2) * L2)
    # forearm first (skin), sleeve over it
    F = capsule(el, wr, fore_w * 1.05, fore_w * 0.8, bulge=0.12)
    blob(svg, F, fore_col, seed + 1, shade_poly=halfplane(el, math.degrees(a2) + 180), shade_col=SKIN_D if fore_col == SKIN else shade(fore_col), line=3.4)
    svg.add(fine([(el[0] + 4, el[1] - 2), (el[0] + 8, el[1] + 5)], seed=seed + 9))
    U = capsule(sh, el, upper_w * 1.15, upper_w, bulge=0.15)
    if sleeve_len > 1.0:  # loose sleeve covers part of forearm
        sl = (el[0] + math.cos(a2) * L2 * (sleeve_len - 1), el[1] + math.sin(a2) * L2 * (sleeve_len - 1))
        U2 = capsule(el, sl, upper_w * 1.1, upper_w * 1.3)
        blob(svg, U2, sleeve, seed + 3, shade_poly=halfplane(el, math.degrees(a2) + 180), shade_col=sleeve_shade, line=3.6)
    if sleeve_len > 1.0 or sleeve != SKIN:
        blob(svg, U, sleeve, seed + 2, shade_poly=halfplane(sh, math.degrees(a1) + 180), shade_col=sleeve_shade, line=3.8)
    else:
        # bare arm: no outline across the shoulder end, so it merges into the deltoid on the body
        Pj = jitter_poly(U, seed + 2, 0.6); dd = pathd(Pj)
        svg.add('<path d="%s" fill="%s"/>' % (dd, sleeve)); cid = svg.clip(dd)
        svg.clipped(cid, [fillp(halfplane(sh, math.degrees(a1) + 180), sleeve_shade)])
        n_ = (len(U) - 2) // 2
        left, capB, right_rev = U[1:1 + n_], U[1 + n_], U[2 + n_:]
        svg.add(ink(np.vstack([left, [capB], right_rev]), w=3.8, seed=seed + 4, taper=0.3, taper_px=26))
    for k in range(3):
        t = 0.3 + 0.2 * k
        p = (sh[0] + (el[0] - sh[0]) * t, sh[1] + (el[1] - sh[1]) * t)
        svg.add(fine([(p[0] - upper_w * 0.25, p[1]), (p[0] + upper_w * 0.05, p[1] + 10)], seed=seed + 20 + k))
    return {"wrist": (wr[0], wr[1], a2), "elbow": (el[0], el[1], a1)}

def hand_part(name, pose, lit, scale_=1.0, ring=None, flip=1, seed=0):
    def d(svg):
        hand(svg, 70, 70, 0.0, pose, lit=lit, s=scale_, ring=ring, seed=seed, flip=flip)
    return part(name, 140 * scale_ + 10, 140, (70, 70), d, pad=40)


def wide_hand_part(name, pose, lit, s=1.0, ring=None):
    """Simplified hand for wide shots: mitten palm, three bold fingers + thumb, short nails, heavier line."""
    def d(svg):
        sk = SKIN; sh = SKIN_D if lit else hexmix(SKIN_D, VIOLET, 0.35)
        els = []
        palm = np.array([(-9, -8), (8, -15), (27, -16), (32, 0), (26, 15), (8, 14), (-9, 8)])
        if pose in ("fist", "grip"):
            fingers = [((26, -10 + k * 10), 0.0, 14, 13, 1.6) for k in range(3)]
        elif pose == "point":
            fingers = [((28, -9), 0.0, 34, 12, 0.0)] + [((26, 1 + k * 10), 0.0, 14, 13, 1.7) for k in range(2)]
        else:
            fingers = [((28, -11 + k * 11), -0.3 + k * 0.3, 32, 12, 0.08) for k in range(3)]
        for k, (anc, a0, L, wd, curl) in enumerate(fingers):
            a1 = a0 + curl
            p1 = (anc[0] + math.cos(a0) * L * 0.55, anc[1] + math.sin(a0) * L * 0.55)
            p2 = (p1[0] + math.cos(a1) * L * 0.45, p1[1] + math.sin(a1) * L * 0.45)
            F = capsule(anc, p1, wd, wd * 0.95) if curl > 1 else capsule(anc, p2, wd, wd * 0.85)
            if curl > 1:
                F2 = capsule(p1, p2, wd * 0.95, wd * 0.85); blob(svg, F2, sk, 31000 + k * 3, line=3.2)
            blob(svg, F, sk, 31010 + k * 3, line=3.2)
            tip = p2 if curl <= 1 else p2
            if pose not in ("fist",):
                svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (tip[0], tip[1], wd * 0.22, sh))
        th = capsule((4, -12), (14, -30) if pose not in ("fist", "grip") else (22, -20), 13, 11)
        blob(svg, th, sk, 31050, line=3.2)
        Pp_ = jitter_poly(palm, 31060, 0.5); dd_ = pathd(Pp_); svg.add('<path d="%s" fill="%s"/>' % (dd_, sk)); cid_ = svg.clip(dd_)
        svg.clipped(cid_, [fillp(halfplane((10, 6), 8), sh)])
        svg.add(ink(palm, w=3.6, seed=31061, taper=0.12))   # open at the wrist
        if ring:
            svg.add('<rect x="22" y="-14" width="7" height="12" fill="%s"/>' % ring)
            svg.add(sparkle(25, -12, 5))
    def d2(svg):
        svg.add('<g transform="translate(70 70) scale(%.3f)">' % s); d(svg); svg.add('</g>')
    return part(name, 140 * s + 10, 140, (70, 70), d2, pad=40)
