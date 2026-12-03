# Product overview

Status: captured product direction; technical choices remain proposed where noted. A local Prototype exists (see [status](../work/STATUS.md)). Updated: 2026-11-30.

## Purpose

MangaT helps people read Manga and Novel in their preferred language with AI-assisted translation that preserves meaning, terminology, character voice, and continuity across chapters.

The product supports Japanese originals, Chinese/Korean originals, and editions already translated into another language. Existing target-language translations are useful but are not required to begin.

## Audience

Everyday readers are the primary audience. They should open content, choose a target language, translate, and continue reading without answering terminology, speaker, font, or cultural-knowledge questions.

An optional advanced editor exposes corrections to OCR, speaker assignment, terminology, address rules, memory, translation, and lettering. Both modes operate on the same project and revisions. They are UI modes, not mandatory account roles or separate libraries.

## Desktop workspace

- A source browser opens supported websites and allows user-driven navigation/login.
- A managed reader displays imported content and translated layers.
- A collapsible tools panel sits on the right, with translation progress, source information, terminology, and optional editor tools.
- Local files are supported alongside source URLs. A companion browser extension for quick page and series intake is a captured requirement (D-020). The Chrome Prototype uses the MangaDex API and can also import images from supported reader layouts in the open tab. See the [companion flow](USER_FLOWS.md#mangadex-companion-prototype).

The screenshot supplied in discussion is a layout reference only. Its content is not an instruction, reusable asset, or included fixture.

## Quality priorities

1. Preserve meaning and coverage before making wording shorter or more decorative.
2. Preserve terminology and directional, time-sensitive address conventions.
3. Use page/scene images and source text together where helpful.
4. Preserve visible emphasis and provide readable automatic typesetting.
5. Keep provenance and uncertainty inspectable without interrupting normal reading.
6. Allow readers and editors to correct decisions and reuse those corrections.

Source visual style is evidence from the supplied edition, not proof of the original edition's lettering. The cleaned background is a derived reconstruction, not a recovered raw original.

## Operating principles

- Local project storage is the default; online model APIs may still receive selected text/images.
- A blank story database does not prevent translation. Memory grows as content is imported and processed.
- RAG retrieves context; it does not train the model or guarantee literary quality.
- AI-approved output is the standard baseline (D-036). It remains distinguishable from optional human-reviewed or edited decisions.
- Preserve source assets and use non-destructive output layers.
- Fallbacks keep complete translations readable when placement or cleanup is unreliable.
- No silent success: unreadable text, failed acquisition, or missing output stays visible as a failure/limitation.

## Boundaries

The project does not promise universal website access, recovery of information lost in relay translations, exact font reconstruction, or publication-quality artwork regeneration on every page.

Initial scope excludes a central manga mirror, mandatory VPS, mandatory extension, social/chat platform, monetization system, collaborative production suite, and custom model training. Optional later scope is in the [roadmap](../work/ROADMAP.md).

Full multilingual support is a direction, not a claim that every language pair is validated. First evaluation tracks emphasize Japanese, Chinese, and Korean inputs with Vietnamese output; interfaces must not hard-code those as the only languages.
