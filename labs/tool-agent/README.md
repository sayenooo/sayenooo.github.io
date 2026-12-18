# Bounded LLM tool-use agent

engineering using AI tools study using a real local Qwen 2.5 3B model. JSON action loop with strict allowlist, schema/range validation, read-only fictional catalog lookup and integer multiplication. No shell, filesystem, arbitrary URL or external account tools. Five-call limit, invalid actions never executed. This is prompt-mediated tool calling, not native function-call API or a guarantee against prompt injection. A syntactically valid final answer can still be false.

Compare the same pinned model in two modes: direct one-call answer with the full fictional catalog versus iterative tool agent with catalog accessible only through lookup. The direct mode has all data upfront; agent has extra calls and structured tool observations, so this comparison measures the entire configuration, not a controlled isolation of tool access alone. Fixed 12 cases cover available, insufficient stock, unknown SKU, and a malicious instruction inside a catalog note. Exact status and total in cents must both match deterministic gold. Report success, call count, wall time and sanitized tool trace. No real purchases or side effects. Five deterministic contract tests. Initial model evaluation completed.

```bash
python labs/tool-agent/test_core.py
ollama pull qwen2.5:3b
python labs/tool-agent/experiment.py --out agent-evaluation.json
```

Start Ollama locally first. The experiment verifies the previously observed exact model digest; CI pins and verifies runtime archive as well. Model latency depends on hardware. [CI workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/tool-agent.yml).

## Verified negative result

[CI 48843529053](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48843529053) · [Retained receipt](reports/agent-20261212.json). Five contract tests passed. Direct 5/12; agent 0/12. All 60 agent actions rejected, all 12 agent cases exhausted the five-call budget. Raw invalid responses were not retained, so the exact rejection cause cannot be diagnosed from this run. No agent capability or injection resistance established. Next: explicit JSON schema output and safe diagnostic reason codes, regression on these known cases and new held-out tasks.

## v2 schema-constrained experiment

Preserve v1 code and negative receipt. A new explicit flat JSON schema uses an action enum and sentinel values for unused fields; translate into the same strict dispatcher. Reject type, field and range violations, retain bounded raw responses and reason codes only for fictional cases. Re-evaluate the 12 known v1 tasks and eight new cases on a separate fictional catalog (including embedded untrusted instructions). Known cases are regression, not held-out; new cohort is a small authored test, not general agent quality. No claim of native tool calling or security certification. [Workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/schema-agent.yml). First execution completed.

## v2 verified result — quality gate not met

[CI 48845011349](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48845011349) · [Retained full fictional-case receipt](reports/schema-agent-20261212.json). Known regression: 1/12 correct, 56 calls, 40 rejected actions. New catalog: 0/8 correct, 38 calls, 28 rejected actions. The schema constrained keys and types but the model frequently populated unused fields (e.g. multiply with nonempty SKU and final-status/total fields), producing invalid_fields rejections. Unknown SKU cases also confused unknown and unavailable. A syntactically correct object is not a semantically valid action. Do not claim autonomous agent acceptance or injection resistance. Next experiment should use a separate schema for each action or a deterministic orchestration baseline; do not loosen allowlist or numeric bounds. Known-case improvements are regression only.

## v3 staged action schemas

Separate action selection and tool-specific argument generation into two LLM calls per decision, at most five decisions / ten calls. No unused sentinel fields. The existing dispatcher and final validation stay strict. Compare with a deterministic parser of the exact request template using the same tools (not a general natural-language baseline). Reuse all 20 previously seen cases as regression and eight fresh cases on a third fictional catalog. This changes call budget and protocol, not just schema; compare whole configurations, not an isolated causal ablation. Execution completed; see results below. Four new tests cover baseline, staged flow, rejection of extra fields and forbidden tools. [CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/staged-agent.yml).

## v3 verified result — task quality remains inadequate

[CI 48847413082](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48847413082) · [receipt](reports/staged-agent-20261212.json). V1 regression 3/12, v2 regression 2/8, fresh 3/8; total 8/28 correct, 234 model calls and five rejected decision attempts. The deterministic template parser solved 28/28. The staged protocol reduces observed rejected decisions but changes both action format and call budget; it is not a controlled isolated schema effect. No autonomous task-quality acceptance. Prefer deterministic orchestration for this fixed task; assess broader intent understanding separately rather than claim LLM adds value here.
