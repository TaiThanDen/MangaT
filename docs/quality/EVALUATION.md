# Evaluation and release checks

Status: evaluation plan with Prototype diagnostics including [a live chapter 1 retrieval comparison](#chapter-1-cold-start-comparison) and earlier [Qt runs](#run-registry). A release benchmark and a controlled comparison of historical story memory remain open. Updated: 2026-12-05.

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

### Chapter 1 cold-start comparison

On 2026-12-05, a manual two-arm diagnostic translated 78 aligned turns over 11 story pages of *Our Aimless Nights* chapter 1 from the English edition. Both arms used Gemini 3.1 Flash-Lite, identical source images and verified transcripts, the same scene prompt, three page groups and temperature 0. Both omitted prior chapters and translated-page history. Only the retrieval arm added four Vietnamese style examples from other works per group, retrieved live using Cloudflare Qwen and the local vector index. The Vietnamese scanlation by Chú vịt vô tri was held out of generation and used during review.

The outputs differed on 18 turns, or 15 after normalizing punctuation, case and spacing. A single reviewer compared anonymized outputs by page. Retrieval was preferred for naturalness on two pages and for fidelity on one page, with the rest tied in each criterion. Address choices tied on all pages. Both arms retained a speaker/listener ambiguity on page 4 that the Vietnamese reference resolved. The finding covers one chapter and one generation per arm. This diagnostic did not enable automatic Reader translation or run the OCR and lettering pipeline.

### Chapter continuation diagnostic

Gemini 2.5 Flash-Lite translated six source OCR turns from one English chapter in two requests. Both requests used the same English text, speaker hints and generation parameters. The second included four Vietnamese OCR examples from strictly earlier chapters. The Vietnamese OCR for the same evaluation chapter was held back from both requests and compared afterward. Pairings were checked by dialogue meaning rather than matching turn numbers, since the English and Vietnamese editions have different page counts and two selected turns change order.

Earlier examples moved the speaker's first-person and honorific forms toward the held-out edition in one conversation direction. The reverse address direction still diverged. Some formal wording and literal phrasing also remained different. This result supports testing directional rules separately from style examples. The experiment used text only and did not test OCR accuracy, image lettering, corpus retrieval, quality across chapters, or production costs.

For the next evaluation, freeze a multi-chapter mini-arc of confirmed EN–VI pairings. Compare current source alone, the same input plus approved directional rules and recent context, then the same configuration plus optional distant retrieval. Check coverage, fidelity, speaker-specific address in both directions, term continuity, style fit, actual earlier evidence retrieved, and zero future-chapter leakage. Keep the target edition for scored chapters out of the prompt. Include a no-reference title and a reference edition switch before a production decision.

### Qt continuation pilot

For *Oukoku e Tsuzuku Michi*, the app imported the 31-page English and 29-page Vietnamese releases of chapter 63 and the 38-page English release of chapter 64. The pilot selected two chapter 63 page pairs and, after the quote check was added, produced nine OCR-corroborated examples. The chapter 64 page 6 vision preview ran through the Qt Reader twice with the same Gemini model, once with earlier examples and once with an empty context. Both returned six visible segments. The Vietnamese chapter 64 reference was held out and the page was matched by content to page 5 of that reference.

Both variants conveyed the main dialogue and kept Nonna's spelling. Some phrasing changed with context, but it did not reproduce the held-out forms for Erich and Aegir. The rendered app pipeline also ran for that single page with CPU detection, OCR, Gemini, cleanup and Vietnamese lettering. It saved a PNG. Visual review found readable Vietnamese text inside the bubbles, an English interjection retained, and no obvious clipping on the sample. Initial models had to be downloaded and the worker reported about 116 seconds for the test page. This is first-use evidence only. The test does not establish a whole-chapter runtime, a quality gain from paired context, a complete chapter memory update, or a release benchmark.

### Chapter 11 blind comparison

For the same pilot work, leave Vietnamese chapters 1–10 out of the initial run and hold back the Vietnamese chapter 11 release. Run the normal Qt worker on the English chapter 11 release with empty work context, no external RAG seed and no reference import. Keep the model, OCR and rendering settings fixed. Freeze source and result paths and content digests before acquiring or reading the Vietnamese holdout. Within-chapter context from the English source is permitted.

Match pages by visual evidence and match dialogue by scene, region and meaning. Keep unmatched and partially matched material separate. Review whether differences originate in source-edition wording, English OCR or region order, speaker/listener attribution, omitted or invented meaning, target terms, register, or lettering. A human translation can use localization choices that differ from an acceptable literal translation. Record evidence for each selected difference before assigning an error.

Use the blind result as a fixed baseline. Diagnose reproducible cases before changing the workflow or schema, then measure the chosen change on the same source and reserve another chapter for confirmation. For improvements involving historical memory, run a separate condition with only strictly earlier material and keep Vietnamese chapter 11 excluded from every generation prompt.

The first blind run used the English release as the only translation input. The Qt CPU worker completed 19 of 19 pages and saved 136 translated regions. The page and region files were locked before the 39-page Vietnamese release was acquired. Visual fingerprints yielded 18 page anchors (English pages 1–2 and 4–19 to Vietnamese pages 1–18). The third English page and Vietnamese pages 19–39 have no accepted one-to-one match. The 136 regions count pipeline output and does not measure dialogue coverage or translation quality.

| Reviewed scene | Observation | Implication |
| --- | --- | --- |
| Journey north, English page 12 / Vietnamese page 11 | The output used `tôi / các cậu` where the human release used `anh / hai em`, and `tôi / anh` where the corresponding reply used `em / anh`. The name Schwartz differs from Schwarz as printed across editions. | Track speaker, listener (including groups), direction of address, confidence and the scene evidence. Keep source spelling and canonical alias distinct until evidence links them. |
| Reward, English page 9 / Vietnamese page 8 | The rendering addressed the visible male protagonist as `cô`; the reference uses `ngươi`. Several Japanese laughter marks became isolated romanized words. Both images show a total of 100 and a bounty of 50; the Vietnamese research OCR misread the bounty as 100. | Resolve the listener using art before choosing gendered forms. Classify speech, thoughts and SFX separately. Check disputed names or numbers against pixels before scoring. |
| Return deadline, English page 16 / Vietnamese page 15 | The English artwork actually repeats two utterances across three balloons. The regions are distinct. | Mark the repetition as present in the source. Geometry and pixel evidence are necessary before suppressing suspected duplicate OCR. |
| Lettering, English pages 6 and 12 | The exported layout splits Vietnamese syllables such as `nê[BR]n` and `khô[BR]ng`. | New translation sidecars save the linguistic text before layout in `translation_pre_layout`. MangaT uses it when building memory and falls back to `translation` for older sidecars. Compare the snapshot with rendered text to attribute layout defects. |

A two-page exploratory pass gave Gemini the English images and asked for speaker, listener and speech kind. It changed `cô` to `ngươi` in the reward scene and separated SFX from speech in the JSON. It still missed `anh / hai em` in the travel scene and recorded only one listener for a plural utterance. It also returned some lines out of reading order. Neither the Vietnamese images nor their OCR were sent in this pass. The sample was selected after comparing the baseline against the holdout, so it is diagnostic evidence. A complete live worker rerun after the sidecar change hit the provider quota. Local checks ran postprocessing, Qt rendering, JSON reload and memory extraction with both new and legacy sidecars.

For the next controlled comparison, keep references outside generation and vary one component per run. Use a source-image check for ambiguous speakers, reading order, overlapping or low-confidence OCR, disputed numerals and SFX. Carry speaker, listener, speech kind and uncertainty as segment metadata and promote an address or term to work memory only with project-scoped dated evidence. Score meaning, address and register, names and numbers, completeness and lettering separately. Judge the tuned workflow on pages or chapters outside this diagnostic sample before enabling it for all pages.

### Chapter 11 continuation from existing Vietnamese releases

The continuation scenario keeps the human translations of chapters 1–10 intact, extracts memory from them, and translates the English chapter 11. The human translation of chapter 11 is used only for comparison. The empty-context run above is the control. For this diagnostic, a read-only research index supplied real Vietnamese OCR for all ten historical releases, covering 348 indexed pages. Codex curated 23 compact records with release and page evidence, including summaries for chapters 6–10. The local Qt library stored them and built the actual reader continuation snapshot. This used existing OCR and curated excerpts. Automatic extraction from ten newly imported releases was outside this diagnostic.

The reader formerly ignored `short` notes from reference extraction and only used completed chapter summaries. It now uses sourced reference notes within the five-chapter window when a full chapter summary is absent. The selected target language, work and strict earlier-chapter boundary still apply. The test verifies that this result can be loaded by the translator configuration.

The first live worker attempt failed a schema check: a context field `evidence_ids` was given as a list where a string was expected. The code fix is not yet covered by an automated test. A later live attempt reached Gemini with the historical snapshot and returned HTTP 429 (quota) before completing a page. The worker stopped with "No completed baseline", made no retry or resume (AC-10 not met), and the `continued/` output has no images. No Gemini run completed the "with historical memory" condition for chapter 11. For a local replay, Codex translated the previously selected English pages 9 and 12 using the historical snapshot. The Qt renderer applied those lines to the saved OCR regions and inpainted images. The outputs were frozen before this review pass. The comparison pages had already been examined during the earlier diagnostic, and the two translation variants use different translators, so the result cannot isolate the effect of memory or assess the complete chapter.

| Scene | Result after using historical memory | Remaining difference |
| --- | --- | --- |
| Journey north, English page 12 / Vietnamese page 11 | The reply uses `em / anh`, and the spelling Schwarz and the name Liên bang Olga follow earlier evidence. | The group address remains `hai người` versus `hai em` in the reference. The pair rule for Aegir and Carla does not establish how Aegir addresses both listeners together. One interjection remains in English because it was absent from the OCR regions. A separate long line also extends outside its bubble. |
| Reward, English page 9 / Vietnamese page 8 | The replay removes the incorrect `cô` and uses `xu vàng` from the historical glossary. It preserves the original total and bounty. | The human release uses `ta / ngươi` and more localized phrasing. The available examples came from other relationships and do not establish this particular speaker's address rule. |

Prioritize group-aware speaker/listener evidence, checking for untranslated bubbles against the source image, and testing fit independently of wording. The follow-up scored run should use the same translator and settings in both conditions, keep one variant without memory, and reserve a new chapter for confirmation.

### Automatic extraction with Gemini 3.1 Flash-Lite

An isolated library replay called the app's reference extraction function with `gemini-3.1-flash-lite` and five existing Vietnamese OCR pages per chapter, across chapters 1–10. Earlier pages were sampled in the harness. The model wrote the notes, and the app retained 49 after its shape and exact-quote checks (15 short, 16 long, 12 terms, four address, two style). No curated notes from the prior replay were copied into this library. The Reader selected 23 entries through its ordinary context builder, including all five short-term slots. The Vietnamese chapter 11 release was outside extraction and generation.

The exact-quote check verifies text overlap with the stored OCR. The snapshot used the older `Aegir → Carla` form from chapter 5 and did not establish a rule for addressing Carla and another companion together. This shows the need to validate the relationship and prioritize contextual relevance as well as evidence text when selecting address notes.

The chapter 11 translation run with this snapshot was interrupted when the test target changed. Its partial output is excluded from the chapter assessment.

### Chapter 3 continuation from chapters 1–2

The English release is split into chapters 3.1 and 3.2 with 23 and 18 pages in the MangaDex feed. The test includes both parts in order. Use a separate MangaT library with model-generated history from Vietnamese chapters 1 and 2 only. Supply earlier reference OCR to the same extraction function used by the Reader, with its bounded page sampling. Freeze the resulting prompt and every English input before translation. After the English parts finish, import the single Vietnamese chapter 3 release for visual matching and comparison.

The isolated test read existing OCR indexes for 37 pages of Vietnamese chapter 1 and 38 pages of chapter 2. The normal app sampler selected 12 per chapter. Gemini 3.1 Flash-Lite produced 13 retained notes, six from chapter 1 and seven from chapter 2. The actual Reader context function selected ten items, including a short slot for each prior chapter. Its snapshot mentions Lucy but has no directional address rule for Lucy and Aegir.

The Qt worker completed all 41 English pages and exported 378 regions containing translation text. All PNGs and sidecars passed digest verification. The Vietnamese YEros_Team release was acquired only after the outputs were frozen. Visual fingerprints provided 38 high-confidence page anchors against its 40 pages. The region count measures output, and the comparison below is a sample of semantic and layout evidence rather than an overall accuracy score.

| Scene | Observed difference | Follow-up |
| --- | --- | --- |
| Two years later, English page 26 / Vietnamese page 25 | Gemini used `cậu` and described Aegir as having grown up. The reference has Lucy call him `nhóc`, refer to herself as `chị`, and specifically comment on his height. Aegir's nearby first-person narration preserves the quiet tone. | Retrieve or record a direction-specific, scene-specific relationship rule. Use the image when the English statement is more general than the visible gesture and tone. |
| Map and neighboring powers, English page 18 / Vietnamese page 17 | Gemini used `Liên minh Olga` and `Galland` where the reference uses `Liên bang Olga` and `Garland`. These terms had no matching entry in the chapter 1–2 context. The source and English OCR show a maximum army size of 3,000,000, but the pre-layout translation says 300,000. | Keep new aliases separate until corroborated. Check numeric literals against the recognized source before rendering, and verify ambiguous digits against the image. |

The full-page review resolved the three initial gaps. Local image features matched English page 7 to Vietnamese page 7. English pages 14–15 and 39–40 match the right and left halves of Vietnamese spreads 14 and 38 respectively. Every English output page can therefore be reviewed alongside a Vietnamese story page or half, covering all 39 story pages. Vietnamese page 40 is a release notice.

A standalone evaluation script used Gemini to compare all 378 translated regions across the 41 output pages with OCR from the Vietnamese release. The script generated a local HTML report with candidate matches and comments. It found no candidate for 114 regions, including sound effects and regions that need a visual check. The remaining matches are provisional because OCR and automated alignment can misread or pair the wrong lines. The Reader provides translation and page context. The standalone script provides the full-chapter comparison report.

The same Lucy-to-Aegir dialogue begins with `tôi/anh` on English page 1, changes to `ta/ngươi` on pages 2–3 and uses `ta/cậu` on pages 4–6. The corresponding Vietnamese dialogue retains `chị/nhóc`. Lucy uses `tôi/cậu` in the lesson on page 20 and returns to `ta/cậu` on page 25. The chapter also has a different-direction and narration issue, with Aegir's internal narration using `anh` on page 41 where the reference uses `tôi`.

A three-page worker rerun with page continuity enabled verified the new sidecar field and showed that page 3 received both earlier pages from the previous batch. The rerun used `ta/ngươi` across the three pages. This removed the observed early variation on the sample while still differing from the reference's `chị/nhóc`; the first address choice remains unverified when the historical snapshot lacks a matching rule. The 41-page comparison above uses the original full worker result.

## Run registry

Every QA run lists its inputs and status here so a result is not read as more than it is. The sections from the chapter continuation diagnostic through the chapter 3 continuation are **Prototype** diagnostic evidence. Their "next evaluation" paragraphs are **Proposed**. Thresholds are **Open** (O-007).

Run folders sit in a local, Git-ignored `qa-output/` directory. They are not published, so the manifests there cannot be re-checked from this repository. Durations are estimates from file modification times, not measurements. Request counts, token counts and cost were not recorded for any run.

| Run (local folder) | Purpose | Translator / model | History memory | Status and result | Frozen evidence |
| --- | --- | --- | --- | --- | --- |
| Chapter continuation diagnostic | Text-only test of earlier examples on six English turns | Gemini 2.5 Flash-Lite | Four earlier Vietnamese OCR examples versus none | Completed. Text only, so it says nothing about OCR or lettering | Not recorded |
| Qt continuation pilot (chapter 64, page 6) | One-page vision preview and render | Gemini (same model in both variants) | Nine OCR-corroborated examples versus empty | Completed, about 116 s including model download. First-use evidence only | Not recorded |
| `mangat-ch11-blind-20261130` | Blind baseline for chapter 11 | Gemini 2.5 Flash-Lite, CPU worker | None (`context: []`) | Completed 19 of 19 pages, 136 regions. The region count is an output count, not a quality measure | `manifest.json` with SHA-256 per page and region file, written before the Vietnamese holdout was acquired |
| `mangat-ch11-continuation` | Chapter 11 with 23 curated history notes | Live Gemini did not complete. A two-page replay used a different translator | 23 notes curated by a person or agent, not extracted automatically | Incomplete. First a schema-validation error, then HTTP 429. The replay cannot isolate memory because the translators differ | `locked.json` with hashes for the two replay pages only |
| `mangat-ch11-auto` | Automatic memory extraction from Vietnamese chapters 1-10 | `gemini-3.1-flash-lite` for extraction | 49 notes kept (15 short, 16 long, 12 term, 4 address, 2 style). 23 were selected into context | Extraction completed. The translation was stopped when the test target changed, giving 7 images that are excluded from assessment. The log's "23" is the number selected and "49" the number stored | `extraction.json` and the prompt snapshot |
| `mangat-ch3-auto` | Full chapter 3 (3.1 with 23 pages, 3.2 with 18) with context from chapters 1-2 | Gemini 3.1 Flash-Lite, CPU worker | 10 items chosen from 13 notes | Completed 41 of 41 pages, 378 translated regions, about 17 minutes estimated. No candidate for 114 regions. Address, numeral and alias defects recorded above | `continued-locked.json`; 38 page anchors against a 40-page reference |
| `mangat-ch3-page-continuity` | Rerun of the first three pages of chapter 3 with page-to-page context | Gemini 3.1 Flash-Lite | Same snapshot as `mangat-ch3-auto` | Completed 3 of 3 pages, about 2 minutes. Three pages are too few to conclude anything | `continued-locked.json` |
| `mangat-ch11-ocr-lettering-20261201` | Fresh OCR, grouping, cleanup and lettering on all 19 English pages, CPU, isolated runtime | Reused stored Vietnamese lines through unique geometric and OCR-text matches. Zero translation requests | None | 141 fresh OCR regions. 133 matched a stored translation, including 102 lettered inline and 31 saved as Reader notes. Eight fresh regions were kept as source. Completed 19/19 in 402 s measured across the page runs | Local manifest with source and result SHA-256, per-page counts, new OCR boxes and PNG results |

The chapter 11 OCR and lettering rerun counts matches to previously stored OCR. It has no complete ground truth for OCR accuracy. Visual checks caught the number `50` read as `5O` and an interjection on page 12 read as an unrelated glyph. The legacy translations contain line-break markers inserted inside syllables. On page 6, a controlled replay restored one intact input sentence and verified that the new renderer kept the syllables whole.

A same-day recheck ran the local 48px OCR, detection and region grouping again on the same 19 source images using the current app checkout and its OCR settings. All 19 pages returned the same text, reading order, coordinates and stage counts as the 17:30–17:36 ICT lettering run. The recheck records the current source and OCR model hashes in the local `ocr-recheck-current-runtime.json`. The lettering images remain the earlier outputs.

Known limits that apply to the whole registry:

- The blind baseline and the memory conditions use different models (2.5 versus 3.1 Flash-Lite). They are not a controlled pair.
- The Gemini model names are experiment settings and not a default choice (O-001 stays Open).
- The two chapter 11 pages were examined before the replay, so that comparison is diagnostic only.
- The manifest format differs from run to run. Standardizing it is part of QA-001.

Proposed next runs: the same translator and settings with and without history memory, a held-out confirmation chapter that is never used for tuning, a resume test after HTTP 429, and a manifest per run with source, model, parameters, context hash, input and output hashes, duration, request and token counts, and errors.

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

These cases come from implementation and investigation handoffs reviewed through 2026-12-05. The evidence column records prior observations. For a new build, record the commit or build, environment, steps, and actual result in the runtime PR's Verification table. Use synthetic pages and an isolated library for repeat runs.

### Windows GitHub Actions

| Run | Revision tested | Windows result |
| --- | --- | --- |
| [Runtime fork Tests #3](https://github.com/TaiThanDen/manga-translator-ui/actions/runs/47380668843/job/145207598116) | Runtime `9f8108bb`, completed 2026-12-04 at 23:56 Vietnam time | **Pass.** 925 passed, 5 skipped, 6 warnings. Python 3.12.13, CPU, Qt offscreen. |
| [MangaT PR #2, runtime job](https://github.com/TaiThanDen/MangaT/actions/runs/47516160028/job/145662056516) | GitHub PR test merge `b81cca5` for head `c32754bd`, completed 2026-12-05 Vietnam time | **Pass.** 87 passed. Python 3.12.13, CPU, Qt offscreen. |
| [MangaT main, runtime job](https://github.com/TaiThanDen/MangaT/actions/runs/47959815611/job/147118978038) | MangaT `1d5a4bbd`, completed 2026-12-08 Vietnam time | **Pass.** 88 passed. The selected tests cover the native host, API/OCR error and cancellation handling, file-list clipboard paste, and prompt preview selection. Python 3.12, CPU, Qt offscreen. |
| [MangaT PR #3, first full Windows run](https://github.com/TaiThanDen/MangaT/actions/runs/47995725588/job/147238467689) | PR head `c999d7c`, 2026-12-08 Vietnam time | **Fail.** pytest collected 1,012 tests. Continuation and lettering reported failures. The process exited during Reader UI before pytest printed totals. |
| [MangaT PR #3, isolated Windows groups](https://github.com/TaiThanDen/MangaT/actions/runs/47997051281/job/147242866122) | PR head `8b1a96b`, 2026-12-08 Vietnam time | **Fail.** All 1,012 tests reached a result across three groups. 1,003 passed, 5 skipped, 4 failed, excluding subtest counts. Reader UI had 58 passed and 1 skipped. |
| [MangaT PR #3, Windows rerun with SQLite fixture fix](https://github.com/TaiThanDen/MangaT/actions/runs/47997962668/job/147245855495) | PR head `27db091`, 2026-12-08 Vietnam time | **Fail.** 1,004 passed, 5 skipped, 3 failed, excluding subtest counts. The SQLite case passed. Reader UI had 58 passed and 1 skipped. |
| [MangaT PR #3, first rendering fix](https://github.com/TaiThanDen/MangaT/actions/runs/47999241629/job/147250039754) | PR head `5614252`, 2026-12-08 Vietnam time | **Fail.** 1,006 passed, 5 skipped, 1 failed. Vertical bold and overlapping lettering passed. The vertical ruby body anchor still differed by half a pixel. |
| [MangaT PR #3, final rendering and wave fixes](https://github.com/TaiThanDen/MangaT/actions/runs/48000679833/job/147254753418) | PR head `e1f8e86`, 2026-12-08 Vietnam time | **Pass.** 1,007 passed, 5 skipped, 0 failed, plus 20 passing subtests. All three reported rendering regressions passed. |

The [runtime fork workflow](https://github.com/TaiThanDen/manga-translator-ui/blob/aded1be44034ea1d553beb5de709c15b6939ffe5/.github/workflows/tests.yml) runs `pytest test` on Windows with CPU dependencies and Qt offscreen. The [MangaT repository workflow](https://github.com/TaiThanDen/MangaT/blob/1d5a4bbd70a41434760d5b23ebd97ebb4c850d54/.github/workflows/tests.yml) selects four test files on Windows. As of 2026-12-08, the GitHub run lookup for fork main `aded1be4` returned no runs for push, pull request, or manual dispatch. The historical fork pass applies to its recorded revision. The working-tree wave and window patches exercised in the VM require evidence from their own revision.

The proposed [full-suite workflow](https://github.com/TaiThanDen/MangaT/pull/3) runs every test module. It isolates the Reader UI process and runs the remaining groups even when an earlier group fails. The test fixture closes its SQLite connection before deleting the temporary directory. A targeted Windows 11 VM run passed all three rendering regressions after the final body-anchor adjustment.

An isolated Ubuntu run of those three rendering tests reproduced the vertical bold width assertion. The ruby position and neighboring-lettering tests passed in that run. The Windows CI skips cover two Linux-specific tests, two cases whose font fixture is absent, and a path fixture that the runner's active code page cannot encode.

### Windows desktop checks

Use the Windows 11 VM for desktop and Chrome integration checks, and a Windows PC with the intended GPU and drivers for hardware acceleration. For each run, record the revision, Windows build, display scaling, rendering backend, and whether it was a VM or a physical PC.

| Area | Evidence from Windows | Check on the next build |
| --- | --- | --- |
| Launch, packaging, and general UI | The source-installed VM app opened. In a 900 px window, the Reader artwork and translation button remained visible in both themes at Qt scale factors 1.0 and 1.25. Windows display scaling stayed at 100%. | On a clean Windows profile, launch the intended distribution and verify the app shortcut, native file dialogs, drag and drop, scrolling, and Windows display scaling at 125%. Repeat after an update. |
| Reader and shortcuts | The VM verified single page, double page, vertical and horizontal strips, RTL navigation, F11 and Esc returning to the same page. The page-turn animation was visible and completed on the next page at Qt scale 1.25. | Verify focus after native dialogs and remapped shortcuts after restart. |
| Translation wave and focus | Before the fix, Windows 11 QEMU recorded deactivate, hide, show and activate events at the first translation. With a separate click-through WebEngine window, the full app at Qt scale 1.25 played the original SwiftShader wave after both clicks using a simulated translation worker. Reader stayed active with the same Windows handle, and no hide/show events were recorded. The Working badge appeared after the wave. | Recheck the translated-page reveal and reduced motion on Windows. The Qt fallback was verified separately on an earlier VM build. |
| Stop and restart translation | CI covers selected cancellation cases. No matched Windows/Ubuntu desktop timing was completed. | Use the same chapter, CPU configuration, and processing stage on both systems. Measure from **Stop** to an accepted restart and record whether the task was in detection, OCR, or a provider request. Confirm already-saved pages can be resumed. |
| Chrome extension and local library | Chrome sent two fixture images to the VM library and Reader opened both. On Comix, the popup connected and recognized chapter links. | Check fresh host registration, one real chapter import, multi-chapter download, retry, and duplicate import. Check a Windows library path containing spaces or Vietnamese characters and verify reading progress after restart. |
| Translation and GPU | The Windows CI jobs ran with CPU dependencies. | Verify a configured provider can translate a Reader chapter and a single image, then record the OCR, inpainting, and export result. On a physical Windows PC, check the original wave with the installed graphics driver and verify CUDA/ONNX where supported. |

### Regression cases

The proposed [full-suite workflow](https://github.com/TaiThanDen/MangaT/pull/3) runs every test module. It isolates the Reader UI process and runs the remaining groups even when an earlier group fails. The test fixture closes its SQLite connection before deleting the temporary directory. A targeted Windows 11 VM run passed all three rendering regressions after the final body-anchor adjustment.

An isolated Ubuntu run of those three rendering tests reproduced the vertical bold width assertion. The ruby position and neighboring-lettering tests passed in that run. The Windows CI skips cover two Linux-specific tests, two cases whose font fixture is absent, and a path fixture that the runner's active code page cannot encode.

### Windows desktop checks

Use the Windows 11 VM for desktop and Chrome integration checks, and a Windows PC with the intended GPU and drivers for hardware acceleration. For each run, record the revision, Windows build, display scaling, rendering backend, and whether it was a VM or a physical PC.

| Area | Evidence from Windows | Check on the next build |
| --- | --- | --- |
| Chapter translation and CUDA | Simulate memory pressure and an OOM. The batch shrinks, the affected page retries on CPU, and later pages can use the GPU. Resume from checkpoints with the same inputs and invalidate them after input changes. | Ubuntu automated cases passed, including `test_reader_batch_shrinks_under_pressure_and_can_grow_again` and `test_worker_retries_oom_page_on_cpu_and_resumes_gpu`. The RTX 3050 trial used synthetic images and local translation responses. |
| Continuous translation | Enable continuous translation on a MangaDex series. Finish the active chapter, look up an unlisted next chapter, download missing source pages, and translate in the background without moving the Reader. Simulate download failure and retry, reusing saved work. Check disabling the toggle, a translation failure, and cancellation during the download. | Linux fixture checks covered lookup, download, background translation, reading position and cancellation. The earlier missing-source stop check predates automatic MangaDex download. Live MangaDex and packaged Windows verification remain open for this path. |
| Reader translation overlay | Start a chapter, navigate to an unfinished page, then finish one page. Its blur should already be present on entry. The first saved translation should appear automatically. Check Wave, Working, and the particle exit on the desktop. | Ubuntu Reader tests cover page state and progress, including `test_translation_overlay_tracks_each_spread_and_visible_strip_page`. Windows desktop Wave and reveal were not verified in the reviewed results. |
| Saved translation on chapter open | Open and resume a partly translated chapter with two saved languages. Prefer the selected target language, preserve the saved page, show source images where the translation is missing, and allow a manual switch to Source. Repeat with a missing output file. | Linux Qt fixture run reported 89 passed and one skipped. The selection and resume case is `test_open_chapter_prefers_saved_target_translation_and_keeps_resume`. |
| Chapter transition | From the last page, open the next chapter in fullscreen with a deferred download. Show **Đang chuyển chương…** with moving dots while the current page stays visible. Open the next chapter at its first page on success. Keep the current position and allow retry on failure. Open a cached chapter immediately. | Prior Linux Qt offscreen suite reported 75 passed, including `test_boundary_landing_waits_for_chapter_download` and `test_chapter_download_failure_clears_loading_and_can_be_retried`. Check the animation on Windows desktop. |
| Library cards | Search, filter and open a card. Change target language and verify that **Translated X/Y chapters** counts only complete chapters in that language. Duplicate editions of a chapter count once in the total. | Ubuntu desktop layout check and automated count tests passed. The combined Chrome popup and desktop card flow still needs an end-to-end run. |
| Library detail and metadata | At wide and narrow widths, confirm that the detail panel stays static without Border Beam. **Read from beginning** opens the correct downloaded chapter and Back returns to its detail. The publication status aligns with genre tags and wraps without overlap. Check that the catalog filters sit above the full-width card list. | Ubuntu Wayland detail checks passed with 123 related tests. Separate Qt fixture checks reported five passed for the status and tags, and verified the restored catalog layout. |
| Reader dialog and sidebar | Try Cancel, Resume and Retranslate on a partial chapter. Compare button colors across themes. Open and close the floating sidebar and check that the image keeps its size. | Ubuntu Wayland and mock-based tests passed. Repeat the desktop check on Windows. |
| Reader collapsible groups | Collapse and reopen Display, Translation, and Translation Mode. In pinned and floating sidebar modes, inspect intermediate frames for duplicated or clipped controls. Keep Translate Chapter and Stop accessible when Translation Mode is collapsed. | Ubuntu Qt X11 reproduced the repaint defect and verified the fix in both sidebar modes. Windows desktop animation remains open. |
| Back and fullscreen navigation | Use the Back button, `Alt+Left`, and the Back key from Reader, Context, library detail and tool pages. Confirm that entering Context exits fullscreen and returning restores the chapter and page. Check that the compact arrow beside the series title and the title itself work, and that returning to the catalog keeps its filter. | Qt offscreen fixture runs reported 82 passed on rerun and 44 passed for Context navigation. One collapse test was flaky on the first run. Packaged Windows keyboard and fullscreen behavior remains open. |
| Extension download progress | Close and reopen the popup mid-download. Verify that it tracks saved pages, reaches 100% only after the chapter is accessible on desktop, and offers a retry after a recoverable failure. | Ubuntu automated and mocked popup cases passed. Live Chrome-to-desktop verification is pending. |
| Tab import metadata | Import chapter images with a detected series name and readable cover. Confirm the library uses the title without a synthetic suffix, saves the cover with the chapter, keeps the chapter list aligned, and preserves the reading position on reimport. | The 58-page fixture and Qt layout check passed. The affected live tab was not retested. |
| MANGA Plus import | Paste a MANGA Plus link into the desktop app and check the browser handoff and failure guidance. From a readable Chrome chapter in vertical mode, verify ordered story images, exclusion of interface panels, rejection of incomplete captures, and restoration of the original scroll position. | A live Chrome run imported 53 valid story images in order into an isolated library. Authenticated capture was exercised with a mock. |
| Chrome popup theme | Choose Follow MangaT and change the desktop theme with the popup open. Verify live updates to light/dark mode and accent color, the dark background, and explicit popup overrides. | The live Chrome check confirmed synchronization while the popup was open. |
| API error and resume | Simulate a provider HTTP 503 timeout. Verify that the Reader explains the retry and resumes using saved translations after a stop and restart. | In prior Ubuntu runs, the error was misclassified as a network/DNS issue or the Reader kept showing Working without an API wait indication. Reopening the job skipped saved pages. Recheck diagnostics with a mocked response. |
| Translation latency diagnosis | Compare progress at the same page count on matched fixtures. Record API wait and retries, remaining VRAM, and cleanup backend and duration. Inject HTTP 503 separately from cleanup OOM to isolate their effects. | An Ubuntu log comparison observed both longer API waits and an OOM that moved cleanup to CPU. A controlled replay remains open. |
| Free translation hint | Expand and collapse Translation settings. The Vietnamese hint appears beneath the toggle and fits the sidebar. | A one-off Ubuntu offscreen widget check passed. Desktop layout was not checked. |
| Free translation workflow | From the main translation screen, select Free Translation for Vietnamese with a supported provider and run synthetic pages through OCR, context-aware translation, and export. Check that Standard Translation remains selectable. | Prior run reported 41 related tests passed. A broader Linux run had a Windows-path test failure. Live-provider verification remains open. |
| Reader edge controls | Hide the Reader header, then hover and click both side controls. Check their default background, hover state, and navigation. | The visual and click checks are pending. Existing Reader tests cover related navigation. |
| Main sidebar and startup destination | Check icon legibility and ordering when expanded and collapsed. Verify that all ten icons open their own tabs and the library is first. On launch, verify that the library catalog opens and Back from the translation screen returns there. | Linux Qt offscreen reported 57 passed and one skipped for the icon change. The later startup change had 67 passed and one skipped. Interactive Linux and packaged Windows checks for the new startup destination remain open. |
| Vietnamese UI and shortcuts | Switch to Vietnamese, open a file dialog, assign a Reader shortcut, restart and check its label and behavior. | Ubuntu offscreen language and shortcut tests passed. Desktop verification remains open. |
| API key list layout | Pin a key and test its connection from its row. At 800 px window width, check that **Preferred** sits before the connection status and all row actions fit. | Ubuntu offscreen checked alignment and the correct connection callback. Recheck the narrow layout with the connection-test button present. |
| API page theme and tab motion | Check background colors for the API page and all five key-list tabs in light and dark themes. Switch tabs in both directions, rapidly, and while resizing. The title and configuration selector stay fixed. With Qt animations disabled, the change is immediate. | Qt offscreen color checks passed. The Ubuntu animation run reported 10 passed and did not reach an interactive desktop. Check both platforms visually. |
| Control focus and library buttons | Select API tabs with the mouse and arrow keys and check their active underline. Click a toggle and then reach it by keyboard. Keyboard focus remains visible. Check the lighter label weight on Continue Reading and Read from Beginning. | The tab and toggle interactions were checked with Qt. The library button typography was changed in the same set of handoffs. |
| Embedding provider configuration | Switch providers, verify default URLs and isolated credential settings, and check insert and retrieval with compatible 512-dimensional fixture vectors. Exercise SiliconFlow, Ollama, LM Studio, vLLM and Hugging Face TEI using mock responses. | The provider configuration handoff reported 35 tests passed. Live calls to the newly added providers remain unverified. The consolidated repo also checked retrieval with mock vectors. |
| Prompt selection preview | Switch prompt files rapidly, apply the final selection, and retry after deleting it. Check that preview work is coalesced, Apply resolves the selected file, and the active prompt survives a missing file. Compare recorded request payloads for both HQ providers. | The handoff reported one preview across 60 rapid selections and unchanged payloads across 12 comparison requests. A follow-up ran 104 tests and 9 subtests outside the sandbox with fixtures. |
| Replacement rules and toggle appearance | Load old settings with bundled notes and a distinct user note. Switch the toggle on and off. Bundled notes show in English, the user note is preserved, and the toggle is blue when on and gray when off. | Qt offscreen reported seven related tests passed. Interactive desktop verification remains open. |
| Linked translation context | Translate with both default and free modes using a fixture with directional address rules and terminology. Filter out future chapters and allow completed-chapter memory to reach the next chapter. | Ubuntu mock and SQLite tests passed, including `test_reader_passes_linked_context_in_both_translation_modes`. This establishes input selection, not translation quality. |
| Context workspace | Switch groups in the folder tree, select an entry, and open its detail and citation beside the content table. Check group icons and table space with the detail pane open at 1180 × 600. | Qt fixture run showed 14 visible rows with detail open. It reported 52 passed and one X11-dependent test skipped. |
| Vietnamese address ambiguity | Use synthetic scenes with a direct addressee, a third-person mention, individual self-reference and a collective subject. For history evidence and review filtering, score speaker, listener and meaning separately. Replay the same pre-review draft when isolating the effect of a review filter. | Reviews found mistaken direct address and speaker attribution. An exploratory A/B still missed role errors, and a provider follow-up produced no result after authentication failed. Keep the candidate changes under evaluation. |
| Dialogue lettering | Re-render synthetic gray text on a light even background. Remove only the automatically added dark outline and keep source and manual outlines. Check saved-result re-render separately. | Ubuntu pixel and metadata tests passed. Re-rendering from an older saved result through the desktop UI is pending. |
| Dialogue number wrapping | Re-render a narrow Vietnamese balloon containing `10. 000`. The output normalizes it to `10.000` and keeps the number on one line, reducing the font size if needed. Check that inline styles survive repair. | Prior Linux run reported 84 relevant tests passed and confirmed the result on a previously affected page. The wider suite stopped at a Windows-path case on Linux. |
| Reader lettering style preview | Open Edit Text Style, regenerate a preview, and confirm it in place. Check that leaving before confirmation discards the draft. With the remember option enabled, check reuse on a matching source region. Exercise both the WebGL transition and Qt mosaic fallback. | A recorded Reader run on an isolated page copy confirmed regeneration and confirmation with the Qt mosaic fallback. A completed WebGL transition, Windows desktop, and reuse on later pages need separate evidence. |
| Reader lettering selection and undo | Draw a freehand placement region or mark stray text, regenerate, undo with Ctrl+Z, redo with Ctrl+Shift+Z, then edit after undo to clear the redo stack. Enable Confirm after a valid preview is ready. | Qt checks exercised editing in the active preview before confirmation. Packaged Windows keyboard interaction remains open. |
| Editing while a chapter translates | Edit and save a finished page while another page is processing. Preserve the open draft when that other page finishes. If the current page is being retranslated, enable Edit Text Style when its new translation has been saved. | Qt fixture checks covered both timelines. |
| Wayland lettering window stability | On Ubuntu Wayland, enter Edit Text Style and verify that the Reader remains visible through the EGL wave, region selection, and Qt mosaic reveal. Exercise Cancel, Regenerate and Confirm. | The disappearing-window defect was reproduced on Wayland. A sample-page run checked window stability and all three actions after the fix. Two automated checks passed. |
| Formatting Rules page | Open text rules, the 12 bundled dialogue presets and the remembered styles list. Inspect previews on light, dark and patterned backgrounds, switch tabs and resize the window. Apply or remember the style in Reader. | Wayland checks covered widths of 1280, 665 and 495 px and the tab transition. The handoff reported 57 related tests passed and used fixture data for remembered styles. |
| Library location and app restart | Move a test library, disconnect and reconnect its storage, and check that the original remains usable after a failed move. Trigger a translator reload and verify app restart preserves settings. | Ubuntu SQLite and Qt tests passed with an isolated library. Repeat on the Windows filesystem and desktop. |
| Startup and update notification | Start in dark mode. Mock an absent release, a prerelease, a stable release at the same version, and a newer stable release in the MangaT runtime fork. Only the newer stable release should prompt and open its release page. | Dark-mode startup completed on the Ubuntu desktop. The update handoff reported 17 related tests passed, including the version comparison, and checked the no-release case against GitHub at the time. |
| About links and file drop | Verify that About opens runtime source and project documentation. For QR rendering checks, use synthetic codes. Drag files over empty and populated translation queues and verify theme-colored feedback, then confirm that Add Files still opens the file picker. | Ubuntu Wayland About and QR rendering checks passed. Qt offscreen drag-and-drop checks passed with both queue states. Packaged Windows checks remain open. |
| Test library isolation | Point app configuration at a sentinel SQLite library, run the affected suites, and verify that the database bytes and directory listing stay unchanged. | Ubuntu passed 42 related tests with no sentinel writes. The wider run passed 137 of 138 and reported a separate mocked Gemini failure. |

## Current documentation checks

`python3 scripts/check_docs.py` checks local Markdown links, basic formatting, and required project documents. `git diff --check` checks whitespace. These do not validate runtime translation, source APIs, fonts, or rendering.
