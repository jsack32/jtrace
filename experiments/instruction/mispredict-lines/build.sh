#!/bin/sh
set -e
cd "$(dirname "$0")"
python3 gen.py > blocks.s
g++ -O2 -g -Wall -Wextra -std=c++20 main.cpp blocks.s -o lines_random
