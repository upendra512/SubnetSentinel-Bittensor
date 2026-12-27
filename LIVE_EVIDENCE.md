# Live sponsor integration evidence
The corrected read-only workflow ran successfully: https://github.com/upendra512/SubnetSentinel-Bittensor/actions/runs/52164372440

Actual SDK output recorded from GitHub Actions:
- Source: live, Finney, subnet 1.
- Bittensor SDK: 11.3.15.
- Observed: 2026-12-27T20:07:19.092379+00:00 (28 December IST).
- Neuron count: 256.
- Read elapsed: 4403.3 ms, including client read/decode overhead, not miner inference latency.

No wallet, transaction, registration or stake. This is a public chain metagraph observation, not a miner response benchmark. The first workflow incorrectly appeared successful because a pipeline masked a failed parser; the corrected run uses the typed SDK API and pipefail plus a nonempty positive-count JSON assertion.
