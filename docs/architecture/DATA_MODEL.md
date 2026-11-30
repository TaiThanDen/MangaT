# Logical data model

Status: conceptual model. A Prototype SQLite store exists in the separate local `runtime/` checkout, but no managed database migration, backup policy or export format has been implemented. Updated: 2026-11-30.

## Storage classes

| Class | Examples | Proposed storage |
| --- | --- | --- |
| Source media | Manga pages, original imported text files | Local asset/file store |
| Canonical records | Identity, text, revisions, decisions, provenance | SQLite |
| Derived media | Crops, masks, cleanup patches, rendered previews | Local asset store |
| Retrieval index | Embeddings plus canonical evidence IDs | Rebuildable local vector index |

Images do not become trustworthy knowledge merely by embedding them. Preserve assets and extraction evidence before indexing selected content.

## Identity and source provenance

| Entity | Essential design fields |
| --- | --- |
| Work | Stable internal ID, titles/aliases, authors, external IDs, identity evidence/status |
| Edition | Work ID, visible language, original language or unknown, source/group/publisher, upstream edition if established, provenance status |
| Chapter | Edition ID, source ID/label, ordered position, version, optional links to aligned chapters |
| Asset | Content hash, media type, dimensions, source URL, acquisition timestamp, local reference, rights/source note |
| TranslationProject | Work/edition scope, target language, style/naming policy, selected source preference |

External IDs are namespaced by provider. Matching titles or chapter numbers are not sufficient to merge works/editions. Preserve the source language actually translated, even if a preferred original edition is discovered later.

Metadata fields carry source and retrieval time. Description/status/tags do not become story facts or instructions automatically. Separate original publication status from the availability/completeness of a translated edition.

## Content and revisions

| Entity | Essential design fields |
| --- | --- |
| Segment | Stable ID, chapter/asset, kind, parent/group, reading order, geometry, source-text revision |
| TextRevision | Segment ID, OCR/manual/source origin, language, text, engine/version, evidence and quality flags |
| TranslationRevision | Segment ID, source revision, target language, text/style runs, provider/model/prompt/context snapshot, editorial state |
| Alignment | Source/target edition segments, relation cardinality, method, evidence, confidence category, verification state |
| RenderRevision | Translation revision, geometry/style/font/mask versions, layout results, fallback status, output references |

Allow one-to-many/many-to-one alignment for split sentences and changed pages. Preserve rejected or superseded alignments as history instead of silently rewriting provenance.

Normalized geometry maps back to the original asset coordinate system. Bounding rectangles alone are insufficient for all connected/overlapping balloons. Region relationships, masks/polygons, reading order, and visual stacking are separate properties.

## Concepts, characters, and memory

| Entity | Essential design fields |
| --- | --- |
| Concept | Internal ID, type, work/project scope, definition in this work, evidence |
| TermVariant | Concept ID, language/script, spelling/reading, source edition, preferred target form, approval/revision |
| Character | Work-scoped ID, names/aliases, evidence-backed identity links, voice profile |
| AddressRule | Speaker, listener/referent, direct-address vs mention, self/reference forms, situation, effective range, approval |
| Claim | Fact/proposal, linked entities/events, evidence IDs, known-from boundary, event-time if known, contested/superseded state |
| StyleProfile | Work/character/scene scope, target-language conventions, examples, provenance and revision |
| EditorialDecision | Scope, old/new decision, reason, actor origin, timestamp, evidence, superseded ID |

Use concept IDs rather than universal surface-word replacements. Same writing can have different senses; similar embeddings do not establish identity. Target-language preferences are project-scoped unless explicitly shared.

Address rules are directional: A → B and B → A can differ. Keep private/public situations and changes over time. A narrator's reference to B is not automatically the same as addressing B.

## Evidence and certainty

Every important derived claim or term decision can point to chapter/segment, image crop, supplied note, or external reference with source details.

Separate origins such as source observation, OCR extraction, model inference, imported human translation, user correction, and reviewed community pack. Separate states such as proposed, approved, contested, and superseded.

Model-generated confidence is metadata, not a calibrated probability or human approval. An AI draft may support provisional continuity while remaining distinct from curated reference examples.

## Chronology

- Story event time and the point where a reader learns it are different fields.
- Retrieval/context uses a known-from boundary for the current chapter/scene.
- Later summaries must not leak future revelations into earlier translations.
- Editorial renaming can intentionally apply to earlier outputs; record this as a policy revision, not a retroactive story event.

## Jobs and derived indexes

Job records include stage, input revision, attempt count, error/cancel state, durable checkpoint, and produced artifacts. Editorial review is independent of execution state.

Index records identify canonical content, content revision/hash, embedding provider/model/version, dimension, normalization, and build version. Query and document vectors must use compatible embedding configurations. Same dimension is not proof of compatibility.

Write canonical records first; enqueue/retry index updates idempotently. Indexes may be deleted/rebuilt without losing the project. Deletion and correction propagate to indexes and dependent artifacts.

## Prototype mapping (observation, not a schema)

The Qt Prototype keeps a local SQLite library and memory store. This table maps what it holds to the conceptual entities above. Names come from a read-only code survey (see [area reports](../work/areas/README.md)) and may change. It does not make any entity Implemented.

| Conceptual entity | Label | Prototype observation |
| --- | --- | --- |
| Chapter, Asset | Prototype (partial) | A chapters table with page lists as JSON. Page images are files in a library folder grouped by chapter and content hash |
| Edition pairing, Alignment | Prototype (partial) | An edition-pairs table and page-comparison notes with evidence types `image_ocr` and `image_candidate`. No one-to-many alignment and no review UI |
| Claim, AddressRule, TermVariant, StyleProfile | Prototype (partial) | Memory notes typed short, long, term, address and style, each with an exact-quote check against stored OCR and a chapter boundary |
| TranslationRevision | Prototype (partial) | Sidecar JSON per page keeps `translation` and the pre-layout `translation_pre_layout`. No revision history table |
| Browser intake queue | Prototype | An inbox table filled by the native host. It is not in the conceptual model |
| Job, checkpoint | Proposed | No durable job record. An HTTP 429 stop was not resumable |
| Index record | Proposed | The vector store the app reads is external and read-only, and is not an app-owned rebuildable index |

AI-approved is the baseline state (D-036). Human-reviewed is an optional separate state.

## Persistence and export

Source files are immutable within an imported revision. Exported project bundles need a manifest of references and versions. Credentials, browser sessions, and private service tokens are excluded.

Database migrations, backup policy, import/export format, and exact table names are implementation work. Do not treat this conceptual document as an executable SQL schema.

See [storage](../data/STORAGE.md), [translation](TRANSLATION.md), and [rendering](TEXT_RENDERING.md).
