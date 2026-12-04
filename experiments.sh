#!/bin/bash

set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

# Segment exécuté par le serveur dédié.
# Valeurs : all, part1, compare_lock, tas, tatas,
#           tas_philosophes, tas_producer_consumer, tas_reader_writer,
#           tatas_philosophes, tatas_producer_consumer, tatas_reader_writer,
#           seg_nonphilo, seg_tas_philo, seg_tatas_philo,
#           seg_tas_philo_low, seg_tas_philo_32,
#           seg_tas_philo_248, seg_tas_philo_16, seg_tas_philo_2,
#           seg_tatas_philo_low, seg_tatas_philo_32,
#           seg_tatas_philo_248, seg_tatas_philo_16
# Modifier la valeur par défaut avant chaque zip envoyé au serveur.
#
# Les segments seg_*_philo_16 et seg_*_philo_32 n'émettent pas d'en-tête de
# section : concaténer leur sortie après celle du segment seg_*_philo_248
# correspondant, puis passer le flux combiné à data/save_data.sh.
# seg_tas_philo et seg_tatas_philo restent des segments locaux : ils peuvent
# dépasser la limite de 6 minutes du serveur.
SEGMENT="${1:-${SEGMENT:-all}}"

echo "Segment exécuté : $SEGMENT" >&2

run_part1()        { ./src/part1/benchmark_part1.sh all; }
run_compare_lock() { ./src/part2/benchmark_compare_lock.sh; }
run_tas()          { ./src/part2/tas/benchmark_tas.sh "${1:-all}" "${2:-}" "${3:-1}"; }
run_tatas()        { ./src/part2/tatas/benchmark_tatas.sh "${1:-all}" "${2:-}" "${3:-1}"; }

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
    tas_philosophes)       run_tas philosophes ;;
    tas_producer_consumer) run_tas producer_consumer ;;
    tas_reader_writer)     run_tas reader_writer ;;
    tatas_philosophes)       run_tatas philosophes ;;
    tatas_producer_consumer) run_tatas producer_consumer ;;
    tatas_reader_writer)     run_tatas reader_writer ;;
    seg_nonphilo)
        run_compare_lock
        run_tas producer_consumer
        run_tas reader_writer
        run_tatas producer_consumer
        run_tatas reader_writer
        ;;
    seg_tas_philo)
        run_tas philosophes
        ;;
    seg_tatas_philo)
        run_tatas philosophes
        ;;
    seg_tas_philo_low)
        run_tas philosophes 2,4,8,16
        ;;
    seg_tas_philo_2)
        run_tas philosophes 2
        ;;
    seg_tas_philo_248)
        run_tas philosophes 2,4,8
        ;;
    seg_tas_philo_16)
        run_tas philosophes 16 0
        ;;
    seg_tas_philo_32)
        run_tas philosophes 32 0
        ;;
    seg_tatas_philo_low)
        run_tatas philosophes 2,4,8,16
        ;;
    seg_tatas_philo_248)
        run_tatas philosophes 2,4,8
        ;;
    seg_tatas_philo_16)
        run_tatas philosophes 16 0
        ;;
    seg_tatas_philo_32)
        run_tatas philosophes 32 0
        ;;
    *)
        echo "Segment inconnu : $SEGMENT" >&2
        exit 1
        ;;
esac
