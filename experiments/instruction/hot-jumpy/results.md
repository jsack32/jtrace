# Hot, jumpy code: fixed against random jumps

Recorded 2026-12-29: `sh build.sh`, `sudo sh run.sh`, `python3 -I analyze.py`.
16 blocks of 64 B per region (small enough for the op cache), each followed by 32
never-run lines. 2051 mispredicts per round.

| Region | Samples | PhyAddrValid, completed | Flagged among valid |
|---|---|---|---|
| hot (straight) | 9604 | 57.8% | 16.9% |
| jumpy fixed, blocks | 17400 | 57.1% | 11.1% |
| jumpy fixed, gaps (never run) | 74 | 50.0% | 42.9% (n small) |
| jumpy random, blocks | **0** | - | - |
| jumpy random, gaps (never run) | 42744 | 0.1% (aborted: 24.1%) | 62.5% |
| cold_straight | 14244 | 59.1% | 99.4% |
| cold_jumpy | 800 | 41.8% | 74.4% |

- Predictable jumpy code was sampled and behaved like the straight hot loop.
- The random-jump blocks ran every round and were never sampled. Half of all
  samples were never-run code, mostly 14-16 lines past a block.
- User's idea (PhyAddrValid unset on wrong-path fetches): fits here (0.1%), but
  not in mispredict-lines (67% on never-run code). Not a reliable rule.
