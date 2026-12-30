# IBS Fetch on code of known size

Recorded 2026-12-28: `sh build.sh`, `sudo sh run.sh` (CPU 2, rand_en, -c 500000),
`python3 -I analyze.py fetch_*.data`. Code is blocks of 8-byte NOPs chained by
direct jumps in shuffled order. One run each. Completed fetches only.
ns per 64 B is from a separate unsampled run.

| Total / block | ns per 64 B | Samples | IcMiss | L2Miss | L1TlbMiss | L2TlbMiss | Lat p50 |
|---|---|---|---|---|---|---|---|
| 16 KiB / 64 B | 0.28 | 22152 | 2.5% | 0% | 0% | 15.3% | 24 |
| 16 KiB / 1 KiB | 0.31 | 21087 | 2.8% | 0% | 0% | 32.2% | 26 |
| 256 KiB / 64 B | 4.86 | 12840 | 0.2% | 0% | 0% | 0.2% | 19 |
| 256 KiB / 1 KiB | 0.94 | 7343 | 98.6% | 0% | 0% | 99.5% | 112 |

- Predicted (IcMiss): ~0, ~50%, well below 50%. The last two were wrong.
- L2TlbMiss with L1TlbMiss always 0 contradicts the definitions. Do not use.
- At 16 KiB, "miss" samples have the same latency as hits: likely false
  (Zen 3 erratum 1238 is exactly this; unknown for 44h).
- 256 KiB / 64 B is slowest but reports almost no misses. Unexplained.
- IcMiss is not yet trustworthy. Next: compare with `perf stat` counters.

## Cross-check against ITLB refill latency (completed fetches)

- IbsItlbRefillLat is 0 on every L2TlbMiss sample (one outlier of 65535 without
  it). No sign that any of them was a real TLB miss.
- L2TlbMiss equals PhyAddrValid on every sample.
- IcMiss is only ever set when PhyAddrValid is set. So in 256 KiB / 64 B, where
  PhyAddrValid is almost always 0, "IcMiss 0" may mean "not reported", not "hit".
  A hypothesis, untested.

## perf stat (`sudo python3 -I stat.py`, user mode, one run, `stat_results.txt`)

| Total / block | cycles per 64 B | L1i refills from L2 per 64 B | ITLB misses (L2 hit or miss) |
|---|---|---|---|
| 16 KiB / 64 B | 1.20 | 0.0001 | ~0 |
| 16 KiB / 1 KiB | 1.33 | 0.0001 | ~0 |
| 256 KiB / 64 B | 21.6 | 9.19 | ~0 |
| 256 KiB / 1 KiB | 3.98 | 0.97 | ~0 |

- No ITLB misses anywhere, so IBS L2TlbMiss (up to 99.5%) is wrong.
- At 16 KiB almost nothing is refilled, so IBS IcMiss 2.5-2.8% is false.
- 256 KiB / 64 B pulls ~9 lines per line executed. Hypothesis: the front end
  prefetches straight past the jump. Untested. Test: same blocks chained in
  address order.
- Refills include prefetches, so this does not show whether fetch had to wait.

Correction: the Model 51h manual says to ignore L2TlbMiss when L1TlbMiss is 0.
L1TlbMiss was 0 on every sample, so applying that rule gives no ITLB misses,
matching perf stat. The bit is not wrong; we read it without the rule.
