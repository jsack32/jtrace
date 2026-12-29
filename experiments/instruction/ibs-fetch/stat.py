"""perf stat counters for each case, per 64 B of code executed.

Usage (needs root): sudo python3 -I stat.py
Also writes stat_results.txt.
"""
import os, re, subprocess, tempfile

here = os.path.dirname(os.path.abspath(__file__))
# Two passes, so the counters never have to be multiplexed.
passes = [
    ["cycles", "instructions", "ic_cache_fill_l2", "ic_cache_fill_sys"],
    ["cycles", "bp_l1_tlb_miss_l2_tlb_hit", "bp_l1_tlb_miss_l2_tlb_miss"],
]
out = []
for case in ("16_64", "16_1024", "256_64", "256_1024"):
    blocks64 = int(case.split("_")[0]) * 16  # 64 B units per lap
    out.append(case)
    for events in passes:
        with tempfile.NamedTemporaryFile("r") as f:
            run = subprocess.run(
                ["perf", "stat", "-x", ";", "-o", f.name,
                 "-e", ",".join(e + ":u" for e in events), "--",
                 "taskset", "-c", "2", os.path.join(here, "fetch_" + case)],
                capture_output=True, text=True, check=True)
            ns_per_lap = float(re.search(r"([\d.]+) ns per lap", run.stdout)[1])
            units = 3e9 / ns_per_lap * blocks64  # the program runs for 3 s
            for line in f.read().splitlines():
                p = line.split(";")
                if len(p) > 4 and p[2]:
                    value = f"{float(p[0]) / units:10.4f}" if p[0][0].isdigit() else p[0]
                    out.append(f"  {p[2]:32s} {value}  (counted {p[4]}% of the time)")
        out.append(f"  {'ns per 64 B':32s} {ns_per_lap / blocks64:10.4f}")

text = "\n".join(out) + "\n"
print(text)
path = os.path.join(here, "stat_results.txt")
with open(path, "w") as f:
    f.write(text)
if "SUDO_UID" in os.environ:
    os.chown(path, int(os.environ["SUDO_UID"]), int(os.environ["SUDO_GID"]))
