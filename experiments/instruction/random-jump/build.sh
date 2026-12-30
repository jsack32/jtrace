#!/bin/sh
set -e
cd "$(dirname "$0")"
for kib in 16 256; do
    python3 gen.py $kib > "blocks_$kib.s"
    g++ -O2 -g -Wall -Wextra -std=c++20 main.cpp "blocks_$kib.s" -o "random_$kib"
done
