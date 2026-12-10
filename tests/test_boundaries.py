"""Граничные тесты TextPad (ветка feature/export-html)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from editor_core import Document  # noqa: E402


class TestExportAndBoundaries(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_export_html_escapes_markup(self) -> None:
        doc = Document(text='<b>Привет & "мир"</b>')
        path = doc.export_html(self.tmp / "out.html", title="Отчёт <1>")
        page = path.read_text(encoding="utf-8")

        self.assertIn("&lt;b&gt;", page)
        self.assertIn("&amp;", page)
        self.assertIn("&quot;", page)
        self.assertIn("&lt;1&gt;", page)
        self.assertIn("<pre>", page)
        self.assertNotIn("<b>Привет", page)

    def test_export_html_keeps_cyrillic_and_state(self) -> None:
        doc = Document(text="Привет, мир!")
        path = doc.export_html(self.tmp / "документ.html")
        page = path.read_text(encoding="utf-8")

        self.assertIn("Привет, мир!", page)
        self.assertIn('charset="utf-8"', page)
        self.assertEqual(doc.text, "Привет, мир!")
        self.assertFalse(doc.modified)

    def test_export_html_overwrites_existing_file(self) -> None:
        path = self.tmp / "out.html"
        path.write_text("старый файл", encoding="utf-8")

        doc = Document(text="новый текст")
        doc.export_html(path)

        self.assertNotIn("старый файл", path.read_text(encoding="utf-8"))

    def test_export_empty_document(self) -> None:
        path = Document().export_html(self.tmp / "empty.html")
        page = path.read_text(encoding="utf-8")

        self.assertIn("<pre></pre>", page)
        self.assertIn("Безымянный", page)

    def test_replace_special_characters_literally(self) -> None:
        doc = Document(text="1.5 + 2.0")
        count = doc.replace_all(".", "!")

        self.assertEqual(count, 2)
        self.assertEqual(doc.text, "1!5 + 2!0")


if __name__ == "__main__":
    unittest.main()
