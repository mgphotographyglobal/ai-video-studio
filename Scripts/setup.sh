#!/usr/bin/env bash
# AI Video Studio — idempotent installer. Restores every dependency in a fresh
# Claude Code cloud container (or any Ubuntu/Debian box).
#
#   bash Scripts/setup.sh                 # install / repair everything
#   bash Scripts/setup.sh --with-models   # also pre-download Whisper "small" (~460 MB)
#   bash Scripts/setup.sh --update-skills # refresh the HyperFrames Claude Code skills
#
# Safe to run repeatedly: each step is skipped when already satisfied.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

WITH_MODELS=0; UPDATE_SKILLS=0
for a in "$@"; do
  case "$a" in
    --with-models) WITH_MODELS=1 ;;
    --update-skills) UPDATE_SKILLS=1 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done
log() { printf '\n\033[1;36m[setup]\033[0m %s\n' "$*"; }
SUDO=""; [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null && SUDO="sudo"

# 1. System packages: FFmpeg, Tamil + Latin fonts, espeak-ng (offline test voice)
APT_PKGS=(ffmpeg fonts-noto-core espeak-ng)
missing=()
for p in "${APT_PKGS[@]}"; do dpkg -s "$p" >/dev/null 2>&1 || missing+=("$p"); done
if [ ${#missing[@]} -gt 0 ]; then
  log "apt install ${missing[*]}"
  $SUDO apt-get update -q
  DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -q --no-install-recommends "${missing[@]}"
else
  log "system packages present (${APT_PKGS[*]})"
fi

# 2. Node.js >= 22.19 (HyperFrames requirement) + pinned HyperFrames CLI
node_ok() { node -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>22||(a===22&&b>=19)?0:1)' 2>/dev/null; }
if ! node_ok; then
  echo "Node.js >= 22.19 is required (found: $(node -v 2>/dev/null || echo none))." >&2
  echo "Install it from https://nodejs.org (Claude cloud images ship Node 22 at /opt/node22)." >&2
  exit 1
fi
log "npm ci (hyperframes pinned in package-lock.json)"
npm ci --no-audit --no-fund --loglevel=error
npx --no-install hyperframes telemetry disable >/dev/null 2>&1 || true

# 3. Python venv: OpenAI Whisper (CPU torch) + yt-dlp
if [ ! -x .venv/bin/python ]; then
  log "creating .venv"
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
. .venv/bin/activate
pip install -q --upgrade pip
if ! python -c "import torch" 2>/dev/null; then
  log "installing CPU-only PyTorch"
  pip install -q torch --index-url https://download.pytorch.org/whl/cpu
fi
log "pip install -r requirements.txt"
pip install -q -r requirements.txt

# 4. yt-dlp: use Node as the JavaScript runtime for sites that need one
mkdir -p "$HOME/.config/yt-dlp"
if [ ! -f "$HOME/.config/yt-dlp/config" ]; then
  printf -- '--js-runtimes node\n' > "$HOME/.config/yt-dlp/config"
fi

# 5. Claude Code skills: the HyperFrames skills are committed in .claude/skills
#    (loaded automatically for this repo). Mirror them user-wide and optionally refresh.
if [ "$UPDATE_SKILLS" -eq 1 ]; then
  log "refreshing HyperFrames skills from the release matching the pinned CLI"
  npx --no-install hyperframes skills update
  for s in hyperframes hyperframes-cli hyperframes-registry media-use reverse-any-video style-sampling; do
    [ -d "$HOME/.claude/skills/$s" ] && rm -rf ".claude/skills/$s" && cp -r "$HOME/.claude/skills/$s" .claude/skills/
  done
fi

# 6. Optional: pre-fetch the multilingual Whisper model used for Tamil/English
if [ "$WITH_MODELS" -eq 1 ]; then
  log "downloading Whisper 'small' model"
  python -c "import whisper; whisper.load_model('small', device='cpu')"
fi

# 7. Chrome for HyperFrames rendering (cloud images already have one)
npx --no-install hyperframes browser ensure >/dev/null 2>&1 || log "warning: 'hyperframes browser ensure' failed; rendering needs Chrome"

log "done — run: bash Scripts/verify.sh"
