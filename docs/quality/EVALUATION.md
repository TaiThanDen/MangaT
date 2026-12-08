# Evaluation and release checks

This guide covers evaluation design, release checks, and desktop regression scenarios.

## Principles

Measure the complete experience: acquisition → source reading → translation → context continuity → lettering → persistence → resumed reading. A fluent output or attractive screenshot alone is insufficient.

Human source-language expertise is required to verify difficult meaning and literary choices. LLM judging, back-translation, and automatic scores are supporting signals, not sole release gates.

## Pilot tracks

| Track | Purpose |
| --- | --- |
| Japanese original → Vietnamese | Cultural terms, ruby, names, speaker ambiguity |
| Chinese original → Vietnamese | Native concepts and language-specific extraction |
| Korean original → Vietnamese | Native conventions, webtoon layouts and extraction |
| Chinese/Korean relay of Japanese → Vietnamese | Provenance limits, lost information, original/relay disagreements |
| Aligned editions and existing translations | Term inheritance, alignment quality and conflicts |
| Novel text | Narration, dialogue, voice and long context |

Begin with roughly 30–50 varied pages to discover extraction/layout failures plus a multi-chapter mini-arc for continuity. This is a pilot sizing proposal, not statistical proof of general quality. Expand fixtures according to failure modes.

Use synthetic, public-domain, licensed or otherwise explicitly redistributable fixtures for public CI. Keep private evaluation content outside Git. User-provided screenshots are not automatic redistributable fixtures.

## Baselines and ablations

1. Model with current source only.
2. Add structured terms, character/address rules and recent context.
3. Add distant hybrid retrieval with evidence.
4. Compare OCR + image context against direct VLM extraction on the same pages.
5. Compare model/provider and embedding candidates on identical held-out cases.
6. Compare fit/layout approaches without changing translation meaning.

Record prompts, models/versions, parameters, source revisions, image resolutions, costs, retries and context snapshots. Do not compare different source inputs as if they were controlled model results.

## Measures

| Dimension | Measures / review |
| --- | --- |
| Acquisition | Correct page count/order, missing/duplicate pages, source/edition match |
| OCR/layout | Text coverage, reading order, source-text errors, region grouping |
| Translation | Mistranslation, omission/addition, names/numbers, terminology, voice, address consistency |
| Retrieval | Recall@k on gold evidence, correct passage, chronology and project isolation |
| Rendering | Overflow, missing glyphs/diacritics, collisions, readability, emphasis hierarchy, cleanup damage |
| User value | Time to readable page, correction time, reading interruptions, fallback usefulness |
| Runtime | p50/p95 latency, peak memory, disk/model load, request/token/image usage and actual cost |
| Durability | Crash/resume correctness, duplicate prevention, saved-state truth, index recovery |
| Data assessment | False promotion, missed mistranslations, alignment errors, judge disagreement/calibration |

Exact numeric quality thresholds and release hardware budgets remain open until pilot measurements. Structural invariants such as complete segment accounting, valid references and no silent clipping should be executable checks.

## Required failure cases

- Large, overlapping, connected and irregular balloons; text over panel boundaries.
- Bold/colored/rotated lettering, large move names with small annotations, black backgrounds and integrated SFX.
- Vietnamese accents, unsupported glyphs, target expansion and long names.
- Low-resolution or uncertain OCR; punctuation-only regions; mixed scripts.
- Missing context, ambiguous speakers, same-spelling different senses and term revisions.
- Relation/address changes and distant callbacks to prior chapters.
- Future revelation filtering, including flashbacks with different event/knowledge times.
- Shifted chapter/page numbering, one-to-many alignments and false work matches.
- Lazy loading, CDN access, login, expired URLs, network failure and unsupported sources.
- Cancellation/crash between SQL commit and index update; bounded retry without duplicates.
- Pack update conflicts and preserving personal overrides.

## Data leakage controls

Split works/scenes used to optimize prompts/examples from held-out evaluation. Do not insert the target answer into the context of a new-translation benchmark. Existing-translation inheritance is a separately labelled track.

A distant-context test specifies the correct prior evidence and knowledge boundary. Full-story summaries generated from future chapters cannot be used to claim earlier-chapter continuity improvements.

## Acceptance and reporting

Map pilot cases to [AC-01 through AC-12](../product/REQUIREMENTS.md). A reader fallback can satisfy readability while still recording that inpainting/typesetting was not successful for that region.

Reports distinguish design estimates, documentation claims, prototype observations, and measured results. Record material limits and unresolved failures, not just successful samples. Market tools require hands-on evaluation before claiming superior quality.

## Desktop regression checklist

For each run, record the build, environment, steps, and actual result in the PR verification table. Use synthetic pages and an isolated library. Check Windows desktop behavior on the packaged app and record the animation backend where relevant.

| Area | Check |
| --- | --- |
| Chapter translation and CUDA | Simulate memory pressure and an OOM. The batch shrinks, the affected page retries on CPU, and later pages can use the GPU. Resume from checkpoints with the same inputs and invalidate them after input changes. |
| Continuous translation | Enable continuous translation on a MangaDex series. Finish the active chapter, look up an unlisted next chapter, download missing source pages, and translate in the background without moving the Reader. Simulate download failure and retry, reusing saved work. Check disabling the toggle, a translation failure, and cancellation during the download. | Linux fixture checks covered lookup, download, background translation, reading position and cancellation. The earlier missing-source stop check predates automatic MangaDex download. Live MangaDex and packaged Windows verification remain open for this path. |
| Reader translation overlay | Start a chapter, navigate to an unfinished page, then finish one page. Its blur should already be present on entry. The first saved translation should appear automatically. Check Wave, Working, and the particle exit on the desktop. |
| Saved translation on chapter open | Open and resume a partly translated chapter with two saved languages. Prefer the selected target language, preserve the saved page, show source images where the translation is missing, and allow a manual switch to Source. Repeat with a missing output file. |
| Chapter transition | From the last page, open the next chapter in fullscreen with a deferred download. Show **Đang chuyển chương…** with moving dots while the current page stays visible. Open the next chapter at its first page on success. Keep the current position and allow retry on failure. Open a cached chapter immediately. |
| Library cards | Search, filter and open a card. Change target language and verify that **Translated X/Y chapters** counts only complete chapters in that language. Duplicate editions of a chapter count once in the total. |
| Library detail and metadata | At wide and narrow widths, confirm that the detail panel stays static without Border Beam. **Read from beginning** opens the correct downloaded chapter and Back returns to its detail. The publication status aligns with genre tags and wraps without overlap. Check that the catalog filters sit above the full-width card list. |
| Reader dialog and sidebar | Try Cancel, Resume and Retranslate on a partial chapter. Compare button colors across themes. Open and close the floating sidebar and check that the image keeps its size. |
| Reader collapsible groups | Collapse and reopen Display, Translation, and Translation Mode. In pinned and floating sidebar modes, inspect intermediate frames for duplicated or clipped controls. Keep Translate Chapter and Stop accessible when Translation Mode is collapsed. |
| Back and fullscreen navigation | Use the Back button, `Alt+Left`, and the Back key from Reader, Context, library detail and tool pages. Confirm that entering Context exits fullscreen and returning restores the chapter and page. Check that the compact arrow beside the series title and the title itself work, and that returning to the catalog keeps its filter. |
| Extension download progress | Close and reopen the popup mid-download. Verify that it tracks saved pages, reaches 100% only after the chapter is accessible on desktop, and offers a retry after a recoverable failure. |
| API error and resume | Simulate a provider HTTP 503 timeout. Verify that the Reader explains the retry and resumes using saved translations after a stop and restart. |
| Translation latency diagnosis | Compare progress at the same page count on matched fixtures. Record API wait and retries, remaining VRAM, and cleanup backend and duration. Inject HTTP 503 separately from cleanup OOM to isolate their effects. |
| Free translation hint | Expand and collapse Translation settings. The Vietnamese hint appears beneath the toggle and fits the sidebar. |
| Free translation workflow | From the main translation screen, select Free Translation for Vietnamese with a supported provider and run synthetic pages through OCR, context-aware translation, and export. Check that Standard Translation remains selectable. |
| Reader edge controls | Hide the Reader header, then hover and click both side controls. Check their default background, hover state, and navigation. |
| Main sidebar and startup destination | Check icon legibility and ordering when expanded and collapsed. Verify that all ten icons open their own tabs and the library is first. On launch, verify that the library catalog opens and Back from the translation screen returns there. | Linux Qt offscreen reported 57 passed and one skipped for the icon change. The later startup change had 67 passed and one skipped. Interactive Linux and packaged Windows checks for the new startup destination remain open. |
| Vietnamese UI and shortcuts | Switch to Vietnamese, open a file dialog, assign a Reader shortcut, restart and check its label and behavior. |
| API key list layout | Pin a key and test its connection from its row. At 800 px window width, check that **Preferred** sits before the connection status and all row actions fit. |
| API page theme and tab motion | Check background colors for the API page and all five key-list tabs in light and dark themes. Switch tabs in both directions, rapidly, and while resizing. The title and configuration selector stay fixed. With Qt animations disabled, the change is immediate. |
| Replacement rules and toggle appearance | Load old settings with bundled notes and a distinct user note. Switch the toggle on and off. Bundled notes show in English, the user note is preserved, and the toggle is blue when on and gray when off. |
| Linked translation context | Translate with both default and free modes using a fixture with directional address rules and terminology. Filter out future chapters and allow completed-chapter memory to reach the next chapter. |
| Context workspace | Switch groups in the folder tree, select an entry, and open its detail and citation beside the content table. Check group icons and table space with the detail pane open at 1180 × 600. |
| Vietnamese address ambiguity | Use synthetic scenes with a direct addressee, a third-person mention, individual self-reference and a collective subject. For history evidence and review filtering, score speaker, listener and meaning separately. Replay the same pre-review draft when isolating the effect of a review filter. | Reviews found mistaken direct address and speaker attribution. An exploratory A/B still missed role errors, and a provider follow-up produced no result after authentication failed. Keep the candidate changes under evaluation. |
| Dialogue lettering | Re-render synthetic gray text on a light even background. Remove only the automatically added dark outline and keep source and manual outlines. Check saved-result re-render separately. |
| Dialogue number wrapping | Re-render a narrow Vietnamese balloon containing `10. 000`. The output normalizes it to `10.000` and keeps the number on one line, reducing the font size if needed. Check that inline styles survive repair. |
| Reader lettering style preview | Open Edit Text Style, regenerate a preview, and confirm it in place. Check that leaving before confirmation discards the draft. With the remember option enabled, check reuse on a matching source region. Exercise both the WebGL transition and Qt mosaic fallback. |
| Library location and app restart | Move a test library, disconnect and reconnect its storage, and check that the original remains usable after a failed move. Trigger a translator reload and verify app restart preserves settings. |
| Startup and update notification | Start in dark mode. Mock an absent release, a prerelease, a stable release at the same version, and a newer stable release in the MangaT runtime fork. Only the newer stable release should prompt and open its release page. |
| About links and file drop | Verify that About opens runtime source and project documentation. For QR rendering checks, use synthetic codes. Drag files over empty and populated translation queues and verify theme-colored feedback, then confirm that Add Files still opens the file picker. |
| Test library isolation | Point app configuration at a sentinel SQLite library, run the affected suites, and verify that the database bytes and directory listing stay unchanged. |
| Tab import metadata | Import chapter images with a detected series name and readable cover. Confirm the library uses the title without a synthetic suffix, saves the cover with the chapter, keeps the chapter list aligned, and preserves the reading position on reimport. | The 58-page fixture and Qt layout check passed. The affected live tab was not retested. |
| MANGA Plus import | Paste a MANGA Plus link into the desktop app and check the browser handoff and failure guidance. From a readable Chrome chapter in vertical mode, verify ordered story images, exclusion of interface panels, rejection of incomplete captures, and restoration of the original scroll position. | A live Chrome run imported 53 valid story images in order into an isolated library. Authenticated capture was exercised with a mock. |
| Chrome popup theme | Choose Follow MangaT and change the desktop theme with the popup open. Verify live updates to light/dark mode and accent color, the dark background, and explicit popup overrides. | The live Chrome check confirmed synchronization while the popup was open. |
| Control focus and library buttons | Select API tabs with the mouse and arrow keys and check their active underline. Click a toggle and then reach it by keyboard. Keyboard focus remains visible. Check the lighter label weight on Continue Reading and Read from Beginning. | The tab and toggle interactions were checked with Qt. The library button typography was changed in the same set of handoffs. |
| Embedding provider configuration | Switch providers, verify default URLs and isolated credential settings, and check insert and retrieval with compatible 512-dimensional fixture vectors. Exercise SiliconFlow, Ollama, LM Studio, vLLM and Hugging Face TEI using mock responses. | The provider configuration handoff reported 35 tests passed. Live calls to the newly added providers remain unverified. The consolidated repo also checked retrieval with mock vectors. |
| Prompt selection preview | Switch prompt files rapidly, apply the final selection, and retry after deleting it. Check that preview work is coalesced, Apply resolves the selected file, and the active prompt survives a missing file. Compare recorded request payloads for both HQ providers. | The handoff reported one preview across 60 rapid selections and unchanged payloads across 12 comparison requests. A follow-up ran 104 tests and 9 subtests outside the sandbox with fixtures. |
| Reader lettering selection and undo | Draw a freehand placement region or mark stray text, regenerate, undo with Ctrl+Z, redo with Ctrl+Shift+Z, then edit after undo to clear the redo stack. Enable Confirm after a valid preview is ready. | Qt checks exercised editing in the active preview before confirmation. Packaged Windows keyboard interaction remains open. |
| Editing while a chapter translates | Edit and save a finished page while another page is processing. Preserve the open draft when that other page finishes. If the current page is being retranslated, enable Edit Text Style when its new translation has been saved. | Qt fixture checks covered both timelines. |
| Wayland lettering window stability | On Ubuntu Wayland, enter Edit Text Style and verify that the Reader remains visible through the EGL wave, region selection, and Qt mosaic reveal. Exercise Cancel, Regenerate and Confirm. | The disappearing-window defect was reproduced on Wayland. A sample-page run checked window stability and all three actions after the fix. Two automated checks passed. |
| Formatting Rules page | Open text rules, the 12 bundled dialogue presets and the remembered styles list. Inspect previews on light, dark and patterned backgrounds, switch tabs and resize the window. Apply or remember the style in Reader. | Wayland checks covered widths of 1280, 665 and 495 px and the tab transition. The handoff reported 57 related tests passed and used fixture data for remembered styles. |

## Current documentation checks

`python3 scripts/check_docs.py` checks local Markdown links, basic formatting, and required project documents. `git diff --check` checks whitespace. These do not validate runtime translation, source APIs, fonts, or rendering.
