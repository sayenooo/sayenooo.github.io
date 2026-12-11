"""MovieLens 100K temporal ranking experiment. No user demographics are used."""
import argparse, hashlib, io, json, math, time, urllib.request, zipfile
from collections import defaultdict
from pathlib import Path
import numpy as np

URL = "https://files.grouplens.org/datasets/movielens/ml-100k.zip"
MD5 = "0e33842e24a9c977be4e0107933c0723"

def load_archive(path=None):
    if path:
        data = Path(path).read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=90) as response:
            data = response.read(15_000_001)
    if len(data)>15_000_000 or hashlib.md5(data).hexdigest()!=MD5:
        raise ValueError("Unexpected MovieLens archive checksum or size")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        raw=z.read("ml-100k/u.data")
    rows=[tuple(map(int,line.split())) for line in raw.decode("ascii").splitlines()]
    if (len(rows),len({r[0] for r in rows}),len({r[1] for r in rows}))!=(100000,943,1682):
        raise ValueError("Unexpected dataset dimensions")
    if len({(u,i) for u,i,_,_ in rows})!=len(rows) or any(not 1<=r<=5 for _,_,r,_ in rows):
        raise ValueError("Duplicate or invalid ratings")
    return rows,{"url":URL,"published_md5":MD5,"archive_sha256":hashlib.sha256(data).hexdigest(),"ratings_sha256":hashlib.sha256(raw).hexdigest()}

def temporal_split(rows,fraction=.8):
    if not 0<fraction<1 or len(rows)<2:
        raise ValueError("Invalid split")
    cutoff=sorted(r[3] for r in rows)[int(len(rows)*fraction)]
    train=[r for r in rows if r[3]<cutoff]
    test=[r for r in rows if r[3]>=cutoff]
    if not train or not test:
        raise ValueError("Empty temporal partition")
    return train,test,cutoff

def fit(train):
    users=sorted({r[0] for r in train})
    items=sorted({r[1] for r in train})
    um={u:j for j,u in enumerate(users)}
    im={i:j for j,i in enumerate(items)}
    ratings=np.zeros((len(users),len(items)),dtype=np.float64)
    for u,i,r,_ in train:
        ratings[um[u],im[i]]=r
    seen=ratings>0
    liked=(ratings>=4).astype(np.float64)
    popularity=liked.sum(axis=0)
    norms=np.sqrt(popularity)
    co=liked.T@liked
    denom=norms[:,None]*norms[None,:]
    sim=np.divide(co,denom,out=np.zeros_like(co),where=denom>0)
    np.fill_diagonal(sim,0)
    # Truncated SVD of binary positive feedback, not SGD or explicit rating regression.
    U,s,Vt=np.linalg.svd(liked,full_matrices=False)
    d=min(32,len(s))
    svd=(U[:,:d]*s[:d])@Vt[:d,:]
    return um,im,seen,liked,{"popularity":np.broadcast_to(popularity,liked.shape),"item_cf":liked@sim,"svd32":svd}

def topk(scores,seen,items,k=10):
    eligible=np.flatnonzero(~seen)
    ranked=sorted(eligible,key=lambda j:(-float(scores[j]),items[j]))[:k]
    return [items[j] for j in ranked]

def metrics(ranked,relevant,k=10):
    if not relevant:raise ValueError("Empty relevance set")
    ranked=list(dict.fromkeys(ranked))[:k]
    hits=[int(i in relevant) for i in ranked]
    dcg=sum(x/math.log2(j+2) for j,x in enumerate(hits))
    ideal=sum(1/math.log2(j+2) for j in range(min(k,len(relevant))))
    return {"precision":sum(hits)/k,"recall":sum(hits)/len(relevant),"ndcg":dcg/ideal,"hit":float(any(hits)),"mrr":1/(hits.index(1)+1) if any(hits) else 0.0}

def evaluate(rows):
    train,test,cutoff=temporal_split(rows)
    um,im,seen,liked,models=fit(train)
    items=sorted(im,key=im.get)
    targets=defaultdict(set)
    counts={"test_positive_events":0,"cold_user_positive_events":0,"cold_item_positive_events_warm_user":0,"seen_positive_events":0}
    for u,i,r,_ in test:
        if r<4:continue
        counts["test_positive_events"]+=1
        if u not in um:counts["cold_user_positive_events"]+=1
        elif i not in im:counts["cold_item_positive_events_warm_user"]+=1
        elif seen[um[u],im[i]]:counts["seen_positive_events"]+=1
        else:targets[u].add(i)
    if not targets:raise ValueError("No evaluable warm users")
    results={}
    per_user=[]
    for name,scores in models.items():
        totals=defaultdict(float); recommended=set()
        for u,relevant in sorted(targets.items()):
            rank=topk(scores[um[u]],seen[um[u]],items)
            assert not any(seen[um[u],im[i]] for i in rank)
            m=metrics(rank,relevant)
            for key,v in m.items():totals[key]+=v
            recommended.update(rank)
            per_user.append({"user_id":u,"method":name,"metrics":m})
        results[name]={key:val/len(targets) for key,val in totals.items()}
        results[name]["catalog_coverage"]=len(recommended)/len(items)
    return {"protocol":"global timestamp split, train strictly before cutoff; positive test ratings >=4; full warm catalog, exclude all train-seen items; macro over users with eligible positives","cutoff_epoch":cutoff,"train_events":len(train),"test_events":len(test),"train_users":len(um),"train_items":len(im),"evaluated_users":len(targets),"eligible_positive_events":sum(map(len,targets.values())),**counts,"k":10,"settings":{"train_fraction_target":.8,"svd_rank":32,"item_cf":"sum of binary-positive item cosine similarities","popularity":"positive training rating count"},"results":results,"per_user":per_user}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--archive")
    p.add_argument("--output",default="movielens-report.json")
    a=p.parse_args()
    start=time.perf_counter()
    rows,provenance=load_archive(a.archive)
    report={"dataset":"MovieLens 100K","provenance":provenance,**evaluate(rows),"wall_seconds":time.perf_counter()-start,"numpy_version":np.__version__}
    # Keep only aggregate metrics in the public artifact; no raw ratings or user identifiers.
    report.pop("per_user")
    Path(a.output).write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
