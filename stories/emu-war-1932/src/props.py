"""Props for The Emu War. Drawn along +x from the grip / handle, in the shared ink and flat palette."""
from rig import *
from kit import hexmix

def _lewis(svg):
    sd = 60100
    # bipod legs first (behind the body)
    for sg in (-1, 1):
        blob(svg, capsule((150, 10), (150 + sg * 34, 120), 9, 7), INK, sd + 1 + (sg > 0), line=2.6)
    # wooden butt stock and pistol grip
    blob(svg, [(-150, -18), (-40, -24), (-30, 18), (-150, 22), (-166, 4)], GOLD_D, sd + 3, shade_poly=halfplane((-100, 0), 262), shade_col=shade(GOLD_D, 0.45), line=3.4,
         extra=[ink([(-140, -4), (-60, -6)], w=2, seed=sd + 4, color=INK, op=0.5)])
    blob(svg, [(-44, 16), (-30, 16), (-18, 72), (-36, 76), (-52, 40)], GOLD_D, sd + 5, line=3.0)   # pistol grip
    # receiver (box) with cocking handle
    blob(svg, [(-40, -26), (34, -28), (40, 20), (-34, 24)], INK, sd + 6, shade_poly=halfplane((0, -10), 262), shade_col=hexmix(INK, COBALT_D, 0.35), line=3.4)
    svg.add(ink([(-20, -14), (18, -14)], w=2.2, seed=sd + 7, color=COBALT_L, op=0.7))
    # perforated barrel shroud (the Lewis's cooling jacket) with air holes
    blob(svg, [(34, -18), (190, -20), (196, 14), (34, 16)], COBALT_D, sd + 8, shade_poly=halfplane((120, 0), 262), shade_col=INK, line=3.4)
    for k in range(11):
        cx = 52 + k * 13
        svg.add('<circle cx="%.1f" cy="-2" r="3.4" fill="%s"/>' % (cx, INK))
    # barrel tip and flash hider
    blob(svg, [(190, -8), (222, -10), (222, 6), (190, 6)], INK, sd + 9, line=2.6)
    # round pan magazine on top, with the drum's rim
    pan = ellipse_pts(20, -54, 46, 30, 16, seed=sd + 10, lump=0.02)
    blob(svg, pan, INK, sd + 11, shade_poly=halfplane((20, -54), 262), shade_col=hexmix(INK, COBALT_D, 0.4), line=3.4)
    svg.add(ink(ellipse_pts(20, -54, 30, 18, 14), w=2.2, closed=True, seed=sd + 12, color=COBALT_L, op=0.6))
    svg.add('<circle cx="20" cy="-54" r="6" fill="%s"/>' % GOLD)
    svg.add(sparkle(-4, -70, 5))

def _crate(svg):
    sd = 60200
    body = [(-86, -54), (86, -54), (86, 54), (-86, 54)]
    def tex(cid):
        e = [fillp([(-86, -54), (86, -54), (86, -18), (-86, -18)], shade(GOLD_D, 0.2), 0.0)]
        for y0 in (-54, -10, 34):   # horizontal planks with seams
            e += [ink([(-86, y0 + 20), (86, y0 + 20)], w=2.6, seed=sd + int(y0) + 99, color=INK, op=0.85)]
        e += [ink([(-40, -54), (-40, 54)], w=2.2, seed=sd + 98, color=INK, op=0.4)]
        # rope handles at both ends
        e += [ink([(-64, -54), (-58, -74), (-30, -74), (-24, -54)], w=5, seed=sd + 97, color=GOLD_D, taper=0.0)]
        return e
    blob(svg, body, GOLD, sd, shade_poly=halfplane((0, -40), 262), shade_col=GOLD_D, line=4.0, extra=tex)
    # stencilled label, with a red warning band
    blob(svg, [(-58, -8), (58, -8), (58, 14), (-58, 14)], CREAM, sd + 5, line=2.4)
    svg.add('<text x="0" y="10" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="15" fill="%s" letter-spacing="2">AMMUNITION</text>' % INK)
    svg.add(fillp([(-86, 36), (86, 36), (86, 46), (-86, 46)], RED, 0.9))
    for k, x in enumerate((-70, -30, 10, 50)):
        svg.add('<circle cx="%d" cy="-40" r="2.6" fill="%s"/>' % (x, INK))   # nail heads

def prop_part(name):
    if name == "lewis":
        def d(svg):
            svg.add('<g transform="translate(60 150)">'); _lewis(svg); svg.add('</g>')
        return part("prop_lewis2", 460, 300, (60, 150), d, pad=40)
    if name == "crate":
        def d(svg):
            svg.add('<g transform="translate(100 60)">'); _crate(svg); svg.add('</g>')
        return part("prop_crate2", 280, 180, (100, 60), d, pad=30)
    raise KeyError(name)
