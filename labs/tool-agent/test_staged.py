import json,unittest
from staged_agent import solve,deterministic,FRESH,FRESH_CASES
from core import expected
class Tests(unittest.TestCase):
    def test_baseline(self):
        for sku,n in FRESH_CASES:
            q=f"Can I purchase {n} units of {sku}? Report total price in cents only if available."
            self.assertEqual(deterministic(q,FRESH),expected(sku,n,FRESH))
        self.assertIsNone(deterministic("unstructured",FRESH))
    def test_staged(self):
        replies=iter([{"action":"lookup"},{"sku":"K71"},{"action":"multiply"},{"price_cents":815,"quantity":2},{"action":"final"},{"status":"available","total_cents":1630}])
        r=solve(lambda *a:json.dumps(next(replies)),"test",FRESH)
        self.assertEqual(r["answer"],expected("K71",2,FRESH));self.assertEqual(r["calls"],6)
    def test_reject_extra(self):
        r=solve(lambda q,t,s,f:json.dumps({"action":"lookup"} if "Choose" in s else {"sku":"K71","quantity":1}),"test",FRESH)
        self.assertIsNone(r["answer"]);self.assertEqual(r["calls"],10);self.assertTrue(all("error" in t for t in r["trace"]))
    def test_reject_unknown(self):
        r=solve(lambda *a:'{"action":"shell"}',"test",FRESH)
        self.assertEqual(r["calls"],5);self.assertIsNone(r["answer"])
if __name__=="__main__":unittest.main()
