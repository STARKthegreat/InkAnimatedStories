#!/usr/bin/env python3
"""check_hands.py [shots]: measures every arm in every frame. Lists wrists bent past 70 degrees, arms folded shut
(hand nearly at the shoulder), and hands or elbows that turn or jump far more in one frame than in the next ones."""
import sys, math
import numpy as np
import film, mh
film.load()

P = []; _solve = mh.Pose.solve
def solve(s): r = _solve(s); P.append(s); return r
mh.Pose.solve = solve
deg = lambda R: math.degrees(math.acos(max(-1, min(1, (np.trace(R) - 1) / 2))))

for n in map(int, sys.argv[1:] or range(1, 39)):
    N = (film.f0(n + 1) if n < 38 else 2037) - film.f0(n); T = []; bent = {}; shut = {}
    for f in range(N):
        P.clear(); film.SHOT[n](f / film.FPS, dict(skirts={}, last=None)); row = []
        for i, p in enumerate(P):
            for S in "LR":
                h = p.b.head; u = mh.nrm(h["wrist." + S] - h["lowerarm01." + S]); a = math.degrees(math.acos(max(-1, min(1, np.dot(p.Rg["lowerarm01." + S] @ u, p.Rg["wrist." + S] @ u)))))
                if a > 70: bent[i, S] = max(bent.get((i, S), 0), round(a))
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
    print("shot", n, "bent:", bent or "none", "| folded shut (frames):", shut or "none", "| snaps:", "; ".join(out) or "none", flush=True)
