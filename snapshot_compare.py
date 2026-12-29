"""Compare public metagraph summary captures, not miner inference measurements.

Never equate a changed neuron count with a response outage.
"""
from datetime import datetime
import math


def _validate(row):
    if not isinstance(row, dict):
        raise ValueError("snapshot must be an object")
    src, network = row.get("source"), row.get("network")
    if (src, network) not in {("live", "finney"), ("synthetic", "fixture")}:
        raise ValueError("incompatible provenance")
    if type(row.get("netuid")) is not int or not 0 <= row["netuid"] <= 65535:
        raise ValueError("invalid netuid")
    if not isinstance(row.get("sdk_version"), str) or not row["sdk_version"]:
        raise ValueError("missing SDK version")
    if type(row.get("neuron_count")) is not int or row["neuron_count"] <= 0:
        raise ValueError("invalid neuron count")
    elapsed = row.get("read_elapsed_ms")
    if type(elapsed) not in (int, float) or not math.isfinite(elapsed) or elapsed < 0:
        raise ValueError("invalid read duration")
    try:
        stamp = datetime.fromisoformat(row["observed_at"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("invalid timestamp") from exc
    if stamp.utcoffset() is None:
        raise ValueError("timezone required")
    return stamp


def compare_snapshots(before, after):
    start, end = _validate(before), _validate(after)
    for field in ("source", "network", "netuid", "sdk_version"):
        if before[field] != after[field]:
            raise ValueError(f"cannot compare different {field}")
    if end <= start:
        raise ValueError("captures must be chronological")
    delta = after["neuron_count"] - before["neuron_count"]
    return {
        "source": before["source"],
        "network": before["network"],
        "netuid": before["netuid"],
        "elapsed_seconds": (end - start).total_seconds(),
        "neuron_count_before": before["neuron_count"],
        "neuron_count_after": after["neuron_count"],
        "neuron_count_delta": delta,
        "read_duration_delta_ms": round(after["read_elapsed_ms"] - before["read_elapsed_ms"], 1),
        "interpretation": "summary count changed; identities and health unknown" if delta else
            "count unchanged; peer identity and health unknown",
    }


def main():
    import argparse
    import json
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        report = compare_snapshots(json.loads(args.before.read_text()), json.loads(args.after.read_text()))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
