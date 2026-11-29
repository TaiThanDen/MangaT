# Evaluation and release evidence

Status: evaluation plan with a textual diagnostic and a one-page Qt pilot. No release benchmark has been run.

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

### Chapter continuation diagnostic

Gemini 2.5 Flash-Lite translated six source OCR turns from one English chapter in two requests. Both requests used the same English text, speaker hints and generation parameters. The second included four Vietnamese OCR examples from strictly earlier chapters. The Vietnamese OCR for the same evaluation chapter was held back from both requests and compared afterward. Pairings were checked by dialogue meaning rather than matching turn numbers, since the English and Vietnamese editions have different page counts and two selected turns change order.

Earlier examples moved the speaker's first-person and honorific forms toward the held-out edition in one conversation direction. The reverse address direction still diverged. Some formal wording and literal phrasing also remained different. This result supports testing directional rules separately from style examples. The experiment used text only and did not test OCR accuracy, image lettering, corpus retrieval, quality across chapters, or production costs.

For the next evaluation, freeze a multi-chapter mini-arc of confirmed EN–VI pairings. Compare current source alone, the same input plus approved directional rules and recent context, then the same configuration plus optional distant retrieval. Check coverage, fidelity, speaker-specific address in both directions, term continuity, style fit, actual earlier evidence retrieved, and zero future-chapter leakage. Keep the target edition for scored chapters out of the prompt. Include a no-reference title and a reference edition switch before a production decision.

### Qt continuation pilot

For *Oukoku e Tsuzuku Michi*, the app imported the 31-page English and 29-page Vietnamese releases of chapter 63 and the 38-page English release of chapter 64. The pilot selected two chapter 63 page pairs and, after the quote check was added, produced nine OCR-corroborated examples. The chapter 64 page 6 vision preview ran through the Qt Reader twice with the same Gemini model, once with earlier examples and once with an empty context. Both returned six visible segments. The Vietnamese chapter 64 reference was held out and the page was matched by content to page 5 of that reference.

Both variants conveyed the main dialogue and kept Nonna's spelling. Some phrasing changed with context, but it did not reproduce the held-out forms for Erich and Aegir. The rendered app pipeline also ran for that single page with CPU detection, OCR, Gemini, cleanup and Vietnamese lettering. It saved a PNG. Visual review found readable Vietnamese text inside the bubbles, an English interjection retained, and no obvious clipping on the sample. Initial models had to be downloaded and the worker reported about 116 seconds for the test page. This is first-use evidence only. The test does not establish a whole-chapter runtime, a quality gain from paired context, a complete chapter memory update, or a release benchmark.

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

## Current documentation checks

`python3 scripts/check_docs.py` checks local Markdown links, basic formatting, and required project documents. `git diff --check` checks whitespace. These do not validate runtime translation, source APIs, fonts, or rendering.
