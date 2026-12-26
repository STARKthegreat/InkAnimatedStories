"""Hand-inked cel kit: ink polygons, fills with hard shade splits, textures, hands, eyes, teeth.
All drawing is SVG fill polygons (never SVG stroke). Units = output pixels at 1080 wide."""
import math, subprocess, io
import numpy as np
from PIL import Image

INK = "#170b08"
FINE = "#4d140a"
# ---- LOCKED PALETTE: Luanda Magere (Luo legend, Lake Victoria basin) ----
# 1 cool structural blue  : COBALT   (night, distant hills, cel shadows on cloth/ground)
# 2 unified warm skin     : SKIN (burnt orange-red) + SKIN_D shadow + SKIN_L highlight
# 3 pale neutral          : CREAM    (sky glow, ivory, feathers, eye whites)
# 4 story accent          : GOLD     (savannah grass, sun, firelight)
# 5 story accent          : RED      (crimson: blood, hide sashes, Nandi shield paint)
# Every other colour is a tint/shade mix of these five (+ the sepia inks).
COBALT, COBALT_D, COBALT_L, SKY = "#2c4a9a", "#17255e", "#8197d2", "#dfe2ee"
SKIN, SKIN_D, SKIN_L = "#a9532f", "#5f2630", "#dc8a5c"
CREAM, CREAM_D = "#f1e4c8", "#c9b391"
GOLD, GOLD_D, GOLD_L = "#e2a93b", "#9c6418", "#f6d684"
RED, RED_D = "#b52a22", "#6e1610"
GREEN, GREEN_D, GREEN_L = COBALT_L, COBALT, SKY   # no green in this story: aliases keep shared helpers working
LILAC = "#efe5d6"            # eye whites: cream pushed slightly cool
MOUTH = "#2e0c0a"; TONGUE = "#c0483a"; GUM = "#d77a68"
NIGHT_LIT, NIGHT_LIT_L = "#f0b27a", "#ffe9c8"
LIP_U, LIP_L = "#6f2a27", "#8c3a2e"
HAIR = "#1d0e0a"; HAIR_L = "#4a2a20"
IRIS = "#3a1a0f"

def hexmix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))

VIOLET = "#3c3478"
def shade(c, t=0.42):
    return hexmix(c, VIOLET, t)

BOIL = [0.0]          # line boil: shifts the pen wobble a little on every new drawing, as re-traced cels do
# ------------------------------------------------------------------ geometry
def cr(pts, closed=False, step=3.0):
    P = np.asarray(pts, float)
    if len(P) == 2:
        L = np.hypot(*(P[1] - P[0])); n = max(2, int(L / step))
        t = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - t) + P[1] * t
    if closed:
        Q = np.vstack([P[-1], P, P[0], P[1]])
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        n = max(3, int(np.hypot(*(p2 - p1)) / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed:
        out.append(Q[-2][None])
    return np.vstack(out)

def pathd(poly):
    p = np.asarray(poly)
    return "M" + " L".join("%.2f %.2f" % (x, y) for x, y in p) + " Z"

def _normals(C):
    g = np.gradient(C, axis=0); n = np.hypot(g[:, 0], g[:, 1]) + 1e-9
    return np.stack([-g[:, 1] / n, g[:, 0] / n], 1)

def ink(pts, w=4.0, seed=0, taper=0.22, wob=0.7, color=INK, op=1.0, press=0.4,
        closed=False, taper_px=38, start=1.0, end=1.0):
    """Variable-width dip-pen stroke as a filled polygon."""
    rng = np.random.default_rng(seed)
    C = cr(pts, closed=closed)
    if closed:
        C = np.vstack([C, C[:1]])
    if len(C) < 2:
        return ""
    d = np.diff(C, axis=0); s = np.concatenate([[0], np.cumsum(np.hypot(d[:, 0], d[:, 1]))]); L = s[-1]
    if L < 0.5:
        return ""
    nrm = _normals(C)
    ph = rng.uniform(0, 2 * np.pi, 4) + BOIL[0]; f = rng.uniform(0.025, 0.05)
    wobble = wob * (0.6 * np.sin(s * f + ph[0]) + 0.4 * np.sin(s * f * 2.7 + ph[1]))
    C2 = C + nrm * wobble[:, None]
    t = s / L
    pr = (1 - press) + press * (0.55 * np.sin(np.pi * t) + 0.45 * (0.5 + 0.5 * np.sin(s * 0.045 + ph[2])))
    if closed:
        tp = np.ones_like(t)
    else:
        tl = min(taper * L, taper_px)
        a = np.clip(s / max(tl, 1e-3), 0, 1); b = np.clip((L - s) / max(tl, 1e-3), 0, 1)
        tp = (start * 0 + 1) * np.minimum(a ** 0.65 if start else 1, b ** 0.65 if end else 1)
    hw = 0.5 * w * pr * tp + 0.12
    poly = np.vstack([C2 + nrm * hw[:, None], (C2 - nrm * hw[:, None])[::-1]])
    o = '' if op >= 1 else ' fill-opacity="%.2f"' % op
    return '<path d="%s" fill="%s"%s/>' % (pathd(poly), color, o)

def fine(pts, w=2.2, seed=0, **k):
    k.setdefault("op", 0.72); k.setdefault("color", FINE)
    return ink(pts, w=w, seed=seed, **k)

def jitter_poly(pts, seed, amt=0.7, closed=True):
    rng = np.random.default_rng(seed + 991)
    C = cr(pts, closed=closed)
    return C + rng.normal(0, amt, C.shape) * 0.6

def outline(pts, w=4.0, seed=0, pieces=2, color=INK, op=1.0, wob=0.7):
    """Closed outline drawn as overlapping open strokes so joins come to points."""
    C = cr(pts, closed=True); n = len(C); out = []
    rng = np.random.default_rng(seed + 17)
    off = int(rng.integers(0, n))
    for k in range(pieces):
        a = off + int(k * n / pieces) - 3; b = off + int((k + 1) * n / pieces) + 4
        idx = np.arange(a, b) % n
        out.append(ink(C[idx][::2] if len(idx) > 8 else C[idx], w=w, seed=seed + k, color=color, op=op, wob=wob))
    return "".join(out)

def halfplane(p, ang_deg, size=4000):
    """Big polygon covering the side to the LEFT of a line through p with direction ang."""
    a = math.radians(ang_deg); d = np.array([math.cos(a), math.sin(a)]); n = np.array([d[1], -d[0]])
    p = np.asarray(p, float)
    return np.array([p - d * size, p + d * size, p + d * size + n * size, p - d * size + n * size])

def ellipse_pts(cx, cy, rx, ry, n=16, rot=0, seed=None, lump=0.0):
    rng = np.random.default_rng(seed if seed is not None else 0)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    r = 1 + (rng.uniform(-lump, lump, n) if lump else 0)
    x = rx * np.cos(t) * r; y = ry * np.sin(t) * r
    c, s = math.cos(rot), math.sin(rot)
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)

def xf(pts, dx=0, dy=0, sx=1, sy=1, rot=0, ox=0, oy=0):
    P = np.asarray(pts, float) - [ox, oy]; P = P * [sx, sy]
    c, s = math.cos(rot), math.sin(rot)
    P = np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c], 1)
    return P + [ox + dx, oy + dy]

# ------------------------------------------------------------------ SVG doc
class Svg:
    def __init__(self, w, h):
        self.w, self.h = w, h; self.defs = []; self.els = []; self.n = 0
    def add(self, *e):
        self.els.extend(x for x in e if x)
    def clip(self, d):
        self.n += 1; cid = "c%d" % self.n
        self.defs.append('<clipPath id="%s"><path d="%s"/></clipPath>' % (cid, d)); return cid
    def clipped(self, cid, elems):
        self.add('<g clip-path="url(#%s)">%s</g>' % (cid, "".join(elems)))
    def blurdef(self, sd):
        self.n += 1; fid = "f%d" % self.n
        self.defs.append('<filter id="%s" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="%.1f"/></filter>' % (fid, sd))
        return fid
    def text(self, scale=1.0):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><defs>%s</defs>%s</svg>'
                % (int(self.w * scale), int(self.h * scale), self.w, self.h, "".join(self.defs), "".join(self.els)))
    def raster(self, scale=2.0):
        r = subprocess.run(["rsvg-convert"], input=self.text(scale).encode(), capture_output=True)
        if r.returncode:
            raise RuntimeError(r.stderr.decode()[:500])
        return Image.open(io.BytesIO(r.stdout)).convert("RGBA")

def fillp(poly, color, op=1.0):
    o = '' if op >= 1 else ' fill-opacity="%.2f"' % op
    return '<path d="%s" fill="%s"%s/>' % (pathd(poly), color, o)

def blob(svg, pts, fill, seed, shade_poly=None, shade_col=None, light_poly=None, light_col=None,
         line=4.0, ink_on=True, jit=0.7, pieces=2, extra=None, line_col=INK):
    """Flat fill, hard-edged shade/light shapes clipped inside, inked outline. Returns clip id."""
    P = jitter_poly(pts, seed, jit)
    d = pathd(P)
    svg.add('<path d="%s" fill="%s"/>' % (d, fill))
    cid = svg.clip(d)
    inner = []
    if shade_poly is not None:
        inner.append(fillp(shade_poly, shade_col or shade(fill)))
    if light_poly is not None:
        inner.append(fillp(light_poly, light_col))
    if extra:
        inner.extend(extra(cid) if callable(extra) else extra)
    if inner:
        svg.clipped(cid, inner)
    if ink_on:
        svg.add(outline(pts, w=line, seed=seed, pieces=pieces, color=line_col))
    return cid

# ------------------------------------------------------------------ textures
def ticks(bbox, n, seed, ln=7, ang=60, spread=25, w=1.8, color=FINE, op=0.7, curve=0.0):
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = bbox; out = []
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        a = math.radians(ang + rng.uniform(-spread, spread)); l = ln * rng.uniform(0.6, 1.3)
        dx, dy = math.cos(a) * l, math.sin(a) * l
        mid = (x + dx / 2 - dy * curve, y + dy / 2 + dx * curve)
        out.append(ink([(x, y), mid, (x + dx, y + dy)], w=w, seed=seed * 31 + i, color=color, op=op, wob=0.2, taper=0.5))
    return out

def dots(bbox, n, seed, r=1.3, color=FINE, op=0.6):
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = bbox
    return ['<circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" fill-opacity="%.2f"/>' %
            (rng.uniform(x0, x1), rng.uniform(y0, y1), r * rng.uniform(0.6, 1.3), color, op) for _ in range(n)]

def dash_rows(bbox, seed, gap=10, dash=6, ang=0, slant=40, w=2.0, color=FINE, op=0.65, jit=2.0):
    """Rows of short dashes (fur / wool / knit / scales)."""
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = bbox; out = []; row = 0
    y = y0
    while y < y1:
        x = x0 + (row % 2) * gap * 0.5
        while x < x1:
            a = math.radians(slant + rng.uniform(-15, 15))
            px, py = x + rng.normal(0, jit * 0.4), y + rng.normal(0, jit * 0.4)
            out.append(ink([(px, py), (px + math.cos(a) * dash, py + math.sin(a) * dash)],
                           w=w, seed=int(rng.integers(1e9)), color=color, op=op, wob=0.1, taper=0.5))
            x += gap
        y += gap * 0.8; row += 1
    if ang:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        return ['<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (ang, cx, cy, "".join(out))]
    return out

def crack(x, y, seed, length=60, ang=80, depth=2, w=2.2, color=INK, op=0.85):
    rng = np.random.default_rng(seed); out = []
    pts = [(x, y)]; a = math.radians(ang)
    for i in range(6):
        a += rng.normal(0, 0.45); step = length / 6
        x += math.cos(a) * step; y += math.sin(a) * step; pts.append((x, y))
        if depth and rng.random() < 0.3:
            out += crack(x, y, seed * 7 + i, length * 0.45, math.degrees(a) + rng.choice([-50, 50]), depth - 1, w * 0.7, color, op)
    out.insert(0, ink(pts, w=w, seed=seed, color=color, op=op, wob=0.3, taper=0.4))
    return out

def masonry(bbox, seed, course=46, block=(70, 130), w=2.6, color=INK, op=0.9, ncracks=4):
    """Broken course lines, staggered joints, branching cracks."""
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = bbox; out = []
    y = y0 + course * rng.uniform(0.3, 1)
    while y < y1:
        x = x0
        while x < x1:
            seg = rng.uniform(80, 220); xe = min(x + seg, x1)
            yy = y + rng.normal(0, 1.2)
            out.append(ink([(x, yy), ((x + xe) / 2, yy + rng.normal(0, 1.5)), (xe, yy + rng.normal(0, 1.2))],
                           w=w, seed=int(rng.integers(1e9)), color=color, op=op, wob=0.6))
            x = xe + rng.uniform(6, 22)
        x = x0 + rng.uniform(0, block[0])
        while x < x1:
            out.append(ink([(x, y - course + 4), (x + rng.normal(0, 2), y - 4)], w=w * 0.9,
                           seed=int(rng.integers(1e9)), color=color, op=op, wob=0.3, taper=0.35))
            x += rng.uniform(*block)
        y += course
    for i in range(ncracks):
        out += crack(rng.uniform(x0, x1), rng.uniform(y0, y1), seed + 100 + i, rng.uniform(40, 90), rng.uniform(50, 130), 2, 2.0, color, op * 0.9)
    out += ticks(bbox, int((x1 - x0) * (y1 - y0) / 2600), seed + 5, ln=5, ang=20, spread=60, w=1.6, op=0.5)
    return out

def wood_grain(bbox, seed, seam=38, vertical=False, w=2.4):
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = bbox; out = []
    if vertical:
        x = x0 + seam
        while x < x1:
            out.append(ink([(x + rng.normal(0, 1), y0 - 5), (x + rng.normal(0, 2), (y0 + y1) / 2), (x + rng.normal(0, 1), y1 + 5)], w=w, seed=int(rng.integers(1e9)), wob=0.5))
            x += seam * rng.uniform(0.85, 1.15)
    else:
        y = y0 + seam
        while y < y1:
            out.append(ink([(x0 - 5, y + rng.normal(0, 1)), ((x0 + x1) / 2, y + rng.normal(0, 2)), (x1 + 5, y + rng.normal(0, 1))], w=w, seed=int(rng.integers(1e9)), wob=0.5))
            y += seam * rng.uniform(0.85, 1.15)
    out += ticks(bbox, int((x1 - x0) * (y1 - y0) / 700), seed + 3, ln=9, ang=90 if vertical else 0, spread=8, w=1.6, op=0.6, curve=0.15)
    # knots
    for i in range(int((x1 - x0) * (y1 - y0) / 30000) + 1):
        cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1)
        out.append(ink(ellipse_pts(cx, cy, 6, 3, 8, 0 if not vertical else 1.57), w=1.8, seed=i + seed, closed=True, color=FINE, op=0.7))
    return out

def scroll(cx, cy, r, seed, w=2.2, color=GOLD, ink_col=FINE, flip=1):
    """Brocade scroll: spiral + leaf ticks."""
    t = np.linspace(0, 3.6 * np.pi, 40); rr = r * (1 - t / (4.2 * np.pi))
    pts = np.stack([cx + flip * rr * np.cos(t), cy + rr * np.sin(t)], 1)
    out = [ink(pts, w=w * 1.6, seed=seed, color=color, wob=0.2)]
    out.append(ink(pts, w=w * 0.6, seed=seed + 1, color=ink_col, op=0.6, wob=0.2))
    for k in range(3):
        a = k * 2.1 + 0.4
        x, y = cx + flip * r * 1.05 * math.cos(a), cy + r * 1.05 * math.sin(a)
        out.append(ink([(x, y), (x + flip * 6 * math.cos(a + 0.8), y + 6 * math.sin(a + 0.8))], w=w * 1.4, seed=seed + 5 + k, color=color, taper=0.5))
    return out

def medallion(cx, cy, r, seed, ring=GOLD, core=RED):
    out = ['<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, cy, r, ring),
           '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, cy, r * 0.55, core)]
    out.append(ink(ellipse_pts(cx, cy, r, r, 14), w=2.0, seed=seed, closed=True, color=FINE, op=0.8))
    for k in range(8):
        a = k * math.pi / 4
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78, r * 0.11, FINE))
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, cy, r * 0.16, GOLD_L))
    return out

def meander(x0, y, x1, h, seed, color=RED, ink_col=INK, w=3.0):
    """Greek-key border band."""
    out = [fillp(np.array([(x0, y), (x1, y), (x1, y + h), (x0, y + h)]), color)]
    u = h / 5.0; x = x0 + u
    rng = np.random.default_rng(seed); k = 0
    while x + 4 * u < x1:
        pts = [(x, y + 4 * u), (x, y + u), (x + 3 * u, y + u), (x + 3 * u, y + 3 * u), (x + 1.6 * u, y + 3 * u), (x + 1.6 * u, y + 2.2 * u)]
        out.append(ink(pts, w=w * 0.7, seed=seed + k, color=CREAM, wob=0.3, taper=0.1))
        x += 4.2 * u; k += 1
    out.append(ink([(x0, y), (x1, y)], w=w, seed=seed + 900, wob=0.6))
    out.append(ink([(x0, y + h), (x1, y + h)], w=w, seed=seed + 901, wob=0.6))
    return out

def sparkle(cx, cy, r, color="#fff6d8"):
    p = []
    for k in range(8):
        a = k * math.pi / 4; rr = r if k % 2 == 0 else r * 0.22
        p.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return fillp(np.array(p), color)

# ------------------------------------------------------------------ face parts
def eye(svg, cx, cy, r, mode="open", look=(0, 0), seed=0, lid_col=SKIN, lid_shade=SKIN_D, bags=2, lash_w=4.6, flip=1):
    """Small hooded eye with lilac white, thick lash line, stacked bags."""
    out = []
    if mode == "shock":
        R = r * 1.9
        P = ellipse_pts(cx, cy - r * 0.3, R, R * 1.08, 18, seed=seed, lump=0.04)
        out.append(fillp(jitter_poly(P, seed, 0.4), LILAC))
        out.append(ink(P, w=3.4, seed=seed, closed=True))
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx + look[0] * R * 0.3, cy - r * 0.3 + look[1] * R * 0.3, max(1.6, r * 0.18), INK))
        for b in range(bags):
            yb = cy + R * 0.95 + b * 5.5
            out.append(fine([(cx - R * 0.7, yb), (cx, yb + 3), (cx + R * 0.7, yb)], w=2.0, seed=seed + 40 + b))
        svg.add(*out); return
    if mode in ("blink", "joy"):
        bend = -1 if mode == "joy" else 1
        out.append(ink([(cx - r * 1.15, cy), (cx, cy + bend * r * 0.55), (cx + r * 1.15, cy)], w=lash_w, seed=seed, taper=0.3))
        out.append(ink([(cx + flip * r * 1.0, cy), (cx + flip * r * 1.45, cy - r * 0.35)], w=2.6, seed=seed + 1, taper=0.5))
        for b in range(bags):
            yb = cy + r * (0.9 if mode == "blink" else 0.55) + b * 5.5
            out.append(fine([(cx - r * 0.9, yb), (cx, yb + 2.5 + (bend < 0) * 2), (cx + r * 0.9, yb)], w=2.0, seed=seed + 40 + b))
        svg.add(*out); return
    lid = {"open": 0.38, "anger": 0.58, "smug": 0.62, "fear": 0.2, "sad": 0.5}.get(mode, 0.38)
    W = ellipse_pts(cx, cy, r * 1.15, r * 0.82, 16, seed=seed, lump=0.05)
    d = pathd(jitter_poly(W, seed, 0.3))
    svg.add('<path d="%s" fill="%s"/>' % (d, LILAC))
    cid = svg.clip(d)
    pr = r * (0.42 if mode in ("open", "smug", "sad") else 0.26)
    px, py = cx + look[0] * r * 0.45, cy + look[1] * r * 0.3 + r * 0.08
    lidtop = cy - r * 0.82 + lid * r * 1.64
    inner = ['<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (px, py, pr, INK),
             '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (px - pr * 0.35, py - pr * 0.4, pr * 0.28, LILAC)]
    tilt = {"anger": 0.35 * flip, "sad": -0.35 * flip}.get(mode, 0)
    lidpoly = np.array([(cx - r * 2, cy - r * 3), (cx + r * 2, cy - r * 3), (cx + r * 2, lidtop + tilt * r * 2), (cx - r * 2, lidtop - tilt * r * 2)])
    inner.append(fillp(lidpoly, lid_col))
    svg.clipped(cid, inner)
    lash = [(cx - r * 1.2, lidtop - tilt * r * 1.2 + r * 0.15), (cx, lidtop - r * 0.02), (cx + r * 1.2, lidtop + tilt * r * 1.2 + r * 0.15)]
    svg.add(ink(lash, w=lash_w, seed=seed + 2, taper=0.28))
    svg.add(ink([(cx + flip * r * 1.1, lash[2][1] if flip > 0 else lash[0][1]), (cx + flip * r * 1.55, lidtop - r * 0.3)], w=2.6, seed=seed + 3, taper=0.5))
    # hood crease
    svg.add(fine([(cx - r * 1.0, lidtop - r * 0.45), (cx, lidtop - r * 0.7), (cx + r * 1.05, lidtop - r * 0.42)], w=2.2, seed=seed + 4))
    svg.add(fine([(cx - r * 0.9, cy + r * 0.82), (cx, cy + r * 0.95), (cx + r * 0.9, cy + r * 0.78)], w=1.8, seed=seed + 5))
    for b in range(bags):
        yb = cy + r * 1.25 + b * 5.5
        svg.add(fine([(cx - r * 0.8 + b * 2, yb), (cx, yb + 3), (cx + r * 0.85, yb - 1)], w=2.0, seed=seed + 40 + b))

def teeth_row(x0, x1, y, h, n, seed, down=True, gold_idx=(), gap_idx=(), curve=0.0):
    out = []; wdt = (x1 - x0) / n
    for i in range(n):
        if i in gap_idx:
            continue
        xa = x0 + i * wdt + 0.6; xb = xa + wdt - 1.2
        tcen = (i + 0.5) / n; dy = curve * (4 * (tcen - 0.5) ** 2)
        hh = h * (0.85 + 0.15 * math.sin(i * 2.3 + seed))
        if down:
            P = np.array([(xa, y + dy - 2), (xb, y + dy - 2), (xb, y + dy + hh * 0.8), ((xa + xb) / 2, y + dy + hh), (xa, y + dy + hh * 0.8)])
        else:
            P = np.array([(xa, y + dy + 2), (xb, y + dy + 2), (xb, y + dy - hh * 0.8), ((xa + xb) / 2, y + dy - hh), (xa, y + dy - hh * 0.8)])
        col = GOLD if i in gold_idx else CREAM
        out.append(fillp(P, col))
        out.append(ink(P, w=1.6, seed=seed + i, color=FINE, op=0.85, wob=0.15, closed=True))
        if i in gold_idx:
            out.append(sparkle((xa + xb) / 2, y + dy + (hh * 0.4 if down else -hh * 0.4), 4))
    return out

def mouth(svg, cx, cy, wd, open_=0.0, smile=0.0, seed=0, gold_idx=(), gap_idx=(), shape="wide"):
    """Fully drawn mouth: lip rim, dark interior, tongue, two rows of teeth, gums on grin."""
    if open_ < 0.05:
        c = smile * wd * 0.35
        svg.add(ink([(cx - wd / 2, cy - c), (cx - wd * 0.2, cy + c * 0.3), (cx, cy + c * 0.45), (cx + wd * 0.2, cy + c * 0.3), (cx + wd / 2, cy - c)], w=3.6, seed=seed, taper=0.3))
        for sgn in (-1, 1):
            ex = cx + sgn * wd / 2
            svg.add(fine([(ex - sgn * 2, cy - c - 3), (ex + sgn * 4, cy - c + (6 if smile >= 0 else -4))], w=2.2, seed=seed + 7 + sgn))
        svg.add(fine([(cx - wd * 0.25, cy + 10 + abs(c) * 0.3), (cx, cy + 13 + abs(c) * 0.3), (cx + wd * 0.25, cy + 10 + abs(c) * 0.3)], w=2.0, seed=seed + 9))
        return
    h = wd * 0.75 * open_
    hw = wd / 2 * (0.75 if shape == "O" else 1.0)
    c = smile * wd * 0.25
    top = [(cx - hw, cy - c), (cx - hw * 0.5, cy - h * 0.18 - c * 0.2), (cx, cy - h * 0.2), (cx + hw * 0.5, cy - h * 0.18 - c * 0.2), (cx + hw, cy - c)]
    bot = [(cx + hw, cy - c), (cx + hw * 0.6, cy + h * 0.75), (cx, cy + h), (cx - hw * 0.6, cy + h * 0.75)]
    P = np.array(top + bot)
    d = pathd(jitter_poly(P, seed, 0.4))
    svg.add('<path d="%s" fill="%s"/>' % (d, MOUTH))
    cid = svg.clip(d)
    inner = []
    inner.append(fillp(ellipse_pts(cx, cy + h * 0.95, hw * 0.62, h * 0.38, 14), TONGUE))
    inner.append(fine([(cx, cy + h * 0.7), (cx, cy + h * 0.95)], w=1.8, seed=seed + 3, color=RED_D))
    if smile > 0.3:
        inner.append(fillp(np.array([(cx - hw * 1.1, cy - h * 0.4), (cx + hw * 1.1, cy - h * 0.4), (cx + hw, cy - h * 0.05), (cx - hw, cy - h * 0.05)]), GUM))
        ty = cy - h * 0.06
    else:
        ty = cy - h * 0.18
    n = max(6, int(wd / 9))
    inner += teeth_row(cx - hw * 0.92, cx + hw * 0.92, ty, max(6, h * 0.24), n, seed, True, gold_idx, gap_idx, curve=h * 0.12)
    inner += teeth_row(cx - hw * 0.7, cx + hw * 0.7, cy + h * 0.83, max(5, h * 0.18), max(5, n - 2), seed + 50, False, (), (), curve=-h * 0.1)
    svg.clipped(cid, inner)
    svg.add(ink(np.vstack([P, P[:1]]), w=3.6, seed=seed + 1, wob=0.4))
    svg.add(fine([(cx - hw * 0.5, cy + h * 1.12), (cx, cy + h * 1.2), (cx + hw * 0.5, cy + h * 1.12)], w=2.2, seed=seed + 4))

def jaw_warp(pts, mouth_y, drop, cx=None, narrow=0.06, band=26):
    P = np.array(pts, float)
    k = np.clip((P[:, 1] - mouth_y) / band, 0, 1)
    P[:, 1] += drop * k
    if cx is not None:
        P[:, 0] = cx + (P[:, 0] - cx) * (1 - narrow * k * (drop / 40.0))
    return P

def nostril(svg, x, y, s, flare, seed, flip=1):
    svg.add(ink([(x - flip * s, y - s * 0.3), (x, y + s * 0.35 * (1 + flare)), (x + flip * s * 0.9 * (1 + flare), y - s * 0.1)], w=3.0, seed=seed, taper=0.35))

def brow(svg, pts, seed, color=INK, w=7, pale=False):
    if pale:
        P = np.array(pts, float); n = _normals(cr(P))
        C = cr(P); top = C + n * w * 0.6; bot = C - n * w * 0.6
        rng = np.random.default_rng(seed); poly = []
        for i in range(0, len(top), 3):
            poly.append(top[i] + n[i] * rng.uniform(0, w * 0.9))
        poly = np.vstack([poly, bot[::-1]])
        svg.add(fillp(poly, CREAM)); svg.add(ink(np.vstack([poly, poly[:1]]), w=2.4, seed=seed + 1, wob=0.2))
    else:
        svg.add(ink(pts, w=w, seed=seed, color=color, taper=0.35, press=0.5))

# ------------------------------------------------------------------ hands
def hand(svg, x, y, ang, pose="open", lit=True, s=1.0, ring=None, seed=0, flip=1, skin=SKIN):
    """Hand with padded joints, knuckle bumps, crease ticks, short dark nails. Wrist at (x,y), fingers point along ang."""
    g = []
    sk = skin                       # same base tone as the arm: the shaded hand differs only by its shade split
    sh = SKIN_D if lit else hexmix(SKIN_D, VIOLET, 0.35)
    palm = np.array([(-9, -8), (6, -14), (27, -15), (31, -2), (28, 13), (6, 14), (-9, 8)]) * [1, flip]   # narrow at the wrist
    def finger(ax, ay, angle, lengths, wdt, curl):
        pts = [(ax, ay)]; a = angle; x0, y0 = ax, ay
        for i, L in enumerate(lengths):
            a += curl[i]; x0 += math.cos(a) * L; y0 += math.sin(a) * L * flip; pts.append((x0, y0))
        C = cr(pts); n = _normals(C)
        prof = np.array([wdt * (0.92 + 0.12 * math.sin(i / len(C) * math.pi * len(lengths) * 1.0)) * (1 - 0.18 * i / len(C)) for i in range(len(C))])
        tipc = len(C)
        L_ = C + n * prof[:, None] / 2; R_ = C - n * prof[:, None] / 2
        tip = [C[-1] + (C[-1] - C[-2]) / (np.hypot(*(C[-1] - C[-2])) + 1e-9) * wdt * 0.45]
        poly = np.vstack([L_, tip, R_[::-1]])
        return poly, C, n, prof, a
    if pose == "fist":
        fingers = [((26, -12 + k * 8.4), 0.0, [11, 9], 10.5, [0.0, 2.0]) for k in range(4)]
    elif pose == "grip":
        fingers = [((26, -12 + k * 8.4), 0.15, [14, 11, 8], 10.0, [0.2, 1.3, 1.0]) for k in range(4)]
    elif pose == "point":
        fingers = [((27, -12), -0.05, [21, 16, 12], 10.0, [0, 0.05, 0.05])] + [((26, -3.5 + k * 8.4), 0.1, [11, 9], 10.0, [0.1, 2.1]) for k in range(3)]
    else:  # open / splayed
        fingers = [((27, -12 + k * 8.4), -0.32 + k * 0.2, [20, 15, 11], 9.6, [0.05, 0.08, 0.06]) for k in range(4)]
    thumb = ((6, -13), -0.95, [16, 13], 11.0, [0.3, 0.25]) if pose not in ("fist", "grip") else ((12, -14), -0.4, [14, 11], 11, [0.6, 0.9])
    els = []
    shadeHP = halfplane((10, 7 * flip), 8 * flip) if flip > 0 else halfplane((10, -7), 172)
    pd = pathd(jitter_poly(palm, seed, 0.4))
    els.append('<path d="%s" fill="%s"/>' % (pd, sk))
    for k, (anc, a0, Ls, wd, cu) in enumerate(fingers + [thumb]):
        a0 = a0 * flip if False else a0
        poly, C, n, prof, aend = finger(anc[0], anc[1] * flip, a0 * flip, [L * 1.0 for L in Ls], wd, [c * flip for c in cu])
        fd = pathd(jitter_poly(poly, seed + k * 13, 0.25, closed=True))
        els.append('<path d="%s" fill="%s"/>' % (fd, sk))
        els.append(ink(np.vstack([poly, poly[:1]]), w=2.6, seed=seed + k * 7, wob=0.25))
        # nail: short dark cap that stops at the fingertip
        tipdir = (C[-1] - C[-3]); tipdir /= (np.hypot(*tipdir) + 1e-9)
        nn = np.array([-tipdir[1], tipdir[0]])
        nb = C[-1] - tipdir * wd * 0.55
        nail = np.array([nb + nn * wd * 0.3, C[-1] - tipdir * wd * 0.05 + nn * wd * 0.22, C[-1] + tipdir * wd * 0.05, C[-1] - tipdir * wd * 0.05 - nn * wd * 0.22, nb - nn * wd * 0.3])
        if pose not in ("fist",):
            els.append(fillp(nail, sh)); els.append(ink(nail, w=1.6, seed=seed + k, color=INK, op=0.9, wob=0.1, taper=0.2))
        # joint crease ticks
        idxs = np.linspace(0, len(C) - 1, len(Ls) + 1).astype(int)[1:-1]
        for j in idxs:
            p = C[j]; q = n[j] * prof[j] * 0.32
            els.append(fine([p - q, p + q * 0.4 + tipdir * 1.5], w=1.6, seed=seed + j + k * 3))
            els.append(fine([p - q * 0.3 - tipdir * 3, p + q * 0.5 - tipdir * 3], w=1.3, seed=seed + j + k * 5 + 1))
        if ring and k == 2:
            j = idxs[0] if len(idxs) else len(C) // 3
            p = C[max(1, j - 2)]; q = n[max(1, j - 2)] * prof[j] * 0.62
            band = np.array([p - q - tipdir * 2.5, p + q - tipdir * 2.5, p + q + tipdir * 2.5, p - q + tipdir * 2.5])
            els.append(fillp(band, ring)); els.append(ink(band, w=1.4, seed=seed + 333, closed=True, color=INK))
            els.append(sparkle(p[0] + q[0] * 0.5, p[1] + q[1] * 0.5, 4.5))
    # palm shade + outline on top of finger bases
    els.append('<path d="%s" fill="%s"/>' % (pd, sk))
    loc_cid = svg.clip(pd)
    els.append('<g clip-path="url(#%s)">%s</g>' % (loc_cid, fillp(shadeHP, sh)))
    els.append(ink(palm, w=2.8, seed=seed + 77, taper=0.12))   # open at the wrist so the hand flows out of the forearm
    # knuckle bumps
    for k in range(4 if pose in ("fist", "grip") else 3):
        kx, ky = 23, (-12 + k * 8.4) * flip
        els.append(fine([(kx - 3, ky - 2.5 * flip), (kx + 1.5, ky), (kx - 3, ky + 2.5 * flip)], w=1.8, seed=seed + 200 + k))
    els.append(fine([(4, -6 * flip), (18, 2 * flip)], w=1.6, seed=seed + 300))
    tr = 'translate(%.1f %.1f) rotate(%.1f) scale(%.3f)' % (x, y, math.degrees(ang), s)
    svg.add('<g transform="%s">%s</g>' % (tr, "".join(els)))

def g(tr, elems):
    return '<g transform="%s">%s</g>' % (tr, "".join(elems))
