#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
python3 inked/render.py
python3 inked/check.py
