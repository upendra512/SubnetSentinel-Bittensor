"""Translate verified historical and current captures into an operator review queue."""
import argparse,json
from pathlib import Path
from compare_sweeps import compare, flag_counts
from evidence_timeline import timeline


FLAGS = {"active", "validator_permit"}


def coverage(row, readings):
    missing = {side: sorted(FLAGS - flag_counts(samples[row["netuid"]]).keys())
               for side, samples in readings.items()}
    shares = {}
    for field, counts in row["flag_changes"].items():
        before = counts["before"] / row["before"]
        after = counts["after"] / row["after"]
        shares[field] = {"before_pct": round(before * 100, 4), "after_pct": round(after * 100, 4),
                         "delta_percentage_points": round((after - before) * 100, 4)}
    return missing, shares


def reviews(historical,current):
    past=timeline(historical)
    captures=current.get("captures")
    if not isinstance(captures,list) or len(captures)!=2:raise ValueError("two independent current observations required")
    now=compare(*captures)
    if now!=current.get("comparison"):raise ValueError("current summary does not match raw observations")
    old={r["netuid"]:r for r in past["subnets"]}
    readings = {side: {sample["netuid"]: sample for sample in capture["observations"]}
                for side, capture in zip(("before", "after"), captures)}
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
        missing, shares = coverage(row, readings)
        partial = any(missing.values())
        if changes:
            status, action = "review change", "verify independently before diagnosis"
        elif partial:
            status, action = "partial coverage", "repeat bounded read for missing flags"
        else:
            status, action = "no change observed", "continue periodic observation"
        rows.append({"netuid": n, "status": status, "next": action,
                     "historical_count_delta": historical_delta, "current_count": row["after"],
                     "flag_coverage": sorted(row["flag_changes"]), "reasons": changes,
                     "missing_flags": missing, "flag_shares": shares,
                     "interval_seconds": row["interval_seconds"]})
    return {"source": "derived from historical and current SDK captures",
            "rows": rows, "fully_observed": sum(len(r.get("flag_coverage", [])) == len(FLAGS) for r in rows),
            "requested": len(rows),
            "limitation": "SDK counts describe a sampling window. They do not establish subnet health."}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("historical",type=Path);p.add_argument("current",type=Path)
    a=p.parse_args()
    print(json.dumps(reviews(json.loads(a.historical.read_text()),json.loads(a.current.read_text())),indent=2))
