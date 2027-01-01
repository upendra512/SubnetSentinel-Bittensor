import unittest
from datetime import datetime, timedelta, timezone

from compare_sweeps import compare
from test_review_queue import capture
from window_report import report


class WindowTests(unittest.TestCase):
    def setUp(self):
        stamp = datetime(2026, 12, 1, tzinfo=timezone.utc)
        self.old = capture(3, 100, stamp)
        self.a = capture(3, 110, stamp + timedelta(days=1))
        self.b = capture(3, 110, stamp + timedelta(days=1, seconds=10))
        self.pair = {"captures": [self.a, self.b], "comparison": compare(self.a, self.b)}

    def test_stable_short_window_can_hide_baseline_change(self):
        row = report(self.old, self.pair)["rows"][0]
        self.assertEqual(row["status"], "review change")
        self.assertEqual(row["baseline_window"]["delta_to_first"], 10)
        self.assertEqual(row["baseline_window"]["delta_to_last"], 10)
        self.assertEqual(row["baseline_window"]["elapsed_seconds"], 86410)
        self.assertEqual(row["interval_seconds"], 10)

    def test_reusing_first_read_as_baseline_fails(self):
        with self.assertRaises(ValueError):
            report(self.a, self.pair)

    def test_failed_baseline_keeps_current_data(self):
        self.old.update(complete=False, observations=[], failures=[{"netuid": 3}])
        result = report(self.old, self.pair)
        self.assertEqual(result["baseline_coverage"], 0)
        self.assertIsNone(result["rows"][0]["baseline_window"])
        self.assertEqual(result["rows"][0]["current_count"], 110)
