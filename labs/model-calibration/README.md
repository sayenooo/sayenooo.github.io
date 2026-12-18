# Model confidence, calibration and robustness

developed using AI tools reliability study using the existing CNN and checksum-verified Fashion-MNIST loader. Fixed stratified 12,000 training / 3,000 calibration / 3,000 held-out images from official training partition. These are disjoint within this experiment; other portfolio experiments may have seen these images. The official test partition is not scored. No external validation claim.

Train six epochs with seed 42, freeze weights, fit a scalar temperature T in [.05,20] by minimizing calibration negative log likelihood. Identity fallback if calibration NLL does not improve. Report clean and fixed synthetic corruptions (right shift 3 pixels, dimming by .5, additive Gaussian noise SD .15 and clipping with fixed seed). Do not refit T on corrupted or held-out inputs. Compare accuracy, mean confidence, NLL, multiclass Brier score (sum over classes, range 0–2), top-label ECE with 15 equal-width bins (right endpoint 1 in final bin), reliability bin counts and means. Temperature scaling preserves predicted classes; confidence changes do not guarantee improved ECE.

Selective prediction: separately choose raw and scaled confidence thresholds for at least 80% calibration coverage (ties retained); freeze both thresholds for every evaluation mode. Report achieved coverage and error rate conditional on acceptance (null when no acceptances). Neither coverage nor risk is guaranteed under distribution shift. The experiment measures sensitivity to specific corruptions, not detection of unknown classes or a safety certification. Six unit tests. First run completed.

```bash
pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
pip install numpy==2.2.6 scipy==1.15.2 scikit-learn==1.6.1
python labs/model-calibration/test_metrics.py
python labs/model-calibration/experiment.py --data /tmp/fashion --out /tmp/calibration
```

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/model-calibration.yml).

## Verified calibration result

[CI 48848968988](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48848968988) · [aggregate receipt](reports/calibration-20261212.json). Six tests passed. Temperature 1.00822. Clean ECE .012905 → .012799; shifted ECE .251355 → .249280; dim and noise ECE worsened. Shift accuracy .427667; scaled confidence .676947; frozen selective policy coverage .513667, conditional risk .410123. Clean coverage .779667, risk .079949. Temperature scaling did not materially address shift. Full reliability bins in the original artifact. No external validation.
