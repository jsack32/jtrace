"""IBS Fetch by block half, and counters per block. Usage: python3 -I analyze.py"""
import os, re, statistics, subprocess

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def perf(*args):
    return subprocess.run(["perf", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout

for kib in (16, 256):
    data = f"random_{kib}.data"
    ips = set()
    for line in perf("script", "-i", data, "-F", "ip,sym,dso").splitlines():
        m = re.match(r"\s*([0-9a-f]+) (?:blocks|b\d+) \(.*/random_\d+\)", line)
        if m:
            ips.add(int(m[1], 16))
    regs, rows = {}, []
    for line in perf("report", "-i", data, "-D").splitlines():
        if line.startswith("ibs_fetch_ctl"):
            regs = {n: int(v) for n, v in re.findall(
                r"\b(Lat|Comp|IcMiss|PhyAddrValid)\s+(\d+)", line)}
        elif "PERF_RECORD_SAMPLE" in line:
            m = re.search(r": 0x([0-9a-f]+) period", line)
            if m and int(m[1], 16) in ips and regs:
                rows.append((int(m[1], 16), regs))
            regs = {}
    print(f"{kib} KiB: samples {len(rows)}")
    for half, name in ((0, "first half "), (1, "second half")):
        all_ = [r for ip, r in rows if (ip % 64) // 32 == half]
        done = [r for r in all_ if r.get("Comp")]
        if not done:
            print(f"  {name}: none completed of {len(all_)}")
            continue
        lat = sorted(r["Lat"] for r in done)
        pct = lambda k: 100 * sum(r.get(k, 0) for r in done) / len(done)
        print(f"  {name}: completed {len(done)} of {len(all_)}  IcMiss {pct('IcMiss'):5.1f}%"
              f"  PhyAddrValid {pct('PhyAddrValid'):5.1f}%  Lat p50 {statistics.median(lat):.0f}"
              f" p90 {lat[int(.9 * (len(lat) - 1))]}")
    blocks = int(open(f"stat_{kib}.txt").read().split()[1])
    for line in open(f"stat_{kib}.csv"):
        p = line.strip().split(";")
        if len(p) > 4 and p[2]:
            v = f"{float(p[0]) / blocks:8.3f}" if p[0][0].isdigit() else p[0]
            print(f"  per block  {p[2]:36s} {v}  (counted {p[4]}%)")
