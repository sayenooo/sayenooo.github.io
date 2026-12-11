"""Read-only inference service. JSON model coefficients, no executable model serialization."""
import hashlib,json,math,os,threading,time
from pathlib import Path
import numpy as np
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,ConfigDict,Field,StrictFloat

def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
class Model:
    def __init__(self,artifact):
        p=artifact["payload"]
        if artifact["model_id"]!=hashlib.sha256(canonical(p)).hexdigest() or p["schema"]!=1:raise ValueError("Artifact integrity or schema failure")
        self.id=artifact["model_id"];self.features=p["features"];self.classes=p["classes"]
        n=len(self.features);c=len(self.classes)
        if n!=13 or c!=3 or len(set(self.features))!=n or len(set(self.classes))!=c:raise ValueError("Invalid dimensions")
        for name,shape in (("mean",(n,)),("scale",(n,)),("coef",(c,n)),("intercept",(c,)),("train_min",(n,)),("train_max",(n,))):
            x=np.asarray(p[name],dtype=float)
            if x.shape!=shape or not np.isfinite(x).all():raise ValueError("Invalid "+name)
            setattr(self,name,x)
        if (self.scale<=0).any() or (self.train_min>self.train_max).any():raise ValueError("Invalid scales/ranges")
    def predict(self,features):
        if set(features)!=set(self.features):raise ValueError("Exact feature names required")
        x=np.array([features[k] for k in self.features],dtype=float)
        if not np.isfinite(x).all() or (np.abs(x)>1e9).any():raise ValueError("Nonfinite or extreme input")
        z=((x-self.mean)/self.scale)@self.coef.T+self.intercept
        if not np.isfinite(z).all():raise ValueError("Nonfinite logits")
        p=np.exp(z-z.max());p/=p.sum()
        flags=[k for k,v,l,h in zip(self.features,x,self.train_min,self.train_max) if v<l or v>h]
        return {"model_id":self.id,"class_id":self.classes[int(p.argmax())],"probabilities":{str(c):float(v) for c,v in zip(self.classes,p)},"out_of_training_range":flags}
class Input(BaseModel):
    model_config=ConfigDict(extra="forbid")
    features:dict[str,StrictFloat]=Field(min_length=13,max_length=13)
def create_app(model_path=None):
    model=Model(json.loads(Path(model_path or os.getenv("MODEL_PATH","artifacts/model.json")).read_text()))
    api=FastAPI(title="Wine cultivar ML pipeline",version="0.1.0")
    lock=threading.Lock();stats={"predictions":0,"invalid_predictions":0,"range_flagged":0,"latency_ms_sum":0.0}
    @api.get("/health")
    def health():return {"status":"ok","model_id":model.id}
    @api.get("/schema")
    def schema():return {"features":model.features,"classes":model.classes}
    @api.get("/metrics")
    def metrics():
        with lock:return dict(stats)
    @api.post("/predict")
    def predict(body:Input):
        t=time.perf_counter()
        try:result=model.predict(body.features)
        except ValueError as exc:
            with lock:stats["invalid_predictions"]+=1
            raise HTTPException(422,str(exc))
        with lock:
            stats["predictions"]+=1;stats["range_flagged"]+=bool(result["out_of_training_range"])
            stats["latency_ms_sum"]+=(time.perf_counter()-t)*1000
        return result
    return api
