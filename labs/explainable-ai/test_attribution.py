import unittest,torch,numpy as np
from torch import nn
from attribution import group_masks,group_scores,integrated_gradients,exact_group_shapley,deletion,deletion_metrics,grad_cam
class Tests(unittest.TestCase):
    def test_groups(self):
        self.assertTrue(torch.all(group_masks().sum(0)==1))
    def test_linear_completeness(self):
        m=nn.Sequential(nn.Flatten(),nn.Linear(784,2)).eval()
        x=torch.ones(2,1,28,28);t=torch.tensor([0,1])
        delta=(m(x)-m(torch.zeros_like(x))).gather(1,t[:,None]).squeeze(1).double()
        ig=group_scores(integrated_gradients(m,x,t)).double()
        phi=exact_group_shapley(m,x,t)
        torch.testing.assert_close(phi,ig,atol=1e-5,rtol=1e-5)
        torch.testing.assert_close(phi.sum(1),delta,atol=1e-5,rtol=1e-5)
    def test_deletion(self):
        m=nn.Sequential(nn.Flatten(),nn.Linear(784,2,bias=False))
        with torch.no_grad():m[1].weight.fill_(1)
        r=deletion(m,torch.ones(1,1,28,28),torch.tensor([0]),torch.arange(8)[None])
        self.assertEqual(r[0,0],784);self.assertEqual(r[0,-1],0)
        self.assertEqual(deletion_metrics(r)["drop_half"],392)
    def test_cam(self):
        m=nn.Sequential(nn.Conv2d(1,4,3,padding=1),nn.ReLU(),nn.AdaptiveAvgPool2d(1),nn.Flatten(),nn.Linear(4,2))
        a=grad_cam(m,torch.ones(2,1,28,28),torch.tensor([0,1]),m[1])
        self.assertEqual(tuple(a.shape),(2,1,28,28));self.assertTrue(torch.isfinite(a).all());self.assertTrue((a>=0).all())
        self.assertEqual(len(m[1]._forward_hooks),0)
if __name__=="__main__":
    torch.set_num_threads(2);unittest.main()
