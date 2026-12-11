"""Compare exact retrieval and reranking on the same official SciFact test set."""
import argparse, hashlib, json, time
from pathlib import Path
import numpy as np
import torch
from huggingface_hub import HfApi
from sentence_transformers import SentenceTransformer, CrossEncoder
from core import rrf, metrics

DENSE="sentence-transformers/all-MiniLM-L6-v2"
CROSS="cross-encoder/ms-marco-TinyBERT-L2-v2"
def run(root,lexfile,out,dense_rev=None,cross_rev=None):
    torch.set_num_threads(2)
    provenance=json.loads((root/"provenance.json").read_text())
    for name,sha in provenance["files"].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha,name
    def records(name): return [json.loads(l) for l in (root/name).read_text().splitlines() if l]
    docs={str(r["_id"]):" ".join(filter(None,[r.get("title"),r["text"]])) for r in records("corpus.jsonl")}
    queries={str(r["_id"]):r["text"] for r in records("queries.jsonl")}
    rel={}
    rows=(root/"qrels/test.tsv").read_text().splitlines()
    assert rows[0]=="query-id\tcorpus-id\tscore"
    for row in rows[1:]:
        q,d,s=row.split("\t")
        assert q in queries and d in docs and int(s)>=0 and d not in rel.get(q,{}),row
        rel.setdefault(q,{})[d]=int(s)
    lex=json.loads(lexfile.read_text())
    ids=sorted(docs); qids=sorted(rel)
    assert len(ids)==5183 and len(qids)==300 and set(lex)==set(qids)
    # Resolve immutable snapshots once per run. Supply recorded revisions to reproduce.
    api=HfApi()
    dr=dense_rev or api.model_info(DENSE).sha
    cr=cross_rev or api.model_info(CROSS).sha
    print(json.dumps(dict(dense_revision=dr,cross_revision=cr)),flush=True)
    start=time.perf_counter()
    encoder=SentenceTransformer(DENSE,revision=dr,device="cpu",trust_remote_code=False)
    encoder.max_seq_length=256
    vectors=encoder.encode([docs[d] for d in ids],batch_size=32,normalize_embeddings=True,show_progress_bar=False,convert_to_numpy=True)
    qvec=encoder.encode([queries[q] for q in qids],batch_size=32,normalize_embeddings=True,show_progress_bar=False,convert_to_numpy=True)
    assert np.isfinite(vectors).all() and np.isfinite(qvec).all()
    encoding=time.perf_counter()-start
    start=time.perf_counter()
    dense={q:[ids[i] for i in np.argsort(-(vectors@qvec[j]),kind="stable")[:100]] for j,q in enumerate(qids)}
    hybrid={q:rrf(lex[q],dense[q]) for q in qids}
    ranking=time.perf_counter()-start
    reranker=CrossEncoder(CROSS,revision=cr,device="cpu",max_length=256,trust_remote_code=False)
    start=time.perf_counter()
    per=[]
    for i,q in enumerate(qids):
        # Rerank first 20 hybrid candidates only, retain tail to rank 100.
        h=hybrid[q]; head=h[:20]
        scores=np.asarray(reranker.predict([(queries[q],docs[d]) for d in head],batch_size=32,show_progress_bar=False)).reshape(-1)
        assert len(scores)==len(head) and np.isfinite(scores).all()
        ranked=[d for _,d in sorted(zip(scores,head),key=lambda x:(-x[0],x[1]))]+h[20:]
        modes={n:metrics(r,rel[q]) for n,r in [("bm25",lex[q]),("dense",dense[q]),("hybrid",h),("reranked",ranked)]}
        per.append(dict(queryId=q,modes=modes))
        if (i+1)%50==0: print(f"reranked {i+1}/300",flush=True)
    seconds=time.perf_counter()-start
    aggregate={n:{k:float(np.mean([r["modes"][n][k] for r in per])) for k in per[0]["modes"][n]} for n in per[0]["modes"]}
    # Verify exact agreement with the existing lexical aggregate before reporting a comparison.
    prior=json.loads((Path(__file__).resolve().parent.parent/"document-assistant/reports/scifact-bm25-20261211.json").read_text())
    old=prior["results"]["bm25"]
    for k,v in aggregate["bm25"].items(): assert abs(v-old[k])<1e-9,(k,v,old[k])
    delta=np.array([r["modes"]["reranked"]["ndcgAt10"]-r["modes"]["bm25"]["ndcgAt10"] for r in per])
    rng=np.random.default_rng(42)
    interval=np.quantile(delta[rng.integers(0,len(delta),size=(2000,len(delta)))].mean(1),[.025,.975]).tolist()
    report=dict(scope="Official SciFact test document retrieval only; no generation",provenance=provenance,corpusDocuments=len(ids),testQueries=len(qids),models=dict(dense=DENSE,dense_revision=dr,cross=CROSS,cross_revision=cr),settings=dict(max_tokens=256,candidate_depth=100,rrf_constant=60,rerank_depth=20),results=aggregate,timing_seconds=dict(encoding_with_model_load=encoding,dense_and_fusion=ranking,rerank=seconds),paired_rerank_minus_bm25=dict(mean=float(delta.mean()),bootstrap95=interval,improved=int((delta>1e-12).sum()),worse=int((delta< -1e-12).sum()),tied=int((abs(delta)<=1e-12).sum())),perQuery=per)
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="perQuery"}),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("data",type=Path);p.add_argument("lexical",type=Path);p.add_argument("output",type=Path);p.add_argument("--dense-revision");p.add_argument("--cross-revision");a=p.parse_args()
    run(a.data,a.lexical,a.output,a.dense_revision,a.cross_revision)
