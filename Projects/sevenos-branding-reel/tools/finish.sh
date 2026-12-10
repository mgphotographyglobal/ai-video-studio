#!/usr/bin/env bash
# Audio post + delivery for the Studio Branding reel.
#   VO: the owner's ElevenLabs Tamil MP3 with the read-out delivery directions removed (source 0–20.60 s, cut inside
#   digital silence), placed at 0.40 s; narration itself unaltered.
#   + original score (side-chain ducked under the VO) + SFX -> mixed.mov -> export.py --preset reels -> qa.py
set -euo pipefail
cd "$(dirname "$0")/.."; R=../..; O=$R/Output/branding-reel/final; PY=$R/.venv/bin/python
VO=$R/Input/branding-reel/vo-tamil.mp3; DUR=45.6
VO_GAIN=${VO_GAIN:-6}; MUSIC_GAIN=${MUSIC_GAIN:--13}; SFX_GAIN=${SFX_GAIN:--8}
[ -f work/music.wav ] || "$PY" tools/make_audio.py work/music.wav work/sfx.wav
ffmpeg -v error -y -i "$VO" -i work/music.wav -i work/sfx.wav -filter_complex "
  [0:a]atrim=start=20.60,asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=c0|c1=c0,afade=t=in:d=0.01,
       highpass=f=70,acompressor=threshold=-22dB:ratio=2.2:attack=8:release=160:makeup=1,
       volume=${VO_GAIN}dB,adelay=400|400,apad=whole_dur=${DUR},asplit=2[vo][key];
  [1:a]volume=${MUSIC_GAIN}dB[mu];
  [mu][key]sidechaincompress=threshold=0.03:ratio=4:attack=25:release=400:makeup=1[duck];
  [2:a]volume=${SFX_GAIN}dB[fx];
  [vo][duck][fx]amix=inputs=3:normalize=0:duration=longest,apad=whole_dur=${DUR},atrim=0:${DUR}[a]" -map "[a]" -ar 48000 work/mix.wav
ffmpeg -v error -y -i "$O/render-raw.mp4" -i work/mix.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s16le -af apad -t ${DUR} "$O/mixed.mov"
"$PY" $R/Scripts/export.py "$O/mixed.mov" "$O/sevenos-gallery-studio-branding-reel-1080x1920.mp4" --preset reels
"$PY" $R/Scripts/qa.py "$O/sevenos-gallery-studio-branding-reel-1080x1920.mp4" --preset reels --ref "$O/render-raw.mp4" \
  --max-mb 20 --sheet "$O/contact-sheet.jpg" --json "$O/qa.json"
