"""Does running from the op cache change what IBS Fetch reports? Usage: python3 -I analyze.py"""
import os, re, subprocess

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def perf(*args):
    return subprocess.run(["perf", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout

for width in (8, 4):
    data = f"op_{width}.data"
    ips = set()
    for line in perf("script", "-i", data, "-F", "ip,sym,dso").splitlines():
        m = re.match(r"\s*([0-9a-f]+) blocks \(.*/op_\d\)", line)
        if m:
            ips.add(int(m[1], 16))
    regs, done = {}, []
    for line in perf("report", "-i", data, "-D").splitlines():
        if line.startswith("ibs_fetch_ctl"):
            regs = {n: int(v) for n, v in re.findall(r"\b(Comp|IcMiss|PhyAddrValid)\s+(\d+)", line)}
        elif "PERF_RECORD_SAMPLE" in line:
            m = re.search(r": 0x([0-9a-f]+) period", line)
            if m and int(m[1], 16) in ips and regs.get("Comp"):
                done.append(regs)
            regs = {}
    valid = sum(r["PhyAddrValid"] for r in done)
    miss = sum(r["IcMiss"] for r in done)
    print(f"{width}-byte NOPs: completed samples {len(done)}, PhyAddrValid {100 * valid / max(len(done), 1):.1f}%,"
          f" flagged {100 * miss / max(len(done), 1):.1f}%, flagged among valid {100 * miss / max(valid, 1):.1f}%")
    c = {}
    for line in open(f"stat_{width}.csv"):
        p = line.strip().split(";")
        if len(p) > 4 and p[2] and p[0][0].isdigit():
            c[p[2].removesuffix(":u")] = float(p[0])
    ns_per_lap = float(open(f"stat_{width}.txt").read().split()[0])
    lines = 3e9 / ns_per_lap * 384
    hit, mis = c["op_cache_hit_miss.op_cache_hit"], c["op_cache_hit_miss.op_cache_miss"]
    print(f"    instructions per cycle {c['instructions'] / c['cycles']:.2f}, op cache hit {100 * hit / (hit + mis):.1f}%,"
          f" L2 refills per line {c['ic_cache_fill_l2'] / lines:.4f}")
