# ML system design — bounded FastAPI inference serving

AI-assisted local engineering study using the frozen ONNX FP32 model from run 48844272591, artifact 16555875161. Verify archive SHA-256, exact file size and model SHA-256; no retraining. Artifact must still be available (or supply the exact model file locally). One Uvicorn worker on loopback, ONNX CPU provider, two intra-op threads, single inference worker off the event loop. Compare batch size 1, no wait, versus dynamic batches up to 16 with a 2 ms collection window. Queue max 128 pending jobs, 2 s wait deadline, reject overload with HTTP 503 and deadlines with 504. Timed-out work already running is not preemptible. Queue length excludes active batch. Strict 784 integer pixels in [0,255], 8 KiB streaming body bound, no extra fields; errors do not echo payload. Health, readiness and process-local JSON counters. No request content logging. No authentication, TLS, distributed metrics, hard network read timeout, autoscaling or production deployment: loopback use only.

## Benchmark

64 fixed synthetic input arrays (not images for quality assessment), predictions verified against direct ONNX outputs. Actual HTTP via httpx and Uvicorn subprocess, 64 warmup requests then 384 requests at each concurrency 1, 16, 64 per mode. Same payloads, same model. Closed-loop concurrency limiter: latency includes JSON encoding, local transport, queue, compute and decoding, excludes client wait before semaphore; percentiles successful requests only, errors counted separately. Report throughput, p50/p95/p99, status counts, prediction parity and server batch statistics. Fixed order on a single shared CI runner, no confidence intervals or production SLA. Unit tests cover HTTP validation, batching, queue saturation and timeout using controlled fake inference. First real execution pending.

```bash
pip install numpy==2.2.6 onnxruntime==1.21.0 fastapi==0.115.12 uvicorn==0.34.2 httpx==0.28.1 requests==2.32.5 pydantic==2.11.4
python labs/model-serving/test_service.py
python labs/model-serving/app.py --model /path/to/model.fp32.onnx
# separately, benchmark launches and stops its own servers
python labs/model-serving/benchmark.py --model /path/to/model.fp32.onnx --out artifacts/report.json
```

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/model-serving.yml).
