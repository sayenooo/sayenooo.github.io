"""Actual local stack acceptance; only synthetic requests and an explicit outage."""
import argparse,json,os,subprocess,time
from pathlib import Path
import requests

PROM="http://127.0.0.1:9090"
API="http://127.0.0.1:8768"
GRAFANA="http://127.0.0.1:3000"
ROOT=Path(__file__).resolve().parent
def compose(*args):
    subprocess.run(["docker","compose",*args],cwd=ROOT,check=True)
def eventually(fn,timeout=90):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:
            r=fn()
            if r:return r
        except (requests.RequestException,KeyError,IndexError,ValueError):pass
        time.sleep(1)
    raise AssertionError("condition did not become true")
def query(expr):
    r=requests.get(PROM+"/api/v1/query",params={"query":expr},timeout=3)
    r.raise_for_status()
    return r.json()["data"]["result"]
def scalar(expr):
    r=query(expr)
    return float(r[0]["value"][1]) if len(r)==1 else None
def firing():
    r=requests.get(PROM+"/api/v1/alerts",timeout=3);r.raise_for_status()
    return any(a["labels"].get("alertname")=="ModelServingTargetDown" and a["state"]=="firing" for a in r.json()["data"]["alerts"])
def dashboard():
    auth=("admin",os.environ["GRAFANA_ADMIN_PASSWORD"])
    r=requests.get(GRAFANA+"/api/dashboards/uid/ml-serving-local",auth=auth,timeout=3)
    r.raise_for_status()
    d=r.json()["dashboard"]
    s=requests.get(GRAFANA+"/api/datasources/uid/local-prometheus/health",auth=auth,timeout=5)
    s.raise_for_status()
    if s.json().get("status")!="OK":return None
    return len(d["panels"]) if len(d["panels"])==6 else None
def run(out):
    checks={}
    eventually(lambda:scalar('up{job="ml-serving"}')==1);checks["scrape_up"]=True
    checks["dashboard_panels"]=eventually(dashboard)
    p={"pixels":[0]*784}
    for _ in range(24):
        r=requests.post(API+"/predict",json=p,timeout=5);r.raise_for_status()
    r=requests.post(API+"/predict",json={"pixels":[]},timeout=5)
    assert r.status_code==422
    eventually(lambda:scalar('ml_predict_requests_total{job="ml-serving",status="200"}')==24)
    eventually(lambda:scalar('ml_predict_duration_seconds_count{job="ml-serving",status="200"}')==24)
    eventually(lambda:scalar('ml_predict_requests_total{job="ml-serving",status="422"}')==1)
    checks["scraped_predictions"]=24;checks["scraped_invalid_requests"]=1
    assert not firing()
    start=time.monotonic();compose("stop","inference")
    eventually(firing)
    checks["target_down_alert_fired"]=True;checks["outage_to_alert_seconds"]=time.monotonic()-start
    start=time.monotonic();compose("start","inference")
    eventually(lambda:scalar('up{job="ml-serving"}')==1 and not firing())
    checks["alert_cleared_after_restart"]=True;checks["restart_to_clear_seconds"]=time.monotonic()-start
    r=requests.post(API+"/predict",json=p,timeout=5);r.raise_for_status()
    checks["post_restart_http_200"]=True
    report=dict(scope="Local Docker Compose stack, real scrape and target-down alert; other alerts tested with synthetic promtool series; no external delivery or production SLO",checks=checks)
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);run(p.parse_args().out)
