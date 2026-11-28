"""Walk-cycle parts: separate legs and emu parts that swing from their joints."""
import math
import numpy as np
from rig import *
from cast import *
from comp import *


# ================================================================== walk parts (separate legs; each swings from its hip)
def _leg_drawing(svg, lx, sd, col, boot_col, k):
    leg = capsule((lx, 600), (lx + (k * 2 - 1) * 6, 900), 58, 50, bulge=0.05)
    blob(svg, leg, col, sd + k, shade_poly=halfplane((lx, 700), 262), shade_col=hexmix(col, INK, 0.35), line=3.8)
    blob(svg, [(lx - 46, 896), (lx + 46, 896), (lx + 60, 930), (lx - 46, 936)], boot_col, sd + 5 + k, line=3.2)

def major_leg(k):
    lx = [188, 260][k]
    def d(svg): _leg_drawing(svg, lx, 51100, COBALT_D, INK, k)
    return part("maj_leg%d" % k, 440, 960, (lx, 600), d)

def farmer_leg(k):
    lx = [192, 254][k]
    def d(svg):
        leg = capsule((lx, 600), (lx + (k * 2 - 1) * 4, 900), 50, 42, bulge=0.06)
        blob(svg, leg, RED_D, 54100 + k, shade_poly=halfplane((lx, 700), 262), shade_col=hexmix(RED_D, INK, 0.3), line=3.8)
        blob(svg, [(lx - 40, 896), (lx + 40, 896), (lx + 52, 926), (lx - 40, 932)], INK, 54105 + k, line=3.2)
    return part("far_leg%d" % k, 440, 960, (lx, 600), d)

def rot_about(M, J, a, pad=60):
    """Rotate a part (in part units) about joint J given in drawing coordinates."""
    Ju = np.array([J[0] + pad, J[1] + pad])
    return M @ T(Ju[0], Ju[1]) @ R(a) @ T(-Ju[0], -Ju[1])

# ---- emu: body, two legs and a neck with head, each a separate part
def emu_body():
    def d(svg):
        sd = 56000
        body = ellipse_pts(300, 470, 190, 124, 20, seed=sd, lump=0.035)
        def btex(cid):
            e = [fillp(halfplane((300, 380), 250), GOLD_D), fillp(ellipse_pts(230, 420, 110, 60, 14), shade(GOLD, 0.4), 0.5)]
            e += dash_rows((100, 340, 500, 600), sd + 3, gap=13, dash=14, slant=70, color=INK, op=0.6, w=2.6)
            e += dots((100, 340, 500, 600), 80, sd + 4, r=2.0, color=CREAM, op=0.5)
            return e
        blob(svg, body, GOLD_D, sd + 6, extra=btex, line=5.0, pieces=3)
        for k in range(4):
            svg.add(ink([(110, 430 + k * 22), (40 - k * 8, 440 + k * 26), (30 - k * 10, 480 + k * 30)], w=18, seed=sd + 40 + k, color=GOLD_D, taper=0.5))
    return part("emu_body", 680, 1000, (300, 600), d)

def emu_leg(k):
    fx = [250, 350][k]
    def d(svg):
        sd = 56100 + k * 10
        leg = capsule((fx, 560), (fx + (k * 2 - 1) * 6, 960), 34, 24, bulge=0.05)
        blob(svg, leg, COBALT_D, sd, shade_poly=halfplane((fx, 740), 262), shade_col=hexmix(COBALT_D, INK, 0.35), line=3.8,
             extra=[ink([(fx - 12, 760), (fx - 10, 880)], w=2.2, seed=sd + 20, color=INK, op=0.4)])
        for toe in (-1, 0, 1):
            blob(svg, capsule((fx + (k * 2 - 1) * 6, 960), (fx + (k * 2 - 1) * 6 + toe * 36 + 10, 972 + abs(toe) * 6), 14, 10), INK, sd + 5 + toe + 1, line=2.6)
    return part("emu_leg%d" % k, 680, 1000, (fx, 560), d)

def emu_neck():
    def d(svg):
        sd = 56200
        neck_c = cr([(440, 400), (500, 240), (482, 110)])
        svg.add(ink(neck_c, w=86, seed=sd + 10, color=COBALT, taper=0.0), ink(neck_c, w=14, seed=sd + 11, color=COBALT_D, op=0.5, taper=0.0))
        for k in range(5):
            y = 150 + k * 50; x = 484 + (400 - y) * 0.06
            svg.add(ink([(x - 30, y), (x + 30, y + 4)], w=2.6, seed=sd + 30 + k, color=COBALT_D, op=0.5))
        head = ellipse_pts(484, 96, 56, 40, 14, seed=sd + 12, lump=0.04)
        blob(svg, head, COBALT, sd + 13, shade_poly=halfplane((490, 90), 262), shade_col=COBALT_D, line=4.4)
        blob(svg, [(428, 74), (470, 52), (520, 60), (528, 78), (480, 66), (440, 84)], COBALT_D, sd + 15, line=3.2)
        blob(svg, [(528, 90), (578, 104), (584, 112), (528, 116)], INK, sd + 14, line=3.0)
        eye_ = ellipse_pts(492, 80, 13, 11, 10)
        svg.add(fillp(eye_, GOLD_L), ink(eye_, w=2.8, closed=True, seed=sd + 16), '<circle cx="496" cy="81" r="5.5" fill="%s"/>' % INK, sparkle(489, 74, 3.6))
    return part("emu_neck", 680, 1000, (440, 400), d)

def emu_figure(x, y, s=0.5, flip=False, phase=0.0, amp=0.35, neck=0.0, dy=0.0, pad=60):
    """Place a whole emu so its drawing point (300, 600) sits at (x, y). Returns [(part, M)] in back-to-front order."""
    W0 = T(x, y + dy) @ S(s * (-1 if flip else 1), s)
    Mbase = W0 @ T(-(300 + pad), -(600 + pad))
    out = []
    for k, fx in enumerate([250, 350]):
        out.append((emu_leg(k), rot_about(Mbase, (fx, 560), amp * math.sin(phase + k * math.pi), pad)))
    out.append((emu_body(), Mbase))
    out.append((emu_neck(), rot_about(Mbase, (440, 400), neck, pad)))
    return out

def walk_figure(who, root, scale=1.0, pose=None, flipx=False, phase=0.0, amp=0.5):
    """char_layers for the Major or the farmer, with legs as separate parts that swing from the hip."""
    pose = dict(pose or {})
    C = CHAR[who]
    W0 = T(*root) @ S(scale * (-1 if flipx else 1), scale)
    body = (major_body if who == "maj" else farmer_body)(legs=False)
    legs = [(major_leg if who == "maj" else farmer_leg)(k) for k in range(2)]
    lx = [188, 260] if who == "maj" else [192, 254]
    br = pose.get("breathe", 0.0); lean = math.radians(pose.get("lean", 0))
    Mb = T(0, pose.get("body_dy", 0)) @ R(lean) @ S(1.0 + br * 0.4, 1.0 + br) @ T(-body.pivot[0], -body.pivot[1])
    out = []
    for k in range(2):
        out.append((legs[k], rot_about(Mb, (lx[k], 600), amp * math.sin(phase + k * math.pi))))
    out.append((body, Mb))
    rest = char_layers(who, root, scale, dict(pose, lean=pose.get("lean", 0)), flipx)
    # char_layers already builds the arms and head; keep only those (skip its own body) and add the legs under the body
    arms_head = [(p, M) for p, M in rest if p is not None and p.pivot != body.pivot]
    return [(p, W0 @ M) for p, M in out] + [(p, M) for p, M in arms_head]


# cache the rasterised parts (they never change) so each frame only transforms them
import functools
emu_body = functools.lru_cache(None)(emu_body)
emu_neck = functools.lru_cache(None)(emu_neck)
emu_leg = functools.lru_cache(None)(emu_leg)
major_leg = functools.lru_cache(None)(major_leg)
farmer_leg = functools.lru_cache(None)(farmer_leg)
major_body = functools.lru_cache(None)(major_body)
farmer_body = functools.lru_cache(None)(farmer_body)
