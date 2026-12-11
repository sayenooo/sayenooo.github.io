# Fashion-MNIST local inference demo

Companion to [the training lab](../computer-vision/). Kept in a separate directory so changes to the demo do not restart the ongoing training job. The demo loads the two trained state dictionaries from a successful benchmark artifact, checks their SHA-256 against its report, uses weights-only loading, verifies class order and finite parameters. Trust the originating artifact/report; checksum integrity is not signature verification.

Install the CPU PyTorch and NumPy/scikit-learn dependencies documented in the training lab. Download the artifact from a successful benchmark run, extract it locally, and launch:

```bash
python labs/computer-vision-demo/app.py --artifacts /path/to/extracted/artifact
```

Open http://127.0.0.1:8767/ . Select a PNG/JPEG image under 5 MB, optionally invert colors and choose CNN or linear. The browser sends only the 784 preprocessed pixel values to the loopback server, which does not persist them. Ordinary images, arbitrary backgrounds and non-apparel inputs are out of the evaluated domain; softmax scores are uncalibrated. No public deployment.

Three contract tests use synthetic randomly initialized models, not training results. A separate workflow is configured to run after successful training on main (also manually dispatchable with a successful run ID), loads real trained weights and performs desktop/mobile browser checks on a synthetic geometric image. This checks functionality, not accuracy. No acceptance claimed until the CI succeeds.
