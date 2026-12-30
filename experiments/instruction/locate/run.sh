#!/bin/sh
# Counter sampling, then IBS Fetch, on the same program. Build first, then: sudo sh run.sh
set -e
cd "$(dirname "$0")"
perf record -o pmu.data -C 2 \
    -e cpu/cpu-cycles,period=1000003,name=cycles/u \
    -e cpu/ic_fetch_stall.ic_stall_any,period=500009,name=stallany/u \
    -e cpu/ic_fetch_stall.ic_stall_back_pressure,period=100003,name=backp/u \
    -e cpu/ic_cache_fill_l2,period=100003,name=refill/u \
    -e cpu/ex_ret_brn_misp,period=20011,name=mispred/u \
    -- taskset -c 2 ./locate > pmu.txt
# Second pass for the data side: dispatch stalls and data fills.
perf record -o back.data -C 2 \
    -e cpu/cpu-cycles,period=1000003,name=cycles/u \
    -e cpu/ic_fetch_stall.ic_stall_back_pressure,period=100003,name=backp/u \
    -e cpu/event=0xae,umask=0xff,period=500009,name=dispa/u \
    -e cpu/event=0xaf,umask=0x3f,period=500009,name=dispb/u \
    -e cpu/event=0x43,umask=0xff,period=10007,name=dfill/u \
    -- taskset -c 2 ./locate > back.txt
perf record -e ibs_fetch/rand_en=1/ -c 100000 -R -C 2 -o ibs.data -- taskset -c 2 ./locate > ibs.txt
[ -n "$SUDO_USER" ] && chown "$SUDO_USER": pmu.data pmu.txt back.data back.txt ibs.data ibs.txt
