# Resume evidence and synchronization

Updated 12 December 2026. The compact PDF, text CV and web resume use the same four flagship projects as the [GitHub profile](https://github.com/sayenooo). Secondary academic work is preserved in the [project evidence guide](https://github.com/sayenooo/sayenooo/blob/main/PROJECTS.md), not deleted. Language proficiency grades and mentoring details are omitted pending confirmation, rather than asserted in the compact CV.

| Claim | Evidence |
| --- | --- |
| Five EV domains, ten studies; thermal +120 s 0.602 vs 0.914 °C | [Frozen RC4 report](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/255e71f1c5a6f496adb387e33d8495c25c266bb7/docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md) |
| 86.72% SST-2; 1.35% trainable parameters | [LoRA v2](../labs/lora-sentiment/reports/lora-optimization-20261212.json) |
| 79.30% IMDb without further adaptation | [External receipt](../labs/lora-sentiment/reports/lora-external-imdb-20261212.json) |
| Hybrid retrieval nDCG@10 .6837 vs BM25 .6641 | [SciFact](../labs/advanced-rag/reports/scifact-retrieval-20261212.json) |
| 74.11% model file reduction, local HTTP benchmarks and engineering tests | [ML systems case study](../labs/model-serving/CASE_STUDY.md) |

Do not conflate model-file size with runtime memory or speed, retrieval with generation, or separate local tests with a production system. The resume was finalized before HPA acceptance; subsequent [HPA CI](../labs/model-serving/reports/hpa-20261212.json) passed in a local kind cluster. The PDF's earlier open-status wording is a conservative historical snapshot. Confirm personal contributions and all claims before applying. The PDF was locally rendered and checked; the exact file must match the retained checksum below.

PDF SHA-256: `953275520c5a754fa43cdedcc7734cb426263a45f63a8cfc2eb908607e28dbc7`.
