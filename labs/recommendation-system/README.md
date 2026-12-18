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

Use `--archive /path/to/ml-100k.zip` for a local copy. The workflow downloads the original archive and retains aggregate metrics only; no raw ratings or individual user records are committed or published. The implementation is developed using AI tools. Initial results pending actual CI execution.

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

## Cold-start experiment and hybrid ranking (v0.3)

The new `hybrid` method fuses popularity, item-CF and SVD seed-projection ranks using equal-weight RRF with constant 60. It is available in the local demo. The cold-start protocol fits all models exclusively on the original global training partition and uses users absent from training. Reveal 1, 3 or 5 earliest known positive films (ties use item-ID order only for deterministic seed selection); exclude all rated items through the seed boundary and evaluate strictly later positive ratings in the training catalog. Compare all four methods on identical eligible users within each seed count. Cohorts can differ across seed counts, so do not attribute cross-cohort differences causally to onboarding length. No cold-start scores claimed before execution. The settings were chosen after examining the warm-user benchmark; this is exploratory cold-start evaluation, not independent prospective validation.

```bash
python labs/recommendation-system/cold_start.py --output cold-start.json
```

Previous benchmark and ten unit tests passed in [run 48815602619](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48815602619). Portfolio QA failed before browser tests because packages.microsoft.com returned HTTP 403 during Playwright dependency installation. The hosted runner now installs Chromium without apt dependency refresh; actual browser execution still must pass.

## Verified cold-start results

[Aggregate receipt](reports/cold-start-20261211.json) · [CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48816040975).

| nDCG@10 | 1 seed (192 users) | 3 seeds (192 users) | 5 seeds (188 users) |
| --- | ---: | ---: | ---: |
| Popularity | .322030 | .310804 | .304423 |
| Item-CF | .285538 | .330369 | .339064 |
| SVD-32 | .269678 | .278129 | .269641 |
| Hybrid RRF | .318449 | .336735 | .336299 |

With three seeds, Hybrid has nDCG .336735 (+8.34% relative to popularity .310804), Hit@10 .932292 (179/192), recall .120180 and MRR .603249. Item-CF has higher recall .124744. Popularity leads nDCG with one seed and Item-CF with five seeds; no universal winner. These exploratory offline cohorts and future targets differ by seed count; no causal improvement from increasing onboarding length is established. The 14 unit tests and both benchmarks passed. The demo keeps Hybrid as an available option, not a universally validated production default.

## Browser acceptance

The separate workflow `movielens-browser.yml` downloads and verifies the official archive locally, launches the loopback demo and exercises the real UI on desktop and mobile. It tests catalog search, selected seed exclusion, all four engines, invalid API input and responsive overflow. No screenshots containing dataset titles are published. The actual result is pending until the workflow runs.

### Confirmed local demo acceptance

[Desktop/mobile browser CI](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48816357599), [14 unit tests and benchmark replay](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48816357640), [portfolio QA](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48816357575) passed on revision 19d38bfd. v0.4 research prototype accepted for local demonstration. No live deployment, commercial acceptance or causal online recommendation lift claimed. Cold-start benchmark remains exploratory.
