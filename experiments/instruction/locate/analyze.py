"""Which method blames the right region? Usage: python3 -I analyze.py"""
import collections, os, re, subprocess

os.chdir(os.path.dirname(os.path.abspath(__file__)))
REGIONS = ("hot", "cold_straight", "cold_jumpy", "jumpy_fixed", "jumpy_random", "data_chase")
SYMBOLS = {"hot": "hot", "cold_straight": "cold_straight", "cold_jumpy": "cold_jumpy",
           "hot_jumpy_fixed": "jumpy_fixed", "hjf_blocks": "jumpy_fixed",
           "hot_jumpy_random": "jumpy_random", "hjr_blocks": "jumpy_random", "data_chase": "data_chase"}

def perf(*args):
    return subprocess.run(["perf", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout

def truth(path):
    return {m[1]: float(m[2]) for m in re.finditer(r"^time (\w+) ([\d.]+)$", open(path).read(), re.M)}

def counters(path):
    """Counter samples weighted by period: event -> region -> events."""
    weight, count = collections.defaultdict(collections.Counter), collections.Counter()
    for line in perf("script", "-i", path, "-F", "period,event,ip,sym,dso").splitlines():
        m = re.match(r"\s*(\d+)\s+([a-z]+)\S*:\s+[0-9a-f]+ (\S+) \((.*)\)", line)
        if m:
            region = SYMBOLS.get(m[3], "elsewhere") if m[4].endswith("/locate") else "elsewhere"
            weight[m[2]][region] += int(m[1])
            count[m[2]] += 1
    return weight, count

weight, count = counters("pmu.data")

def share(event, region):
    return 100 * weight[event][region] / max(sum(weight[event].values()), 1)

t = truth("pmu.txt")
print("samples:", dict(count))
print("\nCOUNTER SAMPLING: share of each event that landed in each region (%)")
print(f"{'region':14s} {'true time':>9s} | {'cycles':>7s} {'refills':>8s} {'mispred':>8s} | {'waiting':>8s} {'waiting/cycles':>15s}")
waiting = {r: max(weight["stallany"][r] - weight["backp"][r], 0) for r in (*REGIONS, "elsewhere")}
for r in (*REGIONS, "elsewhere"):
    print(f"{r:14s} {t.get(r, 0):9.1f} | {share('cycles', r):7.1f} {share('refill', r):8.1f} {share('mispred', r):8.1f}"
          f" | {100 * waiting[r] / max(sum(waiting.values()), 1):8.1f}"
          f" {100 * waiting[r] / max(weight['cycles'][r], 1):14.1f}%")

back, count = counters("back.data")
t = truth("back.txt")
print("\nWHERE IS BACK PRESSURE FROM? (second pass; per region)")
print("samples:", dict(count))
print(f"{'region':14s} {'true time':>9s} | {'back pressure':>13s} {'dispatch stall A':>16s} {'B':>6s} (% of cycles) | {'share of data fills':>19s}")
for r in (*REGIONS, "elsewhere"):
    c = max(back["cycles"][r], 1)
    fills = 100 * back["dfill"][r] / max(sum(back["dfill"].values()), 1)
    print(f"{r:14s} {t.get(r, 0):9.1f} | {100 * back['backp'][r] / c:13.1f} {100 * back['dispa'][r] / c:16.1f}"
          f" {100 * back['dispb'][r] / c:6.1f}               | {fills:19.1f}")

# IBS Fetch: the proposed rule, completed samples with a physical address.
where = {}
for line in perf("script", "-i", "ibs.data", "-F", "ip,sym,dso").splitlines():
    m = re.match(r"\s*([0-9a-f]+) (\S+) \((.*)\)", line)
    if m and m[3].endswith("/locate"):
        where[int(m[1], 16)] = SYMBOLS.get(m[2])
val, ibs = None, collections.defaultdict(collections.Counter)
for line in perf("report", "-i", "ibs.data", "-D").splitlines():
    if m := re.match(r"ibs_fetch_ctl:\s+([0-9a-f]+)", line):
        val = int(m[1], 16)
    elif "PERF_RECORD_SAMPLE" in line and val is not None:
        m = re.search(r": 0x([0-9a-f]+) period", line)
        region = m and where.get(int(m[1], 16))
        if region:
            c = ibs[region]
            c["all"] += 1
            if val >> 50 & 1 and val >> 52 & 1:
                c["readable"] += 1
                c["miss"] += bool(val >> 51 & 1 and (val >> 32 & 0xffff) > 30)
        val = None
t = truth("ibs.txt")
print("\nIBS FETCH")
print(f"{'region':14s} {'true time':>9s} | {'samples':>8s} {'readable':>9s} {'called miss':>12s}")
for r in REGIONS:
    c = ibs[r]
    rate = f"{100 * c['miss'] / c['readable']:11.1f}%" if c["readable"] else "           -"
    print(f"{r:14s} {t.get(r, 0):9.1f} | {c['all']:8d} {c['readable']:9d} {rate}")
