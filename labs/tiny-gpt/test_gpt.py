import unittest, torch
from model import GPT, encode, decode, generate, VOCAB, CONTEXT
from corpus import split
from experiment import windows,evaluate
class Tests(unittest.TestCase):
    def test_roundtrip(self):
        self.assertEqual(decode(encode("Hello, мир!")),"Hello, мир!")
    def test_split(self):
        a,b,c=split(bytes(range(100)))
        self.assertEqual((len(a),len(b),len(c)),(80,10,10))
        self.assertEqual(a+b+c,bytes(range(100)))
    def test_windows(self):
        x=torch.arange(2*CONTEXT+3)
        self.assertEqual(windows(x)[:,1:].flatten().tolist(),list(range(1,2*CONTEXT+1)))
        r=evaluate(None,x,torch.zeros(VOCAB,VOCAB))
        self.assertEqual(r["target_bytes"],128)
        self.assertAlmostEqual(r["perplexity_per_byte"],256,places=2)
    def test_causal_and_gradient(self):
        m=GPT(); a=torch.randint(VOCAB,(2,12)); b=a.clone(); b[:,6:]=(b[:,6:]+1)%VOCAB
        torch.testing.assert_close(m(a)[:,:6],m(b)[:,:6],atol=1e-5,rtol=1e-5)
        torch.nn.functional.cross_entropy(m(a)[:,:-1].reshape(-1,VOCAB),a[:,1:].reshape(-1)).backward()
        self.assertTrue(all(p.grad is not None and torch.isfinite(p.grad).all() for p in m.parameters()))
    def test_generation(self):
        m=GPT(); a=generate(m,"Hello",new_bytes=8,seed=8)
        self.assertEqual(a,generate(m,"Hello",new_bytes=8,seed=8))
        self.assertTrue(a.startswith("Hello"))
if __name__=="__main__":
    torch.set_num_threads(2); unittest.main()
