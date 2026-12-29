#!/usr/bin/env bash
# Rebuild v3 (the inked film): draw the missing frames, then add captions and sound.
# Needs: python3 with inked-kit/requirements.txt, and ffmpeg.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
KIT="$HERE/../../../inked-kit/inked.py"
FRAMES="$HERE/shots_out"
OUT="$HERE/../video"
python3 "$KIT" "$HERE" render "$FRAMES" --workers "${WORKERS:-4}"
python3 "$KIT" "$HERE" join "$FRAMES" "$OUT/the-emu-war-1932_v3_inked_master.mp4" --crf 18
echo "master: $OUT/the-emu-war-1932_v3_inked_master.mp4"
