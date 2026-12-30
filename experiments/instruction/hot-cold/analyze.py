"""Which region does IBS Fetch blame for misses? Usage: python3 -I analyze.py"""
import collections, os, re, subprocess

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def perf(*args):
    return subprocess.run(["perf", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout

region_of = {}
for line in perf("script", "-i", "hc.data", "-F", "ip,sym,dso").splitlines():
    m = re.match(r"\s*([0-9a-f]+) (\w+) \(.*/hot_cold\)", line)
    if m:
        region_of[int(m[1], 16)] = m[2]
regs, count = {}, collections.defaultdict(collections.Counter)
for line in perf("report", "-i", "hc.data", "-D").splitlines():
    if line.startswith("ibs_fetch_ctl"):
        regs = {n: int(v) for n, v in re.findall(r"\b(Comp|IcMiss|PhyAddrValid)\s+(\d+)", line)}
    elif "PERF_RECORD_SAMPLE" in line:
        m = re.search(r": 0x([0-9a-f]+) period", line)
        name = m and region_of.get(int(m[1], 16))
        if name and regs.get("Comp"):
            c = count[name]
            c["done"] += 1
            c["valid"] += regs["PhyAddrValid"]
            c["miss"] += regs["IcMiss"]
        regs = {}

total_miss = sum(c["miss"] for c in count.values()) or 1
print("region         completed   valid  flagged | flagged/all  flagged/valid  share of all flags")
for name in ("hot", "cold_straight", "cold_jumpy", "gap1", "gap2", "gap3"):
    c = count[name]
    if not c["done"]:
        continue
    rate = f"{100 * c['miss'] / c['valid']:10.1f}%" if c["valid"] else "         - "
    print(f"{name:14s} {c['done']:9d} {c['valid']:7d} {c['miss']:8d} | "
          f"{100 * c['miss'] / c['done']:9.1f}%  {rate}  {100 * c['miss'] / total_miss:12.1f}%")

# One round runs the hot loop and both cold regions (2048 lines each).
rounds = int(open("stat.txt").read().split()[1])
for line in open("stat.csv"):
    p = line.strip().split(";")
    if len(p) > 4 and p[2]:
        v = f"{float(p[0]) / rounds:10.1f}" if p[0][0].isdigit() else p[0]
        print(f"  per round  {p[2]:28s} {v}  (counted {p[4]}%)")
