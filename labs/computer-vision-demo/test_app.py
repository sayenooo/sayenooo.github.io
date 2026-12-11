import hashlib,json,sys,tempfile,unittest
from pathlib import Path
import torch
from torch import nn
from app import Predictor,CNN,CLASSES
class Inference(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        report={"classes":CLASSES,"results":{}}
        for name,model in (("linear",nn.Sequential(nn.Flatten(),nn.Linear(784,10))),("cnn",CNN())):
            p=self.root/(name+".pt");torch.save(model.state_dict(),p);report["results"][name]={"weights_sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
        (self.root/"report.json").write_text(json.dumps(report))
        self.model=Predictor(self.root)
    def tearDown(self):self.tmp.cleanup()
    def test_predictions(self):
        for name in ("cnn","linear"):
            rows=self.model.predict([0]*784,name)["scores"];self.assertEqual(len(rows),10);self.assertAlmostEqual(sum(r["score"] for r in rows),1,places=6);self.assertEqual({r["label"] for r in rows},set(CLASSES))
    def test_validation(self):
        for x,m in [([0]*783,"cnn"),([256]*784,"cnn"),([True]*784,"cnn"),([0]*784,"bad")]:
            with self.assertRaises(ValueError):self.model.predict(x,m)
    def test_corruption(self):
        (self.root/"cnn.pt").write_bytes(b"corrupted")
        with self.assertRaises(ValueError):Predictor(self.root)
if __name__=="__main__":unittest.main()
