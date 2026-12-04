#!/usr/bin/env bash
# AI Video Studio V2 — environment verification: every tool's version plus a tiny offline smoke check.
#   bash Scripts/verify-environment.sh            # versions + smoke checks (~20 s, no network)
#   bash Scripts/verify-environment.sh --render   # + 2 s HyperFrames render
#   bash Scripts/verify-environment.sh --json F   # also write a machine-readable summary to F
# The full functional suite (real renders, transcription, QA) is tests/run_all.sh.
. "$(dirname "$0")/lib.sh"
set +e
RENDER=0; JSON=""
while [ $# -gt 0 ]; do
  case "$1" in --render) RENDER=1 ;; --json) JSON="$2"; shift ;; *) echo "unknown option $1" >&2; exit 2 ;; esac; shift
done
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
pass=0; fail=0; warn=0; ROWS=()
rec() { ROWS+=("$(printf '{"status":"%s","check":"%s"}' "$1" "$(printf '%s' "$2" | sed 's/["\\]/ /g')")"); }
ok()   { printf '  \033[32mPASS\033[0m %s\n' "$*"; pass=$((pass+1)); rec PASS "$*"; }
ko()   { printf '  \033[31mFAIL\033[0m %s\n' "$*"; fail=$((fail+1)); rec FAIL "$*"; }
opt()  { printf '  \033[33mOPT \033[0m %s\n' "$*"; warn=$((warn+1)); rec OPTIONAL "$*"; }
pyv()  { python -c "import importlib.metadata as m;print(m.version('$1'))" 2>/dev/null; }
jsv()  { python -c "import json;print(json.load(open('$STUDIO_ROOT/node_modules/$1/package.json'))['version'])" 2>/dev/null; }

echo "System"
ok "$(nproc) CPU, $(free -g | awk '/Mem/{print $2}') GB RAM, GPU: $(command -v nvidia-smi >/dev/null && echo yes || echo none)"

echo "FFmpeg"
if v=$(ffmpeg -version 2>/dev/null | head -1 | cut -d' ' -f1-3); then ok "$v"; else ko "ffmpeg missing"; fi
if ffmpeg -v error -f lavfi -i testsrc2=s=320x240:d=1:r=30 -f lavfi -i sine=d=1 -shortest -c:v libx264 -c:a aac "$TMP/t.mp4" && [ -s "$TMP/t.mp4" ]; then
  ok "H.264/AAC encode"; else ko "H.264/AAC encode"; fi
FILTERS="$(ffmpeg -hide_banner -filters 2>/dev/null | awk '{print $2}')"
miss=""; for f in subtitles ass xfade loudnorm ebur128 lut3d zoompan sidechaincompress colortemperature blackdetect freezedetect afftdn arnndn ssim psnr; do
  grep -qx "$f" <<<"$FILTERS" || miss="$miss $f"; done
[ -z "$miss" ] && ok "filters: subtitles ass xfade loudnorm ebur128 lut3d zoompan sidechaincompress blackdetect freezedetect afftdn arnndn ssim psnr" || ko "filters missing:$miss"
ffmpeg -hide_banner -filters 2>/dev/null | grep -q libvmaf && ok "ffmpeg libvmaf" || true
if command -v vmaf >/dev/null; then ok "vmaf CLI $(vmaf --version 2>&1 | tail -1) (Netflix v3.0.0)"; else opt "vmaf CLI not built (bootstrap --with-vmaf)"; fi
command -v mediainfo >/dev/null && ok "$(mediainfo --version | tail -1)" || ko "mediainfo"
command -v convert >/dev/null && ok "ImageMagick $(convert -version | head -1 | awk '{print $3}')" || ko "ImageMagick"

echo "Node / motion graphics"
ok "node $(node -v)"
for p in hyperframes remotion @remotion/renderer three gsap animejs lottie-web motion react; do
  v=$(jsv "$p"); [ -n "$v" ] && ok "$p $v" || ko "$p missing (npm ci)"; done
if v=$(hyperframes --version 2>/dev/null); then ok "hyperframes CLI $v"; else ko "hyperframes CLI"; fi
node -e "require('playwright')" 2>/dev/null && ok "playwright (preinstalled) $(node -e "console.log(require('playwright/package.json').version)" 2>/dev/null)" || ko "playwright"
[ -x /opt/pw-browsers/chromium ] || ls -d /opt/pw-browsers/chromium* >/dev/null 2>&1 && ok "Chromium at /opt/pw-browsers" || opt "no preinstalled Chromium (hyperframes browser ensure)"
if [ "$RENDER" -eq 1 ]; then
  (cd "$TMP" && hyperframes init hf-test --resolution portrait --example blank --non-interactive --skip-skills >/dev/null 2>&1 \
    && cd hf-test && sed -i 's/data-duration="10"/data-duration="2"/g' index.html \
    && hyperframes render --quiet -o "$TMP/hf.mp4" >/dev/null 2>&1)
  [ -s "$TMP/hf.mp4" ] && ok "hyperframes render $(media_size "$TMP/hf.mp4") $(media_duration "$TMP/hf.mp4")s" || ko "hyperframes render"
fi

echo "Python (.venv)"
ok "python $(python -c 'import sys;print(sys.version.split()[0])') torch $(pyv torch)"
for p in openai-whisper faster-whisper ctranslate2 yt-dlp rembg onnxruntime opencv-python-headless scenedetect auto-editor librosa pydub pymediainfo mediapipe; do
  v=$(pyv "$p"); [ -n "$v" ] && ok "$p $v" || ko "$p missing"; done
python - <<'EOF' >"$TMP/imp" 2>&1 && ok "imports: whisper faster_whisper rembg cv2 scenedetect librosa pydub pymediainfo mediapipe" || { ko "python imports"; sed 's/^/       /' "$TMP/imp" | tail -3; }
import whisper, faster_whisper, rembg, cv2, scenedetect, librosa, pydub, pymediainfo, mediapipe
from pymediainfo import MediaInfo
assert MediaInfo.can_parse()
EOF
for c in whisper yt-dlp scenedetect auto-editor; do command -v "$c" >/dev/null && ok "CLI $c" || ko "CLI $c"; done
ls "${XDG_CACHE_HOME:-$HOME/.cache}/whisper" 2>/dev/null | sed 's/^/       whisper cache: /'

echo "3D"
if command -v blender >/dev/null; then ok "$(blender --version 2>/dev/null | head -1) (CPU; no OIDN denoiser)"; else opt "Blender not installed (bootstrap --with-blender)"; fi

echo "Fonts"
grep -q "Noto Sans Tamil" <<<"$(fc-list :lang=ta family)" && ok "Noto Sans Tamil (system)" || ko "Tamil font missing"
[ -f "$STUDIO_ROOT/Fonts/NotoSansTamil-VariableFont_wdth,wght.ttf" ] || ls "$STUDIO_ROOT"/Fonts/*Tamil* >/dev/null 2>&1 && ok "Fonts/ Noto Sans Tamil (repo copy)" || opt "repo Tamil font copy missing"
grep -qx "Inter" <<<"$(fc-list : family)" && ok "Inter (registered from Fonts/)" || ko "Inter not registered (run Scripts/bootstrap.sh)"

echo "Skills"
n=$(ls -d "$STUDIO_ROOT"/.claude/skills/*/SKILL.md 2>/dev/null | wc -l); ok "$n Claude Code skills in .claude/skills"

echo; echo "passed: $pass  failed: $fail  optional/missing: $warn"
if [ -n "$JSON" ]; then
  mkdir -p "$(dirname "$JSON")"
  { printf '{"pass":%d,"fail":%d,"optional":%d,"checks":[' "$pass" "$fail" "$warn"; (IFS=,; printf '%s' "${ROWS[*]}"); printf ']}\n'; } >"$JSON"
fi
[ "$fail" -eq 0 ]
