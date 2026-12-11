"""Evaluate seed-profile onboarding for users absent from the global training split."""
import argparse,json
from collections import defaultdict
from pathlib import Path
from app import SeedRecommender
from experiment import load_archive,temporal_split,metrics

METHODS=("popularity","item_cf","svd32","hybrid")

def profile(events,known,n):
    # Equal-timestamp events are not temporally ordered. Include all seen items
    # through the boundary and never use the boundary timestamp as future truth.
    ordered=sorted(events,key=lambda r:(r[3],r[1]))
    positives=[r for r in ordered if r[2]>=4 and r[1] in known]
    if len(positives)<n:return None
    seeds=[r[1] for r in positives[:n]]
    boundary=positives[n-1][3]
    seen={r[1] for r in ordered if r[3]<=boundary}
    targets={r[1] for r in ordered if r[3]>boundary and r[2]>=4 and r[1] in known and r[1] not in seen}
    if not targets:return None
    return seeds,seen,targets

def evaluate_cold(rows):
    train,test,cutoff=temporal_split(rows)
    model=SeedRecommender(train,{})
    warm={r[0] for r in train}
    known=set(model.items)
    events=defaultdict(list)
    for row in test:
        if row[0] not in warm:events[row[0]].append(row)
    reports={}
    for n in (1,3,5):
        cohorts=[p for rs in events.values() if (p:=profile(rs,known,n)) is not None]
        if not cohorts:raise ValueError("Empty cold-start cohort")
        results={}
        for method in METHODS:
            total=defaultdict(float); recommended=set()
            for seeds,seen,relevant in cohorts:
                ranking=[i for i,_ in model.rank(seeds,method,seen)]
                if set(ranking)&seen:raise ValueError("Seen item returned")
                for key,value in metrics(ranking,relevant).items():total[key]+=value
                recommended.update(ranking)
            results[method]={key:value/len(cohorts) for key,value in total.items()}
            results[method]["catalog_coverage"]=len(recommended)/len(known)
        reports[str(n)]={"eligible_users":len(cohorts),"excluded_users":len(events)-len(cohorts),"eligible_future_positives":sum(len(p[2]) for p in cohorts),"results":results}
    return {"dataset":"MovieLens 100K","protocol":"global chronological split; cold users absent from train; reveal first N known positive movies; exclude all rated films through boundary; future positive events strictly after boundary; same eligible cohort across methods within N","cutoff_epoch":cutoff,"cold_users":len(events),"train_events":len(train),"test_events":len(test),"catalog_size":len(known),"k":10,"rrf_constant":60,"cohorts":reports}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--archive");p.add_argument("--output",default="cold-start.json");a=p.parse_args()
    rows,provenance=load_archive(a.archive)
    report={**evaluate_cold(rows),"provenance":provenance}
    Path(a.output).write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
