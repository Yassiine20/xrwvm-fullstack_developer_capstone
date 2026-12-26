#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$PWD/.local/x11/usr/bin:$PWD/.venv/bin:$PATH"
if [[ -z "${CHROMIUM_PATH:-}" ]] && command -v brave-browser >/dev/null; then
  export CHROMIUM_PATH
  CHROMIUM_PATH=$(command -v brave-browser)
fi
exec xvfb-run -a -s "-screen 0 1440x1000x24" bash -c \
  'EVIDENCE_DISPLAY="$DISPLAY" exec python3 scripts/browser_evidence.py "$@"' bash "$@"
