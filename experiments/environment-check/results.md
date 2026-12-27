# Milestone 0 results

IBS Op smoke test: `sudo perf record -e ibs_op// -c 100000 -a -- sleep 3`
3182 samples, 0 lost. Kernel addresses unresolved in non-root `perf report`.
IBS Fetch: PMU present, sampling not yet tested.
