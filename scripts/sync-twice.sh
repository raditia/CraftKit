#!/usr/bin/env bash
# Sync into a throwaway HOME twice: the first run must finish without warnings, the second
# must do no work. One command, so an agent or CI can verify sync without touching $HOME.
#   BASH_BIN=/bin/bash bash scripts/sync-twice.sh [fixture-home]
set -uo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASH_BIN="${BASH_BIN:-bash}"
FIX="${1:-}"
if [[ -z "$FIX" ]]; then
    FIX="$(mktemp -d)" || { echo "Error: mktemp -d failed; pass a writable fixture dir."; exit 1; }
fi
mkdir -p "$FIX" && FIX="$(cd "$FIX" && pwd)" || exit 1
LOG1="$(mktemp)" && LOG2="$(mktemp)" || { echo "Error: mktemp failed."; exit 1; }

# CODEX_HOME overrides $HOME/.codex in adapters/codex.sh, so an exported one would leak out.
run_sync() { env -u CODEX_HOME HOME="$FIX" "$BASH_BIN" "$REPO/sync.sh" > "$1" 2>&1; }

run_sync "$LOG1" || { cat "$LOG1"; echo "FAIL: first sync exited nonzero"; exit 1; }
grep -qx 'Sync complete.' "$LOG1" || { cat "$LOG1"; echo "FAIL: first sync never printed 'Sync complete.'"; exit 1; }
# "!" lines are warnings sync.sh survives; on a fresh HOME every one is a defect.
if grep -nE '^[[:space:]]*!' "$LOG1"; then echo "FAIL: first sync into an empty HOME emitted warnings"; exit 1; fi

run_sync "$LOG2" || { cat "$LOG2"; echo "FAIL: second sync exited nonzero"; exit 1; }
if grep -nE '^[[:space:]]*[-+!]' "$LOG2"; then echo "FAIL: repeat sync did work; diff-skip is broken for the lines above"; exit 1; fi

rm -f "$LOG1" "$LOG2"
echo "sync-twice ok (fixture HOME: $FIX)"
