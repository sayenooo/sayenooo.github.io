"""Validation-selected LoRA configurations and classical baseline on a fresh SST-2 subset."""
import gc,hashlib,json,random
from pathlib import Path
import numpy as np
import torch
from torch.nn import functional as F
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import confusion_matrix,accuracy_score,f1_score,log_loss
from transformers import AutoTokenizer,AutoModelForCausalLM
from peft import LoraConfig,get_peft_model,get_peft_model_state_dict,PeftModel
from huggingface_hub import hf_hub_download
import pyarrow.parquet as pq
from experiment import MODEL,MODEL_REV,DATA,DATA_REV,norm,sample,batch,logits

CONFIGS=[dict(name="qv_r8",rank=8,alpha=16,targets=["q_proj","v_proj"],lr=.0005),
         dict(name="attention_r16",rank=16,alpha=32,targets=["q_proj","k_proj","v_proj","o_proj"],lr=.0003)]
def partition(raw):
    old=sample(raw["validation"],256,44)
    old_keys={norm(r["sentence"]) for r in old}
    held=sample(raw["validation"],256,46,old_keys)
    blocked={norm(r["sentence"]) for r in raw["validation"]}
    train=sample(raw["train"],512,42,blocked)
    dev=sample(raw["train"],128,43,blocked|{norm(r["sentence"]) for r in train})
    sets=[{norm(r["sentence"]) for r in group} for group in (train,dev,held,old)]
    assert all(not sets[i]&sets[j] for i in range(4) for j in range(i))
    return train,dev,held,old

def score(y,p):
    pred=p.argmax(1)
    cm=confusion_matrix(y,pred,labels=[0,1])
    return dict(n=len(y),accuracy=float(accuracy_score(y,pred)),macro_f1=float(f1_score(y,pred,average="macro",labels=[0,1],zero_division=0)),cross_entropy=float(log_loss(y,p,labels=[0,1])),confusion_matrix=cm.tolist(),positive_recall=float(cm[1,1]/max(1,cm[1].sum())),negative_recall=float(cm[0,0]/max(1,cm[0].sum())))

@torch.inference_mode()
def probabilities(model,rows,tok,ids):
    model.eval();out=[]
    for i in range(0,len(rows),8):
        z,_=logits(model,batch(rows[i:i+8],tok),ids)
        out.append(z.double().softmax(-1).numpy())
    return np.concatenate(out)

def base_model():
    return AutoModelForCausalLM.from_pretrained(MODEL,revision=MODEL_REV,use_safetensors=True,trust_remote_code=False,dtype=torch.float32)

def labels(rows):return np.array([r["label"] for r in rows])
def text(rows):return [r["sentence"] for r in rows]
def key(m):return (m["macro_f1"],-m["cross_entropy"])
def run():
    torch.set_num_threads(2);torch.manual_seed(42)
    raw={};hashes={}
    for part in ("train","validation"):
        p=Path(hf_hub_download(DATA,f"data/{part}-00000-of-00001.parquet",repo_type="dataset",revision=DATA_REV))
        hashes[part]=hashlib.sha256(p.read_bytes()).hexdigest()
        raw[part]=pq.read_table(p).to_pylist()
    train,dev,held,old=partition(raw)
    del raw
    tok=AutoTokenizer.from_pretrained(MODEL,revision=MODEL_REV,trust_remote_code=False)
    tokens=[tok.encode(" A",add_special_tokens=False),tok.encode(" B",add_special_tokens=False)]
    assert all(len(t)==1 for t in tokens) and tokens[0]!=tokens[1]
    ids=[t[0] for t in tokens]
    out=Path("artifacts-v2");out.mkdir(exist_ok=True)
    yd=labels(dev);yt=labels(held);y=labels(train)
    # Select classical text baseline by dev macro F1 then cross-entropy.
    baselines=[]
    for c in (.1,1.,10.):
        clf=make_pipeline(TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True,min_df=1),LogisticRegression(C=c,max_iter=1000,random_state=42))
        clf.fit(text(train),y)
        baselines.append((c,clf,score(yd,clf.predict_proba(text(dev)))))
    best_c,clf,_=max(baselines,key=lambda a:(*key(a[2]),-a[0]))
    histories=[];best=None;selected=None
    for cfg in CONFIGS:
        torch.manual_seed(42)
        m=get_peft_model(base_model(),LoraConfig(r=cfg["rank"],lora_alpha=cfg["alpha"],lora_dropout=0.,target_modules=cfg["targets"],bias="none",task_type="CAUSAL_LM"))
        params=[p for n,p in m.named_parameters() if p.requires_grad and "lora_" in n]
        assert params and len(params)==sum(p.requires_grad for p in m.parameters())
        frozen=[(p,p._version) for p in m.parameters() if not p.requires_grad]
        opt=torch.optim.AdamW(params,lr=cfg["lr"])
        rng=random.Random(45);history=[]
        total=sum(p.numel() for p in m.parameters());active=sum(p.numel() for p in params)
        for epoch in range(1,4):
            order=list(train);rng.shuffle(order);m.train();loss_sum=0.
            for i in range(0,len(order),8):
                z,target=logits(m,batch(order[i:i+8],tok),ids)
                loss=F.cross_entropy(z,target);opt.zero_grad();loss.backward()
                torch.nn.utils.clip_grad_norm_(params,1.);opt.step();loss_sum+=float(loss.detach())*len(target)
            metric=score(yd,probabilities(m,dev,tok,ids))
            row=dict(epoch=epoch,train_loss=loss_sum/len(train),**metric)
            history.append(row);print(json.dumps(dict(config=cfg["name"],**row)),flush=True)
            assert all(p._version==v for p,v in frozen)
            if best is None or key(metric)>best:
                best=key(metric);selected=dict(config=cfg,epoch=epoch,trainable_parameters=active,total_parameters=total,dev=metric)
                m.save_pretrained(out/"selected-adapter",safe_serialization=True)
        histories.append(dict(config=cfg,trainable_parameters=active,total_parameters=total,history=history))
        del opt,params,frozen,m
        gc.collect()
    # The previously scored v1 validation examples are excluded from final v2 scoring.
    # All selection decisions fixed before scoring this new subset.
    m=PeftModel.from_pretrained(base_model(),out/"selected-adapter",is_trainable=False)
    with m.disable_adapter():base=probabilities(m,held,tok,ids)
    adapted=probabilities(m,held,tok,ids)
    classical=clf.predict_proba(text(held))
    methods={"base":base,"selected_lora":adapted,"tfidf_logistic":classical}
    results={k:score(yt,p) for k,p in methods.items()}
    delta=(adapted.argmax(1)==yt).astype(float)-(base.argmax(1)==yt).astype(float)
    rng=np.random.default_rng(42)
    interval=np.quantile(delta[rng.integers(0,len(delta),(2000,len(delta)))].mean(1),[.025,.975]).tolist()
    report=dict(scope="Fresh balanced 256-example SST-2 validation subset excluding normalized v1 scored examples; no external or pretraining independence claim",model=MODEL,model_revision=MODEL_REV,dataset=DATA,dataset_revision=DATA_REV,parquet_sha256=hashes,split_sizes=[len(train),len(dev),len(held)],split_ids=[[r["idx"] for r in a] for a in (train,dev,held)],v1_held_ids=[r["idx"] for r in old],normalized_v1_exclusion=True,seed=42,selection="dev macro F1 then lower cross entropy, earlier candidate on exact tie",selected=selected,config_histories=histories,tfidf_selected_C=best_c,tfidf_dev=[dict(C=c,**s) for c,_,s in baselines],results=results,paired_lora_minus_base_accuracy=dict(mean=float(delta.mean()),bootstrap95=interval),cases=[dict(id=r["idx"],label=int(yt[i]),predictions={k:int(p[i].argmax()) for k,p in methods.items()}) for i,r in enumerate(held)],torch=torch.__version__)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("cases","split_ids","v1_held_ids")}),flush=True)
if __name__=="__main__":run()
