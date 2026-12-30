# Latency filter for IcMiss (user's idea)

2026-12-29. No new recordings. Completed samples with PhyAddrValid=1.

```
recording / region                           truth    | flagged  p10  p50  p90 | not flagged  p10  p50  p90
ibs-fetch/fetch_16_64 blocks                 cached   |     543   24   24   24 |        2839   24   24   31 |
ibs-fetch/fetch_16_1024 blocks               cached   |     589   26   27   27 |        6202   26   27   27 |
opcache/op_8 blocks                          cached   |     810   26   27   27 |       13228   26   27   27 |
opcache/op_4 blocks                          cached   |      12  101  112  112 |       34463  112  112  112 |
hot-cold/hc cold_jumpy                       missing  |     110   51   77  112 |          60   69  105  122 |
hot-cold/hc cold_straight                    missing  |   11206  109  112  112 |          12   98  110  112 |
hot-cold/hc hot                              cached   |     798   27   27  112 |        7260   26   27   27 |
hot-jumpy/hj cold_jumpy                      missing  |      61   50   68   98 |          21   47   71   89 |
hot-jumpy/hj cold_straight                   missing  |    2748  109  112  112 |          17  107  112  112 |
hot-jumpy/hj hjf_blocks                      cached   |     388   55   64   81 |        3076   55   62   85 |
hot-jumpy/hj hot                             cached   |     309   26   27  112 |        1521   26   27   28 |
ibs-fetch/fetch_256_64 blocks                missing  |      23   45   51   66 |           9   35   62   80 |
ibs-fetch/fetch_256_1024 blocks              missing  |    7238  106  112  112 |          69  119  132  135 |
random-jump/random_256 blocks                missing  |       7   29   37   40 |           6   29   36   39 |
mispredict-lines/lines blocks                missing  |    2108   56   67   76 |         456   28   57   70 |

If the rule is 'flagged AND latency above T':
    T   true flags kept (missing code)   false flags kept (cached code)
    0                  100.0% of 23501                   100.0% of 3449
   19                  100.0% of 23501                   100.0% of 3449
   26                  100.0% of 23501                    69.8% of 3449
   30                   99.9% of 23501                    24.5% of 3449
   50                   99.2% of 23501                    24.0% of 3449
  100                   85.6% of 23501                     7.6% of 3449
  112                    0.7% of 23501                     0.2% of 3449
  150                    0.0% of 23501                     0.0% of 3449

=== per region
cached   ibs-fetch/fetch_16_64 blocks                 valid=  3382  IcMiss  16.1%   IcMiss and lat>30   0.5%
cached   ibs-fetch/fetch_16_1024 blocks               valid=  6791  IcMiss   8.7%   IcMiss and lat>30   0.0%
cached   opcache/op_8 blocks                          valid= 14038  IcMiss   5.8%   IcMiss and lat>30   0.3%
cached   opcache/op_4 blocks                          valid= 34475  IcMiss   0.0%   IcMiss and lat>30   0.0%
cached   hot-cold/hc hot                              valid=  8058  IcMiss   9.9%   IcMiss and lat>30   3.9%
cached   hot-jumpy/hj hjf_blocks                      valid=  3464  IcMiss  11.2%   IcMiss and lat>30  11.2%
cached   hot-jumpy/hj hot                             valid=  1830  IcMiss  16.9%   IcMiss and lat>30   4.2%
missing  hot-cold/hc cold_straight                    valid= 11218  IcMiss  99.9%   IcMiss and lat>30  99.9%
missing  hot-cold/hc cold_jumpy                       valid=   170  IcMiss  64.7%   IcMiss and lat>30  64.7%
missing  hot-jumpy/hj cold_straight                   valid=  2765  IcMiss  99.4%   IcMiss and lat>30  99.4%
missing  hot-jumpy/hj cold_jumpy                      valid=    82  IcMiss  74.4%   IcMiss and lat>30  74.4%
missing  ibs-fetch/fetch_256_64 blocks                valid=    32  IcMiss  71.9%   IcMiss and lat>30  71.9%
missing  ibs-fetch/fetch_256_1024 blocks              valid=  7307  IcMiss  99.1%   IcMiss and lat>30  99.1%
missing  random-jump/random_256 blocks                valid=    13  IcMiss  53.8%   IcMiss and lat>30  46.2%
missing  mispredict-lines/lines blocks                valid=  2564  IcMiss  82.2%   IcMiss and lat>30  81.8%
```

- Per region, `IcMiss and latency > 30`: cached code 0-11.2%, missing code
  46.2-99.9% (46% from 13 samples). Without the filter: 0-17% and 54-99.9%.
- Within a region, flagged and unflagged samples have the same latency, so it
  does not confirm one sample. The 30 was chosen after seeing this data.
- The share is not a cost: straight code that misses is 99% and cheap, jumpy
  code 72% and about 5 times dearer per line (`../ibs-fetch/results.md`).
