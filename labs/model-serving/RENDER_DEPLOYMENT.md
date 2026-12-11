# Render free-tier deployment candidate

Scope: one authenticated Fashion-MNIST ONNX inference demonstration, independent of HealthCar. No database or paid compute. The [Blueprint](render.yaml) is a candidate configuration, not evidence of a live deployment. Select the custom Blueprint path `labs/model-serving/render.yaml` when importing this repository. The generated ML_API_TOKEN stays in Render; never put it in Git or the client-side portfolio.

The build retrieves the exact retained ONNX artifact via the existing SHA-256-checked retrieval script. Set GITHUB_TOKEN through Render's secret input to an expiring, repository-scoped fine-grained credential with Actions read access only. Do not use a broad personal token. The credential is available at build and runtime on this platform, so the long-term design should replace it with a durable approved artifact distribution path. The original Actions artifact may expire; a future rebuild can fail closed. No credential is provisioned here.

Fashion-MNIST attribution: Han Xiao, Kashif Rasul and Roland Vollgraf (2017), [upstream dataset and MIT license](https://github.com/zalandoresearch/fashion-mnist). This identifies the upstream terms; it is not a new license grant for this repository's source or weights. Do not redistribute the weights until the project owner approves the distribution terms.

Render's [free web service limits](https://render.com/docs/free) include idle spin-down, ephemeral local storage and usage quotas. [Compute plans](https://render.com/docs/compute-plans) list 0.1 CPU / 512 MB for free web services. Memory and latency under those limits are not yet measured. Render terminates TLS; this candidate has no separate distributed gateway or cloud Prometheus scraper. Do not send continuous keep-alive traffic merely to bypass free-tier idle policy.

## Acceptance after deploy

- Confirm free plan and no paid add-ons in dashboard; use HTTPS only.
- Confirm public /health, unauthorized /ready and /predict return 401, /docs returns 404 after valid authentication.
- Verify authenticated /ready reports the retained model hash; submit synthetic test inputs and compare against the direct reference.
- Check authenticated Prometheus counters; use bounded traffic only.
- Record cold start, memory and restart behavior, and any proxy-level admission limits. No public launch or monitoring claim until these checks succeed.

## Reviewed infrastructure plan

[Render Blueprint plan](https://dashboard.render.com/blueprint/exs-dce5pn56e07s73dhv4c0/sync/exe-dce5pnl6e07s73dhv55g) was created successfully. It proposes one new free Singapore web service, `sayenooo-ml-inference-7i58`, with auto-sync disabled. It does not modify existing services. The plan requires a manually supplied GITHUB_TOKEN. Approval and build have not been performed.

## External HTTPS acceptance client

[cloud_acceptance.py](cloud_acceptance.py) is a bounded client restricted to the planned Render origin; confirm the actual assigned URL in Render before using it. It refuses redirects, uses TLS certificate verification, checks denied routes, verifies the model digest and compares up to eight synthetic predictions to the hash-verified local model. It reads ML_API_TOKEN from the local environment; no token is recorded in the report. It checks a process-local counter delta and the protected Prometheus endpoint, not durable monitoring.

With the exact local model and a privately set ML_API_TOKEN, install requirements and httpx==0.28.1, then run:

```bash
python labs/model-serving/cloud_acceptance.py --url https://sayenooo-ml-inference-7i58.onrender.com --model /path/to/model.onnx --out cloud-report.json
```

[Offline client CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/ml-cloud-client.yml) uses mock HTTP responses only. It does not contact the planned host or use real credentials.

Status: infrastructure plan and acceptance client prepared; approval, secret provisioning, build, offline client CI result and external acceptance pending.
