# Model inference optimization — PyTorch vs ONNX FP32 vs INT8

developed using AI tools ML systems lab. Train one 784→128→64→10 MLP on checksum-verified Fashion-MNIST, fixed 50k train / 10k validation / 10k official test, seed 42, five epochs. Freeze final weights; export dynamic batch ONNX opset 17; dynamically quantize eligible MatMul/Gemm weights to signed INT8 using ONNX Runtime. This is mixed execution with INT8 matrix kernels, not an entirely integer graph. Require valid graphs, actual quantization operators and FP32 export logit parity (atol/rtol 1e-4). Three tests include dynamic batch export, quantization, scoring and timing.

Compare all three implementations on the same official test images: accuracy, macro F1, prediction agreement, max absolute logit error, artifact bytes and SHA-256. CPU-only timing uses two intra-op threads, preprepared float32 input, 50 warmups and 300 sequential measured invocations at batch 1 and 32. Includes framework dispatch and output allocation; excludes image preprocessing, disk, model/session creation and networking. Report p50/p95/mean and samples/s derived from mean latency. Single shared CI runner, fixed method order, no repeat-run confidence interval; no claim of production throughput. PyTorch state dict and ONNX serialized graph sizes are not identical artifact formats; compare ONNX FP32/INT8 directly. No speedup or acceptable accuracy loss assumed in advance.

```bash
pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
pip install numpy==2.2.6 scikit-learn==1.6.1 onnx==1.17.0 onnxruntime==1.21.0
python labs/inference-optimization/test_inference.py
python labs/inference-optimization/experiment.py --data /tmp/fashion --out /tmp/inference-opt
```

[CI workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/inference-optimization.yml). First execution completed.

## Verified benchmark

[CI 48844272591](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48844272591) · [Receipt](reports/inference-20261212.json). Three tests passed. PyTorch/ONNX FP32/INT8 accuracy 85.35%/85.35%/85.21%, artifact bytes 439796/438299/113460. FP32 export prediction agreement 100%, INT8 99.7%; ONNX INT8 74.11% smaller than ONNX FP32. Batch-1 median latency 35.09/6.17/9.16 microseconds; INT8 did not beat FP32 latency. Single CPU-runner microbenchmark, no production SLA or hardware-general speedup claim.
