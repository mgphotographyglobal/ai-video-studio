#!/usr/bin/env bash
# Compatibility wrapper — see Scripts/verify-environment.sh (same flags).
exec bash "$(dirname "$0")/verify-environment.sh" "$@"
