# Automatic text rendering and balloon layout

Status: captured core requirement plus proposed technical design. Ordinary dialogue lettering belongs in initial product scope; publication-grade artistic redraw is later work.

## Responsibility split

| Component | Responsibility |
| --- | --- |
| OCR | Read source text and estimate its locations |
| Layout/vision analysis | Estimate panels, balloons, empty regions, masks, style and relationships |
| LLM/VLM | Translate and help interpret tone, emphasis, annotation roles and uncertain context |
| Application layout engine | Measure glyphs, select compatible style/font, wrap lines, position text and prevent collisions |
| Cleanup/compositor | Remove or cover selected source text, reconstruct limited background, render translated layers |

OCR does not erase text. An LLM does not alone calculate and guarantee final geometry. Existing OCR/translation packages may bundle these stages, but responsibilities remain separate.

In the local prototype, if LaMa runs out of CUDA memory during source-text cleanup, MangaT retries the same image and mask on CPU and keeps LaMa on CPU for the remainder of that translation task. Detection, OCR and typesetting keep their existing device selection.

## Source-first styling

The supplied page is the visual reference. Preserve polygon/mask geometry, balloon boundaries/tails, rotation, writing direction, colors/outline, relative size/weight, and links between text runs where observable.

Vietnamese dialogue defaults to uppercase, with accents preserved. Carry bold, italic, and other evidenced emphasis to the aligned target span. If no span alignment is available, whole-balloon emphasis can apply to the translated balloon. When fitting styled text, scale span sizes together to preserve their relative sizes.

An image of an already translated edition exposes that edition's style, not hidden original lettering. Screenshot/browser UI is excluded from content extraction; acquire original page assets where available.

Font identity is an estimate. Select from licensed, language-compatible fonts to preserve style category and legibility; do not promise exact font recovery. Test Vietnamese diacritics and other scripts at real glyph bounds.

## Region and run model

- Page → panels → balloons/text regions → ordered segments → styled target runs.
- Store bubble polygons/masks separately from glyph masks and bounding rectangles.
- Connected or overlapping balloons can contain multiple semantic segments and visual stacking orders.
- Reading order and front/back layering are separate relationships.
- A move name, small reading/annotation, and surrounding SFX can be separate linked objects.
- Semantic emphasis follows translated meaning even when word order changes.

## Representative cases from discussion

| Case | Required behavior |
| --- | --- |
| Connected/overlapping speech balloons | Preserve order and distinct placement; avoid flattening into one rectangle |
| Very large balloon with little text | Preserve intentional whitespace and page-level hierarchy |
| Shout or emphatic sentence | Retain relative size/weight/category when evidenced, not arbitrary decoration |
| Large technique name plus smaller explanatory line | Separate style runs and hierarchy |
| White balloons over a black panel | Preserve artwork, contrast, and boundaries |
| Colored text, outlines, rotated captions | Estimate source style and render a compatible target-language equivalent |
| SFX integrated into drawing | Prefer source-preserving annotation when cleanup is unreliable |

User screenshots are not included in the repository. Create synthetic or redistributable fixtures for these geometries.

## Proposed processing

```text
Preserve source → detect layout/text → extract text/style
→ translate with semantic emphasis → compute cleanup masks
→ build candidate layouts → render → validate
→ accept or use explicit localized fallback
```

Translation and cleanup preparation can overlap when independent. Do not destroy source assets to produce a working image.

## Cleanup

The Qt Prototype defaults **Inpainting Size** to 1280 pixels for translation jobs. This field remains editable. For LaMa Large, 1536 or 2048 raises the processing limit. A value at least as large as the image's longest edge keeps the image at its original scale before model padding.

For flat white/solid backgrounds, cover/remove text only inside a constrained mask. For textured or illustrated backgrounds, use an inpainting candidate with limited spatial scope. Preserve balloon border/tail, nearby artwork, and foreground objects.

The Qt prototype runs whole-page inpainting by default. The optional `per_block_inpainting` setting groups nearby mask components within the same text region and processes each group in a square crop. It composites only the group's masked pixels. On AMD ROCm the optional mode uses fixed crop sizes by default to limit compilation overhead.

Inpainting estimates missing pixels; it does not recover the unknown original drawing. Call its result a cleaned/processed background, not a raw original.

Complex artistic text can stay visible while a nearby translated annotation is added. Failed or skipped cleanup is never reported as successful image restoration.

## Layout solver

1. Determine a safe interior region with padding; exclude tails, occlusions, and protected artwork.
2. Choose compatible font/style candidates using a page/project baseline and source hierarchy.
3. Measure actual shaped glyphs and ink bounds, not character count alone.
4. Generate line breaks preserving target-language words, names, punctuation, and semantic groups where feasible.
5. Adjust line spacing, size, and candidate font within readable bounds.
6. Test clipping, missing glyphs/diacritics, region/collision constraints, and relative hierarchy.
7. Accept a valid candidate or invoke the fallback ladder.

Do not maximize font size independently for every balloon. Oversized dialogue and tiny neighboring text can destroy the visual rhythm. Do not shrink indefinitely or stretch glyphs severely to force fit.

Proposed renderer: application-owned layout plan rendered with Chromium/SVG/Canvas. Preview and future export should consume the same font files, positions, and scale. Exact rendering backend remains a prototype decision.

## Bounded fallback ladder

1. Try another line arrangement.
2. Adjust spacing and size within readability limits.
3. Try an appropriate alternative font.
4. Optionally generate a concise equivalent, checking that meaning/coverage was preserved.
5. Keep the full translation in an associated card/annotation outside the constrained region while preserving source artwork.

Use bounded attempts. The fallback appears automatically and remains associated with the source region; the reader does not need to solve typography. Failed OCR still needs an honest unreadable indication rather than invented text.

The Qt Reader limits the initial caption font estimate by both dimensions of the source region. It measures each trial text layer before allocating its bitmap and skips trials far larger than the available region. Smaller trials still have to fit within the safe artwork mask. If none fits, the saved page and its readable fallback remain available.

### Vietnamese Reader prototype

Vietnamese Reader jobs request Patrick Hand by default. The local font is registered from the application fonts directory. Other job types use the general render font setting. Automatic Vietnamese layout uses uppercase by default and preserves bold, italic, and relative size from aligned translation markup or a styled translation document. If a source balloon is fully marked bold or italic, the style can carry to the whole translated balloon. Latin OCR does not infer styled spans from source pixels in this prototype.

For automatic Vietnamese lettering, the Reader compares the source and cleaned images around each text line. Gray source ink with a confirmed bright outline over artwork uses dark gray lettering and a white outline at least 15% of the font size. The Reader omits the generated outline when the source pixels support plain gray ink and the cleaned area is uniformly light. These checks use pixels for each region and work independently of the translated wording. Explicit color settings and rich-text styles retain priority. The render stores the selected colors and outline width with the region.

An approved Reader style correction can store the chosen preset against a source appearance detected with the same image checks, scoped to the work and target language. The correction tool can also recognize black lettering with a white outline on artwork, plain white lettering on dark backgrounds, and colored lettering. For horizontal black text on light paper, it measures separate glyphs and can offer bold, bold italic, or regular italic without an outline. The regular italic preset requires consistent glyph tilt and low ink coverage within the text bounds. It verifies the detected ink against the source and cleaned pixels. The color preset retains the supplied edition's sampled lettering color and uses a contrasting outline. Later Vietnamese Reader jobs load saved choices before lettering. The source crop, cleaned background and saved text geometry support local redraw. In overlapping text boxes, the redraw checks the rendered ink of each neighbor and can reduce the new lettering size by up to 15% if needed to fit. Confirmation writes a derived page and its lettering metadata before switching the active library revision.

The Reader correction preview can also refit horizontal dialogue inside a detected flat, bright balloon. It anchors the new layout to the source OCR lines, checks for a narrow neck between connected lobes and protects neighboring rendered ink. It can remove residual glyphs and detached trailing marks when the source and clean background support the repair. Closely aligned fragments can join when their saved text and geometry indicate a continuation. For manual placement, drag a closed outline anywhere on the page. The preview enlarges the lettering to fit the drawn mask with a two-pixel inner margin, wrapping whole words and protecting neighboring lettering. The chosen area sets the size independently of the previous font size and the page average, including on open balloons and artwork. On horizontal dialogue, style changes, placement and erase previews also inspect the saved background for rows of residual source glyphs near the original text or inside the drawn area. The preview checks the ink against the source image and samples local paper before relettering. This can remove a missed row under an existing translation without needing its transcription. For manual cleanup, outline each unwanted area. A tight outline with a uniform rim can also isolate a single missed glyph under a translation. For lettering on the flattened translation, the preview copies the saved clean pixels back inside the outline, including any underlying line art. For residual source ink on a locally uniform background, it samples the color beside isolated strokes. Strokes crossing the selection, protected lettering and areas without sufficient flat background evidence are left in place. Confirm is available once the renderer returns a draft. Existing translations and source images remain available as prior revisions. On confirmation, a drawn placement is retained for the next edit and a corrected clean background is stored beside the derived page when needed. The saved correction rule still describes lettering appearance for that work, while geometry and cleanup corrections belong to the edited page.

The isolated runtime branch keeps pre-layout Vietnamese text in automatic-page records and reuses it when reflowing a saved page. For older records, it joins fragments across automatic line-break markers when Vietnamese syllable structure or the supplied source line resolves the boundary. Ambiguous boundaries can require a source-text correction.

For Latin lettering, the local 48px OCR looks for missing horizontal lines on light balloon interiors and retries weak detector boxes with extra padding. It accepts a padded retry when at least two crops agree and one meets the confidence floor. When the local weights are present, the Reader also uses this line check after another OCR engine and on pages where the detector returned no text boxes. The Reader groups closely aligned source lines inside a balloon before translation. An isolated Latin letter can join aligned horizontal source lines in the same balloon even when its narrow bounding box suggests vertical text. Gaps and offsets keep connected but distinct speech areas separate. Small recognized lines in a balloon survive the page-area filter.

The first Vietnamese Reader render limits cleanup to detected balloons. After all chapter pages are saved, the Reader checks their lettering records before starting the next chapter. Continuing a chapter whose translated pages are already saved also runs this check. It retries the layout of translated balloons with saved fallbacks, makes bounded translation retries for likely unchanged English dialogue using the configured translator, and tries localized cleanup and lettering for horizontal Latin captions over artwork. The artwork pass uses the saved text mask and an installed LaMa model and checks for overlap with neighboring text. It writes a derived revision only after obtaining a readable fit. The Reader shows how many pages it has reviewed and refreshes the open chapter as fixes are saved. It leaves uncertain regions available under **Chữ trang này** and reports areas it could not repair. The review respects cancellation and keeps revisions already saved.

The Reader removes isolated source glyphs on confirmed flat backgrounds with a local color sample. For light lettering on a flat dark interior, it checks the area around the recognized lines for a locally uniform dark background, removes the isolated light glyphs, and checks for remaining light ink before laying out the saved translation. This also lets the chapter review and lettering editor retry previously saved fallbacks. It subtracts only painted pixels from the refined cleanup mask, so rejected glyphs remain eligible for the configured inpainter. The lettering pass wraps Vietnamese at word boundaries and checks the rendered pixels inside a padded balloon and against already placed text. Automatic horizontal lettering keeps numerals such as `10.000`, `3,14`, and `10 000` on one line. It removes stray spaces or a line break beside a period in a thousands group, as in `10. 000`, and retains the pre-layout translation. The Reader tries different positions, line widths, and spacing. If the preferred sizes fail, horizontal dialogue can retry down to 75% of the page's preferred minimum, rounded up. A fixed font size or an explicit minimum takes precedence. If cleanup leaves source ink or no readable size fits, the Reader restores the affected area and stores the available translation under **Chữ trang này**.

When refitting a saved plain-text translation that did not fit, the correction preview wraps the saved sentence again from its pre-layout text.

### Optional artwork repair prototype

In **Vẽ lại vùng tranh**, click a connected color region or drag a rectangle and select **Sửa tự động**. The Reader compares the selection with the source and can restore source pixels when it finds evidence of missing ink or a dark replacement in the current revision. Otherwise it uses the configured image renderer and reuses the active image provider if available. OpenAI has priority when both providers are configured and no image renderer is active. Progress and errors appear in the dialog. The result is previewed before applying. The collapsed advanced controls expose brush edits, source copying, references, local LaMa and explicit provider selection. The preview keeps edits local to the selection and the optional AI transition band. It can copy source pixels, align a reference by matching local features, run local LaMa, or request an edit from the configured OpenAI or Gemini image renderer. The image request includes the target crop and mask, optionally a reference and up to two previous pages and one following page from the open chapter. A translated page saves as a derived revision. Source-view repairs export a separate image.

The companion popup can pick up a pending crop through native messaging and submit it to Google Lens in the user's browser. The user chooses a result through the image context menu or imports a downloaded candidate. The desktop previews the match before applying it. **Ghép ảnh và vá mép bằng LaMa** aligns the imported reference, copies the selected detail, then blends a narrow strip inside the selection using the local inpainter. Direct matching remains available for comparison.

The OpenAI repair path sends one target PNG and a separate alpha mask to the image edits endpoint. The editable area is transparent in the mask. The target clears the occlusion within that area before upload. Selected context images travel as additional references. If a masked OpenAI request with a reference receives a payload or server error, the Reader can align that reference and retry once with a single PNG containing the aligned detail. The same mask tells GPT which area to retouch. A rate-limited endpoint reports the limit and can point to local reference repair. Gemini uses the contact-sheet input supported by its renderer. With **Nối nét ở mép vùng chọn** enabled, the model receives a narrow editable band around the selected area. The input retains visible strokes in the outer band as drawing context. The preview fades the model result into the page along that band and protects existing translation pixels outside the selection. Disable the option to constrain edits to the original selection.

## Non-destructive output

Store original asset + cleanup patch/mask + translated text layer + render metadata. Enable source toggle and rerender after text corrections without rerunning extraction unnecessarily.

Normal display can composite layers dynamically. Flattened images are export artifacts, not the only source of project truth. Render changes must not silently rewrite approved translation text to fit geometry.

The Qt Reader's HQ worker renders pages individually and can encode up to ten PNG outputs in parallel. It publishes the images, sidecars, and completion events in page order within each scheduled group. If background encoding fails, the normal save path retries that page.

The worker writes each translated image to a temporary file in the output directory before publishing it. A write failure preserves any previous image and reports the affected page and filesystem error. In the Reader, continuing a chapter retries pages that have no saved translation.

## Reader vs editor

Reader gets automatic output, source/comparison controls, and optional quick corrections. Editor exposes masks, region grouping/order, font, size, color, outline, rotation, line spacing, and placement.

Manual redraw, elaborate SFX recreation, curved/custom lettering, production PSD export, and collaborative typesetting are later scope. Their absence does not remove automatic ordinary-dialogue lettering from MVP.

Test requirements are in [evaluation](../quality/EVALUATION.md); representation is in [data model](DATA_MODEL.md).
