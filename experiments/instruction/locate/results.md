# Which method blames the right region?

Recorded 2026-12-29: `sh build.sh`, `sudo sh run.sh`, `python3 -I analyze.py`.
One run of each of the three passes. True time shares from lfence+rdtsc.

```
samples: {'stallany': 18468, 'cycles': 13576, 'backp': 54269, 'mispred': 8927, 'refill': 5498}

COUNTER SAMPLING: share of each event that landed in each region (%)
region         true time |  cycles  refills  mispred |  waiting  waiting/cycles
hot                  3.7 |     3.6      0.7      0.1 |      3.8           29.0%
cold_straight        5.5 |     5.4     29.4      0.0 |      3.1           16.3%
cold_jumpy           6.2 |     6.3     52.8      0.0 |      7.0           31.1%
jumpy_fixed          8.7 |     8.7      7.9      0.0 |     10.8           34.8%
jumpy_random        37.2 |    36.9      6.8     97.6 |     21.1           16.0%
data_chase          38.7 |    38.0      0.8      1.9 |     52.4           38.7%
elsewhere            0.0 |     1.1      1.6      0.4 |      1.8           46.9%

WHERE IS BACK PRESSURE FROM? (second pass; per region)
samples: {'dfill': 1052, 'cycles': 14033, 'dispb': 1889, 'backp': 62126, 'dispa': 6380}
region         true time | back pressure dispatch stall A      B (% of cycles) | share of data fills
hot                  3.8 |          27.3              0.0    0.1               |                 2.2
cold_straight        5.4 |          49.3              0.0    0.0               |                 0.0
cold_jumpy           6.1 |          35.7              0.0    0.0               |                 0.0
jumpy_fixed          8.9 |          56.4              0.0   54.4               |                 0.1
jumpy_random        36.8 |          23.5              0.0    4.5               |                 0.2
data_chase          38.9 |          65.0             60.1    0.2               |                84.6
elsewhere            0.0 |          27.6             16.1   16.4               |                12.9

IBS FETCH
region         true time |  samples  readable  called miss
hot                  3.9 |     6510      1258         3.2%
cold_straight        5.4 |     8910      1686        97.6%
cold_jumpy           6.3 |     1224        62        69.4%
jumpy_fixed          8.5 |     9606      1869         2.6%
jumpy_random        38.7 |    26302         2        50.0%
data_chase          37.3 |       41        11         0.0%
```

- Counter-sampled cycles match true time within 1.1 points in every region, so
  skid did not move time across region boundaries. Both of us had predicted
  cold_jumpy would be misblamed. Says nothing about skid inside a region.
- Mispredicts: 97.6% on jumpy_random.
- Data side: data_chase has 60% of cycles in dispatch stall (0xae) and 85% of
  data fills; instruction-side regions have none.
- jumpy_fixed: 54% dispatch stall (0xaf), no fills. Its blocks are one chain of
  dependent arithmetic, so it really is execution-bound.
- IBS rule: cold_straight 97.6%, cold_jumpy 69.4%, hot 3.2%, jumpy_fixed 2.6%,
  data_chase 0% (11 readable), jumpy_random 2 readable. Same code as earlier
  tests, so not independent validation.
- "stall any - back pressure" FAILED: 39% for data_chase (no fetch problem), 16%
  for jumpy_random. Back pressure for one region also differed between passes
  (cold_jumpy 16% and 36% of cycles).
