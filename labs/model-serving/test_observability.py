import unittest,numpy as np
from fastapi.testclient import TestClient
from prometheus_client.parser import text_string_to_metric_families
from app import create_app
def samples(body):
    return {(s.name,tuple(sorted(s.labels.items()))):s.value for m in text_string_to_metric_families(body) for s in m.samples}
class Tests(unittest.TestCase):
    def test_failure_recovery_metrics(self):
        calls=0
        def infer(x):
            nonlocal calls
            calls+=1
            if calls==1:raise RuntimeError("synthetic failure")
            return np.tile(np.arange(10,dtype=np.float32),(len(x),1))
        with TestClient(create_app(infer=infer,max_batch=1,wait_ms=0)) as c:
            p={"pixels":[0]*784}
            self.assertEqual(c.post("/predict",json=p).status_code,503)
            self.assertEqual(c.post("/predict",json=p).status_code,200)
            self.assertEqual(c.post("/predict",json={"pixels":[]}).status_code,422)
            self.assertEqual(c.get("/ready").status_code,200)
            a=samples(c.get("/prometheus").text);b=samples(c.get("/prometheus").text)
            for key in ("completed","failed","admitted"):
                self.assertEqual(a[("ml_"+key+"_total",())],b[("ml_"+key+"_total",())])
            self.assertEqual(a[("ml_completed_total",())],1)
            self.assertEqual(a[("ml_failed_total",())],1)
            self.assertEqual(a[("ml_admitted_total",())],2)
            for status in ("200","503","422"):
                tags=(("status",status),)
                self.assertEqual(a[("ml_predict_requests_total",tags)],1)
                self.assertEqual(a[("ml_predict_duration_seconds_count",tags)],1)
if __name__=="__main__":unittest.main()
