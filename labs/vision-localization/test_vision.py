import unittest
import numpy as np
import torch
from data import scenes
from metrics import canonical,iou,average_precision
from model import Detector,loss
class Tests(unittest.TestCase):
    def test_iou(self):
        self.assertEqual(iou((0,0,2,2),(0,0,2,2)),1)
        self.assertEqual(iou((0,0,2,2),(2,2,3,3)),0)
        self.assertEqual(canonical([0,0,1,1],3),(32,32,64,64))
    def test_ap_duplicates(self):
        a=(0,0,4,4);b=(10,10,14,14)
        self.assertAlmostEqual(average_precision([(1,0,0,a),(.9,0,0,a),(.8,0,0,b)],[(0,0,a),(0,0,b)],.5),5/6)
    def test_scene(self):
        x=np.zeros((30,1,28,28),np.uint8);x[:,:,5:15,8:18]=255
        ds,used=scenes(x,np.zeros(30,np.int64),np.arange(30),8,8)
        self.assertEqual(len(set(used)),len(used))
        for _,m,o,c,b in ds:
            self.assertEqual(int(m.sum()),int(o.sum())*100)
            self.assertTrue(1<=int(o.sum())<=3)
            for cell in range(4):
                if o[cell]:
                    x1,y1,x2,y2=map(int,canonical(b[cell],cell))
                    self.assertEqual(int(m[:,y1:y2,x1:x2].sum()),100)
    def test_model_backward(self):
        torch.set_num_threads(2)
        for skip in (False,True):
            model=Detector(skip); x=torch.zeros(2,1,64,64);m=x.clone();o=torch.ones(2,4);c=torch.zeros(2,4,dtype=torch.long);b=torch.zeros(2,4,4)
            out=model(x);self.assertEqual(out[-1].shape,x.shape);l=loss(out,m,o,c,b);l.backward()
            self.assertTrue(all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters()))
if __name__=="__main__":unittest.main()
