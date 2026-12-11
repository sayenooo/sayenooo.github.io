import unittest
from external_eval import external_sample
class Tests(unittest.TestCase):
    def test_external_sample(self):
        rows=[dict(text=f"review {i}",label=i//12500) for i in range(25000)]
        a=external_sample(rows,{"review 1"})
        self.assertEqual(len(a),256)
        self.assertEqual(sum(r["label"] for r in a),128)
        self.assertEqual(len({r["idx"] for r in a}),256)
        self.assertNotIn(1,{r["idx"] for r in a})
        self.assertEqual(a,external_sample(rows,{"review 1"}))
if __name__=="__main__":unittest.main()
