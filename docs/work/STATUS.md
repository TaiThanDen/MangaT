# Project status

MangaT includes a Qt desktop prototype, the Chrome companion and native host under [runtime](../../runtime/). Use the [installation guide](../INSTALL.md) to build and run it from source.

| Component | Status |
| --- | --- |
| Qt Reader and library | Prototype. Imports and opens chapters, stores reading progress and saves translations in a local SQLite library. |
| Chrome companion and native host | Prototype. Can send supported releases to the Reader. |
| OCR, translation and lettering | Prototype. Reader can translate chapters using a configured provider and lay out translated dialogue. |
| Reference editions and chapter memory | Prototype. Supports paired-edition input and bounded earlier-chapter context. |
| Optional embedding | Prototype. Use a compatible local read-only index or create one with the [starter builder](../../runtime/embedding/README.md). |
| Source browser, Novel, EPUB and shared packs | Proposed. See the [roadmap](ROADMAP.md). |

No binary release, hosted service or default paid provider is specified here. The [developer evaluation guide](../quality/EVALUATION.md) defines verification and release checks. The [decision register](../decisions/DECISIONS.md) tracks requirements and open choices.
