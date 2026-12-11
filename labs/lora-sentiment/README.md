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

New protocol: 512 balanced train / 128 balanced dev, 256 balanced official validation examples excluding every normalized sentence from the v1 scored subset (reconstructed with the original seed). All official validation sentences blocked from train/dev. Compare q/v rank 8 (lr 5e-4) versus q/k/v/o rank 16 (lr 3e-4), three epochs each; select by dev macro F1, tie lower CE. Same frozen pretrained model, label tokens, batch and prompt; no quantization. TF-IDF word unigram/bigram + logistic regression C=.1/1/10 selected by the same dev rule. Base model, selected adapter and selected classical baseline scored only after selection on the fresh subset. Report per-class recall, confusion matrices, per-example label/prediction IDs, and paired descriptive bootstrap accuracy difference vs base. No raw text retained. This changes training size and evaluation subset compared with v1: do not directly attribute any change to rank or compare v1/v2 accuracy as paired. Fresh examples are within the same dataset and may overlap foundation pretraining, not external validation. Two additional unit tests. [CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/lora-optimization.yml). Initial execution completed.

## v2 verified result

[CI 48847872585](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48847872585) · [aggregate receipt](reports/lora-optimization-20261212.json). Validation selected attention rank 16, epoch 3, 1,843,200 / 136,358,208 trainable parameters (~1.352%). Fresh held-out 256-example accuracy: base 50.390625%, TF-IDF 64.84375%, LoRA 86.71875%; macro F1 .341956/.645822/.866199. LoRA positive recall .953125 and negative recall .78125. Paired accuracy gain versus base +36.328125 pp, descriptive bootstrap interval [28.125,44.53125] pp. Exact normalized v1 examples excluded. This is not an isolated rank effect, nor external validation; v1 and v2 use different final examples and training budgets. Selected adapter and per-example evidence in original artifact. No raw dataset text redistributed.

## v3 — frozen adapter external dataset evaluation

Use the exact retained v2 adapter from run 48847872585, artifact 16557184999; verify archive SHA-256 and original report/config before use. No new adapter training, tuning or threshold selection. Source-only TF-IDF baseline reconstructed from recorded SST-2 IDs and C. Evaluate 256 balanced unique examples from official [IMDb test](https://huggingface.co/datasets/stanfordnlp/imdb/tree/610bdae015434d0a02e81468da0abb51c2164bc8/plain_text) at pinned revision. Exclude exact normalized whole-review matches to SST-2 train/validation; substring/near-duplicate/pretraining overlap not ruled out. Keep the original 96-token total input budget for base/LoRA (prefix truncation), report truncation count; classical baseline receives full review, so compare entire configurations, not isolated model architecture. Report accuracy, macro F1, class recall, confusion matrices, paired bootstrap against base; retain only indices, labels and predictions, not review text. Artifact access requires original unexpired artifact and actions:read. This is external dataset transfer on a fixed subset, not full IMDb evaluation or production quality. First run completed. [CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/lora-external.yml).

## v3 verified external-dataset result

[CI 48850526534](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48850526534) · [aggregate receipt](reports/lora-external-imdb-20261212.json). Original adapter artifact digest verified; no further training. On the fixed balanced IMDb subset (256), accuracy base / source TF-IDF / frozen LoRA = 50.390625% / 62.5% / 79.296875%; macro F1 .341956 / .586625 / .792433. Paired accuracy gain against base +28.90625 pp; descriptive bootstrap interval [20.302734375,37.109375] pp. 247/256 reviews truncated to 75 review tokens for the LM; TF-IDF received the full review. This establishes transfer on the specified subset, not full IMDb results, pretraining independence or production quality. Exact normalized full-review matches excluded, substring overlap not excluded.
