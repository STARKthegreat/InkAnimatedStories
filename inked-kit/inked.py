#!/usr/bin/env python3
"""inked.py: make a film in the inked look. README.md says how.

  python3 inked-kit/inked.py new NAME                        copy the starter story to stories/NAME/inked, and a blank script to stories/NAME/docs
  python3 inked-kit/inked.py script FILE [--voice]           is the script ready to record? --voice prints only the words to read
  python3 inked-kit/inked.py shapes [WORD]                   body and head shapes a person can use
  python3 inked-kit/inked.py STORY person LOOK OUT.png       one character from four sides, with six faces
  python3 inked-kit/inked.py STORY shot N OUT [--every 6 | --at 0,10,30] [--fine]   test frames of one shot
  python3 inked-kit/inked.py STORY render OUT [--shots 3,4] [--workers 4]           every frame that is not in OUT yet
  python3 inked-kit/inked.py STORY check FRAMES OUT [--shots 3,4]    contact sheets, and frames that blink
  python3 inked-kit/inked.py STORY hands [--shots 3,4]       wrists bent too far, arms folded shut, hands that snap
  python3 inked-kit/inked.py STORY join FRAMES OUT.mp4 [--crf 18]    captions and sound
  python3 inked-kit/inked.py same FRAMES_A FRAMES_B          are two sets of frames the same picture?

STORY is the folder that holds story.py."""
import sys, os, argparse, glob, math, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ONE = dict(OMP_NUM_THREADS="1", NUMBA_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")

def load(folder):
    """Read a story: its cast, sets and shots register themselves with the kit."""
    if not os.path.exists(os.path.join(folder, "story.py")): sys.exit(f"no story.py in {folder}")
    sys.path.insert(0, os.path.abspath(folder)); import cv2, inkedkit; cv2.setNumThreads(1); import story  # noqa
    from inkedkit import film
    miss = [n for n in film.shots() if n not in film.SHOT]
    if miss: print("no drawing yet for shots", *miss)
    return film
def picked(film, a): return [int(q) for q in a.shots.split(",")] if a.shots else [n for n in film.shots() if n in film.SHOT]
def save(path, im): import cv2; d, b = os.path.split(path); t = os.path.join(d, f".{os.getpid()}-{b}"); cv2.imwrite(t, im, [cv2.IMWRITE_PNG_COMPRESSION, 2]); os.replace(t, path)
def spread(a, jobs):
    """Run this file once per job, a few at a time. Returns what each one printed; stops the program if one fails."""
    def go(j): return subprocess.run([sys.executable, os.path.abspath(__file__), a.story, *map(str, j)], env=dict(os.environ, **ONE), text=True, stdout=subprocess.PIPE)
    with ThreadPoolExecutor(a.workers) as ex: r = list(ex.map(go, jobs))
    bad = [j for j, q in zip(jobs, r) if q.returncode]
    if bad: sys.exit("failed: " + "; ".join(" ".join(map(str, j)) for j in bad))
    return [q.stdout for q in r]

def new(a):
    to = os.path.join(HERE, "..", "stories", a.name)
    if os.path.exists(os.path.join(to, "inked")): sys.exit(f"stories/{a.name}/inked is already there")
    shutil.copytree(os.path.join(HERE, "starter"), os.path.join(to, "inked"), ignore=shutil.ignore_patterns("__pycache__", "sample*")); doc = os.path.join(to, "docs", "script.txt"); os.makedirs(os.path.dirname(doc), exist_ok=True)
    if not os.path.exists(doc): shutil.copy(os.path.join(HERE, "script-template.txt"), doc)
    print(f"stories/{a.name}/inked is ready. Write stories/{a.name}/docs/script.txt first (SCRIPTING.md says how), then story.py.")
def script(a):
    from inkedkit import script as s; text = open(a.file, encoding="utf-8").read()
    if a.voice: print(s.voice(s.read(text).get("SCRIPT", ""))); return
    bad, look = s.check(text); print(*look, *("FIX  " + b for b in bad), sep="\n"); print("not ready to record" if bad else "ready for a person to read"); sys.exit(bool(bad))
def shapes(a):
    r = os.path.join(HERE, "inkedkit", "data", "makehuman", "targets"); print(*sorted(os.path.relpath(p, r)[:-10] for p in glob.glob(r + "/**/*.gz", recursive=True) if a.word in p), sep="\n")
def person(a):
    import numpy as np, cv2; F = load(a.story); from inkedkit.sheet import sheet; cv2.imwrite(a.out, sheet(a.look)); print(a.out)
def shot(a):
    F = load(a.story); x, y = F.span(a.n); os.makedirs(a.out, exist_ok=True)
    for f in ([int(q) for q in a.at.split(",")] if a.at else range(0, y - x, a.every)): save(f"{a.out}/s{a.n:02d}_{f:03d}.png", F.finish(F.render_shot(a.n, f, 2 if a.fine else 1), f))
def frames(a):
    F = load(a.story); os.makedirs(a.out, exist_ok=True)
    for f in range(a.first, a.last):
        p = f"{a.out}/f{f:05d}.png"
        if not os.path.exists(p): save(p, F.film_frame(f))
def render(a):
    F = load(a.story); jobs = []
    for n in picked(F, a):                                      # about a second at a time, never across a cut
        x, y = F.span(n); m = max(1, round((y - x) / 30)); e = [x + (y - x) * i // m for i in range(m + 1)]; jobs += [("frames", a.out, p, q) for p, q in zip(e, e[1:]) if any(not os.path.exists(f"{a.out}/f{f:05d}.png") for f in range(p, q))]
    if jobs: x, y = jobs[0][2:]; spread(a, [("frames", a.out, x, x + 1)]); spread(a, jobs)      # the first frame alone, so the compiled parts are cached once
    print("rendered", a.out)
def check(a):
    import numpy as np, cv2; F = load(a.story); os.makedirs(a.out, exist_ok=True); d = a.frames
    for n in picked(F, a):
        x, y = F.span(n); P = [f"{d}/f{f:05d}.png" for f in range(x, y)]
        if not all(map(os.path.exists, P)): print("shot", n, "is not finished"); continue
        s = [cv2.resize(cv2.imread(p), (220, 391), interpolation=cv2.INTER_AREA) for p in P]; g = [cv2.GaussianBlur(i, (0, 0), 2).astype(np.float32) for i in s]; hit = {}
        for i in range(1, len(s) - 1):                          # a blink: both steps large, but the frames either side agree
            A, B, D = (np.abs(p - q).max(2) for p, q in ((g[i], g[i - 1]), (g[i], g[i + 1]), (g[i - 1], g[i + 1]))); m = (np.minimum(A, B) > 40) & (D < 14)
            if m.mean() > .0025: v, u = np.argwhere(m).mean(0); hit[i] = f"shot {n} frame {i} (film {x + i}): {100 * m.mean():.1f}% of the picture blinks near x {u / 220:.2f} y {v / 391:.2f}"
        for i, q in hit.items():
            if i - 1 not in hit and i + 1 not in hit: print(q)  # a run of them is only something thin moving fast
        for i, im in enumerate(s): cv2.putText(im, str(i), (4, 16), 0, .5, (255, 255, 255), 2); cv2.putText(im, str(i), (4, 16), 0, .5, (0, 0, 0), 1)
        s = [cv2.resize(i, (160, 284), interpolation=cv2.INTER_AREA) for i in s]; c = 12; s += [s[0] * 0] * (-len(s) % c); R = [np.hstack(s[i:i + c]) for i in range(0, len(s), c)]
        for p in range(0, len(R), 6): cv2.imwrite(f"{a.out}/shot{n:02d}_{p // 6}.jpg", np.vstack(R[p:p + 6]), [1, 88])
def hands(a):
    F = load(a.story); print(*(q.rstrip() for q in spread(a, [("hands1", n) for n in picked(F, a)])), sep="\n")
def hands1(a):
    import numpy as np; F = load(a.story); from inkedkit import mh; n = a.n; x, y = F.span(n); N = y - x; P = []; T = []; bent, shut = {}, {}; solve = mh.Pose.solve
    def spy(s): r = solve(s); P.append(s); return r
    mh.Pose.solve = spy; deg = lambda R: math.degrees(math.acos(max(-1, min(1, (np.trace(R) - 1) / 2))))
    for f in range(N):
        P.clear(); F.SHOT[n](f / F.FPS, dict(skirts={}, last=None)); row = []
        for i, p in enumerate(P):
            for S in "LR":
                h = p.b.head; u = mh.nrm(h["wrist." + S] - h["lowerarm01." + S]); b = math.degrees(math.acos(max(-1, min(1, np.dot(p.Rg["lowerarm01." + S] @ u, p.Rg["wrist." + S] @ u)))))
                if b > 70: bent[i, S] = max(bent.get((i, S), 0), round(b))
                d = np.linalg.norm(p.P["wrist." + S] - p.P["upperarm01." + S]); full = np.linalg.norm(h["lowerarm01." + S] - h["upperarm01." + S]) + np.linalg.norm(h["wrist." + S] - h["lowerarm01." + S])
                if d < .3 * full: shut[i, S] = shut.get((i, S), 0) + 1
                row.append((p.P["wrist." + S].copy(), p.Rg["wrist." + S].copy(), p.P["lowerarm01." + S].copy()))
        T.append(row)
    out = []
    for i in range(min(map(len, T))):
        turn = [deg(T[f + 1][i][1].T @ T[f][i][1]) for f in range(N - 1)]; move = [np.linalg.norm(T[f + 1][i][0] - T[f][i][0]) for f in range(N - 1)]; elb = [np.linalg.norm(T[f + 1][i][2] - T[f][i][2]) for f in range(N - 1)]
        for f in range(1, N - 2):
            for name, q, lim in (("turns", turn, 24), ("jumps", move, 1.6), ("elbow jumps", elb, .8)):
                if q[f] > lim and q[f] > 2.6 * max(q[f - 1], q[f + 1], 1e-3): out.append(f"figure {i // 2} hand {'LR'[i % 2]} {name} at frame {f} ({q[f]:.0f})")
    print("shot", n, "bent:", bent or "none", "| folded shut (frames):", shut or "none", "| snaps:", "; ".join(out) or "none")
def join(a):
    from PIL import Image; F = load(a.story); from inkedkit import captions; ch = captions.chunks(); x, y = 0, F.end(); S = F.STORY; gone = [f for f in range(x, y) if not os.path.exists(f"{a.frames}/f{f:05d}.png")]
    if gone: sys.exit(f"{len(gone)} frames are missing, the first is {gone[0]}")
    def one(f): return captions.burn(Image.open(f"{a.frames}/f{f:05d}.png").convert("RGB"), f / F.FPS, ch, S.captions[F.cut_of(f) - 1]).tobytes()
    snd = ["-i", S.sound] if S.sound else []; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{F.W}x{F.H}", "-r", str(F.FPS), "-i", "-", *snd, "-t", str(y / F.FPS), "-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium", "-pix_fmt", "yuv420p", *(["-c:a", "aac", "-b:a", "192k"] if snd else []), "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(a.workers) as ex:
        for i in range(x, y, 32):
            for b in ex.map(one, range(i, min(y, i + 32))): p.stdin.write(b)
    p.stdin.close(); r = p.wait(); print(a.out if not r else "ffmpeg failed"); sys.exit(r)
def same(a):
    import numpy as np, cv2; A, B = ({os.path.basename(p) for p in glob.glob(d + "/*.png")} for d in (a.a, a.b)); both = sorted(A & B); off = 0
    for n in both:
        d = np.abs(cv2.imread(f"{a.a}/{n}").astype(int) - cv2.imread(f"{a.b}/{n}")).max(2)
        if d.max(): off += 1; print(f"{n}: {100 * (d > 0).mean():.3f}% of pixels differ, by {d.max()} of 255 at most")
    print(f"{len(both)} frames compared, {len(both) - off} the same in every pixel" + (f"; {len(A ^ B)} are in only one folder" if A ^ B else "")); sys.exit(bool(off or not both))

def main():
    v = sys.argv[1:]
    if not v or v[0] in ("-h", "--help"): print(__doc__); return
    free = v[0] in ("new", "script", "shapes", "same"); p = argparse.ArgumentParser(prog="inked.py"); p.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    if not free: p.add_argument("story")
    s = p.add_subparsers(dest="do", required=True)
    def cmd(name, *args, **opts):
        q = s.add_parser(name); q.set_defaults(go=globals()[name]); q.add_argument("--workers", type=int, default=argparse.SUPPRESS)
        for x in args: q.add_argument(x, **({"type": int} if x in ("n", "first", "last") else {}))
        for x, d in opts.items(): q.add_argument("--" + x, default=d, **({"action": "store_true"} if d is False else {"type": type(d)} if isinstance(d, int) else {}))
    if free: cmd("new", "name"); cmd("script", "file", voice=False); cmd("same", "a", "b"); cmd("shapes"); s.choices["shapes"].add_argument("word", nargs="?", default="")
    else: cmd("person", "look", "out"); cmd("shot", "n", "out", every=6, at="", fine=False); cmd("render", "out", shots=""); cmd("frames", "out", "first", "last"); cmd("check", "frames", "out", shots=""); cmd("hands", shots=""); cmd("hands1", "n"); cmd("join", "frames", "out", crf=18)
    a = p.parse_args(v); a.go(a)
if __name__ == "__main__": main()
