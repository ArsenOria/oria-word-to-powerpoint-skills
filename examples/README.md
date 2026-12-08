# Word-to-PowerPoint examples

[Morning delivery pilot](morning-delivery.docx) is an original synthetic Word brief. It contains three styled headings, a table with a marked header row and units, a footnote, and an illustrative workbook link under example.com. The synthetic data cover a two-week scheduling pilot at one depot.

Run both scripts from the repository root with Python 3.9 or newer.

```sh
python3 skills/word-source-inventory/scripts/inventory_docx.py examples/morning-delivery.docx > delivery-inventory.json
python3 skills/word-slide-outline/scripts/build_slide_outline.py delivery-inventory.json
```

The [expected inventory](morning-delivery-inventory.json) records the table at block 4, the footnote at block 5, and the link at block 8. The [expected outline](morning-delivery-outline.md) uses three draft slides and preserves the table’s 82% and 94% on-time figures and 18- and 9-minute median late-arrival figures. Compare the output with the Word document before passing the content to a slide designer.

See [tests](../tests/README.md) for the installed Claude Code run records.
