#!/bin/sh
# IBS Fetch samples, then counters. Build first, then: sudo sh run.sh
set -e
cd "$(dirname "$0")"
perf record -e ibs_fetch/rand_en=1/ -c 500000 -R -C 2 -o lines.data -- taskset -c 2 ./lines_random
perf stat -x ';' -o stat.csv \
    -e cycles:u,ex_ret_brn_misp:u,ic_cache_fill_l2:u,ic_tag_hit_miss.instruction_cache_miss:u,ic_fetch_stall.ic_stall_any:u \
    -- taskset -c 2 ./lines_random > stat.txt
[ -n "$SUDO_USER" ] && chown "$SUDO_USER": lines.data stat.csv stat.txt
