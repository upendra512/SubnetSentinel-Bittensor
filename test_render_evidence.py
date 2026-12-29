import unittest
from render_evidence import render


class EvidenceTest(unittest.TestCase):
    def test_provenance_and_escape(self):
        r={"source":"live","requested":[1,3],"complete":False,"observations":[{"netuid":1,"source":"live","neuron_count":256,"read_elapsed_ms":123,"sdk_version":"<script>","observed_at":"2026-12-29"}],"failures":[{"netuid":3,"error_type":"Timeout"}]}
        page=render(r)
        self.assertIn("256",page)
        self.assertIn("Unavailable",page)
        self.assertIn("&lt;script&gt;",page)
        self.assertNotIn("<script>",page)
        self.assertIn("Not a real-time monitor",page)
        r["source"]="synthetic"
        with self.assertRaises(ValueError):
            render(r)
