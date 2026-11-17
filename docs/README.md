# Documentation router

Updated: 2026-11-17. This is a planning repository; consult [status](work/STATUS.md) for implementation truth.

Read this router, [project status](work/STATUS.md), and [product overview](product/OVERVIEW.md) first. Then read only the relevant row.

| Topic | Owning documents |
| --- | --- |
| Audience, purpose, and non-goals | [Overview](product/OVERVIEW.md) |
| Feature support, reader/editor split, acceptance scenarios | [Requirements](product/REQUIREMENTS.md) |
| Source browser, reader, sidebar, and editing | [User flows](product/USER_FLOWS.md) |
| Components, boundaries, and execution | [Architecture](architecture/OVERVIEW.md) |
| Technology defaults and upstream selection | [Technology](architecture/TECHNOLOGY.md) |
| Entities, provenance, revisions, and chronology | [Data model](architecture/DATA_MODEL.md) |
| Translation, terminology, relay editions, Novel | [Translation](architecture/TRANSLATION.md) |
| Speech balloons, emphasis, cleanup, and fallback | [Text rendering](architecture/TEXT_RENDERING.md) |
| MangaDex, metadata, dictionaries, and external content | [Sources](data/SOURCES.md) |
| Candidate discovery, filtering, review, and trust | [Data quality](data/QUALITY.md) |
| Local DB, vector index, shared packs, optional VPS | [Storage](data/STORAGE.md) |
| Benchmarks, failure cases, and release gates | [Evaluation](quality/EVALUATION.md) |
| Captured directions vs proposals vs unresolved choices | [Decision register](decisions/DECISIONS.md) |
| Phases and implementation task IDs | [Roadmap](work/ROADMAP.md) |
| Primary references and market comparisons | [Reference index](research/REFERENCES.md) |
| Earlier research context | [Historical architecture study](research/architecture-2026-11-17.md) |

The earlier architecture study predates later clarifications. The feature requirements, rendering specification, and decision register supersede its older suggestion to postpone ordinary inpainting/typesetting. MangaDex's public API is established; inaccessible documentation during research was a tooling limitation, not evidence that the API does not exist.

## Documentation rules

- Keep one owner per behavior; use links rather than repeating the full specification.
- Use **Captured requirement**, **Proposed**, **Open**, and **Implemented** explicitly.
- A proposed technology or a researched upstream is not installed, benchmarked, or forked by implication.
- Keep third-party claims attributed and date the research; external docs can change.
- Do not include private local paths, personal screenshots, source content, or credentials in public documentation.
- Markdown is the project-document format for this task. Word/PDF artifacts and application code are not included.
