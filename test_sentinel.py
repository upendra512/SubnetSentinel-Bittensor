import unittest
from sentinel import Observation as O,diagnose
class Tests(unittest.TestCase):
    def test_mixed(self):
        r=diagnose([O(1,100,"ok",True),O(2,20,"ok",False),O(3,3000,"ok",True),O(4,10,"error",False),O(1,300,"ok",True)])
        self.assertEqual((r.total,r.healthy,r.timeouts,r.invalid,r.other_errors,r.median_healthy_ms,r.failing_uids),(5,2,1,1,1,200,(2,3,4)))
    def test_empty(self): self.assertIsNone(diagnose([]).median_healthy_ms)
    def test_timeout_label(self): self.assertEqual(diagnose([O(1,10,"timeout",True)]).timeouts,1)
    def test_boundary(self): self.assertEqual(diagnose([O(1,2000,"ok",True)]).healthy,1)
    def test_nonfinite(self):
        for x in (float("inf"),float("nan"),-1):
            with self.assertRaises(ValueError): diagnose([O(1,x,"ok",True)])
    def test_invalid_uid(self):
        with self.assertRaises(ValueError): diagnose([O(-1,1,"ok",True)])
    def test_threshold(self):
        with self.assertRaises(ValueError): diagnose([],0)
    def test_repeat_failures(self):
        self.assertEqual(diagnose([O(2,1,"timeout",False),O(2,2,"error",False)]).failing_uids,(2,))
if __name__=="__main__":unittest.main()
