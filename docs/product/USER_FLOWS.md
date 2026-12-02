# Workspace and user flows

Status: proposed interaction specification implementing the [requirements](REQUIREMENTS.md).

## Workspace

```text
Address/search | Back/forward | Library | Settings
-----------------------------------------------------
Source / Translation / Comparison     | Tools sidebar
                                     | Language + Translate
Website or managed reading surface   | Progress
                                     | Story/source details
                                     | Terms / editor controls
```

The sidebar is collapsible and resizable. Reading content gets the remaining width; it is not squeezed behind the panel. Advanced tools open at the selected region rather than requiring navigation away from the chapter.

The source browser and managed reader share the center area but are different surfaces. A remote website receives no privileged engine or credential interface. The reader uses normalized assets and stable region IDs.

## URL flow

1. User pastes a work/chapter URL or navigates in the source browser.
2. Adapter identifies available metadata, content type, language, chapters, and assets.
3. User chooses the target language and requested range; sensible current-chapter defaults are available.
4. Translate starts acquisition/processing and shows real progress.
5. Completed pages become readable while remaining work continues.
6. Source/translation/comparison remains available; position is preserved.

Metadata and source adapters are not universal. Unsupported pages offer file import or supported image/region selection. Access/login failures are shown honestly. The app does not silently crawl an entire domain.

### MangaDex companion prototype

On Google Chrome for Linux, the unpacked companion offers **Dịch trong MangaT** and **Lưu làm bản tham khảo trong MangaT** on MangaDex title pages, chapter pages, and chapter links. The extension sends the selected release or title ID and available title and cover metadata to the registered local host. From a title page the app loads the release list. From a chapter or chapter link it queues the selected release's images in page order. The library also accepts pasted MangaDex links.

The Qt **Thư viện MangaT** tab groups releases by work, shows cover, source language and scanlation group, and opens downloaded pages from local storage. The reader remembers the last page per release. Selecting a target language and **Dịch chương** uses the configured translator and saves available outputs by release and target language. The reader can switch to the source page while outputs are still missing.

The Qt Prototype has a scrollable right panel with page and chapter selectors, display controls, and translation actions. It supports single page, double page, vertical strip and horizontal strip. Switching layouts keeps the selected page. Double-page mode can pair from the first page or display the cover alone. Landscape pages stand alone. The panel also switches fit, reading direction, header visibility and progress display (page slider, thin indicator or hidden).

**Cài đặt đọc** opens layout, image fit, shortcut reference and behavior tabs. The gears beside fit and progress open their settings tabs directly. Left/Right or A/D turn pages according to reading direction. Page Up/Down go to the previous or next page, or spread in double-page mode. Brackets or Ctrl+Left/Right move chapters, and Home/End jump to the beginning or end of a chapter. M or F toggles the panel, H toggles the header, I cycles fit, and O offsets double-page pairing. When both header and panel are hidden, **Mở bảng đọc** brings the panel back.

Page turns stop at chapter boundaries by default. In **Cài đặt đọc → Hành vi**, the reader can enable advancing at the last page. Chapter navigation prefers the current source language and scanlation group and queues acquisition when the next release needs downloading. Reading preferences are stored locally.

In **Ngữ cảnh**, add or edit sourced short-term and long-term notes, directional address forms, special terms, and style. Reference releases can run the upstream OCR export and display page text for review. **Rút ngữ cảnh** starts OCR when needed and sends a sample of up to twelve OCR pages to the configured OpenAI or Gemini translator. The app checks the cited text against the OCR and saves accepted suggestions with language, release, page, excerpt, and model. Address, terminology, and style rules are extracted when the reference language matches the target. Supported translation adapters receive eligible project notes by target language and chapter. Chapter-scoped notes must be known before the chapter being translated.

## File flow

Import images, a folder/CBZ, or text through the appropriate importer. The user supplies enough identity/language information to start, but unknown original-language provenance is allowed. The engine assigns assets and segments stable IDs.

Novel text follows chapter/paragraph structure rather than balloon geometry. EPUB support is phased separately; no supported-format claim is made until implemented and tested.

## Translation decisions without interruption

- Ordinary linguistic and visual decisions run automatically.
- Optional user context augments the source; users are not expected to know every cultural term.
- Difficult terms become provisional decisions with evidence; review remains optional.
- Localized fallback translation cards keep difficult regions readable.
- A small inspectable indicator can expose source uncertainty or a layout fallback without opening a mandatory modal.

## Quick correction

Selecting a translated region exposes its source, current translation, and relevant term explanation. User can correct the occurrence or open the editor.

A proposed global/project term change previews affected scope. The system records the decision and invalidates relevant derived artifacts; the current source image stays unchanged.

## Advanced editor

Editor exposes source/OCR text, regions/masks, reading order, speaker/listener, translations, terminology, address rules, evidence, style, and rendering properties.

Human approval is explicit and scoped. The editor can inspect unresolved items in a queue after reading; no queue item automatically blocks the casual-reader flow.

## Other editions and historical translations

User may add a reference URL/file. Automatic discovery proposes matches and supporting identifiers. Unverified matches do not become confirmed alignment.

**Implemented prototype.** The companion popup and library accept an English chapter link and a Vietnamese reference link. This path matches MangaDex work and numeric chapter identity before downloading the releases locally. In Reader, the user can request up to three automatic page comparisons or select matching page numbers. **Dịch thử trang · Gemini** displays a bilingual text result for the current page. The normal **Dịch chương** path still handles lettering. Panel-level alignment, split chapter mappings and automatic reference edition switching remain proposed. See the [matching and memory design](../architecture/TRANSLATION.md#paired-english-and-vietnamese-releases).

Reader can continue while background discovery runs. If original-language evidence is found, the source policy and confidence are updated only for the verified aligned scope, with provenance retained.

## Reader controls vs system setup

Reader needs simple language, translation, display, and progress controls. Provider setup is a real onboarding need if the eventual distribution uses user-supplied API keys; that product choice remains open.

Do not expose embedding dimensions, retrieval internals, prompt token packing, or vector-index settings in the ordinary reading flow. Appropriate debugging details belong in advanced settings and sanitized logs.
