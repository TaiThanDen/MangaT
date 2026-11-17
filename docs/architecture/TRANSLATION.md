# Translation and context pipeline

Status: proposed implementation of captured behavior. The app and model providers are not implemented.

## End-to-end reader behavior

```text
Acquire source → extract ordered content → identify context needs
→ retrieve evidence and rules → translate → validate
→ typeset/render or readable fallback → persist and publish
```

Required setup can precede translation. Once running, cultural uncertainty, speaker ambiguity, or typography choices do not create mandatory expert questions. Bounded internal retries/escalation and fallbacks preserve reading continuity.

## Source-language tracks

| Input | Processing rule |
| --- | --- |
| Japanese original | Translate directly from Japanese; use original spelling/readings and scene evidence |
| Chinese/Korean original | Translate directly; use relevant language/cultural sources, not automatic Japanese assumptions |
| Chinese/Korean translation of Japanese work | Translate supplied edition; preserve relay provenance and limits |
| Multiple confirmed editions | Align verified scope; use explicit source precedence and expose disagreements |
| Unknown provenance | Use supplied language with original language marked unknown |

Do not add an English/Japanese pivot by default. Back-translation is not an original. Lost puns, ruby, honorifics, or localization choices cannot be guaranteed recoverable. Visual resemblance or chapter numbering alone does not validate edition alignment.

## Manga extraction

1. Preserve the source asset and identify page/panel/balloon/text regions.
2. OCR according to script/language, keeping source text and engine revisions.
3. Group lines into semantic units and determine reading order separately from visual stacking.
4. Link dialogue, captions, names, annotations, and SFX without flattening distinct roles.
5. Use page/crop VLM context when useful for scene, speaker, emphasis, and uncertain OCR.
6. Keep unresolved source/identity flags. VLM plausibility alone cannot silently override a source reading.

A source OCR confidence score is one signal. Coverage gaps, inconsistent readings, and disagreement between extraction methods also trigger selective reprocessing.

## Novel extraction

Preserve chapter/paragraph IDs, narration/dialogue boundaries where evidenced, punctuation, ruby/notes, and scene transitions. Use contextual blocks rather than isolated sentences by default. Long blocks are split at meaningful boundaries within provider limits.

Source adapters discover content; a generic HTML extractor is a fallback, not a promise to identify every chapter or reading order. Image-based Novel pages can use an OCR path without balloon-specific layout assumptions.

## Term handling

1. Check project-approved terms by IDs, exact variants, aliases, and context.
2. Identify new candidates: names, titles, techniques, artifacts, technical/cultural senses, unusual readings.
3. Inspect local occurrences and retrieve dictionary/specialist evidence as needed.
4. Distinguish real-world concepts from the author's fictional use.
5. Choose a provisional target form or reuse an approved sense-specific form.
6. Store definition, evidence, scope, rationale, and editorial status.

A language model's pretrained knowledge is useful but not proof of a specific canon or published translation. External knowledge explains a concept; the project policy decides how to express it in the target language.

Reader explanations are optional on demand. Glossary decisions do not block reading. Conflicting evidence remains inspectable for later correction.

## Context construction

| Layer | How obtained | Purpose |
| --- | --- | --- |
| Current source/scene | Direct text and selected images | Meaning, tone, speaker clues |
| Mandatory conventions | Structured IDs/term matches | Names, glossary, address rules |
| Recent context | Previous completed/source blocks in valid range | Local continuity |
| Distant evidence | Hybrid retrieval with scope/chronology filters | Callbacks, events, earlier dialogue |
| Translation examples | Eligible aligned/reviewed pairs | Style and expression guidance |

Filter by work/project, edition/source policy, language, evidence status, and chapter knowledge boundary. Different-story examples may influence expression but cannot become facts about the current story.

Retrieval can use SQL, aliases/keywords, vector search, files, or fetched references. A fresh document can enter context without first being embedded. Preserve provenance and budget all included text/images explicitly.

Do not make top-k vector search responsible for remembering every mandatory rule. Keep summaries as navigation aids; retrieve original evidence when precision matters.

## Style and emphasis

Apply work style, character voice, and current-scene tone together. Genre labels are hints, not instructions to add slang, humor, classical diction, or emotional intensity absent from the source.

Translate semantic emphasis into target-language spans. Word order may change; styling is not a character-offset copy from source OCR. Layout and font sizing belong to the renderer, not arbitrary LLM coordinates.

## Provider output and checks

Request structured results keyed by stable segment IDs. Validate schema, segment coverage/order, duplicates, target language, approved terminology, names/numbers, and obvious omissions/additions. Semantic checks can be model-assisted but cannot certify correctness universally.

Extra review/refinement calls are selective, bounded, and measured. Smoother wording is not proof of more faithful meaning. Reader never receives a fabricated translation presented as a successful source reading.

## Memory publication and revisions

Persist source, context snapshot, provider/model/config, output revision, and limitations. Extracted claims and term decisions retain proposed status unless explicitly reviewed. Draft continuity context remains labelled as provisional.

Use ordered checkpoints for stateful translation; parallelize independent extraction carefully. Corrections invalidate affected context summaries, render plans, and index records without forcing unrelated OCR to rerun.

RAG and fine-tuning solve different problems. Custom training remains deferred; evaluate provider capability and context quality before considering it. See [evaluation](../quality/EVALUATION.md).
