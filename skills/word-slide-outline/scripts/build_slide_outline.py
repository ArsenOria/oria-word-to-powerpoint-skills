"""Map a Word source inventory to a traceable slide outline."""

import argparse
import json
from pathlib import Path
import re
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def line(value):
    return isinstance(value, str) and (not value or value.splitlines() == [value])


def integer(value, minimum=1):
    return type(value) is int and value >= minimum


def markdown(text):
    return re.sub(r"([\\`*_{}\[\]<>|~])", r"\\\1", text)


def reference_label(reference):
    if reference["kind"] == "link":
        text = reference["text"] or "Link"
        target = reference["target"] or "unresolved target"
        return f"{markdown(text)} — {markdown(target)}"
    note = reference["text"] or "unresolved text"
    return f"{reference['kind'].capitalize()} {markdown(reference['id'])} — {markdown(note)}"


def validate_reference(reference, location, rows):
    require(isinstance(reference, dict), f"{location}: each reference must be an object")
    kind = reference.get("kind")
    if kind == "link":
        require(line(reference.get("text")), f"{location}: invalid link label")
        require("target" in reference and (reference["target"] is None or line(reference["target"])),
                f"{location}: invalid link target")
    elif kind in ("footnote", "endnote"):
        require(line(reference.get("id")) and reference["id"], f"{location}: invalid note ID")
        require("text" in reference and (reference["text"] is None or line(reference["text"])),
                f"{location}: invalid note text")
    else:
        raise ValueError(f"{location}: unknown reference kind")
    if rows is not None:
        row = reference.get("row")
        column = reference.get("column")
        require(integer(row) and row <= len(rows), f"{location}: invalid reference row")
        require(integer(column) and column <= len(rows[row - 1]), f"{location}: invalid reference column")
    else:
        require("row" not in reference and "column" not in reference,
                f"{location}: a text reference cannot have table coordinates")


def validate_inventory(data):
    require(isinstance(data, dict) and type(data.get("schema")) is int and data["schema"] == 1,
            "expected Word inventory schema 1")
    require(line(data.get("document")) and data["document"].strip().casefold().endswith(".docx"),
            "document must be a Word filename")
    require(isinstance(data.get("blocks"), list), "blocks must be an array")
    require(isinstance(data.get("warnings"), list) and all(line(x) for x in data["warnings"]),
            "warnings must be an array of single-line strings")
    previous = 0
    sections = []
    for block in data["blocks"]:
        require(isinstance(block, dict), "each block must be an object")
        number = block.get("block")
        require(integer(number) and number > previous, "block numbers must be positive and increasing")
        previous = number
        location = f"block {number}"
        kind = block.get("kind")
        rows = None
        if kind in ("paragraph", "heading"):
            require(line(block.get("text")), f"{location}: text must be a single line")
            if kind == "heading":
                level = block.get("level")
                require(integer(level) and level <= 9 and block["text"].strip(),
                        f"{location}: heading needs text and a level from 1 to 9")
                while sections and sections[-1]["level"] >= level:
                    sections.pop()
                sections.append({"block": number, "level": level, "text": block["text"]})
        elif kind == "table":
            rows = block.get("rows")
            require(isinstance(rows, list) and rows, f"{location}: table needs rows")
            require(all(isinstance(row, list) and row and all(line(cell) for cell in row) for row in rows),
                    f"{location}: the table needs nonempty rows of single-line strings")
            require(len({len(row) for row in rows}) == 1, f"{location}: table rows must have equal width")
            headers = block.get("header_rows")
            require(integer(headers, 0) and headers <= len(rows), f"{location}: invalid header row count")
        else:
            raise ValueError(f"{location}: unknown block kind")
        require(block.get("section") == sections, f"{location}: section path differs from the preceding headings")
        require(isinstance(block.get("references"), list), f"{location}: references must be an array")
        for reference in block["references"]:
            validate_reference(reference, location, rows)


def place(document, number, item=""):
    return f"{markdown(document)}, block {number}{item}"


def format_block(document, block):
    number = block["block"]
    location = place(document, number)
    if block["kind"] == "heading":
        lines = [f"*Heading source: {location}.*"]
    elif block["kind"] == "paragraph":
        lines = [f"- {markdown(block['text'])} ({location})"] if block["text"] else []
    else:
        lines = [f"**Table source: {location}**", ""]
        rows = block["rows"]
        headers = ["Column " + str(i) for i in range(1, len(rows[0]) + 1)]
        lines.append("| Word row | " + " | ".join(headers) + " |")
        lines.append("| " + " | ".join("---" for _ in range(len(headers) + 1)) + " |")
        for row_number, row in enumerate(rows, 1):
            tag = f"Row {row_number}" + (" (header)" if row_number <= block["header_rows"] else "")
            lines.append(f"| {tag} | " + " | ".join(markdown(text) for text in row) + " |")
    for reference in block["references"]:
        row = reference.get("row")
        cell = f", row {row}, column {reference['column']}" if row else ""
        lines.extend(["", f"- Reference at {place(document, number, cell)}: {reference_label(reference)}"])
    return lines


def outline(data):
    validate_inventory(data)
    document = data["document"]
    groups = []
    for block in data["blocks"]:
        if block["kind"] == "heading":
            groups.append((block["text"], block["section"], []))
        elif not groups:
            groups.append(("Overview", [], []))
        groups[-1][2].append(block)
    output = [f"# Slide outline for {markdown(document)}", ""]
    if not groups:
        output.extend(["No supported source blocks were found.", ""])
    for index, (title, section, blocks) in enumerate(groups, 1):
        output.extend([f"## {index}. {markdown(title)}", ""])
        if section:
            labels = " / ".join(markdown(item["text"]) for item in section)
            output.extend([f"*Word section: {labels}.*", ""])
        for block in blocks:
            output.extend(format_block(document, block))
            output.append("")
    if data["warnings"]:
        output.extend(["## Source coverage", ""])
        output.extend(f"- {markdown(warning)}" for warning in data["warnings"])
        output.append("")
    return "\n".join(output).rstrip() + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.inventory.read_text(encoding="utf-8-sig"))
        sys.stdout.write(outline(data))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
