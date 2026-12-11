"""Frozen SST-2 adapter evaluation on separately sourced IMDb reviews."""
import hashlib,io,json,os,zipfile
from pathlib import Path
import numpy as np
import torch
import requests
import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download
from transformers import AutoTokenizer
from peft import PeftModel
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from optimize import partition,score,probabilities,base_model,labels,text
from experiment import MODEL,MODEL_REV,DATA,DATA_REV,norm,sample

ARTIFACT=16557184999
DIGEST="21e26974f68ac1e06105d4c9e037529a686c096c72b94efa101aa8924d291628"
IMDB="stanfordnlp/imdb"
REV="610bdae015434d0a02e81468da0abb51c2164bc8"
def sha(b):return hashlib.sha256(b).hexdigest()

def retrieve(root):
    token=os.environ["GITHUB_TOKEN"]
    url=f"https://api.github.com/repos/sayenooo/sayenooo.github.io/actions/artifacts/{ARTIFACT}/zip"
    r=requests.get(url,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json"},timeout=90)
    r.raise_for_status()
    blob=r.content
    if len(blob)>20_000_000 or sha(blob)!=DIGEST:raise ValueError("artifact archive digest mismatch")
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        names=z.namelist()
        for filename in ("report.json","selected-adapter/adapter_config.json","selected-adapter/adapter_model.safetensors"):
            matches=[n for n in names if n==filename or n.endswith("/"+filename)]
            if len(matches)!=1 or z.getinfo(matches[0]).file_size>20_000_000:raise ValueError("artifact layout mismatch: "+filename)
            p=root/filename;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(matches[0]))
    report=json.loads((root/"report.json").read_text())
    assert report["model_revision"]==MODEL_REV and report["dataset_revision"]==DATA_REV
    assert report["selected"]["config"]["name"]=="attention_r16" and report["selected"]["epoch"]==3
    assert report["results"]["selected_lora"]["accuracy"]==.8671875
    config=json.loads((root/"selected-adapter/adapter_config.json").read_text())
    assert config["base_model_name_or_path"]==MODEL and config["r"]==16 and config["lora_alpha"]==32
    return report

def external_sample(rows,blocked):
    items=[dict(idx=i,sentence=r["text"],label=r["label"]) for i,r in enumerate(rows)]
    assert len(items)==25000 and set(r["label"] for r in items)=={0,1}
    return sample(items,256,20261212,blocked)

def run():
    torch.manual_seed(42);torch.set_num_threads(2)
    root=Path("external-source");root.mkdir(exist_ok=True)
    prior=retrieve(root)
    # Reconstruct the source-only classical baseline with its recorded hyperparameter.
    raw={}
    for part in ("train","validation"):
        p=Path(hf_hub_download(DATA,f"data/{part}-00000-of-00001.parquet",repo_type="dataset",revision=DATA_REV))
        assert sha(p.read_bytes())==prior["parquet_sha256"][part]
        raw[part]=pq.read_table(p).to_pylist()
    train,dev,held,old=partition(raw)
    assert [[r["idx"] for r in a] for a in (train,dev,held)]==prior["split_ids"]
    clf=make_pipeline(TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True,min_df=1),LogisticRegression(C=prior["tfidf_selected_C"],max_iter=1000,random_state=42))
    clf.fit(text(train),labels(train))
    blocked={norm(r["sentence"]) for rows in raw.values() for r in rows}
    p=Path(hf_hub_download(IMDB,"plain_text/test-00000-of-00001.parquet",repo_type="dataset",revision=REV))
    cohort=external_sample(pq.read_table(p).to_pylist(),blocked)
    tok=AutoTokenizer.from_pretrained(MODEL,revision=MODEL_REV,trust_remote_code=False)
    ids=[tok.encode(v,add_special_tokens=False) for v in (" A"," B")]
    assert all(len(v)==1 for v in ids) and ids[0]!=ids[1]
    m=PeftModel.from_pretrained(base_model(),root/"selected-adapter",is_trainable=False)
    with m.disable_adapter():base=probabilities(m,cohort,tok,[v[0] for v in ids])
    adapted=probabilities(m,cohort,tok,[v[0] for v in ids])
    classical=clf.predict_proba(text(cohort))
    y=labels(cohort)
    methods={"base":base,"frozen_lora":adapted,"source_tfidf":classical}
    results={k:score(y,v) for k,v in methods.items()}
    delta=(adapted.argmax(1)==y).astype(float)-(base.argmax(1)==y).astype(float)
    rng=np.random.default_rng(42)
    ci=np.quantile(delta[rng.integers(0,len(delta),(2000,len(delta)))].mean(1),[.025,.975]).tolist()
    room=96-len(tok.encode("Classify movie review sentiment. A = negative. B = positive. Review: ",add_special_tokens=False))-len(tok.encode("\nSentiment:",add_special_tokens=False))
    lengths=[len(tok.encode(r["sentence"],add_special_tokens=False)) for r in cohort]
    report=dict(scope="Frozen SST-2 model on balanced IMDb test subset; external dataset transfer, not proof of pretraining or substring independence",source_run=48847872585,source_artifact=ARTIFACT,archive_sha256=DIGEST,adapter_sha256=sha((root/"selected-adapter/adapter_model.safetensors").read_bytes()),model=MODEL,model_revision=MODEL_REV,dataset=IMDB,dataset_revision=REV,parquet_sha256=sha(p.read_bytes()),source_dataset_revision=DATA_REV,source_tfidf_C=prior["tfidf_selected_C"],n=len(cohort),seed=20261212,exact_normalized_full_text_exclusion=True,review_token_budget=room,truncated_reviews=sum(n>room for n in lengths),results=results,paired_lora_minus_base=dict(mean=float(delta.mean()),bootstrap95=ci),cases=[dict(row_index=r["idx"],label=int(y[i]),predictions={k:int(v[i].argmax()) for k,v in methods.items()}) for i,r in enumerate(cohort)])
    out=Path("external-results");out.mkdir(exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="cases"}),flush=True)
if __name__=="__main__":run()
