# Data-centric AI — sample budget, imbalance and label quality

AI-assisted controlled classification study using scikit-learn's bundled digits dataset (1,797 grayscale 8×8 images, 10 classes). Fixed stratified 70/30 train-pool/holdout split, five paired random draws (42–46). The same StandardScaler + logistic regression (C=1) is fitted separately in each condition, with train-only preprocessing. No hyperparameter selection or held-out-driven tuning.

| Condition | Training size | Intervention |
| --- | ---: | --- |
| Small clean | 200 | 20 per class |
| Balanced clean | 600 | 60 per class, includes small subset |
| Imbalanced | 600 | 20 per class 0–4, 100 per class 5–9 |
| Imbalanced weighted | 600 | Exactly same examples as imbalanced; balanced class weights |
| Noisy labels | 600 | Exactly same examples as balanced clean; 20% labels changed per class to a different class |
| Oracle half repair | 600 | Correct half of known corrupted labels (idealized data-cleaning upper-bound scenario, not a real noise detector) |

Report accuracy, macro F1, per-class recall, minority/majority mean recall, confusion matrices, mean and sample SD across five paired draws, paired differences and data/split/index/label hashes. Fixed minority classes differ in intrinsic difficulty; class weighting effect is compared on identical samples. Noise is artificial, not observed human annotation error. Shared holdout and multiple draws are not independent datasets or a statistical significance claim. Five unit tests; no measured outcome before CI completes.

```bash
pip install numpy==2.2.6 scikit-learn==1.6.1
python labs/data-centric-ai/test_design.py
python labs/data-centric-ai/experiment.py --out artifacts
```

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/data-centric-ai.yml).
