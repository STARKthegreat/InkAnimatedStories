"""Per-frame compositor: every layer drawn straight to output size with one affine transform."""
import numpy as np
from PIL import Image
from rig import *
from cast import *

W, H = 1080, 1920

def draw(canvas, p, M, img=None, alpha=1.0):
    """Paste part p (or a raw image whose 'pivot' is in part units) onto canvas with world matrix M."""
    src = img if img is not None else p.img
    sc = src.width / (p.img.width / SC) if img is not None else SC
    Mi = np.linalg.inv(M)
    A = S(sc) @ Mi
    # bounding box of the part in output to limit work
    w, h = src.width / sc, src.height / sc
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]]).T
    oc = (M @ corners)[:2]
    x0, y0 = np.floor(oc.min(1)).astype(int) - 2; x1, y1 = np.ceil(oc.max(1)).astype(int) + 2
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, canvas.width), min(y1, canvas.height)
    if x1 <= x0 or y1 <= y0:
        return
    A2 = A @ T(x0, y0)
    tile = src.transform((x1 - x0, y1 - y0), Image.AFFINE, tuple(A2[:2].ravel()), resample=Image.BICUBIC)
    if alpha < 1:
        a = np.asarray(tile).copy(); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); tile = Image.fromarray(a)
    canvas.alpha_composite(tile, (x0, y0))

def spring(t, t0, a, b, k=9.0, w=14.0):
    """Value that snaps from a to b at t0 with an overshooting spring."""
    if t < t0: return a
    dt = t - t0
    return b + (a - b) * math.exp(-k * dt) * math.cos(w * dt)

# ------------------------------------------------------------------ character assemblies
CHAR = {
    "lao": dict(head=laocoon_head, body=laocoon_body, arm=laocoon_arm, hand_s=1.55, ring=None, head_rot=0.0),
    "pri": dict(head=priam_head, body=priam_body, arm=priam_arm, hand_s=1.9, ring=GOLD, head_rot=0.0),
    "ody": dict(head=odysseus_head, body=odysseus_body, arm=odysseus_arm, hand_s=1.5, ring=None, head_rot=0.0),
}
ARM_BENDS = [0, 40, 80, 120]

def snap_bend(b):
    return min(ARM_BENDS, key=lambda x: abs(x - b))

def char_layers(who, root, scale=1.0, pose=None, flipx=False):
    """pose: dict(expr, lean, head_tilt, head_dy, breathe, armR=(shoulder_deg, bend, handpose), armL=..., propR/propL, prop_rot)."""
    C = CHAR[who]; pose = pose or {}
    W0 = T(*root) @ S(scale * (-1 if flipx else 1), scale)
    body = C["body"]()
    br = pose.get("breathe", 0.0); lean = math.radians(pose.get("lean", 0))
    Mb = T(0, pose.get("body_dy", 0)) @ R(lean) @ S(1.0 + br * 0.4, 1.0 + br) @ T(-body.pivot[0], -body.pivot[1])
    neck, _ = anchor(Mb, body, "neck"); shL, _ = anchor(Mb, body, "shL"); shR, _ = anchor(Mb, body, "shR")
    def arm(side, spec):
        sh = shR if side == "R" else shL
        ang, bend, hp = spec
        a = C["arm"](bend if isinstance(bend, str) else snap_bend(bend), side)
        Ma = T(*sh) @ R(lean + math.radians(ang)) @ T(-a.pivot[0], -a.pivot[1])
        wr, wa = anchor(Ma, a, "wrist")
        lit = (side == "R")
        if scale < 0.8:
            hpart = wide_hand_part("%s_whand_%s_%s" % (who, hp, "lit" if lit else "dk"), hp, lit, C["hand_s"] * 1.25, ring=C["ring"] if side == "R" else None)
        else:
            hpart = hand_part("%s_hand_%s_%s" % (who, hp, "lit" if lit else "dk"), hp, lit, C["hand_s"],
                              ring=C["ring"] if side == "R" else None, flip=1, seed=7 if lit else 11)
        wang = lean + math.radians(ang) + wa
        sgn = 1 if side == "R" else -1
        Mh = T(*wr) @ R(wang) @ S(1, sgn) @ T(-hpart.pivot[0], -hpart.pivot[1])
        lay = [(a, Ma), (hpart, Mh)]
        prop = pose.get("prop" + side)
        if prop:
            pp = prop_part(prop)
            Mp = T(*wr) @ R(wang) @ T(26 * C["hand_s"], 0) @ R(math.radians(pose.get("prop_rot", 0))) @ T(-pp.pivot[0], -pp.pivot[1])
            lay.insert(1, (pp, Mp))
        return lay
    out = []
    out += arm("L", pose.get("armL", (8, 20, "open")))
    out.append((body, Mb))
    head = C["head"](pose.get("expr", "neutral"))
    Mh = T(*neck) @ R(lean + math.radians(pose.get("head_tilt", 0))) @ T(pose.get("head_dx", 0), pose.get("head_dy", 0)) @ T(-head.pivot[0], -head.pivot[1])
    armRspec = pose.get("armR", (-8, 20, "open"))
    behind = pose.get("armR_behind", armRspec[1] == "chop_up")
    if behind:
        out = arm("R", armRspec) + out
    out.append((head, Mh))
    if not behind:
        out += arm("R", armRspec)
    return [(p, W0 @ M) for p, M in out]

# ------------------------------------------------------------------ props
def prop_part(name):
    if name == "spear":
        def d(svg):
            shaft = capsule((0, 0), (520, 0), 9, 8)
            blob(svg, shaft, GOLD_D, 11, line=3.0)
            svg.add(*ticks((0, -4, 520, 4), 25, 12, ln=8, ang=0, spread=5, w=1.4))
            tip = [(520, -14), (600, 0), (520, 14), (505, 0)]
            blob(svg, tip, CREAM, 13, shade_poly=halfplane((520, 0), 0), shade_col=COBALT_L, line=3.0)
            svg.add(sparkle(565, -2, 10))
        def d2(svg):
            svg.add('<g transform="translate(0 20)">'); d(svg); svg.add('</g>')
        return part("prop_spear", 620, 40, (150, 20), d2, pad=40)
    if name == "axe":
        def d(svg):
            svg.add('<g transform="translate(0 120)">')
            shaft = capsule((0, 0), (300, 0), 14, 12)
            blob(svg, shaft, GOLD_D, 21, line=3.2)
            svg.add(*ticks((0, -5, 300, 5), 16, 22, ln=8, ang=0, spread=5, w=1.4))
            head = [(250, -12), (290, -90), (330, -100), (322, -10), (330, 60), (290, 50), (250, 12)]
            blob(svg, head, CREAM, 23, shade_poly=halfplane((260, 0), 0), shade_col=COBALT_L, line=3.8)
            svg.add(ink([(318, -96), (326, -30), (326, 56)], w=2, seed=24, color=COBALT_D))
            svg.add(sparkle(320, -80, 12))
            svg.add('</g>')
        return part("prop_axe", 360, 240, (40, 120), d, pad=40)
    if name == "goblet":
        def d(svg):
            cup = [(-30, -60), (30, -60), (22, -10), (6, 0), (6, 30), (24, 40), (-24, 40), (-6, 30), (-6, 0), (-22, -10)]
            cup = [(x + 40, y + 70) for x, y in cup]
            blob(svg, cup, GOLD, 31, shade_poly=halfplane((40, 60), 265), shade_col=GOLD_D, line=3.2)
            svg.add(fillp(ellipse_pts(40, 12, 28, 6, 12), RED_D), sparkle(55, 30, 9))
        return part("prop_goblet", 80, 120, (40, 70), d, pad=30)
    raise KeyError(name)

def canvas(color=(0, 0, 0, 0)):
    return Image.new("RGBA", (W, H), color)
