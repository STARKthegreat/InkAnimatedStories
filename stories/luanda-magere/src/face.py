"""Face construction kit for close-up-grade heads.

A Head maps head-space units (x right, y down, z toward camera; the face spans roughly y -1..1)
to output pixels, with a simple 2.5D turn: features with more depth slide further when the head turns.
Line widths scale with the square root-ish of head size so medium shots keep a readable line.
"""
import math
import numpy as np
from kit import *
from kit import _normals

class Head:
    def __init__(self, svg, cx, cy, S, turn=0.0, light=-1, seed=0):
        self.svg, self.cx, self.cy, self.S, self.turn, self.light, self.seed = svg, cx, cy, S, turn, light, seed
        self.k = max(0.42, min(1.35, (S / 380.0) ** 0.6))

    def p(self, x, y, z=0.0):
        t = self.turn
        return (self.cx + self.S * (x * (1 - 0.16 * abs(t)) + t * z * 0.34), self.cy + self.S * y)

    def P(self, pts, z=0.0):
        """List of (x,y) or (x,y,z) -> pixel array."""
        out = []
        for q in pts:
            out.append(self.p(q[0], q[1], q[2] if len(q) > 2 else z))
        return np.array(out)

    def lw(self, w):
        return w * self.k

    # --- drawing shortcuts in head space
    def ink(self, pts, w=4.2, z=0.0, **kw):
        kw.setdefault("seed", self.seed); kw.setdefault("taper_px", 38 * self.k)
        return ink(self.P(pts, z), w=self.lw(w), **kw)

    def fine(self, pts, w=2.2, z=0.0, **kw):
        kw.setdefault("seed", self.seed); kw.setdefault("op", 0.75); kw.setdefault("color", FINE)
        kw.setdefault("taper_px", 30 * self.k)
        return ink(self.P(pts, z), w=self.lw(w), **kw)

    def fill(self, pts, color, z=0.0, op=1.0, smooth=True, seed=None):
        P = cr(self.P(pts, z), closed=True) if smooth else self.P(pts, z)
        return fillp(P, color, op)

    def add(self, *e):
        self.svg.add(*e)


def mirror(pts):
    return [(-q[0],) + tuple(q[1:]) for q in pts]


# ---------------------------------------------------------------- eye
def eye(h, cx, cy, w, side, look=(0, 0), lid=0.25, low=0.0, tilt=0.0, ht=0.42, seed=0, z=0.62,
        iris=IRIS, lash=5.2, crease=True, bags=1, lower_lash=True, wet=True, lid_col=None, lid_shade=None,
        squint=0.0):
    """Almond eye in head space. side=-1 for the figure's right (screen left), +1 for screen right.
    lid 0 = wide open, 1 = shut. low raises the lower lid (squint/smile). tilt raises the outer corner."""
    lid_col = lid_col or SKIN; lid_shade = lid_shade or SKIN_D
    s = side
    xi, xo = cx - s * w * 0.5, cx + s * w * 0.5          # inner / outer corner (inner is toward nose)
    yi, yo = cy + 0.01, cy - tilt * w * 0.5
    H = ht * w
    up = [(xi, yi), (xi + s * w * 0.18, cy - H * 0.78), (cx + s * w * 0.06, cy - H * 0.98), (xo - s * w * 0.14, cy - H * 0.62 - tilt * w * 0.3), (xo, yo)]
    dn = [(xo, yo), (xo - s * w * 0.2, cy + H * (0.55 - low * 0.5)), (cx - s * w * 0.05, cy + H * (0.66 - low * 0.55)), (xi + s * w * 0.12, cy + H * 0.36)]
    outline_ = up + dn
    E = cr(h.P(outline_, z), closed=True)
    d = pathd(E)
    h.add('<path d="%s" fill="%s"/>' % (d, LILAC))
    cid = h.svg.clip(d)
    inner = []
    # white shading under the upper lid (cast shadow) on the eyeball
    inner.append(h.fill([(xi - s * 0.1, cy - H * 1.2), (xo + s * 0.1, cy - H * 1.2), (xo + s * 0.1, cy - H * 0.25), (xi - s * 0.1, cy - H * 0.38)], hexmix(LILAC, VIOLET, 0.28), z))
    # iris + pupil
    ir = w * 0.235
    ix, iy = cx + look[0] * w * 0.22 + s * w * 0.02, cy + look[1] * H * 0.3 + H * 0.05
    I = h.p(ix, iy, z)
    R = ir * h.S
    inner.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (I[0], I[1], R, iris))
    inner.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="0.45"/>' % (I[0] + R * 0.12, I[1] + R * 0.25, R * 0.62, GOLD_D))
    inner.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (I[0], I[1], R * 0.46, INK))
    inner.append(ink(ellipse_pts(I[0], I[1], R, R, 18), w=h.lw(1.8), seed=seed + 1, closed=True, color=INK, op=0.9, wob=0.15))
    # catchlights
    inner.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fffaf0"/>' % (I[0] - R * 0.38, I[1] - R * 0.36, R * 0.24))
    inner.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fffaf0" fill-opacity="0.8"/>' % (I[0] + R * 0.34, I[1] + R * 0.3, R * 0.1))
    # upper lid (skin) drops over the eye
    ly = cy - H * 1.0 + lid * H * 1.75
    lidpoly = [(xi - s * 0.2, cy - H * 3), (xo + s * 0.2, cy - H * 3), (xo + s * 0.2, ly - tilt * w * 0.4 + H * 0.1), (cx, ly + H * 0.12 * (1 - lid)), (xi - s * 0.2, ly + H * 0.05)]
    inner.append(h.fill(lidpoly, lid_col, z, smooth=False))
    inner.append(h.fill([(xi - s * 0.2, ly - H * 0.6), (xo + s * 0.2, ly - H * 0.6), (xo + s * 0.2, ly + H * 0.15), (xi - s * 0.2, ly + H * 0.15)], lid_shade, z, op=0.55, smooth=False))
    # lower lid rising (squint / smile)
    if low > 0.05:
        lp = [(xi - s * 0.2, cy + H * 3), (xo + s * 0.2, cy + H * 3), (xo + s * 0.2, cy + H * (0.6 - low * 1.1)), (xi - s * 0.2, cy + H * (0.6 - low * 0.9))]
        inner.append(h.fill(lp, lid_col, z, smooth=False))
    h.svg.clipped(cid, inner)
    # lash line: lid edge where it actually is (follows max of lid line and eye top)
    if lid > 0.95:
        lash_pts = [(xi, yi), (cx, cy + H * 0.25), (xo, yo + H * 0.05)]
    else:
        lash_pts = [(xi - s * w * 0.02, yi), (xi + s * w * 0.18, max(cy - H * 0.78, ly)), (cx + s * w * 0.06, max(cy - H * 0.98, ly + H * 0.12 * (1 - lid))),
                    (xo - s * w * 0.14, max(cy - H * 0.62 - tilt * w * 0.3, ly - tilt * w * 0.4)), (xo + s * w * 0.06, yo - H * 0.06)]
    h.add(h.ink(lash_pts, w=lash, z=z, seed=seed + 2, taper=0.3, press=0.5))
    # outer flick
    h.add(h.ink([(xo - s * w * 0.04, yo - H * 0.04), (xo + s * w * 0.16, yo - H * 0.3 - tilt * w * 0.2)], w=lash * 0.55, z=z, seed=seed + 3, taper=0.6))
    # lid crease
    if crease and lid < 0.9:
        cr_y = min(ly, cy - H * 0.98) - H * (0.42 + 0.2 * (1 - lid))
        h.add(h.fine([(xi + s * w * 0.1, cr_y + H * 0.55), (cx + s * w * 0.05, cr_y), (xo + s * w * 0.02, cr_y + H * 0.35 - tilt * w * 0.3)], w=2.4, z=z, seed=seed + 4, op=0.85))
    if lower_lash:
        h.add(h.fine([(xo - s * w * 0.06, yo + H * 0.12), (cx, cy + H * (0.7 - low * 0.55)), (xi + s * w * 0.15, cy + H * 0.42)], w=2.0, z=z, seed=seed + 5, op=0.7))
    for b in range(bags):
        yb = cy + H * (1.15 + 0.5 * b) - low * H * 0.3
        h.add(h.fine([(xi + s * w * (0.15 + 0.08 * b), yb - H * 0.1), (cx + s * w * 0.05, yb + H * 0.18), (xo - s * w * (0.05 + 0.1 * b), yb - H * 0.12)], w=2.0, z=z, seed=seed + 6 + b, op=0.6 - 0.15 * b))
    if wet and lid < 0.8:
        h.add(sparkle(*h.p(xi + s * w * 0.1, cy + H * 0.25, z), r=3.2 * h.k, color="#fffaf0"))
    # tear-duct notch
    h.add(h.fine([(xi + s * w * 0.06, cy - H * 0.12), (xi - s * w * 0.02, cy + H * 0.05), (xi + s * w * 0.08, cy + H * 0.22)], w=1.6, z=z, seed=seed + 9, op=0.7, color=RED_D))


def brow(h, pts, thick, seed, z=0.6, color=HAIR, hairs=True):
    """Brow as a filled tapered shape plus a few hair ticks at the head of the brow."""
    C = cr(h.P(pts, z)); n = _normals(C); L = len(C)
    t = np.linspace(0, 1, L)
    wid = h.S * thick * (0.85 - 0.75 * t ** 1.5) + 1.0
    top = C + n * wid[:, None] * 0.6; bot = C - n * wid[:, None] * 0.4
    poly = np.vstack([top, bot[::-1]])
    h.add(fillp(poly, color))
    h.add(ink(np.vstack([top, bot[::-1][:3]]), w=h.lw(2.2), seed=seed, color=INK, wob=0.3, taper=0.25))
    if hairs:
        rng = np.random.default_rng(seed)
        for i in range(0, int(L * 0.4), max(1, L // 18)):
            p0 = C[i] - n[i] * wid[i] * 0.4; d = (C[min(i + 3, L - 1)] - C[i]); d = d / (np.hypot(*d) + 1e-9)
            p1 = p0 + n[i] * wid[i] * 1.2 + d * h.S * 0.025
            h.add(ink([p0, p1], w=h.lw(1.7), seed=seed + 10 + i, color=INK, op=0.9, wob=0.1, taper=0.5))


def nose(h, x, y, wdt, seed, bridge_top=-0.25, z=0.95, tip_h=0.0, broad=1.0, nostril=1.0, flare=0.0):
    """Broad nose: shadow-side bridge stroke, rounded tip, alae, dark nostrils, tip highlight."""
    L = h.light; sh = -L   # shadow side sign
    wing = wdt * 0.5 * broad * (1 + flare * 0.15)
    # tip highlight + ala planes
    h.add(h.fill([(x - wdt * 0.12, y - 0.07 + tip_h), (x + wdt * 0.1, y - 0.08 + tip_h), (x + wdt * 0.07, y - 0.02 + tip_h), (x - wdt * 0.1, y - 0.02 + tip_h)], SKIN_L, z, op=0.95))
    h.add(h.fill([(x + sh * wing * 0.2, y - 0.02), (x + sh * wing * 1.05, y + 0.01), (x + sh * wing * 0.9, y + 0.07), (x + sh * wing * 0.3, y + 0.07)], SKIN_D, z * 0.9, op=0.55))
    h.add(h.fill([(x + sh * wdt * 0.1, bridge_top), (x + sh * wdt * 0.3, bridge_top + 0.05), (x + sh * wdt * 0.55, y - 0.08), (x + sh * wdt * 0.2, y - 0.06), (x + sh * wdt * 0.14, y - 0.3)], SKIN_D, z * 0.8, op=0.6))
    h.add(h.fill([(x - sh * wdt * 0.02, bridge_top + 0.1), (x - sh * wdt * 0.08, bridge_top + 0.1), (x - sh * wdt * 0.08, y - 0.14), (x - sh * wdt * 0.02, y - 0.14)], SKIN_L, z * 0.8, op=0.6))
    h.add(h.fine([(x + sh * wdt * 0.12, bridge_top), (x + sh * wdt * 0.17, y - 0.28), (x + sh * wdt * 0.2, y - 0.1)], w=2.6, z=z * 0.8, seed=seed, op=0.8))
    h.add(h.fine([(x - sh * wdt * 0.1, bridge_top + 0.08), (x - sh * wdt * 0.15, y - 0.25)], w=1.8, z=z * 0.8, seed=seed + 1, op=0.4))
    for s_ in (-1, 1):
        al = [(x + s_ * wdt * 0.2, y - 0.1), (x + s_ * wing, y - 0.03), (x + s_ * wing * 1.02, y + 0.04), (x + s_ * wing * 0.75, y + 0.085)]
        h.add(h.ink(al, w=3.6, z=z * 0.88, seed=seed + 3 + s_, taper=0.35))
        nx = x + s_ * wdt * 0.26
        N = h.P([(nx - s_ * wdt * 0.11, y + 0.065), (nx, y + 0.045 - 0.015 * flare), (nx + s_ * wdt * 0.12, y + 0.07), (nx, y + 0.095)], z)
        h.add(fillp(cr(N, closed=True), MOUTH, 0.9 * nostril))
    # columella / underside line
    h.add(h.ink([(x - wdt * 0.22, y + 0.085), (x, y + 0.105), (x + wdt * 0.22, y + 0.085)], w=3.0, z=z, seed=seed + 7, taper=0.4))


def lips(h, x, y, wdt, seed, open_=0.0, smile=0.0, full=1.0, z=0.8, teeth=True, sneer=0.0, pout=0.0, beard_clear=None):
    """Full lips with cel-shaded upper (darker) and lit lower lip; open mouth shows teeth and tongue."""
    hw = wdt / 2; c = smile * 0.05
    uth = 0.055 * full; lth = 0.07 * full
    op_h = open_ * 0.16
    # mouth line (corners up when smiling)
    ml = [(x - hw, y - c), (x - hw * 0.45, y + 0.006 - c * 0.2), (x, y + 0.012), (x + hw * 0.45, y + 0.006 - c * 0.2 - sneer * 0.02), (x + hw, y - c - sneer * 0.03)]
    U = [(x - hw * 1.02, y - c), (x - hw * 0.55, y - uth * 0.9 - c * 0.4), (x - hw * 0.12, y - uth * 1.05), (x, y - uth * 0.8), (x + hw * 0.12, y - uth * 1.05 - sneer * 0.02),
         (x + hw * 0.55, y - uth * 0.9 - c * 0.4 - sneer * 0.03), (x + hw * 1.02, y - c - sneer * 0.03)] + [(q[0], q[1] - op_h * 0.35) for q in ml[::-1]]
    U = [(q[0], q[1] - (op_h * 0.35 if i < 7 else 0)) for i, q in enumerate(U)]
    lo = [(q[0], q[1] + op_h * 0.65) for q in ml]
    Lw = [(x + hw * 0.98, y - c + op_h * 0.3), (x + hw * 0.5, y + lth * 1.05 + op_h * 0.7 + pout * 0.02), (x, y + lth * 1.2 + op_h * 0.7 + pout * 0.03), (x - hw * 0.5, y + lth * 1.05 + op_h * 0.7 + pout * 0.02), (x - hw * 0.98, y - c + op_h * 0.3)]
    if open_ > 0.04:
        hole = [(q[0], q[1] - op_h * 0.35) for q in ml] + [(q[0] * 0.98 + x * 0.02, q[1] + op_h * 0.65) for q in ml[::-1]]
        Hp = cr(h.P(hole, z), closed=True); dd = pathd(Hp)
        h.add('<path d="%s" fill="%s"/>' % (dd, MOUTH))
        cid = h.svg.clip(dd); inner = []
        if teeth:
            ty = y - op_h * 0.33
            inner.append(h.fill([(x - hw * 0.8, ty - 0.02), (x + hw * 0.8, ty - 0.02), (x + hw * 0.7, ty + 0.035 + op_h * 0.1), (x, ty + 0.045 + op_h * 0.12), (x - hw * 0.7, ty + 0.035 + op_h * 0.1)], CREAM, z))
            for k in range(-3, 4):
                tx = x + k * hw * 0.2
                inner.append(h.fine([(tx, ty), (tx, ty + 0.03 + op_h * 0.08)], w=1.3, z=z, seed=seed + 40 + k, op=0.5))
            inner.append(h.fill([(x - hw * 0.6, y + op_h * 0.62), (x + hw * 0.6, y + op_h * 0.62), (x + hw * 0.5, y + op_h * 0.3), (x - hw * 0.5, y + op_h * 0.3)], CREAM_D, z, op=0.9))
        inner.append(h.fill([(x - hw * 0.5, y + op_h * 0.7), (x - hw * 0.4, y + op_h * 0.25), (x + hw * 0.4, y + op_h * 0.25), (x + hw * 0.5, y + op_h * 0.7)], TONGUE, z, op=0.85))
        h.svg.clipped(cid, inner)
    h.add(h.fill(U, LIP_U, z))
    LP = Lw + lo
    h.add(h.fill(LP, LIP_L, z))
    # lower lip highlight + upper lip cupid line
    h.add(h.fill([(x - hw * 0.35, y + lth * 0.55 + op_h * 0.68), (x + hw * 0.2, y + lth * 0.45 + op_h * 0.68), (x + hw * 0.3, y + lth * 0.75 + op_h * 0.68), (x - hw * 0.25, y + lth * 0.85 + op_h * 0.68)], SKIN_L, z, op=0.55))
    if open_ > 0.04:
        h.add(h.ink([(q[0], q[1] - op_h * 0.35) for q in ml], w=3.4, z=z, seed=seed + 1, taper=0.25))
        h.add(h.ink([(q[0], q[1] + op_h * 0.65) for q in ml], w=2.6, z=z, seed=seed + 2, taper=0.3))
    else:
        h.add(h.ink(ml, w=3.8, z=z, seed=seed + 1, taper=0.25, press=0.5))
    h.add(h.fine(U[:7], w=1.8, z=z, seed=seed + 3, op=0.55))
    h.add(h.fine(Lw[1:4], w=2.0, z=z, seed=seed + 4, op=0.5))
    # corner ticks
    for s_ in (-1, 1):
        ex = x + s_ * hw
        h.add(h.fine([(ex - s_ * 0.01, y - c - 0.012), (ex + s_ * 0.03, y - c + (0.03 if smile >= 0 else -0.012))], w=2.2, z=z, seed=seed + 8 + s_))


def ear(h, side, y0, y1, depth, seed, ring=None):
    """Side ear: outer helix, inner fold, lobe; ring = (radius, colour) earring at the lobe."""
    s = side; x = depth
    pts = [(x * s, y0), (x * s + s * 0.1, y0 - 0.02), (x * s + s * 0.16, (y0 + y1) / 2 - 0.05), (x * s + s * 0.12, y1 - 0.05), (x * s + s * 0.04, y1), (x * s - s * 0.01, y1 - 0.06)]
    h.add(h.fill(pts, SKIN, z=-0.6))
    h.add(h.fill([(x * s + s * 0.02, y0 + 0.06), (x * s + s * 0.1, (y0 + y1) / 2), (x * s + s * 0.05, y1 - 0.1), (x * s + s * 0.0, (y0 + y1) / 2)], SKIN_D, z=-0.6, op=0.8))
    h.add(h.ink(pts, w=3.8, z=-0.6, seed=seed, taper=0.3))
    h.add(h.fine([(x * s + s * 0.05, y0 + 0.08), (x * s + s * 0.1, (y0 + y1) / 2), (x * s + s * 0.06, y1 - 0.12)], w=2.2, z=-0.6, seed=seed + 1))
    return h.p(x * s + s * 0.05, y1 - 0.01, -0.6)


def cel_split(h, clip_d, x0, ang=-80, color=None, op=1.0):
    """Hard-edged shadow over the shadow side of a shape, rotated slightly for a diagonal key light."""
    color = color or SKIN_D
    sgn = -h.light
    p0 = h.p(x0, 0, 0)
    a = 90 + (8 if sgn > 0 else -8)
    hp = halfplane(p0, a if sgn > 0 else a + 180)
    cid = h.svg.clip(clip_d)
    h.svg.clipped(cid, [fillp(hp, color, op)])
    return cid


def stipple(h, bbox, n, seed, r=1.4, color=FINE, op=0.5, z=0.0):
    x0, y0, x1, y1 = bbox
    P0 = h.p(x0, y0, z); P1 = h.p(x1, y1, z)
    return dots((min(P0[0], P1[0]), min(P0[1], P1[1]), max(P0[0], P1[0]), max(P0[1], P1[1])), n, seed, r=r * h.k, color=color, op=op)


def form_shadow(h, term=None, color=None, op=0.92, z=0.5):
    """Shadow shape whose edge follows the face form (brow socket, cheekbone, nose, jaw) on the side away from the light.
    term: list of (x,y) for a light coming from screen-left (shadow on +x); mirrored automatically."""
    sh = -h.light
    term = term or [(0.5, -1.4), (0.44, -0.85), (0.34, -0.55), (0.2, -0.36), (0.1, -0.22), (0.12, -0.1), (0.36, -0.06), (0.4, 0.06), (0.16, 0.12), (0.07, 0.3), (0.2, 0.43), (0.36, 0.58), (0.3, 0.8), (0.18, 0.98), (0.14, 1.3), (0.1, 1.8)]
    pts = [(sh * x, y) for x, y in term] + [(sh * 3, 1.8), (sh * 3, -1.4)]
    return fillp(cr(h.P(pts, z), closed=True), color or SKIN_D, op)


def socket(h, x, y, r, op=0.55, z=0.6):
    """Eye-socket shadow tucked under the brow ridge (a shaped crescent, not a band)."""
    pts = [(x - r * 1.2, y - r * 0.2), (x - r * 0.6, y - r * 0.85), (x + r * 0.5, y - r * 0.9), (x + r * 1.3, y - r * 0.35), (x + r * 1.0, y + r * 0.1), (x, y - r * 0.35), (x - r * 0.9, y + r * 0.15)]
    return h.fill(pts, SKIN_D, z, op=op)


def zf(pts, depth=0.55, half=0.75):
    """Give outline points a depth that falls off toward the silhouette edge, so a head turn reshapes the jaw/cheek line."""
    return [(q[0], q[1], depth * max(0.0, 1 - min(1.0, abs(q[0]) / half)) ** 0.8) for q in pts]


def pad(pts, maxdy=0.9):
    """Insert points along long straight runs so Catmull-Rom doesn't overshoot into shoulder 'horns'."""
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = int(abs(b[1] - a[1]) / maxdy)
        for k in range(1, n + 1):
            t = k / (n + 1); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        out.append(b)
    return out


def hair_ticks(h, pts, n, seed, ln=0.07, ang=-1.3, color=HAIR_L, z=0.2, w=1.8):
    """Ordered rows of short strands just inside a hairline (reference-style hair texture)."""
    C = cr(h.P(pts, z)); out = []
    rng = np.random.default_rng(seed)
    for i in range(n):
        p = C[int(i / n * (len(C) - 1))]
        for row in range(2):
            a = ang + rng.uniform(-0.25, 0.25); L = ln * h.S * rng.uniform(0.7, 1.2)
            q = p + np.array([math.cos(a), math.sin(a)]) * L * (0.2 + row * 0.9)
            out.append(ink([q, q + np.array([math.cos(a), math.sin(a)]) * L], w=h.lw(w), seed=seed + i * 3 + row, color=color, op=0.9, wob=0.1, taper=0.5))
    h.add(*out)


def arm_marks(h, side, W, seed, col_line=INK, top=1.6):
    """Hanging upper arm on a bust: deltoid bulging past the torso line, inner contour + armpit crease,
    hard cel shadow on the side away from the light, crease ticks."""
    s = side; sh = -h.light
    outer = [(s * (W - 0.25), top - 0.02), (s * (W + 0.05), top + 0.2), (s * (W + 0.14), top + 0.75), (s * (W + 0.1), top + 1.6), (s * (W + 0.04), top + 3.6)]
    inner = [(s * (W - 0.5), top + 3.6), (s * (W - 0.48), top + 1.6), (s * (W - 0.42), top + 0.8), (s * (W - 0.3), top + 0.25)]
    A = cr(h.P(outer + inner), closed=True)
    h.add(fillp(A, SKIN))
    cid = h.svg.clip(pathd(A))
    sideshade = s * sh > 0
    h.svg.clipped(cid, [h.fill([(s * (W - 0.12), top - 0.2), (s * (W + 0.4), top - 0.2), (s * (W + 0.4), top + 3.8), (s * (W - 0.18), top + 3.8), (s * (W - 0.1), top + 1.0)], SKIN_D, op=0.92 if sideshade else 0.55),
                        h.fill([(s * (W - 0.2), top + 0.12), (s * (W - 0.02), top + 0.1), (s * (W - 0.06), top + 0.4), (s * (W - 0.24), top + 0.42)], SKIN_L, op=0.0 if sideshade else 0.5)])
    h.add(h.ink(outer, w=4.2, seed=seed, taper=0.1))
    h.add(h.ink(inner[::-1] + [(s * (W - 0.18), top + 0.08)], w=3.6, seed=seed + 1, taper=0.15))
    h.add(h.fine([(s * (W - 0.4), top + 0.75), (s * (W - 0.62), top + 0.95)], w=2.4, seed=seed + 2))
    h.add(h.fine([(s * (W - 0.12), top + 1.15), (s * (W - 0.1), top + 1.55)], w=2.0, seed=seed + 3, op=0.55))


def clavicles(h, y, w, seed, op=0.75):
    for s in (-1, 1):
        h.add(h.fine([(s * 0.12, y + 0.06), (s * w * 0.45, y - 0.02), (s * w * 0.9, y + 0.04)], w=2.6, seed=seed + s, op=op))
        h.add(h.fill([(s * 0.14, y + 0.09), (s * w * 0.45, y + 0.03), (s * w * 0.8, y + 0.08), (s * w * 0.45, y + 0.1)], SKIN_D, op=0.35))
    h.add(h.fill([(-0.08, y + 0.02), (0.08, y + 0.02), (0.0, y + 0.14)], SKIN_D, op=0.6))   # sternal notch
