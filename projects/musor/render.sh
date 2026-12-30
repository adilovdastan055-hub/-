#!/bin/bash
# визуальная дорожка: 4 потока → work/vis.mp4
cd "$(dirname "$0")/../.."; N=2400; K=4; mkdir -p work/ch; rm -f work/ch/*
for i in $(seq 0 $((K-1))); do node projects/musor/render.mjs chunk $((N*i/K)) $((N*(i+1)/K)) work/ch/$i.mp4 work/base.mp4 & done; wait
for i in $(seq 0 $((K-1))); do echo "file '$PWD/work/ch/$i.mp4'"; done > work/ch/l.txt
ffmpeg -v error -y -f concat -safe 0 -i work/ch/l.txt -c copy work/vis.mp4; ffprobe -v error -show_entries format=duration -of csv work/vis.mp4
python3 projects/musor/check_sync.py work/vis.mp4
