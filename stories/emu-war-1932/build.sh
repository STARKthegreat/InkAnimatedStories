#!/usr/bin/env bash
# Rebuild the video from source: render 22 shots on 4 processes, mix audio, join, mux.
# Needs: python3 (numpy, pillow), ffmpeg. Drawing uses the pure-Python rig; no rsvg-convert is called by this build.
set -euo pipefail
cd "$(dirname "$0")/src"
OUT=../shots_out
mkdir -p "$OUT" ../video
export CEL_CACHE="${CEL_CACHE:-0}"
SHOT_GROUPS=$(python3 -c "
from shots import SHOTS
d=sorted([(s.t1-s.t0,i) for i,s in enumerate(SHOTS)],reverse=True); g=[[0,[]] for _ in range(4)]
for dur,i in d:
    m=min(g,key=lambda x:x[0]); m[0]+=dur; m[1].append(i)
print('\n'.join(' '.join(map(str,sorted(x[1]))) for x in g))")
pids=()
while read -r ids; do python3 render.py "$OUT" $ids & pids+=($!); done <<< "$SHOT_GROUPS"
for p in "${pids[@]}"; do wait "$p"; done
python3 mix.py
N=$(python3 -c "from shots import SHOTS; print(len(SHOTS))")
for i in $(seq -w 1 "$N"); do echo "file 'shot$i.mp4'"; done > "$OUT/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$OUT/list.txt" -c copy "$OUT/video_only.mp4"
ffmpeg -v error -y -i "$OUT/video_only.mp4" -i ../audio/final_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  -shortest -movflags +faststart ../video/emu-war-1932_master.mp4
echo "master: video/emu-war-1932_master.mp4 (CRF 17, ~700 MB; make a share copy with:"
echo "  ffmpeg -i video/emu-war-1932_master.mp4 -c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart video/share.mp4)"
