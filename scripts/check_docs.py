#!/usr/bin/env python3
"""Validate this documentation-only repository without network or dependencies."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
REQUIRED = (
    "README.md",
    "README.vi.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "NOTICE",
    ".gitignore",
    "docs/README.md",
    "docs/product/OVERVIEW.md",
    "docs/product/REQUIREMENTS.md",
    "docs/product/USER_FLOWS.md",
    "docs/architecture/OVERVIEW.md",
    "docs/architecture/TECHNOLOGY.md",
    "docs/architecture/DATA_MODEL.md",
    "docs/architecture/TRANSLATION.md",
    "docs/architecture/TEXT_RENDERING.md",
    "docs/data/SOURCES.md",
    "docs/data/QUALITY.md",
    "docs/data/STORAGE.md",
    "docs/quality/EVALUATION.md",
    "docs/decisions/DECISIONS.md",
    "docs/work/ROADMAP.md",
    "docs/work/STATUS.md",
    "docs/research/REFERENCES.md",
    "docs/research/architecture-2026-11-17.md",
)
LINK = re.compile(r"!?\[[^\]]*\]\((<[^>]+>|[^\s)]+)(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")


def main() -> int:
    errors: list[str] = []
    link_count = 0
    documents = sorted(ROOT.glob("*.md")) + sorted((ROOT / "docs").rglob("*.md"))

    for relative in REQUIRED:
        if not (ROOT / relative).is_file():
            errors.append(f"Missing required file: {relative}")

    for document in documents:
        relative = document.relative_to(ROOT)
        try:
            data = document.read_bytes()
            content = data.decode("utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"{relative}: cannot read UTF-8: {exc}")
            continue
        if not content.strip():
            errors.append(f"{relative}: empty document")
        if not content.endswith("\n"):
            errors.append(f"{relative}: missing final newline")
        if b"\r" in data:
            errors.append(f"{relative}: expected LF line endings")

        fence_char = ""
        fence_length = 0
        fence_line = 0
        for number, line in enumerate(content.splitlines(), 1):
            if line.rstrip() != line:
                errors.append(f"{relative}:{number}: trailing whitespace")
            marker = FENCE.match(line)
            if marker:
                run, suffix = marker.groups()
                if not fence_char:
                    fence_char, fence_length, fence_line = run[0], len(run), number
                elif run[0] == fence_char and len(run) >= fence_length and not suffix.strip():
                    fence_char = ""
                continue
            if fence_char:
                continue

            for match in LINK.finditer(line):
                target = match.group(1).strip("<>")
                parts = urlsplit(target)
                if parts.scheme in {"http", "https", "mailto"}:
                    continue
                if parts.scheme or target.startswith("/"):
                    errors.append(f"{relative}:{number}: nonportable link: {target}")
                    continue
                if not parts.path:
                    continue
                link_count += 1
                resolved = (document.parent / unquote(parts.path)).resolve()
                if not resolved.is_relative_to(ROOT):
                    errors.append(f"{relative}:{number}: link leaves repository: {target}")
                elif not resolved.exists():
                    errors.append(f"{relative}:{number}: missing local target: {target}")

        if fence_char:
            errors.append(f"{relative}:{fence_line}: unclosed code fence")

    for item in errors:
        print(f"ERROR: {item}", file=sys.stderr)
    if errors:
        print(f"FAIL: {len(errors)} issue(s)", file=sys.stderr)
        return 1
    print(f"PASS: {len(documents)} Markdown documents; {link_count} local links; required files present.")
    print("Scope: local targets and basic formatting; external URLs, anchors, and runtime behavior are not tested.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
