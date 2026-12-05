# Contributing to MangaT

This repository contains the Qt prototype, Chrome companion, build tools, and public documentation. Read the [documentation router](docs/README.md), [status](docs/work/STATUS.md), and [decision register](docs/decisions/DECISIONS.md) before proposing changes.

## Useful contributions now

- Correct requirements or technical claims with primary-source evidence.
- Describe a translation, OCR, lettering, or source-integration failure reproducibly.
- Compare a proposed approach against a documented baseline.
- Improve the reader/editor workflow without requiring readers to answer expert questions.
- Contribute small synthetic or explicitly redistributable evaluation fixtures.

Do not upload manga pages, translation corpora, model weights, personal libraries, browser sessions, or credentials without establishing that they belong in the public project. A public URL alone is not a redistribution license.

## Change workflow

1. Identify the requirement or roadmap task and the owning document.
2. State whether the change is a requirement, proposal, experiment, or implemented behavior.
3. Make a focused change on a branch, using `codex/` for agent-created branches by default.
4. Update affected documentation and record material tradeoffs.
5. Run the available checks and include their results in the pull request.

For documentation:

```sh
python3 scripts/check_docs.py
git diff --check
```

App and extension changes belong in the [runtime fork](https://github.com/TaiThanDen/manga-translator-ui). Follow the [installation guide](docs/INSTALL.md) and run the relevant tests in the fork's `test/` directory before submitting changes. Record any platform, browser or provider behavior you verified.

## Evidence and review

Keep provider/version, source language, target language, edition provenance, and evaluation method with results. Model self-scores are not a substitute for verified bilingual review. Separate prototype observations from claims about all manga or all languages.

## Licensing

Original contributions use [Apache-2.0](LICENSE). Submit only material you have the right to contribute. Third-party code, dictionaries, datasets, fonts, and model weights retain separate terms and attribution; record them before integration.
