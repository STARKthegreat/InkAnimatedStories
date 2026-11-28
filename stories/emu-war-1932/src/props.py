"""Props for The Emu War. Drawn along +x from the grip / handle, in the shared ink and flat palette."""
from rig import *
from kit import hexmix

def _lewis(svg):
    sd = 60100
    # bipod: folded legs drawn back along the shroud, then the working legs under the gun
    for sg in (-1, 1):
        blob(svg, capsule((150, 14), (150 + sg * 34, 124), 9, 7), INK, sd + 1 + (sg > 0), line=2.6)
        svg.add(ink([(150 + sg * 14, 60), (150 + sg * 20, 94)], w=2.2, seed=sd + 2 + (sg > 0), color=COBALT_L, op=0.6))   # bipod leg highlight
    blob(svg, capsule((150, 10), (152, 22), 14, 12), INK, sd + 4, line=2.4)                    # bipod head
    # wooden butt stock: grain ticks, a scratch and oil stains
    blob(svg, [(-150, -18), (-40, -24), (-30, 18), (-150, 22), (-166, 4)], GOLD_D, sd + 3, shade_poly=halfplane((-100, 0), 262), shade_col=shade(GOLD_D, 0.45), line=3.4,
         extra=[ink([(-150 + k * 9, -14 + (k % 3) * 9), (-120 + k * 9, -12 + (k % 3) * 9)], w=1.6, seed=sd + 30 + k, color=FINE, op=0.5) for k in range(10)] +
               [ink([(-120, 0), (-70, -2)], w=2.2, seed=sd + 4, color=INK, op=0.6), fillp(ellipse_pts(-90, 8, 12, 5, 8), INK, 0.35)])
    # pistol grip, worn with a crosshatch and a lighter scratch
    blob(svg, [(-44, 16), (-30, 16), (-18, 72), (-36, 76), (-52, 40)], GOLD_D, sd + 5, line=3.0,
         extra=[ink([(-46, 30 + k * 8), (-30, 34 + k * 8)], w=1.4, seed=sd + 40 + k, color=FINE, op=0.5) for k in range(4)])
    # receiver with cocking handle and the ejection port
    blob(svg, [(-40, -26), (34, -28), (40, 20), (-34, 24)], INK, sd + 6, shade_poly=halfplane((0, -10), 262), shade_col=hexmix(INK, COBALT_D, 0.35), line=3.4)
    svg.add(ink([(-20, -14), (18, -14)], w=2.2, seed=sd + 7, color=COBALT_L, op=0.7))
    svg.add(fillp([(-6, -6), (22, -6), (22, 8), (-6, 8)], COBALT_D), ink([(-6, -6), (22, -6), (22, 8), (-6, 8)], w=1.8, closed=True, seed=sd + 8, color=COBALT_L, op=0.5))
    # perforated cooling jacket: a grid of round holes in staggered rows, with a rib at each end
    blob(svg, [(34, -18), (190, -20), (196, 14), (34, 16)], COBALT_D, sd + 9, shade_poly=halfplane((120, 0), 262), shade_col=INK, line=3.4)
    for row in range(2):
        for k in range(10):
            cx = 50 + k * 14 + row * 7; cy = -6 + row * 12
            svg.add('<circle cx="%.1f" cy="%.1f" r="3.6" fill="%s"/>' % (cx, cy, INK))
            svg.add('<circle cx="%.1f" cy="%.1f" r="1.1" fill="%s" fill-opacity="0.8"/>' % (cx - 0.6, cy - 0.8, COBALT_L))
    for x in (38, 186):
        svg.add(ink([(x, -20), (x, 16)], w=3, seed=sd + 50 + int(x), color=INK))
    # conical flash hider at the muzzle, with slots
    cone = [(190, -10), (232, -18), (244, 0), (232, 18), (190, 10)]
    blob(svg, cone, INK, sd + 10, shade_poly=halfplane((210, 0), 262), shade_col=hexmix(INK, COBALT_D, 0.35), line=2.8,
         extra=[ink([(214, -12 + k * 12), (232, -12 + k * 12)], w=2.2, seed=sd + 60 + k, color=INK) for k in range(3)])
    # round pan magazine with stamped radial ribs
    pan = ellipse_pts(20, -54, 48, 32, 18, seed=sd + 11, lump=0.02)
    blob(svg, pan, INK, sd + 12, shade_poly=halfplane((20, -54), 262), shade_col=hexmix(INK, COBALT_D, 0.4), line=3.4)
    for k in range(16):
        a = k * math.pi / 8
        svg.add(ink([(20 + math.cos(a) * 14, -54 + math.sin(a) * 9), (20 + math.cos(a) * 42, -54 + math.sin(a) * 28)], w=1.8, seed=sd + 70 + k, color=COBALT_L, op=0.55, taper=0.4))
    svg.add(ink(ellipse_pts(20, -54, 30, 18, 14), w=2.2, closed=True, seed=sd + 13, color=COBALT_L, op=0.6))
    svg.add('<circle cx="20" cy="-54" r="6" fill="%s"/>' % GOLD)
    svg.add(sparkle(-4, -70, 5))

def _crate(svg):
    sd = 60200
    body = [(-86, -54), (86, -54), (86, 54), (-86, 54)]
    def tex(cid):
        e = []
        rng = np.random.default_rng(sd)
        for y0 in (-54, -10, 34):   # three planks with seams
            e += [ink([(-86, y0 + 20), (86, y0 + 20)], w=2.6, seed=sd + int(y0) + 99, color=INK, op=0.85)]
        for k in range(14):          # wood grain ticks
            x, y = rng.uniform(-84, 84), rng.uniform(-52, 52)
            e += [ink([(x, y), (x + rng.uniform(12, 26), y + rng.uniform(-1, 1))], w=1.3, seed=sd + 200 + k, color=FINE, op=0.45)]
        for k in range(4):           # splinters at the broken edges
            x = -86 + k * 3 if k % 2 else 86 - k * 2
            e += [ink([(x, -40 + k * 22), (x + (4 if x < 0 else -4), -36 + k * 22)], w=2.2, seed=sd + 230 + k, color=INK, op=0.8)]
        e += [ink([(-40, -54), (-40, 54)], w=2.2, seed=sd + 98, color=INK, op=0.4)]
        return e
    # frayed hemp rope handles: drawn outside the box so they are not clipped by its outline
    for hx in (-62, 62):
        for k in range(3):
            svg.add(ink([(hx - 12 + k * 4, -54), (hx - 14 + k * 5, -74 - k * 2), (hx - 6 + k * 3, -80 - k * 2)], w=2.4, seed=sd + 300 + hx + k, color=GOLD_D, taper=0.4))
            svg.add(ink([(hx - 6 + k * 3, -80 - k * 2), (hx - 2 + k * 3, -86 - k * 2)], w=1.4, seed=sd + 320 + hx + k, color=GOLD_D, op=0.8))   # frayed ends
    blob(svg, body, GOLD, sd, shade_poly=halfplane((0, -40), 262), shade_col=GOLD_D, line=4.0, extra=tex)
    # faded red band (paint worn down to a lighter, streaked red)
    svg.add(fillp([(-86, 34), (86, 34), (86, 46), (-86, 46)], hexmix(RED, CREAM, 0.25), 0.9))
    for k in range(7):
        svg.add(ink([(-80 + k * 24, 38), (-70 + k * 24, 42)], w=1.4, seed=sd + 400 + k, color=RED_D, op=0.4))
    # oxidised nail heads: dull blue-green dots with a rust ring
    for x in (-70, -30, 10, 50):
        svg.add('<circle cx="%d" cy="-40" r="3.2" fill="%s"/>' % (x, INK), '<circle cx="%d" cy="-40" r="2.2" fill="%s"/>' % (x, GREEN_D))
    # peeling cream label: lifted corner, yellowed, stencil text
    lab = [(-58, -8), (58, -8), (58, 14), (-58, 14)]
    blob(svg, lab, CREAM, sd + 5, line=2.4)
    svg.add(fillp([(44, 14), (58, 14), (58, 4)], CREAM_D, 0.9), ink([(44, 14), (58, 4)], w=1.6, seed=sd + 6, color=INK, op=0.7))
    svg.add('<text x="0" y="10" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="15" fill="%s" letter-spacing="2">AMMUNITION</text>' % INK)

def prop_part(name):
    if name == "lewis":
        def d(svg):
            svg.add('<g transform="translate(60 150)">'); _lewis(svg); svg.add('</g>')
        return part("prop_lewis2", 460, 300, (60, 150), d, pad=40)
    if name == "crate":
        def d(svg):
            svg.add('<g transform="translate(100 130)">'); _crate(svg); svg.add('</g>')
        return part("prop_crate2", 280, 260, (100, 130), d, pad=30)
    raise KeyError(name)
