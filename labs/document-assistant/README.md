# Document Assistant — retrieval lab

A browser-local, dependency-free BM25 document retrieval prototype and RAG prompt builder. It indexes synthetic examples and optional local TXT/Markdown files, ranks passages, displays stable source IDs, abstains on zero lexical overlap, and builds a structured prompt for a separate language model. **No language model, embeddings or vector database is integrated yet.** The initial deliverable is the retrieval stage, not a complete generative RAG application.

[Interactive lab](https://sayenooo.github.io/labs/document-assistant/)

## Run

From the portfolio repository root, run `python -m http.server 8000` and visit `http://localhost:8000/labs/document-assistant/`. No credentials or third-party libraries required. Files stay in browser memory. Do not paste sensitive content into external model services.

Run `node labs/document-assistant/test.mjs` for eight dependency-free assertions. The six-question synthetic smoke fixture measures Hit@3 and MRR@3; results are not representative of real document QA. No semantic retrieval, adversarial robustness, generated-answer faithfulness, or independent benchmark is claimed.

## Architecture

Document text → overlapping word chunks → BM25 lexical ranking → evidence passages with IDs → structured prompt for future generation.

The initial source was AI-assisted. Future work: dense retrieval and lexical/dense comparison on a held-out dataset; local LLM generation; citation validation and faithfulness evaluation; browser acceptance and larger corpus performance.
