#!/bin/bash

set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

# Segment exécuté par le serveur dédié.
# Valeurs : all, part1, compare_lock, tas, tatas
# Modifier la valeur par défaut avant chaque zip envoyé au serveur.
SEGMENT="${1:-${SEGMENT:-all}}"

echo "Segment exécuté : $SEGMENT" >&2

run_part1()        { ./src/part1/benchmark_part1.sh all; }
run_compare_lock() { ./src/part2/benchmark_compare_lock.sh; }
run_tas()          { ./src/part2/tas/benchmark_tas.sh "${1:-all}"; }
run_tatas()        { ./src/part2/tatas/benchmark_tatas.sh "${1:-all}"; }

case "$SEGMENT" in
    all)
        run_part1
        run_compare_lock
        run_tas all
        run_tatas all
        ;;
    part1)
        run_part1
        ;;
    compare_lock)
        run_compare_lock
        ;;
    tas)
        run_tas all
        ;;
    tatas)
        run_tatas all
        ;;
    *)
        echo "Segment inconnu : $SEGMENT" >&2
        exit 1
        ;;
esac
