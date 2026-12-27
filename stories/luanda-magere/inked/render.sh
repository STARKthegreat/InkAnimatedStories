#!/bin/bash
# render.sh OUT [first last] [workers]: render film frames that are not there yet, about 30 at a time, cut by cut
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
python3 - "${2:-0}" "${3:-2037}" <<'P' | xargs -P "${4:-4}" -L1 sh -c 'python3 film.py frames "$0" $1 $2 || echo "failed $1 $2"' "$1"
import sys, film
a, b = int(sys.argv[1]), int(sys.argv[2]); e = [film.f0(n) for n in range(1, 39)] + [2037]
for x, y in zip(e, e[1:]):
    m = max(1, round((y - x) / 30))
    for i in range(m):
        p, q = x + (y - x) * i // m, x + (y - x) * (i + 1) // m
        if q > a and p < b: print(max(p, a), min(q, b))
P
