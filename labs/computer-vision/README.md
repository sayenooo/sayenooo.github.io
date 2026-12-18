# Computer Vision — Fashion-MNIST v0.1

developed using AI tools portfolio engineering lab: image classification using a linear softmax baseline and a compact convolutional neural network implemented in PyTorch. Official [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) data: 60,000 training and 10,000 test grayscale 28×28 images, ten apparel classes. The original training set is split stratified into 50,000 train and 10,000 validation examples; the official test set remains separate. Downloaded gzip files are MD5-verified and SHA-256 fingerprints are recorded. Dataset files are not committed.

Fixed five epochs, seed 42, Adam learning rate .001, identical train/validation/test split and pixel scaling. Compare final-epoch models, accuracy, macro F1, per-class confusion matrices, parameter count, and validation learning curves. No test-driven tuning. CPU deterministic mode is enabled; cross-environment bitwise identity is not promised. No real-world clothing-recognition claim. The original dataset license and citation are documented upstream.

Run with Python 3.12:

```bash
pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
pip install numpy==2.2.6 scikit-learn==1.6.1
python -m unittest discover -s labs/computer-vision -p 'test_*.py'
python labs/computer-vision/experiment.py --data /tmp/fashion-data --out /tmp/fashion-artifacts
```

The workflow records metrics and state dictionaries; initial execution pending. Only load trusted model files (PyTorch weights-only deserialization when using the exported state dict). Interactive inference, corruption robustness and browser acceptance are future work.
