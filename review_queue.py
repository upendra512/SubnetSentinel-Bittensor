"""Translate verified historical and current captures into an operator review queue."""
import argparse,json
from pathlib import Path
from compare_sweeps import compare
from evidence_timeline import timeline


def reviews(historical,current):
    past=timeline(historical)
    captures=current.get("captures")
    if not isinstance(captures,list) or len(captures)!=2:raise ValueError("two independent current observations required")
    now=compare(*captures)
    if now!=current.get("comparison"):raise ValueError("current summary does not match raw observations")
    old={r["netuid"]:r for r in past["subnets"]}
    rows=[]
    for row in now["rows"]:
        n=row["netuid"];previous=old.get(n)
        if row["status"]!="observed":
            rows.append({"netuid":n,"status":"missing observation","next":"repeat bounded read"});continue
        changes=[]
        if row["count_delta"]!=0:changes.append("neuron count changed within current window")
        if any(v["delta"] for v in row["flag_changes"].values()):changes.append("SDK flag count changed within current window")
        historical_delta=None
        if previous and previous["status"]=="observed":
            historical_delta=row["before"]-previous["counts"][1]
            if historical_delta:changes.append("neuron count differs from historical capture")
        rows.append({"netuid":n,"status":"review change" if changes else "no change observed",
                    "historical_count_delta":historical_delta,"current_count":row["after"],
                    "flag_coverage":sorted(row["flag_changes"]),"reasons":changes,
                    "next":"verify independently before diagnosis" if changes else "continue periodic observation"})
    return {"source":"derived from real historical and current SDK captures",
            "rows":rows,"limitation":"Not a health score or causal alarm; observed field changes only."}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("historical",type=Path);p.add_argument("current",type=Path)
    a=p.parse_args()
    print(json.dumps(reviews(json.loads(a.historical.read_text()),json.loads(a.current.read_text())),indent=2))
