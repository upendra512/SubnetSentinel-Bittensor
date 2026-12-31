"""One read-only Bittensor SDK metagraph probe. No wallet, no extrinsics.

Only summary counts and timing are emitted; peer addresses are not logged.
"""
import argparse
import json
from datetime import datetime, timezone
from importlib.metadata import version
from time import perf_counter


def neuron_summary(neurons):
    """Aggregate public SDK flags only when every returned row supplies them."""
    def get(row,field):
        return row.get(field) if isinstance(row,dict) else getattr(row,field,None)
    result={}
    for field in ("active","validator_permit"):
        flags=[get(row,field) for row in neurons]
        if flags and all(type(v) in (int,bool) and v in (0,1) for v in flags):
            result[field]={"available":True,"count":sum(int(v) for v in flags),
                           "sample_count":len(flags)}
        else:
            result[field]={"available":False,"count":None,"sample_count":len(flags)}
    return result


def probe(client, netuid: int, *, sdk_version: str, source: str) -> dict:
    started = perf_counter()
    if type(netuid) is not int or not 0 <= netuid <= 65535 or source not in {"live","synthetic"}:
        raise ValueError("invalid netuid or provenance")
    graph = client.subnets.metagraph(netuid=netuid)
    neurons = graph.get("neurons") if isinstance(graph, dict) else getattr(graph, "neurons", None)
    if neurons is None:
        raise ValueError("metagraph missing neuron collection; unsupported SDK response")
    count = len(neurons)
    if count <= 0:
        raise ValueError("empty metagraph; not a successful live observation")
    return {"source": source, "network": "finney" if source == "live" else "fixture",
            "netuid": netuid, "sdk_version": sdk_version,
            "observed_at": datetime.now(timezone.utc).isoformat(), "neuron_count": count,
            "read_elapsed_ms": round((perf_counter()-started)*1000, 1),
            "neuron_flags":neuron_summary(neurons)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--netuid", type=int, default=1)
    parser.add_argument("--live-read-only", action="store_true", required=True)
    args = parser.parse_args()
    import bittensor as bt
    client = bt.Subtensor()  # documented default public Finney connection; no wallet
    print(json.dumps(probe(client, args.netuid, sdk_version=version("bittensor"), source="live")))

if __name__ == "__main__":
    main()

