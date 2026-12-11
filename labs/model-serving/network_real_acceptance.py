"""Real model network smoke with loopback Uvicorn; not a cloud benchmark."""
import argparse
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time
import httpx
import numpy as np
from app import Engine,MODEL_SHA

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    token=secrets.token_urlsafe(32)
    auth={"Authorization":"Bearer "+token}
    model=a.model.resolve()
    direct=Engine(model)
    with socket.socket() as s:
        s.bind(("127.0.0.1",0))
        port=s.getsockname()[1]
    env={**os.environ,"ML_MODEL_PATH":str(model),"ML_API_TOKEN":token,"PORT":str(port)}
    # Run the same gate on loopback instead of the deployment host.
    command=[sys.executable,"-c","import os,uvicorn;from network_gate import network_app;uvicorn.run(network_app(os.environ['ML_MODEL_PATH'],os.environ['ML_API_TOKEN']),host='127.0.0.1',port=int(os.environ['PORT']),workers=1,access_log=False,limit_concurrency=32,timeout_keep_alive=5)"]
    child=subprocess.Popen(command,cwd=Path(__file__).resolve().parent,env=env)
    checks={}
    try:
        with httpx.Client(base_url=f"http://127.0.0.1:{port}",timeout=5,trust_env=False) as c:
            for _ in range(100):
                if child.poll() is not None:
                    raise RuntimeError("server exited")
                try:
                    if c.get("/health").status_code==200:
                        break
                except httpx.RequestError:
                    pass
                time.sleep(.1)
            else:
                raise RuntimeError("server readiness timeout")
            checks["public_health"]=c.get("/health").json()=={"status":"alive"}
            checks["unauthorized_routes"]=all(c.get(path).status_code==401 for path in ("/ready","/metrics","/prometheus")) and c.post("/predict",json={"pixels":[0]*784}).status_code==401
            checks["wrong_token"]=c.get("/ready",headers={"Authorization":"Bearer wrong"}).status_code==401
            checks["docs_disabled"]=c.get("/docs",headers=auth).status_code==404
            response=c.get("/ready",headers=auth)
            checks["model_identity"]=response.status_code==200 and response.json()["model_sha256"]==MODEL_SHA
            rng=np.random.default_rng(42)
            for _ in range(32):
                x=rng.integers(0,256,784,dtype=np.int32)
                expected=direct(x.astype(np.float32).reshape(1,1,28,28)/255)[0]
                r=c.post("/predict",headers=auth,json={"pixels":x.tolist()})
                r.raise_for_status()
                got=r.json()
                if got["class_id"]!=int(expected.argmax()) or got["model_sha256"]!=MODEL_SHA or not np.allclose(got["logits"],expected,rtol=1e-5,atol=1e-5):
                    raise AssertionError("prediction mismatch")
            checks["32_prediction_parity"]=True
            checks["invalid_payload"]=c.post("/predict",headers=auth,json={"pixels":[0]}).status_code==422
            checks["oversized_payload"]=c.post("/predict",headers=auth,content=b"x"*8193).status_code==413
            stats=c.get("/metrics",headers=auth)
            checks["completed_count"]=stats.status_code==200 and stats.json()["completed"]==32
            metrics=c.get("/prometheus",headers=auth)
            checks["prometheus_counts"]=metrics.status_code==200 and 'ml_predict_requests_total{status="200"} 32.0' in metrics.text
            if not all(checks.values()):
                raise AssertionError(checks)
    finally:
        child.terminate()
        try:child.wait(timeout=10)
        except subprocess.TimeoutExpired:
            child.kill();child.wait()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps({"scope":"loopback real frozen model, synthetic inputs, no TLS or cloud", "model_sha256":MODEL_SHA,"checks":checks,"predictions":32},indent=2)+"\n")
    print(json.dumps(checks))

if __name__=="__main__":
    main()
