"""Batch input-distribution diagnostic, not a live performance monitor."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.stats import ks_2samp
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split

def reference_split():
    d=load_wine();ids=np.arange(len(d.target))
    tr,rest=train_test_split(ids,test_size=.4,stratify=d.target,random_state=42)
    va,_=train_test_split(rest,test_size=.5,stratify=d.target[rest],random_state=43)
    return d.data[tr],d.data[va],list(d.feature_names)
def analyze(reference,batch,features):
    a,b=np.asarray(reference,dtype=float),np.asarray(batch,dtype=float)
    if a.ndim!=2 or b.ndim!=2 or a.shape[1]!=len(features) or b.shape[1]!=len(features) or min(len(a),len(b))<30 or not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError("Expected finite matching batches with at least 30 rows each")
    threshold=.05/len(features)
    rows=[]
    for i,name in enumerate(features):
        ks=ks_2samp(a[:,i],b[:,i],method="asymp")
        rows.append({"feature":name,"ks_statistic":float(ks.statistic),"p_value":float(ks.pvalue),"flag":bool(ks.pvalue<threshold and ks.statistic>=.2)})
    return {"reference_rows":len(a),"batch_rows":len(b),"method":"two-sample asymptotic KS, Bonferroni alpha 0.05 and minimum KS 0.2","per_feature_alpha":threshold,"flagged":[r["feature"] for r in rows if r["flag"]],"features":rows}
def demo():
    ref,batch,names=reference_split()
    shifted=batch.copy();shifted[:,0]+=5*np.std(ref[:,0])
    return {"scope":"Historical validation batch versus train reference, and synthetic alcohol perturbation; no production drift claim", "unmodified":analyze(ref,batch,names),"synthetic_shift":analyze(ref,shifted,names)}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",default="drift-report.json");a=p.parse_args()
    result=demo();Path(a.output).write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
