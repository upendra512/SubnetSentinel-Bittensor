"""Compare two local JSONL observation windows. No network I/O."""
import argparse
import json
from pathlib import Path
from cli import load_observations
from compare import compare


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before",type=Path)
    parser.add_argument("after",type=Path)
    parser.add_argument("--min-samples",type=int,default=3)
    parser.add_argument("--failure-delta",type=float,default=0.25)
    args=parser.parse_args()
    try:
        report=compare(load_observations(args.before),load_observations(args.after),
                       min_samples=args.min_samples,failure_delta=args.failure_delta)
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    print(json.dumps({"source":"offline_fixture_comparison",**report},indent=2))


if __name__=="__main__":
    main()
