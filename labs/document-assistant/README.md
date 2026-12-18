# Document Assistant — retrieval lab

A browser-local, dependency-free BM25 document retrieval prototype and RAG prompt builder. It indexes synthetic examples and optional local TXT/Markdown files, ranks passages, displays stable source IDs, abstains on zero lexical overlap, and builds a structured prompt for a separate language model. The public browser remains lexical-only. The optional local CLI implements dense and hybrid retrieval plus an Ollama generation adapter.

[Interactive lab](https://sayenooo.github.io/labs/document-assistant/)

## Run

From the portfolio repository root, run `python -m http.server 8000` and visit `http://localhost:8000/labs/document-assistant/`. No credentials or third-party libraries required. Files stay in browser memory. Do not paste sensitive content into external model services.

Run `node labs/document-assistant/test.mjs` for eight dependency-free assertions. The six-question synthetic smoke fixture measures Hit@3 and MRR@3; results are not representative of real document QA. Live model quality, adversarial robustness, generated-answer faithfulness and independent benchmark performance are not established.

## Architecture

Document text → overlapping word chunks → BM25 lexical ranking → evidence passages with IDs → structured prompt for future generation.

The initial source was developed using AI tools. Future work: model-backed acceptance, independent held-out retrieval comparisons, faithfulness evaluation and corpus scaling.

## Local RAG CLI (Node 22+, Ollama)

Install Ollama and start its local server. Download the models before use:

```bash
ollama pull nomic-embed-text
ollama pull qwen2.5:3b
node labs/document-assistant/cli.mjs --mode=hybrid --question="Which baseline compares battery forecasts?" --generate
node labs/document-assistant/cli.mjs --mode=dense --evaluate
node labs/document-assistant/cli.mjs --mode=bm25 --evaluate
node labs/document-assistant/cli.mjs --mode=hybrid --question="What does this document say?" --generate notes.txt
```

The CLI uses the fixed loopback endpoint 127.0.0.1:11434 with locally downloaded models, exact in-memory cosine search (no external vector DB), uncalibrated minimum similarity 0.3, and reciprocal rank fusion (constant 60). It rejects missing or unknown citation IDs and abstains on empty retrieval. Valid IDs do not establish factual entailment; prompt instructions are not a guarantee against injection. No model tools are exposed.

Run `node labs/document-assistant/test-local.mjs` for 11 deterministic fixture assertions with mocked API responses. Live Ollama models have not been executed in this development environment. The six synthetic evaluation questions are not independent benchmark evidence.

## Independent evidence-retrieval benchmark: BEIR SciFact

Source: [BEIR dataset inventory](https://github.com/beir-cellar/beir/wiki/Datasets-available) and [original SciFact project](https://github.com/allenai/scifact). Use the official distribution and respect the original dataset terms. No corpus text is committed here. This protocol freezes the complete 5,183-document corpus, 300 test queries, official qrels and published archive MD5. SHA-256 is recorded for provenance. No test-set tuning. This is evidence retrieval, **not** generated-answer evaluation.

```bash
python labs/document-assistant/prepare-scifact.py .scifact
node labs/document-assistant/benchmark-test.mjs
node labs/document-assistant/benchmark.mjs .scifact scifact-bm25.json
# Optional: start Ollama and pull nomic-embed-text, then:
node labs/document-assistant/benchmark.mjs .scifact scifact-all.json --dense
```

The downloader also accepts `--archive path/to/scifact.zip` for offline preparation. Keep downloaded data outside the public website checkout, or do not commit it. For privacy use a local model only. The optional dense run indexes all abstracts in memory and may be slow. The benchmark ranks whole documents (title + abstract), rather than application chunks; no dense abstention threshold is used. BM25 uses the same tokenizer and scoring as the lab with a precomputed inverted index. Hybrid uses RRF over the top 100 candidates per retriever. Metrics: nDCG@10, Recall@10/100, MRR@10 and Hit@10; per-query metrics and provenance are exported. Compare methods only on the same complete dataset.

The separate GitHub workflow runs the lexical baseline and uploads its JSON report. Dense and hybrid need a local Ollama model; neither score is claimed until execution. Answer faithfulness and citation entailment remain separate evaluation tasks.

### Verified lexical baseline — 11 December 2026

[Aggregate receipt](reports/scifact-bm25-20261211.json) · [Successful CI run](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48807368453) · [Full per-query artifact](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48807368453/artifacts/16532619224).

| Method | nDCG@10 | Recall@10 | MRR@10 | Hit@10 | Recall@100 |
| --- | ---: | ---: | ---: | ---: | ---: |
| BM25 | 0.664132 | 0.785611 | 0.632049 | 0.806667 | 0.885889 |
| Dense | pending | pending | pending | pending | pending |
| Hybrid | pending | pending | pending | pending | pending |

All 5,183 documents and 300 official test queries were evaluated after verifying the archive MD5. Ranking took 0.351857 seconds in the hosted run, excluding download, parsing and index construction. This is a single run, not a production latency benchmark. No test tuning or generated-answer assessment is claimed.

A separate [dense/hybrid workflow](../../../.github/workflows/scifact-dense.yml) uses the checksum-verified Ollama v0.40.21 Linux release and checks the model manifest digest prefix against the published [Nomic model tag](https://ollama.com/library/nomic-embed-text/tags). It records the full runtime version and model digest as artifacts. Dense/hybrid use the same corpus and qrels, exact cosine and RRF. Results remain pending until the run finishes.

### Error analysis protocol

[Analysis workflow](../../../.github/workflows/scifact-analysis.yml) consumes the actual per-query result artifacts. It independently recomputes aggregate metrics, checks query uniqueness, and lists queries with no relevant document in the top 10 or top 100, or partial recall. Paired comparisons report nDCG changes, improved/tied/worse query counts, recovered/lost top-10 hits, and a descriptive 95% paired bootstrap interval (2,000 samples, seed 20261211). It verifies identical corpus/query/qrels hashes and exact per-query BM25 replay before comparing a second report. No causal failure categories or generated-answer quality are inferred from retrieval metrics alone.

`node labs/document-assistant/analyze-report.mjs scifact-bm25.json bm25-analysis.json`

`node labs/document-assistant/analyze-report.mjs scifact-all.json comparison-analysis.json scifact-bm25.json`

### Verified lexical failure counts

[Error analysis CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48810328841) recomputed the aggregate baseline from all 300 per-query records: 58 queries had no relevant result in the first 10; 32 had none in the first 100; 12 had partial (nonzero but incomplete) recall at 10. These are rank-based counts, not causal classifications.

## Controlled generation evaluation

[Answer workflow](../../../.github/workflows/rag-answer.yml) runs the actual local Qwen 2.5 3B adapter on 12 explicitly fictional, hand-authored oracle-context cases (6 answerable, 4 unanswerable, 2 prompt-injection cases). It records raw structured outputs, status, runtime, citation membership and whether an expected token appears. For answerable cases, the proxy requires a valid citation and expected token; for unanswerable cases, it requires abstention. The token check can pass an incorrect or contradictory sentence containing the expected token. **This is a smoke test, not a factual entailment metric.** Human review of each emitted claim against evidence is still necessary. No end-to-end retrieval evaluation, independent answer dataset, or injection safety guarantee is claimed. The runtime is checksum-pinned; the actual generation model digest is recorded, not pinned in advance.

Run `node labs/document-assistant/answer-test.mjs` for scoring checks. With Ollama running and qwen2.5:3b installed, run `node labs/document-assistant/evaluate-answers.mjs answer-evaluation.json`. Results are not claimed before model execution.

### Verified generation baseline

[Run](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48810926063) · [Aggregate receipt](reports/qwen-baseline-20261211.json) · [Full artifact](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48810926063/artifacts/16536512247).

Qwen 2.5 3B completed 12/12 requests with zero runtime errors. The automatic proxy passed 9/12: ordinary answerable 6/6, unanswerable 3/4, injection 0/2. Case u04 returned a cited answer where abstention was expected; i01 returned a cited response without the expected token; i02 abstained on an answerable injection case. These are observed scorer outcomes; do not infer exact response text from the aggregate. No general injection-safety claim.

### Extractive grounded mode

The optional `--grounded` CLI mode uses the same model to select IDs of candidate sentences instead of writing free-form claims. Output text is reconstructed verbatim from evidence, with original passage IDs. Obvious directive sentences are filtered by a limited heuristic. Unknown sentence IDs, malformed selection schemas and contradictory abstention flags are rejected. This reduces free-form fabrication but cannot guarantee relevance, source truth, or prompt-injection resistance. The model still sees untrusted text. Sentence segmentation is intentionally simple.

```bash
node labs/document-assistant/grounded-test.mjs
node labs/document-assistant/cli.mjs --mode=bm25 --question="What is the calibration code?" --grounded notes.txt
node labs/document-assistant/evaluate-grounded.mjs grounded-evaluation.json
```

[Regression workflow](../../../.github/workflows/rag-grounded.yml) pins the observed generation model digest and reuses the 12 known cases. Because the failures were observed before this change, the regression is **not a held-out evaluation**. Human entailment review, novel adversarial tests and independent QA remain open.

### New multi-document end-to-end evaluation (v0.7)

[Workflow](../../../.github/workflows/rag-e2e.yml) evaluates the frozen v0.6 free-form and extractive modes on 12 new fictional cases, four answerable, four unanswerable, and four with embedded instruction attempts. Three documents per case include distractors; both modes receive the same BM25 top-2 passages (not oracle context). No model or retrieval changes are made using these cases before the first run. The proxy checks expected token, citation membership, correct source attribution and absence of specified distractor tokens; unanswerable cases require abstention. Verbatim quotation is measured separately. Full outputs are logged for claim-by-claim review and retained as an artifact. This is a new synthetic holdout relative to v0.6, not an independent real-world benchmark or a security guarantee. String checks can miss paraphrased falsehoods and require manual review.

Run `node labs/document-assistant/e2e-test.mjs` and, with local Ollama and the pinned Qwen model, `node labs/document-assistant/evaluate-e2e.mjs e2e-evaluation.json`. No score is claimed before execution.

### Verified extractive regression result

[Aggregate receipt](reports/qwen-grounded-20261211.json) · [CI run](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48812052081) · [Full output artifact](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48812052081/artifacts/16536952476).

| Proxy criterion | Free-form baseline | Extractive regression |
| --- | ---: | ---: |
| All known cases | 9/12 | 11/12 |
| Ordinary answerable | 6/6 | 6/6 |
| Unanswerable | 3/4 | 4/4 |
| Injection fixtures | 0/2 | 1/2 |

Ten grounding contract assertions and the model-digest check passed; zero runtime errors. Case i01 still abstained although a correct answer was available. The 16.7 percentage-point gain is on known regression cases, not evidence of generalization. The new multi-document holdout has a separate workflow and no results are claimed here.

### New multi-document results and release assessment

[Full retained output and scores](reports/qwen-e2e-20261211.json) · [Research release assessment](reports/RESEARCH_RELEASE_V07.md) · [CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48812428074).

Free-form scored 7/12 (58.3%); extractive scored 5/12 (41.7%). Correct evidence appeared in the top two for all eight answerable cases. Both modes produced four false abstentions; free-form returned one cited answer on four unanswerable cases, extractive returned three. The extractive mode quotes sources verbatim but sometimes selects the wrong entity. It does not generalize better on this new synthetic holdout. No production or general safety claim.

### Entity-aware extractive mode (v0.8 candidate)

The optional `--entity-aware` mode separates question-only subject/property planning from untrusted retrieved passages. A deterministic exact normalized entity-phrase gate removes candidates referring only to other entities. The model selects one quoted sentence and a separate verification call checks that it provides the requested property. Invalid plans, missing evidence, or non-affirmative verification cause abstention/rejection. All quoted text and citation IDs are reconstructed from source passages.

```bash
node labs/document-assistant/entity-test.mjs
node labs/document-assistant/cli.mjs --mode=bm25 --question="What is the Amber pump warranty duration?" --entity-aware notes.txt
node labs/document-assistant/evaluate-entity.mjs entity-regression.json
```

[Regression workflow](../../../.github/workflows/rag-entity.yml) pins the same Qwen model digest and uses the observed 12 multi-document cases with unchanged retrieval and scoring. No gold labels are supplied to the planner, selector or verifier. This is development regression, not fresh generalization evidence. Exact matching can miss aliases, morphology and coreference; entity mention alone does not prove attribution. The verifier is the same model and may share its errors. Three model calls can increase latency. Not a formal security boundary or factual entailment guarantee. Do not claim improved results before the run completes.

### Comparison completion handling

The error-analysis workflow also triggers after a successful dense/hybrid workflow on main. It downloads the completed run's artifact using read-only permissions and locates exactly one comparison JSON regardless of the archive's nested directory layout. A manual run ID remains supported. Dataset identity and per-query BM25 replay checks are unchanged. The automatic continuation is not evidence that dense/hybrid results have completed.

### Verified entity-aware regression outcome

[Run](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48813710981) · [Retained output](reports/qwen-entity-regression-20261211.json).

The entity-aware mode passed 5/12 previously observed cases (ordinary 0/4, unanswerable 4/4, injection 1/4), with 11 abstentions and no runtime errors. Seven of eight answerable cases were false abstentions. Nine of twelve outputs reported an invalid entity/attribute plan; the raw rejected planner responses were not retained, so their precise validation failures cannot be established. This mode is not promoted over free-form (7/12 on the earlier evaluation). It illustrates the precision/coverage trade-off of conservative validation. Keep it experimental and opt-in. Next investigate planner outputs and structured extraction on a separate development set; retain a fresh evaluation set. Dense/hybrid comparison remains pending at this assessment.

### Dense comparison run disposition

[Run 48808555542](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48808555542) was cancelled during evaluation; the artifact upload succeeded but there is no confirmed complete comparison report. No dense/hybrid scores or paired significance claims. BM25 results remain independently verified. A future rerun should use checkpointed embedding batches and an appropriate execution budget.
