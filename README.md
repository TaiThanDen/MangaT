# MangaT

[Tiếng Việt](README.vi.md) · [Documentation](docs/README.md) · [Project status](docs/work/STATUS.md)

Repository: [TaiThanDen/MangaT](https://github.com/TaiThanDen/MangaT)

MangaT is a planned, open-source desktop reader for AI-assisted Manga and Novel translation. The primary audience is everyday readers; an advanced editor will expose the same translation project for deeper corrections.

**Status: documentation and research only. No runnable app, released binaries, implemented connectors, or measured translation benchmarks are included yet.**

## Product direction

- Open a supported source URL or import local content, choose a target language, translate, and read.
- Keep a source browser, a managed reader, and a collapsible tools panel in one desktop workspace.
- Translate without interrupting readers with terminology, speaker, or typography questions.
- Preserve terminology, character voices, and context across chapters using structured memory and selective retrieval.
- Automatically typeset ordinary dialogue and preserve emphasis, with readable fallbacks for difficult artwork.
- Keep project data on the user's computer. Optional community knowledge packs and synchronization are later extensions.

MangaT will distinguish original editions from translations through an intermediate language. It does not promise to reconstruct meaning that is absent from the supplied source or to produce publication-ready lettering automatically on every page.

## Proposed technical baseline

Electron, TypeScript, and React for the desktop; a Python worker for OCR and translation; SQLite and a local asset store for project data. Qdrant local and multilingual embeddings are candidates for retrieval experiments. Provider SDKs will sit behind an application-owned interface.

These are proposals to validate in a prototype. No upstream browser or translator has been forked, and no API/model integration has been implemented. MangaDex is the proposed first content connector; its public API exists, while integration details still require implementation-time verification.

## Start here

| Topic | Document |
| --- | --- |
| Vision and audience | [Product overview](docs/product/OVERVIEW.md) |
| Features and boundaries | [Requirements](docs/product/REQUIREMENTS.md) |
| Browser, reader, and editor | [User flows](docs/product/USER_FLOWS.md) |
| Component boundaries | [Architecture](docs/architecture/OVERVIEW.md) |
| Storage and retrieval | [Data model](docs/architecture/DATA_MODEL.md) |
| Original and relay translation | [Translation pipeline](docs/architecture/TRANSLATION.md) |
| Balloon layout and lettering | [Text rendering](docs/architecture/TEXT_RENDERING.md) |
| Decisions still to validate | [Decision register](docs/decisions/DECISIONS.md) |
| Next work | [Roadmap](docs/work/ROADMAP.md) |

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and the relevant document from the [router](docs/README.md). Discussions, evidence-backed corrections, reproducible test cases, and documentation improvements are useful at this stage.

The only executable utility currently included checks documentation:

```sh
python3 scripts/check_docs.py
```

It uses the Python standard library. There is no app installation command yet.

## License and data

Original project contributions are licensed under [Apache-2.0](LICENSE); see [NOTICE](NOTICE). Third-party source code, model weights, fonts, dictionaries, and datasets have their own terms.

The repository does not distribute manga pages, downloaded chapters, personal reading libraries, credentials, or a bundled corpus of translations. See [data sources](docs/data/SOURCES.md) and [storage boundaries](docs/data/STORAGE.md).
