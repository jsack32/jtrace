# Random jumps between 64 B blocks (fetches that cannot be prefetched early)

Recorded 2026-12-28: `sh build.sh`, `sudo sh run.sh`, `python3 -I analyze.py`.
One run each, user-mode counters, CPU 2.

| Per block | 16 KiB | 256 KiB |
|---|---|---|
| cycles | 25.8 | 37.3 |
| branch mispredicts | 0.99 | 1.00 |
| L1i refills from L2 | 0.001 | 13.4 |
| ic_fetch_stall.ic_stall_any (cycles) | 14.6 (57%) | 20.4 (55%) |

- ic_stall_any is large with no icache misses, so it is not a miss signal by itself.
- 13.4 refills per block against 0.875 needed: the front end fetches far past
  the jump (hypothesis, as in ibs-fetch).
- IBS 256 KiB: every user sample is 64 B aligned (so were ibs-fetch samples), so
  second halves are never seen. 22% of fetches completed. Of those, IcMiss 0.2%,
  PhyAddrValid 0.4%, latency p50 14 / p90 31. Expected most to miss.
- IBS 16 KiB: no samples in the blocks. 11911 of 12525 are at five kernel
  addresses (ffffffffa4d04200-4440), the rest zero. Unexplained.
