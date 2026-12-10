#!/usr/bin/env python3
"""Ядро TextPad: работа с текстовым документом независимо от GUI.

Модуль не зависит от tkinter и может тестироваться отдельно.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ENCODING = "utf-8"
FALLBACK_ENCODINGS = ("utf-8", "cp1251")
WORD_RE = re.compile(r"\w+", re.UNICODE)


class DocumentError(Exception):
    """Ошибка чтения или записи документа."""


@dataclass
class Document:
    """Текстовый документ и операции над ним."""

    text: str = ""
    path: Path | None = None
    encoding: str = DEFAULT_ENCODING
    modified: bool = False

    @property
    def display_name(self) -> str:
        return self.path.name if self.path else "Безымянный"

    def new(self) -> None:
        """Сбросить документ в пустое состояние."""
        self.text = ""
        self.path = None
        self.encoding = DEFAULT_ENCODING
        self.modified = False

    def load(self, path: str | Path, encoding: str | None = None) -> str:
        """Прочитать файл, автоматически определив кодировку при необходимости."""
        target = Path(path).expanduser()
        try:
            raw = target.read_bytes()
        except OSError as exc:
            raise DocumentError(f"Не удалось открыть файл: {target}") from exc

        if encoding:
            candidates = [encoding]
        elif raw.startswith(b"\xef\xbb\xbf"):
            candidates = ["utf-8-sig", "cp1251"]
        else:
            candidates = list(FALLBACK_ENCODINGS)

        last_error: Exception | None = None
        for candidate in candidates:
            try:
                decoded = raw.decode(candidate)
            except (UnicodeDecodeError, LookupError) as exc:
                last_error = exc
                continue

            self.text = decoded.replace("\r\n", "\n").replace("\r", "\n")
            self.path = target
            self.encoding = candidate
            self.modified = False
            return self.text

        raise DocumentError(
            f"Не удалось определить кодировку файла: {target}"
        ) from last_error

    def save(self, path: str | Path | None = None, encoding: str | None = None) -> Path:
        """Сохранить документ. Если путь не задан, используется текущий."""
        target = Path(path).expanduser() if path else self.path
        if target is None:
            raise DocumentError("Не задан путь для сохранения файла.")

        selected_encoding = encoding or self.encoding or DEFAULT_ENCODING
        try:
            target.write_text(self.text, encoding=selected_encoding)
        except (OSError, UnicodeEncodeError) as exc:
            raise DocumentError(f"Не удалось сохранить файл: {target}") from exc

        self.path = target
        self.encoding = selected_encoding
        self.modified = False
        return target

    def char_count(self, include_spaces: bool = True) -> int:
        if include_spaces:
            return len(self.text)
        return len(re.sub(r"\s", "", self.text))

    def word_count(self) -> int:
        return len(WORD_RE.findall(self.text))

    def line_count(self) -> int:
        return self.text.count("\n") + 1

    def line_col(self, index: int) -> tuple[int, int]:
        """Вернуть номер строки и столбца (1-based) для смещения в тексте."""
        position = max(0, min(index, len(self.text)))
        line = self.text.count("\n", 0, position) + 1
        last_newline = self.text.rfind("\n", 0, position)
        column = position - last_newline
        return line, column

    def find_all(self, needle: str, case_sensitive: bool = True) -> list[tuple[int, int]]:
        """Найти все вхождения подстроки, вернуть пары (начало, конец)."""
        if not needle:
            return []
        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(re.escape(needle), flags)
        return [match.span() for match in pattern.finditer(self.text)]

    def replace_all(
        self,
        needle: str,
        replacement: str,
        case_sensitive: bool = True,
    ) -> int:
        """Заменить все вхождения подстроки. Вернуть количество замен."""
        if not needle:
            return 0
        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(re.escape(needle), flags)
        self.text, count = pattern.subn(lambda _match: replacement, self.text)
        if count:
            self.modified = True
        return count

    def export_html(
        self,
        path: str | Path,
        title: str | None = None,
        encoding: str = "utf-8",
    ) -> Path:
        """Экспортировать текст в автономный HTML-файл."""
        target = Path(path).expanduser()
        page_title = html.escape(title or self.display_name)
        body = html.escape(self.text)
        page = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>{page_title}</title>
<style>
body {{ margin: 0; padding: 24px; background: #f2f2f2; }}
pre {{
    margin: 0;
    padding: 20px;
    background: #ffffff;
    border: 1px solid #d0d0d0;
    border-radius: 8px;
    font-family: Consolas, "Courier New", monospace;
    font-size: 14px;
    line-height: 1.5;
    white-space: pre-wrap;
}}
</style>
</head>
<body>
<pre>{body}</pre>
</body>
</html>
"""
        try:
            target.write_text(page, encoding=encoding)
        except (OSError, UnicodeEncodeError) as exc:
            raise DocumentError(
                f"Не удалось экспортировать файл: {target}"
            ) from exc
        return target
