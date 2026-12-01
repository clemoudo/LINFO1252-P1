#!/bin/bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$ROOT_DIR"

CONFIGS=(1 2 4 8 16 32)
REPETITIONS=5

if [ -x "/usr/bin/time" ]; then
    TIME_BIN="/usr/bin/time"
elif command -v time >/dev/null 2>&1; then
    TIME_BIN="$(which time)"
else
    echo "Erreur: commande 'time' externe introuvable."
    exit 1
fi

make -s all >&2

TMP_TIME=$(mktemp)
trap 'rm -f "$TMP_TIME"' EXIT

benchmark() {
    local verrou="$1"

    echo "=== compare_lock_$verrou ==="
    echo "threads,run1,run2,run3,run4,run5"

    for threads in "${CONFIGS[@]}"; do
        local line="$threads"

        for ((run = 0; run < REPETITIONS; run++)); do
            $TIME_BIN -f "%e" -o "$TMP_TIME" ./bin/compare_lock "$verrou" "$threads" >/dev/null 2>&1
            local measure
            measure=$(cat "$TMP_TIME")
            line="$line,$measure"
        done

        echo "$line"
    done
}

benchmark "tas"
benchmark "tatas"
