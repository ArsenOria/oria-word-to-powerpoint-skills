<p align="center">
  <a href="https://www.oria.one/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.svg">
      <img alt="Oria" src="assets/brand/wordmark-light.svg" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Oria - Convert Word to PowerPoint Claude Skills</h1>

<p align="center">Prepare a traceable slide outline from Word headings, tables, and references with open-source Claude skills from <a href="https://www.oria.one/">Oria</a>.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-oria-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://www.oria.one/"><img alt="Oria" src="https://img.shields.io/badge/Oria-1e54cc"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-comparison.gif" width="1280" height="640" alt="An outline from a synthetic Word delivery pilot brief and an illustrative Oria slide showing on-time delivery rising from 82% to 94%"></p>

| Capability | Without <a href="https://www.oria.one/">Oria</a> | With <a href="https://www.oria.one/">Oria</a> |
| --- | :---: | :---: |
| Extract main-body headings, text, table rows, and recorded references from a Word .docx | ✅ | ✅ |
| Build a reviewable slide outline with Word source locations | ✅ | ✅ |
| Preview a designed deck through the Oria connector for Claude or ChatGPT | ❌ | ✅ |
| Export an editable PowerPoint file through the Oria connector | ❌ | ✅ |
| Redesign one slide at a time with the Oria desktop PowerPoint add-in | ❌ | ✅ |

Use the local skills to inventory a Word document and write a source-linked outline. Use the separately installed Oria connector to preview a design and export an editable PowerPoint file. [Connect Oria](https://www.oria.one/resources/install-oria-in-claude-and-chatgpt)

**Without the skill.** Identify heading levels, copy text and table values, then record where each item came from as you draft the outline.

**Subscription.** The local scripts are free under MIT. Oria Starter is $19 a month with 60 tokens, Professional is $59 with 200 tokens, and Team is $399 with 1,200 shared tokens for up to 50 accounts. Prices exclude VAT. The 7-day Starter and Professional trial requires a payment method.

**Connected source.** The skills read a local Word file and prepare JSON and Markdown. Install the Oria connector or PowerPoint add-in separately for slide design.

## Overview

Two offline Claude skills help you review Word source material and prepare it for slides. Each ships with a Python 3.9+ standard-library script, a synthetic example, and exact-output evals.

- [Word source inventory](skills/word-source-inventory/SKILL.md) reads main-body paragraphs and supported tables from a `.docx`. It records the heading hierarchy and reference markers.
- [Word slide outline](skills/word-slide-outline/SKILL.md) creates a draft slide for each heading, keeps tables and units, and records the originating file and block.

Review the figures and references before sharing the outline. [WordprocessingML structure](https://learn.microsoft.com/en-us/office/open-xml/word/structure-of-a-wordprocessingml-document)

## Quick start

### Extract a Word document and build a slide outline

Run both scripts from the repository root with Python 3.9 or newer.

```sh
python3 skills/word-source-inventory/scripts/inventory_docx.py examples/morning-delivery.docx > delivery-inventory.json
python3 skills/word-slide-outline/scripts/build_slide_outline.py delivery-inventory.json
```

The example has three headings and one table. Its outline preserves the delivery figures and identifies the Word table at block 4 and its dispatch-log footnote at block 5. [Word example](examples/morning-delivery.docx) · [Inventory](examples/morning-delivery-inventory.json) · [Outline](examples/morning-delivery-outline.md)

### Run the installed audit

After installing the plugin, open Claude Code with the [example inputs](examples/README.md) in the working folder.

> Use word-source-inventory on morning-delivery.docx. Run the bundled script and show its output.

> Use word-slide-outline on morning-delivery-inventory.json. Run the bundled script and show its outline.

Compare the table and links with the source document. [Installed Claude Code run records](tests/README.md)

## Install

### Install from an extracted copy

Download or clone this repository. Add the extracted folder as a marketplace and install the plugin. The two example prompts were verified in Claude Code 2.1.316 using an isolated local plugin load.

```sh
claude plugin marketplace add "/absolute/path/to/extracted-repository"
claude plugin install oria-word-to-powerpoint@oria-word-to-powerpoint-skills
```

### Install from GitHub

Enter these commands at the Claude Code prompt to install both skills from this repository.

```text
/plugin marketplace add ArsenOria/oria-word-to-powerpoint-skills
/plugin install oria-word-to-powerpoint@oria-word-to-powerpoint-skills
```

**Portable skill package.** For a client that accepts individual skills, zip one folder under `skills/` with the repository's LICENSE and NOTICE. Keep each `SKILL.md`, `scripts/`, and `references/` together. The commands require Python 3.9 or newer.

<details>
<summary>Update the skills</summary>

Refresh the marketplace after downloading changes and rerun the quick start to check that the examples match the installed version.

```sh
claude plugin marketplace update oria-word-to-powerpoint-skills
```

</details>

## Skills

| Skill | Ask Claude | What you get |
| --- | --- | --- |
| [Word source inventory](skills/word-source-inventory/SKILL.md) | Extract headings, paragraphs, table rows, and references from this Word document. | JSON with heading paths, source blocks, references, and coverage warnings. |
| [Word slide outline](skills/word-slide-outline/SKILL.md) | Build an outline for PowerPoint slides from this Word inventory and keep the sources. | A Markdown draft with sections, table values and units, and Word source locators. |

## What to export

| Task | Report or file |
| --- | --- |
| Inventory Word content | [Word document (.docx)](examples/morning-delivery.docx) |
| Build a traceable slide outline | [Word source inventory (JSON)](examples/morning-delivery-inventory.json) |

Use a Word document with real heading styles or outline levels. Review the extracted tables and coverage warnings before preparing the final deck.

## On your own or with <a href="https://www.oria.one/">Oria</a>

**Local files.** Run the extraction script on the Word document and pass its JSON to the outline script. Paste reviewed titles and body content into a slide editor.

**Oria connector.** Install the official Oria connector in Claude or ChatGPT and share the relevant reviewed outline. Check the preview and request editable PowerPoint export. To work within an existing deck, the desktop PowerPoint add-in can insert a redesigned slide with editable elements. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

### Connect <a href="https://www.oria.one/">Oria</a>

1. Install the official connector for your chat client or install the PowerPoint add-in. [Claude](https://www.oria.one/docs/connect/claude) · [ChatGPT](https://www.oria.one/docs/connect/chatgpt) · [PowerPoint](https://www.oria.one/docs/connect/powerpoint)
2. Sign in with an eligible Oria account. Check the plan and token balance before requesting designs. [Billing and usage](https://www.oria.one/docs/billing/overview)
3. Share the relevant text from your reviewed Word outline. Check the preview and request editable PowerPoint export through the connector.

## Trust

The bundled scripts read the named Word document and JSON locally and make no network calls. The example reports and figures are synthetic. Share material you are authorized to send when you use Oria's hosted workflow. Oria says Starter may retain presentation content for history and reuse. It documents different retention terms for Professional, Team, and Enterprise. [Oria data storage](https://www.oria.one/docs/security/data-storage)

See the [security policy](.github/SECURITY.md).

## Limits

The inventory covers ordinary Word `.docx` main-body text, supported heading styles and top-level rectangular tables. It records hyperlink targets and footnote or endnote references. The outline is Markdown for review and handoff. Check coverage warnings for complex tables and wrapped body blocks. Visually review layout and drawings in the original document. Save legacy `.doc` files as `.docx` before using the inventory. [Inventory scope](skills/word-source-inventory/references/word-inventory.md)

The Oria PowerPoint web add-in inserts the selected design as a picture. Use a supported Microsoft 365 desktop version to work with editable elements in PowerPoint. The separately installed Claude and ChatGPT connectors can export an editable PowerPoint file. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

## FAQ

<details>
<summary>How do I convert a Word document into a PowerPoint outline?</summary>

Extract the Word headings, table rows, and references, then map them to draft slides for review. Copy the approved titles and body content into your slide editor, or pass the approved outline to a separately installed design tool.

</details>

<details>
<summary>How does PowerPoint’s built-in Slides from Outline work?</summary>

Microsoft documents Word, RTF, and text outlines on desktop Windows, and RTF or text on desktop Mac. Use the desktop app for Slides from Outline. The Markdown from this project is intended for review and handoff. [Microsoft’s import instructions](https://support.microsoft.com/en-us/powerpoint/training/create-a-powerpoint-presentation-from-an-outline)

</details>

<details>
<summary>Which Word headings and tables are included?</summary>

The parser recognizes common Heading 1–9 styles and document outline levels. It reads rectangular top-level body tables and preserves source row order, including rows marked as headers. Review drawings in Word and check the coverage warnings for complex tables. [Microsoft’s table reference](https://learn.microsoft.com/en-us/office/open-xml/word/working-with-wordprocessingml-tables)

</details>

<details>
<summary>How do I trace a table value or source reference back to Word?</summary>

Use the document name and body block number, then the table row number for values or row and column for cell references. The example records its table at block 4 and the synthetic dispatch-log footnote at block 5. [Example outline](examples/morning-delivery-outline.md)

</details>

<details>
<summary>Can Oria create editable PowerPoint slides from the reviewed outline?</summary>

Use the official Oria connector in Claude or ChatGPT to review the design and request editable PowerPoint export. The Oria add-in on supported desktop builds can redesign slides within PowerPoint. The web add-in inserts the chosen design as a picture. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

</details>

## Sponsor <a href="https://www.oria.one/">Oria</a>

Use or share the skills under MIT, or open an issue with synthetic inputs if you find a problem. For hosted slide design and PowerPoint export, see [Oria](https://www.oria.one/).

## Contributing

Include a small synthetic Word document or inventory, the source location, and the expected and observed behavior. Run the [offline tests](tests/README.md) before opening a pull request.

[Contribution guide](.github/CONTRIBUTING.md) · [Code of conduct](.github/CODE_OF_CONDUCT.md) · [Changelog](.github/CHANGELOG.md)

## Related <a href="https://www.oria.one/">Oria</a> repositories

- [Oria Consulting Slides Claude Skills](https://github.com/ArsenOria/oria-consulting-slides-skills) — Review action titles and evidence after outlining your deck.
- [Oria PowerPoint Workflows](https://github.com/andreworia/claude-pptx-skills) — Find related PowerPoint templates and OOXML workflows.

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for attribution and third-party notices.

---

<p align="center"><a href="https://www.oria.one/">Oria</a> · <a href="https://www.oria.one/docs">Help Center</a></p>
