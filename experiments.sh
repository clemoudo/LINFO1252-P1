#!/bin/bash

set -euo pipefail

TARGET="${1:-all}"

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

# Lance le benchmark de la partie 1
./src/part1/benchmark_part1.sh "$TARGET"

# Lance les benchmarks de la partie 2 (seulement quand on lance tout)
if [ "$TARGET" = "all" ]; then
    ./src/part2/benchmark_compare_lock.sh
    ./src/part2/tas/benchmark_tas.sh
    ./src/part2/tatas/benchmark_tatas.sh
fi
