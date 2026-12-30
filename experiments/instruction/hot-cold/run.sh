#!/bin/sh
# IBS Fetch samples, then counters. Build first, then: sudo sh run.sh
set -e
cd "$(dirname "$0")"
perf record -e ibs_fetch/rand_en=1/ -c 100000 -R -C 2 -o hc.data -- taskset -c 2 ./hot_cold
perf stat -x ';' -o stat.csv -e cycles:u,ic_cache_fill_l2:u,ex_ret_brn_misp:u \
    -- taskset -c 2 ./hot_cold > stat.txt
[ -n "$SUDO_USER" ] && chown "$SUDO_USER": hc.data stat.csv stat.txt
