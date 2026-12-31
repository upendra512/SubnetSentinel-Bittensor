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
