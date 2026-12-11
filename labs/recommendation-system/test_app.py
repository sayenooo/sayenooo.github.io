import unittest
from app import SeedRecommender
class SeedProfile(unittest.TestCase):
    def setUp(self):
        self.m=SeedRecommender([(1,1,5,1),(1,2,5,2),(2,1,4,1),(2,2,5,2),(3,3,5,1),(3,4,4,2)],{1:"Alpha",2:"Beta",3:"Gamma",4:"Delta"})
    def test_similarity(self):
        r=self.m.recommend([1],"item_cf")
        self.assertEqual(r[0]["id"],2)
        self.assertNotIn(1,[x["id"] for x in r])
    def test_search(self):
        self.assertEqual(self.m.catalog("BETA")[0]["id"],2)
    def test_seed_validation(self):
        for seeds,method in [([],"item_cf"),([999],"svd32"),([True],"popularity"),([1],"bad")]:
            with self.assertRaises(ValueError):self.m.recommend(seeds,method)
    def test_popularity(self):
        self.assertEqual(self.m.recommend([],"popularity")[0]["id"],1)
    def test_projection(self):
        self.assertNotIn(1,[x["id"] for x in self.m.recommend([1],"svd32")])
if __name__=="__main__":unittest.main()
