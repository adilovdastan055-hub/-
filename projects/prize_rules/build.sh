#!/usr/bin/env bash
# Полная сборка: кадры 60 fps → звуки → output/${OUT:-prize_rules_37s}.mp4
set -euo pipefail
cd "$(dirname "$0")"; W=../../work/prize_rules; rm -rf "$W"; mkdir -p "$W" ../../output
node render.mjs 60 "$W"
python3 sfx.py "$W/sfx.json" "$W/sfx.wav"
ffmpeg -v error -y -framerate 60 -i "$W/f_%05d.jpg" -i "$W/sfx.wav" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -af "volume=${GAIN:-2.5}dB,alimiter=limit=0.72:level=false" -c:v libx264 -preset medium -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -ar 48000 -b:a 256k -movflags +faststart -shortest ../../output/${OUT:-prize_rules_37s}.mp4
