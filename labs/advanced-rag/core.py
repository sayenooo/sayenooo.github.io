import math
def rrf(a,b,k=60):
    scores={}
    for ranking in (a,b):
        for i,d in enumerate(ranking,1):
            scores[d]=scores.get(d,0)+1/(k+i)
    return sorted(scores,key=lambda d:(-scores[d],d))[:100]

def metrics(ranking,rel):
    positive=[v for v in rel.values() if v>0]
    assert positive
    assert len(ranking)==len(set(ranking))
    vals=[rel.get(d,0) for d in ranking[:10]]
    dcg=lambda v:sum((2**x-1)/math.log2(i+2) for i,x in enumerate(v))
    return dict(ndcgAt10=dcg(vals)/dcg(sorted(positive,reverse=True)[:10]),
        recallAt10=sum(v>0 for v in vals)/len(positive),
        mrrAt10=next((1/(i+1) for i,v in enumerate(vals) if v>0),0.),
        hitAt10=float(any(v>0 for v in vals)),
        recallAt100=sum(rel.get(d,0)>0 for d in ranking[:100])/len(positive))
