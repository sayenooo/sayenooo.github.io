"""Fixed-budget ViT/CNN comparison and paired student distillation."""
import argparse,hashlib,importlib.util,json,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from sklearn.model_selection import train_test_split
from model import VisionTransformer,Student,distillation
spec=importlib.util.spec_from_file_location("fashion_source",Path(__file__).resolve().parent.parent/"computer-vision/experiment.py")
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)

def run(root,out):
    torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    x,y,xt,yt,hashes=source.data(root)
    tr,va=train_test_split(np.arange(len(y)),train_size=12000,test_size=3000,stratify=y,random_state=42)
    assert not set(tr)&set(va)
    train=source.tensor_set(x[tr],y[tr]);val=DataLoader(source.tensor_set(x[va],y[va]),batch_size=256)
    test=DataLoader(source.tensor_set(xt,yt),batch_size=256)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    results={};models={}
    for name,factory,teacher,epochs in [("cnn_teacher",source.CNN,None,6),("vit",VisionTransformer,None,6),("student_ce",Student,None,5),("student_kd",Student,"cnn_teacher",5)]:
        torch.manual_seed(42);m=factory()
        initial_hash=hashlib.sha256(b"".join(p.detach().numpy().tobytes() for p in m.parameters())).hexdigest()
        opt=torch.optim.AdamW(m.parameters(),lr=.001,weight_decay=.01)
        loader=DataLoader(train,batch_size=128,shuffle=True,generator=torch.Generator().manual_seed(42))
        hist=[];start=time.perf_counter()
        if teacher:
            t=models[teacher];t.eval()
            for p in t.parameters():p.requires_grad_(False)
        for epoch in range(1,epochs+1):
            m.train();total=0.
            for a,b in loader:
                opt.zero_grad();logits=m(a)
                if teacher:
                    with torch.no_grad():tl=t(a)
                    loss=distillation(logits,tl,b)
                else:loss=nn.functional.cross_entropy(logits,b)
                loss.backward();opt.step();total+=float(loss.detach())*len(a)
            v=source.evaluate(m,val)
            row=dict(epoch=epoch,train_objective=total/len(train),validation_accuracy=v["accuracy"],validation_macro_f1=v["macro_f1"])
            hist.append(row);print(json.dumps(dict(model=name,**row)),flush=True)
        seconds=time.perf_counter()-start
        models[name]=m.eval()
        path=out/(name+".pt");torch.save(m.state_dict(),path)
        results[name]=dict(parameters=sum(p.numel() for p in m.parameters()),initial_parameter_sha256=initial_hash,weights_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),history=hist,train_and_validation_seconds=seconds)
    assert results["student_ce"]["initial_parameter_sha256"]==results["student_kd"]["initial_parameter_sha256"]
    # All models frozen before scoring; no test-set selection.
    for name,m in models.items():results[name]["test"]=source.evaluate(m,test)
    report=dict(scope="Fixed subset Fashion-MNIST architecture and distillation experiment, not production or external validation",torch=torch.__version__,seed=42,sizes=[len(tr),len(va),len(yt)],data_sha256=hashes,split_sha256=hashlib.sha256(tr.astype("<i8").tobytes()+va.astype("<i8").tobytes()).hexdigest(),distillation=dict(alpha=.5,temperature=2.,teacher="cnn_teacher"),results=results)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",default="data");p.add_argument("--out",default="artifacts");a=p.parse_args();run(a.data,a.out)
