# IcMiss by line position after a mispredicted jump

Test of the user's idea that a mispredict hides icache misses. `sh build.sh`,
`sudo sh run.sh`, `python3 -I analyze.py`.

## Run 1 (2026-12-29): flawed, holding loop swamped the samples

Retpoline with a `pause; lfence; jmp` loop on line 15. The loop refetched that
line: 12106 samples on line 15, 112 on line 0, about 100 on lines 1-14 together.
Checks passed: 1.000 mispredicts and 15.6 L2 refills per jump. 1707 samples in the
never-executed gap. IcMiss: line 0 25% (n=91), lines 1-14 16% (n=100).
ic_tag_hit_miss.instruction_cache_miss 20.5 per jump (more than the refills).

## Run 2: holding loop replaced by int3 (wrong path runs into the gap)

1.000 mispredicts, 30.1 L2 refills, 31.6 ic_tag misses per jump (run 1: 15.6
refills; the extra is wrong path). 12003 samples in blocks:

| Lines (64 B) | What it is | Samples per line | Completed flagged IcMiss |
|---|---|---|---|
| 16-31 (gap) | never executed, wrong path | ~550 (16: 141) | 58% overall, 56-71% on 17-22 |
| next block 0-3 | wrong path, mostly aborted | ~500 | 2-18% (mixed with real) |
| 4-14 | real path | 5-24 | too few |
| 15 | real path and wrong-path start | 1009 | 51% |

- The wrong path runs about 20 lines (1.3 KiB) past the jump.
- Flushed fetches ARE flagged, so "a flush suppresses IcMiss" is wrong.
- Real-path straight-line fetches are hardly sampled at all (unexplained), so
  whether fetches just after a redirect are flagged remains untested.
