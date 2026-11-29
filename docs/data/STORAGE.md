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

Keep the research store separate from the app library. A proposed read-only adapter can resolve canonical work and release IDs, filter by target language, selected edition, earlier chapter and evidence eligibility, and return original OCR text plus stable evidence IDs. Exact rule and glossary lookups come from project SQLite. An optional embedding query ranks distant candidates after the scope is enforced. Verify the build configuration and retrieval recall before relying on it, and use only matching query encoding, dimensions and normalization. Unavailable drives or incompatible indexes fall back to local structured memory and current source. This inspection did not wire the research store into the product or measure retrieval quality.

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
