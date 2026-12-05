#!/bin/bash
# Mix voices (at cue times matching VO[] in render.py) over music, with ducking, and mux.
set -e
cd "$(dirname "$0")/.."
SILENT=${1:-teaser_silent.mp4}; OUT=${2:-FILFOUL_TEASER_v01.mp4}
V=assets/vo
ffmpeg -y -loglevel error -i "$SILENT" -i assets/music.wav \
 -i $V/01_narrator.mp3 -i $V/02_filfoul.mp3 -i $V/03_lulu.mp3 -i $V/04_bunduq.mp3 -i $V/05_zaqzouq.mp3 -i $V/06_slogan.mp3 \
 -filter_complex "\
[2]adelay=800|800[a1];[3]adelay=7000|7000[a2];[4]adelay=12000|12000[a3];\
[5]adelay=17000|17000[a4];[6]adelay=22300|22300[a5];[7]adelay=30000|30000[a6];\
[a1][a2][a3][a4][a5][a6]amix=inputs=6:normalize=0,volume=1.6,aformat=channel_layouts=stereo,apad=whole_dur=38.5[vo];\
[vo]asplit[vo1][vo2];\
[1]volume=0.55[mus];[mus][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[duck];\
[duck][vo2]amix=inputs=2:normalize=0,alimiter=limit=0.95[aout]" \
 -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k -shortest "$OUT"
echo "built $OUT"
