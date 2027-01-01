import unittest
from compare_sweeps import compare

def report(timestamp,count):
    return {"source":"live","requested":[1],"complete":True,"failures":[],
            "observations":[{"netuid":1,"source":"live","network":"finney","observed_at":timestamp,"neuron_count":count,"sdk_version":"fixture","read_elapsed_ms":12}]}

class CompareTest(unittest.TestCase):
    def test_change_and_order(self):
        a=report("2026-12-29T00:00:00+00:00",256);b=report("2026-12-30T00:00:00+00:00",257)
        r=compare(a,b)
        self.assertEqual(r["rows"][0]["count_delta"],1)
        self.assertTrue(r["complete"])
        with self.assertRaises(ValueError):compare(b,a)
    def test_failure_visible(self):
        a=report("2026-12-29T00:00:00+00:00",256)
        b={"source":"live","requested":[1],"complete":False,"observations":[],"failures":[{"netuid":1,"error_type":"Timeout"}]}
        self.assertFalse(compare(a,b)["complete"])

    def test_boolean_id_cannot_stand_in_for_netuid_one(self):
        a=report("2026-12-29T00:00:00+00:00",1)
        b=report("2026-12-30T00:00:00+00:00",1)
        b["observations"][0]["netuid"]=True
        with self.assertRaises(ValueError):compare(a,b)
        b.update(complete=False,observations=[],failures=[{"netuid":True}])
        with self.assertRaises(ValueError):compare(a,b)

    def test_boolean_coverage_is_invalid(self):
        a=report("2026-12-29T00:00:00+00:00",1)
        b=report("2026-12-30T00:00:00+00:00",1)
        b["observations"][0]["neuron_flags"]={"active":{"sample_count":True,"available":True,"count":0}}
        with self.assertRaises(ValueError):compare(a,b)
