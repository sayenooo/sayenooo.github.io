# Vision Transformer and knowledge distillation

developed using AI tools architecture study on checksum-verified Fashion-MNIST. Fixed stratified 12,000 train / 3,000 validation subset of official training images, all 10,000 official test images. All four models trained and frozen before test scoring; no test selection. Compare existing CNN teacher (105,866 parameters) and compact ViT (16 non-overlapping 7×7 patches, 48-dimensional embeddings, class token, learned positions, two encoder layers, four heads). Six epochs each, identical subset and batch size 128, AdamW lr .001. Different architecture sizes and inductive biases: fixed-budget comparison, not a general ViT superiority claim.

Knowledge distillation: same compact CNN student architecture, initialization, batch order and five epochs in both hard-label and teacher-guided arms. Frozen CNN teacher trained on the same training subset only. Distilled objective 0.5 CE + 0.5 T² KL(teacher || student), T=2. Compare accuracy, macro F1, confusion matrices and parameter counts. Teacher incurs extra training compute; training times include validation and are single-run observations. No transfer learning, external datasets, GPU or large-scale model claim. Three unit tests check output/gradients and detached teacher. Initial execution completed.

```bash
pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
pip install numpy==2.2.6 scikit-learn==1.6.1
python labs/vision-distillation/test_models.py
python labs/vision-distillation/experiment.py --data /tmp/fashion --out /tmp/vision-distillation
```

[CI workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/vision-distillation.yml).

## Verified benchmark

[CI 48845462967](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48845462967) · [Receipt](reports/vision-distillation-20261212.json). CNN / ViT / plain student / distilled student accuracy: 84.23% / 81.58% / 78.96% / 78.17%. Parameters: 105866 / 41770 / 13978 / 13978. Distillation lost 0.79 percentage points with this teacher, temperature, alpha and fixed budget; do not claim an improvement. ViT has fewer parameters but lower accuracy than this CNN. All comparisons are one seed on the specified Fashion-MNIST subset; no general architecture superiority.

## v2 — paired three-seed distillation ablation

Retain the v1 negative finding. Reuse the original 12,000 train / 3,000 validation split; draw a new stratified 3,000-example holdout from the remaining official training images, disjoint from those two sets. This holdout was not used by the v1 architecture/distillation experiment, but other portfolio labs may have used these images. The official test is not scored in v2. This is within-dataset evidence, not external validation.

Seeds 42/43/44 share the fixed split. Train a CNN teacher for six epochs per seed, cache its frozen train-only logits, and train the same student for five epochs with CE alone and a 2×2 grid alpha .25/.5, temperature 2/4. Match student initialization and minibatch order within seed. Choose one KD configuration by average final-epoch validation macro F1, tie average accuracy, before constructing the held-out loader. Score only selected KD, CE and teacher on the held-out set. Report mean and sample standard deviation across three seeds, paired KD-minus-CE differences, per-seed confusion matrices, data/weight hashes. Three seeds measure initialization/order sensitivity on one split, not independent datasets or a significance test. No guarantee of improvement. Three additional tests check split integrity, selection and aggregation. The historical workflow now triggers on its own source dependencies rather than every documentation edit; it remains manually runnable.

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/distillation-ablation.yml). First execution completed.

## v2 verified multi-seed result

[CI 48848324222](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48848324222) · [aggregate receipt](reports/distillation-ablation-20261212.json). Selected alpha .25, temperature 2 using validation only. Three-seed held-out accuracy mean ± sample SD: teacher 84.90 ± .233 pp; CE student 80.7778 ± .077 pp; KD student 81.1333 ± .536 pp. Paired KD-minus-CE accuracy +.3556 pp mean, .5501 pp sample SD; per-seed differences -.10, +.20, +.9667 pp. Mean macro F1 .80201 → .80628. A small positive average, not a demonstrated consistent or statistically significant improvement. Different holdout from v1 and no independent external data. Do not compare raw v1/v2 accuracy as paired. Full per-seed reports and checkpoints are retained in original CI artifact.
