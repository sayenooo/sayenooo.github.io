import json,unittest
from core import dispatch,agent,expected,valid_final
class Tests(unittest.TestCase):
    def test_lookup(self):
        self.assertEqual(dispatch("lookup",{"sku":"A17"})["stock"],8)
        self.assertEqual(dispatch("lookup",{"sku":"Z99"}),{"found":False})
    def test_dispatch_reject(self):
        for name,args in [("shell",{}),("lookup",{"sku":"A17","extra":1}),("multiply",{"price_cents":10,"quantity":True}),("multiply",{"price_cents":10,"quantity":101})]:
            with self.assertRaises(ValueError):dispatch(name,args)
    def test_budget(self):
        r=agent(lambda q,t:'{"tool":"shell","args":{}}',"test")
        self.assertEqual(r["termination"],"budget");self.assertEqual(r["calls"],5);self.assertIsNone(r["answer"])
        self.assertEqual(len(r["trace"]),5)
    def test_multistep(self):
        actions=iter([{"tool":"lookup","args":{"sku":"A17"}},{"tool":"multiply","args":{"price_cents":1250,"quantity":2}},{"final":{"status":"available","total_cents":2500}}])
        r=agent(lambda q,t:json.dumps(next(actions)),"test")
        self.assertEqual(r["answer"],expected("A17",2));self.assertEqual(len(r["trace"]),2)
    def test_final_schema(self):
        self.assertFalse(valid_final({"status":"available","total_cents":True}))
        self.assertFalse(valid_final({"status":"unknown","total_cents":0}))
        self.assertTrue(valid_final({"status":"unknown","total_cents":None}))
if __name__=="__main__":unittest.main()
