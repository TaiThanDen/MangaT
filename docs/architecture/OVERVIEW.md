# Architecture overview

Status: proposed baseline, plus a local Qt Prototype described under "Current Prototype". The Prototype is not a release and does not confirm the proposed components below. Updated: 2026-11-30.

## Components

```mermaid
flowchart TD
    A[URL / files / Source Browser] --> B[Source adapters and edition resolver]
    B --> C[Asset store and document normalization]
    C --> D[Manga layout + OCR / Novel parser]
    D --> E[Term/entity candidates and evidence]
    E --> F[Context builder]
    M[(SQLite + optional retrieval index)] --> F
    F --> G[Translation provider]
    G --> H[Coverage and semantic checks]
    H --> I[Cleanup, typesetting and render validation]
    I --> J[Durable save and Reader/editor]
    J --> M
```

## Current Prototype

The diagram above is the target design (**Proposed**). The running Prototype lives in a separate local `runtime/` checkout (a fork of `manga-translator-ui`) that this repository does not track. Its parts are labelled below. A survey is in the [area reports](../work/areas/README.md).

| Part | Label | Live vs mock |
| --- | --- | --- |
| Qt desktop app (PySide6, Fluent controls) with reader and library pages | Prototype | Reader controls checked with local fixtures (mock data) |
| Python translation worker: detection and OCR, cleanup, Vietnamese lettering | Prototype | Ran whole chapters on CPU on 2026-11-30 (live). See [Linux PyTorch backend](TECHNOLOGY.md#linux-pytorch-backend) for the later local CUDA check. |
| Translator calls to Gemini | Prototype | Live. The models are experiment settings, not a default (O-001 stays Open) |
| SQLite library and chapter-memory store | Prototype | Local. No managed migrations |
| Native host and Chrome companion extension | Prototype | Live in one Chrome profile (unpacked extension). Other browsers and operating systems are untested |
| Research vector store (read-only) | Prototype | Separate research data the app reads read-only. It is not app-owned storage |
| Source browser, Electron shell, JSON-RPC, Qdrant, durable job resume | Proposed | Not built |

The Prototype shows the pipeline can run end to end on one test work. It does not validate the proposed process model, translation quality, or any release gate.

## Boundaries

| Component | Responsibility |
| --- | --- |
| Trusted desktop UI | Navigation, controls, reader/editor, job progress |
| Source view | Remote website display and constrained acquisition |
| Source adapters | Normalize source-specific APIs/DOM into documents |
| Edition resolver | Work/edition identity, source language, alignment evidence |
| Python engine | Extraction, translation, memory, rendering coordination, persistence |
| Provider adapters | Model capabilities, requests, schemas, usage, errors |
| Storage | Canonical project records and immutable/revisioned assets |
| Retrieval | Rebuildable indexes returning evidence IDs |

## Proposed process model

This section is the Proposed Electron target (D-021 stays Proposed and O-003 stays Open). The running Prototype uses Qt, so the model below is not built. Electron main owns windows, source sessions, and constrained IPC. The trusted React renderer sends typed requests to main. A Python worker owns pipeline execution and SQLite writes.

Main-to-worker control uses JSON-RPC over stdio; binary images are passed by validated asset references, not enormous JSON payloads. Protocol messages have request/job IDs, schema versions, cancellation, errors, and progress events. Logs use a different stream from protocol output.

A companion extension and native host exist as a Prototype with limited verification (see Current Prototype). The authenticated local transfer bridge for a production extension is still Proposed and unspecified. FastAPI is not required for the initial internal desktop connection.

## Proposed contracts

| Contract | Essential fields / meaning |
| --- | --- |
| SourceDocument | Schema version, source URL/IDs, metadata provenance, edition language, ordered chapter/content descriptors |
| AssetReference | Stable ID, content hash, media type, dimensions, local store reference |
| Segment | Stable ID, parent document/region, source text revision, geometry, reading order |
| ContextSnapshot | Source revision, chronology boundary, rules, evidence IDs, provisional-memory labels |
| TranslationResult | Segment IDs, target text/runs, term proposals, unresolved items, provider/model/version |
| RenderPlan | Segment/style runs, region geometry, font references, line placements, masks, fallback reason |
| JobEvent | Job/stage IDs, progress, retry/cancellation/error state, durable checkpoint reference |

These are design contracts, not implemented schemas or public API promises. Field ownership and provenance details are in the [data model](DATA_MODEL.md).

## Execution and durability

Job stages distinguish acquisition, extraction, context building, translation, rendering, and persistence. Editorial approval is separate. A readable fallback counts as an explicit fallback result, not successful inpainting or complete OCR.

Checkpoints and idempotent operations allow bounded retries/resume. SQLite commits canonical results before asynchronous index updates. Reindex failure does not remove a saved translation.

Independent extraction can run with bounded parallelism. Stateful translation uses explicit context snapshots and ordered memory publication. A complete book is not sent as independent page calls with implicit shared memory.

## Trust boundaries

- Remote web content, book text, OCR, and reference documents are untrusted data, not executable instructions.
- The source view has no Node integration or unrestricted filesystem/engine bridge.
- Main validates message origins, payloads, asset references, and requested actions.
- Browser cookies and provider credentials never enter translation prompts.
- Only required source images/text are sent to selected remote providers; explain this in onboarding/preferences.
- Renderer and exporter share a layout representation so output is reproducible across preview/export.

## Extensibility

Adapters isolate domains, file formats, OCR, providers, and optional indexes. Start with a modular single-user application, not microservices. Optional shared services do not become required for basic local projects.

See [technology](TECHNOLOGY.md), [translation](TRANSLATION.md), [rendering](TEXT_RENDERING.md), and [storage](../data/STORAGE.md).
