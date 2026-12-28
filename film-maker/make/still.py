"""Stills of the actions, drawn by the kit itself: python3 still.py out.jpg wide talk,wave 0.2,1.0"""
import sys, os; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "inked-kit"), os.path.dirname(os.path.abspath(__file__))]
from inkedkit import *
from inkedkit.film import *
import cast, actions, cv2
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
def one(j):
    k, fr, t = j; A = actions.ACTIONS[k]; a, e = A["f"](t, ((t - A["start"]) / A["loop"]) % 1 if t >= A["start"] else 0.); im = stage(np.full((H, W, 3), .86, np.float32), actions.camera(k, fr), [cast.Mama(a, e)], {}, 0, 1, light=actions.LIGHT); im = (cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA) * 255).clip(0, 255).astype(np.uint8).copy(); cv2.putText(im, f"{k} {t}", (8, 20), 0, .55, (40, 40, 40), 1, cv2.LINE_AA); return im
if __name__ == "__main__":
    fr = sys.argv[2]; ks = list(actions.ACTIONS) if sys.argv[3] == "all" else sys.argv[3].split(","); ts = [float(q) for q in sys.argv[4].split(",")]
    with ProcessPoolExecutor(4) as ex: r = list(ex.map(one, [(k, fr, t) for k in ks for t in ts]))
    n = min(6, len(r)); r += [np.full_like(r[0], 255)] * (-len(r) % n); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(r[i:i + n]) for i in range(0, len(r), n)]))
