#!/bin/sh
# Record IBS Op for three working-set sizes. Run with: sudo sh run.sh
set -e
cd "$(dirname "$0")"
for kib in 256 4096 131072; do
    perf record -e ibs_op// -c 500000 -R -d -W -C 2 -o "ws_$kib.data" -- taskset -c 2 ./chase_size "$kib"
done
[ -n "$SUDO_USER" ] && chown "$SUDO_USER": ws_*.data
