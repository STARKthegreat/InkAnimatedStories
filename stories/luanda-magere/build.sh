#!/usr/bin/env bash
# Rebuild the video from source: render all frames on 4 processes, mix audio, encode.
# Needs: python3 (numpy, pillow), rsvg-convert (librsvg), ffmpeg. Audio inputs are committed in audio/.
set -euo pipefail
cd "$(dirname "$0")/src"
OUT=../frames_out; mkdir -p "$OUT" ../video
N=$(python3 -c "from shots import END; print(int(round(END*30)))")
# paint the sets once, then let the four renderers share them
rm -f cache/v5_*.png; python3 -c "import os; os.environ['CEL_CACHE']='1'; import sets; [sets.flat(n) for n in ('battle','village','night','hut','river','ground')]"
export CEL_CACHE=1
pids=()
for k in 0 1 2 3; do python3 render.py frames "$OUT" $((k*N/4)) $(((k+1)*N/4)) & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
python3 mix.py
ffmpeg -v error -y -framerate 30 -i "$OUT/f%05d.png" -i ../audio/final_mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart ../video/luanda-magere_master.mp4
ffmpeg -v error -y -i ../video/luanda-magere_master.mp4 -c:v libx264 -crf 23 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart ../video/luanda-magere_v6_share.mp4
echo "done: video/luanda-magere_v6_share.mp4"
