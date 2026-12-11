"""Reproducible wine cultivar classifier, with a validation-only promotion gate."""
import hashlib,json,os,tempfile,argparse
from pathlib import Path
import numpy as np
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score,f1_score
import sklearn

def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def atomic(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(canonical(data)+b"\n");name=f.name
    os.replace(name,path)

def train(C=1, include_test=True):
    if not np.isfinite(C) or C<=0:raise ValueError('Invalid regularization')
    d=load_wine()
    X,y=d.data,d.target
    ids=np.arange(len(y))
    tr,rest=train_test_split(ids,test_size=.4,stratify=y,random_state=42)
    va,te=train_test_split(rest,test_size=.5,stratify=y[rest],random_state=43)
    assert not(set(tr)&set(va) or set(tr)&set(te) or set(va)&set(te))
    scaler=StandardScaler().fit(X[tr])
    model=LogisticRegression(C=C,max_iter=2000,random_state=42).fit(scaler.transform(X[tr]),y[tr])
    base=DummyClassifier(strategy="most_frequent").fit(X[tr],y[tr])
    def score(a,b):return {"accuracy":float(accuracy_score(a,b)),"macro_f1":float(f1_score(a,b,average="macro"))}
    validation=score(y[va],model.predict(scaler.transform(X[va])))
    baseline=score(y[va],base.predict(X[va]))
    passed=validation["macro_f1"]>=.8 and validation["macro_f1"]>=baseline["macro_f1"]+.05
    payload={"schema":1,"features":list(d.feature_names),"classes":model.classes_.tolist(),"mean":scaler.mean_.tolist(),"scale":scaler.scale_.tolist(),"coef":model.coef_.tolist(),"intercept":model.intercept_.tolist(),"train_min":X[tr].min(axis=0).tolist(),"train_max":X[tr].max(axis=0).tolist(),"training_data_sha256":digest({"x":X.tolist(),"y":y.tolist()}),"split_sha256":digest({"train":tr.tolist(),"validation":va.tolist(),"test":te.tolist()}),"sklearn_version":sklearn.__version__,"seed":42}
    if C!=1:payload["regularization_C"]=float(C)
    artifact={"model_id":digest(payload),"payload":payload}
    report={"dataset":"UCI Wine recognition (scikit-learn bundled dataset)","sizes":{"train":len(tr),"validation":len(va),"test":len(te)},"model_id":artifact["model_id"],"validation":validation,"validation_baseline":baseline,"promotion_gate":{"min_macro_f1":.8,"min_gain":.05,"passed":bool(passed)}}
    if include_test:report.update(test=score(y[te],model.predict(scaler.transform(X[te]))),test_baseline=score(y[te],base.predict(X[te])))
    return artifact,report

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",default="artifacts");a=p.parse_args()
    model,report=train()
    atomic(Path(a.out)/"report.json",report)
    if report["promotion_gate"]["passed"]:atomic(Path(a.out)/"model.json",model)
    print(json.dumps(report,indent=2))
    if not report["promotion_gate"]["passed"]:raise SystemExit("Validation promotion gate failed")
