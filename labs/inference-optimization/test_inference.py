import unittest,tempfile
from pathlib import Path
import torch,numpy as np
from experiment import model,session,scores,latency
from onnxruntime.quantization import quantize_dynamic,QuantType
class Tests(unittest.TestCase):
    def test_export_and_quantization(self):
        torch.set_num_threads(2);torch.manual_seed(42);m=model().eval()
        with tempfile.TemporaryDirectory() as d:
            p,q=Path(d)/"fp.onnx",Path(d)/"int8.onnx"
            torch.onnx.export(m,torch.zeros(1,1,28,28),str(p),input_names=["pixels"],output_names=["logits"],dynamic_axes={"pixels":{0:"batch"},"logits":{0:"batch"}},opset_version=17)
            quantize_dynamic(str(p),str(q),weight_type=QuantType.QInt8,op_types_to_quantize=["MatMul","Gemm"])
            x=np.random.default_rng(42).random((7,1,28,28),dtype=np.float32)
            with torch.no_grad():expected=m(torch.from_numpy(x)).numpy()
            np.testing.assert_allclose(session(p).run(None,{"pixels":x})[0],expected,atol=1e-4,rtol=1e-4)
            z=session(q).run(None,{"pixels":x})[0]
            self.assertEqual(z.shape,(7,10));self.assertTrue(np.isfinite(z).all())
    def test_metrics(self):
        self.assertEqual(scores(np.eye(3),np.arange(3))["accuracy"],1)
    def test_timing(self):
        r=latency(lambda a:a.sum(),np.ones((64,1,28,28),np.float32),1,repeats=5,warmup=2)
        self.assertGreater(r["samples_per_second"],0);self.assertGreaterEqual(r["p95_ms"],r["p50_ms"])
if __name__=="__main__":unittest.main()
