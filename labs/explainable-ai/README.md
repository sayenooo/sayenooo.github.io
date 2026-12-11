# Explainable AI — attribution faithfulness

AI-assisted controlled study comparing Integrated Gradients (32 trapezoidal steps), Grad-CAM at the last convolutional ReLU, and exact grouped Shapley values (8 regions, all 256 coalitions, zero-pixel reference). Grouped Shapley is a baseline-specific cooperative-game attribution, not general conditional SHAP or a SHAP-library implementation. Train the existing CNN for six fixed epochs on 12,000 stratified Fashion-MNIST training images; evaluate 120 disjoint stratified images from the remaining official training partition. Other portfolio experiments may have used these images. Fix the target to each image's original predicted class, including wrong predictions.

Aggregate signed IG and positive Grad-CAM into the same 2×4 spatial grid as Shapley; delete regions in descending attribution order by replacing them with zero. Report first/half deletion logit drop and area under logit-drop curve versus eight random rankings per example. Larger drop is better only under this specified perturbation. Zeroing can create out-of-distribution inputs; this is not proof of causal explanations, human interpretability or a general method ranking. Check IG and exact Shapley completeness against target logit difference from zero. Compare IG region rankings against an untrained same-architecture model via Spearman correlation (limited parameter-randomization sanity check, not a full cascading randomization study). Four contract tests. First run pending.

```bash
pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
pip install numpy==2.2.6 scipy==1.15.2 scikit-learn==1.6.1
python labs/explainable-ai/test_attribution.py
python labs/explainable-ai/experiment.py --data /tmp/fashion --out /tmp/xai
```

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/explainable-ai.yml).
