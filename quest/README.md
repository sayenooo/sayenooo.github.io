# Zhansaya's Digital Studio & ML Quest

Public entry: https://sayenooo.github.io/quest/  
Direct portfolio: https://sayenooo.github.io/quest/#portfolio

Stable release: [V29 verification record](RELEASE_V29.md).

## Structure

- `index.html`: five-game entrance, studio chapters and project notebooks.
- `style.css`, `game.mjs`, `core.mjs`, `arcade.mjs`, `arcade-core.mjs`, `sound.mjs`: game presentation, mechanics and original synthesized sounds.
- `personal.css`, `personal.mjs`: studio presentation, hash navigation, project filtering, search and interactive lab.
- `guide-core.mjs`: local rule-based portfolio guide; no LLM or external API.
- `healthcar-evidence.mjs`, `ml-systems-evidence.mjs`, `language-evidence.mjs`: retained aggregate research data; the explorers are not live inference.
- `gradient-core.mjs`, `test-gradient.mjs`: deterministic scalar quadratic optimization playground and numerical tests.
- `test-evidence.mjs`: numerical regression tests against local source receipts, plus retained HealthCar report values. Imported by browser QA. Run `node quest/test-evidence.mjs` independently.
- `portrait.jpg`: shared public portrait asset. Replace this single file to update both portrait placements.

## Routes

`#portfolio`, `#work`, `#playground`, `#notes`, `#about`, `#contact`, `#case-healthcar`, `#case-ml-systems`, `#case-lora`, `#case-rag`.

All experiments in the interactive lab use synthetic educational data. Published research metrics retain their evaluation scope and limitations. No backend is required. The platformer animation loop is stopped while the portfolio is visible or the tab is hidden.

## Local development

From the repository root, run `python -m http.server 8000` and open http://localhost:8000/quest/. Run `node quest/test.mjs` for game unit tests. The repository's Portfolio QA workflow also checks links, syntax, desktop/mobile layouts and the full five-game campaign.

When modifying CSS, JavaScript or portrait, update the corresponding asset version in index.html. Keep the arcade and studio styles isolated. Never reintroduce withdrawn CV links or excluded work history.
