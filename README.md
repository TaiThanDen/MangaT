# MangaT

**[Download for Windows](https://github.com/TaiThanDen/MangaT/releases/latest/download/MangaT-Setup-x64.exe)** · **[Download for Ubuntu](https://github.com/TaiThanDen/MangaT/releases/latest/download/mangat_amd64.deb)** · **[Download Chrome extension](https://github.com/TaiThanDen/MangaT/releases/download/chrome-v0.2.3/MangaT-Chrome.zip)**

[Tiếng Việt](README.vi.md) · [Linux installation](docs/INSTALL.md) · [Runtime source](runtime/) · [Project status](docs/work/STATUS.md)

MangaT is an open-source desktop reader for AI-assisted manga translation. Its goal is to let readers import a chapter, choose a language, and keep reading while MangaT handles OCR, translation and lettering. A local library keeps source pages, reading progress, translations and story context together.

**Status · Qt prototype with CPU installers for Windows and Ubuntu.**

This repo contains the [desktop app](runtime/), [Chrome extension](runtime/mangat_extension/), [documentation](docs/README.md) and [starter embedding data and builder](runtime/embedding/README.md).

## What you can try

- Send a MangaDex title or chapter from Google Chrome, or paste its URL into the app's MangaT library.
- Read locally cached chapters, switch between available source and translated pages, and resume from the last page. The reader supports single pages, spreads and continuous layouts.
- Translate a chapter with a provider you configure. The pipeline detects text, runs OCR, translates, removes source lettering and renders translated text.
- Pair MangaDex editions for comparison and try chapter-aware context for terminology and forms of address. These features are experimental. Some preview and memory operations require Gemini.
- Keep the library on your computer. The app creates its own SQLite database on first use. An optional local SQLite embedding index is read-only.

The Chrome ZIP is available as an unpacked extension. Novel/EPUB support, shared knowledge packs and release-quality translation benchmarks are still open. See the [evidence and limitations](docs/work/STATUS.md).

## Install the release

- **Windows 11 x64** · open `MangaT-Setup-x64.exe`. Setup adds MangaT to Start and offers a desktop shortcut.
- **Ubuntu Desktop x64** · run `sudo apt install ./mangat_amd64.deb` from your download folder. Open **MangaT** from the applications menu.
- **Chrome** · install the desktop app first to register its connection. Extract `MangaT-Chrome.zip`, open `chrome://extensions`, enable **Developer mode**, and select the `MangaT-Chrome` folder with **Load unpacked**.

## Build from source on Linux

Install Git and [uv](https://docs.astral.sh/uv/getting-started/installation/). Use the CPU setup first if you have no supported NVIDIA environment.

```bash
git clone https://github.com/TaiThanDen/MangaT.git
cd MangaT
bash scripts/install_linux.sh
cd runtime
.venv/bin/python -m desktop_qt_ui.main
```

For the Chrome companion, run `.venv/bin/python desktop_qt_ui/mangat_native.py --register-chrome` from the runtime folder. In Chrome, open `chrome://extensions`, enable Developer mode, and load the runtime's `mangat_extension/` directory with **Load unpacked**. The app accepts MangaDex links directly if you skip the extension. [Chrome extension setup](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world#load-unpacked)

The [Linux guide](docs/INSTALL.md) covers GPU setup, the first import and translation, and a starter SQLite embedding index you can build locally with a configured Qwen provider. Model weights are obtained separately.

## Documentation and contributing

- [Product overview](docs/product/OVERVIEW.md) and [user flows](docs/product/USER_FLOWS.md)
- [Architecture](docs/architecture/OVERVIEW.md), [translation](docs/architecture/TRANSLATION.md), and [lettering](docs/architecture/TEXT_RENDERING.md)
- [Storage and retrieval](docs/data/STORAGE.md), [evaluation](docs/quality/EVALUATION.md), and [roadmap](docs/work/ROADMAP.md)
- [Documentation index](docs/README.md) and [contributing guide](CONTRIBUTING.md)

Run `python3 scripts/check_docs.py` and `git diff --check` for documentation changes.

## Licensing and data

This repository uses [Apache-2.0](LICENSE) for original contributions. The runtime uses [GPL-3.0](runtime/LICENSE.txt). Third-party models, fonts, dictionaries and datasets retain their own terms. The repositories exclude personal libraries, provider credentials, browser sessions, and manga pages and translations acquired for research. [Data sources and permissions](docs/data/SOURCES.md)
