#!/usr/bin/env bash
# Rebuild the inked film from source: render 2,970 frames on 4 processes, mix the sound, join, make the share copy.
# Needs: python3 (numpy, scipy, numba, opencv, pillow: see inked-kit/README.md) and ffmpeg. About an hour and a half on 4 cores.
set -euo pipefail
cd "$(dirname "$0")/../.."
S=stories/marathon-1904; OUT="${1:-$S/shots_out}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
mkdir -p "$OUT"
python3 inked-kit/inked.py $S/inked render "$OUT" --workers 4
python3 $S/inked/mix.py
python3 inked-kit/inked.py $S/inked join "$OUT" $S/video/marathon-1904_master.mp4 --crf 18
ffmpeg -v error -y -i $S/video/marathon-1904_master.mp4 -c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart $S/video/marathon-1904_inked_share.mp4
