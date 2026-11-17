# Discovery, filtering, and reference quality

Status: proposed quality policy. No automated evaluator is implemented or calibrated.

## Separate stages, not necessarily separate models

```text
Discovery → screening → sample acquisition/alignment
→ content assessment → eligibility and scope assignment
→ reference retrieval with provenance
```

Discovery may screen obvious mismatches immediately. Deeper assessment is a separate stage with original evidence, not just the search result title, group name, or popularity.

Start with deterministic checks plus separate calls to the same selected model where interpretation is needed. Evaluate a stronger/different model selectively. A second model is not automatically an independent or correct judge.

## Responsibility

| Stage | Baseline owner | Checks |
| --- | --- | --- |
| Discovery | Source API/adapters, optional LLM query assistance | Candidate works, editions and references |
| Screening | Code/rules, optional semantic matching | Language, identity, chapter scope, duplicates, completeness |
| Alignment | Matching code + model assistance + review | Corresponding source/translation segments and evidence |
| Assessment | Model-assisted bilingual review | Meaning, omissions/additions, terminology, expression, consistency |
| Eligibility | Application policy + recorded review | Where candidate data may influence output |
| Community release | Maintainer/contributor review process | Provenance, terms, regression checks, conflict handling |

The model does not autonomously browse without tools; the application executes constrained discovery/acquisition operations and records their results.

## Independent quality dimensions

- Asset quality: readable pixels, page order, crop completeness, missing/duplicate pages.
- Extraction quality: OCR coverage, script/readings, region grouping and reading order.
- Identity quality: same work, edition, chapter, source and language provenance.
- Alignment quality: actual source/target correspondence, including one-to-many cases.
- Translation quality: fidelity, omissions/additions, terminology, address/voice, naturalness.
- Reference suitability: current language pair, scene/domain, chronology, review status.
- Distribution eligibility: applicable source/permission/license information for shared packs.

Fluency without original text can be assessed provisionally; it does not verify fidelity. Automated scores require calibration against bilingual human review. Do not invent a universal numeric cutoff before measuring it.

## Storage vs trust vs usage

| State / origin | Allowed baseline use |
| --- | --- |
| User's current source, unassessed | Actual input to translate; retain limitations |
| Attributed external reference | Supporting evidence within eligible scope |
| AI draft/project inference | Provisional continuity, clearly distinguished from approval |
| Aligned and assessed pair | Candidate translation memory/example within language/domain scope |
| Explicitly reviewed/approved data | Preferred project conventions or curated reference examples |
| Contested/failed/superseded data | Inspectable history; excluded or restricted from automatic reference selection |

These states are logical records, not necessarily separate database servers. Data being stored in SQLite does not certify it for global RAG or style imitation.

## Sampling and promotion

Sample varied chapters, dialogue/narration, cultural terminology, emotional scenes, and known ambiguity. Do not generalize a few reviewed pages into a permanent endorsement of every chapter from a group.

Approval is scoped to the actual evidence checked. Keep assessor/method/model/version, reviewed segments, criteria and disagreements. Human editing and automatic model judgments are distinct events.

Community contributions enter a candidate/review state. Personal preference remains local unless explicitly contributed and reviewed. Updating a shared pack does not silently overwrite a user's chosen term.

## Runtime retrieval policy

Filter by identity, source/target language, project convention, chronology, review state, and purpose before ranking. A fluent sentence from another work may be a style example but cannot become a fact about the current characters.

Use lexical/ID retrieval for mandatory terms and names; semantic retrieval for related scenes/events/examples. Context includes evidence and uncertainty labels, not an unexplained judge score.

When evidence disagrees, select a provisional interpretation according to source policy or use a transparent fallback. Keep the reader moving; editorial review can happen later.

## Evaluation and limitations

Judge accuracy, agreement, false promotions, and downstream effects are tested separately from translation fluency. Include adversarially fluent mistranslations and missing-context cases.

Literary translation research shows that evaluation methods and evaluator expertise matter; automatic metrics should not be sole release criteria. See [evaluation](../quality/EVALUATION.md) and [references](../research/REFERENCES.md).
