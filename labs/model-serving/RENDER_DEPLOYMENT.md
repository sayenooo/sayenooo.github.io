# Render free-tier deployment candidate

Scope: one authenticated Fashion-MNIST ONNX inference demonstration, independent of HealthCar. No database or paid compute. The [Blueprint](render.yaml) defines the configuration; live deployment evidence is recorded below. Select the custom Blueprint path `labs/model-serving/render.yaml` when importing this repository. The generated ML_API_TOKEN stays in Render; never put it in Git or the client-side portfolio.

The build retrieves the exact retained ONNX artifact via the existing SHA-256-checked retrieval script. Set GITHUB_TOKEN through Render's secret input to an expiring, repository-scoped fine-grained credential with Actions read access only. Do not use a broad personal token. The credential is available at build and runtime on this platform, so the long-term design should replace it with a durable approved artifact distribution path. The original Actions artifact may expire; a future rebuild can fail closed. No credential is provisioned here.

Fashion-MNIST attribution: Han Xiao, Kashif Rasul and Roland Vollgraf (2017), [upstream dataset and MIT license](https://github.com/zalandoresearch/fashion-mnist). This identifies the upstream terms; it is not a new license grant for this repository's source or weights. Do not redistribute the weights until the project owner approves the distribution terms.

Render's [free web service limits](https://render.com/docs/free) include idle spin-down, ephemeral local storage and usage quotas. [Compute plans](https://render.com/docs/compute-plans) list 0.1 CPU / 512 MB for free web services. Initial memory observations are recorded below; external prediction latency under load is not yet measured. Render terminates TLS; this candidate has no separate distributed gateway or cloud Prometheus scraper. Do not send continuous keep-alive traffic merely to bypass free-tier idle policy.

## Acceptance after deploy

- Confirm free plan and no paid add-ons in dashboard; use HTTPS only.
- Confirm public /health, unauthorized /ready and /predict return 401, /docs returns 404 after valid authentication.
- Verify authenticated /ready reports the retained model hash; submit synthetic test inputs and compare against the direct reference.
- Check authenticated Prometheus counters; use bounded traffic only.
- Record cold start, memory and restart behavior, and any proxy-level admission limits. No public launch or monitoring claim until these checks succeed.

## Reviewed infrastructure plan

[Render Blueprint plan](https://dashboard.render.com/blueprint/exs-dce5pn56e07s73dhv4c0/sync/exe-dce5pnl6e07s73dhv55g) was created successfully. It proposes one new free Singapore web service, `sayenooo-ml-inference-7i58`, with auto-sync disabled. It does not modify existing services. The plan requires a manually supplied GITHUB_TOKEN. The user approved infrastructure creation and subsequently supplied the missing secret in Render.

## External HTTPS acceptance client

[cloud_acceptance.py](cloud_acceptance.py) is a bounded client restricted to the planned Render origin; confirm the actual assigned URL in Render before using it. It refuses redirects, uses TLS certificate verification, checks denied routes, verifies the model digest and compares up to eight synthetic predictions to the hash-verified local model. It reads ML_API_TOKEN from the local environment; no token is recorded in the report. It checks a process-local counter delta and the protected Prometheus endpoint, not durable monitoring.

With the exact local model and a privately set ML_API_TOKEN, install requirements and httpx==0.28.1, then run:

```bash
python labs/model-serving/cloud_acceptance.py --url https://sayenooo-ml-inference-7i58.onrender.com --model /path/to/model.onnx --out cloud-report.json
```

[Offline client CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/ml-cloud-client.yml) uses mock HTTP responses only. It does not contact the planned host or use real credentials.

## Verified Render deployment — December 12, 2026 (KST)

**LIVE** — [service](https://dashboard.render.com/web/srv-dce5spq9lscs73ekvkig) · [public health endpoint](https://sayenooo-ml-inference-7i58.onrender.com/health). Deploy `dep-dce5uni9lscs73el6g1g`, source commit `86686204d6f467e2a5889a8c8a10afea2fd021c5`, started 20:38:54 UTC and finished 20:39:50 UTC on December 11 (56.1 seconds). Render build and application startup logs confirm success. The first build failed because GITHUB_TOKEN was absent; the user added it in Render before the second deployment. The build command verifies the original artifact and model hashes; no model retraining.

Render metrics at 20:40 and 20:41 UTC reported 68,415,490 and 68,431,870 bytes of memory; CPU usage at 20:41 UTC was 0.0018861666 CPU. These are two startup/idle-window observations, not peak memory or load benchmarks. Free plan, Singapore, one configured instance, auto-deploy disabled.

[Offline acceptance client CI 48869371425](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48869371425) passed using mocked HTTP. Public unauthenticated HTTPS smoke, authenticated external inference parity and durable cloud monitoring are separate gates.

## Verified external public HTTPS smoke

**PASS** — [CI run 48871544770](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48871544770), job 150289080963. TLS-verified public health returned 200 with the expected response; unauthenticated readiness, metrics, Prometheus and prediction routes returned 401; documentation returned 404. All six checks passed. [Evidence artifact](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48871544770/artifacts/16567422164), archive SHA-256 `c359777f1b60ac1bbb57884e43acbf946e2cdbcf315e398ff6bdd1f6101e4f04`. No credentials used in this run.

Status: actual cloud deployment and unauthenticated public HTTPS smoke passed; authenticated external prediction parity and continuous cloud monitoring remain pending.

## Manual authenticated CI

The [authenticated cloud workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/ml-cloud-authenticated.yml) runs only on manual dispatch on main. It retrieves the hash-verified reference model with the built-in GitHub Actions token, then invokes the bounded HTTPS client with the repository Actions secret `ML_API_TOKEN`. Copy this value directly from Render into GitHub Actions secrets using the two dashboards; never paste it into a chat, commit or public portfolio. The workflow publishes only a redacted-by-design acceptance report (no credentials or payloads). Remove the repository secret after the one-off test if no more runs are needed. The workflow has been committed but has not been dispatched or verified against the cloud model.
