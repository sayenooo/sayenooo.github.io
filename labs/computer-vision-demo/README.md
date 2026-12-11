# Fashion-MNIST local inference demo

Companion to [the training lab](../computer-vision/). Kept in a separate directory so changes to the demo do not restart the ongoing training job. The demo loads the two trained state dictionaries from a successful benchmark artifact, checks their SHA-256 against its report, uses weights-only loading, verifies class order and finite parameters. Trust the originating artifact/report; checksum integrity is not signature verification.

Install the CPU PyTorch and NumPy/scikit-learn dependencies documented in the training lab. Download the artifact from a successful benchmark run, extract it locally, and launch:

```bash
python labs/computer-vision-demo/app.py --artifacts /path/to/extracted/artifact
```

Open http://127.0.0.1:8767/ . Select a PNG/JPEG image under 5 MB, optionally invert colors and choose CNN or linear. The browser sends only the 784 preprocessed pixel values to the loopback server, which does not persist them. Ordinary images, arbitrary backgrounds and non-apparel inputs are out of the evaluated domain; softmax scores are uncalibrated. No public deployment.

Three contract tests use synthetic randomly initialized models, not training results. A separate workflow is configured to run after successful training on main (also manually dispatchable with a successful run ID), loads real trained weights and performs desktop/mobile browser checks on a synthetic geometric image. This checks functionality, not accuracy. No acceptance claimed until the CI succeeds.

## Corruption sensitivity

The inference workflow also evaluates the saved models on the original 10,000 test images and three fixed synthetic corruptions: 3-pixel right shift with zero padding, 50% brightness and Gaussian noise SD 25 pixel levels. Clean results must replay exactly within 1e-9, and source and weight hashes are verified. No retraining or tuning. Exploratory sensitivity only; not external robustness validation. On push the workflow uses successful run 48818852130 unless an explicit run or successful upstream workflow supplies another ID. The local-only UI is named app.html to avoid advertising an unusable static GitHub Pages endpoint.

## Acceptance correction

Run [48819961102](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48819961102) passed six demo/corruption contract tests, artifact download and verified model loading, HTTP health, and desktop browser acceptance. Mobile overflow failed at width 390px. The grid now allows tracks and children to shrink, file/model controls are width constrained, and the robustness report is uploaded before browser acceptance so a UI failure does not discard completed measurements. Both mobile acceptance and robustness results remain unverified until the new run completes.

## Accepted local prototype v0.4

[Verified inference and browser run](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48820287120) · [Robustness receipt](reports/fashion-robustness-20261211.json). Six demo tests, trained-weight loading, clean replay, all corruption evaluations and desktop/mobile acceptance passed. Accuracy: linear clean 83.59%, shift 29.60%, dim 83.13%, noise 81.80%; CNN clean 88.64%, shift 45.85%, dim 86.60%, noise 80.67%. CNN loses 42.79 percentage points under the three-pixel shift and trails linear under the chosen Gaussian noise. These are substantial limitations. No ordinary-photo or production validation claim.
