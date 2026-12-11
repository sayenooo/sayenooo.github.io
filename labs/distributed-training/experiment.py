"""Equal-global-batch CPU DDP parity, not a GPU scaling benchmark."""
import argparse, hashlib, json, os, tempfile, time
from pathlib import Path
import torch
from torch import nn
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
import torch.multiprocessing as mp
from torch.utils.data import DistributedSampler, TensorDataset, DataLoader
from datetime import timedelta

N=1024
GLOBAL=64
EPOCHS=4
SEED=42
def data():
    g=torch.Generator().manual_seed(20261212)
    x=torch.randn(N+256,24,generator=g)
    w=torch.randn(24,4,generator=g)
    y=(x@w+.15*torch.randn(N+256,4,generator=g)).argmax(1)
    return TensorDataset(x[:N],y[:N]),TensorDataset(x[N:],y[N:])
def model():
    torch.manual_seed(SEED)
    return nn.Sequential(nn.Linear(24,64),nn.ReLU(),nn.Linear(64,4))
def init():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
def sequence(ds,epoch):
    s=DistributedSampler(ds,num_replicas=1,rank=0,shuffle=True,seed=SEED,drop_last=True)
    s.set_epoch(epoch)
    return list(s)
@torch.no_grad()
def accuracy(m,ds):
    x,y=ds.tensors
    return float((m(x).argmax(1)==y).double().mean())
def fit(m,ds,rank,world):
    sampler=DistributedSampler(ds,num_replicas=world,rank=rank,shuffle=True,seed=SEED,drop_last=True)
    loader=DataLoader(ds,batch_size=GLOBAL//world,sampler=sampler,drop_last=True)
    opt=torch.optim.SGD(m.parameters(),lr=.08,momentum=.9)
    history=[];traces=[]
    start=time.perf_counter()
    for e in range(EPOCHS):
        sampler.set_epoch(e)
        traces.append(list(sampler))
        total=torch.tensor([0.,0.],dtype=torch.float64)
        for x,y in loader:
            opt.zero_grad()
            loss=nn.functional.cross_entropy(m(x),y)
            loss.backward();opt.step()
            total[0]+=float(loss.detach())*len(y);total[1]+=len(y)
        if world>1:dist.all_reduce(total)
        history.append(float(total[0]/total[1]))
    return history,traces,time.perf_counter()-start
def worker(rank,world,uri,out):
    init()
    dist.init_process_group("gloo",init_method=uri,rank=rank,world_size=world,timeout=timedelta(seconds=60))
    try:
        ds,test=data();m=DDP(model())
        dist.barrier()
        history,traces,seconds=fit(m,ds,rank,world)
        states=[None]*world;dist.all_gather_object(states,{k:v.detach().clone() for k,v in m.module.state_dict().items()})
        all_traces=[None]*world;dist.all_gather_object(all_traces,traces)
        times=[None]*world;dist.all_gather_object(times,seconds)
        if rank==0:
            for e in range(EPOCHS):
                interleaved=[i for group in zip(*(t[e] for t in all_traces)) for i in group]
                assert interleaved==sequence(ds,e)
            assert all(torch.equal(states[0][k],s[k]) for s in states for k in s)
            torch.save({"state":states[0],"history":history,"accuracy":accuracy(m.module,test),"seconds":max(times),"rank_state_exact":True,"sampler_coverage_exact":True},out)
    finally:dist.destroy_process_group()
def run(out):
    init();ds,test=data();m=model()
    history,_,seconds=fit(m,ds,0,1)
    single=m.state_dict()
    with tempfile.TemporaryDirectory() as tmp:
        path=str(Path(tmp)/"result.pt")
        uri=(Path(tmp)/"rendezvous").as_uri()
        mp.spawn(worker,args=(2,uri,path),nprocs=2,join=True)
        two=torch.load(path,weights_only=True)
    diff=max(float((v-two["state"][k]).abs().max()) for k,v in single.items())
    lossdiff=max(abs(a-b) for a,b in zip(history,two["history"]))
    assert diff<1e-5 and lossdiff<1e-5,(diff,lossdiff)
    report=dict(scope="Single-host CPU Gloo DDP numerical parity on synthetic classification; not GPU scaling",torch=torch.__version__,world_sizes=[1,2],global_batch=GLOBAL,local_batches=[64,32],epochs=EPOCHS,train=N,test=256,steps_per_epoch=N//GLOBAL,rank_state_exact=two["rank_state_exact"],sampler_coverage_exact=two["sampler_coverage_exact"],max_parameter_difference=diff,max_epoch_loss_difference=lossdiff,single=dict(loss=history,accuracy=accuracy(m,test),seconds=seconds),ddp=dict(loss=two["history"],accuracy=two["accuracy"],seconds=two["seconds"]),threads_per_process=1)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",default="artifacts");run(p.parse_args().out)
