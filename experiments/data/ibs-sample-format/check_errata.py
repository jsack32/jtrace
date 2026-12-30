"""Test recorded IBS Op load misses against errata 1293 and 1391.

Usage: python3 -I check_errata.py chains_raw.data chase_raw.data
"""
import re, statistics, subprocess, sys
for f in sys.argv[1:]:
    out = subprocess.run(["perf","report","-i",f,"-D"],capture_output=True,text=True,errors="replace",check=True).stdout
    regs, rows = {}, []
    for line in out.splitlines():
        if line.startswith("ibs_op_ctl"): regs = {}
        elif line.startswith("ibs_op_data"):
            regs.update((n,int(v)) for n,v in re.findall(r"\b(LdOp|DcMiss|L2Miss|DcMissNoMabAlloc|SwPf|OpDcMissOpenMemReqs|DcMissLat|TagToRetCtr|CompToRetCtr)\s+(\d+)",line))
        elif "PERF_RECORD_SAMPLE" in line:
            if regs: rows.append(regs)
            regs = {}
    ld = [r for r in rows if r.get("LdOp") and r.get("DcMiss")]
    over = [r for r in ld if r["DcMissLat"] > r["TagToRetCtr"]-r["CompToRetCtr"]]
    print(f, "samples",len(rows),"load misses",len(ld))
    print("  DcMissLat > TagToRet-CompToRet:",len(over))
    if over:
        e=[r["DcMissLat"]-(r["TagToRetCtr"]-r["CompToRetCtr"]) for r in over]
        print("  excess cycles median/max",statistics.median(e),max(e))
    print("  NoMabAlloc",sum(r.get("DcMissNoMabAlloc",0) for r in ld),"SwPf",sum(r.get("SwPf",0) for r in ld))
    o=[r["OpDcMissOpenMemReqs"] for r in ld if "OpDcMissOpenMemReqs" in r]
    print("  OpenMemReqs 0:",o.count(0),"max",max(o),"at24:",o.count(24))
