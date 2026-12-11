import argparse, hashlib, json, math
from pathlib import Path
import torch
from torch.nn import functional as F
from model import GPT, VOCAB, CONTEXT, generate
from corpus import load,split,REVISION,BLOB

def windows(x):
    n=(len(x)-1)//CONTEXT
    if n<1: raise ValueError("partition too small")
    return x[:n*CONTEXT+1].unfold(0,CONTEXT+1,CONTEXT)

@torch.no_grad()
def evaluate(model,tokens,bigram=None):
    if model is not None: model.eval()
    loss=correct=n=0
    for b in windows(tokens).split(64):
        x,y=b[:,:-1],b[:,1:]
        logits=bigram[x] if model is None else model(x)
        loss+=float(F.cross_entropy(logits.reshape(-1,VOCAB),y.reshape(-1),reduction="sum"))
        correct+=int((logits.argmax(-1)==y).sum())
        n+=y.numel()
    ce=loss/n
    return dict(target_bytes=n,cross_entropy_nats=ce,perplexity_per_byte=math.exp(ce),bits_per_byte=ce/math.log(2),accuracy=correct/n)

def run(args):
    torch.manual_seed(42); torch.set_num_threads(2); torch.use_deterministic_algorithms(True)
    data=load(args.corpus); raw=split(data)
    train,val,test=(torch.tensor(list(s),dtype=torch.long) for s in raw)
    counts=torch.bincount(train[:-1]*VOCAB+train[1:],minlength=VOCAB**2).reshape(VOCAB,VOCAB).double()+.1
    bigram=(counts/counts.sum(1,keepdim=True)).log().float()
    model=GPT(); opt=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.01)
    rng=torch.Generator().manual_seed(43); offsets=torch.arange(CONTEXT+1)
    history=[]; best=float("inf")
    for step in range(1,args.steps+1):
        model.train()
        b=train[torch.randint(len(train)-CONTEXT,(32,),generator=rng)[:,None]+offsets]
        opt.zero_grad()
        loss=F.cross_entropy(model(b[:,:-1]).reshape(-1,VOCAB),b[:,1:].reshape(-1))
        loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(),1.); opt.step()
        if step%200==0 or step==args.steps:
            r=dict(step=step,last_train_batch_loss=float(loss.detach()),**evaluate(model,val))
            history.append(r); print(json.dumps(r),flush=True)
            if r["cross_entropy_nats"]<best:
                best=r["cross_entropy_nats"]; chosen=step
                state={k:v.detach().clone() for k,v in model.state_dict().items()}
    model.load_state_dict(state)
    report=dict(scope="Within-corpus byte prediction, not independent external validation",torch=torch.__version__,seed=42,corpus_revision=REVISION,git_blob_sha=BLOB,corpus_sha256=hashlib.sha256(data).hexdigest(),split_bytes=[len(s) for s in raw],split_sha256=[hashlib.sha256(s).hexdigest() for s in raw],context_bytes=CONTEXT,parameters=sum(p.numel() for p in model.parameters()),steps=args.steps,batch_size=32,selected_step=chosen,selection="validation cross entropy",bigram_test=evaluate(None,test,bigram),gpt_test=evaluate(model,test),history=history)
    report["generation_settings"]=dict(prompt="ROMEO:\n",new_bytes=160,temperature=.8,top_k=20,seed=123)
    report["generation_sample"]=generate(model,**report["generation_settings"])
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    torch.save(state,out/"gpt.pt")
    report["weights_sha256"]=hashlib.sha256((out/"gpt.pt").read_bytes()).hexdigest()
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--corpus",default="data/input.txt"); p.add_argument("--output",default="artifacts")
    p.add_argument("--steps",type=int,default=600)
    args=p.parse_args()
    if not 1<=args.steps<=10000:p.error("invalid steps")
    run(args)
