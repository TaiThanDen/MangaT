# Roadmap

Status: proposed sequencing; no runtime task is implemented. Task IDs are planning handles, not dates or delivery promises.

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

Companion browser extension, extra sources/languages, artistic SFX/redraw, advanced exports and optional sync/community services. Fine-tuning or new database infrastructure requires evidence of a problem not solved adequately by the existing architecture.

## Release gates

- Requirements and fallbacks have explicit supported scope.
- Meaning/coverage and readability are reviewed, not inferred from fluent prose.
- Local data survives interruption; source images remain restorable.
- Provider usage and actual measured cost/resource limits are documented.
- Content/code/model/font distribution terms are recorded for shipped components.
- No blanket claims of every website, every language pair, or publication-ready output.

Details: [evaluation](../quality/EVALUATION.md), [requirements](../product/REQUIREMENTS.md), [open decisions](../decisions/DECISIONS.md).
