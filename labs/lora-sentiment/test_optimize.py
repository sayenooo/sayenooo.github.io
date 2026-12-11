import unittest
import numpy as np
from optimize import partition,score,key
class Tests(unittest.TestCase):
    def test_partition(self):
        raw={part:[dict(sentence=f"{part} {label} {i}",label=label,idx=i+label*1000) for label in (0,1) for i in range(800)] for part in ("train","validation")}
        tr,dev,held,old=partition(raw)
        self.assertEqual([len(x) for x in (tr,dev,held,old)],[512,128,256,256])
        self.assertFalse({r["sentence"] for r in held}&{r["sentence"] for r in old})
    def test_score(self):
        s=score(np.array([0,1,1,0]),np.array([[.9,.1],[.1,.9],[.9,.1],[.8,.2]]))
        self.assertEqual(s["accuracy"],.75);self.assertEqual(s["positive_recall"],.5)
        self.assertGreater(key(s),key(dict(macro_f1=0,cross_entropy=0)))
if __name__=="__main__":unittest.main()
