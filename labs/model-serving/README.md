# ML system design — bounded FastAPI inference serving

developed using AI tools local engineering study using the frozen ONNX FP32 model from run 48844272591, artifact 16555875161. Verify archive SHA-256, exact file size and model SHA-256; no retraining. Artifact must still be available (or supply the exact model file locally). One Uvicorn worker on loopback, ONNX CPU provider, two intra-op threads, single inference worker off the event loop. Compare batch size 1, no wait, versus dynamic batches up to 16 with a 2 ms collection window. Queue max 128 pending jobs, 2 s wait deadline, reject overload with HTTP 503 and deadlines with 504. Timed-out work already running is not preemptible. Queue length excludes active batch. Strict 784 integer pixels in [0,255], 8 KiB streaming body bound, no extra fields; errors do not echo payload. Health, readiness and process-local JSON counters. No request content logging. No authentication, TLS, distributed metrics, hard network read timeout, autoscaling or production deployment: loopback use only.

## Benchmark

64 fixed synthetic input arrays (not images for quality assessment), predictions verified against direct ONNX outputs. Actual HTTP via httpx and Uvicorn subprocess, 64 warmup requests then 384 requests at each concurrency 1, 16, 64 per mode. Same payloads, same model. Closed-loop concurrency limiter: latency includes JSON encoding, local transport, queue, compute and decoding, excludes client wait before semaphore; percentiles successful requests only, errors counted separately. Report throughput, p50/p95/p99, status counts, prediction parity and server batch statistics. Fixed order on a single shared CI runner, no confidence intervals or production SLA. Unit tests cover HTTP validation, batching, queue saturation and timeout using controlled fake inference. First real execution completed.

```bash
pip install -r labs/model-serving/requirements.txt httpx==0.28.1 requests==2.32.5
python labs/model-serving/test_service.py
python labs/model-serving/app.py --model /path/to/model.fp32.onnx
# separately, benchmark launches and stops its own servers
python labs/model-serving/benchmark.py --model /path/to/model.fp32.onnx --out artifacts/report.json
```

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/model-serving.yml).

## v1 verified benchmark

[CI 48851908468](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48851908468) · [receipt](reports/serving-20261212.json). All 2,304 measured HTTP requests returned 200 and matched direct model outputs. Single/dynamic throughput at concurrency 1: 376.87/204.85 rps; 16: 324.20/325.83; 64: 308.85/293.62. P95 at 64: 488.69/518.13 ms. Dynamic batching showed no convincing speedup; observed max batch four. These measurements precede observability middleware and are not container measurements.

## v2 container and observability

Use Dockerfile with non-root UID 10001, read-only model mount and healthcheck. Local container acceptance runs read-only root, no capabilities, no-new-privileges, memory/PID bounds and loopback-published port. Default batch 1 based on v1 tradeoff; not a statistically established optimum. Preserve JSON /metrics; add Prometheus text /prometheus with prediction HTTP status counters, duration histograms and process-local queue/batch metrics. No raw inputs or high-cardinality labels. Metrics reset on restart; histogram durations include handler time but exclude network transfer. Unit test injects an inference failure and verifies next request succeeds. Container test checks exact model parity after explicit kill/start, rejects corrupted model, checks metrics and non-root/read-only operation. Container image tag and transitive dependencies are not digest locked; no HA, automated recovery, public hosting, Prometheus server deployment, alert delivery or production security certification. First container execution completed.

[Container CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/serving-container.yml).

## v2 verified acceptance and repeat benchmark

[Container CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48852607887) · [receipt](reports/container-20261212.json): eight checks passed; UID 10001, exact prediction after explicit restart, metrics reset and corrupted model rejected. Restart-to-healthy polling 5.320 s; includes healthcheck cadence, not actual model initialization time. Four unit tests passed (three service and one observability).

[Repeat HTTP CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48852608000) · [receipt](reports/serving-observed-20261212.json): all 2,304 measured requests successful and matched direct outputs. Single/dynamic rps at concurrency 1: 366.53/208.54; 16: 362.60/419.68; 64: 336.68/386.74. Unlike v1, dynamic batching improved throughput at 16 and 64 in this run. Different code and runner conditions, no controlled repeated-run speedup claim. No container latency comparison.

## v3 observability stack

[Prometheus/Grafana stack and alert protocol](observability/README.md), with separate CI acceptance. Execution completed: [verified local stack](reports/observability-20261212.json), six provisioned Grafana panels, real target-down firing and clearing; no external alert delivery.

## v4 Kubernetes staged rollout

[Isolated kind cluster acceptance](kubernetes/README.md): candidate scheduler configuration, rolling promotion, corrupt-model release rejection and scripted rollback. Same model weights, no weighted traffic split. [Verified CI receipt](reports/kubernetes-20261212.json): 160 phase-sampled predictions matched; corrupt rollout blocked; scripted undo restored prior release.

## v5 model release policy

[FP32/INT8 quality gates and staged routing](release/README.md). Known-test regression, synchronous shadow evaluation, deterministic 20% candidate buckets and injected runtime failure rollback in an isolated single-process ASGI test. No live deployment. [Verified release receipt](reports/model-release-20261212.json): four gates, shadow, 207/1024 candidate requests, injected rollback passed. [Batch-size replay](reports/release-batch-20261212.json): all 20 checks passed at five sizes including batch 1; historical batch-128 accuracy differs across runs.

## v6 CPU autoscaling

[HPA acceptance](autoscaling/README.md) with real Metrics Server CPU utilization and finite synthetic HTTP load in isolated kind. [Verified HPA CI](reports/hpa-20261212.json): one to three to one ready replicas, 93,141 successful synthetic HTTP requests and zero client errors. Earlier failed attempts retained in the [protocol](autoscaling/README.md).

## End-to-end engineering case study

[Architecture, verified evidence, release tradeoffs and remaining risks](CASE_STUDY.md).

## Network deployment candidate

[Authenticated network boundary and deployment gates](NETWORK_DEPLOYMENT.md). Additive candidate; not deployed, not production security certification. Existing loopback workflows remain unchanged.
