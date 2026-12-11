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
