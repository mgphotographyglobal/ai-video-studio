#!/usr/bin/env bash
# Start a new HyperFrames motion-graphics project in Projects/<name>.
#
#   Scripts/new-project.sh <name> [--template promo-reel|logo-reveal|blank]
#                                 [--format portrait|landscape|square] [--4k]
#
# Templates live in Templates/. "blank" uses the official HyperFrames scaffold.
. "$(dirname "$0")/lib.sh"
NAME=""; TPL="blank"; FMT="portrait"; K4=0
while [ $# -gt 0 ]; do
  case "$1" in
    --template) TPL="$2"; shift 2 ;;
    --format) FMT="$2"; shift 2 ;;
    --4k) K4=1; shift ;;
    *) NAME="$1"; shift ;;
  esac
done
[ -n "$NAME" ] || die "usage: Scripts/new-project.sh <name> [--template promo-reel|logo-reveal|blank]"
DEST="$STUDIO_ROOT/Projects/$NAME"
[ -e "$DEST" ] && die "$DEST already exists"
case "$FMT" in portrait) W=1080; H=1920 ;; landscape) W=1920; H=1080 ;; square) W=1080; H=1080 ;; *) die "bad --format" ;; esac
RES="$FMT"; [ "$K4" -eq 1 ] && RES="$FMT-4k" && W=$((W*2)) && H=$((H*2))

if [ "$TPL" = "blank" ]; then
  (cd "$STUDIO_ROOT/Projects" && hyperframes init "$NAME" --resolution "$RES" --example blank --non-interactive --skip-skills --skill=hyperframes)
  rm -f "$DEST/AGENTS.md"
else
  SRC="$STUDIO_ROOT/Templates/$TPL"
  [ -d "$SRC" ] || die "no template Templates/$TPL"
  cp -r "$SRC" "$DEST"
  sed -i "s/\"name\": *\"[^\"]*\"/\"name\": \"$NAME\"/" "$DEST/package.json" 2>/dev/null || true
  TW=$(grep -o 'data-width="[0-9]*"' "$DEST/index.html" | head -1 | grep -o '[0-9]*')
  TH=$(grep -o 'data-height="[0-9]*"' "$DEST/index.html" | head -1 | grep -o '[0-9]*')
  if { [ "$TW" != "$W" ] || [ "$TH" != "$H" ]; } && [ -f "$SRC/.resizable" ]; then
    # vmin-based template: retarget the canvas size everywhere it is declared
    sed -i -e "s/data-width=\"$TW\"/data-width=\"$W\"/g" -e "s/data-height=\"$TH\"/data-height=\"$H\"/g" \
      -e "s/width: ${TW}px; height: ${TH}px/width: ${W}px; height: ${H}px/" \
      -e "s/width=$TW, height=$TH/width=$W, height=$H/" "$DEST/index.html"
    info "canvas set to ${W}x${H}"
  elif [ "$TW" != "$W" ] || [ "$TH" != "$H" ]; then
    info "template is ${TW}x${TH}; requested ${W}x${H} — ask Claude to recompose the layout (not just scale it)."
  fi
fi
info "created $DEST"
echo "Next: describe the video to Claude, or edit $DEST/index.html; render with Scripts/render.sh $NAME"
