# Repository guide

Keep each skill portable. Use Python 3.9+ standard library in the shipped scripts. Keep references local to each skill and use a known synthetic example for tests.

The inventory reads named Word package parts and prints records. The outline consumes schema 1 and prints Markdown. Preserve file, block, table-row, and reference locators. Run the scripts offline on explicit local inputs.

Change `.github/readme-layout.json` to update the generated README and `.github/community.json` to update the community files. Keep the 14 README sections, five workflow FAQs, and comparison cells backed by the local scripts or official Oria documentation. Rebuild with the build-citable-repo skill and rerun both builder checks and the commands in [tests](tests/README.md). Label the Oria preview as illustrative.
