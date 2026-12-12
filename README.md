<p align="center">
  <img src="docs/assets/mangat-logo.png" width="152" height="94" alt="">
</p>

<h1 align="center">MangaT</h1>

<p align="center">Read and translate manga on your desktop with a local library.</p>

<p align="center">
  <a href="https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/MangaT-Setup-x64.exe"><img src="https://img.shields.io/badge/Windows%20%20.EXE-2563EB?style=for-the-badge" alt="Download MangaT for Windows"></a>
  <a href="https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/mangat_amd64.deb"><img src="https://img.shields.io/badge/Ubuntu%20%20.DEB-B93812?style=for-the-badge&amp;logo=ubuntu&amp;logoColor=white" alt="Download MangaT for Ubuntu"></a>
  <a href="https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/MangaT-Chrome.zip"><img src="https://img.shields.io/badge/Chrome%20%20.ZIP-126554?style=for-the-badge&amp;logo=googlechrome&amp;logoColor=white" alt="Download the MangaT extension for Chrome"></a>
</p>

<p align="center">Desktop 3.0.10 · Chrome 0.2.6<br><a href="README.vi.md">Tiếng Việt</a> · <a href="#get-started">Get started</a> · <a href="https://github.com/TaiThanDen/MangaT/releases/tag/v3.0.10">Release notes</a></p>

https://github.com/user-attachments/assets/4bca1b3e-af1a-4dba-8a13-a9f9794d099e

**Optional embedding.** On first launch, select **Install embedding** to download and set up local retrieval. A manual setup is also available. [Download the Qwen 512-dimensional archive](https://github.com/TaiThanDen/MangaT/releases/download/v3.0.7/MangaT-Embedding-Qwen512.zip) · [Setup instructions](docs/INSTALL.md#5-thư-viện-sqlite-và-kho-embedding).

## Get started

| Download | First step |
| --- | --- |
| [Windows x64](https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/MangaT-Setup-x64.exe) | On Windows 11, run the installer and open **MangaT** from Start. The installer offers a desktop shortcut. |
| [Ubuntu amd64](https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/mangat_amd64.deb) | On Ubuntu 24.04 LTS, run `sudo apt install ./mangat_amd64.deb` from your Downloads folder, then open **MangaT** from the app menu. |
| [Chrome extension](https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/MangaT-Chrome.zip) | Unzip the file. At `chrome://extensions`, enable **Developer mode** and use **Load unpacked** to select the `MangaT-Chrome` folder. |

The Windows and Ubuntu installers register the Chrome connection during setup. You can load the extension first and install the desktop app later. [Check the file hashes](https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/SHA256SUMS.txt).

## Read your first chapter

1. Paste a MangaDex link in MangaT or click **Dịch chương này** in the Chrome extension on a supported reader. The extension can also scan a range of chapters and look for the cover on the series page.
2. In the library, use **Gộp truyện** to link entries for the same work from different sources. The saved chapter files and translations stay available.
3. Configure a translation provider, choose the target language, and start reading. MangaT runs OCR, translates dialogue and lays it out over the artwork. The library and reading progress are stored locally.

<details>
<summary>Install from source on Linux</summary>

Install Git and [uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```bash
git clone https://github.com/TaiThanDen/MangaT.git
cd MangaT
bash scripts/install_linux.sh
```

See the [full installation guide](docs/INSTALL.md) for dependencies, GPU setup, and registering the Chrome host on a source install.

</details>

[Desktop source for this release](https://github.com/TaiThanDen/MangaT/tree/v3.0.6/runtime) · [Runtime fork](https://github.com/TaiThanDen/manga-translator-ui) · [Project status and verification](docs/work/STATUS.md)

## Documentation and contributing

- [Product overview](docs/product/OVERVIEW.md) and [user flows](docs/product/USER_FLOWS.md)
- [Architecture](docs/architecture/OVERVIEW.md), [translation](docs/architecture/TRANSLATION.md), and [lettering](docs/architecture/TEXT_RENDERING.md)
- [Storage and retrieval](docs/data/STORAGE.md), [evaluation](docs/quality/EVALUATION.md), and [roadmap](docs/work/ROADMAP.md)
- [Documentation index](docs/README.md) and [contributing guide](CONTRIBUTING.md)

Run `python3 scripts/check_docs.py` and `git diff --check` for documentation changes.

## Licensing and data

This repository uses [Apache-2.0](LICENSE) for original contributions. The runtime fork uses [GPL-3.0](https://github.com/TaiThanDen/manga-translator-ui/blob/main/LICENSE.txt). Third-party models, fonts, dictionaries and datasets retain their own terms. The repositories exclude personal libraries, provider credentials, browser sessions, and manga pages and translations acquired for research. [Data sources and permissions](docs/data/SOURCES.md)
