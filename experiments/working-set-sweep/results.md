# Working-set sweep

`taskset -c 2 ./working_set_sweep > working_set_sweep.csv`
One run, median of 5 trials per point, governor powersave, desktop programs running.

Observed: ~1.2 ns to 32 KiB; ~3 ns at 48-256 KiB; ~8-12 ns at 768 KiB-3 MiB;
noisy rise from 4 to 16 MiB; ~96-120 ns from 24 MiB.
4-16 MiB is noisy and non-monotonic: repeat before interpreting.
TLB effects are a hypothesis: no IBS or PMU data collected for this sweep.

## Quiet reruns (quiet_run1-3.csv)

Programs closed, governor performance (restored to powersave after). Both changed
together, so their effects can't be separated. The 4-16 MiB noise disappeared.

2 MiB pages: ~1.02 ns to 32 KiB; 2.66-2.75 ns at 48-512 KiB; 8-9.5 ns at
768 KiB-12 MiB; 11.3-11.9 ns at 16 MiB; 49 ns at 24 MiB; ~106 ns at 256 MiB.

4 KiB minus 2 MiB: +2-3 ns at 384-512 KiB; +1-2 ns at 768 KiB-8 MiB; +9 ns at
12 MiB; +19 ns at 16 MiB; +6-13 ns from 24 MiB up.

Untested hypothesis: the 12-16 MiB gap comes from 4 KiB physical page placement
causing early L3 conflict misses. Needs IBS data source at those sizes.
