#!/usr/bin/env bash
# Prepare audio + captions for the demo (all local, owned material):
#   VO    = owner's Founding 100 VO, 14.20–21.38 s ("SevenOS Gallery … all in one platform"), placed at 2.4 s
#   music = the owned synthesised Founding score, 11.80–26.30 s (same VO/music alignment as the commercial)
#   captions = faster-whisper timing + approved script text (Scripts/transcribe.py --script), shifted by +2.4 s
set -euo pipefail
cd "$(dirname "$0")/.."; R=../..
VO=$R/Input/founding-100/vo.mp3; MUSIC=$R/Projects/sevenos-founding-100/assets/audio/music.wav
mkdir -p work
ffmpeg -v error -y -ss 14.2 -to 21.38 -i "$VO" -ar 48000 -ac 2 work/vo-seg.wav
ffmpeg -v error -y -ss 11.8 -t 14.5 -i "$MUSIC" -ar 48000 work/music.wav
"$R/.venv/bin/python" "$R/Scripts/transcribe.py" work/vo-seg.wav --lang ta \
  --prompt "SevenOS Gallery, Photo sharing, Sheet by Sheet Album Photo Selection, Digital Flipbook" \
  --script tools/caption-script.txt --srt work/captions.srt --json work/vo-words.json >/dev/null
python3 tools/build_captions.py work/captions.srt 2.4 > compositions/captions.html
echo "prepared: work/vo-seg.wav work/music.wav compositions/captions.html"
# sidecar SRT in video time (+2.4 s) for platforms that take captions files
python3 - <<'PY'
import re
s = open("work/captions.srt", encoding="utf-8").read()
def sh(m):
    h, mi, se, ms = map(int, m.groups()); t = h * 3600 + mi * 60 + se + ms / 1000 + 2.4
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{round(t % 1 * 1000):03d}"
open("work/captions-video.srt", "w", encoding="utf-8").write(re.sub(r"(\d+):(\d+):(\d+),(\d+)", sh, s))
PY
