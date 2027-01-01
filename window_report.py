"""Compare an earlier Finney sweep with both ends of a later observed window."""
import argparse
import json
from pathlib import Path

from compare_sweeps import compare
from review_queue import reviews


def report(earlier, pair):
    first, last = pair["captures"]
    start = compare(earlier, first)
    end = compare(earlier, last)
    queue = reviews(start, pair)
    for row, initial, final in zip(queue["rows"], start["rows"], end["rows"], strict=True):
        available = initial["status"] == final["status"] == "observed"
        row["baseline_window"] = None
        if available:
            row["baseline_window"] = {
                "elapsed_seconds": final["interval_seconds"],
                "baseline_neurons": final["before"],
                "delta_to_first": initial["count_delta"],
                "delta_to_last": final["count_delta"],
            }
            if initial["count_delta"] or final["count_delta"]:
                row["status"] = "review change"
                row["reasons"].append("neuron count differs from earlier baseline")
                row["next"] = "verify independently before diagnosis"
        # The shared first endpoint is not an independent historical baseline.
        row.pop("historical_count_delta", None)
    queue["baseline_coverage"] = sum(r["baseline_window"] is not None for r in queue["rows"])
    queue["inputs"] = [earlier.get("workflow_run"), pair.get("workflow_run")]
    return queue


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("pair", type=Path)
    args = parser.parse_args()
    print(json.dumps(report(json.loads(args.baseline.read_text()), json.loads(args.pair.read_text())),
                     indent=2, allow_nan=False))
