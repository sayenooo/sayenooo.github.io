"""Fixed, CPU-budget LoRA adaptation of a pretrained causal LM for SST-2."""
import hashlib, json, random, re
from pathlib import Path
import torch
from torch.nn import functional as F
from huggingface_hub import hf_hub_download
import pyarrow.parquet as pq
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model, get_peft_model_state_dict, set_peft_model_state_dict

MODEL="HuggingFaceTB/SmolLM2-135M"
MODEL_REV="93efa2f097d58c2a74874c7e644dbc9b0cee75a2"
DATA="stanfordnlp/sst2"
DATA_REV="8d51e7e4887a4caaa95b3fbebbf53c0490b58bbb"
SEED=42
def norm(s): return " ".join(s.lower().split())
def sample(rows,n,seed,excluded=()):
    rng=random.Random(seed)
    blocked=set(excluded); selected=[]
    for label in (0,1):
        pool=[r for r in rows if r["label"]==label]
        rng.shuffle(pool); out=[]
        for r in pool:
            key=norm(r["sentence"])
            if key in blocked: continue
            out.append(r); blocked.add(key)
            if len(out)==n//2: break
        if len(out)!=n//2: raise ValueError("insufficient unique examples")
        selected.extend(out)
    rng.shuffle(selected); return selected

def splits():
    raw={}
    hashes={}
    for part in ("train","validation"):
        p=Path(hf_hub_download(DATA,f"data/{part}-00000-of-00001.parquet",repo_type="dataset",revision=DATA_REV))
        hashes[part]=hashlib.sha256(p.read_bytes()).hexdigest()
        raw[part]=pq.read_table(p).to_pylist()
    held=sample(raw["validation"],256,44)
    blocked={norm(r["sentence"]) for r in raw["validation"]}
    train=sample(raw["train"],256,42,blocked)
    dev=sample(raw["train"],64,43,blocked|{norm(r["sentence"]) for r in train})
    assert not ({norm(r["sentence"]) for r in train}&{norm(r["sentence"]) for r in dev+held})
    return train,dev,held,hashes

def batch(rows,tok):
    ids=[]
    prefix=tok.encode("Classify movie review sentiment. A = negative. B = positive. Review: ",add_special_tokens=False)
    suffix=tok.encode("\nSentiment:",add_special_tokens=False)
    room=96-len(prefix)-len(suffix)
    assert room>0
    for r in rows:
        ids.append(prefix+tok.encode(r["sentence"],add_special_tokens=False)[:room]+suffix)
    m=max(map(len,ids)); pad=tok.eos_token_id
    x=torch.tensor([i+[pad]*(m-len(i)) for i in ids])
    mask=torch.tensor([[1]*len(i)+[0]*(m-len(i)) for i in ids])
    return x,mask,torch.tensor([r["label"] for r in rows])

def logits(model,b,label_ids):
    x,mask,y=b
    o=model(input_ids=x,attention_mask=mask,use_cache=False).logits
    return o[torch.arange(len(y)),mask.sum(1)-1][:,label_ids],y

@torch.no_grad()
def evaluate(model,rows,tok,label_ids):
    model.eval(); preds=[]; truth=[]; loss=0.
    for i in range(0,len(rows),8):
        z,y=logits(model,batch(rows[i:i+8],tok),label_ids)
        loss+=float(F.cross_entropy(z,y,reduction="sum"))
        preds+=z.argmax(1).tolist();truth+=y.tolist()
    cm=[[sum(t==a and p==b for t,p in zip(truth,preds)) for b in range(2)] for a in range(2)]
    f1=[2*cm[k][k]/max(1,sum(cm[k])+sum(row[k] for row in cm)) for k in range(2)]
    return dict(n=len(rows),accuracy=sum(p==t for p,t in zip(preds,truth))/len(rows),macro_f1=sum(f1)/2,cross_entropy=loss/len(rows),confusion_matrix=cm)

def main():
    torch.manual_seed(SEED);torch.set_num_threads(2)
    train,dev,held,hashes=splits()
    tok=AutoTokenizer.from_pretrained(MODEL,revision=MODEL_REV,trust_remote_code=False)
    labels=[tok.encode(" A",add_special_tokens=False),tok.encode(" B",add_special_tokens=False)]
    assert all(len(a)==1 for a in labels) and labels[0]!=labels[1],labels
    label_ids=[a[0] for a in labels]
    base=AutoModelForCausalLM.from_pretrained(MODEL,revision=MODEL_REV,use_safetensors=True,trust_remote_code=False,dtype=torch.float32)
    model=get_peft_model(base,LoraConfig(r=8,lora_alpha=16,lora_dropout=0.,target_modules=["q_proj","v_proj"],bias="none",task_type="CAUSAL_LM"))
    params=[(n,p) for n,p in model.named_parameters() if p.requires_grad]
    assert params and all("lora_" in n for n,p in params)
    total=sum(p.numel() for p in model.parameters());trainable=sum(p.numel() for n,p in params)
    # Freeze base parameters; verify their version counters unchanged by optimizer.
    frozen=[(p,p._version) for p in model.parameters() if not p.requires_grad]
    with model.disable_adapter():
        before=evaluate(model,dev,tok,label_ids)
    initial=evaluate(model,dev,tok,label_ids)
    assert abs(before["cross_entropy"]-initial["cross_entropy"])<1e-5
    opt=torch.optim.AdamW([p for n,p in params],lr=.0005)
    rng=random.Random(45);best=float("inf");history=[]
    for ep in range(1,3):
        order=list(train);rng.shuffle(order);model.train()
        for i in range(0,len(order),8):
            z,y=logits(model,batch(order[i:i+8],tok),label_ids)
            loss=F.cross_entropy(z,y);opt.zero_grad();loss.backward()
            torch.nn.utils.clip_grad_norm_([p for n,p in params],1.)
            opt.step()
        m=evaluate(model,dev,tok,label_ids); history.append(dict(epoch=ep,**m));print(json.dumps(history[-1]),flush=True)
        if m["cross_entropy"]<best:
            best=m["cross_entropy"];selected=ep
            state={k:v.detach().cpu().clone() for k,v in get_peft_model_state_dict(model).items()}
    set_peft_model_state_dict(model,state)
    assert all(p._version==version for p,version in frozen)
    # Held-out official validation subset touched for scoring only after selection.
    with model.disable_adapter(): baseline=evaluate(model,held,tok,label_ids)
    adapted=evaluate(model,held,tok,label_ids)
    out=Path("artifacts");out.mkdir(exist_ok=True)
    model.save_pretrained(out/"adapter",safe_serialization=True)
    report=dict(scope="Balanced fixed subset of official SST-2 validation, constrained two-label scoring, not instruction tuning or benchmark leaderboard",model=MODEL,model_revision=MODEL_REV,dataset=DATA,dataset_revision=DATA_REV,parquet_sha256=hashes,split_sizes=[len(train),len(dev),len(held)],split_ids=[[r["idx"] for r in a] for a in (train,dev,held)],seed=SEED,label_token_ids=label_ids,total_parameters=total,trainable_parameters=trainable,trainable_fraction=trainable/total,base_frozen_version_check=True,selected_epoch=selected,majority_accuracy=.5,base=baseline,adapted=adapted,history=history,torch=torch.__version__)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="split_ids"}),flush=True)
if __name__=="__main__": main()
