# Transfer learning — ImageNet features vs random features

AI-assisted controlled natural-image classification study. [CIFAR-10](https://www.cs.toronto.edu/~kriz/cifar.html) through torchvision's checksum-verified loader. Fixed stratified 2,000 training / 500 development examples from official train and 2,000 examples from official test. No cross-split source reuse. Record indices hashes, archive SHA-256 if retained and pretrained weight SHA-256. No dataset redistribution.

Same MobileNetV3-Small feature architecture in both conditions, ImageNet-1K V1 weights (official torchvision download with hash check) versus random initialization. Freeze all parameters and use eval mode; resize both to 96×96 and apply identical ImageNet normalization. Global pooling gives 576 features. Train StandardScaler and multinomial logistic regression on training features only. Choose C from .1/1/10 by validation accuracy, ties smaller C. Both classifiers selected before any test evaluation. Report accuracy, macro F1, confusion matrices, classifier size, feature-extractor parameters, descriptive paired 2,000-replicate bootstrap of accuracy difference. This is frozen feature extraction / linear probing, not end-to-end fine-tuning. The small fixed subset and possible overlap with foundation pretraining limit inference. No accuracy improvement or production throughput claim.

```bash
pip install torch==2.6.0 torchvision==0.21.0 --index-url https://download.pytorch.org/whl/cpu
pip install numpy==2.2.6 scikit-learn==1.6.1
python labs/transfer-learning/test_transfer.py
python labs/transfer-learning/experiment.py --data /tmp/cifar10 --out /tmp/transfer
```

[CI workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/transfer-learning.yml). Initial execution pending.
