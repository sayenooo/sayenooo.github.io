# Advanced RAG — semantic retrieval and cross-encoder reranking

A CPU-budget, AI-assisted retrieval study extending the existing [Document Assistant](../document-assistant/README.md). It does not replace the earlier cancelled Nomic benchmark or claim generation quality.

Fixed protocol: complete BEIR SciFact corpus (5,183 documents), official 300 test queries, checksum-verified archive, identical title + abstract input. Four methods: existing BM25 (same JS implementation), exact normalized MiniLM cosine, reciprocal rank fusion (k=60, depth 100), TinyBERT cross-encoder reranking first 20 fused candidates while retaining the remaining order. Both neural models truncate to 256 tokens; long abstracts may lose evidence. Models: [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) and [ms-marco-TinyBERT-L2-v2](https://huggingface.co/cross-encoder/ms-marco-TinyBERT-L2-v2). Resolve revision SHAs once at runtime, record them; provide recorded SHAs for exact snapshot replay. No pretraining-overlap independence claim.

Metrics: nDCG@10, recall@10/100, MRR@10, Hit@10. Report paired reranking minus BM25 nDCG with descriptive 2,000-replicate bootstrap, per-query scores and stage timings. Require aggregate lexical replay agreement to 1e-9 before comparison. No test-driven parameter search. Timing is CPU lab evidence, not serving latency. No new corpus files in Git. First run pending.

```bash
pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
pip install sentence-transformers==5.1.2 transformers==4.57.1
python labs/advanced-rag/test_core.py
python labs/document-assistant/prepare-scifact.py /tmp/scifact
node labs/advanced-rag/lexical.mjs /tmp/scifact /tmp/lexical.json
python labs/advanced-rag/experiment.py /tmp/scifact /tmp/lexical.json /tmp/report.json
```

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/advanced-rag.yml).
