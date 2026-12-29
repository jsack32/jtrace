# Is DcMissNoMabAlloc a sign of bad data here? (erratum 1293)

Recorded 2026-12-28 with `sudo sh run.sh` (CPU 2, 2 MiB pages, -c 500000);
table from `python3 -I analyze.py ws_*.data`. Loads inside chase() only.

| Working set | L1 misses | Flag set | L2Miss | DataSrc | Open reqs |
|---|---|---|---|---|---|
| 256 KiB | 4620 | 3 | 0 on 4617, 1 on 3 | none on L2 hits | 1 on 99.8% |
| 4 MiB | 4522 | 4256 (94%) | 1 exactly when flagged | flagged: cache 99.7%, DRAM 0.3% | 1 |
| 128 MiB | 4469 | 4462 | 1 exactly when flagged | flagged: DRAM 92.4%, cache 7.6% | 1 |

- Flagged samples report what the working set predicts. No sign of erratum 1293.
- In these runs the flag matched L2Miss exactly. It does not always: the chains
  recording has unflagged loads with L2Miss 1.
- What the flag means is still unknown.
- Only tested with one load in flight; says little about the open-miss count
  under overlap (see independent-loads).
