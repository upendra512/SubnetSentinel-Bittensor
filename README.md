# SubnetSentinel — developer tools and infrastructure
Starter offline diagnostic engine for response faults (timeouts, invalid payloads, error status and healthy latency). Fixtures are synthetic; no live Bittensor observations yet. 
Next: inventory existing monitoring/testing tools, integrate official Bittensor SDK read-only metagraph adapter, verify free RPC availability, capture timestamped real public network data where permitted, design reproducible fault replay and CLI, compare against existing tools. No stake, paid node, subnet registration or private validator data. Track 2 does not need a new subnet.
Official rules: https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon
Prize payout USDC subject to KYC. Submit with open-source code, prototype, video and brief GTM pitch by 19 Jan 2027 (aim 17 Jan).
Run: python -m unittest discover -s . -v

## Compare diagnostic windows (offline)
Prepare two local JSONL files with uid, latency_ms, status and payload_valid fields. Run:
```sh
python compare_cli.py before.jsonl after.jsonl --min-samples 3 --failure-delta 0.25
python -m unittest discover -v
```
The report separates regressions, recovery, sparse samples and peer churn. It does not claim a network outage from a missing peer. 24 local tests passed; actual Finney metagraph read verified. See [live evidence](LIVE_EVIDENCE.md).

## 29 December verification
28 Python tests passed locally. `python snapshot_compare.py before.json after.json` compares compatible chronological SDK summary captures. It validates source/network, subnet, SDK version, capture time and counts. It never infers miner health from count stability or change. Existing verified live observation is unchanged; a second live capture is required for a real comparison.
