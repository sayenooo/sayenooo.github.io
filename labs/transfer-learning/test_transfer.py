import unittest,torch,numpy as np
from experiment import partition,backbone,choose
class Tests(unittest.TestCase):
    def test_partition(self):
        a,b,c=partition(np.tile(np.arange(10),5000),np.tile(np.arange(10),1000))
        self.assertEqual((len(a),len(b),len(c)),(2000,500,2000))
        self.assertFalse(set(a)&set(b))
        self.assertEqual(len(set(c)),len(c))
    def test_frozen_features(self):
        torch.set_num_threads(2)
        m=backbone(False)
        self.assertFalse(any(p.requires_grad for p in m.parameters()))
        with torch.inference_mode():z=m.avgpool(m.features(torch.zeros(2,3,96,96))).flatten(1)
        self.assertEqual(tuple(z.shape),(2,576))
    def test_linear_probe(self):
        x=np.eye(10).repeat(10,axis=0);y=np.arange(10).repeat(10)
        clf,c,_=choose(x,y,x,y)
        self.assertEqual(c,.1)
        self.assertTrue(np.array_equal(clf.predict(x),y))
if __name__=="__main__":unittest.main()
