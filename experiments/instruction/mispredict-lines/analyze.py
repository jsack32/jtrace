"""IBS Fetch by line position in a block, and counters per jump. Usage: python3 -I analyze.py"""
import collections, os, re, statistics, subprocess

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def perf(*args):
    return subprocess.run(["perf", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout

ips = set()
for line in perf("script", "-i", "lines.data", "-F", "ip,sym,dso").splitlines():
    m = re.match(r"\s*([0-9a-f]+) (?:blocks|b\d+) \(.*/lines_random\)", line)
    if m:
        ips.add(int(m[1], 16))
regs, rows = {}, []
for line in perf("report", "-i", "lines.data", "-D").splitlines():
    if line.startswith("ibs_fetch_ctl"):
        regs = {n: int(v) for n, v in re.findall(r"\b(Lat|Comp|IcMiss|PhyAddrValid)\s+(\d+)", line)}
    elif "PERF_RECORD_SAMPLE" in line:
        m = re.search(r": 0x([0-9a-f]+) period", line)
        if m and regs and int(m[1], 16) in ips:
            rows.append((int(m[1], 16) % 2048, regs))  # offset inside the 2 KiB slot
        regs = {}

def summary(name, group):
    done = [r for r in group if r.get("Comp")]
    if not done:
        print(f"  {name:11s} none completed of {len(group)}")
        return
    pct = lambda k: 100 * sum(r.get(k, 0) for r in done) / len(done)
    print(f"  {name:11s} completed {len(done):5d} of {len(group):5d}  IcMiss {pct('IcMiss'):5.1f}%"
          f"  PhyAddrValid {pct('PhyAddrValid'):5.1f}%  Lat p50 {statistics.median(r['Lat'] for r in done):.0f}")

print(f"samples in blocks: {len(rows)}")
by_line = collections.defaultdict(list)
for off, r in rows:
    by_line[off // 64].append(r)
for k in range(16):
    summary(f"line {k}", by_line[k])
summary("lines 1-15", [r for off, r in rows if 64 <= off < 1024])
summary("gap (overrun)", [r for off, r in rows if off >= 1024])

jumps = int(open("stat.txt").read().split()[1])
for line in open("stat.csv"):
    p = line.strip().split(";")
    if len(p) > 4 and p[2]:
        v = f"{float(p[0]) / jumps:8.3f}" if p[0][0].isdigit() else p[0]
        print(f"  per jump  {p[2]:44s} {v}  (counted {p[4]}%)")
