# shellcheck shell=bash
# Shared helpers for AI Video Studio scripts. Source it: . "$(dirname "$0")/lib.sh"
set -euo pipefail

STUDIO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export STUDIO_ROOT
export PATH="$STUDIO_ROOT/node_modules/.bin:$PATH"
if [ -f "$STUDIO_ROOT/.venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  . "$STUDIO_ROOT/.venv/bin/activate"
fi
export HYPERFRAMES_NO_UPDATE_CHECK=1

# Brand defaults (SevenOS / MG Photography) — override per call with env vars.
BRAND_NAVY="${BRAND_NAVY:-#080F20}"
BRAND_CYAN="${BRAND_CYAN:-#06B6D4}"
BRAND_BLUE="${BRAND_BLUE:-#2563EB}"
BRAND_WHITE="${BRAND_WHITE:-#FFFFFF}"

die() { echo "error: $*" >&2; exit 1; }
info() { echo "==> $*" >&2; }
need() { command -v "$1" >/dev/null 2>&1 || die "$1 not found — run Scripts/setup.sh"; }
need_file() { [ -f "$1" ] || die "file not found: $1"; }

# duration in seconds (float) of a media file
media_duration() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
# "WxH" of first video stream
media_size() { ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$1"; }
has_audio() { [ -n "$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$1")" ]; }

# Standard delivery encode: H.264 High, yuv420p, faststart (plays on iPhone/iPad/Instagram)
X264_DELIVERY=(-c:v libx264 -preset slow -crf 17 -profile:v high -pix_fmt yuv420p -movflags +faststart)
AAC_DELIVERY=(-c:a aac -b:a 192k -ar 48000)
