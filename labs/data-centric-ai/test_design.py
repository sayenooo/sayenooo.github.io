import unittest
import numpy as np
from sklearn.datasets import load_digits
from experiment import split,design,score,aggregate
class Tests(unittest.TestCase):
    def setUp(self):
        self.y=load_digits().target
        self.pool,self.test=split(self.y)
        self.m=design(self.y,self.pool,42)
    def test_partition(self):
        for ids,y,_ in self.m.values():
            self.assertEqual(len(set(ids)),len(ids));self.assertFalse(set(ids)&set(self.test))
            self.assertEqual(len(ids),len(y))
    def test_matched_design(self):
        a,b,_=self.m["balanced_clean"];s,_,_=self.m["small_clean"]
        self.assertTrue(set(s)<=set(a))
        ids,y,_=self.m["imbalanced"]
        self.assertEqual(np.bincount(y).tolist(),[20]*5+[100]*5)
        self.assertEqual(len(ids),len(a))
        w,z,c=self.m["imbalanced_weighted"]
        np.testing.assert_array_equal(ids,w);np.testing.assert_array_equal(y,z);self.assertEqual(c,"balanced")
    def test_noise_and_repair(self):
        ids,y,_=self.m["balanced_clean"]
        a,b,_=self.m["noisy_labels"];c,d,_=self.m["oracle_half_repair"]
        np.testing.assert_array_equal(a,ids);np.testing.assert_array_equal(c,ids)
        self.assertEqual(int((y!=b).sum()),120)
        self.assertEqual(int((y!=d).sum()),60)
        self.assertTrue(np.all((d==y)|(d==b)))
    def test_reproducible(self):
        for name,(a,b,c) in design(self.y,self.pool,42).items():
            np.testing.assert_array_equal(a,self.m[name][0]);np.testing.assert_array_equal(b,self.m[name][1])
    def test_metrics(self):
        y=np.arange(10);self.assertEqual(score(y,y)["macro_f1"],1)
        self.assertEqual(aggregate([1.,2.,3.])["sample_sd"],1)
if __name__=="__main__":unittest.main()
