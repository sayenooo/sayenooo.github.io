# Vision Transformer and knowledge distillation

AI-assisted architecture study on checksum-verified Fashion-MNIST. Fixed stratified 12,000 train / 3,000 validation subset of official training images, all 10,000 official test images. All four models trained and frozen before test scoring; no test selection. Compare existing CNN teacher (105,866 parameters) and compact ViT (16 non-overlapping 7×7 patches, 48-dimensional embeddings, class token, learned positions, two encoder layers, four heads). Six epochs each, identical subset and batch size 128, AdamW lr .001. Different architecture sizes and inductive biases: fixed-budget comparison, not a general ViT superiority claim.

Knowledge distillation: same compact CNN student architecture, initialization, batch order and five epochs in both hard-label and teacher-guided arms. Frozen CNN teacher trained on the same training subset only. Distilled objective 0.5 CE + 0.5 T² KL(teacher || student), T=2. Compare accuracy, macro F1, confusion matrices and parameter counts. Teacher incurs extra training compute; training times include validation and are single-run observations. No transfer learning, external datasets, GPU or large-scale model claim. Three unit tests check output/gradients and detached teacher. Initial execution pending.

```bash
pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
pip install numpy==2.2.6 scikit-learn==1.6.1
python labs/vision-distillation/test_models.py
python labs/vision-distillation/experiment.py --data /tmp/fashion --out /tmp/vision-distillation
```

[CI workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/vision-distillation.yml).
