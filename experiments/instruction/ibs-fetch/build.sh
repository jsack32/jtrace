#!/bin/sh
# Build one binary per case: fetch_<total KiB>_<block bytes>
set -e
cd "$(dirname "$0")"
for c in 16_64 16_1024 256_64 256_1024; do
    python3 gen.py "${c%_*}" "${c#*_}" > "blocks_$c.s"
    g++ -O2 -g -Wall -Wextra -std=c++20 main.cpp "blocks_$c.s" -o "fetch_$c"
done
