# Decision register

Updated: 2026-11-17. This register separates user-discussed requirements from implementation proposals. Nothing here claims a running implementation.

## Status meanings

- **Captured requirement**: explicit objective or clarification from the project discussion.
- **Proposed baseline**: recommended starting point; prototype/user direction can change it.
- **Open**: unresolved choice; do not silently treat it as settled.
- **Deferred**: outside initial delivery; reconsider with evidence.
- **Implemented**: requires actual code and verification. No runtime decision currently has this status.

## Product and behavior

| ID | Status | Direction |
| --- | --- | --- |
| D-001 | Captured requirement | AI translation for Manga and Novel, multiple source/target languages |
| D-002 | Captured requirement | Context, terminology, character voice and xưng hô continuity across chapters |
| D-003 | Captured requirement | Translate without an existing target-language edition |
| D-004 | Captured requirement | Support original and relay editions with honest provenance |
| D-005 | Captured requirement | Automatic end-to-end reader flow without expert terminology/layout questions |
| D-006 | Captured requirement | Automatic dialogue lettering with source-derived emphasis and readable fallback |
| D-007 | Captured requirement | Reader and advanced-editor functionality are distinct and connected |
| D-008 | Captured requirement | Open/public GitHub project and documented project foundation |
| D-009 | Proposed baseline | Everyday readers are primary, with optional deeper editing of the same project |
| D-010 | Proposed baseline | Browser-like workspace with source/reader center and collapsible right tools panel |
| D-011 | Proposed baseline | Initial pilot focuses on Manga; shared engine keeps Novel scope alive |

## Architecture and data

| ID | Status | Direction / rationale |
| --- | --- | --- |
| D-020 | Proposed baseline | Desktop first, URL/file entry; extension later |
| D-021 | Proposed baseline | Electron + React + TypeScript, Python worker, JSON-RPC stdio |
| D-022 | Proposed baseline | SQLite canonical records, local file assets, rebuildable retrieval index |
| D-023 | Proposed baseline | MangaDex first connector; API existence established, live integration details still to verify |
| D-024 | Proposed baseline | Structured memory + translation memory + selective RAG, not vector-only memory |
| D-025 | Proposed baseline | Qdrant local experiment; Qwen3-Embedding-0.6B vs BGE-M3 evaluation |
| D-026 | Proposed baseline | PaddleOCR/manga-ocr routing, with measured alternatives |
| D-027 | Proposed baseline | Provider SDK interface, no mandatory LangChain |
| D-028 | Proposed baseline | Discovery screening plus separate assessment stage; no mandatory separate model per role |
| D-029 | Proposed baseline | Versioned optional knowledge packs; local projects work without VPS |
| D-030 | Proposed baseline | Immutable source + cleanup + text layers; app controls geometry/rendering |
| D-031 | Proposed baseline | Story claims and address rules retain evidence, revisions and knowledge boundaries |
| D-032 | Proposed baseline | Sources stored separately from eligibility as curated reference data |
| D-033 | Proposed baseline | Bootstrap uses Apache-2.0 for original project contributions; external material keeps its terms |

## Open choices

| ID | Question | Evidence / next action |
| --- | --- | --- |
| O-001 | Which translation/VLM provider and model is default? | Compare actual language tracks, coverage, quality, latency and cost |
| O-002 | User-supplied API keys or optional hosted access? | Onboarding/cost/operations study; do not promise either service yet |
| O-003 | Which starter/upstream should runtime code use? | Prototype minimal source view + reader + worker; no fork performed |
| O-004 | Which layout/cleanup/font stack is good enough? | Synthetic and eligible real-page fixtures, glyph support, visual QA |
| O-005 | Which OS ships first and what are minimum resources? | Packaging/performance measurements |
| O-006 | Which additional domains, dictionaries and language pairs? | Source-specific capability, access terms, quality and maintenance |
| O-007 | What release quality thresholds are appropriate? | Pilot + bilingual review; no invented universal quality score |
| O-008 | What export formats and shared-pack governance? | User research, provenance and redistribution requirements |
| O-009 | What exact schema/migration and IPC definitions? | Implement after architecture spike; logical model is not migration |

## Deferred

Companion extension; account/sync service; VPS-based pack catalog; collaborative scanlation suite; advanced redraw/SFX lettering; production PSD export; image embeddings; custom training/fine-tuning; graph DB; paid products and centralized manga hosting.

Ordinary automatic typesetting and limited source-text cleanup are **not** deferred. Highly artistic reconstruction and professional export are the deferred parts.

## Historical clarifications

- Earlier research suggested postponing inpainting/typesetting broadly. Later discussion made ordinary automatic lettering core scope; [rendering](../architecture/TEXT_RENDERING.md) owns the current requirement.
- Tooling failure to open MangaDex docs did not mean the API was uncertain. MangaDex's public API exists and is the first connector proposed.
- Source OCR locates/reads text; cleanup removes it. A cleaned image is not a recovered raw original.
- Search/discovery and quality assessment are distinct functions, not evidence that separate specialized models must be trained.
- Repository creation does not implement the application or choose/fork a starter by implication.

Changes to status or direction should add rationale/evidence and update the owning document rather than silently overwriting historical assumptions.
