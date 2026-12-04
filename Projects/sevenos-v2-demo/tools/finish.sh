#!/usr/bin/env bash
# render-raw (SFX only) -> + VO (at 2.4 s) + music bed with sidechain ducking -> reels export (two-pass -14 LUFS) -> QA
set -euo pipefail
cd "$(dirname "$0")/.."; R=../..; O=$R/Output/sevenos-v2-demo
bash $R/Scripts/mix-audio.sh "$O/render-raw.mp4" "$O/mixed.mp4" --music work/music.wav --music-vol 0.5 \
  --voice work/vo-seg.wav --voice-delay 2.4 --keep-original 1.0
"$R/.venv/bin/python" $R/Scripts/export.py "$O/mixed.mp4" "$O/sevenos-gallery-v2-demo-1080x1920.mp4" --preset reels
"$R/.venv/bin/python" $R/Scripts/qa.py "$O/sevenos-gallery-v2-demo-1080x1920.mp4" --preset reels --ref "$O/render-raw.mp4" \
  --subs work/captions-video.srt --sub-font $R/Fonts/Inter-Variable.ttf --sub-size 48 --sub-width 784 \
  --max-mb 20 --sheet "$O/contact-sheet.jpg" --json "$O/qa.json"
