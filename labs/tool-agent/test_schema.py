import unittest,json
from schema_agent import translate
class Tests(unittest.TestCase):
    def test_valid(self):
        a=dict(action="lookup",sku="A17",price_cents=0,quantity=0,status="",total_cents=-1)
        self.assertEqual(translate(json.dumps(a)),({"tool":"lookup","args":{"sku":"A17"}},None))
    def test_reject(self):
        self.assertEqual(translate("not JSON")[1],"json")
        self.assertEqual(translate("{}")[1],"keys")
        a=dict(action="multiply",sku="",price_cents=10,quantity=True,status="",total_cents=-1)
        self.assertEqual(translate(json.dumps(a))[1],"types")
        a["quantity"]=101
        self.assertEqual(translate(json.dumps(a))[1],"invalid_fields")
    def test_final(self):
        a=dict(action="final",sku="",price_cents=0,quantity=0,status="unknown",total_cents=-1)
        self.assertEqual(translate(json.dumps(a))[0],{"final":{"status":"unknown","total_cents":None}})
if __name__=="__main__":unittest.main()
