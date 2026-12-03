#!/usr/bin/env bash
# Colour grading with FFmpeg looks or a .cube LUT.
#
#   Scripts/grade.sh <in> <out.mp4> --look NAME [--strength 0..1] [--compare]
#   Scripts/grade.sh <in> <out.mp4> --lut Assets/luts/MyLook.cube
#
# Looks: natural | cinematic | teal-orange | warm-wedding | bright-airy | moody | bw | navy-brand
# --compare also writes <out>.compare.jpg (before | after, middle frame)
# Images (jpg/png) work too: output an image path instead of .mp4.
. "$(dirname "$0")/lib.sh"

IN="${1:-}"; OUT="${2:-}"; shift 2 || true
LOOK=""; LUT=""; STRENGTH="1"; COMPARE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --look) LOOK="$2"; shift 2 ;;
    --lut) LUT="$2"; shift 2 ;;
    --strength) STRENGTH="$2"; shift 2 ;;
    --compare) COMPARE=1; shift ;;
    *) die "unknown option $1" ;;
  esac
done
[ -n "$IN" ] && [ -n "$OUT" ] || die "usage: Scripts/grade.sh in out --look cinematic|--lut file.cube"
need_file "$IN"

case "$LOOK" in
  natural)      F="eq=contrast=1.05:saturation=1.08:gamma=1.0,unsharp=5:5:0.4" ;;
  cinematic)    F="curves=master='0/0.04 0.25/0.20 0.5/0.5 0.75/0.80 1/0.96',colorbalance=rs=-0.06:gs=0:bs=0.08:rh=0.06:gh=0.02:bh=-0.06,eq=saturation=0.9,vignette=PI/5" ;;
  teal-orange)  F="colorbalance=rs=-0.12:gs=-0.02:bs=0.12:rm=0.04:bm=-0.04:rh=0.10:gh=0.03:bh=-0.10,eq=contrast=1.08:saturation=1.12" ;;
  warm-wedding) F="colortemperature=temperature=5200:mix=0.6,curves=master='0/0.05 0.5/0.53 1/0.97',eq=saturation=1.06:contrast=1.03,vignette=PI/6" ;;
  bright-airy)  F="curves=master='0/0.08 0.5/0.58 1/1',eq=saturation=0.92:brightness=0.02,colorbalance=bs=0.03:bh=0.02" ;;
  moody)        F="curves=master='0/0 0.3/0.22 0.7/0.70 1/0.90',eq=saturation=0.78:contrast=1.1,colorbalance=bs=0.06:bm=0.03,vignette=PI/4" ;;
  bw)           F="hue=s=0,curves=master='0/0.02 0.25/0.2 0.75/0.8 1/0.98',eq=contrast=1.1" ;;
  navy-brand)   F="colorbalance=bs=0.10:gs=0.02:bm=0.05:rh=-0.02,eq=contrast=1.06:saturation=1.05,curves=b='0/0.06 1/1'" ;;
  "")           [ -n "$LUT" ] || die "pass --look or --lut"; need_file "$LUT"; F="lut3d=file='$LUT'" ;;
  *)            die "unknown look: $LOOK" ;;
esac

# Blend with the original for partial strength
if [ "$STRENGTH" != "1" ]; then
  VF="split[a][b];[b]$F[g];[a][g]blend=all_mode=normal:all_opacity=$STRENGTH,format=yuv420p"
else
  VF="$F,format=yuv420p"
fi

case "${OUT,,}" in
  *.jpg|*.jpeg|*.png) ffmpeg -v error -y -i "$IN" -vf "$VF" -frames:v 1 "$OUT" ;;
  *) audio=(-an); has_audio "$IN" && audio=(-c:a copy)
     ffmpeg -v error -y -i "$IN" -vf "$VF" "${X264_DELIVERY[@]}" "${audio[@]}" "$OUT" ;;
esac
info "graded -> $OUT"

if [ "$COMPARE" -eq 1 ]; then
  T=0; case "${IN,,}" in *.jpg|*.jpeg|*.png) ;; *) T=$(python3 -c "print(float('$(media_duration "$IN")')/2)") ;; esac
  ffmpeg -v error -y -ss "$T" -i "$IN" -ss "$T" -i "$OUT" -filter_complex \
    "[0:v]scale=-2:720,drawtext=text='BEFORE':x=20:y=20:fontsize=36:fontcolor=white:box=1:boxcolor=black@0.5[a];[1:v]scale=-2:720,drawtext=text='AFTER $LOOK':x=20:y=20:fontsize=36:fontcolor=white:box=1:boxcolor=black@0.5[b];[a][b]hstack" \
    -frames:v 1 "${OUT%.*}.compare.jpg"
  info "comparison -> ${OUT%.*}.compare.jpg"
fi
