#!/bin/sh
set -e
cd "$(dirname "$0")"
python3 gen.py > regions.s
g++ -O2 -g -Wall -Wextra -std=c++20 main.cpp regions.s -o hot_jumpy
