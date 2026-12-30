"""Does requiring latency > 30 cycles remove false IcMiss flags? Usage: python3 -I analyze.py

Reads the IBS Fetch recordings of the other tests (the .data files are not in git).
"""
import collections, os, re, subprocess

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
def perf(*a):
    return subprocess.run(["perf", *a], capture_output=True, text=True, errors="replace").stdout

FILES = ["ibs-fetch/fetch_16_64.data", "ibs-fetch/fetch_16_1024.data", "opcache/op_8.data", "opcache/op_4.data",
         "hot-cold/hc.data", "hot-jumpy/hj.data", "ibs-fetch/fetch_256_64.data", "ibs-fetch/fetch_256_1024.data",
         "random-jump/random_256.data", "mispredict-lines/lines.data"]

def region(f, sym):
    if f.startswith(("hot-cold", "hot-jumpy")):
        return {"hot": "cached", "hjf_blocks": "cached", "cold_straight": "missing", "cold_jumpy": "missing"}.get(sym)
    if sym in ("main", "run_blocks") or sym.startswith("["):
        return None
    if f.startswith("opcache") or "fetch_16_" in f:
        return "cached"
    return "missing"

pooled = collections.defaultdict(list)  # (truth, flagged) -> latencies
print(f"{'recording / region':44s} {'truth':8s} | {'flagged':>7s} {'p10':>4s} {'p50':>4s} {'p90':>4s} | {'not flagged':>11s} {'p10':>4s} {'p50':>4s} {'p90':>4s}")
for f in FILES:
    where = {}
    for l in perf("script", "-i", f, "-F", "ip,sym,dso").splitlines():
        m = re.match(r"\s*([0-9a-f]+) (\S+) \((.*)\)", l)
        if m and "/experiments/" in m[3]:
            where[int(m[1], 16)] = m[2]
    val, got = None, collections.defaultdict(list)
    for l in perf("report", "-i", f, "-D").splitlines():
        if m := re.match(r"ibs_fetch_ctl:\s+([0-9a-f]+)", l):
            val = int(m[1], 16)
        elif "PERF_RECORD_SAMPLE" in l and val is not None:
            m = re.search(r": 0x([0-9a-f]+) period", l)
            sym = m and where.get(int(m[1], 16))
            # completed, physical address valid
            if sym and val >> 50 & 1 and val >> 52 & 1:
                truth = region(f, sym)
                if truth:
                    name = sym if f.startswith(("hot-cold", "hot-jumpy")) else "blocks"
                    got[name, truth, val >> 51 & 1].append(val >> 32 & 0xffff)
            val = None
    for name, truth in sorted({(n, t) for n, t, _ in got}):
        row = f"{f.removesuffix('.data') + ' ' + name:44s} {truth:8s} |"
        for flag, w in ((1, 7), (0, 11)):
            x = sorted(got.get((name, truth, flag), []))
            pooled[truth, flag] += x
            row += f" {len(x):{w}d}" + ("".join(f" {x[int(q * (len(x) - 1))]:4d}" for q in (.1, .5, .9)) if x else "    -    -    -") + " |"
        print(row)

print("\nIf the rule is 'flagged AND latency above T':")
print(f"{'T':>5s} {'true flags kept (missing code)':>32s} {'false flags kept (cached code)':>32s}")
for t in (0, 19, 26, 30, 50, 100, 112, 150):
    out = []
    for truth in ("missing", "cached"):
        x = pooled[truth, 1]
        out.append(f"{100 * sum(v > t for v in x) / max(len(x), 1):.1f}% of {len(x)}")
    print(f"{t:5d} {out[0]:>32s} {out[1]:>32s}")

# Per region: share of valid samples called a miss, with and without the filter.
print("\n=== per region")
rows = []
for f in FILES:
    where = {}
    for l in perf("script", "-i", f, "-F", "ip,sym,dso").splitlines():
        m = re.match(r"\s*([0-9a-f]+) (\S+) \((.*)\)", l)
        if m and "/experiments/" in m[3]:
            where[int(m[1], 16)] = m[2]
    val, c = None, collections.defaultdict(collections.Counter)
    for l in perf("report", "-i", f, "-D").splitlines():
        if m := re.match(r"ibs_fetch_ctl:\s+([0-9a-f]+)", l):
            val = int(m[1], 16)
        elif "PERF_RECORD_SAMPLE" in l and val is not None:
            m = re.search(r": 0x([0-9a-f]+) period", l)
            sym = m and where.get(int(m[1], 16))
            if sym and val >> 50 & 1 and val >> 52 & 1 and region(f, sym):
                k = c[sym if f.startswith(("hot-cold", "hot-jumpy")) else "blocks", region(f, sym)]
                k["n"] += 1
                k["flag"] += val >> 51 & 1
                k["both"] += (val >> 51 & 1) and (val >> 32 & 0xffff) > 30
            val = None
    for (name, truth), k in c.items():
        rows.append((truth, f"{f.removesuffix('.data')} {name}", k))
for truth, name, k in sorted(rows, key=lambda r: r[0]):
    print(f"{truth:8s} {name:44s} valid={k['n']:6d}  IcMiss {100 * k['flag'] / k['n']:5.1f}%   IcMiss and lat>30 {100 * k['both'] / k['n']:5.1f}%")
