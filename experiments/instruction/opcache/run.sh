#!/bin/sh
# IBS Fetch samples, then counters. Build first, then: sudo sh run.sh
set -e
cd "$(dirname "$0")"
for w in 8 4; do
    perf record -e ibs_fetch/rand_en=1/ -c 100000 -R -C 2 -o "op_$w.data" -- taskset -c 2 "./op_$w"
    perf stat -x ';' -o "stat_$w.csv" \
        -e cycles:u,instructions:u,ic_cache_fill_l2:u,op_cache_hit_miss.op_cache_hit:u,op_cache_hit_miss.op_cache_miss:u \
        -- taskset -c 2 "./op_$w" > "stat_$w.txt"
done
[ -n "$SUDO_USER" ] && chown "$SUDO_USER": op_*.data stat_*
