"""Does any IBS Op register bit differ between op cache and decoder code? Usage: python3 -I analyze_op.py

Bits set in op_8 (runs from the op cache) and op_4 (runs through the decoders),
as percent of samples in the program. Only bits differing by over 1 point.
Also takes file:binary pairs, to check the parsing on other recordings.
"""
import collections, os, re, subprocess, sys

REGS = ("ibs_op_ctl", "ibs_op_data", "ibs_op_data2", "ibs_op_data3")
files = sys.argv[1:]
if not files:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    files = ["ibsop_8.data:op_8", "ibsop_4.data:op_4"]

def perf(*args):
    return subprocess.run(["perf", *args], capture_output=True, text=True,
                          errors="replace", check=True).stdout

result = []
for arg in files:
    data, exe = arg.rsplit(":", 1)
    ips = set()
    for line in perf("script", "-i", data, "-F", "ip,dso").splitlines():
        m = re.match(r"\s*([0-9a-f]+) \((.*)\)", line)
        if m and m[2].endswith("/" + exe):
            ips.add(int(m[1], 16))
    n, total, regs = 0, 0, {}
    bits = collections.Counter()
    for line in perf("report", "-i", data, "-D").splitlines():
        m = re.match(r"(ibs_op_ctl|ibs_op_data|ibs_op_data2|ibs_op_data3):\s+([0-9a-f]+)", line)
        if m:
            regs[m[1]] = int(m[2], 16)
        elif "PERF_RECORD_SAMPLE" in line and regs:
            total += 1
            s = re.search(r": 0x([0-9a-f]+) period", line)
            if s and int(s[1], 16) in ips:
                n += 1
                for name, value in regs.items():
                    for b in range(64):
                        if value >> b & 1:
                            bits[name, b] += 1
            regs = {}
    print(f"{exe}: {total} samples, {n} in the program")
    result.append({k: 100 * v / max(n, 1) for k, v in bits.items()})

if len(result) == 2:
    a, b = result
    print("\nregister       bit   op_8 %   op_4 %")
    for name in REGS:
        for bit in range(64):
            x, y = a.get((name, bit), 0), b.get((name, bit), 0)
            if abs(x - y) > 1:
                print(f"{name:13s} {bit:4d} {x:8.1f} {y:8.1f}")
else:
    for (name, bit), v in sorted(result[0].items()):
        print(f"{name:13s} {bit:4d} {v:8.1f}")
