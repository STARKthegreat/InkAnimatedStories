"""Props for The Emu War: a Lewis gun on its tripod, a crate of ammunition, a wheat tuft."""
from rig import *

def prop_part(name):
    if name == "lewis":
        def d(svg):
            svg.add('<g transform="translate(0 40)">')
            blob(svg, capsule((-40, 0), (300, 0), 16, 14), INK, 60100, line=3.0)
            blob(svg, ellipse_pts(70, -4, 46, 22, 12), COBALT_D, 60101, shade_poly=halfplane((70, -4), 262), shade_col=INK, line=3.4)
            for k in range(4): blob(svg, ellipse_pts(120 + k * 22, 0, 10, 10, 8), GOLD, 60110 + k, line=2.4)   # cartridge pan
            svg.add('</g>')
        return part("prop_lewis", 360, 120, (0, 40), d, pad=40)
    if name == "crate":
        def d(svg):
            blob(svg, [(-60, -40), (60, -40), (60, 40), (-60, 40)], CREAM_D, 60120, shade_poly=halfplane((0, 0), 262), shade_col=shade(CREAM_D, 0.4), line=3.6,
                 extra=[ink([(-60, -4), (60, -4)], w=3, seed=60121, color=INK, op=0.8)])
            svg.add(sparkle(-20, -20, 7))
        return part("prop_crate", 160, 110, (0, 0), d, pad=30)
    raise KeyError(name)
