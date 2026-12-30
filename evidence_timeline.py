"""Summarize verified historical comparison evidence. No live claims or diagnosis."""
import argparse
import json
import math
from pathlib import Path
from statistics import median


def timeline(report):
    if report.get("source")!="live-snapshot-comparison" or not isinstance(report.get("rows"),list):
        raise ValueError("verified comparison structure required")
    rows=report["rows"]
    ids=set()
    output=[]
    for r in rows:
        n=r["netuid"]
        if type(n) is not int or n<0 or n in ids:raise ValueError("invalid subnet ids")
        ids.add(n)
        if r["status"]=="insufficient observation":
            output.append({"netuid":n,"status":"insufficient observation"})
            continue
        if r["status"]!="observed":raise ValueError("unknown observation status")
        a,b=r["before"],r["after"]
        if any(type(v) is not int or v<=0 for v in (a,b)) or r["count_delta"]!=b-a:
            raise ValueError("count inconsistency")
        time_values=[r["interval_seconds"],r["before_read_ms"],r["after_read_ms"]]
        if any(type(v) not in (float,int) or not math.isfinite(v) or v<0 for v in time_values) or time_values[0]<=0:
            raise ValueError("invalid timings")
        output.append({"netuid":n,"status":"observed","counts":[a,b],"count_delta":b-a,
                       "read_ms":[time_values[1],time_values[2]],"capture_interval_seconds":time_values[0]})
    if not 1<=len(output)<=3:raise ValueError("bounded snapshot evidence required")
    num=sum(r["status"]=="observed" for r in output)
    if type(report.get("complete")) is not bool or report["complete"]!=(num==len(output)):
        raise ValueError("completion flag inconsistent")
    durations=[ms for r in output if r["status"]=="observed" for ms in r["read_ms"]]
    return {"source":"historical live SDK comparison","successful_pairs":num,
            "total_pairs":len(output),"median_read_ms":median(durations) if durations else None,
            "subnets":output,
            "limitation":"Read latency and counts are observations; no performance or health claim."}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(timeline(json.loads(a.input.read_text())),indent=2)+"\n")
