"""Flag, L2Miss, DataSrc and open-miss counts for loads in chase().

Usage: python3 -I analyze.py ws_*.data
"""
import collections, re, subprocess, sys

def perf(*args):
    return subprocess.run(["perf", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout

def dist(rows, key):
    c = collections.Counter(r.get(key, 0) for r in rows)
    return " ".join(f"{k}:{100 * v / len(rows):.1f}%" for k, v in sorted(c.items()))

for data in sys.argv[1:]:
    ips = set()
    for line in perf("script", "-i", data, "-F", "ip,sym").splitlines():
        m = re.match(r"\s*([0-9a-f]+) .*\bchase\b", line)
        if m:
            ips.add(int(m[1], 16))
    regs, loads = {}, []
    for line in perf("report", "-i", data, "-D").splitlines():
        if line.startswith("ibs_op_ctl"):
            regs = {}
        elif line.startswith("ibs_op_data"):
            regs.update((n, int(v)) for n, v in re.findall(
                r"\b(LdOp|DcMiss|L2Miss|DcMissNoMabAlloc|OpDcMissOpenMemReqs|DataSrc)\s+(\d+)", line))
        elif "PERF_RECORD_SAMPLE" in line:
            m = re.search(r": 0x([0-9a-f]+) period", line)
            if m and int(m[1], 16) in ips and regs.get("LdOp"):
                loads.append(regs)
            regs = {}
    miss = [r for r in loads if r.get("DcMiss")]
    print(f"{data}: chase loads {len(loads)}, L1 misses {len(miss)}")
    for flag in (0, 1):
        g = [r for r in miss if r.get("DcMissNoMabAlloc") == flag]
        print(f"  NoMabAlloc={flag}: {len(g)}")
        if g:
            for key in ("L2Miss", "DataSrc", "OpDcMissOpenMemReqs"):
                print(f"    {key:20s} {dist(g, key)}")
