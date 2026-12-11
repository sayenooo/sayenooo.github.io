"""Paired multi-seed distillation ablation with validation-only selection."""
import argparse, hashlib, json, statistics
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader,TensorDataset
from sklearn.model_selection import train_test_split
from experiment import source
from model import Student,distillation

SEEDS=(42,43,44)
CONFIGS={"ce":None,"a25_t2":(.25,2.),"a25_t4":(.25,4.),"a50_t2":(.5,2.),"a50_t4":(.5,4.)}

def partition(y):
    ids=np.arange(len(y))
    tr,va=train_test_split(ids,train_size=12000,test_size=3000,stratify=y,random_state=42)
    rest=np.setdiff1d(ids,np.concatenate([tr,va]))
    held,_=train_test_split(rest,train_size=3000,stratify=y[rest],random_state=20261212)
    assert not set(tr)&set(va) and not set(tr)&set(held) and not set(va)&set(held)
    return tr,va,held

def initial_hash(m):
    return hashlib.sha256(b"".join(p.detach().numpy().tobytes() for p in m.parameters())).hexdigest()

def fit(factory,train,val,seed,epochs,cfg=None,soft=None):
    torch.manual_seed(seed);m=factory()
    init=initial_hash(m)
    opt=torch.optim.AdamW(m.parameters(),lr=.001,weight_decay=.01)
    loader=DataLoader(TensorDataset(*train.tensors,torch.arange(len(train))),batch_size=128,shuffle=True,generator=torch.Generator().manual_seed(seed))
    hist=[]
    for epoch in range(1,epochs+1):
        m.train();total=0.
        for x,y,i in loader:
            opt.zero_grad();z=m(x)
            loss=nn.functional.cross_entropy(z,y) if cfg is None else distillation(z,soft[i],y,alpha=cfg[0],temperature=cfg[1])
            loss.backward();opt.step();total+=float(loss.detach())*len(y)
        v=source.evaluate(m,val)
        hist.append(dict(epoch=epoch,train_objective=total/len(train),accuracy=v["accuracy"],macro_f1=v["macro_f1"]))
    return m.eval(),dict(initial_sha256=init,parameters=sum(p.numel() for p in m.parameters()),history=hist)

def choose(rows):
    # Select a single configuration across seeds, without any held-out metric.
    candidates=[n for n in CONFIGS if n!="ce"]
    return max(candidates,key=lambda n:(statistics.mean(r[n]["history"][-1]["macro_f1"] for r in rows),statistics.mean(r[n]["history"][-1]["accuracy"] for r in rows)))

def aggregate(values):
    return dict(mean=statistics.mean(values),sample_sd=statistics.stdev(values),values=list(values))

def run(root,out):
    torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    x,y,_,_,hashes=source.data(root)
    tr,va,held=partition(y)
    train=source.tensor_set(x[tr],y[tr]);val=DataLoader(source.tensor_set(x[va],y[va]),batch_size=256)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    rows=[];trained=[]
    for seed in SEEDS:
        teacher,tm=fit(source.CNN,train,val,seed,6)
        before=initial_hash(teacher)
        with torch.no_grad():
            soft=torch.cat([teacher(a) for a,_ in DataLoader(train,batch_size=256,shuffle=False)])
        assert soft.shape==(len(train),10) and torch.isfinite(soft).all()
        row={"teacher":tm};models={"teacher":teacher}
        for name,cfg in CONFIGS.items():
            m,metrics=fit(Student,train,val,seed,5,cfg,soft)
            models[name]=m;row[name]=metrics
            print(json.dumps(dict(seed=seed,config=name,validation=metrics["history"][-1])),flush=True)
        assert len({row[n]["initial_sha256"] for n in CONFIGS})==1
        assert before==initial_hash(teacher)
        rows.append(row);trained.append(models)
    selected=choose(rows)
    # Construct new held-out loader only after global configuration is selected.
    test=DataLoader(source.tensor_set(x[held],y[held]),batch_size=256)
    for seed,row,models in zip(SEEDS,rows,trained):
        for name in ("teacher","ce",selected):
            row[name]["held_out"]=source.evaluate(models[name],test)
            if name in ("ce",selected):
                p=out/f"{seed}-{name}.pt";torch.save(models[name].state_dict(),p)
                row[name]["weights_sha256"]=hashlib.sha256(p.read_bytes()).hexdigest()
    validation={name:aggregate([r[name]["history"][-1]["macro_f1"] for r in rows]) for name in CONFIGS}
    final={name:{metric:aggregate([r[name]["held_out"][metric] for r in rows]) for metric in ("accuracy","macro_f1")} for name in ("teacher","ce",selected)}
    paired={metric:aggregate([r[selected]["held_out"][metric]-r["ce"]["held_out"][metric] for r in rows]) for metric in ("accuracy","macro_f1")}
    report=dict(scope="Multi-seed Fashion-MNIST within-training-partition holdout; not independent external data; official test not evaluated",torch=torch.__version__,seeds=SEEDS,sizes=[len(tr),len(va),len(held)],split_sha256=[hashlib.sha256(a.astype("<i8").tobytes()).hexdigest() for a in (tr,va,held)],data_sha256=hashes,configs=CONFIGS,selection="mean final validation macro F1 then accuracy across seeds, first configured candidate on exact tie; select KD only",selected=selected,validation=validation,held_out=final,paired_kd_minus_ce=paired,rows=rows)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="rows"}),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",default="data");p.add_argument("--out",default="artifacts-v2");a=p.parse_args();run(a.data,a.out)
