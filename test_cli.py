import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from cli import load_observations


class ReplayTests(unittest.TestCase):
    def test_fixture_report(self):
        output = subprocess.check_output([sys.executable, "cli.py", "sample.synthetic.jsonl"], text=True)
        result = json.loads(output)
        self.assertEqual(result["source"], "offline_fixture")
        self.assertEqual(result["healthy"], 1)
        self.assertEqual(result["failing_uids"], [2, 3, 4])

    def test_rejects_malformed_boolean(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.jsonl"
            path.write_text('{"uid":1,"latency_ms":5,"status":"ok","payload_valid":"true"}')
            with self.assertRaisesRegex(ValueError, "line 1"):
                load_observations(path)
