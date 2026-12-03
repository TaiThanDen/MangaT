# Roadmap

Status: proposed sequencing. A Prototype exists in a separate local `runtime/` checkout, but no task has met its exit evidence and none is Implemented. Task IDs are planning handles, not dates or delivery promises. Updated: 2026-11-30.

## Foundation

| Task | Deliverable | Exit evidence |
| --- | --- | --- |
| DOCS-001 | Consolidated requirements, architecture, data, rendering, evaluation and references | Documentation checks and content review |
| REPO-001 | Local Git and public GitHub repository | Local commit and verified remote publication |

## Phase 1 — prove the complete reading loop

| Task | Deliverable | Exit evidence |
| --- | --- | --- |
| SPIKE-001 | Select starter with source view + managed reader + sidebar | One source image imported; region selected; worker response displayed; no privileged remote bridge |
| CORE-001 | Project/asset persistence and revision foundation | Saved project survives restart; source asset preserved |
| OCR-001 | Ordered text extraction and basic geometry | Varied eligible fixtures, measured coverage and reading-order failures |
| TRANS-001 | Direct source→target provider pipeline and provisional terminology | Blank-memory translation, stable segment coverage, no expert blocking modal |
| TYPE-001 | Automatic ordinary-dialogue cleanup/lettering and fallback | No silent clipping, source toggle, explicit fallback on hard cases |
| READ-001 | Read/resume/compare and essential corrections | Reader→editor→reader retains position and project |

Phase 1 is a vertical prototype, not a complete editor or universal browser. Input files are sufficient to test the core while source adapters are developed.

## Prototype status by task (2026-11-30)

Labels: **Prototype** means code exists in the separate local `runtime/` checkout with partial local evidence. **Proposed** means not built. **Open** means unresolved. Evidence is in [status](STATUS.md) and the [run registry](../quality/EVALUATION.md#run-registry); per-area surveys are indexed in [area reports](areas/README.md).

| Task | Label | What exists and what is missing |
| --- | --- | --- |
| SPIKE-001 | Prototype (started) | The user-authorized fork is cloned as the separate `runtime/` checkout with a Qt reader, MangaT library, native host and Chrome extension. The source-browser surface and the privileged-bridge exit check are not demonstrated. The Electron alternative is not built. |
| CORE-001 | Prototype (partial) | A SQLite library and memory store exist in the Qt checkout. No migration-managed schema, backup, or restart-survival check is recorded. |
| OCR-001, TRANS-001, TYPE-001 | Prototype | The upstream CPU OCR, a Gemini translator and Vietnamese lettering completed whole chapters (19 and 41 pages) on 2026-11-30. There is no per-region coverage report. Reproducible defects: syllable splitting, address drift, numerals, new aliases. |
| READ-001 | Prototype (partial) | The Qt reader has fit/direction preferences, continuous mode and per-work resume, checked with local fixtures. Reader-to-editor-to-reader position retention (AC-12) is not verified. |
| SOURCE-001 | Prototype (partial) | MangaDex chapter import through the app: one live handoff imported 31 ordered pages. Current API requirements and edition identity handling are not re-verified here. |
| SOURCE-002 | Proposed | No source browser or site-session handling is claimed. URL acquisition is MangaDex-only through the companion. |
| JOB-001 | Open | No durable resume. The HTTP 429 stop on chapter 11 produced no retry or resume (AC-10 not met). |
| MEMORY-001 | Prototype (partial) | Sourced address/term notes and an earlier-chapter filter exist. There is no automated spoiler (`known_from`) test. |

### Tasks added 2026-11-30

These tasks track work that already has Prototype code or that the QA review found missing. They are planning handles, not delivery promises.

| Task | Label | Deliverable | Exit evidence |
| --- | --- | --- | --- |
| SOURCE-003 | Prototype | MangaDex companion extension and native host (moved from Phase 4; D-020 is a captured requirement) | Verified on more than one browser/OS profile, with page count and order compared against the source and no missing or duplicate pages |
| CONT-001 | Prototype | Two-link English/Vietnamese intake and chapter continuation with an earlier-only context window | A full chapter translated on a live provider with context, and zero future-chapter records in the prompt |
| MEMORY-002 | Prototype | Automatic chapter memory from earlier chapters, with exact-quote checks | Automated tests for the `evidence_ids` schema and the earlier-chapter filter, plus a canary check |
| QA-001 | Proposed | Controlled comparison and standardized run manifests | Same translator and settings with and without memory, a held-out confirmation chapter, manifests per [run registry](../quality/EVALUATION.md#run-registry), and thresholds agreed under O-007 |

### Live verification for SOURCE-003

Open as of 2026-12-02. Test the current unpacked MangaT extension in a real Chrome profile on the MangaDex chapter 11 reader, starting at page 9. Record whether the popup displays the full work title and chapter number when the API returns HTTP 403. If the reader exposes usable images, verify that **Nhập ảnh từ tab** transfers the selected pages to the local library, preserves their order and links them to the source. Record the extension build and whether metadata came from the API, reader content, or Chrome's tab title.

The user's Chrome profile exposed the chapter URL and tab title to the browser tool on 2026-12-02. Browser site-safety denied access to the MangaDex page. A user screenshot shows the full title and chapter number in the real popup alongside HTTP 403. The native host returned the existing cover for the later chapter 18 report from the local library. The popup rendered a cached cover in the Chrome fixture with HTTP 403. Cover display and image transfer remain unverified on the live page.

## Phase 2 — supported-source desktop beta

| Task | Deliverable | Exit evidence |
| --- | --- | --- |
| SOURCE-001 | MangaDex connector | Verified current API requirements and identity/edition/chapter/page handling |
| SOURCE-002 | Source browser and URL acquisition | Supported sites, sessions, lazy loading, unsupported-source fallback |
| JOB-001 | Durable jobs and bounded retries | Crash/cancel/resume checks, no duplicated saved outputs |
| MEMORY-001 | Characters, terms, directional address rules and chronology | Evidence-linked changes across chapters and no future-fact leakage |
| EDIT-001 | Essential OCR/speaker/term/translation/layout corrections | Scoped revisions and downstream invalidation |

Add more domains only after maintaining the first supported connector end to end. Exact sources beyond MangaDex remain open.

## Phase 3 — evidence-backed quality improvements

| Task | Deliverable | Exit evidence |
| --- | --- | --- |
| RAG-001 | Hybrid retrieval over project evidence | Ablation against structured memory only, recall and downstream quality |
| DATA-001 | Source screening/alignment/assessment pipeline | Assessed eligibility and calibration against bilingual review |
| EDITION-001 | Historical/other-language edition import | Explicit identity, one-to-many alignment, relay provenance |
| NOVEL-001 | Novel reader/parser and long-text style support | Narrative/dialogue fixtures and paragraph-linked revisions |
| EPUB-001 | EPUB importer/reader candidate | Compatibility, content isolation and supported-format checks |
| PACK-001 | Optional versioned knowledge packs | Provenance, review, user overrides and update compatibility |

## Phase 4 — optional ecosystem

Extra sources/languages (and extension support for them), artistic SFX/redraw, advanced exports and optional sync/community services. The MangaDex companion extension is no longer a Phase 4 item; see SOURCE-003. Fine-tuning or new database infrastructure requires evidence of a problem not solved adequately by the existing architecture.

## Release gates

- Requirements and fallbacks have explicit supported scope.
- Meaning/coverage and readability are reviewed, not inferred from fluent prose.
- Local data survives interruption; source images remain restorable.
- Provider usage and actual measured cost/resource limits are documented.
- Content/code/model/font distribution terms are recorded for shipped components.
- No blanket claims of every website, every language pair, or publication-ready output.

Details: [evaluation](../quality/EVALUATION.md), [requirements](../product/REQUIREMENTS.md), [open decisions](../decisions/DECISIONS.md).
