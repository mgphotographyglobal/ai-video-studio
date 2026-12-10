#!/usr/bin/env bash
# Check and render a HyperFrames project to Output/.
#
#   Scripts/render.sh <project-name|path> [--fps 30] [--quality draft|looks|delivery] [--format mp4|webm|mov|gif]
#
# Output size = the composition's data-width x data-height (1080p or 4K templates).
. "$(dirname "$0")/lib.sh"
P="${1:-}"; shift || true
FPS=30; Q=delivery; FMT=mp4
while [ $# -gt 0 ]; do
  case "$1" in
    --fps) FPS="$2"; shift 2 ;;
    --quality) Q="$2"; shift 2 ;;
    --format) FMT="$2"; shift 2 ;;
    *) die "unknown option $1" ;;
  esac
done
[ -n "$P" ] || die "usage: Scripts/render.sh <project>"
[ -d "$P" ] || P="$STUDIO_ROOT/Projects/$P"
[ -f "$P/index.html" ] || die "no index.html in $P"
NAME="$(basename "$P")"
W=$(grep -o 'data-width="[0-9]*"' "$P/index.html" | head -1 | grep -o '[0-9]*')
H=$(grep -o 'data-height="[0-9]*"' "$P/index.html" | head -1 | grep -o '[0-9]*')
OUT="$STUDIO_ROOT/Output/${NAME}_${W}x${H}_${FPS}fps.$FMT"
cd "$P"
info "check"
hyperframes check --json >/tmp/hf-check.json 2>/dev/null || true
python3 - <<'EOF' || die "check found errors — fix them first (see /tmp/hf-check.json)"
import json,sys
r=json.load(open('/tmp/hf-check.json'))
errs=[]
def walk(o):
    if isinstance(o,dict):
        if o.get('severity')=='error' and 'code' in o: errs.append(f"{o['code']}: {o.get('message','')[:160]}")
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(r); [print('  ',e) for e in errs]; sys.exit(1 if errs else 0)
EOF
info "render ${W}x${H} @ ${FPS}fps ($Q) -> $OUT"
hyperframes render --fps "$FPS" --quality "$Q" --format "$FMT" -o "$OUT" --quiet
[ "$FMT" = "mp4" ] && ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration -of default=nw=1 "$OUT"
info "done: $OUT"
