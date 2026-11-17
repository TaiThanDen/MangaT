# Data sources and content connectors

Status: source strategy and research, not implemented integrations. Updated: 2026-11-17.

## Source categories

| Data | Candidate origin | Intended use |
| --- | --- | --- |
| Manga page images / Novel text | User-provided files/URLs and supported connectors | Actual translation input |
| Work metadata | Source site, MangaDex, AniList and other verified metadata APIs | Identity, aliases, authors, categories, publication status |
| Other-language editions | Confirmed references or user-supplied imports | Comparison and alignment |
| Existing target translations | Imports/contributions with provenance and appropriate use terms | Continuity, term extraction, eligible translation memory |
| Lexical/cultural evidence | JMdict, specialist sources and curated references | Meaning, readings, domain context |
| Parallel examples | Reviewed and permitted corpora/contributions | Expression/style examples with scope |
| Project memory | Source extraction and recorded corrections | Story-specific continuity |

Metadata is not chapter content. Popularity is not translation quality. A lexical dictionary is not a literary translation corpus. Preserve these distinctions when selecting source adapters and reference material.

## MangaDex

MangaDex has a public API and an [official documentation repository](https://gitlab.com/mangadex-pub/mangadex-api-docs). It is the proposed first content connector, not a speculative claim that an API might exist.

Research tooling could not retrieve detailed/live documentation pages. This limits what was verified about current endpoints, access policy, and limits; it does not cast doubt on the existence of the API. Verify those details when implementing the connector.

Connector goals: work lookup, source metadata, edition/chapter selection, and ordered page acquisition where available. Keep provider IDs, edition language, source/group attribution, acquisition time, and supported capabilities in the adapter contract.

Do not assume every work has all chapters or languages, a Japanese raw, unrestricted redistribution, or aligned bilingual text. Do not treat source-level popularity or a work rating as a certified translation score. Avoid publishing unsupported exact endpoint/rate-limit promises in app docs before integration verification.

## Metadata and identity

[AniList API documentation](https://github.com/AniList/docs) is a metadata candidate. Provider metadata can help identify works without supplying page assets or translated text.

Cross-provider IDs and title/author/edition evidence improve matching. Candidate matches require enough evidence before canonical merge. Store conflicts and unknown fields. Work publication status and translated-edition completeness are separate.

Descriptions may contain spoilers or promotional language. They are metadata with provenance, not automatically chronology-safe facts for the current translation scene.

## Dictionaries and specialist sources

[JMdict](https://www.edrdg.org/jmdict/j_jmdict.html) is a lexical database with Japanese as a pivot. Readings/senses assist interpretation; they do not dictate a project's literary naming conventions.

[EDRDG licensing](https://www.edrdg.org/edrdg/licence.html) covers distribution/attribution/update conditions and notes separate rights for some components. Keep the relevant notices with distributed packs; do not relabel external data under the app's license.

Specialist sources can clarify real-world concepts, such as [AJKF's iaido explanation](https://www.kendo.or.jp/en/knowledge/iaido-concept/) or [Nichibunken's folklore/yokai database](https://sekiei.nichibun.ac.jp/YoukaiDB3/search.html). Fictional reinterpretation still needs story evidence. Retrieval access is not an automatic right to package entire reference sites.

Chinese/Korean source support needs equivalent language-appropriate research. Do not quietly route all culture through Japanese dictionaries. Exact dictionary packs beyond the researched Japanese candidates are open work.

## Parallel and human-translated examples

[OPUS](https://opus.nlpl.eu/) is a place to investigate parallel corpora, including subtitles, talks, and books. Availability does not imply all pairs are literary, human-verified, aligned correctly, or redistributable under one license. [JESC](https://opus.nlpl.eu/datasets/JESC) is Japanese–English, not Japanese–Vietnamese.

Prefer curated, context-bearing examples over indiscriminate quantity. Retain source/target languages, original passage, translation, neighboring context, domain, alignment status, review record, and use terms.

Importing 70 translated chapters does not automatically produce a trustworthy parallel corpus. OCR both sides if needed, account for split/merged sentences, and retain alignment evidence. A target-only edition can inform names/style provisionally but cannot by itself prove meaning fidelity.

## Acquisition contract and fallbacks

Adapters return versioned normalized documents, not raw arbitrary DOM as project truth. Identify content, ordered assets, metadata sources, and capability limitations. Account for lazy loading, CDN URLs, expiration, login sessions, missing pages, and alternate formats.

Acquire only the chosen range and permitted accessible content. Unsupported source rendering offers image/file import or supported selection. The app does not promise universal access or automatic bypass of source restrictions.

Source browser navigation, direct API calls, URL imports, and future extension capture all converge on the same ingestion contract. Discovery can work without driving visible browser tabs.

## Public repository and community data

Publish code, schemas, manifests, documentation, and eligible synthetic/redistributable fixtures. Do not bundle manga libraries, personal screenshots, full scraped translations, keys, or browser sessions by default.

Each distributed knowledge pack needs provenance, permission/license information, version, scope, review state, and removal/update process. Code licensing, dictionary licensing, font licensing, model licensing, and content licensing remain distinct inventories.

See [quality](QUALITY.md) for eligibility and [storage](STORAGE.md) for local/shared boundaries.
