#!/usr/bin/env bash
# Verify each tool independently. Prints versions and runs a tiny functional test.
#   bash Scripts/verify.sh          # versions + functional tests (no network)
#   bash Scripts/verify.sh --render # also renders a 2 s HyperFrames test clip
. "$(dirname "$0")/lib.sh"
set +e
RENDER=0; [ "${1:-}" = "--render" ] && RENDER=1
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
pass=0; fail=0
ok() { printf '  \033[32mPASS\033[0m %s\n' "$*"; pass=$((pass+1)); }
ko() { printf '  \033[31mFAIL\033[0m %s\n' "$*"; fail=$((fail+1)); }

echo "FFmpeg"
if v=$(ffmpeg -version 2>/dev/null | head -1); then ok "$v"; else ko "ffmpeg missing"; fi
if ffmpeg -v error -f lavfi -i testsrc2=s=320x240:d=1:r=30 -f lavfi -i sine=d=1 -shortest -c:v libx264 -c:a aac "$TMP/t.mp4" && [ -s "$TMP/t.mp4" ]; then
  ok "H.264/AAC encode"; else ko "H.264/AAC encode"; fi
FILTERS="$(ffmpeg -hide_banner -filters 2>/dev/null)"
for f in subtitles ass xfade loudnorm lut3d zoompan sidechaincompress colortemperature; do
  awk '{print $2}' <<<"$FILTERS" | grep -qx "$f" && ok "filter $f" || ko "filter $f"
done

echo "HyperFrames"
if v=$(hyperframes --version 2>/dev/null); then ok "hyperframes $v"; else ko "hyperframes CLI"; fi
hyperframes doctor 2>/dev/null | grep -E "Chrome|FFmpeg" | sed 's/^/       /'
[ -f "$STUDIO_ROOT/.claude/skills/hyperframes/SKILL.md" ] && ok "Claude Code skill: hyperframes (+ cli, registry, media-use, reverse-any-video, style-sampling)" || ko "HyperFrames skills missing in .claude/skills"
if [ "$RENDER" -eq 1 ]; then
  (cd "$TMP" && hyperframes init hf-test --resolution portrait --example blank --non-interactive --skip-skills >/dev/null 2>&1 \
    && cd hf-test && sed -i 's/data-duration="10"/data-duration="2"/g' index.html \
    && hyperframes render --quiet -o "$TMP/hf.mp4" >/dev/null 2>&1)
  if [ -s "$TMP/hf.mp4" ]; then ok "render $(media_size "$TMP/hf.mp4") $(media_duration "$TMP/hf.mp4")s"; else ko "hyperframes render"; fi
fi

echo "OpenAI Whisper"
if python -c "import whisper,importlib.metadata as m;print(m.version('openai-whisper'))" >"$TMP/w" 2>/dev/null; then
  ok "openai-whisper $(cat "$TMP/w") (torch $(python -c 'import torch;print(torch.__version__)'))"
  python -c "import whisper;print(' '.join(whisper.available_models()))" | sed 's/^/       models: /'
  ls "${XDG_CACHE_HOME:-$HOME/.cache}/whisper" 2>/dev/null | sed 's/^/       cached: /'
else ko "openai-whisper not importable"; fi
whisper --help >/dev/null 2>&1 && ok "whisper CLI" || ko "whisper CLI"

echo "yt-dlp"
if v=$(yt-dlp --version 2>/dev/null); then ok "yt-dlp $v"; else ko "yt-dlp"; fi

echo "Fonts"
fc-list :lang=ta family | grep -q "Noto Sans Tamil" && ok "Noto Sans Tamil (system)" || ko "Tamil font missing"

echo; echo "passed: $pass  failed: $fail"
[ "$fail" -eq 0 ]
