"""Exploratory fixed corruption sensitivity; no fitting or model selection."""
import argparse,json,sys
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import DataLoader
from app import Predictor
from experiment import data,tensor_set,evaluate

def corrupt(x,mode):
    if mode=="clean":return x.copy()
    if mode=="shift_right_3":
        y=np.zeros_like(x);y[:,:,:,3:]=x[:,:,:,:-3];return y
    if mode=="dim_50pct":return (x.astype(np.float32)*.5).astype(np.uint8)
    if mode=="noise_sd_25":
        rng=np.random.default_rng(20261211)
        return np.rint(np.clip(x.astype(np.float32)+rng.normal(0,25,x.shape),0,255)).astype(np.uint8)
    raise ValueError("Unknown corruption")

def run(root,artifacts):
    torch.set_num_threads(2)
    _,_,x,y,hashes=data(root)
    p=Predictor(artifacts)
    original=json.loads((Path(artifacts)/"report.json").read_text())
    if original["data_sha256"]!=hashes:raise ValueError("Dataset provenance mismatch")
    results={}
    for name,model in p.models.items():
        results[name]={}
        for mode in ("clean","shift_right_3","dim_50pct","noise_sd_25"):
            vals=evaluate(model,DataLoader(tensor_set(corrupt(x,mode),y),batch_size=256))
            results[name][mode]={k:v for k,v in vals.items() if k!="confusion_matrix"}
        for metric in ("accuracy","macro_f1"):
            if abs(results[name]["clean"][metric]-original["results"][name]["test"][metric])>1e-9:raise ValueError("Clean replay mismatch")
    return {"scope":"Exploratory deterministic corruptions of official test images; no training, tuning or external validation","test_images":len(y),"data_sha256":hashes,"weights_sha256":{k:v["weights_sha256"] for k,v in original["results"].items()},"settings":{"shift_pixels":3,"brightness_factor":.5,"noise_sd_pixels":25,"noise_seed":20261211},"results":results}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",required=True);p.add_argument("--artifacts",required=True);p.add_argument("--output",required=True);a=p.parse_args()
    r=run(a.data,a.artifacts);Path(a.output).write_text(json.dumps(r,indent=2)+"\n");print(json.dumps(r,indent=2))
