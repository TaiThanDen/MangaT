# Project status

Updated: 2026-11-30.

## Current state

MangaT is documentation-first with a separate local Qt Prototype. This repository contains consolidated project documents, a documentation checker and standalone research collection/processing utilities. The Prototype lives in a separate `runtime/` checkout (fork of `manga-translator-ui`) that this repository does not track. It runs locally and includes a Chrome companion, a native host, a SQLite library and live Gemini calls. There is no released app, hosted service, selected default provider, bundled database, or release benchmark.

Labels: **Prototype** (code plus partial local evidence), **Proposed**, **Open**. None of these is Implemented.

| Block | Label | Live vs mock |
| --- | --- | --- |
| Qt reader and library | Prototype | Reader controls and resume were checked with local fixtures (mock data). One live MangaDex handoff imported 31 ordered pages (live). |
| Companion extension and native host | Prototype | Live in one Chrome profile (unpacked extension, Linux). Other browsers and OS are untested. |
| Paired-edition intake and page comparison | Prototype | Reference extraction was first exercised with an OCR fixture and a mocked provider response (mock). Later runs called Gemini 3.1 Flash-Lite on stored Vietnamese OCR (live). |
| Chapter translation and lettering | Prototype | Live Gemini translation on a CPU worker: chapter 11 blind (19 pages) and chapter 3 (41 pages), 2026-11-30. Reproducible defects remain (G3-G5). This is not a benchmark. |
| Chapter 11 with history memory | Prototype (incomplete) | The live run stopped on a schema-validation error and then HTTP 429. The only output is a two-page replay by a different translator (not a provider run). It cannot isolate the effect of memory. |
| Research vector store | Prototype (read-only) | A separate research store that the app reads read-only. It is not app-owned storage. |
| Source browser, Novel, EPUB, shared packs, durable jobs | Proposed / Open | Not built. |

Gemini models used in these trials are experiment settings, not a default choice (O-001 stays Open). Per-run evidence is in the [run registry](../quality/EVALUATION.md#run-registry). Area surveys are indexed in [area reports](areas/README.md). The QA review and the proposed acceptance criteria G1-G10 (pending O-007) are in [QA and doc gaps](areas/qa-and-doc-gaps.md).

## Foundation work

| Task | State |
| --- | --- |
| DOCS-001 — consolidate discussion | Complete: 22 Markdown documents, reviewed requirements/proposals, local documentation validation passed |
| REPO-001 — Git/GitHub bootstrap | Complete: local Git and public [TaiThanDen/MangaT](https://github.com/TaiThanDen/MangaT), main published and verified through GitHub API |

## Data research

DATA-RESEARCH-001: completed a bounded acquisition and deterministic screening pass; 471 normalized staging records from nine downloaded sources/datasets remain outside Git. A same-day provenance pass audited XML links for 2,223 parallel candidates and revised 132 sample pair records; 31 Korean–Vietnamese pairs have exact text/ID/contributor matches on both sides, with semantic quality still unassessed. This is research staging, not an application DB or connector. No translation-quality benchmark or human-approved pack exists. See the [Vietnamese research report and source catalog](../data/RESEARCH-001.md) for evidence, rights, failures and remaining gaps.

DATA-RESEARCH-002: acquired Pepper&Carrot episodes 1–6 with 35 story pages, multilingual SVG/transcripts and source credits; created candidate alignments and evidence-linked story memory outside Git. Original language varies by episode: English for 1–5, French for 6. This is a supplementary Western webcomic/relay fixture pilot; expanding it is paused as the primary data task, with no OCR/rendering or semantic-quality benchmark. See the [contextual pilot report](../data/RESEARCH-002.md).

DATA-RESEARCH-003: partial Japanese Manga pilot. A 25-work shortlist includes 24 publisher metadata candidates and one author-distributed Japanese work downloaded in full (7 chapters / 194 distinct story pages). All 40 selected pages now received full-page layout review, with 22 region drafts, 55 evidence-linked memory drafts and 12 Japanese-to-Vietnamese agent translation draft groups outside Git. Those drafts are not independent translated editions or approved parallel pairs. After command permissions changed to full access with network enabled, the agent directly reproduced HTTP 200/pong and received three work metadata records from a search request, without tokens or browser state. These are connectivity-probe records, not additional selected pilot works. Earlier resets remain unexplained; browser site-safety permissions are separate and were not retested. The user prioritizes MangaDex for work/translation-edition acquisition; Manga109-s is optional and is not a prerequisite. MangaDex chapter/image acquisition remains untested in the retry. No three-work pilot, OCR or semantic-quality benchmark is claimed. See the [Japanese Manga report](../data/RESEARCH-003.md).

DATA-RESEARCH-004: catalog and chapter-feed survey completed for all 111 candidates from the bounded Japanese-original/Japanese-available/safe-rating query, following the user's instruction to retain all candidates without genre filtering. Provider variant relations form 107 candidate families; canonical distinct-story identity remains unverified. Available feeds contain releases for 90 records, including Japanese chapter metadata for 3 and Vietnamese for 26; 21 feeds are empty. Content is partial: one work has complete Japanese/English sample releases (20 pages each), another has 40/58 Japanese and 37/58 English pages. Four pages were visually reviewed, with two page correspondences, two region candidates and two evidence-linked character drafts; no independent semantic assessment. The user-authorized 128 GB data SSD reformat and hash-verified data restoration completed; 001–003 were preserved. Later image timeouts and direct-API connection refusal currently prevent completing the remaining content batch. See the [004 report and progress catalog](../data/RESEARCH-004.md). No app connector or public data pack is implemented.

DATA-RESEARCH-005: the user approved a Japanese–English–Vietnamese reference-data batch. Acquired Open English Wordnet 2025, JMnedict, KANJIDIC2, English–Vietnamese/English–Japanese Tatoeba exports with alignment XML, two AJKF reference snapshots and pinned public Manga109 annotations. Nineteen downloads total 38,583,277 bytes; 403 normalized samples are structurally screened only. Revalidated existing JMdict, Japanese–Vietnamese corpus, Aozora and all 511 Pepper&Carrot inventory entries. Nichibunken returned 403; Manga109 image-download access failed TLS/DNS checks, so no Manga109 images were acquired. No new Chinese/Korean dictionaries or bulk Novel acquisition. No semantic approval, app integration or benchmark is claimed. See the [005 evidence and gaps](../data/RESEARCH-005.md).

DATA-RESEARCH-006: downloaded direct English–Vietnamese and Japanese–Vietnamese lexical exports from Kaikki's Vietnamese-Wiktionary edition. The complete JSONL files contain 119,291 and 11,859 distinct headwords respectively, with 190,917 and 13,612 sense records. Both files were fully parsed and all eight downloads hash-verified. The Japanese export includes substantial proper-name/romanization content and 3,622 senses without a gloss; it is not a complete assessed Japanese–Vietnamese dictionary. Sources remain outside Git; no app integration or human-approved pack is claimed. See [006 evidence and limitations](../data/RESEARCH-006.md).

## Research collection utility

The user subsequently requested automated background collection rather than continued manual monitoring. A [research utility](../data/COLLECTION.md) now filters actual JA–VI or EN–VI chapter availability, selects stable-group continuous opening ranges and downloads with bounded workers/resume. The initial live metadata query found 6,223 Vietnamese-edition candidates in the safe/suggestive scope; that is not a count of eligible or downloaded works. A resumed five-work pilot completed 10 language releases, including two Vietnamese releases. The automatic all-candidate run is a separate progress ledger; its future completion is not asserted here.

## Research processing utility

The user also authorized automatic processing of acquired MangaDex editions alongside collection. The [local processing utility](../data/PROCESSING.md) now provides parallel CPU OCR, immutable-source checks, coordinate drafts, visual page-match candidates, checkpoints and an agent-review queue. Its first 48-image smoke batch completed without job errors; visual inspection found Vietnamese accent errors despite high recognition scores. These are unassessed research drafts, not an approved aligned corpus, dialogue segmentation, story-memory implementation or application model selection.

A separate Vietnamese refinement utility now rereads source-pixel line crops with local Tesseract Vietnamese language weights. It preserves both engine drafts and flags disagreements rather than silently correcting source text. An eight-page smoke batch completed without job errors; a selected failure-page diagnostic improved several accents but retained an incorrect line. This remains a small research diagnostic, not a corpus accuracy benchmark or a production OCR choice.

## Captured priorities

- Reader flow with optional advanced editing of the same project.
- Automatic translation/lettering without expert questions during reading.
- Original/relay source provenance, cultural terms, address/voice continuity and evidence.
- Browser-style workspace with a source/reader center and a right tools panel proposed.
- Local projects with optional shared knowledge packs; no mandatory VPS.

## Proposed technical baseline

Proposed target: Electron/TypeScript/React, Python worker, SQLite/assets, SDK provider adapters, selective retrieval. The running Prototype is Qt (PySide6) on the forked baseline; see [technology](../architecture/TECHNOLOGY.md) and D-021/O-003. MangaDex is the proposed first connector. OCR, rendering, embeddings, provider/model, starter selection and OS support require prototype validation.

The user-authorized UI baseline was forked to [TaiThanDen/manga-translator-ui](https://github.com/TaiThanDen/manga-translator-ui) and cloned locally as the separate `runtime/` checkout on 2026-11-29. The local checkout has a Chrome companion and Qt library prototype. The native host and the unpacked extension were verified in the user's Chrome profile. A live browser handoff imported one MangaDex release into the app with all 31 ordered source pages and its cover cached locally. Synthetic checks exercised reader navigation and resume, stored context filtering, and switching to a saved translated-page fixture. Live translation with the configured provider was not part of these checks. See the [prototype user flow](../product/USER_FLOWS.md#mangadex-companion-prototype). These changes are local to the separate runtime checkout.

The runtime prototype adds OCR-based reference context extraction with sourced records, duplicate detection, and language and chronology filters. It was exercised with an OCR fixture and a mocked provider response. The verification did not use a live model account.

The reader now uses the desktop Fluent controls and supports fit and direction preferences, single page and continuous reading, page/chapter shortcuts, a page slider and per-work resume. Reader controls were checked with local fixtures. A separate Gemini authentication check and six-turn English-to-Vietnamese text diagnostic succeeded. Full-chapter translation and lettering through the app were outside that check. The local Qwen research store was inspected read-only and remains separate from the app. See [reader controls](../product/USER_FLOWS.md#mangadex-companion-prototype), [diagnostic](../quality/EVALUATION.md#chapter-continuation-diagnostic), and [vector store](../data/STORAGE.md#observed-research-vector-store).

## Next implementation step

The continuation Prototype (code in the separate `runtime/` checkout, not a release) includes two-link intake, bounded page comparison with OCR corroboration, an earlier-only five-chapter context window, a Gemini memory queue after completed renders, and a limited read-only Qwen seed lookup. The Qt vision preview and ordinary OCR-to-lettering worker were tested on one page of chapter 64. Chapter 63 supplied paired historical evidence. Full-chapter runs have since been executed on 2026-11-30 (19 and 41 pages, live Gemini); see the [run registry](../quality/EVALUATION.md#run-registry). They exposed inconsistent address forms, numeral and alias errors, and syllable splitting, so quality is not established. These items remain Open:

- A same-translator comparison with and without history memory, plus a held-out confirmation chapter.
- Resume after HTTP 429 or a worker interruption (AC-10).
- Automated tests for the `evidence_ids` schema and the earlier-chapter (`known_from`) filter.
- Checks for numerals, new aliases and syllable breaks before lettering.
- Standardized run manifests that include time, request/token counts and errors.
- Pilot thresholds for G1-G10 (O-007) and the decision on how to manage the `runtime/` checkout (O-011). See [pilot results](../quality/EVALUATION.md#qt-continuation-pilot).

## Verification boundary

Documentation checks validate local links, basic formatting and public artifact structure. They do not verify live MangaDex integration, OCR quality, typography, translation accuracy or application performance.

Bootstrap review: 26 public files; local Markdown targets and formatting passed; checker Python syntax passed; intended public files contain no detected token/private-key/private-host-path markers. Ignore rules cover local agent/cloud state, credentials, libraries, models and generated databases. This targeted publication review is not a comprehensive security audit.

The initial documentation baseline commit `1860f62` was verified remotely with all 26 files. This status update records that verification; subsequent commits may update the documents independently.

See [roadmap](ROADMAP.md), [decision register](../decisions/DECISIONS.md), and [evaluation plan](../quality/EVALUATION.md).
