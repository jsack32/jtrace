# IBS Op field reference (checked 2026-12-28)

No document for our model (19h, 40h-4Fh) was obtained. Each entry names its source.

- [PPR17] Family 17h PPR, models 01h/08h (Zen 1, unofficial mirror):
  https://kolegite.com/EE_library/datasheets_and_manuals/CPU/AMD_EPYC/Programming_manual_17h.pdf
- [RG] Revision Guide 56683 rev 1.08, Family 19h models 00h-0Fh (Zen 3, not 3+):
  https://www.amd.com/content/dam/amd/en/documents/processor-tech-docs/revision-guides/56683.pdf
- [SOG] Software Optimization Guide 56665, Family 19h (mirror on kib.kiev.ua)

| Field | Meaning | Source |
|---|---|---|
| DcMissLat | Cycles from L1D miss detected to data delivered to the core. Not valid for writes or prefetches. Not load-to-use latency. | PPR17 |
| OpDcMissOpenMemReqs | Allocated MABs when the tagged op's MAB is deallocated, including its own. 0 = no information. | PPR17 |
| MAB limit | 24 outstanding L1D misses. The 6-bit field could hold 63, so the cap is the hardware's. | SOG |
| TlbRefillLat | Cycles from L1 DTLB refill trigger to fill complete. | PPR17 |
| TagToRetCtr | Cycles from tag to retire. | PPR17 |
| CompToRetCtr | Cycles from completion to retire. | PPR17 |
| L2Miss | The op missed L2, whether or not it initiated the request. | PPR17 |
| DcMissNoMabAlloc | No definition found. Name in kernel header only. | - |

## Errata (documented for 00h-0Fh; unknown for our model)

- 1293: with DcMissNoMabAlloc or SwPf set, DataSrc (OP_DATA2), L2Miss and
  OpDcMissOpenMemReqs may be wrong. The kernel applies this only to models <= 0Fh.
- 1391: DcMissLat may overcount. It has if it exceeds TagToRet - CompToRet; use
  the smaller of the two.

## On our recordings (`check_errata.py`)

| | chains | chase |
|---|---|---|
| Load misses | 23880 | 15325 |
| DcMissNoMabAlloc set | 23759 | 15296 |
| DcMissLat > TagToRet - CompToRet | 8 | 2 |
| OpDcMissOpenMemReqs max | 24 | 7 |

DcMissNoMabAlloc is set on over 99% of load misses, so applying 1293 here would
discard nearly everything. OpDcMissOpenMemReqs still followed the chain count,
which suggests it is usable on 44h, but this is not confirmed.

Update: a working-set test found no sign of 1293 on 44h (`../mab-flag/results.md`).
Do not discard flagged samples on this chip.
