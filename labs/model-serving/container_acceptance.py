"""Container acceptance: real HTTP, scrape, non-root/read-only, fail-closed and restart."""
import argparse,json,os,subprocess,tempfile,time
from pathlib import Path
import numpy as np
import httpx
from prometheus_client.parser import text_string_to_metric_families
from app import Engine,MODEL_SHA
IMAGE="ml-serving-lab:ci"
def docker(*args,check=True):
    return subprocess.run(["docker",*args],check=check,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def start(name,model):
    return docker("run","-d","--name",name,"--read-only","--cap-drop","ALL","--security-opt","no-new-privileges","--memory","512m","--pids-limit","128","--publish","127.0.0.1::8768","--mount",f"type=bind,source={model.parent},target=/model,readonly",IMAGE).stdout.strip()
def wait(name):
    start=time.perf_counter()
    for _ in range(100):
        r=docker("inspect","--format","{{.State.Health.Status}}",name,check=False)
        if r.stdout.strip()=="healthy":return (time.perf_counter()-start)*1000
        time.sleep(.2)
    raise RuntimeError("container never healthy")
def url(name):
    port=docker("port",name,"8768/tcp").stdout.strip().split(":")[-1]
    return f"http://127.0.0.1:{port}"
def snapshot(name,payload,expected):
    with httpx.Client(base_url=url(name),timeout=5) as c:
        assert c.get("/ready").json()["model_sha256"]==MODEL_SHA
        assert c.post("/predict",json={"pixels":[]}).status_code==422
        r=c.post("/predict",json=payload);r.raise_for_status();a=r.json()
        np.testing.assert_allclose(a["logits"],expected,atol=1e-4,rtol=1e-4)
        assert a["class_id"]==int(expected.argmax()) and a["model_sha256"]==MODEL_SHA
        raw=c.get("/prometheus");raw.raise_for_status()
        s={(x.name,tuple(sorted(x.labels.items()))):x.value for f in text_string_to_metric_families(raw.text) for x in f.samples}
        assert s[("ml_completed_total",())]==1
        assert s[("ml_predict_duration_seconds_count",(("status","200"),))]==1
        assert s[("ml_predict_requests_total",(("status","422"),))]==1
        return a
def run(model,out):
    model=Path(model).resolve();assert model.name=="model.onnx"
    rng=np.random.default_rng(42);p=rng.integers(0,256,784)
    expected=Engine(model)(p.astype(np.float32).reshape(1,1,28,28)/255)[0]
    payload={"pixels":p.tolist()}
    name="ml-serving-acceptance"
    bad="ml-serving-bad-model"
    try:
        start(name,model)
        cold=wait(name)
        config=json.loads(docker("inspect",name).stdout)[0]
        assert config["HostConfig"]["ReadonlyRootfs"]
        assert config["Config"]["User"]=="10001:10001"
        assert docker("exec",name,"id","-u").stdout.strip()=="10001"
        assert docker("exec",name,"python","-c","open('/srv/write-test','w').write('x')",check=False).returncode!=0
        before=snapshot(name,payload,expected)
        # Kill process, verify stopped, explicitly restart the same container.
        docker("kill",name)
        assert docker("inspect","--format","{{.State.Running}}",name).stdout.strip()=="false"
        docker("start",name)
        recovery=wait(name);after=snapshot(name,payload,expected)
        assert before==after
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);p.chmod(0o755);(p/"model.onnx").write_bytes(b"corrupted")
            start(bad,p/"model.onnx")
            exit_code=int(docker("wait",bad).stdout.strip())
            assert exit_code!=0 and "unexpected model checksum" in docker("logs",bad).stderr
        report=dict(scope="Single-host Docker acceptance, explicit restart, not HA or production SLA",model_sha256=MODEL_SHA,source_run=48844272591,uid=10001,read_only=True,cap_drop_all=True,cold_health_wait_ms=cold,restart_health_wait_ms=recovery,exact_prediction_after_restart=True,metrics_reset_on_restart=True,corrupt_model_rejected=True,corrupt_model_exit_code=exit_code,image_id=config["Image"],checks=8)
        out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report),flush=True)
    finally:
        docker("rm","-f",name,check=False);docker("rm","-f",bad,check=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--model",required=True);p.add_argument("--out",required=True);a=p.parse_args();run(a.model,a.out)
