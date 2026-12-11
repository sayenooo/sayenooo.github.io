import json,tempfile,unittest
from pathlib import Path
import numpy as np
from fastapi.testclient import TestClient
from sklearn.datasets import load_wine
from train import train,atomic
from service import Model,create_app
class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artifact,cls.report=train()
        cls.temp=tempfile.TemporaryDirectory()
        cls.path=Path(cls.temp.name)/"model.json";atomic(cls.path,cls.artifact)
        cls.client=TestClient(create_app(cls.path))
        d=load_wine();cls.features=dict(zip(d.feature_names,map(float,d.data[0])))
    @classmethod
    def tearDownClass(cls):cls.client.close();cls.temp.cleanup()
    def test_gate(self):self.assertTrue(self.report["promotion_gate"]["passed"])
    def test_split(self):self.assertEqual(sum(self.report["sizes"].values()),178)
    def test_reproduce(self):self.assertEqual(train()[0]["model_id"],self.artifact["model_id"])
    def test_corrupt(self):
        x=json.loads(json.dumps(self.artifact));x["payload"]["mean"][0]+=1
        with self.assertRaises(ValueError):Model(x)
    def test_predict(self):
        r=self.client.post("/predict",json={"features":self.features});self.assertEqual(r.status_code,200)
        self.assertAlmostEqual(sum(r.json()["probabilities"].values()),1)
        self.assertEqual(r.json()["model_id"],self.artifact["model_id"])
    def test_invalid(self):
        x=dict(self.features);x.pop(next(iter(x)))
        self.assertEqual(self.client.post("/predict",json={"features":x}).status_code,422)
    def test_range(self):
        x=dict(self.features);x["alcohol"]=100.0
        r=self.client.post("/predict",json={"features":x})
        self.assertEqual(r.status_code,200);self.assertIn("alcohol",r.json()["out_of_training_range"])
    def test_health_metrics(self):
        self.assertEqual(self.client.get("/health").json()["status"],"ok")
        self.assertGreaterEqual(self.client.get("/metrics").json()["predictions"],0)
if __name__=="__main__":unittest.main()
