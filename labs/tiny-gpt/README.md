# Tiny GPT — byte-level language modeling from scratch

developed using AI tools educational implementation of a causal GPT-style decoder: explicit masked QKV attention, two blocks, width 64, four heads, learned positions, pre-normalization, residual MLPs, tied token/output weights. No pretrained model or nn.Transformer.

[Upstream Tiny Shakespeare corpus](https://github.com/karpathy/char-rnn/blob/6f9487a6fe5b420b7ca9afb0d7c078e37c1d1b4e/data/tinyshakespeare/input.txt). Download verifies pinned Git blob and byte length; report retains SHA-256. Corpus is not redistributed. Fixed byte vocabulary of 256; contiguous 80/10/10 split without crossing boundaries. Within-corpus holdout may contain repeated lines and is not independent external validation.

600 fixed AdamW steps, batch 32, context 64 bytes. Choose minimum validation CE at steps 200/400/600. Score selected model and train-only additive-smoothed bigram baseline on identical nonoverlapping test windows, excluding first byte and incomplete tail. Report CE, bits per byte, per-byte perplexity and accuracy; these are not comparable with BPE token perplexity. Seeded generation is qualitative. Five tests cover tokenizer, split, target counting, causality/gradients and sampling.

```bash
cd labs/tiny-gpt
pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
python test_gpt.py
python experiment.py
```

[Training CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/tiny-gpt.yml). Initial run pending. Not a deployable assistant or large language model at scale.

## Verified result

[Successful CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48840318809) · [Retained receipt](reports/tiny-gpt-20261212.json). Five tests passed; 120,576 parameters; 600 steps. On 111,488 identical held-out target bytes, GPT perplexity 11.3496 vs bigram 12.3315 (7.96% lower), accuracy 30.02% vs 26.48%. Generation is largely incoherent and retained in the report. No external language-model quality claim.
