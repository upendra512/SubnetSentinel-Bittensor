import unittest
from unittest.mock import Mock
from live_probe import probe


class LiveProbeTests(unittest.TestCase):
    def test_only_summary(self):
        client=Mock()
        client.subnets.metagraph.return_value={"neurons":[{"axon":"sensitive-to-output"},{"axon":"another"}]}
        report=probe(client,1,sdk_version="fixture",source="synthetic")
        self.assertEqual(report["neuron_count"],2)
        self.assertNotIn("axon",str(report))
        client.subnets.metagraph.assert_called_once_with(netuid=1)

    def test_empty_is_not_success(self):
        client=Mock()
        client.subnets.metagraph.return_value={"neurons":[]}
        with self.assertRaises(ValueError):
            probe(client,1,sdk_version="fixture",source="synthetic")

    def test_missing_collection(self):
        client=Mock()
        client.subnets.metagraph.return_value={}
        with self.assertRaises(ValueError):
            probe(client,1,sdk_version="fixture",source="synthetic")
