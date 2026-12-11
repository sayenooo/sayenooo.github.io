import unittest
import numpy as np
from experiment import temporal_split,fit,topk,metrics,evaluate

class Contract(unittest.TestCase):
    def test_time_boundary(self):
        rows=[(1,1,5,1),(1,2,4,2),(2,1,5,3),(2,2,4,3),(1,3,5,4)]
        a,b,t=temporal_split(rows,.6)
        self.assertLess(max(x[3] for x in a),min(x[3] for x in b))
        self.assertEqual(t,3)
        self.assertEqual(len(a)+len(b),len(rows))
    def test_seen_and_ties(self):
        self.assertEqual(topk(np.array([99.,2.,2.]),np.array([True,False,False]),[1,3,2],2),[2,3])
    def test_metrics(self):
        m=metrics([1,2],{2},2)
        self.assertEqual(m["recall"],1)
        self.assertEqual(m["precision"],.5)
        self.assertEqual(m["mrr"],.5)
        self.assertAlmostEqual(m["ndcg"],1/np.log2(3))
    def test_fit(self):
        train=[(1,1,5,1),(1,2,2,2),(2,2,5,3),(2,3,5,4)]
        u,i,seen,liked,models=fit(train)
        self.assertTrue(seen[u[1],i[2]])
        self.assertEqual(liked[u[1],i[2]],0)
        self.assertEqual(set(models),{"popularity","item_cf","svd32"})
        self.assertTrue(all(np.isfinite(x).all() for x in models.values()))
    def test_cold_start_accounting(self):
        rows=[(1,1,5,1),(2,2,5,2),(2,3,5,3),(1,3,2,4),(2,1,4,5),(1,4,2,6),(1,5,5,10),(1,6,2,11),(1,2,5,12),(3,4,5,13)]
        r=evaluate(rows)
        self.assertEqual(r["train_events"]+r["test_events"],len(rows))
        self.assertEqual(r["test_positive_events"],r["cold_user_positive_events"]+r["cold_item_positive_events_warm_user"]+r["seen_positive_events"]+r["eligible_positive_events"])
if __name__=="__main__":unittest.main()
