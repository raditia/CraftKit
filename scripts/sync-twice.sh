#!/usr/bin/env bash
# Sync into a throwaway HOME twice: the first run must finish without warnings, the second
# must do no work. One command, so an agent or CI can verify sync without touching $HOME.
#   bash scripts/sync-twice.sh [fixture-home]
set -uo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FIX="${1:-}"
if [[ -z "$FIX" ]]; then
    FIX="$(mktemp -d)" || { echo "Error: mktemp -d failed; pass a writable fixture dir."; exit 1; }
fi
mkdir -p "$FIX" || exit 1
LOG1="$FIX/.sync1.log"; LOG2="$FIX/.sync2.log"

HOME="$FIX" bash "$REPO/sync.sh" > "$LOG1" 2>&1
grep -qx 'Sync complete.' "$LOG1" || { cat "$LOG1"; echo "FAIL: first sync never printed 'Sync complete.'"; exit 1; }
# "!" lines are warnings sync.sh survives; on a fresh HOME every one is a defect.
if grep -nE '^[[:space:]]*!' "$LOG1"; then echo "FAIL: first sync into an empty HOME emitted warnings"; exit 1; fi

HOME="$FIX" bash "$REPO/sync.sh" > "$LOG2" 2>&1
if grep -nE '^[[:space:]]*[-+!]' "$LOG2"; then echo "FAIL: repeat sync did work; diff-skip is broken for the lines above"; exit 1; fi

echo "sync-twice ok (fixture HOME: $FIX)"
