# Zhansaya Kenzhalieva — Junior AI / ML Engineer

Public site: https://sayenooo.github.io/

**[CV (PDF)](https://github.com/sayenooo/sayenooo.github.io/raw/0d9b7f5902b31ff83c619abe9323cc25c617e4ee/resume/Zhansaya_Kenzhalieva_CV.pdf)** · [GitHub profile](https://github.com/sayenooo)

Applied ML · LLM Engineering · ML Systems · Credit Risk. ML Engineer Intern — Acredit (Jun–Dec 2026). KBTU, BSc Information Systems (expected 2028); GPA 3.7/4.0 (self-reported); Fall 2026 exchange at Sejong University. The five featured CV projects are academic and research engineering work, distinct from the professional internship.

**[Main portfolio](https://sayenooo.github.io/)** · [Digital Studio — interactive edition](https://sayenooo.github.io/quest/#portfolio) · [Five-game arcade entrance](https://sayenooo.github.io/quest/) · [Studio maintenance guide](quest/README.md)

The Digital Studio includes four shareable project notebooks, a project collection, research notes, KNN and K-means demonstrations, global search and a local rule-based guide. The direct link opens the portfolio without requiring the games.

Dream Portfolio (approved V4 design). Static HTML, CSS and JavaScript. The main page and `/dream/` preserve the approved visual layout and six original sections. The expanded V10 experience, including research hub, visual gallery and three browser ML demonstrations, is available separately at `/studio/`. The older recruiter edition is preserved at `/legacy/`. All project case studies remain available. The approved public CV is available at `/resume/` and as a direct PDF download.

## AI engineering labs — start here

**[ML/AI research laboratory](labs/README.md)** — 18 source-linked labs with retained metrics, original CI runs, negative findings, and explicit limitations. [Machine-readable benchmark index](labs/benchmarks.json) · [Evidence integrity checker](scripts/check_lab_evidence.py).

The browser Document Assistant is lexical-only. Other model demonstrations may require local runtimes or downloaded artifacts; they are not hosted production APIs. Earlier cancelled/negative results remain documented. The interactive studio is separate from the approved main page.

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

The static checks cover internal targets and anchors, page metadata, image alt text, language and viewport, skip links, ARIA control references, external-link safety, sitemap coverage and JavaScript syntax. Browser smoke checks cover the public routes at desktop (1440 px) and mobile (390 px) widths, homepage recruiter shortcuts and contact sharing, search and filters, visual previews, grid/list layouts, theme persistence, direct CV downloads and integrity verification, case-study workflow controls and keyboard navigation, sharing feedback, model selection, showcase filters and the research dashboard's previous/next controls. External media are deliberately blocked in the browser smoke test to isolate local behavior. Check video playback and external images separately on the published site.

## Design and maintenance

The approved Dream homepage retains its original inline V4 styles and interactions. The separate studio uses `assets/dream.css`, `assets/dream.js`, and local ML modules. The classic homepage uses `assets/home.css` and `assets/home.js`; the remaining pages share the palette and interaction styles in `assets/portfolio.css`. Case studies use shared layout and workflow assets. The site honors reduced-motion preferences. GitHub Actions runs the static and browser checks on the supported Ubuntu runner.

## Evidence and maintenance

Project metrics describe their specific documented academic experiments or engineering test scenarios, not production performance. The original repository links provide provenance. Official certificate scans and original ActivityMap screenshots are not currently published. All public CV links point to the approved PDF; its checksum is verified in QA. The showcase video is the published cinematic preview, not the final HD render.

Keep project content synchronized with its source repository, rerun the checks after changes, and verify the GitHub Pages deployment. GitHub Actions success is distinct from an independent live-site or Lighthouse audit.

## Public repository security check

[Public secret-pattern audit](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/public-secret-audit.yml) checks the current default branches of eight public repositories. It scans tracked UTF-8 text files up to 5 MiB for a small set of recognizable key and token formats; only paths, line numbers and rule names are reported. The script does not execute cloned project code. A match requires human review, and zero matches does not prove the absence of secrets. Git history, binary documents, large files, other branches, generic passwords and untracked content are outside scope. Private coursework and competition repositories are excluded. [Initial audit](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48827891794) completed with a nonzero status: 3,461 text files scanned across eight repositories, 182 files skipped, and one match. Review confirmed the match is an opening PEM marker in an ActivityMap negative test fixture, not key material. [Redacted evidence and review](reports/public-secret-audit-20261212.json). The original failing result is retained; no blanket test exclusion is applied. Historical Chess key exposure and private coursework credential fields remain separate remediation items.

## Public Git history audit — 18 December 2026

[History and current snapshot audit](https://github.com/sayenooo/sayenooo.github.io/actions/runs/50234369644) scanned all nine public repositories, with zero scan errors. It reported 63 historical matches (43 distinct values) and 56 current-snapshot matches (41 distinct values). The current Google-format test literal and truncated documentation examples were replaced; the former did not remain in the current snapshots. Reviewed remaining current matches consist of scientific record identifiers, SHA-256 provenance checksums, explicitly public client configuration and test fixtures. These observations are scoped to the reviewed snapshots, not an assertion that every credential has been revoked. No secret values or finding locations are published.

Credential revocation and any necessary history remediation remain open; the historical scanner continues to fail on unresolved matches. No blanket exclusions, history rewrite or production credential changes were made. A successful portfolio QA is independent of this security result.

## Contributing and responsible use

[Contribution guidelines](CONTRIBUTING.md) · [Security reporting](SECURITY.md). Reproduction and issue templates are available. No repository-wide open-source license is asserted; public visibility is not permission to redistribute third-party assets or datasets.
