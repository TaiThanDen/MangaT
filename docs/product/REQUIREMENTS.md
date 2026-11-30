# Product requirements

Status: captured requirements and proposed delivery stages. Several requirements have a Prototype in a separate local `runtime/` checkout (see the status table below); none is Implemented or release-verified. Updated: 2026-11-30.

## Functional support

| ID | Requirement | Reader | Advanced editor |
| --- | --- | --- | --- |
| FR-01 | Import supported source URL or local content | Main entry | Same project |
| FR-02 | Choose source/target language; permit unknown original language | Simple controls | Provenance correction |
| FR-03 | Translate page/chapter/selected range with progress, pause, resume | Main flow | Selective rerun |
| FR-04 | Read source, translation, or comparison; preserve reading position | Main flow | Same position/context |
| FR-05 | Automatic ordinary-dialogue cleanup and typesetting | Default | Inspect and override |
| FR-06 | Preserve emphasis, relative size, color, and style category | Automatic estimate | Font/layout controls |
| FR-07 | Handle connected/overlapping/large balloons and annotations | Automatic + fallback | Region/order correction |
| FR-08 | Explain terms and allow quick sentence/name correction | On demand | Full concept/glossary editing |
| FR-09 | Keep character identity, voice, relations, and address rules | Automatic use | Directional/time-scoped rules |
| FR-10 | Retrieve prior scenes/events with evidence and chronology | Background | Inspect/correct memory |
| FR-11 | Import earlier translations and other-language editions | Optional | Alignment and provenance review |
| FR-12 | Distinguish original vs relay translation | Simple source indicator | Detailed evidence/alignment |
| FR-13 | Preserve source assets, revisions, and non-destructive layers | Restore original | Revision inspection |
| FR-14 | Mark unreadable or failed regions honestly | Non-blocking display | Review queue |
| FR-15 | Support Novel narrative/dialogue and project style | Reader | Text/paragraph editing |
| FR-16 | Explain and control network/model usage | Provider setup/preferences | Detailed provider settings |

## Prototype status by requirement

Labels follow the [decision register](../decisions/DECISIONS.md). A Prototype label records partial local evidence, not acceptance. Requirements not listed are Proposed or not assessed.

| ID | Label | Evidence and gap |
| --- | --- | --- |
| FR-01 | Prototype (partial) | MangaDex two-link and extension intake imported one release with 31 ordered pages. Local file and archive import comes from the upstream app. No source browser. |
| FR-03 | Prototype (partial) | Whole chapters (19 and 41 pages) were translated with progress. Pause, resume and selective rerun are not demonstrated (AC-10). |
| FR-04 | Prototype | The Qt reader supports source/translated views, fit and direction, continuous mode and per-work resume, checked with local fixtures. |
| FR-05 | Prototype | Cleanup and Vietnamese lettering ran on full chapters. Syllable-split and overflow defects were recorded (AC-06 not met). |
| FR-09 | Prototype (partial) | Directional address notes exist. Chapter 3 still switched pronoun pairs inside one scene. |
| FR-10 | Prototype (partial) | An earlier-only five-chapter window exists. Spoiler leakage has no automated test. |
| FR-11, FR-12 | Prototype (partial) | An English/Vietnamese edition pair is recorded and compared. No alignment review UI. |

## Reader interaction contract

Opening a chapter does not require an existing translation or glossary. Once the required provider/access setup is complete, source processing, terminology selection, and layout decisions proceed automatically within the requested range.

The system must not ask the reader to identify a martial-art concept, speaker, word sense, font, or balloon type before continuing. It selects a provisional interpretation, escalates internally within limits, or uses a readable fallback.

Authentication, unavailable provider credentials, exhausted provider access, or a required file permission can require user action. These operational blockers are different from domain-knowledge questions.

Quick corrections must expose scope: one occurrence or the current translation project's convention. They do not silently alter other projects, languages, or community packs.

## Editorial state

- AI draft (provisional): generated content that may be read immediately.
- AI-approved: the standard baseline (D-036). Output passes automated checks and is readable and usable as memory without any `human_approved` gating.
- Edited: saved changes exist.
- Human-reviewed (optional): explicit human review of a defined segment/range. It is never required to read a chapter or to use the output as baseline memory.

These states are separate from job completion and durable persistence. Editing one sentence does not approve a chapter. A source being stored does not certify its translation quality.

## Acceptance scenarios

| ID | Scenario | Expected behavior |
| --- | --- | --- |
| AC-01 | Import first chapter with empty story memory | Produce a draft without requiring target-language reference translations |
| AC-02 | Encounter new cultural term | Research/select provisionally, record evidence, continue without expert modal |
| AC-03 | Japanese work supplied through a Chinese edition | Translate supplied Chinese; preserve relay provenance; never label invented back-translation as original |
| AC-04 | Several connected/overlapping balloons | Preserve ordered segments and readable placement; fallback locally when uncertain |
| AC-05 | Source has large bold move name plus small annotation | Keep separate semantic/style runs rather than flattening all text |
| AC-06 | Target text does not fit | Bounded re-layout; full readable fallback instead of clipping or deleting meaning |
| AC-07 | Complex background cannot be safely reconstructed | Keep source artwork and show associated translation without blocking reading |
| AC-08 | User changes an approved term | Preserve revision, identify affected outputs, update intentionally without rerunning OCR unnecessarily |
| AC-09 | A later chapter reveals a secret | Earlier-chapter contexts do not inherit that revelation automatically |
| AC-10 | Worker/app crashes during a job | Resume from durable checkpoints without duplicating committed outputs |
| AC-11 | OCR misses a region | Indicate coverage limitations; allow correction; never count fabricated content as successful OCR |
| AC-12 | Switch Reader to Editor and back | Preserve project, region selection, and reading position |

## Initial vs later capabilities

Core: reader workflow, import, source provenance, translation, terminology/memory foundation, automatic ordinary-dialogue lettering, fallback, local persistence, essential corrections, and the companion extension for quick page/series intake (D-020).

Progressive: stronger RAG, full glossary/history import, edition alignment, Novel/EPUB expansion, additional sources, richer editorial controls.

Later: artistic redraw/advanced SFX typesetting, PSD-style production export, optional sync/community service, collaboration, or fine-tuning when supported by evidence.

See [roadmap](../work/ROADMAP.md) for sequencing; the first content connector proposed is MangaDex.
