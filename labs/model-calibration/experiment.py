"""Post-hoc temperature scaling under clean and fixed corrupted inputs."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from sklearn.model_selection import train_test_split
from metrics import fit_temperature,summarize,choose_threshold,selective,corrupt

spec=importlib.util.spec_from_file_location("fashion_source",Path(__file__).resolve().parent.parent/"computer-vision/experiment.py")
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)

def partition(y):
    tr,cal=train_test_split(np.arange(len(y)),train_size=12000,test_size=3000,stratify=y,random_state=73)
    rest=np.setdiff1d(np.arange(len(y)),np.r_[tr,cal])
    held,_=train_test_split(rest,train_size=3000,stratify=y[rest],random_state=74)
    assert len(set(np.r_[tr,cal,held]))==18000
    return tr,cal,held

@torch.inference_mode()
def infer(model,x):
    model.eval()
    return torch.cat([model(a) for a in torch.from_numpy(np.ascontiguousarray(x)).split(256)]).numpy()

def run(root,out):
    torch.manual_seed(42);torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    x,y,_,_,hashes=source.data(root)
    tr,cal,held=partition(y)
    m=source.CNN();opt=torch.optim.Adam(m.parameters(),lr=.001)
    loader=DataLoader(source.tensor_set(x[tr],y[tr]),batch_size=128,shuffle=True,generator=torch.Generator().manual_seed(42))
    for epoch in range(1,7):
        m.train();total=0.
        for a,b in loader:
            opt.zero_grad();loss=nn.functional.cross_entropy(m(a),b);loss.backward();opt.step()
            total+=float(loss.detach())*len(b)
        print(json.dumps(dict(epoch=epoch,train_loss=total/len(tr))),flush=True)
    # Freeze training before using calibration labels.
    z=infer(m,x[cal].astype(np.float32)/255)
    t=fit_temperature(z,y[cal])
    thresholds={name:choose_threshold(z,temp,.8) for name,temp in (("raw",1.),("scaled",t))}
    calibration={name:dict(metrics=summarize(z,y[cal],temp),selective=selective(z,y[cal],temp,thresholds[name])) for name,temp in (("raw",1.),("scaled",t))}
    results={}
    test=x[held].astype(np.float32)/255
    for mode in ("clean","shift","dim","noise"):
        z=infer(m,corrupt(test,mode))
        r={name:dict(metrics=summarize(z,y[held],temp),selective=selective(z,y[held],temp,thresholds[name])) for name,temp in (("raw",1.),("scaled",t))}
        assert r["raw"]["metrics"]["accuracy"]==r["scaled"]["metrics"]["accuracy"]
        results[mode]=r
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    p=out/"cnn.pt";torch.save(m.state_dict(),p)
    report=dict(scope="Fashion-MNIST disjoint train/calibration/holdout within official training partition; synthetic corruption sensitivity, not external validation",torch=torch.__version__,seed=42,sizes=[len(tr),len(cal),len(held)],split_sha256=[hashlib.sha256(a.astype("<i8").tobytes()).hexdigest() for a in (tr,cal,held)],data_sha256=hashes,weights_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),temperature=t,settings=dict(epochs=6,bins=15,calibration_target_coverage=.8,shift_right_pixels=3,dim_factor=.5,noise_sd=.15,noise_seed=20261212),calibration=calibration,results=results)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    # Full reliability bins are retained in the artifact.
    print(json.dumps({**report,"calibration":{k:{**v,"metrics":{a:b for a,b in v["metrics"].items() if a!="bins"}} for k,v in calibration.items()},"results":{k:{name:{**v,"metrics":{a:b for a,b in v["metrics"].items() if a!="bins"}} for name,v in r.items()} for k,r in results.items()}}),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",default="data");p.add_argument("--out",default="artifacts");a=p.parse_args();run(a.data,a.out)
