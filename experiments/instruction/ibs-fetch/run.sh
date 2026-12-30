#!/bin/sh
# Record IBS Fetch for each case. Build first, then: sudo sh run.sh
set -e
cd "$(dirname "$0")"
for c in 16_64 16_1024 256_64 256_1024; do
    echo "== $c"
    perf record -e ibs_fetch/rand_en=1/ -c 500000 -R -C 2 -o "fetch_$c.data" -- taskset -c 2 "./fetch_$c"
done
[ -n "$SUDO_USER" ] && chown "$SUDO_USER": fetch_*.data
