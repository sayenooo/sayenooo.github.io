"""Controlled data interventions on sklearn digits, paired across five seeds."""
import argparse,hashlib,json,statistics
from pathlib import Path
import numpy as np
import sklearn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,f1_score,recall_score,confusion_matrix

SEEDS=(42,43,44,45,46)
MODES=("small_clean","balanced_clean","imbalanced","imbalanced_weighted","noisy_labels","oracle_half_repair")
def split(y):
    a,b=train_test_split(np.arange(len(y)),test_size=.3,stratify=y,random_state=20261212)
    assert not set(a)&set(b)
    return a,b

def design(y,pool,seed):
    rng=np.random.default_rng(seed)
    groups=[rng.permutation(pool[y[pool]==c]) for c in range(10)]
    if min(map(len,groups))<100:raise ValueError("insufficient class pool")
    small=np.concatenate([a[:20] for a in groups])
    clean=np.concatenate([a[:60] for a in groups])
    # Equal sample budget with a 5:1 class ratio. Minority classes fixed 0..4.
    imbalanced=np.concatenate([a[:20 if c<5 else 100] for c,a in enumerate(groups)])
    original=y[clean].copy()
    noisy=original.copy()
    # Uniform 20% corruption per class; alternative label never equals original.
    flipped=np.concatenate([rng.choice(np.arange(c*60,(c+1)*60),12,replace=False) for c in range(10)])
    noisy[flipped]=(noisy[flipped]+rng.integers(1,10,size=len(flipped)))%10
    repaired=noisy.copy()
    # Idealized oracle: correct half of known corrupted labels in each class.
    correction=np.concatenate([rng.choice(flipped[c*12:(c+1)*12],6,replace=False) for c in range(10)])
    repaired[correction]=original[correction]
    return {"small_clean":(small,y[small],None),"balanced_clean":(clean,original,None),
            "imbalanced":(imbalanced,y[imbalanced],None),"imbalanced_weighted":(imbalanced,y[imbalanced],"balanced"),
            "noisy_labels":(clean,noisy,None),"oracle_half_repair":(clean,repaired,None)}

def score(y,p):
    recall=recall_score(y,p,labels=np.arange(10),average=None,zero_division=0)
    return dict(accuracy=float(accuracy_score(y,p)),macro_f1=float(f1_score(y,p,labels=np.arange(10),average="macro",zero_division=0)),
                minority_recall=float(recall[:5].mean()),majority_recall=float(recall[5:].mean()),per_class_recall=recall.tolist(),confusion_matrix=confusion_matrix(y,p,labels=np.arange(10)).tolist())

def digest(a):
    return hashlib.sha256(np.asarray(a,dtype="<i8").tobytes()).hexdigest()

def aggregate(values):
    return dict(mean=statistics.mean(values),sample_sd=statistics.stdev(values),values=values)

def run(out):
    x,y=load_digits(return_X_y=True)
    assert x.shape==(1797,64)
    pool,test=split(y);rows=[]
    for seed in SEEDS:
        modes=design(y,pool,seed)
        row={}
        for name,(ids,labels,weights) in modes.items():
            assert len(set(ids))==len(ids) and not set(ids)&set(test)
            # Fit preprocessing on the chosen training examples only.
            clf=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000,class_weight=weights,random_state=seed))
            clf.fit(x[ids],labels)
            r=score(y[test],clf.predict(x[test]))
            row[name]=dict(**r,n_train=len(ids),label_errors=int((labels!=y[ids]).sum()),true_counts=np.bincount(y[ids],minlength=10).tolist(),observed_counts=np.bincount(labels,minlength=10).tolist(),train_index_sha256=digest(ids),label_sha256=digest(labels))
        rows.append(dict(seed=seed,results=row))
        print(json.dumps(dict(seed=seed,macro_f1={k:v["macro_f1"] for k,v in row.items()})),flush=True)
    metrics=("accuracy","macro_f1","minority_recall","majority_recall")
    results={name:{m:aggregate([r["results"][name][m] for r in rows]) for m in metrics} for name in MODES}
    contrasts=[("balanced_clean","small_clean"),("imbalanced","balanced_clean"),("imbalanced_weighted","imbalanced"),("noisy_labels","balanced_clean"),("oracle_half_repair","noisy_labels")]
    paired={a+"_minus_"+b:{m:aggregate([r["results"][a][m]-r["results"][b][m] for r in rows]) for m in metrics} for a,b in contrasts}
    report=dict(scope="Sklearn digits fixed holdout, controlled data interventions; five paired training draws, not external validation or significance testing",sklearn=sklearn.__version__,dataset_sha256=hashlib.sha256(x.astype("<f8").tobytes()+y.astype("<i8").tobytes()).hexdigest(),split_sha256=[digest(pool),digest(test)],sizes=[len(pool),len(test)],seeds=SEEDS,settings=dict(C=1,small_n=200,large_n=600,minority_classes=list(range(5)),imbalance_ratio=5,noise_fraction=.2,oracle_repair_fraction=.5),results=results,paired=paired,rows=rows)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="rows"}),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",default="artifacts");run(p.parse_args().out)
