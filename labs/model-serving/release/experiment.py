"""Replay known Fashion-MNIST quality evidence and exercise release phases."""
import argparse,gzip,hashlib,json,re,struct,urllib.request
from pathlib import Path
import numpy as np
import onnxruntime as ort
from sklearn.metrics import accuracy_score,f1_score,confusion_matrix
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel,ConfigDict,Field,StrictInt
from typing import Annotated
from core import Router,gate,bucket,LIMITS
from retrieve import retrieve,MODELS,sha
BASE="https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/"
FILES={"t10k-images-idx3-ubyte.gz":"bef4ecab320f06d8554ea6380940ec79","t10k-labels-idx1-ubyte.gz":"bb300cfdad3c16e7a12a480ee83cd310"}
def data():
    arrays=[];hashes={}
    for name,digest in FILES.items():
        with urllib.request.urlopen(BASE+name,timeout=90) as r:b=r.read(20_000_001)
        assert len(b)<20_000_001 and hashlib.md5(b).hexdigest()==digest
        hashes[name]=sha(b);raw=gzip.decompress(b)
        if "images" in name:
            assert struct.unpack(">IIII",raw[:16])==(2051,10000,28,28) and len(raw)==16+7840000
            arrays.append(np.frombuffer(raw[16:],np.uint8).reshape(-1,1,28,28))
        else:
            assert struct.unpack(">II",raw[:8])==(2049,10000) and len(raw)==10008
            arrays.append(np.frombuffer(raw[8:],np.uint8))
    return *arrays,hashes
def engine(path):
    digest,size=MODELS[path.name];b=path.read_bytes()
    assert len(b)==size and sha(b)==digest
    o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1
    s=ort.InferenceSession(str(path),sess_options=o,providers=["CPUExecutionProvider"])
    def fn(x):
        z=s.run(["logits"],{"pixels":x})[0]
        assert z.shape==(len(x),10) and np.isfinite(z).all()
        return z
    return fn
def score(y,p):
    return dict(accuracy=float(accuracy_score(y,p)),macro_f1=float(f1_score(y,p,average="macro")),confusion_matrix=confusion_matrix(y,p,labels=list(range(10))).tolist())
class Payload(BaseModel):
    model_config=ConfigDict(extra="forbid")
    request_id:Annotated[str,Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")]
    pixels:Annotated[list[Annotated[StrictInt,Field(ge=0,le=255)]],Field(min_length=784,max_length=784)]
def api(router):
    app=FastAPI()
    @app.post("/predict")
    def predict(p:Payload):
        x=np.asarray(p.pixels,np.float32).reshape(1,1,28,28)/255
        return router.route(p.request_id,x)
    return app
def run(root,out):
    root=Path(root);retrieve(root)
    x,y,hashes=data();stable=engine(root/"model.fp32.onnx");candidate=engine(root/"model.int8.onnx")
    inputs=x.astype(np.float32)/255
    # Original benchmark evaluated with batch size 128, including the last partial batch.
    preds=[np.concatenate([fn(inputs[i:i+128]).argmax(1) for i in range(0,len(inputs),128)]) for fn in (stable,candidate)]
    alternate=[np.concatenate([fn(a).argmax(1) for a in np.array_split(inputs,100)]) for fn in (stable,candidate)]
    batch_sensitivity=[int(np.sum(a!=b)) for a,b in zip(preds,alternate)]
    scores=[score(y,p) for p in preds]
    agreement=float(np.mean(preds[0]==preds[1]));reduction=1-MODELS["model.int8.onnx"][1]/MODELS["model.fp32.onnx"][1]
    decision=gate(*scores,agreement,reduction)
    print(json.dumps(dict(stage="regression_diagnostics",batch128_accuracy=[s["accuracy"] for s in scores],batch100_accuracy=[float(np.mean(p==y)) for p in alternate],batch128_agreement=agreement,batch100_agreement=float(np.mean(alternate[0]==alternate[1])),batch_prediction_changes=batch_sensitivity,gate=decision)),flush=True)
    assert decision["passed"],decision
    # Regression against already retained known results, not a new blind test.
    assert [s["accuracy"] for s in scores]==[.8535,.8521] and agreement==.997
    bad=np.zeros(len(y),dtype=int);rejected=gate(scores[0],score(y,bad),float(np.mean(preds[0]==bad)),reduction)
    assert not rejected["passed"]
    router=Router(stable,candidate)
    checks={}
    try:router.release(rejected)
    except ValueError:checks["degraded_release_rejected"]=True
    else:raise AssertionError("degraded release allowed")
    def req(i,client):
        return client.post("/predict",json=dict(request_id=f"req-{i}",pixels=x[i].reshape(-1).tolist()))
    with TestClient(api(router)) as c:
        router.shadow=True
        for i in range(256):
            r=req(i,c);r.raise_for_status();assert r.json()==dict(version="fp32",class_id=int(preds[0][i]))
        assert router.stats["shadow"]==256
        checks["shadow_requests"]=256;checks["shadow_disagreements"]=router.stats["shadow_mismatch"]
        router.shadow=False;router.release(decision,20)
        n=0
        for i in range(256,1280):
            r=req(i,c);r.raise_for_status();cand=bucket(f"req-{i}")<20;n+=cand
            assert r.json()==dict(version="int8" if cand else "fp32",class_id=int(preds[int(cand)][i]))
        assert 0<n<1024
        checks["canary_requests"]=1024;checks["candidate_requests"]=n
        # Inject a runtime failure, not a new candidate model or quality drift.
        def fail(x):raise RuntimeError("injected candidate failure")
        router.candidate=fail
        i=next(i for i in range(1280,1400) if bucket(f"req-{i}")<20)
        r=req(i,c);r.raise_for_status();assert r.json()==dict(version="fp32",class_id=int(preds[0][i]))
        assert router.percent==0 and router.stats["fallback"]==1 and router.stats["rollback"]==1
        for i in range(1400,1464):
            r=req(i,c);r.raise_for_status();assert r.json()==dict(version="fp32",class_id=int(preds[0][i]))
        checks["runtime_failure_fallback"]=True;checks["post_rollback_stable_requests"]=64
    report=dict(scope="Known-test regression of frozen FP32/INT8 and sequential in-process ASGI request routing, not independent model validation or distributed canary",source_run=48844272591,models=MODELS,data_sha256=hashes,n=10000,batch_prediction_changes=batch_sensitivity,stable=scores[0],candidate=scores[1],prediction_agreement=agreement,size_reduction=reduction,limits=LIMITS,gate=decision,degraded_gate=rejected,checks=checks,counters=router.stats)
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--models",required=True);p.add_argument("--out",required=True);a=p.parse_args();run(a.models,a.out)
