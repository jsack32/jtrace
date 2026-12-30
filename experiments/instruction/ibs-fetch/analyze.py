"""IBS Fetch fields for samples inside the generated blocks.

Usage: python3 -I analyze.py fetch_*.data
"""
import re, statistics, subprocess, sys

def perf(*args):
    return subprocess.run(["perf", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout

for data in sys.argv[1:]:
    ips = set()
    # Each block has its own label (b0, b1...), so select those and "blocks".
    for line in perf("script", "-i", data, "-F", "ip,sym,dso").splitlines():
        m = re.match(r"\s*([0-9a-f]+) (?:blocks|b\d+) \(.*/fetch_[^/]*\)", line)
        if m:
            ips.add(int(m[1], 16))
    regs, rows = {}, []
    for line in perf("report", "-i", data, "-D").splitlines():
        if line.startswith("ibs_fetch_ctl"):
            regs = {n: int(v) for n, v in re.findall(
                r"\b(Lat|Comp|IcMiss|L2Miss|L1TlbMiss|L2TlbMiss)\s+(\d+)", line)}
        elif "PERF_RECORD_SAMPLE" in line:
            m = re.search(r": 0x([0-9a-f]+) period", line)
            if m and int(m[1], 16) in ips and regs:
                rows.append(regs)
            regs = {}
    done = [r for r in rows if r.get("Comp")]
    print(f"{data}: samples {len(rows)}, completed {len(done)}")
    if not done:
        continue
    for key in ("IcMiss", "L2Miss", "L1TlbMiss", "L2TlbMiss"):
        have = [r[key] for r in done if key in r]
        print(f"  {key:10s} {100 * sum(have) / len(have):5.1f}%" if have else f"  {key:10s} absent")
    lat = sorted(r["Lat"] for r in done)
    print(f"  Lat p50 {statistics.median(lat):.0f} p90 {lat[int(.9 * (len(lat) - 1))]} max {lat[-1]}")
