"""Frozen MobileNetV3 feature transfer versus random features on CIFAR-10."""
import argparse, hashlib, json, time
from pathlib import Path
from urllib.parse import urlparse
import numpy as np
import torch
from torch.utils.data import DataLoader, Subset
from torchvision.datasets import CIFAR10
from torchvision import transforms
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix

SEED=42
CS=(.1,1.,10.)
def partition(y,yt):
    train,val=train_test_split(np.arange(len(y)),train_size=2000,test_size=500,stratify=y,random_state=SEED)
    test,_=train_test_split(np.arange(len(yt)),train_size=2000,stratify=yt,random_state=43)
    assert not set(train)&set(val)
    return train,val,test

def backbone(pretrained):
    torch.manual_seed(SEED)
    m=mobilenet_v3_small(weights=None)
    if pretrained:
        weights=MobileNet_V3_Small_Weights.IMAGENET1K_V1
        m.load_state_dict(weights.get_state_dict(progress=False,check_hash=True))
    m.eval()
    for p in m.parameters():p.requires_grad_(False)
    return m

@torch.inference_mode()
def features(m,ds,idx):
    zs=[];ys=[]
    for x,y in DataLoader(Subset(ds,idx.tolist()),batch_size=64,shuffle=False,num_workers=0):
        z=m.avgpool(m.features(x)).flatten(1)
        zs.append(z.numpy());ys.append(y.numpy())
    x,y=np.concatenate(zs),np.concatenate(ys)
    assert np.isfinite(x).all() and x.shape==(len(idx),576)
    return x,y

def evaluate(y,pred):
    return dict(n=len(y),accuracy=float(accuracy_score(y,pred)),macro_f1=float(f1_score(y,pred,average="macro")),confusion_matrix=confusion_matrix(y,pred,labels=list(range(10))).tolist())

def choose(x,y,v,vy):
    candidates=[]
    for c in CS:
        clf=make_pipeline(StandardScaler(),LogisticRegression(C=c,max_iter=1000,random_state=SEED))
        clf.fit(x,y)
        candidates.append((c,clf,float(accuracy_score(vy,clf.predict(v)))))
    best=max(candidates,key=lambda t:(t[2],-t[0]))
    return best[1],best[0],[dict(C=c,accuracy=a) for c,_,a in candidates]

def run(root,out):
    torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    transform=transforms.Compose([transforms.Resize((96,96),antialias=True),transforms.ToTensor(),transforms.Normalize((.485,.456,.406),(.229,.224,.225))])
    train=CIFAR10(root=str(root),train=True,download=True,transform=transform)
    test=CIFAR10(root=str(root),train=False,download=True,transform=transform)
    assert len(train)==50000 and len(test)==10000
    tr,va,te=partition(train.targets,test.targets)
    results={};predictions={};fitted={}
    for name,pretrained in (("random",False),("imagenet",True)):
        m=backbone(pretrained);start=time.perf_counter()
        x,y=features(m,train,tr);v,vy=features(m,train,va)
        seconds=time.perf_counter()-start
        assert np.array_equal(y,np.array(train.targets)[tr]) and np.array_equal(vy,np.array(train.targets)[va])
        clf,c,dev=choose(x,y,v,vy)
        fitted[name]=(m,clf)
        results[name]=dict(backbone_parameters=sum(p.numel() for p in m.features.parameters()),feature_dim=x.shape[1],classifier_parameters=int(clf[-1].coef_.size+clf[-1].intercept_.size),frozen_backbone=True,selected_C=c,validation=dev,train_validation_feature_seconds=seconds)
    # Both classifiers selected using development data only.
    for name,(m,clf) in fitted.items():
        start=time.perf_counter();x,y=features(m,test,te);pred=clf.predict(x)
        assert np.array_equal(y,np.array(test.targets)[te])
        predictions[name]=pred
        results[name]["test"]=evaluate(y,pred)
        results[name]["test_feature_and_predict_seconds"]=time.perf_counter()-start
    truth=np.array(test.targets)[te]
    delta=(predictions["imagenet"]==truth).astype(float)-(predictions["random"]==truth).astype(float)
    rng=np.random.default_rng(42)
    ci=np.quantile(delta[rng.integers(0,len(delta),(2000,len(delta)))].mean(1),[.025,.975]).tolist()
    weights=MobileNet_V3_Small_Weights.IMAGENET1K_V1
    weight_file=Path(torch.hub.get_dir())/"checkpoints"/Path(urlparse(weights.url).path).name
    archive=Path(root)/"cifar-10-python.tar.gz"
    report=dict(scope="Frozen feature transfer on fixed CIFAR-10 subsets; no full fine-tuning or external validation",torch=torch.__version__,seed=SEED,sizes=[len(tr),len(va),len(te)],source_split_sizes=[len(train),len(test)],dataset_archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest() if archive.exists() else None,split_sha256=[hashlib.sha256(a.astype("<i8").tobytes()).hexdigest() for a in (tr,va,te)],weights_url=weights.url,weights_sha256=hashlib.sha256(weight_file.read_bytes()).hexdigest(),image_size=96,results=results,paired_accuracy_delta=dict(mean=float(delta.mean()),bootstrap95=ci))
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",default="data");p.add_argument("--out",default="artifacts");a=p.parse_args();run(a.data,a.out)
