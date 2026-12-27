import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CompareCLITests(unittest.TestCase):
    def test_comparison_end_to_end(self):
        with tempfile.TemporaryDirectory() as directory:
            p,q=Path(directory)/"before.jsonl",Path(directory)/"after.jsonl"
            p.write_text("\n".join(json.dumps({"uid":1,"latency_ms":100,"status":"ok","payload_valid":True}) for _ in range(3)))
            q.write_text("\n".join(json.dumps({"uid":1,"latency_ms":100,"status":"error","payload_valid":False}) for _ in range(3)))
            report=json.loads(subprocess.check_output([sys.executable,"compare_cli.py",str(p),str(q)],text=True))
            self.assertEqual(report["changed"],[{"uid":1,"change":"regression","delta":1.0}])
            self.assertEqual(report["source"],"offline_fixture_comparison")
