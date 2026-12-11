# LoRA sentiment adaptation — pretrained SmolLM2

AI-assisted research lab: adapt [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M) at a fixed model revision using PEFT LoRA (rank 8, alpha 16, q/v projections only). Base weights frozen; no quantization or QLoRA. Compare base and adapter on identical held-out examples using a constrained A/B sentiment decision from next-token logits, not free-form instruction generation.

[Stanford SST-2](https://huggingface.co/datasets/stanfordnlp/sst2), pinned dataset revision. Dataset license is unspecified on its card; use only for this research evaluation and do not redistribute text. Fixed balanced 256 training and 64 development examples from train; 256 examples from official validation for final scoring. Exact normalized sentence duplicates excluded across splits, all official validation sentences excluded from train/dev. This is a subset benchmark, not official full SST-2 or proof of independence from foundation-model pretraining. Retain IDs and aggregate results, not raw sentences.

Two fixed epochs, batch 8, CPU float32, maximum 96 input tokens, label-only two-class cross entropy. Select by development cross entropy, no final evaluation before selection. Report base/adapted accuracy, macro F1, CE, confusion matrix, trainable parameters, and base freeze check. Compare balanced majority baseline 50%. One split test and runtime integrity assertions. No improvement guaranteed.

```bash
cd labs/lora-sentiment
pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
pip install transformers==4.57.1 peft==0.17.1 pyarrow==20.0.0
python test_split.py
python experiment.py
```

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/lora-sentiment.yml). Initial execution completed. Only the adapter and report are retained on successful CI.

## Verified result

[CI 48841721150](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48841721150) · [Aggregate receipt](reports/lora-20261212.json). 460,800/134,975,808 trainable parameters (0.3414%). Base/LoRA accuracy 49.61%/57.03%, macro F1 .3316/.5356, cross entropy .9634/.6861. On 128 positive examples, adapted recall is only 38/128 (29.69%); modest overall accuracy exceeds balanced majority by 7.03 percentage points. Do not claim deployable sentiment quality. Frozen parameter version-counter assertion passed; not a cryptographic before/after comparison. Split IDs and actual adapter are in the original CI artifact.

## v2 — validation-selected adapter optimization

New protocol: 512 balanced train / 128 balanced dev, 256 balanced official validation examples excluding every normalized sentence from the v1 scored subset (reconstructed with the original seed). All official validation sentences blocked from train/dev. Compare q/v rank 8 (lr 5e-4) versus q/k/v/o rank 16 (lr 3e-4), three epochs each; select by dev macro F1, tie lower CE. Same frozen pretrained model, label tokens, batch and prompt; no quantization. TF-IDF word unigram/bigram + logistic regression C=.1/1/10 selected by the same dev rule. Base model, selected adapter and selected classical baseline scored only after selection on the fresh subset. Report per-class recall, confusion matrices, per-example label/prediction IDs, and paired descriptive bootstrap accuracy difference vs base. No raw text retained. This changes training size and evaluation subset compared with v1: do not directly attribute any change to rank or compare v1/v2 accuracy as paired. Fresh examples are within the same dataset and may overlap foundation pretraining, not external validation. Two additional unit tests. [CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/lora-optimization.yml). Initial execution pending.
