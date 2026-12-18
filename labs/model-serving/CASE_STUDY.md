# End-to-end ML systems — engineering case study

**Scope:** research using AI tools and engineering portfolio using a frozen Fashion-MNIST MLP, local/CI experiments, and a verified free-tier Render demonstration. Not a production SLA or independently authored commercial experience.

## Architecture and evidence boundaries

```mermaid
flowchart TD
    A[Train MLP on Fashion-MNIST] --> B[Freeze weights and export ONNX]
    B --> C[FP32 and dynamic INT8]
    C --> D[Offline regression quality gates]
    D --> E[Separate ASGI shadow and candidate routing test]
    C --> F[FastAPI bounded FP32 inference]
    F --> G[Docker container]
    G --> H[Local Prometheus and Grafana]
    G --> I[Disposable kind Kubernetes]
    I --> J[Staged configuration update and rollback]
    I --> K[CPU HPA acceptance verified]
```

The release-policy router and Kubernetes deployment are separate tested systems, not one integrated distributed canary. Kubernetes currently serves FP32 only. Original model artifacts are hash-checked and must still be available.

## Verified evidence

| Stage | Result | Original run / retained evidence |
| --- | --- | --- |
| ONNX export and quantization | 74.11% smaller INT8 artifact; historical accuracy 85.35% FP32 / 85.21% INT8 | [CI 48844272591](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48844272591) · [receipt](../inference-optimization/reports/inference-20261212.json) |
| Local HTTP serving | 2,304 successful measured requests per run, no mismatches; batching results differ between two runs | [v1](reports/serving-20261212.json) · [v2](reports/serving-observed-20261212.json) |
| Container acceptance | non-root UID 10001; read-only; checksum rejection; prediction parity after explicit restart | [receipt](reports/container-20261212.json) |
| Monitoring | 6 Grafana panels provisioned; 3 Prometheus alert rule tests; real target-down and clear after restart | [receipt](reports/observability-20261212.json) |
| Kubernetes | 160 phase-sampled correct predictions; corrupt rollout blocked; scripted undo | [receipt](reports/kubernetes-20261212.json) |
| Release policy | 4 quality gates; 256 shadow; 207/1024 candidate; fallback and 64 post-rollback responses | [receipt](reports/model-release-20261212.json) |
| Batch sensitivity | 20/20 gates across five sizes; INT8 batch 1 accuracy 85.24%, agreement 99.78% | [receipt](reports/release-batch-20261212.json) |
| HPA | 1 → 3 → 1 ready replicas; 93,141 successful synthetic requests, zero client errors | [verified receipt](reports/hpa-20261212.json) · [earlier partial run](reports/hpa-partial-20261212.json) |

## Engineering decisions

- Prefer FP32 batch 1 by default for this small CPU model; dynamic batching did not consistently improve measured HTTP throughput. A larger model or different hardware may change the tradeoff.
- Gate INT8 by accuracy, macro F1, agreement and size, not file size alone. All five batch configurations pass the demonstration thresholds on the known test set. Exact prediction invariance and cross-run reproduction are not established.
- Bound the request queue, validate inputs, apply deadlines and fail closed on checksum mismatch. A timed-out running kernel is not preempted.
- Observe handler latency, request status and queue statistics; separate target-down alerts from response error ratios. No long-term SLO or external alert delivery claim.
- Keep candidate routing and rollback scoped to explicit local tests. No concurrent distributed rollout, live quality monitoring or real traffic evidence.

## Reproduction

Start with [inference benchmark](../inference-optimization/README.md), then [serving setup](README.md), [monitoring](observability/README.md), [Kubernetes](kubernetes/README.md), [release gates](release/README.md), and [autoscaling](autoscaling/README.md). Original CI runs and reports provide historical evidence; reruns can differ. All mutations are confined to disposable CI environments.

## Remaining work

Exact cross-run INT8 discrepancy diagnosis; deployment-level model routing with safe shared rollback state; continuous load during rollout; genuine independent quality data; authenticated network boundary, secure artifact registry and durable metrics. No HA, production SLA or multi-node scalability claim.

## Verified cloud demonstration

The authenticated ONNX FastAPI service was deployed on Render (free plan, Singapore). [Live health endpoint](https://sayenooo-ml-inference-7i58.onrender.com/health) · [deployment and platform metrics evidence](RENDER_DEPLOYMENT.md) · [external HTTPS smoke](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48871544770). Public health and five access-boundary checks passed. Earlier local real-model HTTP acceptance verified 32/32 synthetic prediction parity; authenticated cloud prediction parity and durable monitoring are still pending. Free-tier availability is intermittent.
