# Word inventory

The script reads ordinary `.docx` packages with the standard Word part names. It reads main-body paragraphs and top-level rectangular tables in document order. A **block** is the one-based position among immediate body elements, so skipped elements and empty paragraphs can leave gaps. These positions are independent of page layout.

- Heading levels come from an explicit paragraph outline level, a recognized Heading 1–9 style, or a supported outline level on the paragraph style or its parent style. Each record includes its current heading path.
- Table rows and cells are numbered from one. The inventory preserves text, leading rows marked as headers, empty cells, and cell reference positions. Table rows with merged, nested, wrapped, omitted, or unequal cells generate a coverage warning.
- Hyperlink records preserve their label and recorded target or anchor. Word footnote and endnote records hold their marker ID and resolved text when available. External sources stay unopened. A missing target or note is represented by `null`.
- Body text is normalized to single lines. Header and footer text, inline images and text boxes, comments, list numbering, styling, pagination, embedded objects, citations stored in fields, and a full review of tracked changes are outside the extraction scope. Use a copy with edits accepted when revision history matters. Each XML part read is capped at 16 MiB.

The schema contains `schema: 1`, the `document` basename, an ordered `blocks` array, and `warnings`. Blocks have `kind`, `block`, `section`, and `references`. Heading and paragraph blocks have `text`, and headings also have `level`. Tables have `rows` and `header_rows`. A `section` is a list of heading objects containing `block`, `level`, and `text`.

[WordprocessingML document structure](https://learn.microsoft.com/en-us/office/open-xml/word/structure-of-a-wordprocessingml-document) · [WordprocessingML tables](https://learn.microsoft.com/en-us/office/open-xml/word/working-with-wordprocessingml-tables)
