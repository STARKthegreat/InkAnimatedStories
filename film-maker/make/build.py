"""Draws every action with the film kit and writes the clips the site plays.
python3 build.py [actions] [framings]     e.g. build.py talk,walk wide,close. No arguments: everything (about an hour on 4 cores).
Frames are kept in CACHE, so a stopped build carries on. Delete an action's files there after changing it."""
import sys, os, json, gzip, pickle, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "inked-kit"), HERE]
for k in ("OMP_NUM_THREADS", "NUMBA_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[k] = "1"
import cv2, numpy as np; cv2.setNumThreads(1)
from concurrent.futures import ProcessPoolExecutor
import rec
from inkedkit import *
from inkedkit.film import *
import cast, actions
CACHE = os.environ.get("CACHE", "/tmp/film-maker-cache"); OUT = os.path.join(HERE, "..", "clips")
# shut to wide: the site picks one from the loudness of the voice. Far away, fewer will do
MOUTH = {"close": [dict(open=0.), dict(open=.20, teeth=.10), dict(open=.46), dict(open=.80, wide=.95)], "middle": [dict(open=0.), dict(open=.24), dict(open=.66)], "wide": [dict(open=0.), dict(open=.60)]}

def counts(A): return round(A["start"] * A["fps"]), round(A["loop"] * A["fps"])
def pose(A, f):
    n0, n = counts(A); t = f / A["fps"]; a, e = A["f"](t, ((f - n0) % n) / n if f >= n0 else 0.); return a, e
def chunk(j):
    key, fr, lo, hi = j; A = actions.ACTIONS[key]; n0, n = counts(A); cam = actions.camera(key, fr); sk = {}
    for g in range(6, 0, -1):                                    # let the skirt settle: a loop's first frame follows its last
        f = lo - g; f = f if n0 and f >= 0 else 0 if n0 else f % n; cast.Mama(*pose(A, f)).prep(sk)
    for f in range(lo, hi):
        path = f"{CACHE}/{key}-{fr}-{f}.pkl"; prev = {k: v.prev.copy() for k, v in sk.items()}; out = []
        for m in (MOUTH[fr] if A["talk"] else [None]):
            for k, v in sk.items(): v.prev = prev[k].copy()
            a, e = pose(A, f); F = cast.Mama(a, dict(e, **m) if m else e).prep(sk)
            if os.path.exists(path): break
            cv = F.draw(cam, (int(f * 30 / A["fps"]) // 3) * .9, 2); out.append((rec.ground_shadow(cam, F.ms, actions.LIGHT) if fr != "close" and not out else None, cv.ox, cv.oy, cv.shapes))
        if out: pickle.dump(out, open(path + ".tmp", "wb")); os.replace(path + ".tmp", path)
def pack(key, fr):
    A = actions.ACTIONS[key]; n0, n = counts(A); cl = rec.Clip(); L = None
    for f in range(n0 + n):
        r = pickle.load(open(f"{CACHE}/{key}-{fr}-{f}.pkl", "rb")); L = len(r)
        for _, ox, oy, sh in r: cl.frame(type("o", (), dict(ox=ox, oy=oy, shapes=sh)), r[0][0])
    b = cl.pack(); head = json.dumps(dict(cols=cl.cols, fps=A["fps"], start=n0, loop=n, mouths=L, q=rec.Q)).encode(); raw = len(head).to_bytes(4, "little") + head + b; z = gzip.compress(raw, 9, mtime=0)
    os.makedirs(OUT, exist_ok=True); open(f"{OUT}/{key}-{fr}.bin", "wb").write(z); return f"{key}-{fr}: {n0 + n} frames x {L}, {len(cl.data)} shapes, {len(raw) // 1024} KB, {len(z) // 1024} KB packed"
if __name__ == "__main__":
    ks = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] != "all" else list(actions.ACTIONS); frs = sys.argv[2].split(",") if len(sys.argv) > 2 else list(actions.FRAMES); os.makedirs(CACHE, exist_ok=True); jobs = []
    for k in ks:
        for fr in frs: n = sum(counts(actions.ACTIONS[k])); jobs += [(k, fr, a, min(n, a + 6)) for a in range(0, n, 6) if any(not os.path.exists(f"{CACHE}/{k}-{fr}-{f}.pkl") for f in range(a, min(n, a + 6)))]
    t = time.time()
    with ProcessPoolExecutor(4) as ex:
        for i, _ in enumerate(ex.map(chunk, jobs)): print(f"\r{i + 1}/{len(jobs)} {time.time() - t:.0f}s", end="", flush=True)
    print()
    with ProcessPoolExecutor(4) as ex: [print(q, flush=True) for q in ex.map(pack, [k for k in ks for _ in frs], frs * len(ks))]
