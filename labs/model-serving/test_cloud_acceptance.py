import unittest
import httpx
import numpy as np
from cloud_acceptance import EXPECTED_HOST, validate_url, accept
from app import MODEL_SHA

class CloudAcceptanceTests(unittest.TestCase):
    def test_origin(self):
        url = "https://" + EXPECTED_HOST
        self.assertEqual(validate_url(url+"/"), url)
        for bad in ("http://"+EXPECTED_HOST, url+".evil.example", url+"/predict",
                    url+"?x=1", "https://"+EXPECTED_HOST+"@evil.example", url+":443"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate_url(bad)

    def test_mock_acceptance(self):
        token = "x"*40
        done = 0
        def handler(r):
            nonlocal done
            self.assertEqual(r.url.host, EXPECTED_HOST)
            path = r.url.path
            if path == "/health":
                return httpx.Response(200,json={"status":"alive"})
            if r.headers.get("authorization") != "Bearer "+token:
                return httpx.Response(401)
            if path == "/docs":
                return httpx.Response(404)
            if path == "/ready":
                return httpx.Response(200,json={"model_sha256":MODEL_SHA})
            if path == "/metrics":
                return httpx.Response(200,json={"completed":done})
            if path == "/prometheus":
                return httpx.Response(200,text="ml_predict_requests_total 8")
            import json
            if len(json.loads(r.content)["pixels"]) != 784:
                return httpx.Response(422)
            done += 1
            return httpx.Response(200,json={"model_sha256":MODEL_SHA,"class_id":9,"logits":list(range(10))})
        with httpx.Client(base_url="https://"+EXPECTED_HOST,transport=httpx.MockTransport(handler)) as c:
            report=accept(c,token,lambda x:np.arange(10,dtype=np.float32)[None,:])
        self.assertEqual(done,8)
        self.assertTrue(all(report["checks"].values()))
        self.assertNotIn(token,str(report))
        self.assertEqual(report["predictions"],8)

if __name__ == "__main__":
    unittest.main(verbosity=2)
