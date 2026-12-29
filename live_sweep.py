"""Bounded sequential SDK reads; failed subnet reads remain visible."""
import argparse
import json
from importlib.metadata import version
from live_probe import probe


def sweep(client, netuids, *, sdk_version, source):
    ids = list(netuids)
    if not 1 <= len(ids) <= 3 or len(set(ids)) != len(ids) or any(type(i) is not int or not 0 <= i <= 65535 for i in ids):
        raise ValueError("one to three distinct valid netuids required")
    observations, failures = [], []
    for n in ids:
        try:
            observations.append(probe(client, n, sdk_version=sdk_version, source=source))
        except Exception as exc:
            # Never publish endpoints, credentials or raw exception bodies.
            failures.append({"netuid": n, "error_type": type(exc).__name__})
    return {"source": source, "requested": ids, "observations": observations,
            "failures": failures, "complete": not failures}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--netuids", nargs="+", type=int, required=True)
    p.add_argument("--live-read-only", action="store_true", required=True)
    a = p.parse_args()
    import bittensor as bt
    client = bt.Subtensor()
    result = sweep(client, a.netuids, sdk_version=version("bittensor"), source="live")
    print(json.dumps(result, indent=2))
    return 0 if result["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
