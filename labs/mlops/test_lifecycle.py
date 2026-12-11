import copy,tempfile,unittest
import numpy as np
from train import train,digest
from registry import register,activate,rollback,resolve,state
from drift import analyze,demo
class Lifecycle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.a,cls.r=train()
    def test_registry(self):
        with tempfile.TemporaryDirectory() as root:
            one=register(root,self.a,self.r);activate(root,one)
            self.assertEqual(resolve(root).parent.name,one)
            # Synthetic version for lifecycle testing, not a separately trained model.
            a=copy.deepcopy(self.a);a["payload"]["test_version_marker"]="fixture";a["model_id"]=digest(a["payload"])
            r=copy.deepcopy(self.r);r["model_id"]=a["model_id"]
            two=register(root,a,r);activate(root,two)
            self.assertEqual(state(root)["previous"],one)
            self.assertEqual(rollback(root)["active"],one)
            self.assertEqual(resolve(root).parent.name,one)
    def test_reject_report(self):
        with tempfile.TemporaryDirectory() as root:
            r=copy.deepcopy(self.r);r["validation"]["macro_f1"]=.1
            with self.assertRaises(ValueError):register(root,self.a,r)
            with self.assertRaises(ValueError):activate(root,"../bad")
            with self.assertRaises(ValueError):rollback(root)
    def test_drift(self):
        ref=np.linspace(0,1,100).reshape(-1,1)
        self.assertEqual(analyze(ref,ref,["x"])["flagged"],[])
        self.assertEqual(analyze(ref,ref+10,["x"])["flagged"],["x"])
    def test_small_batch(self):
        with self.assertRaises(ValueError):analyze(np.zeros((29,1)),np.zeros((40,1)),["x"])
    def test_demo(self):self.assertIn("alcohol",demo()["synthetic_shift"]["flagged"])
if __name__=="__main__":unittest.main()
