import unittest
from compare import compare
from sentinel import Observation


def obs(uid, good=True, count=3):
    return [Observation(uid, 100, "ok" if good else "error", good) for _ in range(count)]


class CompareTests(unittest.TestCase):
    def test_regression_and_recovery(self):
        r=compare(obs(1)+obs(2,False),obs(1,False)+obs(2))
        self.assertEqual([x["change"] for x in r["changed"]],["regression","recovery"])

    def test_missing_not_failure(self):
        r=compare(obs(1),obs(2))
        self.assertEqual(r["missing"],[1]);self.assertEqual(r["new"],[2]);self.assertFalse(r["changed"])

    def test_insufficient(self):
        self.assertEqual(compare(obs(1,count=1),obs(1,False))["insufficient"],[1])

    def test_stable(self):
        self.assertEqual(compare(obs(1),obs(1))["stable"],[1])

    def test_empty(self):
        self.assertEqual(compare([],[])["changed"],[])

    def test_invalid_threshold(self):
        with self.assertRaises(ValueError): compare([],[],min_samples=0)
