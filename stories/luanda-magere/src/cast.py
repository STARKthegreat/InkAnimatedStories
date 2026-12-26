"""Original cast for 'He Couldn't Be Killed Until He Got Married' (Luanda Magere, a Luo legend).

LUANDA   lead. Huge V-torso, square stone jaw, short boxed beard, scar through his right brow,
         crimson hide band with cowries + tall ostrich-feather crown, cream fleece mantle on one shoulder.
BRIDE    Nandi bride. Tall, long neck stacked with beaded collars, close-cropped hair under a gold bead band,
         stretched lobes with crimson/cobalt hoops, high cheekbones, sharp almond eyes. Loyal to her people.
ELDER    Luo elder. Short, heavy, stooped. Cowhide cap, white goatee, sagging cheeks, deep folds, fly-whisk.
WARRIOR  Nandi warrior. Lean, wiry, narrow face. Gold lion-mane ring headdress, long-bladed spear,
         narrow painted buffalo-hide shield.
Designs are respectful caricature in the channel ink style, not ethnographic records.
"""
import math
import numpy as np
from kit import *
from kit import _normals
from face import *

EXPR = {
    #            lid  low   look         brow_up knit  open  smile sneer flare tilt
    "neutral":  dict(lid=0.28, low=0.0, look=(0, 0), brow=0.0, knit=0.0, open=0.0, smile=0.0, sneer=0, flare=0, tilt=0.0),
    "blink":    dict(lid=1.0, low=0.1, look=(0, 0), brow=0.0, knit=0.0, open=0.0, smile=0.0, sneer=0, flare=0, tilt=0.0),
    "fierce":   dict(lid=0.38, low=0.25, look=(0, 0), brow=-0.04, knit=0.06, open=0.0, smile=-0.3, sneer=0.3, flare=0.6, tilt=0.1),
    "roar":     dict(lid=0.15, low=0.2, look=(0, 0), brow=-0.05, knit=0.07, open=1.0, smile=-0.2, sneer=0.2, flare=1.0, tilt=0.15),
    "smug":     dict(lid=0.5, low=0.25, look=(0.3, 0), brow=0.02, knit=-0.02, open=0.0, smile=0.6, sneer=0.4, flare=0.2, tilt=0.0),
    "warm":     dict(lid=0.38, low=0.35, look=(0, 0), brow=0.03, knit=-0.03, open=0.15, smile=0.8, sneer=0, flare=0.1, tilt=0.0),
    "shock":    dict(lid=-0.05, low=0.0, look=(0, 0), brow=0.08, knit=-0.04, open=0.75, smile=-0.2, sneer=0, flare=0.4, tilt=-0.05),
    "pain":     dict(lid=0.6, low=0.45, look=(0, 0.2), brow=0.03, knit=0.09, open=0.35, smile=-0.6, sneer=0.1, flare=0.5, tilt=-0.2),
    "weak":     dict(lid=0.62, low=0.1, look=(-0.2, 0.3), brow=0.04, knit=0.05, open=0.12, smile=-0.35, sneer=0, flare=0, tilt=-0.15),
    "whisper":  dict(lid=0.55, low=0.15, look=(0.5, 0.1), brow=0.02, knit=0.04, open=0.22, smile=-0.1, sneer=0, flare=0, tilt=-0.1),
    "sly":      dict(lid=0.45, low=0.3, look=(-0.5, 0), brow=-0.01, knit=0.02, open=0.0, smile=0.35, sneer=0.15, flare=0, tilt=0.12),
    "fear":     dict(lid=0.05, low=0.0, look=(0.4, 0), brow=0.06, knit=0.07, open=0.3, smile=-0.5, sneer=0, flare=0.3, tilt=-0.1),
    "resolve":  dict(lid=0.4, low=0.2, look=(0, 0), brow=-0.02, knit=0.05, open=0.0, smile=-0.15, sneer=0, flare=0.2, tilt=0.05),
    "sad":      dict(lid=0.5, low=0.1, look=(0, 0.25), brow=0.03, knit=0.06, open=0.0, smile=-0.45, sneer=0, flare=0, tilt=-0.25),
    "warn":     dict(lid=0.3, low=0.1, look=(0.2, 0), brow=0.04, knit=0.08, open=0.45, smile=-0.4, sneer=0, flare=0.4, tilt=-0.1),
}

def torso_shadow(h, color=None, op=0.92, x=0.55):
    """Body shadow whose edge follows the shoulder, ribcage and waist instead of a straight split."""
    sh = -h.light
    pts = [(sh * (x - 0.1), 0.9), (sh * (x + 0.15), 1.55), (sh * (x + 0.05), 1.85), (sh * (x - 0.05), 2.15), (sh * (x + 0.2), 2.5), (sh * (x + 0.15), 3.2), (sh * 5, 3.2), (sh * 5, 0.9)]
    return fillp(cr(h.P(pts), closed=True), color or SKIN_D, op)


def ex(name, **over):
    e = dict(EXPR[name]); e.update(over); return e


def barbed_edge(P, seed, amp=5.0, every=2):
    """Organic tufted edge: clumps of 2-4 strands of varied length, not a regular saw."""
    C = cr(P, closed=True, step=4); n = _normals(C); rng = np.random.default_rng(seed)
    cen = C.mean(0); out = []; i = 0
    while i < len(C):
        clump = int(rng.integers(2, 5)); big = rng.uniform(0.4, 1.5)
        for j in range(clump):
            if i >= len(C): break
            p, nn = C[i], n[i]
            if np.dot(p - cen, nn) < 0: nn = -nn
            out.append(p + nn * amp * big * (0.9 if j % 2 == 0 else 0.1) * rng.uniform(0.6, 1.1))
            i += 1
    return np.array(out)


def feather(svg, base, tip, w, seed, col=CREAM, k=1.0, dark=False):
    """Ostrich plume: soft barbed silhouette, central quill, barb ticks."""
    base = np.array(base, float); tip = np.array(tip, float)
    d = tip - base; L = np.hypot(*d); u = d / L; nrm = np.array([-u[1], u[0]])
    mid = base + d * 0.55 + nrm * L * 0.08
    spine = cr([base, mid, tip])
    n = _normals(spine); t = np.linspace(0, 1, len(spine))
    wid = w * (np.sin(np.pi * np.clip(t * 1.05, 0, 1)) ** 0.6) * (0.35 + 0.65 * t)
    poly = np.vstack([spine + n * wid[:, None], (spine - n * wid[:, None])[::-1]])
    poly = barbed_edge(poly, seed, amp=4.5 * k, every=2)
    fillc = HAIR if dark else col
    svg.add(fillp(poly, fillc))
    svg.add(ink(np.vstack([poly, poly[:1]]), w=2.4 * k, seed=seed, wob=0.4, closed=False, taper=0.05))
    svg.add(ink(spine, w=2.0 * k, seed=seed + 1, color=CREAM_D if dark else FINE, op=0.8))
    for i in range(4, len(spine) - 2, 3):
        for sgn in (-1, 1):
            p0 = spine[i]; p1 = p0 + n[i] * sgn * wid[i] * 0.8 + u * 4 * k
            svg.add(ink([p0, p1], w=1.4 * k, seed=seed + i * 2 + sgn, color=CREAM_D if dark else FINE, op=0.55, wob=0.1, taper=0.5))


def cowrie(svg, cx, cy, r, ang, seed, k=1.0):
    P = ellipse_pts(cx, cy, r, r * 0.66, 14, rot=ang)
    svg.add(fillp(P, CREAM)); svg.add(ink(P, w=1.8 * k, seed=seed, closed=True))
    a = math.cos(ang), math.sin(ang)
    svg.add(ink([(cx - a[0] * r * 0.6, cy - a[1] * r * 0.6), (cx + a[0] * r * 0.6, cy + a[1] * r * 0.6)], w=1.6 * k, seed=seed + 1, color=INK, taper=0.4))
    for j in (-0.3, 0, 0.3):
        bx, by = cx + a[0] * r * j, cy + a[1] * r * j
        svg.add(ink([(bx - a[1] * r * 0.1, by + a[0] * r * 0.1), (bx - a[1] * r * 0.28, by + a[0] * r * 0.28)], w=1.0 * k, seed=seed + 5, color=FINE, op=0.7))


def fleece(svg, poly, seed, k=1.0, col=CREAM, shade_poly=None):
    """Curly fleece/fur mantle: barbed silhouette, flat fill, ordered curl ticks (like the reference shearling collar)."""
    P = barbed_edge(poly, seed, amp=6 * k, every=2)
    d = pathd(P); svg.add('<path d="%s" fill="%s"/>' % (d, col)); cid = svg.clip(d)
    inner = []
    if shade_poly is not None:
        inner.append(fillp(shade_poly, hexmix(col, VIOLET, 0.35)))
    x0, y0 = P.min(0); x1, y1 = P.max(0)
    rng = np.random.default_rng(seed)
    step = 15 * k; y = y0
    row = 0
    while y < y1:
        x = x0 + (row % 2) * step * 0.5
        while x < x1:
            px, py = x + rng.normal(0, 2 * k), y + rng.normal(0, 2 * k)
            a = rng.uniform(0, 2 * math.pi); r = 4.2 * k
            arc = [(px + r * math.cos(a + q), py + r * math.sin(a + q)) for q in np.linspace(0, 2.2, 4)]
            inner.append(ink(arc, w=1.5 * k, seed=int(rng.integers(1e9)), color=FINE, op=0.6, wob=0.1, taper=0.5))
            x += step
        y += step * 0.8; row += 1
    svg.clipped(cid, inner)
    svg.add(ink(np.vstack([P, P[:1]]), w=2.6 * k, seed=seed + 3, wob=0.3, taper=0.02))


# ====================================================================== LUANDA
def luanda_head(svg, cx, cy, S, e=None, turn=0.0, light=-1, seed=100, crown=True, stone=0.0, scar=True):
    """Head + neck root. Returns dict of useful pixel anchors."""
    e = e or EXPR["neutral"]
    h = Head(svg, cx, cy, S, turn, light, seed)
    k = h.k
    jaw_drop = e["open"] * 0.07
    face = [(-0.56, -0.92), (-0.66, -0.5), (-0.72, -0.08), (-0.7, 0.22), (-0.64, 0.5), (-0.55, 0.73 + jaw_drop * 0.5),
            (-0.3, 0.94 + jaw_drop), (0, 1.0 + jaw_drop), (0.3, 0.94 + jaw_drop), (0.55, 0.73 + jaw_drop * 0.5), (0.64, 0.5), (0.7, 0.22), (0.72, -0.08), (0.66, -0.5), (0.56, -0.92), (0, -1.08)]
    # neck (behind face)
    neck = [(-0.48, 0.55), (-0.5, 1.15), (-0.62, 1.45), (0.62, 1.45), (0.5, 1.15), (0.48, 0.55)]
    NP = cr(h.P(neck, -0.3), closed=True); nd = pathd(NP)
    h.add('<path d="%s" fill="%s"/>' % (nd, SKIN))
    ncid = h.svg.clip(nd)
    h.svg.clipped(ncid, [h.fill([(-1, 0.5), (1, 0.5), (1, 0.85), (0.5, 1.02), (0.2, 1.16), (0, 1.2), (-0.2, 1.16), (-0.5, 1.02), (-1, 0.85)], SKIN_D, -0.3, op=0.95),
                         form_shadow(h, [(0.3, 0.4), (0.28, 1.1), (0.36, 1.35), (0.3, 1.8)])])
    h.add(h.ink([(-0.48, 0.6), (-0.5, 1.15), (-0.66, 1.47)], w=4.0, z=-0.3, seed=seed + 1, taper=0.25))
    h.add(h.ink([(0.48, 0.6), (0.5, 1.15), (0.66, 1.47)], w=4.0, z=-0.3, seed=seed + 2, taper=0.25))
    # sternocleidomastoid strain lines + adam's apple
    h.add(h.fine([(-0.36, 0.95), (-0.18, 1.25), (-0.1, 1.42)], w=2.4, z=-0.2, seed=seed + 3))
    h.add(h.fine([(0.36, 0.95), (0.18, 1.25), (0.1, 1.42)], w=2.4, z=-0.2, seed=seed + 4))
    h.add(h.fine([(-0.05, 1.05), (0.0, 1.1), (0.05, 1.05)], w=2.0, z=-0.2, seed=seed + 5))
    # ears
    ear(h, -1, -0.2, 0.25, 0.68, seed + 6); ear(h, 1, -0.2, 0.25, 0.68, seed + 7)
    # face fill + cel shade + highlights
    FP = cr(h.P(zf(face)), closed=True); fd = pathd(jitter_poly(face and FP, seed, 0.3))
    h.add('<path d="%s" fill="%s"/>' % (fd, SKIN))
    fcid = h.svg.clip(fd)
    sh = -light
    inner = [
        form_shadow(h),
        # brow-ridge shadow band + eye sockets
        socket(h, 0.29, -0.13, 0.2), socket(h, -0.29, -0.13, 0.2),
        # under-nose + under-lip + jaw underside
        h.fill([(-0.14, 0.42), (0.14, 0.42), (0.1, 0.47), (-0.1, 0.47)], SKIN_D, 0.85, op=0.6),
        h.fill([(-0.16, 0.68), (0.16, 0.68), (0.1, 0.75), (-0.1, 0.75)], SKIN_D, 0.75, op=0.6),
        # highlights: forehead, lit cheekbone, chin
        h.fill([(-sh * 0.3, -0.66), (-sh * 0.08, -0.7), (-sh * 0.1, -0.62), (-sh * 0.28, -0.6)], SKIN_L, 0.4, op=0.45),
        h.fill([(-sh * 0.6, 0.0), (-sh * 0.46, -0.02), (-sh * 0.42, 0.04), (-sh * 0.56, 0.08)], SKIN_L, 0.5, op=0.45),
        h.fill([(-0.12, 0.84), (0.08, 0.83), (0.06, 0.9), (-0.1, 0.9)], SKIN_L, 0.7, op=0.5),
    ]
    if stone > 0:
        rng = np.random.default_rng(seed + 300)
        for i in range(int(14 * stone)):
            x0_, y0_ = rng.uniform(-0.6, 0.6), rng.uniform(-0.8, 0.9)
            inner.append(h.fine([(x0_, y0_), (x0_ + rng.uniform(-0.08, 0.08), y0_ + rng.uniform(0.03, 0.09)), (x0_ + rng.uniform(-0.1, 0.1), y0_ + rng.uniform(0.08, 0.16))], w=1.6, z=0.3, seed=seed + 310 + i, op=0.55 * stone))
        inner += stipple(h, (-0.65, -0.9, 0.65, 0.95), int(140 * stone), seed + 320, r=1.5, op=0.35 * stone)
    h.svg.clipped(fcid, inner)
    h.add(outline(FP, w=h.lw(4.6), seed=seed + 8, pieces=3))
    # cheekbone + structure lines
    for s_ in (-1, 1):
        h.add(h.fine([(s_ * 0.6, 0.0), (s_ * 0.48, 0.12), (s_ * 0.42, 0.2)], w=2.4, z=0.5, seed=seed + 10 + s_))
        h.add(h.fine([(s_ * 0.58, 0.45), (s_ * 0.52, 0.6)], w=2.0, z=0.3, seed=seed + 12 + s_, op=0.6))   # masseter
    # forehead furrows (worry/anger) + scar
    knit = e["knit"]
    for j, yy in enumerate((-0.52, -0.6)):
        h.add(h.fine([(-0.32, yy + 0.02), (0, yy - 0.015 - knit * 0.3), (0.32, yy + 0.02)], w=2.0, z=0.5, seed=seed + 15 + j, op=0.45 + knit * 3))
    if knit > 0.03:
        for s_ in (-1, 1):
            h.add(h.fine([(s_ * 0.05, -0.3), (s_ * 0.07, -0.4)], w=2.2, z=0.6, seed=seed + 18 + s_))
    # eyes
    look = e["look"]
    for s_ in (-1, 1):
        eye(h, s_ * 0.29, -0.12, 0.27, s_, look=look, lid=e["lid"], low=e["low"], tilt=e["tilt"], ht=0.4, seed=seed + 30 + s_ * 7, bags=2, lash=5.4)
    # brows: heavy, low, knit
    by = -0.27 - e["brow"]
    for s_ in (-1, 1):
        bp = [(s_ * 0.08, by + knit * 0.9 + 0.02), (s_ * 0.24, by - 0.04 + knit * 0.4), (s_ * 0.42, by - 0.05), (s_ * 0.55, by + 0.02)]
        brow(h, bp, 0.075, seed + 40 + s_, z=0.6)
    if scar:
        h.add(h.ink([(-0.36, -0.42), (-0.31, -0.3), (-0.27, -0.2)], w=3.4, z=0.6, seed=seed + 45, color=RED_D, op=0.9))
        h.add(h.fill([(-0.33, -0.36), (-0.3, -0.36), (-0.28, -0.29), (-0.31, -0.29)], SKIN_L, 0.6))
    # nose
    nose(h, 0.0, 0.33, 0.44, seed + 50, bridge_top=-0.16, broad=1.15, flare=e["flare"])
    # beard + moustache (outer silhouette crisp, inner edge clears the mouth)
    oj = jaw_drop
    beard = [(-0.67, 0.18), (-0.64, 0.5), (-0.55, 0.76 + oj * 0.5), (-0.3, 1.0 + oj), (0, 1.07 + oj), (0.3, 1.0 + oj), (0.55, 0.76 + oj * 0.5), (0.64, 0.5), (0.67, 0.18),
             (0.58, 0.2), (0.47, 0.5), (0.3, 0.68 + oj * 0.6), (0.15, 0.74 + oj * 0.9), (0, 0.76 + oj), (-0.15, 0.74 + oj * 0.9), (-0.3, 0.68 + oj * 0.6), (-0.47, 0.5), (-0.58, 0.2)]
    BP = barbed_edge(h.P(beard, 0.2), seed + 60, amp=3.2 * k)
    bd = pathd(BP); h.add('<path d="%s" fill="%s"/>' % (bd, HAIR)); bcid = h.svg.clip(bd)
    tk = []
    rng = np.random.default_rng(seed + 61)
    for i in range(int(90 * k)):
        p = h.p(rng.uniform(-0.65, 0.65), rng.uniform(0.2, 1.05 + oj), 0.2)
        tk.append(ink([p, (p[0] + rng.normal(0, 2) * k, p[1] + 7 * k)], w=1.5 * k, seed=seed + 62 + i, color=HAIR_L, op=0.85, wob=0.1, taper=0.5))
    tk.append(fillp(halfplane(h.p(sh * 0.25, 0, 0.2), 96 if sh < 0 else 276), HAIR_L, 0.35))
    h.svg.clipped(bcid, tk)
    h.add(ink(np.vstack([BP, BP[:1]]), w=h.lw(2.6), seed=seed + 63, wob=0.2, taper=0.02))
    # chin skin patch under the lip (soul patch gap) keeps the mouth readable
    sm = e["smile"]
    must = [(-0.3, 0.5 - sm * 0.02), (-0.15, 0.43), (0, 0.445), (0.15, 0.43), (0.3, 0.5 - sm * 0.02 - e["sneer"] * 0.02), (0.18, 0.47), (0, 0.475), (-0.18, 0.47)]
    MP = barbed_edge(h.P(must, 0.8), seed + 64, amp=2.2 * k)
    h.add(fillp(MP, HAIR), ink(np.vstack([MP, MP[:1]]), w=h.lw(2.0), seed=seed + 65, taper=0.02))
    # lips
    lips(h, 0.0, 0.56, 0.44 * (1 + 0.1 * sm), seed + 70, open_=e["open"], smile=sm, full=1.15, sneer=e["sneer"])
    # nasolabial folds (visible above the beard line)
    for s_ in (-1, 1):
        h.add(h.fine([(s_ * 0.25, 0.25), (s_ * 0.32, 0.36), (s_ * 0.36, 0.44 + sm * 0.02)], w=2.6, z=0.7, seed=seed + 80 + s_, op=0.8))
    # hair cap + crown
    cap = [(-0.6, -0.72), (-0.62, -0.95), (-0.45, -1.18), (0, -1.26), (0.45, -1.18), (0.62, -0.95), (0.6, -0.72), (0, -0.8)]
    CP = h.P(cap, 0.1)
    h.add(fillp(barbed_edge(CP, seed + 90, amp=2 * k), HAIR))
    h.add(*stipple(h, (-0.6, -1.25, 0.6, -0.8), int(120 * k), seed + 93, r=1.5, color=HAIR_L, op=0.9))
    hair_ticks(h, [(-0.6, -0.86), (-0.3, -0.95), (0, -0.97), (0.3, -0.95), (0.6, -0.86)], 22, seed + 97, ang=-1.57, ln=0.06)
    if crown:
        for i, (a, L, dark) in enumerate([(-0.9, 1.25, False), (-0.45, 1.5, True), (0.0, 1.7, False), (0.45, 1.5, True), (0.9, 1.25, False), (-0.22, 1.55, False), (0.22, 1.55, False)]):
            b = h.p(math.sin(a) * 0.35, -1.12, 0.0); t = h.p(math.sin(a) * (0.35 + L * 0.42), -1.12 - L * math.cos(a * 0.6), -0.2)
            feather(svg, b, t, 0.17 * S, seed + 95 + i, k=k, dark=dark)
    # crimson hide band with cowries
    band_top = [(-0.66, -0.78), (-0.3, -0.86), (0, -0.88), (0.3, -0.86), (0.66, -0.78)]
    band_bot = [(0.64, -0.62), (0.3, -0.69), (0, -0.71), (-0.3, -0.69), (-0.64, -0.62)]
    BDP = cr(h.P(band_top + band_bot, 0.3), closed=True); bdd = pathd(BDP)
    h.add('<path d="%s" fill="%s"/>' % (bdd, RED)); bcid2 = h.svg.clip(bdd)
    h.svg.clipped(bcid2, [fillp(halfplane(h.p(sh * 0.3, 0, 0.3), 96 if sh > 0 else 276), RED_D, 0.85)] +
                  dash_rows((h.p(-0.7, -0.9)[0], h.p(0, -0.9)[1], h.p(0.7, -0.6)[0], h.p(0, -0.6)[1]), seed + 91, gap=12 * k, dash=4 * k, slant=80, w=1.4 * k, color=RED_D, op=0.7))
    h.add(ink(np.vstack([BDP, BDP[:1]]), w=h.lw(3.2), seed=seed + 92, taper=0.02))
    for j in range(-4, 5):
        x = j * 0.13; y = -0.76 - 0.07 * (1 - (x / 0.66) ** 2)
        if abs(x) > 0.6: continue
        p = h.p(x, y + 0.02, 0.3)
        cowrie(svg, p[0], p[1], 0.045 * S * (1 - 0.3 * abs(x)), math.pi / 2 + x * 0.6, seed + 200 + j, k=k)
    return {"chin": h.p(0, 1.0, 0), "neck": h.p(0, 1.45, -0.3), "mouth": h.p(0, 0.56, 0.8), "eyeL": h.p(-0.29, -0.12, 0.6), "eyeR": h.p(0.29, -0.12, 0.6), "h": h}


def luanda_bust(svg, cx, cy, S, e=None, turn=0.0, light=-1, seed=100, stone=0.0, breath=0.0, crown=True):
    """Head-and-shoulders: huge trapezius, cream fleece mantle on his left shoulder, crimson sash, ivory armlet hint."""
    h = Head(svg, cx, cy, S, turn * 0.25, light, seed + 500)
    k = h.k; sh = -light
    by = breath * 0.03
    torso = pad([(-1.9, 7.0), (-1.85, 1.95), (-1.6, 1.62 - by), (-0.9, 1.35 - by), (-0.4, 1.3), (0.4, 1.3), (0.9, 1.35 - by), (1.6, 1.62 - by), (1.85, 1.95), (1.9, 7.0)])
    TP = cr(h.P(torso), closed=True); td = pathd(TP)
    h.add('<path d="%s" fill="%s"/>' % (td, SKIN)); tcid = h.svg.clip(td)
    inner = [torso_shadow(h, SKIN_D, 0.92, 0.5),
             h.fill([(-1.5, 1.68), (-1.2, 1.56), (-1.1, 1.62), (-1.4, 1.76)], SKIN_L, op=0.85 if light < 0 else 0.0),
             h.fill([(-1.15, 2.06), (-0.6, 2.24), (-0.1, 2.16), (-0.12, 2.26), (-0.6, 2.36), (-1.1, 2.2)], SKIN_D, op=0.7),
             h.fill([(1.15, 2.06), (0.6, 2.24), (0.1, 2.16), (0.12, 2.26), (0.6, 2.36), (1.1, 2.2)], SKIN_D, op=0.7)]
    if stone > 0:
        inner += stipple(h, (-1.9, 1.3, 1.9, 7.0), int(260 * stone), seed + 7, r=1.6, op=0.4 * stone)
        rng = np.random.default_rng(seed + 9)
        for i in range(int(10 * stone)):
            x0_, y0_ = rng.uniform(-1.6, 1.6), rng.uniform(1.5, 2.4)
            inner += crack(*h.p(x0_, y0_), seed + 40 + i, length=0.18 * S, ang=rng.uniform(40, 140), depth=1, w=1.8 * k, color=FINE, op=0.6 * stone)
    h.svg.clipped(tcid, inner)
    h.add(h.ink(torso, w=4.4, seed=seed + 1, taper=0.02))
    arm_marks(h, -1, 1.9, seed + 600); arm_marks(h, 1, 1.9, seed + 610)
    # pecs + collarbones + trapezius slope
    for s_ in (-1, 1):
        h.add(h.fine([(s_ * 0.15, 1.55), (s_ * 0.6, 1.5), (s_ * 1.05, 1.58)], w=2.4, seed=seed + 3 + s_))
        h.add(h.ink([(s_ * 0.1, 2.15), (s_ * 0.6, 2.25), (s_ * 1.15, 2.05)], w=3.6, seed=seed + 5 + s_, taper=0.3))
        h.add(h.fine([(s_ * 1.4, 1.7), (s_ * 1.55, 2.0), (s_ * 1.6, 2.3)], w=2.2, seed=seed + 7 + s_, op=0.6))   # deltoid
    h.add(h.fine([(0, 1.75), (0, 2.25)], w=2.0, seed=seed + 9, op=0.5))
    # ivory/cowrie necklace
    for j in range(15):
        a = (j - 7) / 7.0
        p = h.p(a * 0.62, 1.42 + 0.22 * (1 - a * a))
        cowrie(svg, p[0], p[1], 0.055 * S, math.pi / 2 + a * 0.9, seed + 60 + j, k=k)
    # crimson sash across chest (his right shoulder to left hip), clipped to the torso
    sash = [(-1.5, 1.55), (-1.05, 1.42), (2.6, 4.4), (2.0, 4.6)]
    SP = cr(h.P(sash), closed=True)
    x0, y0 = SP.min(0); x1, y1 = SP.max(0)
    sd = pathd(SP); scid = h.svg.clip(sd)
    h.svg.clipped(tcid, [fillp(SP, RED), '<g clip-path="url(#%s)">%s</g>' % (scid, torso_shadow(h, RED_D, 0.9, 0.5) + "".join(
        dash_rows((x0, y0, x1, y1), seed + 70, gap=14 * k, dash=5 * k, slant=30, w=1.6 * k, color=RED_D, op=0.7))),
        ink(np.vstack([SP, SP[:1]]), w=h.lw(3.4), seed=seed + 71, taper=0.02)])
    # fleece mantle on his left shoulder (screen right)
    fl = pad([(0.75, 1.35), (1.3, 1.4), (1.8, 1.62), (2.0, 2.0), (1.95, 7.0), (1.4, 7.0), (1.15, 2.1), (0.85, 1.7)])
    FP = h.P(fl)
    fleece(svg, FP, seed + 80, k=k, shade_poly=halfplane(h.p(sh * 0.5 + 0.9, 0), 98 if sh > 0 else 278))
    hd = luanda_head(svg, *h.p(0.0, 0.0), S, e, turn, light, seed, stone=stone, crown=crown)
    return hd


# ====================================================================== BRIDE (Nandi)
def bride_head(svg, cx, cy, S, e=None, turn=0.0, light=-1, seed=300, collars=True):
    e = e or EXPR["neutral"]
    h = Head(svg, cx, cy, S, turn, light, seed); k = h.k; sh = -light
    jd = e["open"] * 0.05
    face = [(-0.5, -0.95), (-0.6, -0.55), (-0.62, -0.12), (-0.56, 0.25), (-0.44, 0.58), (-0.24, 0.86 + jd), (0, 0.95 + jd), (0.24, 0.86 + jd), (0.44, 0.58), (0.56, 0.25), (0.62, -0.12), (0.6, -0.55), (0.5, -0.95), (0, -1.12)]
    # long neck
    neck = [(-0.3, 0.5), (-0.3, 1.6), (0.3, 1.6), (0.3, 0.5)]
    NP = cr(h.P(neck, -0.3), closed=True); nd = pathd(NP); h.add('<path d="%s" fill="%s"/>' % (nd, SKIN)); ncid = h.svg.clip(nd)
    h.svg.clipped(ncid, [h.fill([(-1, 0.5), (1, 0.5), (1, 0.8), (0.3, 0.98), (0, 1.06), (-0.3, 0.98), (-1, 0.8)], SKIN_D, -0.3, op=0.95),
                         form_shadow(h, [(0.1, 0.4), (0.08, 1.2), (0.14, 1.8)])])
    h.add(h.ink([(-0.3, 0.6), (-0.29, 1.2), (-0.31, 1.6)], w=3.6, z=-0.3, seed=seed + 1, taper=0.2), h.ink([(0.3, 0.6), (0.29, 1.2), (0.31, 1.6)], w=3.6, z=-0.3, seed=seed + 2, taper=0.2))
    h.add(h.fine([(-0.18, 0.95), (-0.08, 1.3)], w=2.0, z=-0.2, seed=seed + 3), h.fine([(0.18, 0.95), (0.08, 1.3)], w=2.0, z=-0.2, seed=seed + 4))
    # ears with stretched lobes + hoops
    for s_ in (-1, 1):
        lobe = ear(h, s_, -0.15, 0.3, 0.6, seed + 5 + s_)
        hx, hy = h.p(s_ * 0.66, 0.42, -0.6)
        R = 0.12 * S
        svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%.1f"/>' % (hx, hy, R, INK, 9.5 * k))
        svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-dasharray="%.1f %.1f"/>' % (hx, hy, R, RED, 6 * k, 6 * k, 3 * k))
        svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-dasharray="%.1f %.1f" stroke-dashoffset="%.1f"/>' % (hx, hy, R, COBALT, 6 * k, 3 * k, 6 * k, 1))
        svg.add(sparkle(hx - s_ * R * 0.5, hy - R * 0.75, 4 * k))
    FP = cr(h.P(zf(face)), closed=True); fd = pathd(FP)
    h.add('<path d="%s" fill="%s"/>' % (fd, SKIN)); fcid = h.svg.clip(fd)
    h.svg.clipped(fcid, [
        form_shadow(h),
        socket(h, 0.27, -0.11, 0.19, op=0.45), socket(h, -0.27, -0.11, 0.19, op=0.45),
        h.fill([(-sh * 0.52, 0.02), (-sh * 0.36, -0.02), (-sh * 0.33, 0.05), (-sh * 0.48, 0.1)], SKIN_L, 0.5, op=0.45),
        h.fill([(-sh * 0.28, -0.7), (-sh * 0.06, -0.74), (-sh * 0.08, -0.66), (-sh * 0.26, -0.64)], SKIN_L, 0.4, op=0.45),
        h.fill([(-0.1, 0.62), (0.1, 0.62), (0.08, 0.68), (-0.08, 0.68)], SKIN_D, 0.75, op=0.5),
        h.fill([(-0.09, 0.78), (0.07, 0.77), (0.05, 0.84), (-0.08, 0.84)], SKIN_L, 0.7, op=0.5),
    ])
    h.add(outline(FP, w=h.lw(4.0), seed=seed + 8, pieces=3))
    for s_ in (-1, 1):   # high cheekbone line
        h.add(h.fine([(s_ * 0.55, -0.02), (s_ * 0.42, 0.14), (s_ * 0.36, 0.26)], w=2.4, z=0.5, seed=seed + 10 + s_))
    look = e["look"]
    for s_ in (-1, 1):
        eye(h, s_ * 0.27, -0.1, 0.27, s_, look=look, lid=e["lid"], low=e["low"], tilt=e["tilt"] + 0.12, ht=0.38, seed=seed + 30 + s_ * 7, bags=1, lash=6.2)
        # extra lashes
        for j in range(3):
            bx = s_ * (0.32 + j * 0.05)
            h.add(h.ink([(bx, -0.165 - j * 0.01 + e["lid"] * 0.05), (bx + s_ * 0.04, -0.215 - j * 0.012 + e["lid"] * 0.05)], w=2.2, z=0.62, seed=seed + 33 + j + s_, taper=0.6))
    by = -0.28 - e["brow"]
    for s_ in (-1, 1):
        brow(h, [(s_ * 0.1, by + e["knit"] * 0.8 + 0.02), (s_ * 0.27, by - 0.06 + e["knit"] * 0.3), (s_ * 0.48, by - 0.03)], 0.04, seed + 40 + s_, z=0.6)
    nose(h, 0.0, 0.3, 0.32, seed + 50, bridge_top=-0.15, broad=1.0, flare=e["flare"])
    lips(h, 0.0, 0.5, 0.36 * (1 + 0.08 * e["smile"]), seed + 70, open_=e["open"], smile=e["smile"], full=1.25, sneer=e["sneer"])
    for s_ in (-1, 1):
        h.add(h.fine([(s_ * 0.2, 0.25), (s_ * 0.26, 0.36)], w=2.0, z=0.7, seed=seed + 80 + s_, op=0.55))
    # close-cropped hair: dome with stipple texture + gold bead band
    cap = [(-0.6, -0.4), (-0.64, -0.8), (-0.48, -1.12), (0, -1.28), (0.48, -1.12), (0.64, -0.8), (0.6, -0.4), (0.52, -0.62), (0.3, -0.78), (0, -0.82), (-0.3, -0.78), (-0.52, -0.62)]
    CP = cr(h.P(cap, 0.1), closed=True); cd = pathd(barbed_edge(CP, seed + 90, amp=1.4 * k, every=1))
    h.add('<path d="%s" fill="%s"/>' % (cd, HAIR)); ccid = h.svg.clip(cd)
    h.svg.clipped(ccid, stipple(h, (-0.65, -1.3, 0.65, -0.4), int(220 * k), seed + 91, r=1.6, color=HAIR_L, op=0.9) +
                  [h.fill([(-sh * 0.1 - 0.3, -1.2), (-sh * 0.1 + 0.2, -1.22), (-sh * 0.25 + 0.1, -1.05), (-sh * 0.2 - 0.3, -1.0)], HAIR_L, 0.1, op=0.8)])
    h.add(ink(np.vstack([CP, CP[:1]]), w=h.lw(2.6), seed=seed + 92, taper=0.02))
    hair_ticks(h, [(-0.6, -0.42), (-0.55, -0.62), (-0.3, -0.76), (0, -0.8), (0.3, -0.76), (0.55, -0.62), (0.6, -0.42)], 30, seed + 96, ang=-1.57, ln=0.06)
    for j in range(-6, 7):
        x = j * 0.095
        y = -0.86 - 0.06 * (1 - (x / 0.62) ** 2)
        p = h.p(x, y, 0.3); r = 0.032 * S
        svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (p[0], p[1], r + 1.8 * k, INK))
        svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (p[0], p[1], r, [GOLD, CREAM, RED][j % 3]))
        svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fffaf0"/>' % (p[0] - r * 0.35, p[1] - r * 0.35, r * 0.25))
    if collars:
        for j in range(6):
            y = 1.05 + j * 0.11
            rx = 0.34 + j * 0.07
            pts = [(-rx, y - 0.06), (-rx * 0.5, y + 0.06), (0, y + 0.1), (rx * 0.5, y + 0.06), (rx, y - 0.06)]
            col = [RED, CREAM, COBALT, GOLD, RED, CREAM][j]
            C = cr(h.P(pts, -0.2)); C2 = C + [0, 0.085 * S]
            poly = np.vstack([C, C2[::-1]])
            h.add(fillp(poly, col))
            for q in range(2, len(C) - 1, max(2, int(len(C) / 14))):
                c0 = (C[q] + C2[q]) / 2
                h.add(ink([C[q] + [0, 1], C2[q] - [0, 1]], w=1.4 * k, seed=seed + 100 + j * 30 + q, color=INK, op=0.5, wob=0.1, taper=0.5))
            h.add(ink(C, w=h.lw(2.6), seed=seed + 120 + j), ink(C2, w=h.lw(2.6), seed=seed + 140 + j))
            h.add(fillp(np.vstack([C[: len(C) // 3], C2[: len(C) // 3][::-1]]) if light > 0 else np.vstack([C[2 * len(C) // 3:], C2[2 * len(C) // 3:][::-1]]), VIOLET, 0.28))
    return {"chin": h.p(0, 0.95, 0), "mouth": h.p(0, 0.5, 0.8), "h": h}


def bride_bust(svg, cx, cy, S, e=None, turn=0.0, light=-1, seed=300, breath=0.0):
    h = Head(svg, cx, cy, S, turn * 0.25, light, seed + 500); k = h.k; sh = -light
    by = breath * 0.03
    torso = pad([(-1.35, 7.0), (-1.3, 1.95), (-1.05, 1.68 - by), (-0.45, 1.52), (0.45, 1.52), (1.05, 1.68 - by), (1.3, 1.95), (1.35, 7.0)])
    TP = cr(h.P(torso), closed=True); td = pathd(TP)
    h.add('<path d="%s" fill="%s"/>' % (td, SKIN)); tcid = h.svg.clip(td)
    h.svg.clipped(tcid, [torso_shadow(h, SKIN_D, 0.92, 0.4)])
    h.add(h.ink(torso, w=3.8, seed=seed + 1, taper=0.02))
    clavicles(h, 1.62, 0.9, seed + 620)
    # tanned-hide cape over both shoulders, V neckline, beaded edge
    cape = pad([(-1.5, 7.0), (-1.42, 1.98), (-1.12, 1.66), (-0.55, 1.6), (-0.3, 1.95), (0, 2.25), (0.3, 1.95), (0.55, 1.6), (1.12, 1.66), (1.42, 1.98), (1.5, 7.0)])
    P = cr(h.P(cape), closed=True); d = pathd(P)
    HD_ = hexmix(GOLD_D, SKIN, 0.45); h.add('<path d="%s" fill="%s"/>' % (d, HD_)); c_ = h.svg.clip(d)
    h.svg.clipped(c_, [torso_shadow(h, hexmix(HD_, VIOLET, 0.52), 0.95, 0.45),
                       h.fine([(-0.9, 1.75), (-0.8, 7.0)], w=2.4, seed=seed + 25), h.fine([(0.9, 1.75), (0.8, 7.0)], w=2.4, seed=seed + 26),
                       h.fine([(-1.2, 2.0), (-1.25, 7.0)], w=2.0, seed=seed + 27, op=0.5)] +
                  ticks((P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()), int(70 * k), seed + 20, ln=8 * k, ang=80, spread=10, w=1.4 * k, color=INK, op=0.4))
    h.add(ink(np.vstack([P, P[:1]]), w=h.lw(3.4), seed=seed + 30, taper=0.02))
    edge = cr(h.P(cape[2:9]))
    for q in range(0, len(edge), max(2, int(7 / max(k, 0.5)))):
        svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (edge[q][0], edge[q][1], 4.2 * k, [CREAM, RED, COBALT, GOLD][q % 4], INK, 1.3 * k))
    hd = bride_head(svg, *h.p(0.0, -0.05), S, e, turn, light, seed)
    return hd


# ====================================================================== ELDER (Luo)
def elder_head(svg, cx, cy, S, e=None, turn=0.0, light=-1, seed=500):
    e = e or EXPR["neutral"]
    h = Head(svg, cx, cy, S, turn, light, seed); k = h.k; sh = -light
    jd = e["open"] * 0.06
    face = [(-0.62, -0.75), (-0.72, -0.35), (-0.76, 0.05), (-0.78, 0.38), (-0.7, 0.62), (-0.5, 0.82 + jd), (-0.25, 0.92 + jd), (0, 0.95 + jd), (0.25, 0.92 + jd), (0.5, 0.82 + jd), (0.7, 0.62), (0.78, 0.38), (0.76, 0.05), (0.72, -0.35), (0.62, -0.75), (0, -0.95)]
    neck = [(-0.42, 0.5), (-0.44, 1.2), (0.44, 1.2), (0.42, 0.5)]
    NP = cr(h.P(neck, -0.3), closed=True); nd = pathd(NP); h.add('<path d="%s" fill="%s"/>' % (nd, SKIN)); ncid = h.svg.clip(nd)
    h.svg.clipped(ncid, [h.fill([(-1, 0.5), (1, 0.5), (1, 1.0), (0, 1.06), (-1, 1.0)], SKIN_D, -0.3, op=0.9), form_shadow(h)])
    for s_ in (-1, 1):
        h.add(h.fine([(s_ * 0.25, 0.9), (s_ * 0.15, 1.2)], w=2.2, z=-0.2, seed=seed + 3 + s_))
        ear(h, s_, -0.15, 0.35, 0.73, seed + 5 + s_)
    FP = cr(h.P(zf(face)), closed=True); fd = pathd(FP)
    h.add('<path d="%s" fill="%s"/>' % (fd, SKIN)); fcid = h.svg.clip(fd)
    h.svg.clipped(fcid, [
        form_shadow(h),
        socket(h, 0.27, -0.03, 0.17), socket(h, -0.27, -0.03, 0.17),
        h.fill([(-sh * 0.62, 0.14), (-sh * 0.46, 0.1), (-sh * 0.44, 0.18), (-sh * 0.58, 0.22)], SKIN_L, 0.5, op=0.45),
        h.fill([(-sh * 0.34, -0.62), (-sh * 0.1, -0.66), (-sh * 0.12, -0.58), (-sh * 0.32, -0.56)], SKIN_L, 0.4, op=0.45),
    ] + stipple(h, (-0.7, 0.4, 0.7, 0.9), int(60 * k), seed + 9, r=1.3, op=0.4))
    h.add(outline(FP, w=h.lw(4.2), seed=seed + 8, pieces=3))
    # age: forehead lines, crow's feet, sagging jowl folds, deep nasolabial
    for j, yy in enumerate((-0.38, -0.48, -0.58)):
        h.add(h.fine([(-0.4 + j * 0.05, yy + 0.02), (0, yy - 0.03 - e["knit"] * 0.4), (0.4 - j * 0.05, yy + 0.02)], w=2.2, z=0.5, seed=seed + 15 + j, op=0.7))
    for s_ in (-1, 1):
        for j in range(3):
            h.add(h.fine([(s_ * 0.48, -0.06 + j * 0.05), (s_ * 0.58, -0.08 + j * 0.07)], w=1.8, z=0.5, seed=seed + 20 + j + s_ * 4, op=0.6))
        h.add(h.fine([(s_ * 0.22, 0.24), (s_ * 0.36, 0.42), (s_ * 0.42, 0.62), (s_ * 0.38, 0.75)], w=3.0, z=0.7, seed=seed + 30 + s_))
        h.add(h.fine([(s_ * 0.6, 0.5), (s_ * 0.55, 0.72), (s_ * 0.45, 0.82)], w=2.4, z=0.3, seed=seed + 33 + s_, op=0.6))
    look = e["look"]
    for s_ in (-1, 1):
        eye(h, s_ * 0.27, -0.02, 0.22, s_, look=look, lid=max(0.48, e["lid"]), low=e["low"] + 0.1, tilt=e["tilt"] - 0.15, ht=0.42, seed=seed + 40 + s_ * 7, bags=3, lash=4.6)
    by = -0.17 - e["brow"]
    for s_ in (-1, 1):   # thick grey-white brows
        brow(h, [(s_ * 0.1, by + e["knit"] * 0.9 + 0.01), (s_ * 0.28, by - 0.06 + e["knit"] * 0.4), (s_ * 0.48, by - 0.01)], 0.07, seed + 50 + s_, z=0.6, color=CREAM)
    nose(h, 0.0, 0.36, 0.46, seed + 60, bridge_top=-0.08, broad=1.2, flare=e["flare"])
    # goatee + moustache (white)
    jd2 = jd
    must = [(-0.32, 0.56), (-0.15, 0.48), (0, 0.495), (0.15, 0.48), (0.32, 0.56), (0.2, 0.53), (0, 0.53), (-0.2, 0.53)]
    MP = barbed_edge(h.P(must, 0.8), seed + 64, amp=2.6 * k)
    goat = [(-0.22, 0.74 + jd2), (0.22, 0.74 + jd2), (0.2, 0.95 + jd2), (0.08, 1.22 + jd2), (0, 1.3 + jd2), (-0.08, 1.22 + jd2), (-0.2, 0.95 + jd2)]
    GP = barbed_edge(h.P(goat, 0.6), seed + 66, amp=3 * k)
    for P in (GP, MP):
        h.add(fillp(P, CREAM)); h.add(ink(np.vstack([P, P[:1]]), w=h.lw(2.2), seed=seed + 67, taper=0.02))
    rng = np.random.default_rng(seed + 68)
    for i in range(int(26 * k)):
        p = h.p(rng.uniform(-0.15, 0.15), rng.uniform(0.82, 1.2) + jd2, 0.6)
        h.add(ink([p, (p[0] + rng.normal(0, 1.5) * k, p[1] + 9 * k)], w=1.3 * k, seed=seed + 69 + i, color=FINE, op=0.6, wob=0.1, taper=0.5))
    # stubble stipple on cheeks
    h.add(*stipple(h, (-0.6, 0.55, 0.6, 0.85), int(70 * k), seed + 75, r=1.2, color=CREAM, op=0.8))
    lips(h, 0.0, 0.62, 0.34, seed + 70, open_=e["open"], smile=e["smile"], full=0.85, sneer=e["sneer"])
    # cowhide skull cap: cream with crimson-brown patches
    cap = [(-0.7, -0.5), (-0.72, -0.82), (-0.5, -1.08), (0, -1.16), (0.5, -1.08), (0.72, -0.82), (0.7, -0.5), (0.35, -0.6), (0, -0.62), (-0.35, -0.6)]
    CP = cr(h.P(cap, 0.1), closed=True); cd = pathd(CP)
    h.add('<path d="%s" fill="%s"/>' % (cd, CREAM)); ccid = h.svg.clip(cd)
    h.svg.clipped(ccid, [h.fill([(-0.5, -1.0), (-0.2, -1.05), (-0.15, -0.85), (-0.45, -0.8)], RED_D, 0.1),
                         h.fill([(0.25, -0.82), (0.55, -0.9), (0.6, -0.68), (0.3, -0.66)], RED_D, 0.1),
                         fillp(halfplane(h.p(sh * 0.25, 0, 0.1), 96 if sh > 0 else 276), CREAM_D, 0.9)] +
                  ticks((CP[:, 0].min(), CP[:, 1].min(), CP[:, 0].max(), CP[:, 1].max()), int(50 * k), seed + 79, ln=6 * k, ang=80, spread=20, w=1.3 * k, op=0.5))
    h.add(ink(np.vstack([CP, CP[:1]]), w=h.lw(3.2), seed=seed + 78, taper=0.02))
    return {"chin": h.p(0, 0.95, 0), "mouth": h.p(0, 0.62, 0.8), "h": h}


def elder_bust(svg, cx, cy, S, e=None, turn=0.0, light=-1, seed=500, breath=0.0, whisk=0.0):
    h = Head(svg, cx, cy, S, turn * 0.25, light, seed + 500); k = h.k; sh = -light
    by = breath * 0.03
    # cobalt blanket wrapped over stooped shoulders
    torso = pad([(-1.65, 7.0), (-1.6, 1.8), (-1.25, 1.3 - by), (-0.5, 1.05), (0.5, 1.05), (1.25, 1.3 - by), (1.6, 1.8), (1.65, 7.0)])
    TP = cr(h.P(torso), closed=True); td = pathd(TP)
    h.add('<path d="%s" fill="%s"/>' % (td, COBALT)); tcid = h.svg.clip(td)
    h.svg.clipped(tcid, [torso_shadow(h, COBALT_D, 0.95, 0.3),
                         h.fill([(-0.3, 1.4), (0.9, 7.0), (0.6, 7.0), (-0.5, 1.45)], COBALT_D, op=0.6)] +
                  dash_rows((TP[:, 0].min(), TP[:, 1].min(), TP[:, 0].max(), TP[:, 1].max()), seed + 5, gap=16 * k, dash=6 * k, slant=60, w=1.6 * k, color=COBALT_L, op=0.45))
    # blanket fringe stripes in crimson/cream
    for j, col in enumerate((RED, CREAM, RED)):
        st = [(-1.3 + j * 0.12, 1.6), (0.1 + j * 0.12, 7.0)]
        h.add(h.ink(st, w=9 - j, seed=seed + 10 + j, color=col, taper=0.02, wob=0.4))
    h.add(h.ink(torso, w=4.2, seed=seed + 1, taper=0.02))
    hd = elder_head(svg, *h.p(0.0, 0.05), S, e, turn, light, seed)
    return hd


# ====================================================================== NANDI WARRIOR
def warrior_head(svg, cx, cy, S, e=None, turn=0.0, light=-1, seed=700, mane=True):
    e = e or EXPR["neutral"]
    h = Head(svg, cx, cy, S, turn, light, seed); k = h.k; sh = -light
    jd = e["open"] * 0.06
    # lion-mane ring behind the head
    if mane:
        R = []
        for i in range(44):
            a = i / 44 * 2 * math.pi
            rr = 1.25 + 0.16 * math.sin(i * 2.7 + seed)
            R.append(h.p(math.cos(a) * rr * 0.92, -0.2 + math.sin(a) * rr * 1.05, -0.8))
        MP = barbed_edge(np.array(R), seed + 1, amp=11 * k, every=1)
        md = pathd(MP); h.add('<path d="%s" fill="%s"/>' % (md, GOLD)); mcid = h.svg.clip(md)
        rng = np.random.default_rng(seed + 2); tk = [fillp(halfplane(h.p(sh * 0.2, 0, 0), 96 if sh > 0 else 276), GOLD_D, 0.85)]
        for i in range(int(160 * k)):
            a = rng.uniform(0, 2 * math.pi); r0 = rng.uniform(0.75, 1.3)
            p0 = h.p(math.cos(a) * r0 * 0.92, -0.2 + math.sin(a) * r0 * 1.05, -0.8); p1 = (p0[0] + math.cos(a) * 14 * k, p0[1] + math.sin(a) * 14 * k)
            tk.append(ink([p0, p1], w=1.6 * k, seed=seed + 3 + i, color=GOLD_D if rng.random() < 0.6 else FINE, op=0.8, wob=0.1, taper=0.5))
        h.svg.clipped(mcid, tk)
        h.add(ink(np.vstack([MP, MP[:1]]), w=h.lw(2.6), seed=seed + 4, wob=0.3, taper=0.02))
    face = [(-0.46, -0.95), (-0.54, -0.5), (-0.58, -0.08), (-0.52, 0.3), (-0.4, 0.66), (-0.2, 0.96 + jd), (0, 1.04 + jd), (0.2, 0.96 + jd), (0.4, 0.66), (0.52, 0.3), (0.58, -0.08), (0.54, -0.5), (0.46, -0.95), (0, -1.1)]
    neck = [(-0.28, 0.55), (-0.32, 1.35), (0.32, 1.35), (0.28, 0.55)]
    NP = cr(h.P(neck, -0.3), closed=True); nd = pathd(NP); h.add('<path d="%s" fill="%s"/>' % (nd, SKIN)); ncid = h.svg.clip(nd)
    h.svg.clipped(ncid, [h.fill([(-1, 0.5), (1, 0.5), (1, 1.12), (0, 1.18), (-1, 1.12)], SKIN_D, -0.3)])
    h.add(h.ink([(-0.28, 0.7), (-0.3, 1.5)], w=3.4, z=-0.3, seed=seed + 5), h.ink([(0.28, 0.7), (0.3, 1.5)], w=3.4, z=-0.3, seed=seed + 6))
    h.add(h.fine([(-0.15, 1.05), (-0.05, 1.4)], w=2.2, z=-0.2, seed=seed + 7), h.fine([(0.15, 1.05), (0.05, 1.4)], w=2.2, z=-0.2, seed=seed + 8))
    for s_ in (-1, 1):
        ear(h, s_, -0.15, 0.22, 0.55, seed + 9 + s_)
    FP = cr(h.P(zf(face)), closed=True); fd = pathd(FP)
    h.add('<path d="%s" fill="%s"/>' % (fd, SKIN)); fcid = h.svg.clip(fd)
    h.svg.clipped(fcid, [
        form_shadow(h, [(0.24, -1.4), (0.2, -0.6), (0.14, -0.32), (0.28, -0.2), (0.26, -0.02), (0.12, 0.12), (0.08, 0.3), (0.14, 0.42), (0.24, 0.6), (0.14, 0.9), (0.1, 1.8)]),
        h.fill([(-sh * 0.48, 0.02), (-sh * 0.32, -0.02), (-sh * 0.3, 0.04), (-sh * 0.44, 0.08)], SKIN_L, 0.5, op=0.45),
        h.fill([(-0.5, 0.1), (-0.35, 0.18), (-0.35, 0.5), (-0.5, 0.4)], SKIN_D, 0.4, op=0.45),     # hollow cheeks
        h.fill([(0.5, 0.1), (0.35, 0.18), (0.35, 0.5), (0.5, 0.4)], SKIN_D, 0.4, op=0.45),
    ])
    h.add(outline(FP, w=h.lw(4.2), seed=seed + 12, pieces=3))
    # ochre-red face paint stripes on cheekbones (warrior marking)
    for s_ in (-1, 1):
        if mane: h.add(h.fill([(s_ * 0.16, 0.06), (s_ * 0.46, 0.04), (s_ * 0.44, 0.1), (s_ * 0.18, 0.12)], RED, 0.5), h.ink([(s_ * 0.16, 0.06), (s_ * 0.46, 0.04)], w=1.8, z=0.5, seed=seed + 14 + s_, color=RED_D))
        h.add(h.fine([(s_ * 0.5, -0.04), (s_ * 0.38, 0.18), (s_ * 0.3, 0.3)], w=2.4, z=0.5, seed=seed + 18 + s_))
    look = e["look"]
    for s_ in (-1, 1):
        eye(h, s_ * 0.25, -0.12, 0.24, s_, look=look, lid=max(0.35, e["lid"]), low=e["low"] + 0.15, tilt=e["tilt"] + 0.1, ht=0.34, seed=seed + 30 + s_ * 7, bags=1, lash=5.0)
    by = -0.26 - e["brow"]
    for s_ in (-1, 1):
        brow(h, [(s_ * 0.08, by + 0.05 + e["knit"] * 0.9), (s_ * 0.26, by - 0.0 + e["knit"] * 0.3), (s_ * 0.46, by - 0.06)], 0.05, seed + 40 + s_, z=0.6)
    nose(h, 0.0, 0.3, 0.3, seed + 50, bridge_top=-0.16, broad=0.95, flare=e["flare"])
    lips(h, 0.0, 0.58, 0.32, seed + 70, open_=e["open"], smile=e["smile"], full=0.95, sneer=e["sneer"])
    for s_ in (-1, 1):
        h.add(h.fine([(s_ * 0.18, 0.26), (s_ * 0.27, 0.42), (s_ * 0.29, 0.55)], w=2.4, z=0.7, seed=seed + 80 + s_, op=0.75))
    # shaved head with ochre-red tint band + single cream plume tip on top
    cap = [(-0.5, -0.75), (-0.52, -0.95), (-0.35, -1.12), (0, -1.18), (0.35, -1.12), (0.52, -0.95), (0.5, -0.75), (0, -0.88)]
    h.add(h.fill(cap, HAIR, 0.1), h.ink(cap[:-1], w=2.4, z=0.1, seed=seed + 90))
    h.add(*stipple(h, (-0.5, -1.15, 0.5, -0.8), int(90 * k), seed + 91, r=1.4, color=HAIR_L, op=0.9))
    hair_ticks(h, [(-0.5, -0.78), (-0.25, -0.86), (0, -0.89), (0.25, -0.86), (0.5, -0.78)], 18, seed + 96, ang=-1.57, ln=0.05)
    return {"chin": h.p(0, 1.04, 0), "mouth": h.p(0, 0.58, 0.8), "h": h}


def warrior_bust(svg, cx, cy, S, e=None, turn=0.0, light=-1, seed=700, breath=0.0):
    h = Head(svg, cx, cy, S, turn * 0.25, light, seed + 500); k = h.k; sh = -light
    by = breath * 0.03
    torso = pad([(-1.3, 7.0), (-1.28, 1.75), (-1.05, 1.46 - by), (-0.4, 1.3), (0.4, 1.3), (1.05, 1.46 - by), (1.28, 1.75), (1.3, 7.0)])
    TP = cr(h.P(torso), closed=True); td = pathd(TP)
    h.add('<path d="%s" fill="%s"/>' % (td, SKIN)); tcid = h.svg.clip(td)
    h.svg.clipped(tcid, [torso_shadow(h, SKIN_D, 0.92, 0.3)])
    h.add(h.ink(torso, w=3.8, seed=seed + 1, taper=0.02))
    arm_marks(h, -1, 1.3, seed + 600, top=1.55); arm_marks(h, 1, 1.3, seed + 610, top=1.55); clavicles(h, 1.46, 0.9, seed + 620)
    for s_ in (-1, 1):
        h.add(h.fine([(s_ * 0.1, 1.48), (s_ * 0.5, 1.44), (s_ * 0.9, 1.52)], w=2.2, seed=seed + 3 + s_))
        h.add(h.fine([(s_ * 0.15, 1.8), (s_ * 0.5, 1.88), (s_ * 0.85, 1.78)], w=2.2, seed=seed + 5 + s_, op=0.6))
    # crimson shuka knotted on one shoulder
    cl = pad([(-1.32, 7.0), (-1.3, 1.75), (-1.05, 1.46), (-0.6, 1.42), (0.6, 7.0)])
    P = cr(h.P(cl), closed=True); d = pathd(P); h.add('<path d="%s" fill="%s"/>' % (d, RED)); c = h.svg.clip(d)
    h.svg.clipped(c, [torso_shadow(h, RED_D, 0.9, 0.3),
                      h.fine([(-1.0, 1.9), (-0.3, 7.0)], w=2.4, seed=seed + 9), h.fine([(-1.2, 2.1), (-0.7, 7.0)], w=2.4, seed=seed + 10)])
    h.add(ink(np.vstack([P, P[:1]]), w=h.lw(3.4), seed=seed + 11, taper=0.02))
    kn = h.p(-0.95, 1.52); svg.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (kn[0], kn[1], 0.1 * S, RED))
    svg.add(ink(ellipse_pts(kn[0], kn[1], 0.1 * S, 0.09 * S, 12), w=h.lw(2.8), seed=seed + 12, closed=True))
    hd = warrior_head(svg, *h.p(0.0, -0.05), S, e, turn, light, seed)
    return hd
