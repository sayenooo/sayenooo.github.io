import unittest
from experiment import sample,norm
class Tests(unittest.TestCase):
    def test_balanced_unique_exclusion(self):
        rows=[dict(sentence=f"label {y} example {i}",label=y,idx=y*20+i) for y in (0,1) for i in range(20)]
        blocked={norm(rows[0]["sentence"])}
        a=sample(rows,8,42,blocked)
        b=sample(rows,8,43,blocked|{norm(r["sentence"]) for r in a})
        self.assertEqual(sum(r["label"] for r in a),4)
        self.assertEqual(len({norm(r["sentence"]) for r in a+b}),16)
        self.assertFalse(blocked&{norm(r["sentence"]) for r in a+b})
if __name__=="__main__": unittest.main()
