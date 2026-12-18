# Advanced RAG — semantic retrieval and cross-encoder reranking

A CPU-budget, developed using AI tools retrieval study extending the existing [Document Assistant](../document-assistant/README.md). It does not replace the earlier cancelled Nomic benchmark or claim generation quality.

Fixed protocol: complete BEIR SciFact corpus (5,183 documents), official 300 test queries, checksum-verified archive, identical title + abstract input. Four methods: existing BM25 (same JS implementation), exact normalized MiniLM cosine, reciprocal rank fusion (k=60, depth 100), TinyBERT cross-encoder reranking first 20 fused candidates while retaining the remaining order. Both neural models truncate to 256 tokens; long abstracts may lose evidence. Models: [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) and [ms-marco-TinyBERT-L2-v2](https://huggingface.co/cross-encoder/ms-marco-TinyBERT-L2-v2). Resolve revision SHAs once at runtime, record them; provide recorded SHAs for exact snapshot replay. No pretraining-overlap independence claim.

Metrics: nDCG@10, recall@10/100, MRR@10, Hit@10. Report paired reranking minus BM25 nDCG with descriptive 2,000-replicate bootstrap, per-query scores and stage timings. Require aggregate lexical replay agreement to 1e-9 before comparison. No test-driven parameter search. Timing is CPU lab evidence, not serving latency. No new corpus files in Git. First run completed.

```bash
pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
pip install sentence-transformers==5.1.2 transformers==4.57.1
python labs/advanced-rag/test_core.py
python labs/document-assistant/prepare-scifact.py /tmp/scifact
node labs/advanced-rag/lexical.mjs /tmp/scifact /tmp/lexical.json
python labs/advanced-rag/experiment.py /tmp/scifact /tmp/lexical.json /tmp/report.json
```

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/advanced-rag.yml).

## Verified benchmark

[Run 48842163571](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48842163571) · [Aggregate receipt](reports/scifact-retrieval-20261212.json). Three tests passed, 5,183 documents and all 300 official queries. BM25 aggregate reproduced to tolerance.

| Method | nDCG@10 | Recall@10 | Recall@100 |
| --- | ---: | ---: | ---: |
| BM25 | .664132 | .785611 | .885889 |
| MiniLM dense | .645082 | .783333 | .925000 |
| Hybrid RRF | .683712 | .811889 | .954333 |
| Cross-encoder reranked | .665710 | .798278 | .954333 |

Hybrid has the highest observed nDCG, not reranking. Reranking minus BM25 paired nDCG change .001578, descriptive bootstrap interval [-.028701,.033038], 63 improved, 58 worse, 179 tied. No demonstrated superiority of this reranker. This is test-set comparison, not an independent confirmation of a method chosen from these results. Encoding with model load 118.777 s; dense/fusion .160 s; reranking 11.637 s. These are stage timings, not production serving latency. For exact model snapshots pass `--dense-revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 --cross-revision 81d1926f67cb8eee2c2be17ca9f793c7c3bd20cc`. No answer-generation claim.
