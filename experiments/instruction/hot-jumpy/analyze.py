"""IBS Fetch by region, with real blocks and never-run gaps split. Usage: python3 -I analyze.py"""
import collections, os, re, subprocess

os.chdir(os.path.dirname(os.path.abspath(__file__)))
SLOT = 33 * 64

def perf(*args):
    return subprocess.run(["perf", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout

where = {}
for line in perf("script", "-i", "hj.data", "-F", "ip,sym,symoff,dso").splitlines():
    m = re.match(r"\s*([0-9a-f]+) (\w+)\+0x([0-9a-f]+) \(.*/hot_jumpy\)", line)
    if not m:
        continue
    name, off = m[2], int(m[3], 16)
    if name in ("hjf_blocks", "hjr_blocks"):
        kind = "fixed" if name == "hjf_blocks" else "random"
        name = f"jumpy {kind} " + ("block" if off % SLOT < 64 else "gap")
    where[int(m[1], 16)] = name

regs, count = {}, collections.defaultdict(collections.Counter)
for line in perf("report", "-i", "hj.data", "-D").splitlines():
    if line.startswith("ibs_fetch_ctl"):
        regs = {n: int(v) for n, v in re.findall(r"\b(Comp|IcMiss|PhyAddrValid)\s+(\d+)", line)}
    elif "PERF_RECORD_SAMPLE" in line:
        m = re.search(r": 0x([0-9a-f]+) period", line)
        name = m and where.get(int(m[1], 16))
        if name and regs:
            c = count[name]
            k = "done" if regs["Comp"] else "abort"
            c[k] += 1
            c[k + "_valid"] += regs["PhyAddrValid"]
            c["miss"] += regs["Comp"] and regs["IcMiss"]
        regs = {}

def pct(a, b):
    return f"{100 * a / b:6.1f}%" if b else "     - "

total = sum(c["miss"] for c in count.values()) or 1
print(f"{'region':20s} {'samples':>8s} {'completed':>9s} | {'valid, done':>11s} {'valid, abort':>12s}"
      f" | {'flagged/valid':>13s} {'share of flags':>14s}")
for name in ("hot", "jumpy fixed block", "jumpy fixed gap", "jumpy random block",
             "jumpy random gap", "cold_straight", "cold_jumpy"):
    c = count[name]
    print(f"{name:20s} {c['done'] + c['abort']:8d} {c['done']:9d} | {pct(c['done_valid'], c['done']):>11s}"
          f" {pct(c['abort_valid'], c['abort']):>12s} | {pct(c['miss'], c['done_valid']):>13s}"
          f" {pct(c['miss'], total):>14s}")

rounds = int(open("stat.txt").read().split()[1])
for line in open("stat.csv"):
    p = line.strip().split(";")
    if len(p) > 4 and p[2]:
        v = f"{float(p[0]) / rounds:10.1f}" if p[0][0].isdigit() else p[0]
        print(f"  per round  {p[2]:28s} {v}  (counted {p[4]}%)")
