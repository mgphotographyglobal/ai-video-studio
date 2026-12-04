#!/usr/bin/env bash
# Compatibility wrapper: the cloud environment's setup script calls this file.
# All logic lives in Scripts/bootstrap.sh (same flags). VMAF and Blender are restored by default here
# because the studio's QA and 3D skills rely on them; set STUDIO_LIGHT=1 to skip them.
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EXTRA=(--with-vmaf --with-blender)
[ "${STUDIO_LIGHT:-0}" = "1" ] && EXTRA=()
exec bash "$DIR/bootstrap.sh" "${EXTRA[@]}" "$@"
