import unittest
from types import SimpleNamespace
from live_probe import neuron_summary
from compare_sweeps import flag_counts

class NeuronSummaryTests(unittest.TestCase):
    def test_complete_flags_without_keys(self):
        out=neuron_summary([{"active":True,"validator_permit":False,"hotkey":"not logged"},
                            SimpleNamespace(active=1,validator_permit=True,hotkey="not logged")])
        self.assertEqual(out["active"],{"available":True,"count":2,"sample_count":2})
        self.assertEqual(out["validator_permit"]["count"],1)
        self.assertEqual(flag_counts({"neuron_flags":out,"neuron_count":2}),{"active":2,"validator_permit":1})
        self.assertNotIn("hotkey",str(out))

    def test_partial_or_invalid_flags_are_unknown(self):
        out=neuron_summary([{"active":0,"validator_permit":7},{"validator_permit":False}])
        self.assertFalse(out["active"]["available"])
        self.assertIsNone(out["validator_permit"]["count"])
        self.assertEqual(flag_counts({"neuron_flags":out,"neuron_count":2}),{})

    def test_tampered_counts_refused(self):
        with self.assertRaises(ValueError):
            flag_counts({"neuron_count":2,"neuron_flags":{"active":{"available":True,"count":3,"sample_count":2}}})
