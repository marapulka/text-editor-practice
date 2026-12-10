"""Автотесты ядра TextPad."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from editor_core import Document, DocumentError  # noqa: E402


class DocumentTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()


class TestDocumentState(DocumentTestCase):
    def test_new_document(self) -> None:
        doc = Document(text="что-то", path=self.tmp / "x.txt", modified=True)
        doc.new()
        self.assertEqual(doc.text, "")
        self.assertIsNone(doc.path)
        self.assertFalse(doc.modified)
        self.assertEqual(doc.encoding, "utf-8")

    def test_display_name(self) -> None:
        self.assertEqual(Document().display_name, "Безымянный")
        self.assertEqual(Document(path=Path("письмо.txt")).display_name, "письмо.txt")

    def test_save_sets_path_and_clears_modified(self) -> None:
        doc = Document(text="текст", modified=True)
        target = doc.save(self.tmp / "note.txt")
        self.assertEqual(target, self.tmp / "note.txt")
        self.assertEqual(doc.path, target)
        self.assertFalse(doc.modified)

    def test_save_without_path_raises(self) -> None:
        with self.assertRaises(DocumentError):
            Document(text="текст").save()


class TestFileOperations(DocumentTestCase):
    def test_save_and_load_utf8(self) -> None:
        source = Document(text="Привет\nмир")
        path = source.save(self.tmp / "utf8.txt")

        loaded = Document()
        text = loaded.load(path)
        self.assertEqual(text, "Привет\nмир")
        self.assertEqual(loaded.encoding, "utf-8")
        self.assertEqual(loaded.path, path)
        self.assertFalse(loaded.modified)

    def test_load_cp1251_fallback(self) -> None:
        path = self.tmp / "cp1251.txt"
        path.write_bytes("Привет, мир!".encode("cp1251"))

        loaded = Document()
        loaded.load(path)
        self.assertEqual(loaded.text, "Привет, мир!")
        self.assertEqual(loaded.encoding, "cp1251")

    def test_load_utf8_with_bom(self) -> None:
        path = self.tmp / "bom.txt"
        path.write_bytes(b"\xef\xbb\xbf" + "Документ".encode("utf-8"))

        loaded = Document()
        loaded.load(path)
        self.assertEqual(loaded.text, "Документ")
        self.assertEqual(loaded.encoding, "utf-8-sig")

    def test_load_missing_file_raises(self) -> None:
        with self.assertRaises(DocumentError):
            Document().load(self.tmp / "missing.txt")


class TestStatistics(DocumentTestCase):
    def test_word_count(self) -> None:
        doc = Document(text="Hello, world! Привет, мир! 123")
        self.assertEqual(doc.word_count(), 5)

    def test_char_count(self) -> None:
        doc = Document(text="a b\nc")
        self.assertEqual(doc.char_count(), 5)
        self.assertEqual(doc.char_count(include_spaces=False), 3)

    def test_line_count(self) -> None:
        self.assertEqual(Document(text="").line_count(), 1)
        self.assertEqual(Document(text="одна строка").line_count(), 1)
        self.assertEqual(Document(text="a\nb").line_count(), 2)
        self.assertEqual(Document(text="a\n").line_count(), 2)

    def test_line_col(self) -> None:
        doc = Document(text="abc\ndef\nghi")
        self.assertEqual(doc.line_col(0), (1, 1))
        self.assertEqual(doc.line_col(4), (2, 1))
        self.assertEqual(doc.line_col(5), (2, 2))

    def test_line_col_is_clamped(self) -> None:
        doc = Document(text="abc")
        self.assertEqual(doc.line_col(-10), (1, 1))
        self.assertEqual(doc.line_col(100), (1, 4))


class TestSearchAndReplace(DocumentTestCase):
    def test_find_all_case_sensitive(self) -> None:
        doc = Document(text="Тест тест TEST")
        self.assertEqual(doc.find_all("тест"), [(5, 9)])

    def test_find_all_case_insensitive(self) -> None:
        doc = Document(text="Тест тест TEST")
        self.assertEqual(doc.find_all("тест", case_sensitive=False), [(0, 4), (5, 9)])

    def test_find_empty_needle(self) -> None:
        self.assertEqual(Document(text="текст").find_all(""), [])

    def test_replace_all_case_sensitive(self) -> None:
        doc = Document(text="кот кот Кот")
        count = doc.replace_all("кот", "пёс")
        self.assertEqual(count, 2)
        self.assertEqual(doc.text, "пёс пёс Кот")
        self.assertTrue(doc.modified)

    def test_replace_all_case_insensitive(self) -> None:
        doc = Document(text="кот кот Кот")
        count = doc.replace_all("кот", "пёс", case_sensitive=False)
        self.assertEqual(count, 3)
        self.assertEqual(doc.text, "пёс пёс пёс")

    def test_replace_without_matches(self) -> None:
        doc = Document(text="кот")
        count = doc.replace_all("слон", "жираф")
        self.assertEqual(count, 0)
        self.assertEqual(doc.text, "кот")
        self.assertFalse(doc.modified)


if __name__ == "__main__":
    unittest.main()
