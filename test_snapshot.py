import unittest
from unittest.mock import Mock
from snapshot import fetch_metagraph


class SnapshotTests(unittest.TestCase):
    def test_read_only_request(self):
        client = Mock()
        client.read.return_value = {"netuid": 7}
        report = fetch_metagraph(client, 7, source="synthetic")
        client.read.assert_called_once_with("metagraph", netuid=7)
        self.assertEqual(report["source"], "synthetic")
        self.assertEqual(report["metagraph"], {"netuid": 7})

    def test_rejects_invalid_netuid_before_io(self):
        client = Mock()
        for value in (True, -1, 65536, "7"):
            with self.assertRaises(ValueError):
                fetch_metagraph(client, value, source="synthetic")
        client.read.assert_not_called()

    def test_unavailable_is_not_fake_data(self):
        client = Mock()
        client.read.return_value = None
        with self.assertRaises(ValueError):
            fetch_metagraph(client, 7, source="synthetic")

    def test_missing_provenance_rejected(self):
        client = Mock()
        with self.assertRaises(ValueError):
            fetch_metagraph(client, 7, source="unknown")
        client.read.assert_not_called()
