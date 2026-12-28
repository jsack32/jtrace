# IBS: pointer chase, 4 KiB pages

`sudo perf mem record -o chase_small.data -- taskset -c 2 ./pointer_chasing small`
42355 samples, 0 lost. Filtered to chase loads (main+0x514, main+0x544): 13111.

| Data source | Share | | TLB | Share |
|---|---|---|---|---|
| RAM | 95.5% | | L2 miss | 94.1% |
| "core, same node any cache" | 4.4% | | L2 hit | 5.7% |
| L2 | 0.1% | | L1 hit | 0.2% |

Predicted: TLB L2 miss ~15/16 = 93.8%. L3 hit "near zero" (best case 1/8).
Run times: 119.3-129.3 ns/load while recording.

## 2 MiB pages (chase_huge.data)

37097 samples; chase loads: 11789. All 128 MiB in huge pages.
RAM 94.9%, any cache 4.9%, L2 0.2%. TLB: L1 hit 98.1%, L2 hit 1.9%, L2 miss 0%.
Run times under recording: 101.9-112.1 ns/load (mean 107.8).
