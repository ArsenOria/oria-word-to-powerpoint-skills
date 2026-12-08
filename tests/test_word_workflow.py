"""Contract checks for the Word extraction and slide outline commands."""

import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
EXTRACT = ROOT / "skills/word-source-inventory/scripts/inventory_docx.py"
OUTLINE = ROOT / "skills/word-slide-outline/scripts/build_slide_outline.py"
WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def load_script(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def command(script, path):
    return subprocess.run([sys.executable, "-B", str(script), str(path)], capture_output=True, check=False)


class WordWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.extract = load_script(EXTRACT)
        cls.formatter = load_script(OUTLINE)
        cls.sample = json.loads((EXAMPLES / "morning-delivery-inventory.json").read_text())

    def word_package(self, body, directory, footnotes=None):
        path = Path(directory) / "sample.docx"
        with zipfile.ZipFile(path, "w") as archive:
            document = f'<w:document xmlns:w="{WORD_NS}"><w:body>{body}</w:body></w:document>'
            archive.writestr("word/document.xml", document)
            if footnotes:
                archive.writestr("word/footnotes.xml", footnotes)
        return path

    def test_inventory_matches_native_example(self):
        result = command(EXTRACT, EXAMPLES / "morning-delivery.docx")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (EXAMPLES / "morning-delivery-inventory.json").read_bytes())

    def test_outline_matches_native_example(self):
        result = command(OUTLINE, EXAMPLES / "morning-delivery-inventory.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (EXAMPLES / "morning-delivery-outline.md").read_bytes())

    def test_headings_and_table_cells_are_traceable(self):
        blocks = self.sample["blocks"]
        heading_paths = [block["section"] for block in blocks if block["kind"] == "heading"]
        self.assertEqual([[part["level"] for part in path] for path in heading_paths], [[1], [1, 2], [1]])
        table = blocks[3]
        self.assertEqual(table["block"], 4)
        self.assertEqual(table["header_rows"], 1)
        self.assertEqual(table["rows"][2], ["Median late arrival (minutes)", "18", "9"])

    def test_reference_values_are_recorded(self):
        blocks = self.sample["blocks"]
        self.assertEqual(blocks[4]["references"][0]["id"], "1")
        self.assertIn("Synthetic dispatch log", blocks[4]["references"][0]["text"])
        self.assertEqual(blocks[7]["references"][0]["target"], "https://example.com/pilot-route-workbook")

    def test_corrupt_and_wrong_extension_word_fail_cleanly(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("bad.doc", "bad.docx"):
                path = Path(folder) / name
                path.write_bytes(b"bad")
                result = command(EXTRACT, path)
                self.assertEqual(result.returncode, 2)
                self.assertIn(b"Error:", result.stderr)
                self.assertNotIn(b"Traceback", result.stderr)

    def test_blank_paragraph_preserves_following_block_number(self):
        path = ROOT / "tests/word-source-inventory/evals/cases/plain-text/input.docx"
        result = self.extract.inventory(path)
        self.assertEqual([block["block"] for block in result["blocks"]], [2])
        output = self.formatter.outline(result)
        self.assertIn("## 1. Overview", output)
        self.assertIn(r"route \| confirm priority \*today\*", output)

    def test_irregular_word_table_warns_instead_of_guessing_columns(self):
        sources = (
            '<w:tbl><w:tr><w:tc><w:p/></w:tc></w:tr>'
            '<w:tr><w:tc><w:p/></w:tc><w:tc><w:p/></w:tc></w:tr></w:tbl>',
            '<w:tbl><w:tr><w:trPr><w:gridBefore w:val="1"/></w:trPr><w:tc><w:p/></w:tc></w:tr></w:tbl>',
        )
        with tempfile.TemporaryDirectory() as folder:
            for source, message in zip(sources, ("rectangular grid", "omit grid cells")):
                path = self.word_package(source + "<w:p><w:r><w:t>Next</w:t></w:r></w:p>", folder)
                data = self.extract.inventory(path)
                self.assertIn(message, data["warnings"][0])
                self.assertEqual(data["blocks"][0]["block"], 2)

    def test_multiple_paragraphs_in_a_footnote_keep_their_boundary(self):
        footnotes = (f'<w:footnotes xmlns:w="{WORD_NS}"><w:footnote w:id="1">'
                     '<w:p><w:r><w:t>First</w:t></w:r></w:p>'
                     '<w:p><w:r><w:t>Second</w:t></w:r></w:p>'
                     '</w:footnote></w:footnotes>')
        body = '<w:p><w:r><w:t>Figure</w:t><w:footnoteReference w:id="1"/></w:r></w:p>'
        with tempfile.TemporaryDirectory() as folder:
            path = self.word_package(body, folder, footnotes)
            reference = self.extract.inventory(path)["blocks"][0]["references"][0]
            self.assertEqual(reference["text"], "First / Second")

    def test_outline_rejects_bad_schema_and_non_object(self):
        for value in (None, [], {"schema": True}):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "schema 1"):
                self.formatter.outline(value)

    def test_outline_rejects_non_rectangular_tables(self):
        invalid = copy.deepcopy(self.sample)
        invalid["blocks"][3]["rows"][1].pop()
        with self.assertRaisesRegex(ValueError, "equal width"):
            self.formatter.outline(invalid)

    def test_outline_rejects_missing_reference_fields(self):
        for block, field, message in ((7, "target", "link target"), (4, "text", "note text")):
            invalid = copy.deepcopy(self.sample)
            invalid["blocks"][block]["references"][0].pop(field)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                self.formatter.outline(invalid)

    def test_outline_rejects_table_coordinates_on_a_paragraph(self):
        invalid = copy.deepcopy(self.sample)
        invalid["blocks"][4]["references"][0]["row"] = 1
        with self.assertRaisesRegex(ValueError, "table coordinates"):
            self.formatter.outline(invalid)

    def test_outline_rejects_line_separators_in_a_cell(self):
        for extra in ("\n", "\u2028", "\r"):
            invalid = copy.deepcopy(self.sample)
            invalid["blocks"][3]["rows"][1][1] += extra
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, "single-line"):
                self.formatter.outline(invalid)

    def test_outline_reports_empty_source_and_coverage_warning(self):
        output = self.formatter.outline(
            {"schema": 1, "document": "empty.docx", "blocks": [], "warnings": ["Block 1: skipped content"]}
        )
        self.assertIn("No supported source blocks were found.", output)
        self.assertIn("Block 1: skipped content", output)
