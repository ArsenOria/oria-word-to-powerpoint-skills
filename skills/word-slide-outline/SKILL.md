---
name: word-slide-outline
description: Map a Word source inventory into a Markdown slide outline that preserves section paths, table rows and units, and source references.
---

# Word slide outline

1. Select the local JSON produced by the Word source inventory skill. Resolve `scripts/build_slide_outline.py` from this skill’s installed directory.
2. Run `python3 <skill-directory>/scripts/build_slide_outline.py <word-inventory.json>` with Python 3.9 or newer. The script prints a Markdown slide outline to stdout.
3. Return stdout verbatim when asked. For an editorial pass, retain each source location when reducing content or adjusting a draft title. Review coverage warnings and confirm source evidence before adding conclusions.

Use the reviewed outline as slide content. See [the outline reference](references/slide-outline.md) for how headings, tables, and citations map to the output.
