# Contributing and reproduction

This repository contains a personal engineering portfolio and AI-assisted educational research labs. Issues and reproducibility reports are welcome.

## Before a change

1. Identify the affected lab or site route and read its README.
2. Reproduce the issue against a named commit, using an isolated environment.
3. Preserve original datasets, source attribution and train/validation/test boundaries. Never tune on the official test split.
4. Keep credentials, private records and downloaded restricted datasets out of commits and issue attachments.

## Pull requests

Keep changes focused. Document the motivation, test commands, actual results, known limitations and AI-assisted changes when relevant. Distinguish synthetic fixtures, offline benchmarks and local acceptance from production evidence. Do not change published metrics without a retained result and clear protocol.

For portfolio changes run `python scripts/check_site.py` and the browser checks in README. For lab changes run that lab's documented checks. Do not claim a check passed unless executed.

## Rights and scope

Public visibility does not by itself grant permission to redistribute code, data, media or third-party materials. No repository-wide open-source license is asserted here. Verify applicable rights and dataset terms before reuse. A proposed contribution must not include material you lack permission to share.
