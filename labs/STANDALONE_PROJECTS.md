# Standalone LLM project export

The canonical research source and historical GitHub Actions evidence remain in this repository. Two source-only export candidates are prepared:

| Candidate repository name | Source | Historical evidence |
| --- | --- | --- |
| `llm-lora-sentiment` | [LoRA lab](lora-sentiment/README.md) | 86.72% on 256 fresh SST-2 examples; frozen adapter 79.30% on 256 IMDb examples |
| `hybrid-rag-retrieval` | [Advanced RAG lab](advanced-rag/README.md) | Hybrid nDCG@10 .683712 on 300 SciFact queries; reranking did not improve hybrid |

From a clean clone, use:

```bash
python scripts/export_llm_projects.py --output ../llm-exports
```

The exporter reads only explicit tracked paths from a committed Git revision, retains the RAG lexical dependencies and baseline receipt, creates a root README and pinned direct dependencies, and verifies archive contents against a SHA-256 manifest. It refuses to overwrite an existing bundle. No raw datasets, model weights, credentials, or automatic CI workflows are intentionally copied. No source history is rewritten. Old CI links still refer to the original repository.

Before publishing a new repository: review upstream licenses and dataset terms; extract and verify the manifest; install requirements and rerun unit tests; run the appropriate benchmark with a documented environment; add project-specific CI; review the frozen LoRA adapter availability and cross-repository authorization. The original external test depends on a retained GitHub Actions artifact. Direct dependency pins are not a complete transitive lock.

## Automated export acceptance

[Standalone LLM export workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/llm-export.yml) checks deterministic ZIP generation, exact source bytes, manifest coverage and SHA-256, overwrite rejection, Python/JavaScript syntax, and extracted RAG unit tests and lexical fixture. On success it uploads both source archives as `standalone-llm-source-bundles`. No model downloads or paid inference are required for this gate.

**Status:** export script and offline CI acceptance workflow are committed. A successful new workflow run has not yet been verified. Full ML dependencies, LoRA tests and benchmark reproduction are separate acceptance gates. Separate repositories have not been created.
