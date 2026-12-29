import unittest
from types import SimpleNamespace
from live_sweep import sweep


class SweepTest(unittest.TestCase):
    def test_partial_failure_and_provenance(self):
        def read(netuid):
            if netuid == 3:
                raise RuntimeError("not published")
            return SimpleNamespace(neurons=[1, 2])
        client = SimpleNamespace(subnets=SimpleNamespace(metagraph=read))
        r = sweep(client, [1, 3, 8], sdk_version="fixture", source="synthetic")
        self.assertFalse(r["complete"])
        self.assertEqual([x["netuid"] for x in r["observations"]], [1, 8])
        self.assertEqual(r["failures"], [{"netuid": 3, "error_type": "RuntimeError"}])

    def test_invalid(self):
        for ids in ([], [1, 1], [1, 2, 3, 4], [-1]):
            with self.assertRaises(ValueError):
                sweep(None, ids, sdk_version="fixture", source="synthetic")
