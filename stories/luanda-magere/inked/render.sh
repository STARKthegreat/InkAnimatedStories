#!/bin/bash
# render.sh SHOT FRAMES OUTDIR : full-size frames on 4 cores (each process takes one run of neighbouring frames)
cd "$(dirname "$0")"; n=$2; q=$(((n+3)/4)); mkdir -p "$3"
for i in 0 1 2 3; do a=$((i*q)); b=$((a+q)); [ $b -gt $n ] && b=$n; python3 shots.py $1 "$3" $a $b 2 & done; wait
