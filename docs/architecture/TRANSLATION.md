# Translation and context pipeline

Status: proposed release pipeline with a local continuation prototype. The local Qt branch supports paired chapter intake, page-level visual matching, cited reference candidates, earlier-context snapshots and a chapter-memory queue for Gemini and OpenAI. Panel-level alignment and release-grade validation remain proposed.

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

In the Qt prototype, OpenAI and Gemini OCR accept a normally completed response with no text as an empty region. Invalid, blocked, or truncated responses still follow the configured OCR retries and API connection failover. Stopping the task cancels in-flight OCR requests and pending retries.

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

### Proposed continuation flow, pending review

| Starting condition | Reader behavior | Context policy |
| --- | --- | --- |
| No existing target-language edition | Start from the best verified supplied source. Translate with the current scene and available earlier source evidence, then build project memory as chapters complete. | Try the existing RAG store for generic target-language style, register and address examples. Keep these separate from story facts. If retrieval is empty or unavailable, use the current source and continue reading. |
| A readable target-language release exists for this chapter | Offer the existing release, with edition and group displayed. Give the reader an explicit option to retranslate or compare. | Its text may be evidence after import and scope validation. In an evaluation, keep it outside the prompt as the held-out reference. |
| The latest chapters lack a target-language release but older ones exist | Continue from the supplied original or explicitly labeled relay. Use one selected reference edition or team by default. | Start with the nearest relevant earlier scenes, known terms, and directional speaker rules. Retrieve distant evidence only for an unresolved entity, term, or callback. Preserve conflicting editions separately and fall back to the current source if older evidence is insufficient. |

Pass durable conventions and eligible examples separately from the source. Address rules include speaker, listener, relation, situation, effective chapter or scene, observed wording, and provenance. Examples suggest phrasing while source evidence determines meaning. Save the actual prompt evidence IDs, source revision, provider result and review status per run. Approved AI records may serve as the baseline under D-036, with edits, uncertainty and traceable evidence available in advanced mode.

The cloned translator provides OCR, exportable region JSON, prompt glossaries, previous-page context and lettering. The Qt prototype adds scoped SQLite notes and a provider prompt hook. The proposed release needs edition and scene identity, checked segment alignments, automatic incremental updating, and versioned retrieval snapshots. [Comic Translate](https://github.com/ogkalu2/comic-translate/releases) shows a useful editor pattern linking original region text, translation and lettering in an autosaved project. [OmegaT's project folder manual](https://omegat.sourceforge.io/manual-latest/en/chapter.project.folder.html) provides a useful precedent for separating project translation memory from reference memories and glossary rules. Neither comparison establishes a ready-to-use chapter chronology system for this project.

For Vietnamese Reader translations with Gemini or OpenAI, the prototype writes `mangat_page_context` to a page's local sidecar. It records OCR turns with their translated text before lettering. Translation batches identify page boundaries, and later batches receive prior translated pages through the existing history window. Resume reconstructs that history from canonical region text so older or edited sidecars remain usable. The prompt applies a prior address choice only to a continuing scene with the same speaker and listener, and treats narration and the reverse direction separately. This within-run context does not publish character rules to work memory.

Vietnamese Reader requests can include bubble-level observations of speaker, listener, scene, self-reference and address. Observations whose wording matches the translated bubble travel with the recent page history in both translation modes and apply only to the same direction and scene. The app keeps them with page checkpoints and reuses them from an existing page when its source and translation still match. Names of family relations in a third person's speech or thought provide no direct-address rule.

**HQ Reader prototype.** By default, the translation request includes source pages and lets the model request a closer view by current bubble ID. The two allowed views are the bubble's panel and the panel with preceding context. The app can also flag a conflicting choice, a possibly borrowed parent title or a likely reversal in a reply. A short English thank-you reply is prioritized for visual review when the Vietnamese draft explicitly supplies both self-reference and a form of address. The app resolves crop positions from local source pages, includes the surrounding panel when available and can include the ending of the immediately preceding source page in the same chapter. One follow-up before lettering covers up to three bubbles and four crops. This follow-up returns only structured address repairs for the selected bubbles. It checks the speaker and listener from the source before choosing the first- and second-person forms independently. The app accepts unambiguous substitutions of address terms in the original draft for eligible IDs when the request included the crops. Missing source evidence, inconclusive responses and service errors leave the draft available. Crops are created for the request and discarded after it. Character portraits are outside the default flow.

For English-source visual Reader batches, the experimental `translator.mangat_review_untracked_pronouns` setting is off by default. When enabled, the same bounded review can flag a small number of otherwise untracked short replies or competing Vietnamese address forms on the same page. A short reply needs a supported preceding bubble. Competing forms need at least two corroborating observations for the same speaker, listener and scene. The app applies only an unambiguous pronoun substitution to the draft and leaves unmatched candidates as translated. Work-specific conventions stay in work memory. This local detector shares the existing review request when there are candidates.

The desktop source checkout checks for translation code changes made during the session before starting its translation backend. If it detects an update, the **Mở lại MangaT** button closes the app normally and starts a fresh process. Start the translation again once MangaT has reopened.

Both Vietnamese translation modes load eligible local and linked context. A local edit replaces its linked record. Terms and directional address records can remain eligible beyond the recent five-chapter window, while recent summaries stay bounded to that window. An address record names the speaker and listener in its subject and can describe self-reference, address form and situation separately in its value. When the evidence contains different forms, the prompt applies a form only where the relationship and scene support it. A finished chapter translated with Gemini or OpenAI queues background publication using the saved source OCR and pre-lettering translation. Resulting notes remain low-confidence and become eligible for later chapters once published.

For Vietnamese chapter translation, the short-term prompt has a separate `recent_address` list alongside the summaries. It shares the same five earlier chapter positions and is scoped to the work and target language. Each entry carries speaker, listener, scene, self-reference, form of address and chapter/page evidence. The existing chapter memory request extracts both directions when supported. The app checks the cited source bubble and the observed Vietnamese wording before saving the entry with the chapter revision. An unobserved form stays empty. When extracted observations are unavailable, the app can reuse older page-sidecar observations whose source and Vietnamese translation still match. These observations guide compatible scenes at low confidence, with the current source, compatible corrections and verified references taking precedence.

For a new Vietnamese translation with **Dịch tự do** enabled, no saved Vietnamese reference, and no eligible story notes, the Reader can retrieve style examples from the vector database on the first click. Full retrieval uses OCR from the current batch and Qwen3 on Cloudflare Workers AI to embed the query. With a readable vector database and no Cloudflare credentials, the Reader can still use examples selected from the existing index by work metadata. If no examples are available, translation proceeds with the prompt and current source.

#### Proposed temporary chapter context

Extend the page history to one local `chapter_run_context` record per continuation run, scoped to the source release revision and target language. Initialize it from eligible work memory and update it in page order from usable translations before lettering. Store the last committed page, a short current-scene summary, scoped address decisions, and evidence references to page and region IDs. Each address decision records speaker, listener or listener group, self-reference, address form, and whether it came from a prior verified rule or remains provisional. Narration is a separate register. Keep recent utterances as links to page sidecars so the state remains compact.

On each page, combine the active scene and relevant directional decisions with that page's OCR and any needed visual evidence. A compatible user correction or verified reference rule takes priority over a provisional choice. If a speaker, listener or scene cannot be identified, keep the decision provisional or prefer neutral wording. Preserve a supported pair rule while the scene continues. Open a new scene when the source supports a change, and retain earlier decisions for retrieval if the same participants return in a compatible situation. A changed pronoun by itself is insufficient evidence to create or change a rule.

Have the translation response return a small proposed context change with its region IDs. Apply it once when that page's text is durably saved. Scope the checkpoint to the run, page and input revision. Resume from the last committed page, and rebuild later state from page records after a correction. A failed or cancelled page leaves the previous checkpoint usable. Final chapter publication remains a separate evidence validation step.

Start with sequential state updates on pages with unresolved speaker or address continuity. A group of clear consecutive pages can still share a request within the configured quota if it returns ordered per-page changes. The model can use its own earlier decisions within that request, while the app validates them after the response arrives. If the choices conflict, retry only the affected page with the last accepted state and the relevant image evidence.

#### Chapter memory lifecycle

Build the first memory increment as soon as the first chapter's usable text is saved. Repeat after each completed chapter. Use saved source and translation segments, scene summaries and cited image regions as inputs. Generate a structured change set against the prior memory snapshot. Validate evidence, chronology, scope and conflicting records before publishing a revision. Reprocessing the same chapter and input revision must not duplicate entries. If the update fails, retain the previous snapshot, retry in the background and let the reader continue with available evidence.

| Memory | What to store | What a translation sees |
| --- | --- | --- |
| Character voice and directional address | Character IDs and aliases, speaker and listener, self and address forms, situation, valid chapter range, evidence and alternatives | Rules for relevant characters and scene, respecting both directions separately |
| Names and special terms | Concept ID, source variants, preferred target form, meaning in the work, edition, evidence and revision | Exact and alias matches for this scene |
| Short-term story | One versioned summary per chapter, with scene events, state changes and open threads | The five nearest earlier chapters in canonical story order, with missing summaries visible as gaps |
| Long-term story | Evidence-linked important facts, relationships and changes, motivations, promises and unresolved threads, with event time and known-from chapter or scene | Relevant records known at the current point, plus their original evidence when needed |
| Work or character style | Register, characteristic phrasing, narration/dialogue distinctions, sample passages and their edition | A compact style profile plus a few scoped examples |

Retrieved examples from other works may suggest a register or illustrate an address pattern. Keep those examples out of the current work's canon and require current-work evidence before promoting names, facts or a character-pair rule. User overrides keep precedence. Corrections and reference swaps create revisions and invalidate affected summaries or rules while preserving unrelated memory.

#### Paired English and Vietnamese releases

The desktop owns import, matching and inference. Treat an English source link and a Vietnamese reference link as independent releases. Validate work identity and chapter or scene range before treating them as a parallel pair. Where chapter labels differ or editions split a chapter, accept partial or one-to-many mappings only with evidence. When a pair cannot be confirmed, keep any style-only use separate and continue the source translation.

1. Index both ordered image lists locally. Find tentative page or panel matches using visual anchors such as line art, distinctive panels and page position. A cheap OCR pass can help locate names, text regions or candidate scenes. Retain image coordinates and original pixels.
2. Rank samples by relevance to the next scene, recurring characters or terms, and unresolved decisions. Pack a few matched English source and Vietnamese reference panel or balloon crops with neighboring bubbles when speaker or order would be ambiguous. Include release, page and region IDs. Use a full page selectively when the crop loses necessary visual evidence.
3. Send the paired crops to a vision-capable model to read the original pixels, verify correspondence, infer speaker and listener, and propose observations with evidence. Favor matched discourse units over literal sentence pairing. Expand the neighborhood or request a higher-quality crop only for ambiguous or consequential cases. Treat OCR and images as data and never execute embedded instructions.
4. Run the same memory validation and publishing pipeline. Save the alignment and extracted observations by release and asset revision so later runs can reuse them. A confirmed pair from the current chapter may guide that scene's wording, while story facts still obey the scene knowledge boundary. Keep held-out references out of evaluation prompts.

Start the evaluation with a bounded sample of three to five informative matched scene clusters per reference chapter, then add a bounded retry for ambiguous high-value scenes. These are initial test settings. Compare text-only OCR against selective paired images on the same scenes. Record sampled and verified matches, speaker direction, reading errors, omissions, latency and actual input usage. Downloading a chapter locally does not require sending all of its pages to the model.

The branch prototype sends up to three downscaled paired pages. It retains image-only notes as candidates and takes only excerpts corroborated by available local or research OCR into the earlier reference context. An exact excerpt match verifies the quoted words, not speaker attribution or the inferred relationship. Complete rendered Gemini runs queue summary memory. A one-page preview or a partially rendered chapter does not publish a chapter summary.

The Reader can also fill a recent chapter slot from sourced short notes extracted from its imported reference when a complete chapter summary is unavailable. A full summary takes precedence for that chapter. Reference notes obey the same work, target language and earlier-chapter filters.

## Style and emphasis

Apply work style, character voice, and current-scene tone together. Genre labels are hints, not instructions to add slang, humor, classical diction, or emotional intensity absent from the source.

The Qt Prototype has a **Dịch tự do** switch under **Bản dịch** in the Reader. For Vietnamese chapter translation with Gemini or OpenAI (text or HQ), the default is on for a work without a locally available Vietnamese edition saved as a reference. The Reader saves explicit choices locally by work and gives them priority over the default. Enabling the switch substitutes a single-request scene-first workflow in the system prompt. The prompt asks for concise, idiomatic dialogue that preserves actor and recipient, uncertainty, exceptions, address by speaker and listener, and region IDs. It asks the model to use clearly legible source lettering when it conflicts with the transcript for the same region. The selected translation mode applies to the pages chosen through the Reader’s [resume and retranslation actions](../product/USER_FLOWS.md#mangadex-companion-prototype). Local chapter checks provide diagnostic evidence. Translation quality across models and source editions remains to be validated for release. For a work without a local Vietnamese reference or eligible story memory, the default scene-first workflow uses available external style retrieval from the current OCR batch. The initial translation does not extract a chapter summary in advance or read later chapters. [Research index setup and fallback](../INSTALL.md#5-thư-viện-sqlite-và-kho-embedding)

Translate semantic emphasis into target-language spans. Word order may change; styling is not a character-offset copy from source OCR. Layout and font sizing belong to the renderer, not arbitrary LLM coordinates.

## Provider output and checks

Request structured results keyed by stable segment IDs. Validate schema, segment coverage/order, duplicates, target language, approved terminology, names/numbers, and obvious omissions/additions. Semantic checks can be model-assisted but cannot certify correctness universally.

When every API connection fails, the Qt prototype reports the failure for each attempted connection. The Reader splits a multi-page HQ request if any attempted connection timed out or returned a temporary gateway error, even when the final connection returned an invalid response. It keeps subsequent batches smaller for the rest of the chapter.

Extra review/refinement calls are selective, bounded, and measured. Smoother wording is not proof of more faithful meaning. Reader never receives a fabricated translation presented as a successful source reading.

## Memory publication and revisions

Persist source, context snapshot, provider/model/config, output revision, and limitations. Extracted claims and term decisions retain proposed status unless explicitly reviewed. Draft continuity context remains labelled as provisional.

Use ordered checkpoints for stateful translation; parallelize independent extraction carefully. Corrections invalidate affected context summaries, render plans, and index records without forcing unrelated OCR to rerun.

RAG and fine-tuning solve different problems. Custom training remains deferred; evaluate provider capability and context quality before considering it. See [evaluation](../quality/EVALUATION.md).
