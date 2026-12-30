# Do fetch stall counters separate costly code from harmless waiting?

Recorded 2026-12-29: `sudo python3 -I stalls.py` (one run, :u counts, per 64 B).

```
per 64 B of code                            cycles  stall any back press.  DQ empty  any - back
fits, op cache                                1.33       0.33        0.00      0.00        0.32
fits, decoders (latency 112, no misses)       4.00       2.00        2.00      0.00        0.00
too big, straight (latency 112)               3.98       1.97        1.91      0.00        0.06
too big, jumpy (latency ~50)                 21.86      10.87        0.61      0.01       10.26
fits, random jumps (no misses)               25.84      14.52        0.00      0.01       14.52
too big, random jumps                        37.48      20.52        7.04      0.01       13.48
```

- `ic_stall_any - ic_stall_back_pressure` is near zero where nothing was wrong
  (0.00-0.32) and large for too-big jumpy code (10.3).
- It is also large for random jumps that fit (14.5, no misses), so it does not
  identify misses. It needs the mispredict counter beside it.
- Random jumps too big: the extra 11.6 cycles showed up as back pressure (7.0),
  so back pressure is not always harmless.
- `ic_stall_dq_empty` was about zero everywhere.

**Later withdrawn:** `../locate/` showed `any - back pressure` also large for a
data-bound loop, so it does not identify front-end cost.
