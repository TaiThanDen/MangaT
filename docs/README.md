# Documentation router

Updated: 2026-12-05. The [Qt desktop prototype](../runtime/), Chrome companion and documentation live in this repository. Start with the [Linux installation guide](INSTALL.md) or consult [status](work/STATUS.md) for the current feature status.

Read this router, [project status](work/STATUS.md), and [product overview](product/OVERVIEW.md) first. Then read only the relevant row.

| Topic | Owning documents |
| --- | --- |
| Desktop app, Chrome extension, and optional research index setup | [Installation](INSTALL.md) |
| Community installers, app shortcuts, and release checks | [Windows and Ubuntu distribution proposal](work/DISTRIBUTION.md) |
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

## Documentation rules

- Keep one owner per behavior; use links rather than repeating the full specification.
- Use **Captured requirement**, **Proposed**, **Open**, **Prototype** and **Implemented** explicitly. A prototype has runnable code with partial evidence. Say what is mock and what is live.
- A proposed technology or a researched upstream is not installed, benchmarked, or forked by implication.
- Keep third-party claims attributed and date the research; external docs can change.
- Keep internal reports, data collection scripts, and research catalogs in the ignored `/.mangat-local/` directory. Public documentation must omit private paths, credentials, and third-party source content.
