"""Compare explanation faithfulness using identical region deletion tests."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from sklearn.model_selection import train_test_split
from attribution import integrated_gradients,grad_cam,exact_group_shapley,group_scores,deletion,deletion_metrics,GROUPS
spec=importlib.util.spec_from_file_location("fashion_source",Path(__file__).resolve().parent.parent/"computer-vision/experiment.py")
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)

def run(root,out):
    torch.manual_seed(42);torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    x,y,_,_,hashes=source.data(root)
    tr,rest=train_test_split(np.arange(len(y)),train_size=12000,stratify=y,random_state=73)
    held,_=train_test_split(rest,train_size=120,stratify=y[rest],random_state=75)
    assert not set(tr)&set(held)
    m=source.CNN();opt=torch.optim.Adam(m.parameters(),lr=.001)
    loader=DataLoader(source.tensor_set(x[tr],y[tr]),batch_size=128,shuffle=True,generator=torch.Generator().manual_seed(42))
    for ep in range(1,7):
        m.train();total=0.
        for a,b in loader:
            opt.zero_grad();loss=nn.functional.cross_entropy(m(a),b);loss.backward();opt.step();total+=float(loss.detach())*len(b)
        print(json.dumps(dict(epoch=ep,loss=total/len(tr))),flush=True)
    m.eval();images=torch.from_numpy(x[held]).float()/255
    with torch.no_grad():
        logits=m(images);target=logits.argmax(1);diff=(logits-m(torch.zeros_like(images))).gather(1,target[:,None]).squeeze(1).double()
    ig=torch.cat([integrated_gradients(m,a,b) for a,b in zip(images.split(24),target.split(24))])
    cam=torch.cat([grad_cam(m,a,b,m.net[4]) for a,b in zip(images.split(24),target.split(24))])
    shap=exact_group_shapley(m,images,target)
    scores={"integrated_gradients":group_scores(ig),"grad_cam":group_scores(cam),"exact_group_shapley":shap}
    assert all(torch.isfinite(s).all() for s in scores.values())
    completeness={k:dict(mean_absolute_error=float((scores[k].sum(1)-diff).abs().mean()),max_absolute_error=float((scores[k].sum(1)-diff).abs().max())) for k in ("integrated_gradients","exact_group_shapley")}
    assert completeness["exact_group_shapley"]["max_absolute_error"]<1e-4
    curves={k:deletion(m,images,target,torch.argsort(s,dim=1,descending=True,stable=True)) for k,s in scores.items()}
    rng=np.random.default_rng(20261212)
    curves["random"]=np.mean([deletion(m,images,target,torch.tensor(np.stack([rng.permutation(GROUPS) for _ in held]))) for _ in range(8)],axis=0)
    results={k:{**deletion_metrics(v),"mean_logit_curve":v.mean(0).tolist()} for k,v in curves.items()}
    randomization=source.CNN().eval()
    # Model-parameter sanity check: same input and original target, random weights.
    random_ig=torch.cat([integrated_gradients(randomization,a,b) for a,b in zip(images.split(24),target.split(24))])
    original=group_scores(ig).double().numpy();other=group_scores(random_ig).double().numpy()
    from scipy.stats import spearmanr
    rho=[float(spearmanr(a,b).statistic) for a,b in zip(original,other) if np.ptp(a)>0 and np.ptp(b)>0]
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    p=out/"cnn.pt";torch.save(m.state_dict(),p)
    report=dict(scope="120 stratified Fashion-MNIST images unused by this fitted model, fixed predicted-logit attribution, artificial zero deletion; no causal or external validation",torch=torch.__version__,sizes=[len(tr),len(held)],accuracy=float((target==torch.tensor(y[held])).float().mean()),data_sha256=hashes,split_sha256=[hashlib.sha256(a.astype("<i8").tobytes()).hexdigest() for a in (tr,held)],weights_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),settings=dict(groups=GROUPS,ig_steps=32,random_orders=8,reference="zero pixels",target="original predicted logit"),completeness=completeness,results=results,randomized_model_ig=dict(n=len(rho),mean_spearman=float(np.mean(rho)) if rho else None))
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",default="data");p.add_argument("--out",default="artifacts");a=p.parse_args();run(a.data,a.out)
