# Project status

MangaT includes a Qt desktop prototype, the Chrome companion and native host under [runtime](../../runtime/). Use the [installation guide](../INSTALL.md) to build and run it from source.

## Current state

MangaT is documentation-first with a separate Qt Prototype. This repository contains project documents, a Linux source installer and standalone research utilities. The app, Chrome companion and native host are published as source in the [runtime fork](https://github.com/TaiThanDen/manga-translator-ui). Follow the [installation guide](../INSTALL.md) for the pinned Linux build. It uses a local SQLite library and supports configured providers. The [latest GitHub release](https://github.com/TaiThanDen/MangaT/releases/latest) provides Windows and Ubuntu CPU installers and an unpacked Chrome extension. A hosted service, default provider, bundled research database and release benchmark are still pending.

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


## Foundation work

| Task | State |
| --- | --- |
| Qt Reader and library | Prototype. Imports and opens chapters, stores reading progress and saves translations in a local SQLite library. |
| Chrome companion and native host | Prototype. Can send supported releases to the Reader. |
| OCR, translation and lettering | Prototype. Reader can translate chapters using a configured provider and lay out translated dialogue. |
| Reference editions and chapter memory | Prototype. Supports paired-edition input and bounded earlier-chapter context. |
| Optional embedding | Prototype. Use a compatible local read-only index or create one with the [starter builder](../../runtime/embedding/README.md). |
| Source browser, Novel, EPUB and shared packs | Proposed. See the [roadmap](ROADMAP.md). |

No binary release, hosted service or default paid provider is specified here. The [developer evaluation guide](../quality/EVALUATION.md) defines verification and release checks. The [decision register](../decisions/DECISIONS.md) tracks requirements and open choices.
