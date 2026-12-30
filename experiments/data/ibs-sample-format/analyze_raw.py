"""Raw IBS Op fields per chain count. Usage: python3 analyze_raw.py chains_raw.data

Counts only loads that missed L2 inside chase<>, which leaves out stack-spill hits.
"""
import collections, re, statistics, subprocess, sys

def perf(*args):
    return subprocess.run(["perf", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout

data = sys.argv[1]
chains = {}  # instruction address -> chain count, taken from the chase<> symbol
for line in perf("script", "-i", data, "-F", "ip,sym").splitlines():
    m = re.match(r"\s*([0-9a-f]+) .*chase<.*integer_sequence<unsigned long, ([^>]*)>", line)
    if m:
        chains[int(m[1], 16)] = m[2].count(",") + 1

rows, regs = collections.defaultdict(list), {}
fields = "LdOp|L2Miss|OpDcMissOpenMemReqs|DcMissLat|TagToRetCtr"
for line in perf("report", "-i", data, "-D").splitlines():
    if line.startswith("ibs_op_ctl"):
        regs = {}
    elif line.startswith("ibs_op_data"):  # register lines precede their sample
        regs.update((n, int(v)) for n, v in re.findall(rf"\b({fields})\s+(\d+)", line))
    elif "PERF_RECORD_SAMPLE" in line:
        m = re.search(r": 0x([0-9a-f]+) period", line)
        k = m and chains.get(int(m[1], 16))
        if k and regs.get("LdOp") and regs.get("L2Miss"):
            rows[k].append(regs)
        regs = {}

print("chains samples | open_reqs mean p50 p90 max | DcMissLat p50 | TagToRet p50 | ratio")
for k in sorted(rows):
    r = rows[k]
    o = sorted(x["OpDcMissOpenMemReqs"] for x in r)
    lat = statistics.median(x["DcMissLat"] for x in r)
    tag = statistics.median(x["TagToRetCtr"] for x in r)
    print(f"{k:6d} {len(r):7d} | {statistics.mean(o):9.1f} {o[len(o)//2]:4d} "
          f"{o[int(.9*(len(o)-1))]:3d} {o[-1]:3d} | {lat:13.0f} | {tag:12.0f} | {tag/lat:5.1f}")
