# Data-centric AI — sample budget, imbalance and label quality

developed using AI tools controlled classification study using scikit-learn's bundled digits dataset (1,797 grayscale 8×8 images, 10 classes). Fixed stratified 70/30 train-pool/holdout split, five paired random draws (42–46). The same StandardScaler + logistic regression (C=1) is fitted separately in each condition, with train-only preprocessing. No hyperparameter selection or held-out-driven tuning.

| Condition | Training size | Intervention |
| --- | ---: | --- |
| Small clean | 200 | 20 per class |
| Balanced clean | 600 | 60 per class, includes small subset |
| Imbalanced | 600 | 20 per class 0–4, 100 per class 5–9 |
| Imbalanced weighted | 600 | Exactly same examples as imbalanced; balanced class weights |
| Noisy labels | 600 | Exactly same examples as balanced clean; 20% labels changed per class to a different class |
| Oracle half repair | 600 | Correct half of known corrupted labels (idealized data-cleaning upper-bound scenario, not a real noise detector) |

Report accuracy, macro F1, per-class recall, minority/majority mean recall, confusion matrices, mean and sample SD across five paired draws, paired differences and data/split/index/label hashes. Fixed minority classes differ in intrinsic difficulty; class weighting effect is compared on identical samples. Noise is artificial, not observed human annotation error. Shared holdout and multiple draws are not independent datasets or a statistical significance claim. Five unit tests passed.

```bash
pip install numpy==2.2.6 scikit-learn==1.6.1
python labs/data-centric-ai/test_design.py
python labs/data-centric-ai/experiment.py --out artifacts
```

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/data-centric-ai.yml).

## Verified results

[CI 48851079033](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48851079033) · [aggregate receipt](reports/data-centric-20261212.json). All 30 fits completed, fixed 540-image holdout. Mean accuracy over five paired training draws: 200 clean 92.2593%, 600 balanced clean 96.4074%, 600 imbalanced 91.6667%, weighted imbalanced 93.0000%, 20% corrupted labels 81.3333%, oracle half repair 86.8519%. Minority recall .857545 → .886235 with weights on identical samples. More clean data +4.148 pp accuracy; artificial label noise −15.074 pp, half repair +5.519 pp. Repair uses known true labels and is not an automated error detector. These are controlled effects on one dataset and model family; seed dispersion is not an independent-dataset confidence interval. Full per-draw report in original artifact.
