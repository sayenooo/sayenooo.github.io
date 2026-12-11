import unittest
import torch
from model import Decoder, N_KEYS, N_VALUES
from experiment import make_splits

class DecoderTests(unittest.TestCase):
    def test_contexts_disjoint_and_labels_correct(self):
        seen = set()
        for x, y in make_splits((120, 40, 60)):
            for row, target in zip(x.tolist(), y.tolist()):
                mapping = dict(zip(row[:-1:2], (v-N_KEYS for v in row[1:-1:2])))
                self.assertEqual(len(mapping), 4)
                self.assertEqual(mapping[row[-1]], target)
                signature = tuple(sorted(mapping.items()))
                self.assertNotIn(signature, seen)
                seen.add(signature)

    def test_causality(self):
        torch.manual_seed(7)
        model = Decoder().eval()
        a = torch.tensor([[1, 16, 2, 17, 3, 18, 4, 19, 1]])
        b = a.clone()
        b[:, 5:] = torch.tensor([20, 5, 21, 2])
        with torch.no_grad():
            pa, pb = model(a), model(b)
        torch.testing.assert_close(pa[:, :5], pb[:, :5], atol=1e-6, rtol=1e-6)
        self.assertEqual(pa.shape, (1, 9, N_VALUES))

    def test_finite_gradients(self):
        model = Decoder()
        x, y = make_splits((8,))[0]
        loss = torch.nn.functional.cross_entropy(model(x)[:, -1], y)
        loss.backward()
        self.assertTrue(all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters()))

if __name__ == "__main__":
    torch.set_num_threads(2)
    unittest.main()
