#!/usr/bin/env bash
# Mix the original score under the render (VO + SFX), duck it under the voice, normalise to
# -14 LUFS / -1.5 dBTP, and encode a ≤20 MB delivery MP4 (two-pass H.264 High, AAC 48k 192k).
# Usage: tools/finish.sh <render-raw.mp4> <out.mp4>
set -euo pipefail
RAW=${1:?raw render}; OUT=${2:?output}
DIR=$(cd "$(dirname "$0")/.." && pwd)
MUSIC="$DIR/assets/audio/music.wav"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
MIX="[0:a]aresample=48000,asplit=2[main][key];[1:a]aresample=48000,volume=-17dB[m];[m][key]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=350:makeup=1[md];[main][md]amix=inputs=2:normalize=0:duration=first[mix]"
# pass 1: measure the mix
J=$(ffmpeg -hide_banner -nostats -i "$RAW" -i "$MUSIC" -filter_complex "$MIX;[mix]loudnorm=I=-14:TP=-2.3:LRA=11:print_format=json[o]" -map "[o]" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$J" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
LN="loudnorm=I=-14:TP=-2.3:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
ffmpeg -hide_banner -y -i "$RAW" -i "$MUSIC" -filter_complex "$MIX;[mix]$LN,aresample=48000[o]" -map "[o]" -c:a pcm_s16le "$TMP/mix.wav"
# two-pass video, ~2200 kb/s → ~18.5 MB for 68 s
cd "$TMP"
ffmpeg -hide_banner -y -i "$RAW" -map 0:v -c:v libx264 -preset slow -profile:v high -pix_fmt yuv420p -b:v 2000k -r 30 -pass 1 -an -f mp4 /dev/null
ffmpeg -hide_banner -y -i "$RAW" -i "$TMP/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -profile:v high -pix_fmt yuv420p -b:v 2000k -r 30 -pass 2 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
echo "done: $OUT"
