# End-to-End MLOps — v0.1

An AI-assisted engineering lab for reproducible training, artifact promotion and local inference. Uses the bundled [UCI Wine dataset](https://archive.ics.uci.edu/dataset/109/wine), 178 samples and 13 chemical features, three cultivar classes. This small academic dataset is selected to make CI cheap and deterministic; not a production prediction problem or a medical system.

## Pipeline

Stratified train/validation/test split (fixed seeds), train-only standardization, majority baseline and multinomial logistic regression. Validation-only gate: macro-F1 >=0.80 and >= baseline +0.05. Report held-out test metrics separately; test is not used by the gate. Export a SHA-256-addressed JSON coefficient artifact only after validation passes. No pickle loading. Hash checks detect accidental corruption, not authenticity against a malicious artifact publisher. Repeated development on the test set would invalidate its independent status.

FastAPI serves schema, health, prediction and process-local counters. Out-of-training-range values are flagged, not rejected by that flag. Range flags are a simple input-quality indicator, not statistical drift or model degradation evidence. No raw feature values are logged by the application. Pydantic validation errors are not included in the internal invalid-prediction counter. Service is local, unauthenticated and not deployment-ready. Dependencies are directly pinned but transitive dependencies are not locked.

## Run

```bash
cd labs/mlops
python -m pip install -r requirements.txt
python -m unittest discover -p "test_*.py"
python train.py --out artifacts
python -m uvicorn service:create_app --factory --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for API exploration. GitHub Actions runs tests, training and publishes the model and report only if the gate passes. No measured metrics claimed until successful execution. Container build, external deployment, release registry and statistical monitoring remain open.

## Verified training result

[Training receipt](reports/wine-training-20261211.json) · [Successful CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48816789288).

106 train, 36 validation, 36 test samples. Eight unit tests passed. Validation macro-F1 1.0 versus majority .186667, satisfying the gate. Held-out test accuracy 35/36 (.972222) and macro-F1 .975172 versus majority .196078. This small academic split is not external validation; do not infer production performance.

## Containerized inference (v0.2)

The two-stage Docker build trains the model behind the validation gate and copies only its JSON artifact and the inference code into the runtime image. Runtime dependencies exclude scikit-learn and httpx. The container runs as UID 10001, with a health check; the documented local run binds only to loopback. Base image tags and transitive dependencies are not digest-locked.

```bash
docker build -t mlops-lab:local labs/mlops
docker run --rm --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m --cap-drop=ALL --security-opt=no-new-privileges -p 127.0.0.1:8766:8000 mlops-lab:local
```

Open http://127.0.0.1:8766/docs. The dedicated container CI builds the image, launches the service, checks non-root execution and performs real HTTP acceptance including 20 parallel predictions and metric accounting. No container acceptance or external deployment claimed before successful execution.

## Registry and batch monitoring (v0.3)

Single-operator local registry stores immutable-by-convention content-addressed JSON versions and their validation reports. It rechecks artifact integrity, ID binding and numeric gate policy before activation. An atomic active/previous pointer supports rollback; the serving process must restart using the resolved path. This is not a distributed registry, signed provenance or concurrency-safe multi-writer system. Trust the local report publisher.

```bash
cd labs/mlops
python registry.py register artifacts/model.json artifacts/report.json
python registry.py activate MODEL_ID
MODEL_PATH="$(python registry.py resolve)" python -m uvicorn service:create_app --factory --host 127.0.0.1 --port 8000
python registry.py rollback
python drift.py --output drift-report.json
```

Replace MODEL_ID with the ID printed by register. Stop/restart the server to apply activation or rollback. The Linux/macOS shell example is not PowerShell syntax.

Batch diagnostics compare each feature with the training reference using asymptotic two-sample KS, Bonferroni correction and a minimum effect size .2, requiring >=30 samples in each batch. The demo compares the historical validation set and a synthetic shift of the alcohol feature. Ties, small samples and dependence limit inference; this is an exploratory diagnostic, not evidence of live drift or model degradation. SciPy is an existing scikit-learn dependency.

Initial Docker build passed but runtime failed in [run 48817322746](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48817322746): root-owned model.json created with restricted permissions was unreadable by UID 10001. The COPY ownership is corrected without dropping non-root/read-only runtime constraints. New acceptance is pending. Five lifecycle tests added.

## Real model activation and rollback acceptance (v0.4)

The lifecycle smoke test fits two distinct logistic regression models (C=1 and C=.3) on the same training split, validates both against the original promotion gate and checks that their coefficients differ. It does not evaluate the test set again for this lifecycle experiment. It starts a real loopback Uvicorn server three times (version A, B, A after rollback), verifies health and prediction model IDs, checks that probability outputs change on activation, and requires exact restoration of the initial prediction on rollback. No new test accuracy claim or model selection on held-out test data. This is local restart-based deployment acceptance, not zero-downtime or external cloud deployment.

```bash
python labs/mlops/lifecycle_smoke.py --output lifecycle-receipt.json
```
The lifecycle receipt is retained in CI only after the test succeeds. Public hosting remains outside the current local release scope.

## Accepted local engineering release v0.4

[Lifecycle and training CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48818171433) · [Container CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48818171440) · [Retained receipts](reports/lifecycle-container-20261211.json).

13 unit tests, both fitted versions' validation gates, restart-based A→B→A rollback, and 20 concurrent HTTP requests passed. Drift diagnostic: 0/13 features flagged on unmodified validation and only alcohol flagged after the synthetic shift (KS=1). This is not live drift validation. The container produced a different model ID than the host training run; numerical equivalence across the two environments was not established. The container's own integrity and HTTP checks passed. Local prototype accepted, not public cloud or production deployment.
