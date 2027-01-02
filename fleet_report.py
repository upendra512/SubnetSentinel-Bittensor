"""Validate and rank up to four disjoint three-subnet pairs from one Finney run."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from statistics import median

from compare_sweeps import compare
from review_queue import coverage, FLAGS


def summarize(record):
    batches = record.get("batches")
    if not isinstance(batches, list) or not 1 <= len(batches) <= 4:
        raise ValueError("expected one to four bounded pairs")
    seen, jobs, versions = set(), set(), set()
    times, latencies, rows = [], [], []
    for batch in batches:
        job = batch["job_id"]
        if type(job) is not int or job <= 0 or job in jobs:
            raise ValueError("expected distinct workflow jobs")
        jobs.add(job)
        a, b = batch["captures"]
        result = compare(a, b)
        if result != batch.get("comparison"):
            raise ValueError("comparison differs from the raw SDK readings")
        if seen.intersection(a["requested"]):
            raise ValueError("duplicate subnet across batches")
        seen.update(a["requested"])
        readings = {}
        for side, sweep in (("before", a), ("after", b)):
            readings[side] = {r["netuid"]: r for r in sweep["observations"]}
            for r in readings[side].values():
                versions.add(r["sdk_version"])
                times.append(datetime.fromisoformat(r["observed_at"]))
                latencies.append(r["read_elapsed_ms"])
        for r in result["rows"]:
            entry = {"netuid": r["netuid"], "job_id": job}
            if r["status"] != "observed":
                rows.append({**entry, "status": "missing observation"})
                continue
            missing, shares = coverage(r, readings)
            deltas = {k: v["delta"] for k, v in r["flag_changes"].items()}
            status = "no change observed"
            if any(missing.values()):
                status = "partial coverage"
            if r["count_delta"] or any(deltas.values()):
                status = "review change"
            rows.append({**entry, "status": status, "seconds": r["interval_seconds"],
                         "neurons": r["after"], "neuron_delta": r["count_delta"],
                         "missing_flags": missing, "flag_shares": shares, "flag_deltas": deltas})
    if len(versions) > 1:
        raise ValueError("inconsistent SDK across jobs")
    priority = ["review change", "missing observation", "partial coverage", "no change observed"]
    rows.sort(key=lambda r: (priority.index(r["status"]), r["netuid"]))
    return {"subnets": len(seen), "readings": len(times), "expected_readings": len(seen)*2,
            "fully_observed": sum(set(r.get("flag_deltas", {})) == FLAGS for r in rows),
            "review_changes": sum(r["status"] == "review change" for r in rows),
            "median_read_ms": median(latencies) if latencies else None,
            "start": min(times).isoformat() if times else None,
            "end": max(times).isoformat() if times else None,
            "rows": rows, "scope": "Asynchronous SDK snapshots. Counts alone cannot establish health."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize(json.loads(args.capture.read_text())), indent=2, allow_nan=False))
