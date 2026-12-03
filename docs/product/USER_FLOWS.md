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

The Qt desktop Prototype offers **Tiếng Việt** in **About Application → Application Preferences → Language**. The interface updates when the language changes and keeps the selection on restart. The reader's target language is set separately.

On Google Chrome for Linux, the unpacked companion offers **Dịch trong MangaT** and **Lưu làm bản tham khảo trong MangaT** on MangaDex title pages, chapter pages, and chapter links. The extension sends the selected release or title ID and available title and cover metadata to the registered local host. From a title page the app loads the release list. From a chapter or chapter link it queues the selected release's images in page order. The library also accepts pasted MangaDex links.

The toolbar popup has two tabs in both light and dark themes. **Trang hiện tại** shows the available MangaDex cover and release details, sends a chapter for translation or reference, and expands **Ghép cặp Anh–Việt** for submitting two release links. On a title page it offers **Thêm truyện vào thư viện**. **Tải nhiều chương** fetches the current work's release list on request, then filters it by language, group, and chapter range before queuing it for the desktop app. Both tabs show the same download queue and eligible retry actions. The gear opens local theme and download settings and the permissions list.

When the MangaDex API fails, the popup can display metadata from the open MangaDex tab. It can recover the title and chapter number from Chrome's tab title if the reader metadata is unavailable. The popup can display the work cover from the tab's metadata or image elements, then fall back to a cover already stored in the local library. For MangaDex, **Nhập ảnh từ tab** can request access to the detected image host when clicked. If no direct page URLs are detected, the popup checks the rendered reading column for exportable images. Complete MangaDex chapters, the full release catalog, and English–Vietnamese pairing use its API.

**Tải nhiều chương** also offers **Bản đang đọc** from the MangaDex reader's chapter selector. If the selector is unavailable, the popup can request the public chapter aggregate observed in the tab and verifies that it contains the open release before showing it. If the extension API cannot list languages, the popup uses the reader list automatically. It shows chapter links and lets the reader queue a range. The reader list has no page counts or other editions. The desktop app still downloads the queued releases through its MangaDex connector.

On Cứu Truyện and other web readers, **Trang hiện tại** shows the source and available page metadata. **Nhập ảnh từ tab** can import loaded reader images or rendered canvases when Chrome can export them. On Cứu Truyện title and chapter pages, **Tải nhiều chương** requests the chapter list from the same site as the active tab. If it fails, the popup offers the chapter links present on the page and a link to the work's chapter list. Other web readers use page-based recognition, so results depend on their layout and image access. The Cứu Truyện list opens chapters individually. Each capture remains a separate library entry with its source page URL and known page numbers. The currently loaded images determine its extent.

The Qt **Thư viện MangaT** tab groups releases by work, shows cover, source language and scanlation group, and opens downloaded pages from local storage. The reader remembers the last page per release. Selecting a target language and **Dịch chương** uses the configured translator and saves available outputs by release and target language. The reader can switch to the source page while outputs are still missing.

When a translation task saves some results and encounters errors, the Qt Prototype shows one dialog with the saved file count, error details and access to the log folder. If the results can be edited, the same dialog offers to open the saved files in the editor. Dismissing the dialog lets the reader continue reading.

The Qt Prototype has a scrollable right panel with page and chapter selectors, display controls, and translation actions. It supports single page, double page, vertical strip and horizontal strip. Switching layouts keeps the selected page. Double-page mode can pair from the first page or display the cover alone. Landscape pages stand alone. The panel also switches fit, reading direction, header visibility and progress display (segmented page progress, thin indicator or hidden).

The default chapter progress bar shows one segment per page. It expands on hover or keyboard focus and shows the targeted page number. Click a segment to jump to that page. Click the empty left or right margin beside the artwork to turn a page or spread according to the reading direction. Clicking the artwork reopens the reading panel.

Use the zoom buttons, Ctrl+wheel, or a two-finger pinch when the platform delivers a native pinch gesture. When zoomed in, drag the artwork to pan and use Ctrl+0 to reset to the selected fit. The full-screen button or F11 hides the app navigation and reader header while keeping the selected chapter and page. Press Esc or F11 to restore the previous layout.

The right panel pairs icons with the current display values. In the light theme, its white background stays the same when the pointer moves into the panel. **Cài đặt đọc** follows the app theme and opens layout, image fit, shortcut reference and behavior tabs. The gears beside fit and progress open their settings tabs directly. Left/Right or A/D turn pages according to reading direction. Page Up/Down go to the previous or next page, or spread in double-page mode. Brackets or Ctrl+Left/Right move chapters, and Home/End jump to the beginning or end of a chapter. M or F toggles the panel, H toggles the header, I cycles fit, and O offsets double-page pairing. When both header and panel are hidden, **Mở bảng đọc** brings the panel back.

Page turns stop at chapter boundaries by default. In **Cài đặt đọc → Hành vi**, the reader can enable advancing at the last page. Chapter navigation prefers the current source language and scanlation group and queues acquisition when the next release needs downloading. Reading preferences are stored locally.

In **Ngữ cảnh**, add or edit sourced short-term and long-term notes, directional address forms, special terms, and style. Reference releases can run the upstream OCR export and display page text for review. **Rút ngữ cảnh** starts OCR when needed and sends a sample of up to twelve OCR pages to the configured OpenAI or Gemini translator. The app checks the cited text against the OCR and saves accepted suggestions with language, release, page, excerpt, and model. Address, terminology, and style rules are extracted when the reference language matches the target. Supported translation adapters receive eligible project notes by target language and chapter. Chapter-scoped notes must be known before the chapter being translated.

The **Ngữ cảnh** Prototype has searchable **Thư mục** and **Nhãn** views for the current work. **Bộ nhớ truyện** groups saved notes and chapter summaries by type. **Đối chiếu bản dịch** and **Lượt dịch** group observations and saved translation context by chapter. Selecting a row shows its content, evidence and source. For a page comparison, both cited releases can be opened. The app opens available pages in Reader and otherwise opens a valid MangaDex chapter and page in the browser. The add and edit form opens on demand for notes in the active library.

The context menu can link or unlink a separate local MangaT SQLite library for the current work. **Tạo bản sửa** opens a linked note in the editor. Saving creates one editable local replacement for that source note and keeps the original citation alongside it. Eligible local edits are available to future translations under the usual target-language and chapter filters. Historical comparisons and translation snapshots stay available for inspection. The runtime can provide local per-work defaults through the ignored `config/context-sources.local.json` map of work ID to database path. Relative paths resolve from that file's directory. A local user selection overrides the default.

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

In the Qt Prototype, **API Management** is available from the desktop navigation. A shared preset selector sits above **Translation**, **OCR**, **Colorization**, and **Render**. Each tab shows its selected engine and which API settings it needs. API-backed engines show masked key summaries and connection status. Open a row to edit its key, model, and API URL. Reorder keys with the row handle or menu, and use **Test Current Tab** to test the configured connections for that tab.

Do not expose embedding dimensions, retrieval internals, prompt token packing, or vector-index settings in the ordinary reading flow. Appropriate debugging details belong in advanced settings and sanitized logs.
