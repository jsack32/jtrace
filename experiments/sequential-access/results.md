# Sequential access, traversal only

`sequential_timed{,_scalar} small|huge`, pinned to CPU 2, governor powersave.
6 runs per configuration in alternating order, 5 trials each (sequential_timed_results.txt).

| Build | Pages | ns/load | GB/s |
|---|---|---|---|
| vectorized (SSE2) | 4 KiB | 0.280 | 28.6 |
| vectorized (SSE2) | 2 MiB | 0.243 | 33 |
| scalar | 4 KiB | 0.383 | 20.9 |
| scalar | 2 MiB | 0.310 | 25.8 |

Values are the median of the 6 run medians. Huge-page use was requested with
madvise but not verified in this program. No IBS data collected.
