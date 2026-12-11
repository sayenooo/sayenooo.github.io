"""Evaluate known-test quality at the actual single-request inference batch size."""
import argparse,json
from pathlib import Path
import numpy as np
from experiment import data,engine,score
from retrieve import retrieve,MODELS
from core import gate,LIMITS

def run(root,out):
    root=Path(root);retrieve(root)
    x,y,hashes=data();x=x.astype(np.float32)/255
    models=[engine(root/name) for name in MODELS]
    reference=[np.concatenate([fn(x[i:i+128]).argmax(1) for i in range(0,len(x),128)]) for fn in models]
    results={}
    for batch in (1,4,16,32,128):
        p=[np.concatenate([fn(x[i:i+batch]).argmax(1) for i in range(0,len(x),batch)]) for fn in models]
        scores=[score(y,a) for a in p]
        agreement=float(np.mean(p[0]==p[1]))
        reduction=1-MODELS["model.int8.onnx"][1]/MODELS["model.fp32.onnx"][1]
        results[str(batch)]=dict(stable=scores[0],candidate=scores[1],agreement=agreement,changes_vs_batch128=[int(np.sum(a!=b)) for a,b in zip(p,reference)],gate=gate(*scores,agreement,reduction))
    report=dict(scope="Known Fashion-MNIST test replay at serving-relevant batch sizes, fixed image order; not fresh validation or arbitrary co-batch invariance",n=len(y),source_run=48844272591,data_sha256=hashes,models=MODELS,limits=LIMITS,results=results,single_request_gate_passed=results["1"]["gate"]["passed"])
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report),flush=True)
    # A negative quality result remains an artifact; no candidate promotion is attempted.
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--models",required=True);p.add_argument("--out",required=True);a=p.parse_args();run(a.models,a.out)
