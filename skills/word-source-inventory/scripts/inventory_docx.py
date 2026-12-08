"""Inventory ordinary Word body paragraphs, tables, and reference markers."""

import argparse
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile


WORD_NAMESPACES = (
    "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "http://purl.oclc.org/ooxml/wordprocessingml/main",
)
RELATIONSHIP_NAMESPACES = (
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "http://purl.oclc.org/ooxml/officeDocument/relationships",
)
PACKAGE_RELATIONSHIPS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
MAX_XML_BYTES = 16 * 1024 * 1024


def read_part(package, path, required=False):
    try:
        info = package.getinfo(path)
    except KeyError:
        if required:
            raise ValueError(f"{path} is missing from the Word package") from None
        return None
    if info.file_size > MAX_XML_BYTES:
        raise ValueError(f"{path} is larger than the 16 MiB XML limit")
    data = package.read(info)
    if re.search(rb"<!\s*(DOCTYPE|ENTITY)\b", data.replace(b"\x00", b""), re.IGNORECASE):
        raise ValueError(f"{path} has an unsupported XML declaration")
    return ET.fromstring(data)


def word_namespace(document):
    for namespace in WORD_NAMESPACES:
        qualified = f"{{{namespace}}}"
        if document.tag == qualified + "document":
            return qualified
    raise ValueError("the main part is not a WordprocessingML document")


def visible_nodes(node, w):
    if node.tag in {w + name for name in ("del", "moveFrom", "drawing", "pict", "object")}:
        return
    yield node
    for child in node:
        yield from visible_nodes(child, w)


def text_of(node, w):
    fragments = []
    for item in visible_nodes(node, w):
        if item.tag == w + "t":
            fragments.append(item.text or "")
        elif item.tag in {w + "tab", w + "br", w + "cr"}:
            fragments.append(" ")
    return " ".join("".join(fragments).split())


def section_level(paragraph, styles, w):
    props = paragraph.find(w + "pPr")
    if props is None:
        return None
    style = props.find(w + "pStyle")
    style_id = style.get(w + "val") if style is not None else None
    level = props.find(w + "outlineLvl")
    seen = set()
    while style_id and level is None:
        if style_id in seen:
            break
        seen.add(style_id)
        definition = styles.get(style_id)
        if definition is not None:
            level = definition.find(f"{w}pPr/{w}outlineLvl")
        if level is not None:
            break
        match = re.fullmatch(r"heading\s*([1-9])", style_id, re.IGNORECASE)
        if match:
            return int(match.group(1))
        based_on = definition.find(w + "basedOn") if definition is not None else None
        style_id = based_on.get(w + "val") if based_on is not None else None
    value = level.get(w + "val") if level is not None else None
    return int(value) + 1 if value in tuple(str(i) for i in range(9)) else None


def references_of(node, links, notes, w):
    refs = []
    for item in visible_nodes(node, w):
        if item.tag == w + "hyperlink":
            relationship_id = next(
                (item.get(f"{{{ns}}}id") for ns in RELATIONSHIP_NAMESPACES if item.get(f"{{{ns}}}id")),
                None,
            )
            target = links.get(relationship_id)
            anchor = item.get(w + "anchor")
            if target or anchor:
                refs.append({"kind": "link", "text": text_of(item, w), "target": target or f"#{anchor}"})
            elif relationship_id:
                refs.append({"kind": "link", "text": text_of(item, w), "target": None})
        elif item.tag in {w + "footnoteReference", w + "endnoteReference"}:
            kind = "footnote" if item.tag == w + "footnoteReference" else "endnote"
            note_id = item.get(w + "id")
            if note_id is not None:
                refs.append({"kind": kind, "id": note_id, "text": notes[kind].get(note_id)})
    return refs


def table_contents(table, context, w):
    rows = []
    refs = []
    header_rows = 0
    for row_number, row in enumerate(table.findall(w + "tr"), 1):
        omitted_cells = (row.find(f"{w}trPr/{w}{name}") for name in ("gridBefore", "gridAfter"))
        if any(node is not None and node.get(w + "val", "0") != "0" for node in omitted_cells):
            raise ValueError("table rows omit grid cells")
        values = []
        header = row.find(f"{w}trPr/{w}tblHeader")
        if header is not None and header.get(w + "val") not in {"false", "0", "off"}:
            if row_number == header_rows + 1:
                header_rows += 1
        for cell_number, cell in enumerate(row.findall(w + "tc"), 1):
            values.append(" / ".join(text for p in cell.findall(w + "p") if (text := text_of(p, w))))
            for ref in references_of(cell, *context, w):
                refs.append({"row": row_number, "column": cell_number, **ref})
        rows.append(values)
    merged_tags = {w + "gridSpan", w + "vMerge", w + "hMerge"}
    wrapped = any(
        item.tag not in {w + "tblPr", w + "tblGrid", w + "tr"} for item in table
    ) or any(
        item.tag not in {w + "trPr", w + "tc", w + "tblPrEx"}
        for row in table.findall(w + "tr") for item in row
    ) or any(
        item.tag not in {w + "tcPr", w + "p"}
        for cell in table.iter(w + "tc") for item in cell
    )
    if wrapped or any(item.tag in merged_tags for item in table.iter()):
        raise ValueError("merged, nested, or wrapped table content")
    if not rows or not rows[0] or len({len(row) for row in rows}) != 1:
        raise ValueError("table rows do not form a rectangular grid")
    return {"rows": rows, "header_rows": header_rows, "references": refs}


def inventory(path):
    if path.suffix.casefold() != ".docx":
        raise ValueError("use a .docx file")
    if path.name.splitlines() != [path.name]:
        raise ValueError("the Word filename must be a single line")
    with zipfile.ZipFile(path) as package:
        document = read_part(package, "word/document.xml", required=True)
        w = word_namespace(document)
        body = document.find(w + "body")
        if body is None:
            raise ValueError("the main Word body is missing")
        styles_part = read_part(package, "word/styles.xml")
        relationships = read_part(package, "word/_rels/document.xml.rels")
        styles = {s.get(w + "styleId"): s for s in styles_part.findall(w + "style")} if styles_part is not None else {}
        links = {
            rel.get("Id"): rel.get("Target")
            for rel in relationships.findall(PACKAGE_RELATIONSHIPS + "Relationship")
            if rel.get("TargetMode") == "External"
            and rel.get("Type") in {ns + "/hyperlink" for ns in RELATIONSHIP_NAMESPACES}
        } if relationships is not None else {}
        notes = {}
        for kind in ("footnote", "endnote"):
            part = read_part(package, f"word/{kind}s.xml")
            notes[kind] = {
                node.get(w + "id"): " / ".join(
                    text for paragraph in node.findall(w + "p") if (text := text_of(paragraph, w))
                )
                for node in part.findall(w + kind)
            } if part is not None else {}

        sections = []
        blocks = []
        warnings = []
        for position, node in enumerate(body, 1):
            if node.tag == w + "p":
                text = text_of(node, w)
                refs = references_of(node, links, notes, w)
                if not text and not refs:
                    continue
                level = section_level(node, styles, w)
                record = {"block": position, "text": text, "references": refs}
                if level is None or not text:
                    blocks.append({"kind": "paragraph", **record, "section": sections.copy()})
                else:
                    while sections and sections[-1]["level"] >= level:
                        sections.pop()
                    sections.append({"block": position, "level": level, "text": text})
                    blocks.append({"kind": "heading", **record, "level": level, "section": sections.copy()})
            elif node.tag == w + "tbl":
                try:
                    table = table_contents(node, (links, notes), w)
                except ValueError as exc:
                    warnings.append(f"Block {position}: {exc}")
                    continue
                blocks.append({"kind": "table", "block": position, "section": sections.copy(), **table})
            elif node.tag != w + "sectPr":
                warnings.append(f"Block {position}: unsupported main-body block")

    return {"schema": 1, "document": path.name, "blocks": blocks, "warnings": warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path)
    args = parser.parse_args()
    try:
        result = inventory(args.docx)
    except (OSError, ValueError, ET.ParseError, RuntimeError, zipfile.BadZipFile) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
