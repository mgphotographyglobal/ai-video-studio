#!/usr/bin/env bash
# Background music + voice-over mixing, with automatic ducking and loudness normalisation.
#
#   Scripts/mix-audio.sh <video> <out.mp4> [--music Music/track.mp3] [--voice vo.wav]
#        [--music-vol 0.6] [--voice-delay 0.5] [--keep-original 0.0..1.0] [--music-start 0]
#        [--lufs -14] [--no-duck]
#
# - Music is trimmed to the video, faded in (1 s) and out (2 s).
# - With a voice-over the music ducks under the voice automatically (sidechain).
# - Final mix is normalised to -14 LUFS / -1.5 dBTP (Instagram / YouTube target).
# Use only music you own or have a licence for (see Music/README.md).
. "$(dirname "$0")/lib.sh"
IN="${1:-}"; OUT="${2:-}"; shift 2 || true
MUSIC=""; VOICE=""; MVOL="0.6"; VDELAY="0"; KEEP="0"; MSTART="0"; LUFS="-14"; DUCK=1
while [ $# -gt 0 ]; do
  case "$1" in
    --music) MUSIC="$2"; shift 2 ;;
    --voice) VOICE="$2"; shift 2 ;;
    --music-vol) MVOL="$2"; shift 2 ;;
    --voice-delay) VDELAY="$2"; shift 2 ;;
    --keep-original) KEEP="$2"; shift 2 ;;
    --music-start) MSTART="$2"; shift 2 ;;
    --lufs) LUFS="$2"; shift 2 ;;
    --no-duck) DUCK=0; shift ;;
    *) die "unknown option $1" ;;
  esac
done
[ -n "$IN" ] && [ -n "$OUT" ] || die "usage: Scripts/mix-audio.sh video out.mp4 --music m.mp3 [--voice vo.wav]"
need_file "$IN"; [ -z "$MUSIC" ] || need_file "$MUSIC"; [ -z "$VOICE" ] || need_file "$VOICE"
[ -n "$MUSIC$VOICE" ] || die "give --music and/or --voice"
D="$(media_duration "$IN")"
FO=$(python3 -c "print(max(0, $D - 2))")
inputs=(-i "$IN"); fc=""; mix=(); idx=1
if [ -n "$MUSIC" ]; then
  inputs+=(-ss "$MSTART" -stream_loop -1 -i "$MUSIC")
  fc+="[$idx:a]atrim=0:$D,asetpts=PTS-STARTPTS,volume=$MVOL,afade=t=in:d=1,afade=t=out:st=$FO:d=2,aformat=sample_rates=48000:channel_layouts=stereo[music];"
  M=$idx; idx=$((idx+1))
fi
if [ -n "$VOICE" ]; then
  inputs+=(-i "$VOICE")
  ms=$(python3 -c "print(int(float('$VDELAY')*1000))")
  fc+="[$idx:a]adelay=${ms}|${ms},aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:$D[voice];"
  idx=$((idx+1))
fi
if [ -n "$MUSIC" ] && [ -n "$VOICE" ] && [ "$DUCK" -eq 1 ]; then
  fc+="[voice]asplit[v1][vkey];[music][vkey]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[ducked];"
  mix+=("[ducked]" "[v1]")
else
  [ -n "$MUSIC" ] && mix+=("[music]")
  [ -n "$VOICE" ] && mix+=("[voice]")
fi
if [ "$KEEP" != "0" ] && has_audio "$IN"; then
  fc+="[0:a]volume=$KEEP,aformat=sample_rates=48000:channel_layouts=stereo[orig];"
  mix+=("[orig]")
fi
n=${#mix[@]}
fc+="$(printf '%s' "${mix[@]}")amix=inputs=$n:duration=first:normalize=0,loudnorm=I=$LUFS:TP=-1.5:LRA=11,aresample=48000[aout]"
ffmpeg -v error -y "${inputs[@]}" -filter_complex "$fc" -map 0:v -map "[aout]" -c:v copy "${AAC_DELIVERY[@]}" -t "$D" -movflags +faststart "$OUT"
L=$(ffmpeg -hide_banner -i "$OUT" -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | grep -o "I: *-\?[0-9.]* LUFS" | tail -1)
info "mixed -> $OUT ($L)"
