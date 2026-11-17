# Technology and upstream options

Status: proposed defaults for prototype, not installed dependencies. Updated: 2026-11-17.

## Baseline

| Area | Proposed choice | Tradeoff / validation |
| --- | --- | --- |
| Desktop | Electron + TypeScript + React | Consistent Chromium surface; measure memory/startup and maintain runtime updates |
| Source browser | WebContentsView | Separate remote view from trusted UI; verify sessions/acquisition on target sites |
| Engine | Python worker | Good OCR/AI ecosystem; validate per-OS packaging and model runtime compatibility |
| Control protocol | JSON-RPC over stdio | No local HTTP server for core; validate framing, logs, cancellation, and large-asset references |
| Canonical data | SQLite, one worker writer | Simple local ownership; add migrations/backups with implementation |
| Media | Local content-addressed file store | Preserve sources; control cache growth and decoded-image memory |
| OCR baseline | PaddleOCR detection; manga-ocr for Japanese; PP-OCRv5 configurations for Chinese/Korean | Not a quality conclusion; mixed scripts/artistic text need evaluation |
| Translation | Direct provider SDKs behind one interface | Verify image/schema/context capabilities per provider |
| Retrieval experiment | Qdrant local | Avoid mandatory server; benchmark filtering, size, and ownership behavior |
| Embedding experiment | Qwen3-Embedding-0.6B with BGE-M3 comparison | Load on demand; measure target-language and story-query quality |
| Reader lettering | Application-owned geometry solver and render plan; Chromium/SVG/Canvas candidate renderer | Measure real glyphs; share plan with export; engine boundary needs a spike |
| Novel web extraction | Domain adapter, Readability fallback | General article extraction is not complete chapter discovery |
| EPUB later | Evaluate foliate-js behind adapter | Pin revision; upstream documents API instability |

No model/provider, exact font set, layout backend, dependency versions, or platform minimums are locked before prototype results.

## Why Electron is currently preferred

The latest product direction includes opening remote sources and a right-hand app tools panel. Electron exposes WebContentsView and a bundled browser runtime. Tauri remains a valid alternative, particularly if the source browser is removed; its platform WebViews need a separate compatibility evaluation.

This is not a claim that Electron uses less RAM or that all sites work inside it.

## Upstream assessment

| Upstream | Verified documentation facts | Proposed use |
| --- | --- | --- |
| Electron React Boilerplate | Electron/React/TypeScript foundation; MIT | Leading starter candidate for a future scaffold |
| Min Browser | Electron browser; Apache-2.0 | Compare if full browser features are required |
| Comic Translate | Python/PySide6 pipeline and editor; Apache-2.0 repository license | Study or selectively integrate after code/dependency review |
| BallonsTranslator | Context, glossary, visual memory and typesetting documented | Research reference, not assumed integration |
| manga-image-translator | OCR/cleanup/render pipeline; GPL-3.0 repository license | Research reference; deliberate licensing decision before reuse |
| Wexond browser-base | Repository archived in 2023 | Not the default starter |

This repository is a new documentation repository. It is not a fork of any of these projects. No upstream runtime code has been copied. Creating a starter-based project later is distinct from preserving a long-lived fork relationship.

## Framework restraint

LangChain is not necessary to implement retrieval plus provider calls. Begin with explicit pipeline stages, schemas, and durable job state. Evaluate LangGraph if interrupts, resume, branching, and review state become complex enough to justify it.

A separate model per role is not required. Separate discovery, screening, and quality assessment as stages; same-model calls are a baseline, selective escalation is an experiment.

Defer graph DB, Redis/Celery, server accounts, mandatory cloud storage, image embeddings, custom training, and fine-tuning until a demonstrated need exists. A SQL representation can model relationships without a graph database.

## Packaging and implementation checks

- Prototype current supported OS first; release OS order is open.
- Test Python/OCR dependencies and download paths on each intended platform.
- Pin selected models and package versions only after compatibility checks.
- Do not install every OCR/embedding model at startup; use explicit download/cache policy.
- Keep keys in a suitable OS-backed credential store, not renderer source or project exports.
- Review original code, dependencies, fonts, weights, and datasets as separate license inventories.

Primary sources and comparison limitations are in the [reference index](../research/REFERENCES.md). Pending choices are in the [decision register](../decisions/DECISIONS.md).
