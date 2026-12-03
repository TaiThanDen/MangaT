# Decision register

Updated: 2026-12-01. This register separates user-discussed requirements from implementation proposals. Nothing here claims a released application implementation. A local Prototype exists in a separate `runtime/` checkout; its evidence is recorded as labels below and does not change any decision status.

## Status meanings

- **Captured requirement**: explicit objective or clarification from the project discussion.
- **Proposed baseline**: recommended starting point; prototype/user direction can change it.
- **Open**: unresolved choice; do not silently treat it as settled.
- **Deferred**: outside initial delivery; reconsider with evidence.
- **Implemented**: requires actual code and verification. No runtime decision currently has this status.
- **Prototype** (evidence label): code exists in the separate local `runtime/` checkout with partial local evidence. It is not verified to acceptance and is not Implemented. The label sits beside a decision's status in the [Prototype evidence](#prototype-evidence-labels) table. It never changes the status the user set.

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
| D-012 | Captured requirement | Vietnamese dialogue uses uppercase by default. Preserve evidenced source emphasis where it can be aligned, and preserve the relative sizes of styled spans when resizing a balloon. See [source-first styling](../architecture/TEXT_RENDERING.md#source-first-styling). |

## Architecture and data

| ID | Status | Direction / rationale |
| --- | --- | --- |
| D-020 | Captured requirement | Desktop first, URL/file entry, plus a companion browser extension for quick page/series download into the app |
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
| D-034 | Captured requirement | Initial reference-data acquisition focuses on Japanese, English and Vietnamese. Acquire Japanese dictionaries and an English dictionary; skip further Chinese/Korean dictionary acquisition for now, preserving existing research. Prioritize Japanese cultural references. Tatoeba, Manga109 and Pepper&Carrot acquisition are authorized subject to source access/terms; approval to acquire is not semantic approval of their contents. See [source scope](../data/SOURCES.md#current-acquisition-scope) and [005 evidence](../data/RESEARCH-005.md). |
| D-035 | Captured requirement | Find and download direct English–Vietnamese and Japanese–Vietnamese dictionaries, supplementing the English–English and Japanese–English resources. [006](../data/RESEARCH-006.md) records the acquired Vietnamese-Wiktionary extracts, coverage and remaining quality gaps; acquisition does not approve every entry for automatic reference use. |
| D-036 | Captured requirement | Treat AI-approved records as the standard baseline without requiring separate `human_approved` gating. |
| D-037 | Captured requirement | For a new work, use the existing RAG store for style/register and possible address examples. Automatically build and update the work's own memory after usable chapters, including names and special terms, directional address rules, the five nearest earlier chapter summaries, and durable story facts. See [chapter memory](../architecture/TRANSLATION.md#chapter-memory-lifecycle). |
| D-038 | Captured requirement | Let users supply a separate Vietnamese reference release through the companion while reading an English release. Prefer image evidence for evaluating relevant matched excerpts and bound network model input. See [paired releases](../architecture/TRANSLATION.md#paired-english-and-vietnamese-releases). |
| D-039 | Captured requirement | Default Dịch tự do to on for Vietnamese translation of a new work without an imported Vietnamese reference. Provide a visible switch and remember explicit choices by work. See [Reader translation style](../architecture/TRANSLATION.md#style-and-emphasis). |

## Prototype evidence labels

The status column repeats each decision's status from the tables above, unchanged. Evidence is from local runs on 2026-11-30 and earlier. See the [run registry](../quality/EVALUATION.md#run-registry) and the [area reports](../work/areas/README.md).

| ID | Status (unchanged) | Evidence label | Evidence and gap |
| --- | --- | --- | --- |
| D-006 | Captured requirement | Prototype | Vietnamese lettering ran on 19- and 41-page chapters. Syllable splits and lines overflowing bubbles were recorded, so readability is not established |
| D-020 | Captured requirement | Prototype | A Chrome companion and a native host imported a MangaDex release (31 ordered pages) in one Chrome profile. Other browsers and operating systems are untested |
| D-021 | Proposed baseline | Not built (Qt Prototype runs instead) | The Prototype is PySide6/Qt. Electron is not built. See O-003 |
| D-022 | Proposed baseline | Prototype (partial) | A local SQLite library exists with no managed migrations. The retrieval index is an external read-only store |
| D-023 | Proposed baseline | Prototype (partial) | The MangaDex import worked live for the pilot work. Current API requirements and edition identity handling are not re-verified |
| D-037 | Captured requirement | Prototype (partial) | Automatic extraction produced 49 sourced notes from existing Vietnamese OCR, and an earlier-chapter window exists. A controlled test of benefit and a spoiler test are missing |
| D-038 | Captured requirement | Prototype (partial) | Two-link English/Vietnamese intake and page comparison with OCR corroboration exist. Benefit over no reference is unproven |

## Open choices

| ID | Question | Evidence / next action |
| --- | --- | --- |
| O-001 | Which translation/VLM provider and model is default? | Compare actual language tracks, coverage, quality, latency and cost. The Gemini 2.5 and 3.1 Flash-Lite models used in the 2026-11-30 trials were experiment settings only. They are not the default, and no paid provider is selected. See the [run registry](../quality/EVALUATION.md#run-registry) for which model ran where. |
| O-002 | User-supplied API keys or optional hosted access? | Onboarding/cost/operations study; do not promise either service yet |
| O-003 | Which starter/upstream should runtime code use? | The user-authorized fork of `hgmzhn/manga-translator-ui` was created at `TaiThanDen/manga-translator-ui` (GPL-3.0); it is not imported or selected as the runtime implementation. Evaluate it through SPIKE-001 with the companion browser extension. Evidence label: a Qt Prototype built on this fork is the path currently running, and Electron is a comparison option. This is an observation, not a decision. |
| O-004 | Which layout/cleanup/font stack is good enough? | Synthetic and eligible real-page fixtures, glyph support, visual QA |
| O-005 | Which OS ships first and what are minimum resources? | Packaging/performance measurements |
| O-006 | Which additional domains, dictionaries and language pairs? | Source-specific capability, access terms, quality and maintenance |
| O-007 | What release quality thresholds are appropriate? | Pilot + bilingual review; no invented universal quality score |
| O-008 | What export formats and shared-pack governance? | User research, provenance and redistribution requirements |
| O-009 | What exact schema/migration and IPC definitions? | Implement after architecture spike; logical model is not migration |
| O-010 | Which continuation policies should the reader ship? | Evaluate reference edition selection, image matching and request budgets, and the benefit of Qwen suggestions versus the structured-only baseline. See [continuation flow](../architecture/TRANSLATION.md#proposed-continuation-flow-pending-review) and [diagnostic](../quality/EVALUATION.md#chapter-continuation-diagnostic). |
| O-011 | How should the `runtime/` checkout relate to this repository? | It is a separate Git repository that this repository does not track. Options: a submodule, a pinned reference in the docs, or an untracked checkout with an ignore rule. Needs a user decision and a `.gitignore` update. Do not stage it by default |

## Deferred

Account/sync service; VPS-based pack catalog; collaborative scanlation suite; advanced redraw/SFX lettering; production PSD export; image embeddings; custom training/fine-tuning; graph DB; paid products and centralized manga hosting.

Ordinary automatic typesetting and limited source-text cleanup are **not** deferred. Highly artistic reconstruction and professional export are the deferred parts.

## Historical clarifications

- Earlier research suggested postponing inpainting/typesetting broadly. Later discussion made ordinary automatic lettering core scope; [rendering](../architecture/TEXT_RENDERING.md) owns the current requirement.
- Tooling failure to open MangaDex docs did not mean the API was uncertain. MangaDex's public API exists and is the first connector proposed.
- Source OCR locates/reads text; cleanup removes it. A cleaned image is not a recovered raw original.
- Search/discovery and quality assessment are distinct functions, not evidence that separate specialized models must be trained.
- Repository creation does not implement the application or choose/fork a starter by implication.

Changes to status or direction should add rationale/evidence and update the owning document rather than silently overwriting historical assumptions.
