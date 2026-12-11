"""Acceptance in an isolated kind cluster; no external or production context."""
import argparse,json,subprocess,time,socket,contextlib
from pathlib import Path
import requests
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import Engine,MODEL_SHA

CONTEXT="kind-ml-serving-ci"
NS="ml-serving-lab"
ROOT=Path(__file__).resolve().parent
def k(*args,check=True,timeout=150):
    return subprocess.run(["kubectl","--context",CONTEXT,"-n",NS,*args],check=check,timeout=timeout,text=True,capture_output=True)
def obj(*args):return json.loads(k(*args,"-o","json").stdout)
def rollout(name,seconds=100,check=True):
    return k("rollout","status","deployment/"+name,f"--timeout={seconds}s",check=check,timeout=seconds+20)
def patch(name,batch,wait,release,config):
    change={"spec":{"template":{"metadata":{"annotations":{"release":release}},"spec":{"containers":[{"name":"inference","args":["--batch",str(batch),"--wait-ms",str(wait)]}],"volumes":[{"name":"model","configMap":{"name":config}}]}}}}
    k("patch","deployment",name,"--type=strategic","-p",json.dumps(change))
def current(name):return obj("get","deployment",name)
def assert_release(name,release,config,replicas):
    d=current(name)
    assert d["spec"]["template"]["metadata"]["annotations"]["release"]==release
    assert d["spec"]["template"]["spec"]["volumes"][0]["configMap"]["name"]==config
    assert d["status"].get("readyReplicas")==replicas
    assert d["status"].get("updatedReplicas")==replicas
    assert d["status"].get("availableReplicas")==replicas
@contextlib.contextmanager
def forward(service):
    with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
    p=subprocess.Popen(["kubectl","--context",CONTEXT,"-n",NS,"port-forward","service/"+service,f"{port}:8768","--address","127.0.0.1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    base=f"http://127.0.0.1:{port}"
    try:
        for _ in range(80):
            if p.poll() is not None:raise RuntimeError("port-forward exited")
            try:
                if requests.get(base+"/ready",timeout=1).status_code==200:break
            except requests.RequestException:pass
            time.sleep(.25)
        else:raise RuntimeError("forward not ready")
        yield base
    finally:
        p.terminate()
        try:p.wait(5)
        except subprocess.TimeoutExpired:p.kill();p.wait()
def verify(service,payloads,expected):
    with forward(service) as base:
        for p,z in zip(payloads,expected):
            r=requests.post(base+"/predict",json=p,timeout=5);r.raise_for_status();a=r.json()
            assert a["class_id"]==int(z.argmax()) and a["model_sha256"]==MODEL_SHA
            np.testing.assert_allclose(a["logits"],z,rtol=1e-4,atol=1e-4)
        return len(payloads)
def run(model,out):
    # Fail before mutations if the expected disposable cluster is not present.
    assert subprocess.check_output(["kubectl","config","current-context"],text=True).strip()==CONTEXT
    k("create","namespace",NS)
    k("create","configmap","model-good",f"--from-file=model.onnx={Path(model).resolve()}")
    k("patch","configmap","model-good","--type=merge","-p",'{"immutable":true}')
    k("create","configmap","model-bad","--from-literal=model.onnx=corrupt")
    k("apply","-f",str(ROOT/"stack.json"))
    rollout("ml-stable");rollout("ml-canary")
    assert_release("ml-stable","stable-v1","model-good",2)
    assert_release("ml-canary","canary-v1","model-good",1)
    # Explicit candidate route only. Same immutable model, changed scheduler settings.
    rng=np.random.default_rng(42);pixels=rng.integers(0,256,(32,784))
    expected=Engine(model)(pixels.astype(np.float32).reshape(-1,1,28,28)/255)
    payloads=[{"pixels":r.tolist()} for r in pixels]
    stable=verify("ml-stable",payloads,expected);canary=verify("ml-canary",payloads,expected)
    # Promote only after parity checks passed; candidate is a serving config, not a new model.
    start=time.monotonic();patch("ml-stable",4,1,"stable-v2","model-good")
    rollout("ml-stable");promote_seconds=time.monotonic()-start
    assert_release("ml-stable","stable-v2","model-good",2)
    promoted=verify("ml-stable",payloads,expected)
    # Simulate a broken release; bounded rollout check triggers scripted rollback.
    patch("ml-stable",4,1,"broken-v3","model-bad")
    start=time.monotonic();bad=rollout("ml-stable",75,False)
    assert bad.returncode!=0,"bad release unexpectedly ready"
    d=current("ml-stable")
    assert d["status"].get("availableReplicas",0)>=2
    assert any(c["type"]=="Progressing" and c.get("reason")=="ProgressDeadlineExceeded" for c in d["status"]["conditions"]),d["status"]
    # Existing ready replicas still serve at the point of failure; not continuous availability.
    during=verify("ml-stable",payloads,expected)
    fail_seconds=time.monotonic()-start
    start=time.monotonic();k("rollout","undo","deployment/ml-stable")
    rollout("ml-stable");rollback_seconds=time.monotonic()-start
    assert_release("ml-stable","stable-v2","model-good",2)
    after=verify("ml-stable",payloads,expected)
    report=dict(scope="Disposable single-node kind cluster, explicit candidate route and serving-config rollout; no model-version quality gate, continuous availability or production SLA",model_sha256=MODEL_SHA,stable_replicas=2,canary_replicas=1,checks=dict(stable_predictions=stable,canary_predictions=canary,promoted_predictions=promoted,failed_rollout_existing_predictions=during,rollback_predictions=after,bad_rollout_blocked=True,scripted_rollback=True),timing_seconds=dict(promote=promote_seconds,failed_rollout_detection=fail_seconds,rollback=rollback_seconds))
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--model",required=True);p.add_argument("--out",required=True);a=p.parse_args();run(a.model,a.out)
