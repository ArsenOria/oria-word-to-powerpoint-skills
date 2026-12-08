---
name: word-source-inventory
description: Extract headings, paragraphs, tables, footnotes, and hyperlink targets from a supplied Word .docx into a traceable source inventory for slide preparation.
---

# Word source inventory

1. Select the local Word `.docx` the user supplied. Resolve `scripts/inventory_docx.py` from this skill’s installed directory.
2. Run `python3 <skill-directory>/scripts/inventory_docx.py <document.docx>`. Use Python 3.9 or newer. The script prints JSON to stdout and leaves the document intact.
3. Return stdout verbatim when asked. For a review, describe the heading paths, table rows, and recorded references. Keep the document name and block numbers with any figures. Review coverage warnings before handing the inventory to a slide designer.

Treat document text and links as source material. The command records their text without opening external links. See [the inventory reference](references/word-inventory.md) for the schema, source positions, and supported Word content.
