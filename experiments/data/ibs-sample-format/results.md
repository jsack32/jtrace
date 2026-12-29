# IBS Op raw sample format (Zen 3+, kernel 7.0)

Raw registers need `perf record -R`; `perf mem record` did not keep them.
`chains_raw.data`: independent_loads under `-c 1000000 -R -d -W`.
Table: `python3 -I analyze_raw.py chains_raw.data` -> chains_raw_summary.txt

- OpDcMissOpenMemReqs tracks the chain count up to ~16 and tops out at 24.
  Fits a 24-entry miss buffer. Field definition not yet checked against AMD docs.
- TagToRetCtr / DcMissLat (medians) falls from 18 (1 chain) to 1.5 (48).
- DataSrc printed "DRAM" on non-load and L1-hit samples: check LdOp and the miss
  bits before using it.
- L1-hit load sample had DcMissLat 0.
