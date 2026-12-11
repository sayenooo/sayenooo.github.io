# Recommendation System — MovieLens research lab

A reproducible offline personalized movie-ranking experiment. This is the second AI engineering lab in the portfolio, not a commercial recommender.

**Dataset:** [MovieLens 100K, GroupLens](https://grouplens.org/datasets/movielens/100k/) — official 100,000 ratings, 943 users and 1,682 films. Follow the original dataset terms; the archive and individual ratings are not redistributed. No demographic variables are loaded. The archive MD5 is verified; SHA-256 fingerprints are retained. Cite Harper and Konstan, *The MovieLens Datasets: History and Context* (ACM TiiS, 2015), DOI 10.1145/2827872.

## Models

- Popularity: count of positive training ratings (>=4).
- Item-based collaborative filtering: sum of cosine similarities between previously liked films and candidates.
- Low-rank latent factors: rank-32 truncated SVD of the binary positive-feedback matrix. This is not a neural network or explicit rating prediction model.

## Evaluation

One global chronological 80% target split, with equal timestamps assigned to the future partition. All models see only past ratings. Rank the full training-known catalog excluding every film already rated by the user in training. Relevant items are future ratings >=4. Evaluate macro Precision, Recall, nDCG, Hit Rate, MRR at 10 and catalog coverage for warm users with at least one eligible future positive. Report cold-user/cold-item exclusions, since warm-only performance is not all-user performance. Fixed initial hyperparameters, no test tuning. Historical offline proxy; not live user satisfaction or causal lift.

## Run

Python 3.12, NumPy 2.2.6:

```bash
python -m pip install -r labs/recommendation-system/requirements.txt
python -m unittest discover -s labs/recommendation-system -p "test_*.py"
python labs/recommendation-system/experiment.py --output movielens-report.json
```

Use `--archive /path/to/ml-100k.zip` for a local copy. The workflow downloads the original archive and retains aggregate metrics only; no raw ratings or individual user records are committed or published. The implementation is AI-assisted. Initial results pending actual CI execution.
