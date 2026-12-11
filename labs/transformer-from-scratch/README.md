# Transformer from scratch — contextual associative recall

A small AI-assisted research lab implementing a causal decoder in PyTorch without `nn.Transformer` or a pretrained model. The research question: can explicit multi-head attention retrieve the correct value from a novel key-value context, rather than memorize a query key's most frequent answer?

```mermaid
flowchart LR
  A[Key-value context + query] --> B[Token and position embeddings]
  B --> C[Masked multi-head QKV attention]
  C --> D[Residual MLP and normalization]
  D --> E[Second decoder block]
  E --> F[Eight-way next-value logits]
```

## Experimental protocol

- Four distinct keys sampled from 16 possible keys, each paired with an independently sampled value from eight classes. Last token is one of the keys; predict the corresponding value.
- 8,192 train / 1,024 validation / 2,048 test examples; no unordered key-value mapping is repeated anywhere across splits. Fixed generation seed; fingerprints retained.
- Two decoder blocks, width 64, four heads, learned positional embeddings, causal masking, residuals, layer normalization and GELU MLP.
- AdamW, 16 fixed epochs, gradient clipping, two CPU threads. Choose checkpoint by validation cross-entropy, evaluate test after selection.
- Compare train-only query-frequency baseline and uniform 12.5% expected accuracy. A counterfactual cyclic value shift checks whether predictions track altered context; it is not an independent distribution or external benchmark.
- Three tests: split/label integrity, causal prefix invariance and finite gradients.

This is a **synthetic next-value prediction task**, not general natural-language pretraining, an LLM at scale or proof of general reasoning. No corpus or private dataset is used. Initial benchmark execution pending; no accuracy claim yet.

## Reproduce

Python 3.12; CPU:

```bash
cd labs/transformer-from-scratch
python -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
python test_decoder.py
python experiment.py --output artifacts
```

[Benchmark workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/transformer-recall.yml) publishes the checkpoint and report; metrics and limitations will be retained after actual execution. Do not treat a successful workflow as a model quality threshold.

## Verified result

[CI run 48839298029](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48839298029) · [receipt](reports/recall-20261212.json). Three tests passed; 102,728 parameters, 16 epochs. Test accuracy 100% (2,048/2,048), query-frequency baseline 12.06%, shifted-context accuracy 100%. Synthetic associative recall only, not natural-language or external validation.
