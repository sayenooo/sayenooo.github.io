import unittest,numpy as np
from metrics import log_prob,fit_temperature,nll,summarize,selective,choose_threshold,corrupt
from experiment import partition
class Tests(unittest.TestCase):
    def test_uniform(self):
        r=summarize(np.zeros((4,2)),np.array([0,1,0,1]))
        self.assertAlmostEqual(r["ece"],0.)
        self.assertAlmostEqual(r["nll"],np.log(2))
        self.assertAlmostEqual(r["brier"],.5)
        self.assertEqual(sum(b["count"] for b in r["bins"]),4)
    def test_overconfident(self):
        z=np.array([[10.,0.]]*4);y=np.array([0,1,0,1])
        t=fit_temperature(z,y)
        self.assertGreater(t,1.)
        self.assertLess(nll(z,y,t),nll(z,y))
        self.assertEqual(summarize(z,y,t)["accuracy"],summarize(z,y)["accuracy"])
    def test_selective(self):
        z=np.array([[9.,0.],[1.,0.],[0.,2.],[0.,0.]])
        y=np.array([0,1,1,1]);th=choose_threshold(z,1.,.5)
        r=selective(z,y,1.,th)
        self.assertEqual(r["coverage"],.5);self.assertEqual(r["risk"],0.)
        self.assertIsNone(selective(z,y,1.,1.)["risk"])
    def test_corruptions(self):
        x=np.ones((2,1,28,28),np.float32)
        self.assertEqual(corrupt(x,"shift")[:,:,:,:3].sum(),0)
        self.assertTrue(np.all(corrupt(x,"dim")==.5))
        self.assertTrue(np.array_equal(corrupt(x,"noise"),corrupt(x,"noise")))
        self.assertTrue(np.array_equal(x,np.ones_like(x)))
    def test_partition(self):
        a,b,c=partition(np.tile(np.arange(10),6000))
        self.assertEqual((len(a),len(b),len(c)),(12000,3000,3000))
        self.assertEqual(len(set(np.r_[a,b,c])),18000)
    def test_invalid_temperature(self):
        with self.assertRaises(ValueError):log_prob(np.zeros((2,2)),0.)
if __name__=="__main__":unittest.main()
