import unittest,numpy as np
from optimize_distillation import partition,choose,aggregate,CONFIGS
class Tests(unittest.TestCase):
    def test_partition(self):
        a,b,c=partition(np.tile(np.arange(10),6000))
        self.assertEqual((len(a),len(b),len(c)),(12000,3000,3000))
        self.assertEqual(len(set(np.concatenate([a,b,c]))),18000)
    def test_selection_ignores_held_out(self):
        rows=[]
        for _ in range(3):
            rows.append({n:{"history":[{"macro_f1":.8 if n=="a25_t4" else .5,"accuracy":.7}],"held_out":{"macro_f1":1. if n=="a50_t2" else 0.}} for n in CONFIGS})
        self.assertEqual(choose(rows),"a25_t4")
    def test_aggregate(self):
        a=aggregate([.25,.5,.75]);self.assertEqual(a["mean"],.5);self.assertEqual(a["sample_sd"],.25)
if __name__=="__main__":unittest.main()
