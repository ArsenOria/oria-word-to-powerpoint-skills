# Traceable slide outline

Supply a schema 1 Word inventory from the companion extraction skill. The script starts one draft slide per recognized heading. A draft **Overview** slide holds any supported content before the first heading. A heading path identifies nested sections.

Paragraphs keep their original wording and file and block locators. Table cells and units are copied into a table with the same row order. The output marks leading Word header rows and gives every row a number. The table’s block locator and row number together identify a source row.

Reference text stays beside the block where it was recorded. Footnotes and endnotes retain the Word ID. References inside table cells also retain their row and column. The outline records the document’s references without evaluating their content. Review the coverage warnings, then decide which source details belong on each slide.

The output is Markdown for review and handoff. Paste reviewed titles and body content into the destination you use. Microsoft’s built-in slide import accepts different outline file types by platform. [Create a PowerPoint presentation from an outline](https://support.microsoft.com/en-us/powerpoint/training/create-a-powerpoint-presentation-from-an-outline)
