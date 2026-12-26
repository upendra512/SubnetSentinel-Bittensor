"""Offline JSONL diagnostic replay. Never connects to a network."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path
from sentinel import Observation, diagnose


def load_observations(path: Path) -> list[Observation]:
    observations = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            data = json.loads(line)
            if not isinstance(data, dict) or set(data) != {"uid", "latency_ms", "status", "payload_valid"}:
                raise ValueError("expected exact observation fields")
            if type(data["payload_valid"]) is not bool or not isinstance(data["status"], str):
                raise ValueError("invalid payload_valid or status")
            if type(data["latency_ms"]) not in (int, float):
                raise ValueError("invalid latency")
            observations.append(Observation(**data))
        except (ValueError, TypeError) as exc:
            raise ValueError(f"line {number}: {exc}") from exc
    return observations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--timeout-ms", type=float, default=2000)
    args = parser.parse_args()
    try:
        report = diagnose(load_observations(args.fixture), args.timeout_ms)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"source": "offline_fixture", **asdict(report)}, indent=2))


if __name__ == "__main__":
    main()
