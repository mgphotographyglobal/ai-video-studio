#!/usr/bin/env bash
# Download AUTHORISED media (your own uploads, client-supplied links, licensed or
# public-domain material) into Input/ with yt-dlp.
#
#   Scripts/fetch.sh <url> --authorized [--audio] [--section 0-30] [--name file]
#
# --authorized is required: it records that you own the media or have permission.
# Note: YouTube blocks cloud datacenter IPs ("Sign in to confirm you're not a bot");
# for YouTube, download on your own device and upload the file to Input/.
. "$(dirname "$0")/lib.sh"
URL=""; AUTH=0; AUDIO=0; SECTION=""; NAME="%(title).80s"
while [ $# -gt 0 ]; do
  case "$1" in
    --authorized) AUTH=1; shift ;;
    --audio) AUDIO=1; shift ;;
    --section) SECTION="$2"; shift 2 ;;
    --name) NAME="$2"; shift 2 ;;
    *) URL="$1"; shift ;;
  esac
done
[ -n "$URL" ] || die "usage: Scripts/fetch.sh <url> --authorized"
[ "$AUTH" -eq 1 ] || die "confirm you own or are authorised to use this media by adding --authorized"
need yt-dlp
args=(--no-progress --restrict-filenames -o "$STUDIO_ROOT/Input/$NAME.%(ext)s"
      --user-agent "ai-video-studio/1.0 (personal; yt-dlp)" --write-info-json)
if [ "$AUDIO" -eq 1 ]; then args+=(-x --audio-format wav)
else args+=(-f "bv*[height<=2160]+ba/b" --merge-output-format mp4); fi
[ -n "$SECTION" ] && args+=(--download-sections "*$SECTION")
yt-dlp "${args[@]}" "$URL"
echo "$(date -u +%FT%TZ) $URL (authorised by user)" >> "$STUDIO_ROOT/Input/.fetch-log"
