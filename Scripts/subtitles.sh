#!/usr/bin/env bash
# Automatic subtitles (Tamil / English) with OpenAI Whisper, optionally burned in.
#
#   Scripts/subtitles.sh <video|audio> [options]
#     --lang ta|en|auto     spoken language (default auto-detect)
#     --translate           Tamil speech -> English subtitles (Whisper translate task)
#     --model NAME          tiny|base|small|medium|large-v3|turbo (default: small; use
#                           medium/large-v3 for best Tamil accuracy — slower on CPU)
#     --burn plain|animated burn subtitles into a new MP4 (animated = word-by-word
#                           highlight captions in brand colours)
#     --position bottom|middle   caption placement for --burn (default bottom)
#     --out DIR             output folder (default Output/subtitles/<name>)
#
# Outputs: <name>.srt, .vtt, .txt, .json (word timestamps), and with --burn
#          <name>.subtitled.mp4 / <name>.captions.ass
. "$(dirname "$0")/lib.sh"

IN=""; LANG_CODE="auto"; TASK="transcribe"; MODEL="small"; BURN=""; POS="bottom"; OUT=""
while [ $# -gt 0 ]; do
  case "$1" in
    --lang) LANG_CODE="$2"; shift 2 ;;
    --translate) TASK="translate"; shift ;;
    --model) MODEL="$2"; shift 2 ;;
    --burn) BURN="$2"; shift 2 ;;
    --position) POS="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    -h|--help) sed -n 2,17p "$0"; exit 0 ;;
    *) IN="$1"; shift ;;
  esac
done
[ -n "$IN" ] || die "usage: Scripts/subtitles.sh <file> [--lang ta|en] [--burn plain|animated]"
need_file "$IN"; need whisper; need ffmpeg
NAME="$(basename "${IN%.*}")"
OUT="${OUT:-$STUDIO_ROOT/Output/subtitles/$NAME}"
mkdir -p "$OUT"

args=(--model "$MODEL" --task "$TASK" --output_dir "$OUT" --output_format all
      --word_timestamps True --max_line_width 32 --max_line_count 2 --fp16 False)
[ "$LANG_CODE" != "auto" ] && args+=(--language "$LANG_CODE")
# Tamil (and other Indic scripts) tokenise with a high compression ratio; Whisper's
# default 2.4 hallucination filter then silently drops every segment. Relax it.
case "$LANG_CODE" in ta|auto|ml|te|kn|hi) args+=(--compression_ratio_threshold 3.5 --condition_on_previous_text False) ;; esac
info "whisper $MODEL ($TASK, lang=$LANG_CODE) -> $OUT"
whisper "$IN" "${args[@]}" >"$OUT/whisper.log" 2>&1 || { tail -20 "$OUT/whisper.log"; die "whisper failed"; }
ls "$OUT"/"$NAME".* >/dev/null 2>&1 || die "no subtitles produced"
detected="$(grep -m1 -o 'Detected language: .*' "$OUT/whisper.log" || true)"
[ -n "$detected" ] && info "$detected"
[ -s "$OUT/$NAME.srt" ] || die "Whisper returned no speech (check the audio, or try --model medium)"
info "wrote $OUT/$NAME.srt"

[ -z "$BURN" ] && exit 0
has_video="$(ffprobe -v error -select_streams v -show_entries stream=index -of csv=p=0 "$IN")"
[ -n "$has_video" ] || die "--burn needs a video input"
SIZE="$(media_size "$IN")"; W="${SIZE%x*}"; H="${SIZE#*x}"
LANG_USED="$LANG_CODE"
[ "$TASK" = "translate" ] && LANG_USED="en"
if [ "$LANG_USED" = "auto" ]; then
  case "$detected" in *Tamil*) LANG_USED="ta" ;; *) LANG_USED="en" ;; esac
fi
FONT="Noto Sans"; [ "$LANG_USED" = "ta" ] && FONT="Noto Sans Tamil"
DEST="$OUT/$NAME.subtitled.mp4"
if [ "$BURN" = "animated" ]; then
  python3 "$STUDIO_ROOT/Scripts/animated_captions.py" "$OUT/$NAME.json" "$OUT/$NAME.captions.ass" \
    --width "$W" --height "$H" --font "$FONT" --position "$POS"
  VF="ass='$OUT/$NAME.captions.ass':fontsdir='$STUDIO_ROOT/Fonts'"
else
  MIN=$(( W < H ? W : H )); FS=$(( MIN / 19 )); MV=$(( H / 9 )); [ "$POS" = "middle" ] && MV=$(( H / 3 ))
  # libass sizes are relative to PlayResY=288 for SRT; scale to the real frame
  STYLE="FontName=$FONT,Fontsize=$(( FS * 288 / H )),PrimaryColour=&H00FFFFFF,OutlineColour=&H00200F08,BackColour=&H80200F08,BorderStyle=1,Outline=2,Shadow=1,Bold=1,Alignment=2,MarginV=$(( MV * 288 / H ))"
  VF="subtitles='$OUT/$NAME.srt':fontsdir='$STUDIO_ROOT/Fonts':force_style='$STYLE'"
fi
info "burning $BURN captions ($FONT) -> $DEST"
ffmpeg -v error -y -i "$IN" -vf "$VF" "${X264_DELIVERY[@]}" -c:a copy "$DEST"
info "done: $DEST"
