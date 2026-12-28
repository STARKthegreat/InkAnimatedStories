"""The fire in the hut, drawn by the kit: clips/fire-*.bin"""
import sys, os; sys.argv = sys.argv[:1]; from build import *
from places import HEARTH
def draw_(fr, f):
    cam = actions.FRAMES[fr]; base = (HEARTH[0], GROUND, HEARTH[2]); o = Obj(logs(base), at=base, extra=np.array([base]) + [[-3, 5, 0], [3, 5, 0]], back=None, marks=lambda cv, c, W0, ppu: flames(cv, c, np.array(base) + [0, .5, .9], f / 10, 3.6, 1.7, W0=W0)); o.prep({}); return o.draw(cam, (f // 2) * .9, 2)
for fr in actions.FRAMES:
    cl = rec.Clip(); n = 10
    for f in range(n):
        cv = draw_(fr, f)
        if cv is None: break
        cl.frame(cv)
    if not cl.lists: print(fr, "out of the picture"); continue
    head = json.dumps(dict(cols=cl.cols, fps=10, start=0, loop=n, mouths=1, q=rec.Q)).encode(); z = gzip.compress(len(head).to_bytes(4, "little") + head + cl.pack(), 9, mtime=0); open(f"{OUT}/fire-{fr}.bin", "wb").write(z); print(fr, len(z), cl.cols)
