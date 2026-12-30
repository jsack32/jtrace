# Does the op cache change what IBS Fetch reports? (user's idea: yes)

Recorded 2026-12-29 (run from `../hot-jumpy/run.sh`), `python3 -I analyze.py`.
Both programs are 24 KiB of straight blocks, fit L1i, and refill almost nothing.
Only the instruction count differs. One run each, completed fetches.

| | 8-byte NOPs | 4-byte NOPs |
|---|---|---|
| Served from | op cache (99.7% hit, IPC 5.96) | L1i and decoders (0.1% hit, IPC 3.95) |
| PhyAddrValid | 33.5% | 99.8% |
| IcMiss, all samples | 1.9% | 0.0% |
| IcMiss among valid | 5.8% | 0.0% |

The false flags and missing valid bit on cached code come with the op cache.

No bit says so directly. Bits set in ibs_fetch_ctl were 48-52, 56, 57 in both;
bit 60 (IbsFetchOcMiss) never, and CPUID Fn8000_001B_EAX = 0x3fd (bit 11 = 0).
Latency differed (op cache 26-27 cycles, decoders 112), but other tests show
decoder-path code at 19, so it is not a general marker.

## IBS Op (`sudo sh run_op.sh`, `python3 -I analyze_op.py`)

74164 and 50989 program samples. Bits differing by over 1 point: timing counters
in ibs_op_data, CurCnt in ibs_op_ctl, and ibs_op_data2 bit 0 (100% against 0%).
The last is stale: data2 was 0x23 on every op_8 sample and 0x22 on every op_4
sample, kernel included, with almost no loads. No op cache signal.
