import unittest
from snapshot_compare import compare_snapshots


def snapshot(**overrides):
    value = dict(source="synthetic", network="fixture", netuid=1, sdk_version="11.3.15",
                 observed_at="2026-12-28T00:00:00+00:00", neuron_count=256, read_elapsed_ms=100)
    value.update(overrides)
    return value


class SnapshotTests(unittest.TestCase):
    def test_count_delta_not_outage(self):
        result = compare_snapshots(snapshot(), snapshot(observed_at="2026-12-29T00:00:00Z", neuron_count=255))
        self.assertEqual(result["neuron_count_delta"], -1)
        self.assertIn("health unknown", result["interpretation"])
        self.assertEqual(result["elapsed_seconds"], 86400)

    def test_equal_count_not_health(self):
        result = compare_snapshots(snapshot(), snapshot(observed_at="2026-12-29T00:00:00Z"))
        self.assertIn("identity and health unknown", result["interpretation"])

    def test_reject_incompatible_captures(self):
        for override in (dict(netuid=2), dict(sdk_version="12"), dict(source="live", network="finney"),
                         dict(neuron_count=0), dict(read_elapsed_ms=float("nan")), dict(observed_at="2026-12-29")):
            with self.subTest(override=override), self.assertRaises(ValueError):
                compare_snapshots(snapshot(), snapshot(**({"observed_at":"2026-12-29T00:00:00Z"} | override)))

    def test_reject_reversed_time(self):
        with self.assertRaises(ValueError):
            compare_snapshots(snapshot(), snapshot())

if __name__ == "__main__":
    unittest.main()
