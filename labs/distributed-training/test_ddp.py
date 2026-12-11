import unittest,torch
from experiment import data,sequence,model,N,GLOBAL
from torch.utils.data import DistributedSampler
class Tests(unittest.TestCase):
    def test_sampler_parity(self):
        ds,_=data()
        for epoch in range(4):
            samplers=[DistributedSampler(ds,num_replicas=2,rank=r,shuffle=True,seed=42,drop_last=True) for r in range(2)]
            for s in samplers:s.set_epoch(epoch)
            a,b=map(list,samplers)
            self.assertFalse(set(a)&set(b))
            self.assertEqual(len(a)+len(b),N)
            self.assertEqual([i for pair in zip(a,b) for i in pair],sequence(ds,epoch))
    def test_model_determinism(self):
        self.assertTrue(all(torch.equal(a,b) for a,b in zip(model().parameters(),model().parameters())))
    def test_global_batch(self):
        self.assertEqual(GLOBAL%2,0);self.assertEqual(N%GLOBAL,0)
if __name__=="__main__":unittest.main()
