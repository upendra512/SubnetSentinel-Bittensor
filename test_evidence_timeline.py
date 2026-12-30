import unittest
from evidence_timeline import timeline
from compare_sweeps import compare
from test_compare_sweeps import report

class EvidenceTimelineTest(unittest.TestCase):
    def test_historical_report(self):
        a=report("2026-12-29T00:00:00+00:00",256)
        b=report("2026-12-30T00:00:00+00:00",257)
        evidence=compare(a,b)
        result=timeline(evidence)
        self.assertEqual(result["successful_pairs"],1)
        self.assertEqual(result["subnets"][0]["counts"],[256,257])
        evidence["rows"][0]["count_delta"]=5
        with self.assertRaises(ValueError):timeline(evidence)
    def test_invalid_latency_and_duplicate_failure(self):
        a=report("2026-12-29T00:00:00+00:00",256)
        b=report("2026-12-30T00:00:00+00:00",257)
        b["observations"][0]["read_elapsed_ms"]=float("nan")
        with self.assertRaises(ValueError):compare(a,b)
        b={"source":"live","requested":[1],"complete":False,"observations":[],
           "failures":[{"netuid":1},{"netuid":1}]}
        with self.assertRaises(ValueError):compare(a,b)
