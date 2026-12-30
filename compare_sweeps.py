"""Compare two independently captured live SDK sweeps; no invented health diagnosis."""
import argparse
from datetime import datetime
import json
import math
from pathlib import Path


def observations(report):
    if report.get("source")!="live":
        raise ValueError("live captures required")
    ids=report.get("requested")
    if not isinstance(ids,list) or not 1<=len(ids)<=3 or any(type(n) is not int or not 0<=n<=65535 for n in ids) or len(set(ids))!=len(ids):
        raise ValueError("invalid requested list")
    found={}
    for row in report["observations"]:
        n=row["netuid"]
        if n in found or n not in ids or row["source"]!="live" or row["network"]!="finney" or type(row["neuron_count"]) is not int or row["neuron_count"]<1:
            raise ValueError("invalid live observation")
        latency=row["read_elapsed_ms"]
        if type(latency) not in (int,float) or not math.isfinite(latency) or latency<0 or not isinstance(row["sdk_version"],str) or not row["sdk_version"]:
            raise ValueError("invalid latency or SDK version")
        stamp=datetime.fromisoformat(row["observed_at"])
        if stamp.tzinfo is None:
            raise ValueError("timestamp needs a timezone")
        found[n]=(row,stamp)
    failed=[r["netuid"] for r in report["failures"]]
    if len(failed)!=len(set(failed)) or type(report["complete"]) is not bool:
        raise ValueError("invalid failure list or completion flag")
    if set(found)&set(failed) or set(found)|set(failed)!=set(ids) or bool(report["complete"])!= (not failed):
        raise ValueError("missing or contradictory observations")
    return found


def compare(a,b):
    if a["requested"]!=b["requested"]:
        raise ValueError("same subnet sweep order required")
    first,second=observations(a),observations(b)
    rows=[]
    for n in a["requested"]:
        if n not in first or n not in second:
            rows.append({"netuid":n,"status":"insufficient observation"});continue
        old,t0=first[n];new,t1=second[n]
        if t1<=t0 or old["sdk_version"]!=new["sdk_version"]:
            raise ValueError("ordered independent observations and same SDK required")
        rows.append({"netuid":n,"status":"observed","before":old["neuron_count"],"after":new["neuron_count"],
                     "count_delta":new["neuron_count"]-old["neuron_count"],"interval_seconds":(t1-t0).total_seconds(),
                     "before_read_ms":old["read_elapsed_ms"],"after_read_ms":new["read_elapsed_ms"]})
    return {"source":"live-snapshot-comparison","complete":all(r["status"]=="observed" for r in rows),
            "interpretation":"Changes are observational only; neither count nor latency proves miner health.","rows":rows}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("before",type=Path);p.add_argument("after",type=Path)
    a=p.parse_args()
    print(json.dumps(compare(json.loads(a.before.read_text()),json.loads(a.after.read_text())),indent=2))
