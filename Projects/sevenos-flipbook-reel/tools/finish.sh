#!/usr/bin/env bash
# Audio post + delivery for the Digital Flipbook reel.
#   render-raw.mp4 (silent, 46.5 s) + VO (master, unaltered timing, at 0 s) + original score (side-chain ducked under VO)
#   + SFX  ->  mixed.mp4  ->  Scripts/export.py --preset reels (two-pass -14 LUFS, TP <= -1.5)  ->  Scripts/qa.py
set -euo pipefail
cd "$(dirname "$0")/.."; R=../..; O=$R/Output/flipbook-reel; PY=$R/.venv/bin/python
VO=$R/Input/flipbook-reel/vo.mp3
VO_GAIN=${VO_GAIN:-10}; MUSIC_GAIN=${MUSIC_GAIN:--15}; SFX_GAIN=${SFX_GAIN:--9}
[ -f work/music.wav ] || "$PY" tools/make_audio.py work/music.wav work/sfx.wav
ffmpeg -v error -y -i "$VO" -i work/music.wav -i work/sfx.wav -filter_complex "
  [0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=70,acompressor=threshold=-22dB:ratio=2.2:attack=8:release=160:makeup=1,
       volume=${VO_GAIN}dB,apad=whole_dur=46.5,asplit=2[vo][key];
  [1:a]volume=${MUSIC_GAIN}dB[mu];
  [mu][key]sidechaincompress=threshold=0.025:ratio=5:attack=25:release=380:makeup=1[duck];
  [2:a]volume=${SFX_GAIN}dB[fx];
  [vo][duck][fx]amix=inputs=3:normalize=0:duration=longest,atrim=0:46.5[a]" -map "[a]" -ar 48000 work/mix.wav
ffmpeg -v error -y -i "$O/render-raw.mp4" -i work/mix.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s16le -shortest "$O/mixed.mov"
"$PY" $R/Scripts/export.py "$O/mixed.mov" "$O/sevenos-gallery-digital-flipbook-reel-1080x1920.mp4" --preset reels
"$PY" $R/Scripts/qa.py "$O/sevenos-gallery-digital-flipbook-reel-1080x1920.mp4" --preset reels --ref "$O/render-raw.mp4" \
  --max-mb 20 --sheet "$O/contact-sheet.jpg" --json "$O/qa.json"
