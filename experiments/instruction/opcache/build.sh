#!/bin/sh
set -e
cd "$(dirname "$0")"
for w in 8 4; do
    python3 gen.py $w > "blocks_$w.s"
    g++ -O2 -g -Wall -Wextra -std=c++20 main.cpp "blocks_$w.s" -o "op_$w"
done
