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

Reader can continue while background discovery runs. If original-language evidence is found, the source policy and confidence are updated only for the verified aligned scope, with provenance retained.

## Reader controls vs system setup

Reader needs simple language, translation, display, and progress controls. Provider setup is a real onboarding need if the eventual distribution uses user-supplied API keys; that product choice remains open.

Do not expose embedding dimensions, retrieval internals, prompt token packing, or vector-index settings in the ordinary reading flow. Appropriate debugging details belong in advanced settings and sanitized logs.
