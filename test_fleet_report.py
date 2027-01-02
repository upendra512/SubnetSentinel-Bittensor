from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import unittest

from compare_sweeps import compare
from fleet_report import summarize
from test_review_queue import capture


def batch(n, change=0):
    start = datetime(2027, 1, 1, tzinfo=timezone.utc)
    a = capture(n, 100, start)
    b = capture(n, 100 + change, start + timedelta(seconds=15))
    return {"job_id": n, "captures": [a, b], "comparison": compare(a, b)}


class FleetTests(unittest.TestCase):
    def test_prioritize_change_and_track_absent_flags(self):
        r = summarize({"batches": [batch(1), batch(2, 2)]})
        self.assertEqual(r["fully_observed"], 0)
        self.assertEqual(r["review_changes"], 1)
        self.assertEqual(r["rows"][0]["netuid"], 2)
        self.assertEqual(r["rows"][1]["status"], "partial coverage")

    def test_reject_subnet_or_job_reuse(self):
        for second in [dict(batch(1), job_id=2), dict(batch(2), job_id=1)]:
            with self.assertRaises(ValueError):
                summarize({"batches": [batch(1), second]})

    def test_incomplete_reads_stay_visible(self):
        pair = batch(3)
        a, b = pair["captures"]
        b.update(observations=[], complete=False, failures=[{"netuid": 3}])
        pair["comparison"] = compare(a, b)
        r = summarize({"batches": [pair]})
        self.assertEqual((r["readings"], r["expected_readings"]), (1, 2))
        self.assertEqual(r["rows"][0]["status"], "missing observation")

    def test_reject_forged_result_or_sdk_drift(self):
        edited = batch(2)
        edited["comparison"]["rows"][0]["after"] += 1
        with self.assertRaises(ValueError):
            summarize({"batches": [edited]})
        other = batch(2)
        for sweep in other["captures"]:
            sweep["observations"][0]["sdk_version"] = "different"
        with self.assertRaises(ValueError):
            summarize({"batches": [batch(1), other]})

    def test_archived_four_job_run(self):
        data = json.loads(Path(__file__).with_name("FINNEY_PAIRS_2027-01-02.json").read_text())
        report = summarize(data)
        self.assertEqual((report["subnets"], report["readings"]), (12, 24))
        self.assertEqual({row["netuid"] for row in report["rows"]}, set(range(1, 13)))
