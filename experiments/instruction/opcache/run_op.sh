#!/bin/sh
# IBS Op samples of both programs. Build first (build.sh), then: sudo sh run_op.sh
set -e
cd "$(dirname "$0")"
for w in 8 4; do
    perf record -e ibs_op/cnt_ctl=1/ -c 1000000 -R -C 2 -o "ibsop_$w.data" -- taskset -c 2 "./op_$w"
done
[ -n "$SUDO_USER" ] && chown "$SUDO_USER": ibsop_*.data
