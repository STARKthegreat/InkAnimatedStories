#!/usr/bin/env bash
# Rebuild the film: sound, frames, checks, video. Needs ffmpeg and the packages in inked-kit/requirements.txt.
# usage: ./build.sh WORK_FOLDER      (about an hour and a half on 4 cores; frames already in WORK_FOLDER are kept)
set -euo pipefail
cd "$(dirname "$0")"; S="$PWD"; W="$(mkdir -p "${1:?give a work folder}" && cd "$1" && pwd)"; KIT="$S/../../inked-kit/inked.py"
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 src/audio_prep.py
python3 src/mix.py
python3 "$KIT" "$S/inked" render "$W/frames"
python3 "$KIT" "$S/inked" check "$W/frames" "$W/sheets"
python3 "$KIT" "$S/inked" join "$W/frames" "$W/kintu-and-nambi.mp4" --crf 21
echo "$W/kintu-and-nambi.mp4"
