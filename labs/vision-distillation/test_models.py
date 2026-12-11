import unittest,torch
from model import VisionTransformer,Student,distillation
class Tests(unittest.TestCase):
    def test_shapes_and_gradients(self):
        torch.set_num_threads(2)
        for m in (VisionTransformer(),Student()):
            z=m(torch.randn(3,1,28,28));self.assertEqual(tuple(z.shape),(3,10))
            z.sum().backward()
            self.assertTrue(all(p.grad is not None and torch.isfinite(p.grad).all() for p in m.parameters()))
    def test_detached_teacher(self):
        a=torch.randn(4,10,requires_grad=True);b=torch.randn(4,10,requires_grad=True);y=torch.arange(4)
        loss=distillation(a,b,y);loss.backward()
        self.assertIsNone(b.grad);self.assertTrue(torch.isfinite(a.grad).all())
    def test_ce_limit(self):
        a=torch.randn(4,10);b=torch.randn(4,10);y=torch.arange(4)
        torch.testing.assert_close(distillation(a,b,y,alpha=0),torch.nn.functional.cross_entropy(a,y))
if __name__=="__main__":unittest.main()
