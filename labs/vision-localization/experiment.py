import argparse,hashlib,json
from pathlib import Path
import torch
from torch.utils.data import DataLoader
from data import datasets
from model import Detector,loss
from metrics import canonical,iou,average_precision

@torch.no_grad()
def evaluate(model,ds):
    model.eval();pred=[];truth=[];correct=total=0;overlap=0.;inter=union=denom=0;offset=0
    for x,m,o,c,b in DataLoader(ds,batch_size=32):
        oo,cc,bb,ss=model(x);prob=cc.softmax(-1);confidence,labels=prob.max(-1)
        scores=confidence*oo.sigmoid();seg=ss.sigmoid()>=.5;target=m.bool()
        inter+=int((seg&target).sum());union+=int((seg|target).sum());denom+=int(seg.sum()+target.sum())
        for i in range(len(x)):
            for cell in range(4):
                p=canonical(bb[i,cell],cell);label=int(labels[i,cell])
                pred.append((float(scores[i,cell]),offset+i,label,p))
                if o[i,cell]:
                    t=canonical(b[i,cell],cell);true=int(c[i,cell]);truth.append((offset+i,true,t))
                    correct+=int(label==true);total+=1;overlap+=iou(p,t)
        offset+=len(x)
    return dict(images=len(ds),objects=total,map50=average_precision(pred,truth,.5),map75=average_precision(pred,truth,.75),occupied_cell_class_accuracy=correct/total,occupied_cell_box_iou=overlap/total,mask_iou=inter/union,mask_dice=2*inter/denom)

def run(root,out):
    torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    (train,val,test),provenance=datasets(root)
    out=Path(out);out.mkdir(parents=True,exist_ok=True);results={}
    for name,skip in [("plain",False),("skip",True)]:
        torch.manual_seed(42);model=Detector(skip)
        loader=DataLoader(train,batch_size=32,shuffle=True,generator=torch.Generator().manual_seed(42))
        opt=torch.optim.AdamW(model.parameters(),lr=.001);history=[]
        for epoch in range(1,7):
            model.train();total=0.
            for x,m,o,c,b in loader:
                opt.zero_grad();l=loss(model(x),m,o,c,b);l.backward();opt.step();total+=float(l.detach())*len(x)
            row=dict(epoch=epoch,train_loss=total/len(train),**evaluate(model,val));history.append(row);print(json.dumps(dict(model=name,**row)),flush=True)
        # Same fixed final epoch for both models; no test-based selection.
        p=out/(name+".pt");torch.save(model.state_dict(),p)
        results[name]=dict(parameters=sum(p.numel() for p in model.parameters()),history=history,test=evaluate(model,test),weights_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    report=dict(scope="Synthetic multi-object scenes from disjoint Fashion-MNIST source images, not natural-scene detection",torch=torch.__version__,sizes=[len(train),len(val),len(test)],epochs=6,seed=42,provenance=provenance,results=results)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",default="data");p.add_argument("--out",default="artifacts");a=p.parse_args();run(a.data,a.out)
