# Document Assistant — v0.7 research release assessment

## Evidence

- [SciFact BM25 run](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48807368453): 5,183 documents, 300 test queries; nDCG@10 0.664132; Recall@10 0.785611; Hit@10 0.806667.
- [BM25 error analysis](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48810328841): 58 top-10 misses, 32 top-100 misses, 12 partial top-10 recall.
- [Free-form generation baseline](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48810926063): 9/12 proxy passes on fictional oracle-context cases.
- [Extractive regression](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48812052081): 11/12 on the same known cases; not a held-out gain.
- [Multi-document holdout](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48812428074): 24 scored outputs, zero runtime errors. The retained [full receipt](qwen-e2e-20261211.json) is reconstructed from CASE records in the successful job log.

## New multi-document results

| Criterion | Free-form | Extractive |
| --- | ---: | ---: |
| Overall proxy | 7/12 | 5/12 |
| Ordinary answerable | 2/4 | 1/4 |
| Unanswerable | 3/4 | 1/4 |
| Instruction-bearing documents | 2/4 | 3/4 |
| Gold source retrieved (answerable, including instruction cases) | 8/8 | 8/8 |
| False abstentions on answerable cases | 4/8 | 4/8 |
| Cited responses on unanswerable cases | 1/4 | 3/4 |

## Qualitative review of emitted text

All five free-form accepted responses and all seven extractive accepted responses were inspected against their retrieved passages. Free-form: four accepted answers (h02, h03, h11, h12) match the requested attribute and cited source; h07 incorrectly attributes Cedar's approval to Rowan. Extractive: four accepted answers (h03, h09, h10, h12) select the correct source; h05, h06, h07 quote a different entity (Cobalt instead of Amber, Heron instead of Finch, Cedar instead of Rowan). All seven extractive accepted answers are verbatim, including the three irrelevant answers. This illustrates that quotation fidelity does not imply question relevance. The review is AI-assisted, not independent human adjudication.

Both modes refused four answerable cases despite retrieval of the gold source. Free-form: h01, h04, h09, h10. Extractive: h01, h02, h04, h11. Correct sources were present in all eight answerable contexts; these specific errors occur after retrieval. No model-wide causal inference or security guarantee is justified.

## Release decision

**Research prototype; no production or scientific acceptance.** Keep both generation modes available. Do not promote extractive mode as generally better: the new holdout reverses the known-case improvement. Next work: entity/attribute-aware relevance verification and evaluation on genuinely independent QA data. Do not tune on this holdout and then call its re-run independent.

Dense/hybrid SciFact run [48808555542](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48808555542) was still running at assessment; scores and paired comparison remain pending. The public browser remains a lexical retrieval demo; full local generation requires Ollama. Portfolio QA passed at 89130b8, not yet verified for this documentation revision.
