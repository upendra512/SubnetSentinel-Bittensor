"""Read-only Bittensor metagraph request boundary; no wallet or write API.

The client is injected for tests. Live operation requires a verified free
endpoint and a compatible SDK. No live network operation occurs on import.
"""
from datetime import datetime, timezone
from typing import Any


def fetch_metagraph(client: Any, netuid: int, *, source: str) -> dict:
    if type(netuid) is not int or not 0 <= netuid <= 65535:
        raise ValueError("netuid must be an unsigned 16-bit integer")
    if source not in {"synthetic", "live"}:
        raise ValueError("declare the source explicitly")
    payload = client.read("metagraph", netuid=netuid)
    if payload is None:
        raise ValueError("metagraph unavailable")
    return {
        "source": source,
        "netuid": netuid,
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "metagraph": payload,
    }
