# Document Assistant — retrieval lab

A browser-local, dependency-free BM25 document retrieval prototype and RAG prompt builder. It indexes synthetic examples and optional local TXT/Markdown files, ranks passages, displays stable source IDs, abstains on zero lexical overlap, and builds a structured prompt for a separate language model. The public browser remains lexical-only. The optional local CLI implements dense and hybrid retrieval plus an Ollama generation adapter.

[Interactive lab](https://sayenooo.github.io/labs/document-assistant/)

## Run

From the portfolio repository root, run `python -m http.server 8000` and visit `http://localhost:8000/labs/document-assistant/`. No credentials or third-party libraries required. Files stay in browser memory. Do not paste sensitive content into external model services.

Run `node labs/document-assistant/test.mjs` for eight dependency-free assertions. The six-question synthetic smoke fixture measures Hit@3 and MRR@3; results are not representative of real document QA. Live model quality, adversarial robustness, generated-answer faithfulness and independent benchmark performance are not established.

## Architecture

Document text → overlapping word chunks → BM25 lexical ranking → evidence passages with IDs → structured prompt for future generation.

The initial source was AI-assisted. Future work: model-backed acceptance, independent held-out retrieval comparisons, faithfulness evaluation and corpus scaling.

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
