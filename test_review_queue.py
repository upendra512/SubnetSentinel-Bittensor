import unittest
from compare_sweeps import compare
from review_queue import reviews
from datetime import datetime,timezone,timedelta

def capture(n,count,stamp):
    return {"source":"live","requested":[n],"complete":True,"failures":[],
            "observations":[{"source":"live","network":"finney","netuid":n,"neuron_count":count,
            "sdk_version":"fixture","observed_at":stamp.isoformat(),"read_elapsed_ms":1}]}

class ReviewsTest(unittest.TestCase):
    def test_change_from_history_not_health_claim(self):
        t=datetime(2026,12,1,tzinfo=timezone.utc)
        prev=compare(capture(1,20,t),capture(1,20,t+timedelta(seconds=1)))
        a,b=capture(1,21,t+timedelta(days=1)),capture(1,21,t+timedelta(days=1,seconds=1))
        report=reviews(prev,{"captures":[a,b],"comparison":compare(a,b)})
        self.assertEqual(report["rows"][0]["historical_count_delta"],1)
        self.assertEqual(report["rows"][0]["status"],"review change")
        self.assertNotIn("unhealthy",str(report))
    def test_reject_forged_current_summary(self):
        t=datetime(2026,12,1,tzinfo=timezone.utc)
        a,b=capture(1,20,t),capture(1,20,t+timedelta(seconds=1))
        with self.assertRaises(ValueError):reviews(compare(a,b),{"captures":[a,b],"comparison":{}})

class CoverageTest(unittest.TestCase):
    def setUp(self):
        t = datetime(2026, 12, 1, tzinfo=timezone.utc)
        self.a, self.b = capture(1, 20, t), capture(1, 20, t + timedelta(seconds=1))
        self.history = compare(self.a, self.b)
        for sample in (self.a, self.b):
            sample["observations"][0]["neuron_flags"] = {
                name: {"count": count, "available": True, "sample_count": 20}
                for name, count in (("active", 5), ("validator_permit", 0))}

    def report(self):
        return reviews(self.history, {"captures": [self.a, self.b], "comparison": compare(self.a, self.b)})

    def test_measured_zero_has_coverage(self):
        report = self.report()
        self.assertEqual(report["fully_observed"], 1)
        row = report["rows"][0]
        self.assertEqual(row["status"], "no change observed")
        self.assertEqual(row["flag_shares"]["validator_permit"]["before_pct"], 0)

    def test_unavailable_is_not_zero(self):
        self.b["observations"][0]["neuron_flags"]["active"].update(count=None, available=False)
        del self.a["observations"][0]["neuron_flags"]["validator_permit"]
        report = self.report()
        row = report["rows"][0]
        self.assertEqual(report["fully_observed"], 0)
        self.assertEqual(row["status"], "partial coverage")
        self.assertEqual(row["missing_flags"], {"before": ["validator_permit"], "after": ["active"]})
        self.assertEqual(row["flag_shares"], {})

    def test_denominator_change_survives_partial_coverage(self):
        after = self.b["observations"][0]
        after["neuron_count"] = 25
        del after["neuron_flags"]["validator_permit"]
        after["neuron_flags"]["active"]["sample_count"] = 25
        row = self.report()["rows"][0]
        self.assertEqual(row["status"], "review change")
        self.assertEqual(row["flag_shares"]["active"]["delta_percentage_points"], -5)

    def test_missing_sweep_does_not_count_as_covered(self):
        self.b.update(complete=False, observations=[], failures=[{"netuid": 1}])
        report = self.report()
        self.assertEqual(report["fully_observed"], 0)
        self.assertEqual(report["rows"][0]["status"], "missing observation")
