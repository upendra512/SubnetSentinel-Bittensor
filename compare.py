"""Compare two validated diagnostic windows without conflating missing peers with failures."""
from collections import defaultdict
from statistics import median
from sentinel import Observation, diagnose


def summarize(items: list[Observation], timeout_ms: float = 2000) -> dict:
    diagnose(items, timeout_ms)  # validates the entire window
    grouped = defaultdict(list)
    for observation in items:
        grouped[observation.uid].append(observation)
    result = {}
    for uid, rows in sorted(grouped.items()):
        report = diagnose(rows, timeout_ms)
        result[uid] = {"samples": report.total, "failure_rate": (report.total-report.healthy)/report.total,
                       "median_healthy_ms": report.median_healthy_ms}
    return result


def compare(before: list[Observation], after: list[Observation], *, min_samples: int = 3,
            failure_delta: float = 0.25) -> dict:
    if type(min_samples) is not int or min_samples < 1 or not 0 < failure_delta <= 1:
        raise ValueError("invalid comparison threshold")
    a,b = summarize(before),summarize(after)
    changed,stable,insufficient = [],[],[]
    for uid in sorted(a.keys() & b.keys()):
        if min(a[uid]["samples"],b[uid]["samples"]) < min_samples:
            insufficient.append(uid)
            continue
        delta=b[uid]["failure_rate"]-a[uid]["failure_rate"]
        if abs(delta)>=failure_delta:
            changed.append({"uid":uid,"change":"regression" if delta>0 else "recovery","delta":delta})
        else:
            stable.append(uid)
    return {"changed":changed,"stable":stable,"insufficient":insufficient,
            "new":sorted(b.keys()-a.keys()),"missing":sorted(a.keys()-b.keys())}
