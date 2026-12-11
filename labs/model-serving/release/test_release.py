import unittest,numpy as np
from core import Router,gate,bucket
def f(x):return np.eye(10)[[1]]
def g(x):return np.eye(10)[[2]]
class Tests(unittest.TestCase):
    def test_gate(self):
        a=dict(accuracy=.85,macro_f1=.85)
        self.assertTrue(gate(a,a,.999,.74)["passed"])
        self.assertFalse(gate(a,dict(accuracy=.7,macro_f1=.7),.999,.74)["passed"])
        self.assertFalse(gate(a,a,.98,.74)["passed"])
        with self.assertRaises(ValueError):gate(a,a,float("nan"),.74)
    def test_shadow(self):
        r=Router(f,g);r.shadow=True
        self.assertEqual(r.route("a",None),dict(version="fp32",class_id=1))
        self.assertEqual(r.stats["shadow_mismatch"],1)
    def test_rollback(self):
        def fail(x):raise RuntimeError()
        r=Router(f,fail)
        with self.assertRaises(ValueError):r.release({"passed":False})
        r.release({"passed":True},20)
        i=next(str(i) for i in range(1000) if bucket(str(i))<20)
        self.assertEqual(r.route(i,None)["version"],"fp32")
        self.assertEqual(r.percent,0);self.assertEqual(r.stats["rollback"],1)
        self.assertEqual(r.route(i,None)["class_id"],1)
    def test_routing(self):
        r=Router(f,g);r.release({"passed":True},20)
        for i in range(100):
            self.assertEqual(r.route(str(i),None)["version"],"int8" if bucket(str(i))<20 else "fp32")
if __name__=="__main__":unittest.main()
