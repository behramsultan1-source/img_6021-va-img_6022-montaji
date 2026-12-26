#!/usr/bin/env bash
# Rebuilds both videos from input/ into output/. Needs ffmpeg, python3, numpy, Pillow.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build output
[ -f fonts/GreatVibes-Regular.ttf ] || scripts/get_fonts.sh
python3 scripts/music.py build/music.wav 18.8
python3 scripts/rain.py build/rain.wav 18.8
python3 scripts/compose.py build/raw.mp4 build/music.wav
ffmpeg -v error -y -i build/raw.mp4 -c:v libx264 -preset slow -crf 21 -maxrate 14M -bufsize 28M \
  -pix_fmt yuv420p -c:a copy -movflags +faststart output/turk_choy_reel.mp4
ffmpeg -v error -y -i output/turk_choy_reel.mp4 -i build/rain.wav -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 192k -shortest -movflags +faststart output/turk_choy_reel_musiqasiz.mp4
echo "Tayyor: output/"
