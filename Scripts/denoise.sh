#!/usr/bin/env bash
# Voice clean-up with FFmpeg only (no model downloads):
#   Scripts/denoise.sh in out [--strength light|medium|strong] [--voice]
#   light: afftdn nr 10 · medium: afftdn nr 18 + highpass 80 · strong: afftdn nr 28 + gate
#   --voice adds a gentle presence EQ + de-ess for speech. Video streams are copied untouched.
. "$(dirname "$0")/lib.sh"
IN="${1:-}"; OUT="${2:-}"; shift 2 || true
STRENGTH=medium; VOICE=0
while [ $# -gt 0 ]; do
  case "$1" in --strength) STRENGTH="$2"; shift 2 ;; --voice) VOICE=1; shift ;; *) die "unknown option $1" ;; esac
done
[ -n "$IN" ] && [ -n "$OUT" ] || die "usage: Scripts/denoise.sh in out [--strength light|medium|strong] [--voice]"
need_file "$IN"
case "$STRENGTH" in
  light)  AF="afftdn=nr=10:nf=-50" ;;
  medium) AF="highpass=f=80,afftdn=nr=18:nf=-45:tn=1" ;;
  strong) AF="highpass=f=90,afftdn=nr=28:nf=-40:tn=1,agate=threshold=0.02:ratio=2:attack=5:release=120" ;;
  *) die "strength must be light|medium|strong" ;;
esac
[ "$VOICE" -eq 1 ] && AF="$AF,equalizer=f=3000:t=q:w=1.2:g=2,deesser=i=0.4"
if ffprobe -v error -select_streams v -show_entries stream=index -of csv=p=0 "$IN" | grep -q .; then
  ffmpeg -v error -y -i "$IN" -map 0:v? -map 0:a -c:v copy -af "$AF" "${AAC_DELIVERY[@]}" -movflags +faststart "$OUT"
else
  ffmpeg -v error -y -i "$IN" -af "$AF" -ar 48000 "$OUT"
fi
info "denoised ($STRENGTH) -> $OUT"
