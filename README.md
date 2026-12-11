# Zhansaya Kenzhalieva — engineering portfolio

Public site: https://sayenooo.github.io/

Dream Portfolio (approved V4 design). Static HTML, CSS and JavaScript. The main page and `/dream/` preserve the approved visual layout and six original sections. The expanded V10 experience, including research hub, visual gallery and three browser ML demonstrations, is available separately at `/studio/`. The older recruiter edition is preserved at `/legacy/`. All project case studies and downloadable PDF CV remain available.

## AI engineering labs — start here

| Lab | Source and setup | Verified evaluation |
| --- | --- | --- |
| Document Assistant | [RAG and retrieval](labs/document-assistant/README.md) | [SciFact BM25](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48807368453); [Qwen multi-document tests](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48812428074) |
| Recommendation System | [MovieLens models and local UI](labs/recommendation-system/README.md) | [Cold-start benchmark](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48816040975); [browser acceptance](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48816357599) |
| End-to-End MLOps | [Training, inference, registry and Docker](labs/mlops/README.md) | [Model lifecycle](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48818171433); [container checks](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48818171440) |
| Transformer from scratch | [Causal attention and contextual recall](labs/transformer-from-scratch/README.md) | [Benchmark CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/transformer-recall.yml) — first execution pending |
| Computer Vision | [Training](labs/computer-vision/README.md) · [Local inference](labs/computer-vision-demo/README.md) | [CNN benchmark](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48818852130); [robustness and browser checks](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48820287120) |

These AI-assisted engineering labs live alongside the static portfolio, but the MovieLens, MLOps and vision demos require local runtimes and/or downloaded artifacts. They are not hosted APIs. The Document Assistant browser retrieval demo is available on the static site; local generation requires Ollama. See the individual READMEs for setup, limitations and dataset terms. The cancelled SciFact dense/hybrid run is not counted as a completed benchmark.

## Run locally

```bash
python -m http.server 8000
```

Open http://localhost:8000/. Use a server rather than opening files directly so that root-relative resources resolve correctly.

## Release checks

Requirements: Python 3.12 and Node.js 22.

```bash
python scripts/check_site.py
npm install --no-save --no-package-lock playwright@1.56.1
npx playwright install chromium
```

With the local HTTP server running, use a second terminal:

```bash
node scripts/test_playground.mjs
node scripts/test_neural.mjs
node scripts/browser_check.mjs
```

The static checks cover internal targets and anchors, page metadata, image alt text, language and viewport, skip links, ARIA control references, external-link safety, sitemap coverage and JavaScript syntax. Browser smoke checks cover 15 routes at desktop (1440 px) and mobile (390 px) widths, homepage recruiter shortcuts and contact sharing, search and filters, visual previews, grid/list layouts, theme persistence, text CV availability and printable resume layout, case-study workflow controls and keyboard navigation, sharing feedback, model selection, showcase filters and the research dashboard's previous/next controls. External media are deliberately blocked in the browser smoke test to isolate local behavior. Check video playback and external images separately on the published site.

## Approved visual baseline

The primary homepage and `/dream/` are locked to the approved V4 design. `scripts/approved_design.json` records Git blob hashes of the exact CSS, hero and navigation, plus section order. The static CI check fails when these change. Update this baseline only after explicit design approval. Experimental features belong in `/studio/`; do not change the approved homepage as part of unrelated work. This is a source-level safeguard, not a pixel-perfect screenshot comparison or enforced branch protection.

## Design and maintenance

The approved Dream homepage retains its original inline V4 styles and interactions. The separate studio uses `assets/dream.css`, `assets/dream.js`, and local ML modules. The classic homepage uses `assets/home.css` and `assets/home.js`; the remaining pages share the palette and interaction styles in `assets/portfolio.css`. Case studies use shared layout and workflow assets. The site honors reduced-motion preferences. GitHub Actions runs the static and browser checks on the supported Ubuntu runner.

## Evidence and maintenance

Project metrics describe their specific documented academic experiments or engineering test scenarios, not production performance. The original repository links provide provenance. Official certificate scans and original ActivityMap screenshots are not currently published. A compact one-page PDF CV is available at `/resume/Zhansaya_Kenzhalieva_Resume.pdf`; the detailed web resume also supports print-to-PDF. The showcase video is the published cinematic preview, not the final HD render.

Keep project content synchronized with its source repository, rerun the checks after changes, and verify the GitHub Pages deployment. GitHub Actions success is distinct from an independent live-site or Lighthouse audit.

## Public repository security check

[Public secret-pattern audit](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/public-secret-audit.yml) checks the current default branches of eight public repositories. It scans tracked UTF-8 text files up to 5 MiB for a small set of recognizable key and token formats; only paths, line numbers and rule names are reported. The script does not execute cloned project code. A match requires human review, and zero matches does not prove the absence of secrets. Git history, binary documents, large files, other branches, generic passwords and untracked content are outside scope. Private coursework and competition repositories are excluded. [Initial audit](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48827891794) completed with a nonzero status: 3,461 text files scanned across eight repositories, 182 files skipped, and one match. Review confirmed the match is an opening PEM marker in an ActivityMap negative test fixture, not key material. [Redacted evidence and review](reports/public-secret-audit-20261212.json). The original failing result is retained; no blanket test exclusion is applied. Historical Chess key exposure and private coursework credential fields remain separate remediation items.

## Contributing and responsible use

[Contribution guidelines](CONTRIBUTING.md) · [Security reporting](SECURITY.md). Reproduction and issue templates are available. No repository-wide open-source license is asserted; public visibility is not permission to redistribute third-party assets or datasets.
