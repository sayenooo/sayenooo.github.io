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

Status: configuration prepared; hosting, secret provisioning, build and external acceptance not performed.
