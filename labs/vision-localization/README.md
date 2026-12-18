# Multi-object localization and semantic segmentation

developed using AI tools controlled computer vision study. Use real Fashion-MNIST clothing images to compose 64×64 synthetic scenes with one to three objects, at most one per 32×32 grid cell. A source pixel above 32/255 defines the foreground mask; tight boxes are derived from that mask. Background includes noise and distractor squares. No natural-scene, unrestricted object detection or instance segmentation claim.

The existing checksum-verifying Fashion-MNIST downloader is reused. Fixed 2,048 train / 384 validation / 768 test scenes; source image indices are not reused within a partition, train/validation source sets disjoint, test uses the official test images. Retain source index hashes. No raw images uploaded.

Two models: plain encoder-decoder baseline and skip-connected variant (U-Net-style, not original U-Net). Both share a four-cell objectness/class/box head and binary semantic mask head. Six fixed epochs, AdamW, identical data and seed; compare final checkpoints. Joint BCE objectness, class CE, smooth L1 box regression and mask BCE. Detection AP ranks every cell by objectness × class probability, matches same-class boxes one-to-one per image, integrates interpolated precision-recall, macro-averages present classes. Report AP@0.50/0.75, occupied-cell class accuracy and box IoU, global binary mask IoU/Dice. AP here is not COCO mAP. Four tests cover geometry, duplicate matching, masks and gradients. No threshold tuning on test.

```bash
pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
pip install numpy==2.2.6 scikit-learn==1.6.1
python labs/vision-localization/test_vision.py
python labs/vision-localization/experiment.py --data /tmp/fashion --out /tmp/vision-localization
```

[CI workflow](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/vision-localization.yml). Initial execution completed.

## Verified results

[CI 48842968763](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48842968763) · [receipt](reports/vision-20261212.json). Four tests passed. On 768 scenes containing 1,517 objects, plain/skip mask IoU .82312/.92128, Dice .90298/.95903, AP50 .31558/.33533 and AP75 .03155/.04270. The skip model has lower occupied-cell classification accuracy (.55570 vs .56823). Segmentation improves substantially; strict localization remains weak. No general natural-scene or COCO claim. Weights retained in original CI artifact.
