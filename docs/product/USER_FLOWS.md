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

### File translation prototype

In the Qt file translation screen, choose **Dịch tự do** in **Quy trình dịch** to run detection, OCR, translation and rendering with the Reader's scene-based dialogue prompt. Set the target language to Vietnamese and select Gemini or OpenAI (text or HQ). MangaT shows a settings message if these requirements are unmet. The dropdown choice is saved in the app configuration independently of the Reader's per-work setting.

### MangaDex companion prototype

The Qt desktop Prototype offers **Tiếng Việt** in **About Application → Application Preferences → Language**. The interface updates when the language changes and keeps the selection on restart. The Vietnamese locale covers the app's controls, task progress, editor notifications, and common file and color dialogs. It uses Qt's own dialogs so their controls follow the app language. MangaT displays source material, user text, and raw provider diagnostics in their original form. The reader's target language is set separately.

**About Application** links to the MangaT runtime fork and project documentation.

On Linux, the resize cursor appears along the edges and corners of the main window and resizable dialogs. The pointer returns to the cursor for the control or content under it when it leaves the edge.

The desktop app opens to the **Truyện** list in **Thư viện MangaT**. The sidebar starts with the library, followed by translation, the editor, and batch management. Prompt and text rules follow the workspaces. Settings, API management, and About appear at the end.

On Google Chrome for Linux, the unpacked companion offers **Dịch trong MangaT** and **Lưu làm bản tham khảo trong MangaT** on MangaDex title pages, chapter pages, and chapter links. The extension sends the selected release or title ID and available title and cover metadata to the registered local host. From a title page the app loads the release list. From a chapter or chapter link it queues the selected release's images in page order. The library also accepts pasted MangaDex links.

The toolbar popup has two tabs in both light and dark themes. **Trang hiện tại** shows the available MangaDex cover and release details, sends a chapter for translation or reference, and expands **Ghép cặp Anh–Việt** for submitting two release links. On a title page it offers **Thêm truyện vào thư viện**. **Tải nhiều chương** fetches the current work's release list on request. On MangaDex the scope groups language and scanlation group filters with **Từ chương** and **Đến chương** dropdowns populated from the selected releases. The footer button shows how many chapters will be queued for the desktop app. Readers can expand the selected chapter list to check the range before downloading. When available, the popup reports the MangaDex work total and the total in the selected language and group from a complete list. The chapter range and queue limit only affect the number selected for download. Both tabs share a queue that opens collapsed with a status summary. Expanding it shows recent jobs, download progress, and eligible retry actions. The gear opens theme and download settings and the permissions list. The popup defaults to **Theo MangaT** and uses the desktop app’s last applied theme and accent. Dark mode uses the same charcoal background as the library catalog. The popup follows the system appearance if desktop theme data is unavailable. The settings also offer explicit system, light, and dark modes.

After **Dịch chương này**, the popup shows a waiting state, then the number and percentage of source pages saved locally out of the chapter's total. The same progress appears in the download queue. Reopening the popup on the chapter resumes visibility into its desktop job. The popup reports **Đã có trong thư viện MangaT · 100%** when the chapter's pages are available and the desktop library has refreshed. It shows download errors with a retry in the queue where available. Translation progress appears in Reader.

When the MangaDex API fails, the popup can display metadata from the open MangaDex tab. It can recover the title and chapter number from Chrome's tab title if the reader metadata is unavailable. The popup can display the work cover from the tab's metadata or image elements, then fall back to a cover already stored in the local library. For MangaDex, **Nhập ảnh từ tab** can request access to the detected image host when clicked. If no direct page URLs are detected, the popup checks the rendered reading column for exportable images. Complete MangaDex chapters, the full release catalog, and English–Vietnamese pairing use its API.

**Tải nhiều chương** also offers **Bản đang đọc** from the MangaDex reader's chapter selector. If the selector is unavailable, the popup can request the public chapter aggregate observed in the tab and verifies that it contains the open release before showing it. If the extension API cannot list languages, the popup uses the reader list automatically. It shows chapter links and lets the reader queue a range. The reader list has no page counts or other editions. The desktop app still downloads the queued releases through its MangaDex connector.

On web readers outside MangaDex, **Trang hiện tại** shows the source and the number of detected images. For supported layouts, **Nhập ảnh từ tab** includes lazy-loaded image URLs already exposed on the page. Chrome may ask for access to the specific HTTPS image hosts on import. Rendered canvases can be imported when Chrome can export them. **Quét thêm trang** scrolls generic reader tabs for a limited time and restores the reading position. The detected count can be partial on dynamic sites. An individual capture from this tab is a separate library entry with its source page URL and known page numbers.

Outside MangaDex, **Tải nhiều chương** appears when the popup recognizes a chapter list. This includes Cứu Truyện's chapter catalog and generic readers with chapter links in the active tab or a recognized same-site catalog. Choose **Từ chương** and **Đến chương** and click the footer button. The extension asks Chrome for access to the selected site and detected image hosts, visits each selected chapter sequentially in a separate background tab, and sends its images to the desktop app. The batch continues after the popup closes. Unreadable chapters appear as failures and can be retried. **Dừng sau chương này** leaves the remaining chapters available to resume. Captures from a known catalog share a library work, with each chapter's provenance preserved in its capture metadata. If only navigation links are found, **Danh sách chương** offers the available links and **Trang hiện tại** still imports images individually.

Pasting a MANGA Plus title or chapter link into **Nhập link** opens the official page in the default browser. Use the Chrome companion for image import. The popup reads the chapters offered in the MANGA Plus web interface and opens selections through that interface. In vertical reading mode, MangaT scans up to the viewer's total, skips the viewer's HTML panels and exports chapter images in order. An unrecognized frame or an image that fails to render or export aborts the capture. For supported generic sites, Chrome can attach the tab's cookies to same-origin image requests. MangaT receives only the resulting image bytes. MANGA Plus MAX availability follows the [publisher's app offering](https://mangaplus.shueisha.co.jp/web_pages/1177/).

The Qt **Thư viện MangaT** tab opens a two-column series catalog that becomes a single column in a narrower window. The expanded filter panel appears above the series list. The inline title and URL fields animate new characters as they are typed. Enter or **Tìm kiếm** applies the query and the selected filters. **Hiện bộ lọc** exposes sorting and local download availability, along with filters for tags, publication status, original language and saved edition language when the library has those fields. **Đặt lại** clears the query and filters. Cards show cached covers, short descriptions and the languages of local downloads. **Đã dịch** counts numbered chapters with every translated page saved in the Reader's selected target language. Each chapter number counts once across releases. The denominator appears once the extension obtains the MangaDex work total or the desktop completes **Lấy danh sách chương**. A title with an unknown total shows only the translated count. The existing MangaDex title import stores tags and publication status when the title response supplies them. Older and non-MangaDex entries can have fewer fields. Select a card to expand its cover into the work details and open its chapter list, where each release shows its language and scanlation group when available. An active genre filter shows a removable chip. Click **Truyện** or **Về danh sách truyện** to return to the same search and filters.

While the app processes an import, the corresponding card shows an animated pixel mosaic over the cover and metadata. A new work has a temporary card at the start of the unfiltered catalog. The card reports downloaded source pages when the job supplies a page total. The desktop queue shows live task rows using the same local job records. On success, the mosaic dissolves into the stored cover and metadata. On failure, the animation clears and the import error remains in the library status and queue.

The series detail spans the library content area. Its overlapping cover and title scale with the window. The banner uses cached cover art or a themed backdrop. The publication status and genre tags share a row below the reading buttons and wrap as needed. The synopsis appears directly below the header, followed by the chapter list beside the source link and local statistics. The sidebar stacks below the chapters in narrower windows. In dark themes, the catalog and series detail share the Reader's default charcoal background. **Đọc tiếp** resumes a saved chapter and **Đọc từ đầu** opens the earliest chapter available in the selected language. A chapter row highlights on hover and opens on click or Enter. The download icon queues the release without opening Reader, and its context menu offers the existing reference action. Chapter markers show whether Reader opened the release or reached its final page. The furthest page and the resume position are stored separately.

The reader remembers the last page per release. When opening a chapter with saved translated pages, Reader selects the target-language version if available, then falls back to another saved language or **Bản nguồn**. Pages without a saved image in the displayed language show their source images. The version selector lets the reader return to the source at any time.

When the selected target language already has saved pages, **Dịch chương** opens a choice in Reader. **Dịch tiếp** sends only pages without a saved output for that release and language. It keeps completed pages visible while the missing pages are translated. **Dịch lại toàn bộ** sends every page and updates the displayed translation only as new outputs are saved. If all pages are complete, **Mở bản dịch** opens the existing version without starting a translation. The first saved page automatically selects the target version. Each page displays its own saved translation as soon as it is ready, while the reader stays at the current reading position.

On a translated page with editable lettering data, **Bản dịch → Sửa kiểu chữ** starts a page wave, then dims the artwork around the selectable translated regions. Click a region to see its source crop and a new style on the page. The outgoing lettering disperses as particles. On Wayland the Qt pixel mosaic runs while the local redraw is prepared. Other supported display backends use [Libraries.dev Image](https://libraries.dev/image) with the Qt mosaic as a fallback. The draft appears at the original location while the surrounding artwork stays dimmed. The review controls appear next to the edited region. **Tạo lại** cycles through locally rendered alternatives. **Xác nhận** saves the displayed draft as a new page revision and restores normal brightness. **Hủy**, **Thoát sửa kiểu chữ**, and Escape discard the draft and restore the previous view. For recognized Vietnamese source styles, **Ghi nhớ kiểu cho truyện này** appears below the review buttons and saves the choice for matching regions in future translations of that work. This action works with ordinary balloons and text drawn directly on the artwork.

The desktop **Quy tắc định dạng** page opens in **Theo văn bản**, which contains the existing **Chung**, **Ngang**, and **Dọc** rule scopes and YAML editor. **Kiểu ô thoại** displays all 12 built-in Reader styles and previews a selected style on light, dark, and patterned sample backgrounds. The source-color style uses an illustrative color in the gallery. **Đã ghi nhớ theo truyện** shows the Reader’s saved choices for a selected series, including the source appearance and the chosen style. Applying or remembering a style takes place in Reader.

With **Dịch liên tục** enabled in **Chế độ dịch**, **Dịch chương** starts at the current chapter and continues through later chapters in the same work and source language, preferring the current release group. For an already completed starting chapter, **Dịch từ chương kế tiếp** continues from the next chapter. MangaDex runs check the online chapter list once if the local catalog is incomplete or the known list runs out. If the lookup fails, the app works through the known list and reports the lookup failure when it reaches the end. If a later release is missing source images, the app downloads the complete release through the background queue before translating it. Browser captures and local chapters still require imported images. Later chapters use the target language selected at the start, skip saved pages, and wait for the preceding chapter's queued memory update to finish or fail. The Reader stays at the current reading position. The run stops if a chapter download fails or a translation finishes with missing pages. **Dừng** cancels the run. Switching **Dịch liên tục** off lets the current chapter finish. A queued download can finish and save its images after either action. The switch defaults to off and remembers its setting locally.

Starting a chapter translation runs the bundled [Distortion Waves](https://libraries.dev/waves) renderer over the selected page. On Linux the Reader first tries a native EGL/OpenGL ES surface, which can render the original wave even when WebGL2 is blocked in Qt WebEngine. The Reader can use the bundled WebEngine effect or a Qt sweep if the native renderer is unavailable. As the reader turns or scrolls to a page awaiting a result, the page appears already softened with moving white dots and **Working** with the working preset from [Thinking Orbs](https://libraries.dev/orbs). The effect stays within each page, including in spreads and scrolling layouts. When a visible page saves its translation, the dots disperse toward the edges and the softened layer fades out over the translated image. Stopping or ending the task clears any remaining waiting overlays.

For HQ chapter translation, **Settings → General → Adapt Reader batch size to resources** is opt-in and works with **Resource Protection**. The selected page goes first if it needs translation, and **Images per Batch** caps later requests at up to ten pages. The worker adjusts the next batch under resource pressure and can prepare one more page from the active chapter while a later request is pending. A priority page saves immediately and enters translation history at its original position.

For the standard HQ image path, MangaT keeps local checkpoints after OCR and text grouping and after a complete translated response passes the app's processing checks. Continuing a chapter can reuse a matching checkpoint even when no output image has been saved. A fresh full retranslation skips those checkpoints. If a multi-page request fails with a timeout or HTTP 502, 503 or 504, MangaT can split it at page boundaries and save successful subgroups as they finish. Translation still follows the configured API for any subgroup without a saved result.

The **Working** badge shows per-page milestones. It shows **25%** after image preparation and OCR, **50%** when the translation phase completes, **75%** once the rendered image is ready to save, and **100%** when the output is saved and the image is revealed. The percentages count completed phases. A short accent line connects the completed milestones as they arrive. Pages awaiting their first milestone show **Working** without a percentage.

When a translation task saves some results and encounters errors, the Qt Prototype shows one dialog with the saved file count, error details and access to the log folder. If the results can be edited, the same dialog offers to open the saved files in the editor. Dismissing the dialog lets the reader continue reading.

Opening a downloaded chapter hides the app's left navigation, library toolbar, and tabs to give the page more room. The upper-left back button and the linked series title return to the current work and select the chapter in the library. The right panel also keeps **Ngữ cảnh**, page and chapter selectors, **Hiển thị**, and **Bản dịch**. The panel springs in from the right over the page by default, with its visible labels fading in in sequence. Pin it to reserve space beside the page. The **Hiển thị**, **Bản dịch**, and **Chế độ dịch** chevrons animate their sections and remember their expanded states independently. The source/translation selector stays visible when **Bản dịch** is collapsed. Collapsing **Chế độ dịch** hides the **Dịch tự do** and **Dịch liên tục** switches while leaving the target language and translation actions accessible. A caption below **Dịch tự do** recommends enabling it when translating a series from the beginning. Leaving Reader restores the app navigation. Returning to the library also restores the URL field, import actions, and queue.

The reader supports single page, double page, vertical strip and horizontal strip. Switching layouts keeps the selected page. Double-page mode can pair from the first page or display the cover alone. Landscape pages stand alone. The panel also switches fit, reading direction, header visibility and chapter progress. **Bố cục** offers theme, white or dark artwork backgrounds and a **Vạch sáng** variant of the segment bar.

Desktop option dropdowns open with a 250 ms spring and fade. The Reader's page and chapter dropdowns show up to nine rows, scroll the current item into view when opened, and open above the field when the list needs more room than is available below and there is more space above.

On desktop, the navigation rail springs open and closed, the selected tab and segmented option have a moving highlight, and switches, checkboxes, steppers, and sliders animate when their state changes. The editor toolbar highlights the focused or hovered control. Tool hints expand into place, toasts slide into a stack, and the copy buttons for the source link and prompt duplication show a temporary checkmark after success. The series counts roll when numeric values change.

The Qt controls use the numerical spring step from the public [DesignBookmark Motion](https://designbookmark.com/motion) code exports. The toolbar and toast easing references come from [Kokonut UI Toolbar](https://kokonutui.com/docs/navigation/toolbar) and [Notification Stack](https://kokonutui.com/docs/cards/notification-stack). MangaT uses public previews as motion references for [Morph tooltip](https://designbookmark.com/motion#db-morph-tooltip) and the catalog’s [Command palette](https://designbookmark.com/motion#db-command-palette). The Reader’s page turn takes its timing from [Kokonut UI Page Flip](https://kokonutui.com/docs/cards/page-flip).

Desktop sliders use the published [Jelly slider](https://designbookmark.com/motion/jelly-slider) spring settings. The thumb stretches while moving, and a value bubble rises while dragging. Standard sliders also show the bubble during keyboard adjustment. The thumb and active controls use the theme accent. The color picker's brightness rail retains its gradient from black to the selected hue and saturation at full brightness.

The chapter progress bar shows one segment per page, including in its compact state at the bottom of Reader. It expands over the reading area on hover or keyboard focus without moving the image, and shows the current page, total pages, and the targeted page. Click a segment to jump to that page. The selected highlight stretches toward the new segment. The Reader sidebar has a **Hiệu ứng lật trang** switch above **Kiểu đọc**, off by default. When enabled, adjacent page turns in normal-zoom single-page mode fold the outgoing page while the incoming page is already active. MangaT stores the switch in local reading preferences. Click the empty left or right margin beside the artwork to turn a page or spread according to the reading direction. Clicking the artwork closes an open reading panel. With the panel closed, clicking the artwork follows the selected behavior and opens the panel by default.

Use the zoom buttons, Ctrl+wheel, or a two-finger pinch when the platform delivers a native pinch gesture. Zoom tries to keep the artwork under the pointer in place, including in continuous mode. When zoomed in, drag the artwork to pan and use Ctrl+0 to reset to the selected fit. The full-screen button or F11 hides the app navigation and Reader header while keeping the back arrow and panel toggle accessible. Press Esc or F11 to restore the previous layout. Opening another screen also exits Reader full screen and restores that screen’s controls.

The right panel uses outline icons from Feather and Lucide for the series, chapter, and display controls. The page and chapter selectors show a field label above the current selection, between the previous and next buttons. In the light theme, its white background stays the same when the pointer moves into the panel. **Cài đặt đọc** follows the app theme and opens layout, image fit, shortcuts and behavior tabs. The gears beside fit and progress open their settings tabs directly. By default, Left/Right or A/D turn pages according to reading direction, brackets or Ctrl+Left/Right move chapters, M or F toggles the panel, H toggles the header, I cycles fit, and O offsets double-page pairing. **Phím tắt** can replace and restore these bindings and the full-screen binding. Reader uses arrow symbols for the arrow keys and a Vietnamese prompt in the shortcut capture field. Page Up/Down still move by page or spread, and Home/End jump to the beginning or end of a chapter. When both header and panel are hidden, **Mở bảng đọc** brings the panel back.

By default, turning forward from the last page opens the next chapter at its first page. Turning back from the first page opens the previous chapter at its last page. Chapter navigation prefers the current source language and scanlation group and queues acquisition when the selected release needs downloading. **Cài đặt đọc → Hành vi** can keep page turns within the current chapter, change clicks on artwork to page turns, or enable double-click to enter and leave full screen. Reading preferences are stored locally.

When a chapter change needs a download or a release-list lookup, Reader shows **Đang chuyển chương…** over the reading area while keeping the current page visible. The indicator clears when the destination opens or the request ends. If the download fails, Reader stays on the current chapter and shows an error. Downloaded chapters open directly.

In **Ngữ cảnh**, add or edit sourced short-term and long-term notes, directional address forms, special terms, and style. Reference releases can run the upstream OCR export and display page text for review. **Rút ngữ cảnh** starts OCR when needed and sends a sample of up to twelve OCR pages to the configured OpenAI or Gemini translator. The app checks the cited text against the OCR and saves accepted suggestions with language, release, page, excerpt, and model. Address, terminology, and style rules are extracted when the reference language matches the target. Supported translation adapters receive eligible project notes by target language and chapter. Chapter-scoped notes must be known before the chapter being translated.

The **Ngữ cảnh** Prototype has searchable **Thư mục** and **Nhãn** views for the current work. The folder tree uses distinct icon colors for sections and note types. Select folders or tags in the sidebar tree. The evidence table starts directly below the breadcrumb and result count, and shares its space with the details pane when a row is selected. **Bộ nhớ truyện** groups saved notes and chapter summaries by type. **Đối chiếu bản dịch** and **Lượt dịch** group observations and saved translation context by chapter. Selecting a row shows its content, evidence and source. For a page comparison, both cited releases can be opened. The app opens available pages in Reader and otherwise opens a valid MangaDex chapter and page in the browser. The add and edit form opens on demand for notes in the active library.

Use **Alt+Left**, the dedicated Back key, or the navigation rail’s back arrow to return to the previous workspace. Inside the library, the same action first returns from **Ngữ cảnh** to the screen that opened it, from Reader to the current work’s chapter list, and from work details to the catalog with its search and filters. Each of those screens has its own back arrow. Returning from **Ngữ cảnh** to Reader keeps the same reading position.

The context menu can link or unlink a separate local MangaT SQLite library for the current work. **Tạo bản sửa** opens a linked note in the editor. Saving creates one editable local replacement for that source note and keeps the original citation alongside it. Eligible local edits are available to future translations under the usual target-language and chapter filters. Historical comparisons and translation snapshots stay available for inspection. The runtime can provide local per-work defaults through the ignored `config/context-sources.local.json` map of work ID to database path. Relative paths resolve from that file's directory. A local user selection overrides the default.

## File flow

Import images, a folder/CBZ, or text through the appropriate importer. The user supplies enough identity/language information to start, but unknown original-language provenance is allowed. The engine assigns assets and segments stable IDs.

Dragging local files over the desktop file workspace or editor file list reveals a drop cue. Releasing the files plays a ring and checkmark to acknowledge the drop gesture. The file view still reports the actual import result. The cue takes its motion from the public preview of [File drop](https://designbookmark.com/motion#db-file-drop).

Copy local images or folders in the system file manager and press **Ctrl+V** while the translation file workspace or editor file list has focus. The paste uses the same import path as dropping the files. Text fields still accept pasted text.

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

**Implemented prototype.** The companion popup and library accept an English chapter link and a Vietnamese reference link. This path matches MangaDex work and numeric chapter identity before downloading the releases locally. In Reader, the user can request up to three automatic page comparisons or select matching page numbers. **Dịch chương** handles translation and lettering. Panel-level alignment, split chapter mappings and automatic reference edition switching remain proposed. See the [matching and memory design](../architecture/TRANSLATION.md#paired-english-and-vietnamese-releases).

Reader can continue while background discovery runs. If original-language evidence is found, the source policy and confidence are updated only for the verified aligned scope, with provenance retained.

## Reader controls vs system setup

In dark themes, the file translation, prompt management, replacement rules, rich-text rules, batch management, About, and Editor pages share the series catalog's charcoal workspace background. The Editor canvas uses its own background for artwork and overlays.

The file translation page places the input list beside the workflow, output folder, start/stop button, and task progress. On narrow windows, the task controls sit below the list. While a task is running, an empty input list directs the user to task progress.

**Prompt Management** gives the file list a narrow, resizable column and puts **Edit** and **Apply** next to the selected file in the preview. The list marks the prompt in use and groups file commands in its menu. At narrow widths, the list sits above the preview. Glossary categories show their tables directly below their headings.

When selections change in quick succession, Prompt Management renders the last selection in the series. **Apply** updates any pending preview before saving the selected prompt. **Edit** opens the selected file even while its preview is pending.

**Replacement Rules** and **Rich Text Rules** derive the color of **Add Rule**, the active tab, selected rows, and editor focus from the current theme. Blue themes use a subdued navy button and a softer blue accent. Secondary actions use neutral buttons.

The **Common**, **Horizontal**, and **Vertical** tabs share one row with **Edit YAML**. A sliding underline marks the selected group. Narrow layouts replace the tabs with a group picker. In YAML mode, **Back to Table** returns to the previously selected group.

The numbered rows show execution order within each rule group. Drag a row by its number or use the move buttons. Clear the filter before reordering. **Test Rule** applies one selected replacement rule to sample text and shows the result without changing the rules file. In **Rich Text Rules**, cells show a sample of the saved style. Opening a style slides in an editor with a live sample for font, color, stroke, and glow. It takes the full available width on narrow windows. **Apply Style** saves the draft to the selected rule.

In **Batch Management**, the rule set sits above a resizable workspace. Conditions and collapsible action groups sit beside the preview when both fit. When either pane needs more room, tabs give rule setup and preview the full width. The rule setup uses one vertical scrollbar outside the controls. Running a preview shows the matching regions. Selecting a row shows a before-and-after comparison alongside the table on wide windows. In the narrow preview, **Compare selected region** opens that comparison and **Back to results** returns to the table. The Apply button shows the number of checked regions, and the backup switch is next to the write controls.

Scrolling over a **Line spacing** field scrolls the rule setup, even when the field is focused. Type a value or use the field's step buttons to change it.

Reader needs simple language, translation, display, and progress controls. Provider setup is a real onboarding need if the eventual distribution uses user-supplied API keys; that product choice remains open.

In desktop **Settings**, the left menu groups application settings, library location, and translation stages. The form uses the available window width. Sections switch immediately, and the selection highlight slides between menu items or between selected setting rows. **General** groups options by performance, batching, output, and diagnostics. The folder actions are in **Library**. Setting rows show a short explanation where available. Selecting a row updates **Details** with the full description and configuration key. On narrower windows, open **Details** above the form. Settings still save automatically, and **Import Config** and **Export Config** remain in the page header.

Desktop on/off preferences use a 52 × 32 switch with a stretching thumb and the current theme accent for the on state. Labeled actions use a heavier label and a 40 px minimum height where the layout allows it. Standard actions use a subtle tint from the active theme. Expanders, tabs, menu choices, and compact icon controls keep their interaction patterns.

In the Qt Prototype, **API Management** opens on **All API keys**. It lists saved connections and legacy feature keys together, with masked secrets. The routing diagram above the table shows the selected translation engine or the usable preferred connection and its enabled fallback connections. Searching the table leaves the diagram scoped to the active preset. Search by connection name, provider, or model. Add an OpenAI-compatible connection from a provider preset or supply a custom URL and model IDs. An API preset stores its own connections and preference.

Selecting a tab slides its content in from the side corresponding to its position in the tab bar. The page title and preset controls stay in place. Tabs switch instantly when Qt animations are disabled.

Pin a translation key to use the list for cloud translation. The app tries that key's models in their configured order, then tries other keys explicitly enabled as fallbacks. **Use selected engine** returns to the provider settings for the chosen translation engine. **OCR**, **Colorization**, and **Render** continue to use their own settings. Use the play button on a translation connection row to test its saved models, or **Test Current Tab** for the settings of a feature. For new connections, enable image input only when all selected models support it. High-quality translation sends text alone to connections with image input disabled.

Do not expose embedding dimensions, retrieval internals, prompt token packing, or vector-index settings in the ordinary reading flow. Appropriate debugging details belong in advanced settings and sanitized logs.
