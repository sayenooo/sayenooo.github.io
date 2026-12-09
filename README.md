# Zhansaya Kenzhalieva — engineering portfolio

Public site: https://sayenooo.github.io/

Static HTML, CSS and JavaScript. No build step is required. The site contains 11 content pages: a homepage, six project case studies, HealthCar research demo, resume, visual showcase and academic achievements.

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
node scripts/browser_check.mjs
```

The static checks cover internal targets and anchors, page metadata, image alt text, sitemap coverage and JavaScript syntax. Browser smoke checks cover 11 routes at desktop and mobile widths, homepage filters, theme persistence, text CV availability, model selection, showcase filters and the research dashboard's previous/next controls. External media are deliberately blocked in the browser smoke test to isolate local behavior. Check video playback and external images separately on the published site.

## Evidence and maintenance

Project metrics describe their specific documented academic experiments or engineering test scenarios, not production performance. The original repository links provide provenance. Official certificate scans, a dedicated PDF CV and original ActivityMap screenshots are not currently published. The resume supports browser print-to-PDF. The showcase video is the published cinematic preview, not the final HD render.

Keep project content synchronized with its source repository, rerun the checks after changes, and verify the GitHub Pages deployment. GitHub Actions success is distinct from an independent live-site or Lighthouse audit.
