import unittest
import numpy as np
from robustness import corrupt
class Corruption(unittest.TestCase):
    def test_shift_no_wrap(self):
        x=np.zeros((1,1,28,28),dtype=np.uint8);x[0,0,0,0]=255;x[0,0,0,27]=255
        y=corrupt(x,"shift_right_3");self.assertEqual(y[0,0,0,3],255);self.assertEqual(y.sum(),255)
    def test_dim(self):
        x=np.full((1,1,28,28),200,dtype=np.uint8);self.assertTrue(np.all(corrupt(x,"dim_50pct")==100))
    def test_noise(self):
        x=np.full((1,1,28,28),128,dtype=np.uint8);a=corrupt(x,"noise_sd_25");self.assertEqual(a.dtype,np.uint8);self.assertTrue(np.array_equal(a,corrupt(x,"noise_sd_25")));self.assertFalse(np.array_equal(a,x))
if __name__=="__main__":unittest.main()
