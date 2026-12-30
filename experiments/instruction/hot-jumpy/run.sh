#!/bin/sh
# IBS Fetch samples, then counters. Build first, then: sudo sh run.sh
set -e
cd "$(dirname "$0")"
perf record -e ibs_fetch/rand_en=1/ -c 100000 -R -C 2 -o hj.data -- taskset -c 2 ./hot_jumpy
perf stat -x ';' -o stat.csv -e cycles:u,ic_cache_fill_l2:u,ex_ret_brn_misp:u,op_cache_hit_miss.op_cache_hit:u,op_cache_hit_miss.op_cache_miss:u \
    -- taskset -c 2 ./hot_jumpy > stat.txt
[ -n "$SUDO_USER" ] && chown "$SUDO_USER": hj.data stat.csv stat.txt
sh ../opcache/run.sh
