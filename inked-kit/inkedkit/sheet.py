"""A model sheet: one character from four sides, then six expressions. For building a character before staging it."""
import numpy as np, cv2
from .film import *

FACES = [("rest", {}), ("glad", dict(smile=1.2, open=.35, teeth=.8, squint=(.15, .15))), ("afraid", dict(pop=(.9, .7), brow=.10, knit=-.6, open=.5, smile=-.6)),
         ("angry", dict(knit=1.3, brow=-.03, teeth=1, open=.1, wide=1.2, sneer=.6)), ("sly", dict(lid=.45, smirk=1., smile=.4, look=(.6, 0), arch=(0, .8))), ("asleep", dict(lid=1.))]
def sheet(look, k=1):
    """Returns one picture, 1800 wide."""
    fig = Actor(look); hy = fig.D["hc"][1] + .35; top = []; low = []; out = lambda im, size: np.ascontiguousarray((cv2.resize(im, size, interpolation=cv2.INTER_AREA) * 255).clip(0, 255).astype(np.uint8)); paper = lambda: np.full((H, W, 3), .90, np.float32)
    def draw_(yaw, e, cam): a = Act(fig, 0, 0, yaw); a.torso().hand("L", (.42, -.86, .10)).hand("R", (.42, -.86, .10)).stand(.15).done(); return stage(paper(), cam, [Fig(look, a, e, sk=f"{yaw}")], {}, k=k)
    for yaw in (0, 40, 90, 180): im = draw_(yaw, {}, Cam((0, 3, 46), (0, 1.6, 0), 34)); top.append(out(im[210:1710, 90:990], (450, 750)))
    for i, (name, e) in enumerate(FACES): im = draw_((0, 0, 0, 25, -30, 0)[i], e, Cam((0, hy + .2, 17), (0, hy, 0), 32)); im = out(im[420:1500], (300, 300)); cv2.putText(im, name, (10, 290), 0, .6, (50, 50, 50), 1, cv2.LINE_AA); low.append(im)
    return np.vstack([np.hstack(top), np.hstack(low)])
