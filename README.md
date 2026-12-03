# MangaT

[Tiếng Việt](README.vi.md) · [Linux installation](docs/INSTALL.md) · [Runtime source](https://github.com/TaiThanDen/manga-translator-ui) · [Project status](docs/work/STATUS.md)

MangaT is an open-source desktop reader for AI-assisted manga translation. Its goal is to let readers import a chapter, choose a language, and keep reading while MangaT handles OCR, translation and lettering. A local library keeps source pages, reading progress, translations and story context together.

**Status · Source-installable Qt prototype.** The project has two GitHub repositories.

| Repository | What you get |
| --- | --- |
| [TaiThanDen/MangaT](https://github.com/TaiThanDen/MangaT) | Project documentation, Linux source installer, research tools and metadata catalogs. |
| [TaiThanDen/manga-translator-ui](https://github.com/TaiThanDen/manga-translator-ui) | Python/Qt desktop app, translation pipeline, Chrome extension in [mangat_extension/](https://github.com/TaiThanDen/manga-translator-ui/tree/main/mangat_extension), and local native messaging host. |

## What you can try

- Send a MangaDex title or chapter from Google Chrome, or paste its URL into the app's MangaT library.
- Read locally cached chapters, switch between available source and translated pages, and resume from the last page. The reader supports single pages, spreads and continuous layouts.
- Translate a chapter with a provider you configure. The pipeline detects text, runs OCR, translates, removes source lettering and renders translated text.
- Pair MangaDex editions for comparison and try chapter-aware context for terminology and forms of address. These features are experimental. Some preview and memory operations require Gemini.
- Keep the library on your computer. The app creates its own SQLite database on first use. The separate Qwen research database is optional and read-only.

The documented starting point is Linux x86-64. MangaT-specific binaries and Chrome Web Store packages are pending. Novel/EPUB support, shared knowledge packs and release-quality translation benchmarks are still open. See the [evidence and limitations](docs/work/STATUS.md).

## Quick start on Linux

Install Git and [uv](https://docs.astral.sh/uv/getting-started/installation/). Use the CPU setup first if you have no supported NVIDIA environment.

```bash
git clone https://github.com/TaiThanDen/MangaT.git
cd MangaT
mangat_runtime="${XDG_DATA_HOME:-$HOME/.local/share}/mangat-runtime"
bash scripts/install_linux.sh "$mangat_runtime"
cd "$mangat_runtime"
.venv/bin/python -m desktop_qt_ui.main
```

For the Chrome companion, run `.venv/bin/python desktop_qt_ui/mangat_native.py --register-chrome` from the runtime folder. In Chrome, open `chrome://extensions`, enable Developer mode, and load the runtime's `mangat_extension/` directory with **Load unpacked**. The app accepts MangaDex links directly if you skip the extension. [Chrome extension setup](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world#load-unpacked)

The [installation guide](docs/INSTALL.md) covers system dependencies, GPU selection, first use, provider setup, and how to read a compatible Qwen SQLite index you already have. GitHub supplies the app and extension code. Model downloads and provider setup are separate. The research database on the project's MANGAT drive is local and has no public download.

## Documentation and contributing

- [Product overview](docs/product/OVERVIEW.md) and [user flows](docs/product/USER_FLOWS.md)
- [Architecture](docs/architecture/OVERVIEW.md), [translation](docs/architecture/TRANSLATION.md), and [lettering](docs/architecture/TEXT_RENDERING.md)
- [Storage and retrieval](docs/data/STORAGE.md), [evaluation](docs/quality/EVALUATION.md), and [roadmap](docs/work/ROADMAP.md)
- [Documentation index](docs/README.md) and [contributing guide](CONTRIBUTING.md)

Run `python3 scripts/check_docs.py` and `git diff --check` for documentation changes.

## Licensing and data

This repository uses [Apache-2.0](LICENSE) for original contributions. The runtime fork uses [GPL-3.0](https://github.com/TaiThanDen/manga-translator-ui/blob/main/LICENSE.txt). Third-party models, fonts, dictionaries and datasets retain their own terms. The repositories exclude personal libraries, provider credentials, browser sessions, and manga pages and translations acquired for research. [Data sources and permissions](docs/data/SOURCES.md)
