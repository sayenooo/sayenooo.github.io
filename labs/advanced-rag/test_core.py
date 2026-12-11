import unittest
from core import rrf,metrics
class TestRanking(unittest.TestCase):
    def test_fusion(self):
        self.assertEqual(rrf(["a","b"],["c","b"])[0],"b")
        self.assertEqual(set(rrf(["a","b"],["c","b"])),{"a","b","c"})
    def test_metrics(self):
        a=metrics(["x","a","b"],{"a":1,"b":1})
        self.assertEqual(a["recallAt10"],1)
        self.assertEqual(a["mrrAt10"],.5)
        self.assertLess(a["ndcgAt10"],1)
    def test_duplicates_rejected(self):
        with self.assertRaises(AssertionError): metrics(["a","a"],{"a":1})
if __name__=="__main__":unittest.main()
