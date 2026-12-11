import unittest
from cold_start import profile
from app import SeedRecommender
class ColdStart(unittest.TestCase):
    def test_ties_and_catalog(self):
        rows=[(9,1,5,10),(9,2,5,10),(9,3,2,11),(9,4,5,12),(9,99,5,13)]
        seeds,seen,targets=profile(rows,{1,2,3,4},1)
        self.assertEqual(seeds,[1])
        self.assertEqual(seen,{1,2})
        self.assertEqual(targets,{4})
    def test_insufficient(self):
        self.assertIsNone(profile([(9,1,5,1)],{1},3))
    def test_hybrid_exclusions(self):
        m=SeedRecommender([(1,1,5,1),(1,2,5,2),(2,1,5,1),(2,2,5,2),(3,3,5,1),(3,4,5,2)],{})
        self.assertEqual({i for i,_ in m.rank([1],"hybrid",[2])},{3,4})
    def test_hybrid_determinism(self):
        m=SeedRecommender([(1,1,5,1),(1,2,5,2),(2,3,5,1)],{})
        self.assertEqual(m.rank([1],"hybrid"),m.rank([1,1],"hybrid"))
if __name__=="__main__":unittest.main()
