# Independent vs dependent loads

`taskset -c 2 ./independent_loads > independent_loads.csv`
128 MiB, 2 MiB pages, one run, median of 5, governor powersave.

ns per load: 1: 114 (min 102), 2: 51.6, 4: 25.4, 8: 11.7, 12: 8.1, 14: 6.9,
16: 6.2, 20: 5.1, 24: 4.5, 28: 4.15, 32: 4.08, 48: 4.09.

No break at 14-16 chains (register limit). Flat from about 28 chains, at about
25 loads in flight if latency stays near 100 ns. Consistent with a miss-buffer
limit, not proven: no PMU data collected.
The 1-chain point is noisy; 8x from it exceeds ideal, so don't use it as a baseline.

## IBS (chains.data, 76711 samples)

Second run while recording: 1 chain 102.9 ns (stable), 2: 47.1, 4: 23.7, 8: 11.7.
So the 1-chain excess is repeatable, not noise as first noted above.

Median IBS latency of RAM loads (cycles): 1: 474, 2: 389, 4: 408, 8: 411,
12: 415, 16: 418, 20: 421, 24: 432, 28: 473, 32: 501, 48: 552.
Excluding L1 hits (stack spills), over 90% of loads came from RAM throughout.
Why 1 chain is slower per load is unexplained.

## Run-order test (order_test.csv)

Same binary logic, with 1 and 2 chains measured again at the end.
1 chain: 114.9 first, 101.5 last. 2 chains: 48.6, 46.8. Run order biases results.
101.5 is still more than 2 x 46.8, so part of the 1-chain excess is unexplained.
