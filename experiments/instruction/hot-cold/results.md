# Does IBS Fetch blame the right code for instruction cache misses?

Recorded 2026-12-29: `sh build.sh`, `sudo sh run.sh`, `python3 -I analyze.py`.
One run. hot = 4 KiB loop (32-95 iterations per round); cold_straight = 128 KiB
in 1 KiB blocks; cold_jumpy = 128 KiB in 64 B blocks. Each cold region brings
2048 lines from L2 per round, hot about 64. 5535 refills and 1.1 mispredicts per
round.

| Region | True share of missed lines | Samples (all) | Share of IcMiss flags | Flagged among PhyAddrValid |
|---|---|---|---|---|
| hot | ~1.5% | 30617 | 6.6% | 9.9% (of 8058) |
| cold_straight | ~49% | 41964 | 92.5% | 99.9% (of 11218) |
| cold_jumpy | ~49% | 908 | 0.9% | 64.7% (of 170) |

- The rate among valid fetches orders the regions correctly.
- Counting flags does not: hot ranks above cold_jumpy.
- cold_jumpy is barely sampled (908 against 41964 for as many lines). Unexplained.
- No samples at all in the never-executed gaps (jumps were predictable).
- This program is a reusable known-answer test for any other method.
