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

## Verified initial results

[Aggregate receipt](reports/movielens-20261211.json) · [Successful CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48815004886).

| Method | Precision@10 | Recall@10 | nDCG@10 | Hit@10 | MRR@10 | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Popularity | .127368 | .107818 | .159585 | .494737 | .240731 | .045792 |
| Item-CF | .132632 | .066155 | .148600 | .389474 | .247001 | .090347 |
| SVD-32 | .112632 | .098953 | .142914 | .484211 | .250961 | .193069 |

79,999 training and 20,001 test events, 95 evaluable warm users, 1,571 eligible future positives. Of 11,303 positive test events, 9,691 are excluded because the user was unseen in training and 41 due to unseen items for warm users. Popularity leads nDCG/recall; SVD leads coverage. These are warm-user results, not performance for new users or all MovieLens users. Coverage is the fraction of training-known movies appearing in any evaluated recommendation list, not intra-list diversity.

## Local interactive demo (v0.2)

Download the original [MovieLens archive](https://files.grouplens.org/datasets/movielens/ml-100k.zip) yourself and keep it outside the public checkout. Run:

```bash
python -m pip install -r labs/recommendation-system/requirements.txt
python labs/recommendation-system/app.py --archive /path/to/ml-100k.zip
```

Open http://127.0.0.1:8765/ . The loopback-only application builds the catalog and model from the verified archive, searches titles, takes up to 20 selected films and ranks unseen films using popularity, item cosine similarity or SVD seed projection. No credentials, external requests at inference, user IDs, or persistent preference storage. The seed-profile demo is distinct from the offline warm-user evaluation and has not been benchmarked for new-user accuracy. Data and titles are loaded locally and not republished. Five additional unit tests cover ranking, search and input validation. Browser and runtime acceptance remain pending.
