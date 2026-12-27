"""Look at every frame: contact sheets per shot, and a list of frames that jump away from both neighbours. python3 check.py FRAMES OUT [shots]"""
import sys, os
import numpy as np, cv2
import film
d, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for n in [int(q) for q in sys.argv[3:]] or range(1, 39):
    a, b = film.f0(n), film.f0(n + 1) if n < 38 else 2037; S = [] if not all(os.path.exists(f"{d}/f{F:05d}.png") for F in range(a, b)) else [cv2.imread(f"{d}/f{F:05d}.png") for F in range(a, b)]
    if not S: print(n, "not finished"); continue
    s = [cv2.resize(i, (220, 391), interpolation=cv2.INTER_AREA) for i in S]; g = [cv2.GaussianBlur(i, (0, 0), 2).astype(np.float32) for i in s]
    hit = []
    for i in range(1, len(s) - 1):                             # a pop: both steps large, but the frames either side agree
        A, B, C_ = (np.abs(x - y).max(2) for x, y in ((g[i], g[i - 1]), (g[i], g[i + 1]), (g[i - 1], g[i + 1]))); m = (np.minimum(A, B) > 40) & (C_ < 14)
        if m.mean() > .0025: y, x = np.argwhere(m).mean(0); hit.append((i, f"shot {n} frame {i} (film {a + i}): {100 * m.mean():.1f}% of the picture blinks near x {x / 220:.2f} y {y / 391:.2f}"))
    for i, q in hit:
        if not any(abs(i - j) == 1 for j, _ in hit): print(q)      # a run of them is just something thin moving fast
    for i, im in enumerate(s): cv2.putText(im, str(i), (4, 16), 0, .5, (255, 255, 255), 2); cv2.putText(im, str(i), (4, 16), 0, .5, (0, 0, 0), 1)
    s = [cv2.resize(i, (160, 284), interpolation=cv2.INTER_AREA) for i in s]; c = 12; s += [s[0] * 0] * (-len(s) % c); R = [np.hstack(s[i:i + c]) for i in range(0, len(s), c)]
    for p in range(0, len(R), 6): cv2.imwrite(f"{out}/shot{n:02d}_{p // 6}.jpg", np.vstack(R[p:p + 6]), [1, 88])
