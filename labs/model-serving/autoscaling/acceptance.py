"""Real CPU-resource HPA acceptance in a disposable kind cluster."""
import argparse,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CTX="kind-ml-serving-ci"
NS="ml-serving-lab"
def k(*args,check=True,timeout=150):
    return subprocess.run(["kubectl","--context",CTX,"-n",NS,*args],capture_output=True,text=True,check=check,timeout=timeout)
def obj(*args):return json.loads(k(*args,"-o","json").stdout)
def until(fn,timeout):
    start=time.monotonic()
    while time.monotonic()-start<timeout:
        value=fn()
        if value:return value,time.monotonic()-start
        time.sleep(3)
    raise AssertionError("condition timed out")
def parse_status(h,d):
    # HPA may expose currentMetrics: null before the first successful sample.
    metrics=h.get("currentMetrics") or []
    cpu=next(((m.get("resource") or {}).get("current",{}).get("averageUtilization") for m in metrics if (m.get("resource") or {}).get("name")=="cpu"),None)
    return dict(current=h.get("currentReplicas",0),desired=h.get("desiredReplicas",0),ready=d.get("readyReplicas",0),cpu_percent=cpu)
def status():
    return parse_status(obj("get","hpa","ml-stable").get("status") or {},obj("get","deployment","ml-stable").get("status") or {})
def run(model,out):
    assert subprocess.check_output(["kubectl","config","current-context"],text=True).strip()==CTX
    k("create","namespace",NS)
    k("create","configmap","model-good",f"--from-file=model.onnx={Path(model).resolve()}")
    k("patch","configmap","model-good","--type=merge","-p",'{"immutable":true}')
    stack=json.loads((ROOT.parent/"kubernetes/stack.json").read_text())
    items=[a for a in stack["items"] if a["metadata"]["name"]=="ml-stable"]
    next(a for a in items if a["kind"]=="Deployment")["spec"]["replicas"]=1
    subprocess.run(["kubectl","--context",CTX,"-n",NS,"apply","-f","-"],input=json.dumps(dict(apiVersion="v1",kind="List",items=items)),text=True,check=True,timeout=60)
    k("rollout","status","deployment/ml-stable","--timeout=100s")
    k("apply","-f",str(ROOT/"hpa.json"))
    samples=[]
    def sample():
        s=status();samples.append(s);print(json.dumps(s),flush=True);return s
    def idle():
        s=sample();return s if s["cpu_percent"] is not None and s["current"]==s["desired"]==s["ready"]==1 else None
    initial,_=until(idle,120)
    k("apply","-f",str(ROOT/"load-job.json"))
    def scaled():
        s=sample();return s if s["ready"]>=2 and s["desired"]>=2 and s["cpu_percent"] is not None else None
    high,up_seconds=until(scaled,150)
    k("wait","--for=condition=complete","job/hpa-load","--timeout=240s",timeout=260)
    counts=json.loads(k("logs","job/hpa-load").stdout.strip().splitlines()[-1])
    assert counts["ok"]>0,counts
    low,down_seconds=until(idle,240)
    assert max(s["ready"] for s in samples)<=3
    report=dict(scope="Actual CPU HPA in single-node disposable kind cluster with finite synthetic HTTP load; no cloud scalability or latency SLA",initial=initial,scaled=high,final=low,load=counts,scale_up_observed_seconds=up_seconds,scale_down_after_job_observed_seconds=down_seconds,samples=samples,min_replicas=1,max_replicas=3,cpu_target_percent=60)
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--model",required=True);p.add_argument("--out",required=True);a=p.parse_args();run(a.model,a.out)
