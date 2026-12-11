# Network deployment candidate

This is an additive, AI-assisted network-boundary candidate for the existing checksum-verified ONNX API. The existing loopback, Docker, Kubernetes and monitoring experiments remain unchanged.

| Control | Implementation |
| --- | --- |
| Authorization | Bearer token from environment; constant-time comparison; minimum length 32; duplicate Authorization rejected |
| Surface | Public GET /health only; /ready, /predict, /metrics and /prometheus require authorization; other routes denied |
| Admission | Eight concurrent authorized requests in one process, bounded inference queue, 2 s inference deadline |
| Body | 8 KiB limit, absolute 3 s body-read deadline |
| Server | One worker, Uvicorn concurrency limit, keep-alive timeout, access logs disabled |

Run behind a trusted TLS-terminating proxy with an independently configured high-entropy secret, rate and connection limits. Do not expose plain HTTP to the internet. The gate is not a distributed limiter, identity service, security audit or DDoS protection. Public health traffic is subject to server/proxy limits, not the application admission counter. App-level prediction counters do not include gate rejection responses; add proxy/network metrics for those. Prometheus must use an authorized scrape configuration. No secrets or model files are committed.

Set ML_MODEL_PATH to the exact verified model file (see parent README), ML_API_TOKEN to a privately generated high-entropy token, and PORT if needed; launch `python labs/model-serving/network_gate.py`. Preserve the existing local-only instructions for all previous acceptance experiments.

[CI acceptance](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/ml-network-gate.yml) uses controlled fake inference for access, validation, timeout and overload tests, plus the existing service tests. It does not certify production security or cloud readiness.

## Remaining deployment gates

- Durable authorized model artifact supply and license review.
- Confirm hosting workspace and free-plan resource limits, TLS proxy, secret handling, health checks and scrape configuration.
- Verify the actual deployed service: unauthorized access rejection, model hash, real inference parity, restart behavior and monitoring under bounded test traffic.
- No public URL or external availability claim until an actual deployment passes.

## Verified network unit acceptance

**PASS** — [CI 48868033858](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48868033858), job 150276592964, commit `3463fc4c530ab0349419accc416f6f9539887123`. Dependency checks and network-boundary plus existing service regression tests succeeded using controlled inference.

## Real model HTTP gate

[Real-model network acceptance workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/ml-network-real.yml) retrieves the retained hash-verified ONNX artifact, starts Uvicorn on loopback, compares 32 synthetic HTTP predictions to direct model outputs, and checks authentication, model identity, validation and protected metrics. This is a new CI gate, not a cloud deployment. Result verified below.

## Verified real-model network acceptance

**PASS** — [CI 48868269893](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48868269893), job 150277429465, commit `c39a8a0e686ae698231d71bce29896f6ae5edb3b`. The retained ONNX artifact was retrieved and checksum-verified. All 32 synthetic HTTP predictions matched direct ONNX class IDs and logits within the test tolerance; authentication, protected metrics, validation and model identity checks passed.

[Original evidence artifact](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48868269893/artifacts/16566830695), outer archive SHA-256 `d625c79e5d4222a7e5811e2c006feebf057e43a2695e5e26e3368f5e7444d4e8`. This is loopback CI, not external HTTPS or a quality benchmark.

Status: unit and real-model network acceptance passed; durable model supply, hosting and cloud monitoring remain pending.
