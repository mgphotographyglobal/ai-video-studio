#!/usr/bin/env bash
# AI Video Studio V2 — idempotent environment bootstrap (CPU-only Ubuntu/Debian, Claude cloud containers).
# Restores every pinned tool after a fresh container start. Each step is skipped when already satisfied.
#
#   bash Scripts/bootstrap.sh                  # core + V2 stack (apt, Node packages, Python venv)
#   bash Scripts/bootstrap.sh --with-vmaf      # + build Netflix VMAF v3.0.0 CLI from source (~2 min)
#   bash Scripts/bootstrap.sh --with-blender   # + Blender 4.0 (apt, ~450 MB) for 3D renders
#   bash Scripts/bootstrap.sh --with-models    # + pre-download Whisper small + faster-whisper small + rembg isnet
#   bash Scripts/bootstrap.sh --update-skills  # refresh HyperFrames skills from the pinned CLI release
#   bash Scripts/bootstrap.sh --all            # everything above except --update-skills
#
# Never downloads GPU model weights, never runs remote `curl | bash` installers, never touches credentials.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

WITH_VMAF=0; WITH_BLENDER=0; WITH_MODELS=0; UPDATE_SKILLS=0
for a in "$@"; do
  case "$a" in
    --with-vmaf) WITH_VMAF=1 ;;
    --with-blender) WITH_BLENDER=1 ;;
    --with-models) WITH_MODELS=1 ;;
    --update-skills) UPDATE_SKILLS=1 ;;
    --all) WITH_VMAF=1; WITH_BLENDER=1; WITH_MODELS=1 ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done
log() { printf '\n\033[1;36m[bootstrap]\033[0m %s\n' "$*"; }
SUDO=""; [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null && SUDO="sudo"

apt_need() {
  local missing=()
  for p in "$@"; do dpkg -s "$p" >/dev/null 2>&1 || missing+=("$p"); done
  if [ ${#missing[@]} -gt 0 ]; then
    log "apt install ${missing[*]}"
    $SUDO apt-get update -q
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -q --no-install-recommends "${missing[@]}"
  fi
}

# 1. System packages: FFmpeg 6 (libass/harfbuzz/fribidi), Noto fonts incl. Tamil, espeak-ng (offline test voice),
#    MediaInfo, nasm (VMAF build), ImageMagick (contact sheets)
apt_need ffmpeg fonts-noto-core espeak-ng mediainfo libmediainfo0v5 imagemagick
log "system packages present"

# 2. Node.js >= 22.19 + pinned JS stack (HyperFrames, Remotion, Three.js, GSAP, anime.js, Lottie, Motion)
node_ok() { node -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>22||(a===22&&b>=19)?0:1)' 2>/dev/null; }
if ! node_ok; then
  echo "Node.js >= 22.19 is required (found: $(node -v 2>/dev/null || echo none))." >&2
  exit 1
fi
if [ -d node_modules ] && npm ls --depth=0 >/dev/null 2>&1; then
  log "node_modules matches package-lock.json"
else
  log "npm ci (exact versions from package-lock.json)"
  npm ci --no-audit --no-fund --loglevel=error
fi
npx --no-install hyperframes telemetry disable >/dev/null 2>&1 || true

# 3. Python venv (CPU torch first, then exact pins)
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
log "pip install -r requirements.txt (+ mediapipe --no-deps)"
pip install -q -r requirements.txt
pip install -q --no-deps -r requirements-nodeps.txt

# 3b. Register the repo fonts (Inter, Noto Sans, Noto Sans Tamil — all OFL) so libass/ASS subtitles and
#     ImageMagick find them by family name
FD="$HOME/.local/share/fonts/ai-video-studio"; mkdir -p "$FD"
if ! cmp -s <(cd Fonts && cat ./*.ttf | md5sum) <(cd "$FD" 2>/dev/null && cat ./*.ttf 2>/dev/null | md5sum); then
  log "registering Fonts/*.ttf"; rm -f "$FD"/*.ttf; cp Fonts/*.ttf "$FD/"; fc-cache -f "$FD" >/dev/null
fi

# 4. yt-dlp: Node as JS runtime
mkdir -p "$HOME/.config/yt-dlp"
[ -f "$HOME/.config/yt-dlp/config" ] || printf -- '--js-runtimes node\n' > "$HOME/.config/yt-dlp/config"

# 5. Skills: committed in .claude/skills (HyperFrames + studio role skills). Optional refresh of HyperFrames ones.
if [ "$UPDATE_SKILLS" -eq 1 ]; then
  log "refreshing HyperFrames skills from the release matching the pinned CLI"
  npx --no-install hyperframes skills update
  for s in hyperframes hyperframes-cli hyperframes-registry media-use reverse-any-video style-sampling; do
    [ -d "$HOME/.claude/skills/$s" ] && rm -rf ".claude/skills/$s" && cp -r "$HOME/.claude/skills/$s" .claude/skills/
  done
fi

# 6. Optional: VMAF CLI from the official Netflix source tag (BSD-2-Clause-Patent). FFmpeg 6.1 (Ubuntu) has no libvmaf.
VMAF_TAG=v3.0.0; VMAF_COMMIT=17a67b238ce0539bdeafdc95961abac64fa16ea8
if [ "$WITH_VMAF" -eq 1 ]; then
  if command -v vmaf >/dev/null && vmaf --version 2>&1 | grep -q "${VMAF_COMMIT:0:7}" && [ -f /usr/local/share/vmaf/vmaf_v0.6.1.json ]; then
    log "vmaf $VMAF_TAG present"
  else
    apt_need nasm build-essential git xxd   # xxd embeds the built-in models
    B="${TMPDIR:-/tmp}/vmaf-build"; rm -rf "$B"
    log "building VMAF $VMAF_TAG from github.com/Netflix/vmaf"
    git clone -q --depth 1 --branch "$VMAF_TAG" https://github.com/Netflix/vmaf.git "$B"
    [ "$(git -C "$B" rev-parse HEAD)" = "$VMAF_COMMIT" ] || { echo "VMAF commit mismatch — aborting" >&2; exit 1; }
    (cd "$B/libvmaf" && meson setup build --buildtype release -Denable_float=true -Dbuilt_in_models=true --prefix=/usr/local >/dev/null \
      && ninja -C build >/dev/null && $SUDO ninja -C build install >/dev/null)
    $SUDO mkdir -p /usr/local/share/vmaf && $SUDO cp "$B"/model/vmaf_v0.6.1.json "$B"/model/vmaf_v0.6.1neg.json "$B"/model/vmaf_4k_v0.6.1.json /usr/local/share/vmaf/
    $SUDO ldconfig || true
    rm -rf "$B"
  fi
fi

# 7. Optional: Blender (CPU Cycles/EEVEE; Ubuntu build has no OpenImageDenoise — set use_denoising=False)
if [ "$WITH_BLENDER" -eq 1 ]; then apt_need blender; fi

# 8. Optional: CPU model caches (small models only; no GPU weights)
if [ "$WITH_MODELS" -eq 1 ]; then
  log "downloading Whisper small, faster-whisper small (int8) and rembg isnet-general-use"
  python -c "import whisper; whisper.load_model('small', device='cpu')"
  python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"
  python -c "from rembg import new_session; new_session('isnet-general-use')"
fi

# 9. Chrome for HyperFrames / Remotion / Playwright (cloud images ship Chromium at /opt/pw-browsers)
npx --no-install hyperframes browser ensure >/dev/null 2>&1 || log "warning: 'hyperframes browser ensure' failed; rendering needs Chrome"
[ -d node_modules/.remotion/chrome-headless-shell ] || npx --no-install remotion browser ensure >/dev/null 2>&1 || log "warning: 'remotion browser ensure' failed"

log "done — run: bash Scripts/verify-environment.sh"
