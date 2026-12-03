# Local storage, retrieval, and optional services

Status: local-first requirement with proposed implementation choices.

## Default ownership

| Data | Default location |
| --- | --- |
| Imported images/text and source provenance | User's local project |
| OCR, translation, reading progress and corrections | Local SQLite/assets |
| Characters, terms, address rules, decisions and memory | Local SQLite |
| Masks, cleanup patches, preview/export layers | Local derived asset store |
| Personal semantic indexes | Local, rebuildable |
| Provider keys and source sessions | Appropriate local credential/session storage, separate from project exports |
| Released community knowledge packs | Optional download to local cache/project |
| Shared contribution queue and sync | Optional later service |

Users should install the app, not PostgreSQL, Docker, or a mandatory VPS. Local-first does not mean offline: chosen remote model/search services may receive the specific content required for a request.

## Source ingestion before embeddings

1. Preserve the original file/asset and metadata.
2. Extract text, geometry, style and order into revisioned records.
3. Derive concepts/claims only with provenance and appropriate uncertainty state.
4. Select contextual passages/events/examples worth semantic retrieval.
5. Build embeddings referencing canonical IDs/revisions.

A fresh project can translate directly from current source/context without a prebuilt story index. Acquisition and canonical save do not wait for every embedding to finish.

## What to embed

Candidate text units include meaningful dialogue/scene blocks, attributed facts, chapter/scene summaries, and eligible aligned translation examples. Very short contextless fragments are poor default retrieval units.

Glossary, character IDs and mandatory address rules use structured/exact retrieval as well. Indexing every metadata field or every image is not required.

Initial image use: send relevant pages/crops directly to a vision-capable model. Image embeddings are a later experiment for visual scene search; they require compatible image/text embedding spaces and measured utility.

## Vector-index behavior

Qdrant local is the proposed experiment; it is not a requirement that users operate a Qdrant server. Benchmark before making production scale claims.

Store embedding configuration and canonical content revision. Same vector dimension is not enough to mix models. Reindex after model/config changes. Deletion/correction invalidates old points and dependent retrieval caches.

Canonical SQL save precedes a retryable/idempotent index update. Keep one clear index owner in the initial process model. Failure to embed does not erase saved text or falsely mark a translation unsaved.

### Observed research vector store

A read-only inspection found a separate SQLite research store with 3,167 works, 6,619 chapter releases, 689,611 OCR dialogue turns and 594,598 stored vector row IDs. The vector table declares 512 float dimensions, and all stored vector IDs map in both directions to the vector metadata table. Its build notebook specifies Qwen3-Embedding-0.6B, slicing to 512 dimensions and then L2 normalizing. No segment alignment table was present in the inspected schema. Research chapter labels and OCR are candidates and do not establish bilingual equivalence or per-speaker rules.

The Qt prototype keeps the research store separate from the app library and reads it without writing. With Workers AI credentials configured, a Vietnamese free-translation Reader run for a new work encodes a sample of the current OCR dialogue batch with Qwen3-Embedding-0.6B, truncates and normalizes the vectors to match the index, and passes up to four style-only examples from other works to the translation prompt. The optional embedding request sends selected OCR text to Cloudflare, and the vector search runs locally. When direct retrieval is unavailable, the Reader can still use the bounded lexical-seed lookup, or translate from the current source if the index is unavailable. Separate release-and-page lookup can corroborate quotes for a linked reference. Exact rules, dated story memory and snapshots stay in project SQLite. Retrieval benefit, performance on other machines and distant same-work retrieval remain to be evaluated.

## Media layers and cache

Keep immutable source assets separate from derived cleanup/text/render layers. Use content hashes and manifests; do not rely only on expiring source URLs. Deduplicate only when provenance is retained.

Do not load every page bitmap/model into memory. Cache/prefetch policy, retention limits, backup/restore and deletion UX need implementation and evaluation. Model weights and packs can be downloaded on demand with version/hash records.

## Optional community packs

A proposed pack manifest records ID/version, work or domain scope, languages, source references, license/permissions, review state, schema version, content hashes and optional embedding configuration.

Packs should primarily distribute eligible terminology/concept/reference data. They do not automatically include manga images or entire translations. Vectors do not erase source provenance or distribution obligations.

Initially packs can be static versioned downloads. A continuously running database service is not required to distribute files. User overrides and local projects remain separate from pack updates; show conflicts and preserve revisions.

## Optional VPS later

Possible uses: pack catalog/search, contribution review, account-based sync, optional hosted translation service. Each creates separate operational, privacy, authentication and cost work.

No VPS is required for the initial app. No central manga mirror or automatic upload of users' libraries is planned. Sharing and synchronization require explicit user-facing actions/settings, not an implied side effect of installation.

If hosted storage is later justified, evaluate PostgreSQL with pgvector and object storage against requirements. Do not deploy a server merely to imitate the desktop's SQLite schema.

## Public repository boundary

Publish code, documentation, conceptual schemas and permitted small fixtures. Exclude local databases, asset libraries, downloaded models/packs, provider keys, cookies, agent directories and QA outputs. The root ignore file is a baseline, not proof that every newly staged file is safe.

See [data model](../architecture/DATA_MODEL.md), [sources](SOURCES.md), and [data quality](QUALITY.md).

## Desktop library location

**Prototype.** In desktop Settings, **Vị trí lưu thư viện** shows the active folder and opens it in the system file manager. Reader and Companion use this folder for SQLite and app-managed files, including originals, rendered translations, covers and reference editions. SQLite holds the catalog, reading history, and saved context. The desktop app and native host share a saved setting outside the library. Before a location is chosen, `MANGAT_LIBRARY_DIR` can supply the initial path. **Thư mục đầu ra** still controls the ordinary file translation workflow.

Choose an empty folder, including a folder on a writable external drive, to move the library. If translation, import, or context processing is active, Settings asks the user to retry after it finishes. A Companion request already transferring data also prevents the move. MangaT copies and verifies the files and SQLite, updates paths for managed assets and queued context work in the copy, then saves the new location for the next launch. The source library remains available through **Mở thư viện có sẵn**. Existing links to local files outside the library still depend on their original locations. New local imports registered by the local intake use managed copies.

If the selected drive or database is unavailable, MangaT shows an access error and pauses library work. Reconnect the drive at the saved path or open an existing library from Settings. Companion reports the unavailable location and can be retried after the library returns.
