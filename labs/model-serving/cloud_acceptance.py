"""Bounded HTTPS acceptance for the reviewed Render deployment; never print credentials."""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import httpx
import numpy as np
from app import Engine, MODEL_SHA

EXPECTED_HOST = "sayenooo-ml-inference-7i58.onrender.com"

def validate_url(value):
    p = urlsplit(value)
    if (p.scheme != "https" or p.netloc != EXPECTED_HOST
            or p.path not in ("", "/") or p.query or p.fragment):
        raise ValueError("Use only the reviewed HTTPS Render origin")
    return "https://" + EXPECTED_HOST

def accept(client, token, direct, count=8):
    if not 1 <= count <= 8:
        raise ValueError("bounded smoke only: 1 to 8 predictions")
    if len(token) < 32 or not token.isascii() or any(c.isspace() for c in token):
        raise ValueError("invalid API token")
    auth = {"Authorization": "Bearer " + token}
    checks = {}
    def check(name, condition):
        checks[name] = bool(condition)
        if not condition:
            raise RuntimeError("Acceptance failed: " + name)
    def get(path, authorized=False):
        return client.get(path, headers=auth if authorized else {})
    def post(payload, authorized=False):
        return client.post("/predict", json=payload, headers=auth if authorized else {})
    check("public_health", get("/health").json() == {"status":"alive"})
    for path in ("/ready", "/metrics", "/prometheus"):
        check("unauthorized_" + path[1:], get(path).status_code == 401)
    check("unauthorized_predict", post({"pixels":[0]*784}).status_code == 401)
    check("docs_disabled", get("/docs", True).status_code == 404)
    ready = get("/ready", True)
    check("model_identity", ready.status_code == 200 and ready.json()["model_sha256"] == MODEL_SHA)
    before = get("/metrics", True)
    check("metrics_before", before.status_code == 200)
    baseline = before.json()["completed"]
    rng = np.random.default_rng(42)
    for i in range(count):
        x = rng.integers(0, 256, 784, dtype=np.int32)
        want = direct(x.astype(np.float32).reshape(1,1,28,28)/255)[0]
        response = post({"pixels":x.tolist()}, True)
        check("prediction_" + str(i+1) + "_status", response.status_code == 200)
        got = response.json()
        check("prediction_" + str(i+1) + "_parity",
              got["model_sha256"] == MODEL_SHA and got["class_id"] == int(want.argmax())
              and np.asarray(got["logits"]).shape == (10,)
              and np.allclose(got["logits"], want, rtol=1e-5, atol=1e-5))
    check("invalid_payload", post({"pixels":[0]}, True).status_code == 422)
    after = get("/metrics", True)
    check("completed_count", after.status_code == 200 and after.json()["completed"] >= baseline + count)
    prom = get("/prometheus", True)
    check("protected_prometheus", prom.status_code == 200 and "ml_predict_requests_total" in prom.text)
    return {"scope":"bounded external HTTPS smoke; synthetic inputs; no SLA or quality claim",
            "timestamp_utc":datetime.now(timezone.utc).isoformat(),
            "model_sha256":MODEL_SHA,"predictions":count,"checks":checks}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", required=True)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    url = validate_url(a.url)
    token = os.environ["ML_API_TOKEN"]
    direct = Engine(a.model)
    with httpx.Client(base_url=url, timeout=httpx.Timeout(90, connect=15),
                      follow_redirects=False, trust_env=False, verify=True) as client:
        report = accept(client, token, direct)
    report["origin"] = url
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("x", encoding="utf8") as f:
        json.dump(report, f, indent=2)
    print("PASS: bounded HTTPS acceptance")

if __name__ == "__main__":
    main()
