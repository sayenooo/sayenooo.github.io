import struct,unittest
import numpy as np
import torch
from experiment import read_idx,CNN,tensor_set
class Contract(unittest.TestCase):
    def test_images(self):
        a=read_idx(struct.pack(">IIII",2051,1,28,28)+bytes(784),True)
        self.assertEqual(a.shape,(1,1,28,28))
    def test_invalid(self):
        for raw in (b"",struct.pack(">IIII",2051,1,28,28)+bytes(10),struct.pack(">II",2049,1)+bytes([10])):
            with self.assertRaises(ValueError):read_idx(raw,len(raw)!=9)
    def test_labels(self):self.assertEqual(read_idx(struct.pack(">II",2049,2)+bytes([0,9]),False).tolist(),[0,9])
    def test_normalize(self):
        ds=tensor_set(np.full((1,1,28,28),255,dtype=np.uint8),np.array([1],dtype=np.uint8))
        self.assertEqual(float(ds[0][0].max()),1.)
        self.assertEqual(ds[0][1].dtype,torch.int64)
    def test_cnn(self):
        model=CNN();out=model(torch.zeros((2,1,28,28)));self.assertEqual(tuple(out.shape),(2,10))
        nnloss=torch.nn.functional.cross_entropy(out,torch.tensor([0,1]));nnloss.backward()
        self.assertTrue(all(p.grad is not None for p in model.parameters()))
if __name__=="__main__":unittest.main()
