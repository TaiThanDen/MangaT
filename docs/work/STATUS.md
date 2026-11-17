# Project status

Updated: 2026-11-17.

## Current state

MangaT is in product definition and architecture planning. This repository contains consolidated project documents and a documentation checker. There is no runnable app, implemented API connector, model integration, bundled database, production service, or benchmark result.

## Foundation work

| Task | State |
| --- | --- |
| DOCS-001 — consolidate discussion | Complete: 22 Markdown documents, reviewed requirements/proposals, local documentation validation passed |
| REPO-001 — Git/GitHub bootstrap | Complete: local Git and public [TaiThanDen/MangaT](https://github.com/TaiThanDen/MangaT), main published and verified through GitHub API |

## Captured priorities

- Reader flow with optional advanced editing of the same project.
- Automatic translation/lettering without expert questions during reading.
- Original/relay source provenance, cultural terms, address/voice continuity and evidence.
- Browser-style workspace with a source/reader center and a right tools panel proposed.
- Local projects with optional shared knowledge packs; no mandatory VPS.

## Proposed technical baseline

Electron/TypeScript/React, Python worker, SQLite/assets, SDK provider adapters, selective retrieval. MangaDex is the proposed first connector. OCR, rendering, embeddings, provider/model, starter selection and OS support require prototype validation.

No browser/translator upstream has been forked. No third-party runtime code, manga pages, personal screenshots, model weights, keys or session data are part of the bootstrap documents.

## Next implementation step

SPIKE-001: evaluate the starter by opening a supported source surface, importing one image into a managed reader, and controlling a small worker task from the sidebar. Do not begin the full feature catalog before proving that boundary.

## Verification boundary

Documentation checks validate local links, basic formatting and public artifact structure. They do not verify live MangaDex integration, OCR quality, typography, translation accuracy or application performance.

Bootstrap review: 26 public files; local Markdown targets and formatting passed; checker Python syntax passed; intended public files contain no detected token/private-key/private-host-path markers. Ignore rules cover local agent/cloud state, credentials, libraries, models and generated databases. This targeted publication review is not a comprehensive security audit.

The initial documentation baseline commit `1860f62` was verified remotely with all 26 files. This status update records that verification; subsequent commits may update the documents independently.

See [roadmap](ROADMAP.md), [decision register](../decisions/DECISIONS.md), and [evaluation plan](../quality/EVALUATION.md).
