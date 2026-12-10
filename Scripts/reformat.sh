#!/usr/bin/env bash
# Convert any video to portrait / landscape / square / 4:5 at Full HD or 4K.
#
#   Scripts/reformat.sh <in> <out.mp4> --aspect 9:16|16:9|1:1|4:5 [--res 1080|4k] [--fit blur|crop|pad] [--fps 30]
#
#   --fit blur  (default) whole picture, blurred copy fills the empty bars — best for reels
#   --fit crop  fill the frame, centre crop
#   --fit pad   whole picture on brand navy bars
. "$(dirname "$0")/lib.sh"
IN="${1:-}"; OUT="${2:-}"; shift 2 || true
ASPECT="9:16"; RES="1080"; FIT="blur"; FPS=""
while [ $# -gt 0 ]; do
  case "$1" in
    --aspect) ASPECT="$2"; shift 2 ;;
    --res) RES="$2"; shift 2 ;;
    --fit) FIT="$2"; shift 2 ;;
    --fps) FPS="$2"; shift 2 ;;
    *) die "unknown option $1" ;;
  esac
done
[ -n "$IN" ] && [ -n "$OUT" ] || die "usage: Scripts/reformat.sh in out --aspect 9:16 --res 1080|4k"
need_file "$IN"
case "$ASPECT" in
  9:16) W=1080; H=1920 ;; 16:9) W=1920; H=1080 ;; 1:1) W=1080; H=1080 ;; 4:5) W=1080; H=1350 ;;
  *) die "aspect must be 9:16, 16:9, 1:1 or 4:5" ;;
esac
case "${RES,,}" in 1080|fhd|1080p) ;; 4k|uhd|2160) W=$((W*2)); H=$((H*2)) ;; *) die "res must be 1080 or 4k" ;; esac
case "$FIT" in
  crop) VF="scale=$W:$H:force_original_aspect_ratio=increase:flags=lanczos,crop=$W:$H,setsar=1" ;;
  pad)  VF="scale=$W:$H:force_original_aspect_ratio=decrease:flags=lanczos,pad=$W:$H:(ow-iw)/2:(oh-ih)/2:color=${BRAND_NAVY},setsar=1" ;;
  blur) VF="split[a][b];[a]scale=$((W/4)):$((H/4)):force_original_aspect_ratio=increase,crop=$((W/4)):$((H/4)),boxblur=12:2,scale=$W:$H,eq=brightness=-0.08[bg];[b]scale=$W:$H:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1" ;;
  *) die "fit must be blur, crop or pad" ;;
esac
[ -n "$FPS" ] && VF="$VF,fps=$FPS"
audio=(-an); has_audio "$IN" && audio=("${AAC_DELIVERY[@]}")
X=("${X264_DELIVERY[@]}"); [ "$W" -ge 2160 ] || [ "$H" -ge 2160 ] && X+=(-level:v 5.1)
ffmpeg -v error -y -i "$IN" -filter_complex "$VF" "${X[@]}" "${audio[@]}" "$OUT"
info "$(media_size "$OUT") $ASPECT ($FIT) -> $OUT"
