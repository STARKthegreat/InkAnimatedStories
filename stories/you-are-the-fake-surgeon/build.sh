#!/usr/bin/env bash
# Rebuild the film from source: render 2,973 frames on 4 processes, mix the sound, join, make the share copy.
# Needs: python3 (numpy, scipy, numba, opencv, pillow: see inked-kit/README.md) and ffmpeg. About an hour and three quarters on 4 cores. Reuses the drawings in stories/the-fake-surgeon.
set -euo pipefail
cd "$(dirname "$0")/../.."
S=stories/you-are-the-fake-surgeon; OUT="${1:-$S/shots_out}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
mkdir -p "$OUT" $S/video
python3 inked-kit/inked.py $S/inked render "$OUT" --workers 4
python3 $S/audio/mix.py
python3 inked-kit/inked.py $S/inked join "$OUT" $S/video/you-are-the-fake-surgeon_master.mp4 --crf 18
ffmpeg -v error -y -i $S/video/you-are-the-fake-surgeon_master.mp4 -i $S/audio/final_mix.wav -map 0:v -map 1:a -c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -c:a aac -aac_tns 0 -b:a 192k -movflags +faststart $S/video/you-are-the-fake-surgeon_share.mp4
