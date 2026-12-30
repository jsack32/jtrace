"""Do the two kinds of fetch stall separate costly code from harmless waiting?

Counts per 64 B of code, on programs already built in ../ibs-fetch and ../opcache.
Usage (needs root): sudo python3 -I stalls.py    Also writes results.txt.
"""
import os, re, subprocess, tempfile

here = os.path.dirname(os.path.abspath(__file__))
CASES = (  # label, program, 64 B units per lap
    ("fits, op cache", "ibs-fetch/fetch_16_1024", 16 * 16),
    ("fits, decoders (latency 112, no misses)", "opcache/op_4", 24 * 16),
    ("too big, straight (latency 112)", "ibs-fetch/fetch_256_1024", 256 * 16),
    ("too big, jumpy (latency ~50)", "ibs-fetch/fetch_256_64", 256 * 16),
    ("fits, random jumps (no misses)", "random-jump/random_16", None),
    ("too big, random jumps", "random-jump/random_256", None),
)
EVENTS = ("cycles", "ic_fetch_stall.ic_stall_any", "ic_fetch_stall.ic_stall_back_pressure",
          "ic_fetch_stall.ic_stall_dq_empty")

out = [f"{'per 64 B of code':42s} {'cycles':>7s} {'stall any':>10s} {'back press.':>11s} {'DQ empty':>9s} {'any - back':>11s}"]
for label, program, units_per_lap in CASES:
    with tempfile.NamedTemporaryFile("r") as f:
        run = subprocess.run(["perf", "stat", "-x", ";", "-o", f.name, "-e",
                              ",".join(e + ":u" for e in EVENTS), "--", "taskset", "-c", "2",
                              os.path.join(here, "..", program)],
                             capture_output=True, text=True, check=True)
        if units_per_lap:
            units = 3e9 / float(re.search(r"([\d.]+) ns per lap", run.stdout)[1]) * units_per_lap
        else:  # the random-jump programs print the number of 64 B blocks run
            units = int(re.search(r"blocks (\d+)", run.stdout)[1])
        got = {}
        for line in f.read().splitlines():
            p = line.split(";")
            if len(p) > 4 and p[2]:
                got[p[2].removesuffix(":u")] = float(p[0]) / units if p[0][0].isdigit() else float("nan")
    c, a, b, d = (got.get(e, float("nan")) for e in EVENTS)
    out.append(f"{label:42s} {c:7.2f} {a:10.2f} {b:11.2f} {d:9.2f} {a - b:11.2f}")

text = "\n".join(out) + "\n"
print(text)
path = os.path.join(here, "results.txt")
with open(path, "w") as f:
    f.write(text)
if "SUDO_UID" in os.environ:
    os.chown(path, int(os.environ["SUDO_UID"]), int(os.environ["SUDO_GID"]))
