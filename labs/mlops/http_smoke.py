"""Network-level acceptance against the running container."""
import argparse,json,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
from sklearn.datasets import load_wine

def run(url):
    def call(path,body=None,expected=200):
        req=urllib.request.Request(url+path,data=None if body is None else json.dumps(body).encode(),headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req,timeout=10) as r: status=r.status; data=json.load(r)
        except urllib.error.HTTPError as e:status=e.code;data=json.load(e)
        assert status==expected,(path,status,expected)
        return data
    health=call("/health");schema=call("/schema")
    assert health["status"]=="ok" and len(health["model_id"])==64
    d=load_wine();assert schema["features"]==list(d.feature_names)
    x=dict(zip(d.feature_names,map(float,d.data[0])))
    p=call("/predict",{"features":x})
    assert p["model_id"]==health["model_id"] and p["class_id"] in schema["classes"]
    assert abs(sum(p["probabilities"].values())-1)<1e-9
    call("/predict",{"features":{}},422)
    bad=dict(x);bad["unknown"]=bad.pop("alcohol")
    call("/predict",{"features":bad},422)
    flagged=dict(x);flagged["alcohol"]=100.0
    assert "alcohol" in call("/predict",{"features":flagged})["out_of_training_range"]
    before=call("/metrics")
    with ThreadPoolExecutor(max_workers=4) as pool:
        rs=list(pool.map(lambda _:call("/predict",{"features":x}),range(20)))
    after=call("/metrics")
    assert all(r==p for r in rs)
    assert after["predictions"]-before["predictions"]==20
    assert after["range_flagged"]>=1 and after["invalid_predictions"]>=1
    print(json.dumps({"status":"pass","model_id":health["model_id"],"concurrent_requests":20,"metrics":after,"checks":["health","schema","probability_normalization","schema_rejection","unknown_feature_rejection","range_flag","parallel_predictions","counter_consistency"]},indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--url",default="http://127.0.0.1:8766");a=p.parse_args();run(a.url)
