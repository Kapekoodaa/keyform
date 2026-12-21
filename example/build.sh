#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 bundle.py
cat dashboard.js movie.js > run.cjs
if [ "${1:-}" = check ]; then
 node run.cjs check
 exit 0
fi
python3 sound.py
node run.cjs
ffmpeg -v error -y -i tempo-silent.mp4 -i tempo.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart Tempo.mp4
ffmpeg -v error -xerror -i Tempo.mp4 -f null -
