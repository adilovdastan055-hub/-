#!/usr/bin/env bash
# Реплики → work/s1v: обрезка тишины по краям, темп ×1.08 без смены тона, затем пословные таймкоды.
set -e
cd "$(dirname "$0")/../../.."
mkdir -p work/s1v
for f in projects/clean_city/s1/voice/*.mp3; do
  n=$(basename "$f" .mp3)
  ffmpeg -y -v error -i "$f" -af "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,atempo=1.08" "work/s1v/$n.wav"
done
python3 -m vedit transcribe --language ru work/s1v/*.wav
# концовка с логотипом
ffmpeg -y -v error -loop 1 -framerate 30 -t 3.2 -i projects/clean_city/s1/logo.jpg \
  -vf "scale=1000:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2-260:white,format=yuv420p" \
  -video_track_timescale 15360 -c:v libx264 -crf 16 input/generated/clean_city_logo_card.mp4
