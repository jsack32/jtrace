#!/bin/sh
# IBS Fetch samples, then counters. Build first, then: sudo sh run.sh
set -e
cd "$(dirname "$0")"
for kib in 16 256; do
    perf record -e ibs_fetch/rand_en=1/ -c 500000 -R -C 2 -o "random_$kib.data" -- taskset -c 2 "./random_$kib"
    perf stat -x ';' -o "stat_$kib.csv" \
        -e cycles:u,ex_ret_brn_misp:u,ic_cache_fill_l2:u,ic_fetch_stall.ic_stall_any:u \
        -- taskset -c 2 "./random_$kib" > "stat_$kib.txt"
done
[ -n "$SUDO_USER" ] && chown "$SUDO_USER": random_*.data stat_*
