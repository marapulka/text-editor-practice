#!/usr/bin/env python3
"""TextPad — учебный текстовый редактор на Tkinter."""

from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

try:  # запуск как модуль и как скрипт
    from .editor_core import Document, DocumentError
except ImportError:  # pragma: no cover
    from editor_core import Document, DocumentError

APP_NAME = "TextPad"
FONT_FAMILY = "Consolas"
BASE_FONT_SIZE = 14
FILE_TYPES = [
    ("Текстовые файлы", "*.txt *.md *.py *.json *.csv *.log"),
    ("Все файлы", "*.*"),
]


class FindReplaceDialog(tk.Toplevel):
    """Небольшое окно поиска и замены."""

    def __init__(self, app: "TextPadApp") -> None:
        super().__init__(app.root)
        self.app = app
        self.title("Поиск и замена")
        self.transient(app.root)
        self.resizable(False, False)
        self.find_var = tk.StringVar()
        self.replace_var = tk.StringVar()
        self.case_var = tk.BooleanVar(value=True)
        self._build()
        self.grab_set()
        self.find_entry.focus_set()
        self.protocol("WM_DELETE_WINDOW", self.close)

    def _build(self) -> None:
        frame = ttk.Frame(self, padding=12)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, text="Найти:").grid(row=0, column=0, sticky="w", pady=4)
        self.find_entry = ttk.Entry(frame, textvariable=self.find_var, width=42)
        self.find_entry.grid(row=0, column=1, columnspan=2, sticky="ew", pady=4)

        ttk.Label(frame, text="Заменить на:").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.replace_var, width=42).grid(
            row=1, column=1, columnspan=2, sticky="ew", pady=4
        )

        ttk.Checkbutton(frame, text="С учётом регистра", variable=self.case_var).grid(
            row=2, column=1, sticky="w", pady=6
        )

        buttons = ttk.Frame(frame)
        buttons.grid(row=3, column=0, columnspan=3, sticky="e", pady=(8, 0))
        ttk.Button(buttons, text="Найти далее", command=self.find_next).pack(side="left", padx=4)
        ttk.Button(buttons, text="Заменить всё", command=self.replace_all).pack(side="left", padx=4)
        ttk.Button(buttons, text="Закрыть", command=self.close).pack(side="left", padx=4)

    def find_next(self) -> None:
        needle = self.find_var.get()
        if not needle:
            return
        nocase = not self.case_var.get()
        editor = self.app.text
        start = editor.index("insert")
        position = editor.search(needle, start, stopindex="end", nocase=nocase)
        if not position:
            position = editor.search(needle, "1.0", stopindex=start, nocase=nocase)
        if not position:
            messagebox.showinfo(APP_NAME, "Вхождение не найдено.", parent=self)
            return

        end = f"{position}+{len(needle)}c"
        editor.tag_remove("sel", "1.0", "end")
        editor.tag_add("sel", position, end)
        editor.mark_set("insert", end)
        editor.see(position)
        editor.focus_set()

    def replace_all(self) -> None:
        needle = self.find_var.get()
        if not needle:
            return
        self.app._sync_document()
        count = self.app.document.replace_all(
            needle,
            self.replace_var.get(),
            case_sensitive=self.case_var.get(),
        )
        if count:
            self.app._set_text(self.app.document.text)
            self.app.document.modified = True
            self.app._refresh_all()
        messagebox.showinfo(APP_NAME, f"Заменено вхождений: {count}", parent=self)

    def close(self) -> None:
        self.grab_release()
        self.destroy()


class TextPadApp:
    """Главное окно приложения."""

    def __init__(self, root: tk.Tk | None = None) -> None:
        self.root = root or tk.Tk()
        self.root.title(APP_NAME)
        self.root.geometry("960x640")
        self.root.minsize(640, 400)

        self.document = Document()
        self.font_size = BASE_FONT_SIZE
        self.wrap_mode = "word"
        self._suppress_modified = False
        self._find_window: FindReplaceDialog | None = None

        self._build_menu()
        self._build_editor()
        self._build_status_bar()
        self._bind_shortcuts()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._refresh_all()

    # ------------------------------------------------------------------
    # Интерфейс
    # ------------------------------------------------------------------
    def _build_menu(self) -> None:
        menubar = tk.Menu(self.root)
        self.root.configure(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Новый", accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label="Открыть…", accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_separator()
        file_menu.add_command(label="Сохранить", accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(
            label="Сохранить как…", accelerator="Ctrl+Shift+S", command=self.save_as
        )
        file_menu.add_command(
            label="Экспорт в HTML…", accelerator="Ctrl+E", command=self.export_html
        )
        file_menu.add_separator()
        file_menu.add_command(label="Выход", accelerator="Ctrl+Q", command=self.on_close)
        menubar.add_cascade(label="Файл", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Отменить", accelerator="Ctrl+Z", command=self._undo)
        edit_menu.add_command(label="Повторить", accelerator="Ctrl+Y", command=self._redo)
        edit_menu.add_separator()
        edit_menu.add_command(label="Вырезать", accelerator="Ctrl+X", command=self._cut)
        edit_menu.add_command(label="Копировать", accelerator="Ctrl+C", command=self._copy)
        edit_menu.add_command(label="Вставить", accelerator="Ctrl+V", command=self._paste)
        edit_menu.add_separator()
        edit_menu.add_command(label="Найти…", accelerator="Ctrl+F", command=self.show_find_dialog)
        edit_menu.add_command(
            label="Заменить…", accelerator="Ctrl+H", command=self.show_replace_dialog
        )
        menubar.add_cascade(label="Правка", menu=edit_menu)

        view_menu = tk.Menu(menubar, tearoff=0)
        self.wrap_var = tk.BooleanVar(value=True)
        view_menu.add_checkbutton(
            label="Перенос по словам",
            variable=self.wrap_var,
            command=self._toggle_wrap,
        )
        view_menu.add_command(
            label="Увеличить шрифт",
            accelerator="Ctrl++",
            command=lambda: self._change_font(1),
        )
        view_menu.add_command(
            label="Уменьшить шрифт",
            accelerator="Ctrl+-",
            command=lambda: self._change_font(-1),
        )
        menubar.add_cascade(label="Вид", menu=view_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self.show_about)
        menubar.add_cascade(label="Справка", menu=help_menu)

    def _build_editor(self) -> None:
        container = ttk.Frame(self.root)
        container.pack(fill="both", expand=True)

        self.text = tk.Text(
            container,
            undo=True,
            wrap=self.wrap_mode,
            font=(FONT_FAMILY, self.font_size),
            padx=10,
            pady=8,
            insertwidth=2,
        )
        scroll = ttk.Scrollbar(container, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)

        self.text.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<KeyRelease>", lambda _event: self._refresh_status())
        self.text.bind("<ButtonRelease-1>", lambda _event: self._refresh_status())

    def _build_status_bar(self) -> None:
        bar = ttk.Frame(self.root, padding=(10, 4))
        bar.pack(fill="x", side="bottom")
        self.position_var = tk.StringVar(value="Строка 1, столбец 1")
        self.stats_var = tk.StringVar(value="Символов: 0 | Слов: 0")
        self.encoding_var = tk.StringVar(value="Кодировка: UTF-8")

        ttk.Label(bar, textvariable=self.position_var).pack(side="left")
        ttk.Label(bar, textvariable=self.stats_var).pack(side="left", padx=24)
        ttk.Label(bar, textvariable=self.encoding_var).pack(side="right")

    def _bind_shortcuts(self) -> None:
        bindings = {
            "<Control-n>": self.new_file,
            "<Control-o>": self.open_file,
            "<Control-s>": self.save_file,
            "<Control-Shift-S>": self.save_as,
            "<Control-e>": self.export_html,
            "<Control-f>": self.show_find_dialog,
            "<Control-h>": self.show_replace_dialog,
            "<Control-q>": self.on_close,
            "<Control-plus>": lambda: self._change_font(1),
            "<Control-equal>": lambda: self._change_font(1),
            "<Control-minus>": lambda: self._change_font(-1),
        }
        for sequence, action in bindings.items():
            self.root.bind_all(sequence, lambda _event, act=action: self._shortcut(act))

    @staticmethod
    def _shortcut(action) -> str:
        action()
        return "break"

    # ------------------------------------------------------------------
    # Состояние документа
    # ------------------------------------------------------------------
    def _sync_document(self) -> None:
        self.document.text = self.text.get("1.0", "end-1c")

    def _set_text(self, value: str) -> None:
        self._suppress_modified = True
        self.text.delete("1.0", "end")
        if value:
            self.text.insert("1.0", value)
        self.text.edit_reset()
        self.text.edit_modified(False)
        self.text.update_idletasks()
        self.text.mark_set("insert", "1.0")
        self.text.see("1.0")
        self._suppress_modified = False

    def _on_modified(self, _event=None) -> None:
        if self._suppress_modified:
            self.text.edit_modified(False)
            return
        if self.text.edit_modified():
            self.document.modified = True
            self._refresh_title()
            self._refresh_status()
        self.text.edit_modified(False)

    def _refresh_title(self) -> None:
        star = " *" if self.document.modified else ""
        self.root.title(f"{self.document.display_name}{star} — {APP_NAME}")

    def _refresh_status(self) -> None:
        self._sync_document()
        line, column = self.text.index("insert").split(".")
        self.position_var.set(f"Строка {line}, столбец {int(column) + 1}")
        self.stats_var.set(
            f"Символов: {self.document.char_count()} | Слов: {self.document.word_count()}"
        )
        encoding = self.document.encoding.upper().replace("-SIG", "")
        self.encoding_var.set(f"Кодировка: {encoding}")

    def _refresh_all(self) -> None:
        self._refresh_title()
        self._refresh_status()

    def _confirm_save(self) -> bool:
        if not self.document.modified:
            return True
        answer = messagebox.askyesnocancel(
            APP_NAME,
            "Документ изменён. Сохранить изменения перед продолжением?",
        )
        if answer is None:
            return False
        if answer:
            return self.save_file()
        return True

    # ------------------------------------------------------------------
    # Файловые операции
    # ------------------------------------------------------------------
    def new_file(self) -> None:
        if not self._confirm_save():
            return
        self.document.new()
        self._set_text("")
        self._refresh_all()

    def open_file(self) -> None:
        if not self._confirm_save():
            return
        filename = filedialog.askopenfilename(
            parent=self.root,
            title="Открыть файл",
            filetypes=FILE_TYPES,
        )
        if filename:
            self.open_path(filename)

    def open_path(self, path: str | Path) -> None:
        """Открыть конкретный файл без диалога выбора."""
        try:
            self.document.load(path)
        except DocumentError as exc:
            messagebox.showerror(APP_NAME, str(exc), parent=self.root)
            return

        self._set_text(self.document.text)
        self.document.modified = False
        self._refresh_all()

    def save_file(self) -> bool:
        if self.document.path is None:
            return self.save_as()
        self._sync_document()
        try:
            self.document.save()
        except DocumentError as exc:
            messagebox.showerror(APP_NAME, str(exc), parent=self.root)
            return False
        self._refresh_all()
        return True

    def save_as(self) -> bool:
        filename = filedialog.asksaveasfilename(
            parent=self.root,
            title="Сохранить файл как",
            defaultextension=".txt",
            filetypes=FILE_TYPES,
        )
        if not filename:
            return False
        self._sync_document()
        try:
            self.document.save(filename)
        except DocumentError as exc:
            messagebox.showerror(APP_NAME, str(exc), parent=self.root)
            return False
        self._refresh_all()
        return True

    def export_html(self) -> None:
        self._sync_document()
        filename = filedialog.asksaveasfilename(
            parent=self.root,
            title="Экспорт в HTML",
            defaultextension=".html",
            filetypes=[("HTML-файлы", "*.html"), ("Все файлы", "*.*")],
        )
        if not filename:
            return
        try:
            target = self.document.export_html(filename)
        except DocumentError as exc:
            messagebox.showerror(APP_NAME, str(exc), parent=self.root)
            return
        messagebox.showinfo(
            APP_NAME,
            f"Документ экспортирован:\n{target}",
            parent=self.root,
        )

    def on_close(self) -> None:
        if self._confirm_save():
            self.root.destroy()

    # ------------------------------------------------------------------
    # Правка
    # ------------------------------------------------------------------
    def _undo(self) -> None:
        try:
            self.text.edit_undo()
        except tk.TclError:
            pass

    def _redo(self) -> None:
        try:
            self.text.edit_redo()
        except tk.TclError:
            pass

    def _cut(self) -> None:
        self.text.event_generate("<<Cut>>")

    def _copy(self) -> None:
        self.text.event_generate("<<Copy>>")

    def _paste(self) -> None:
        self.text.event_generate("<<Paste>>")

    def show_find_dialog(self) -> None:
        self._show_search_window(replace=False)

    def show_replace_dialog(self) -> None:
        self._show_search_window(replace=True)

    def _show_search_window(self, replace: bool) -> None:
        if self._find_window is not None and self._find_window.winfo_exists():
            self._find_window.lift()
            self._find_window.focus_set()
            return
        self._find_window = FindReplaceDialog(self)
        if replace:
            self._find_window.replace_var.set("")

    # ------------------------------------------------------------------
    # Вид и справка
    # ------------------------------------------------------------------
    def _toggle_wrap(self) -> None:
        self.wrap_mode = "word" if self.wrap_var.get() else "none"
        self.text.configure(wrap=self.wrap_mode)

    def _change_font(self, delta: int) -> None:
        self.font_size = max(8, min(48, self.font_size + delta))
        self.text.configure(font=(FONT_FAMILY, self.font_size))

    def show_about(self) -> None:
        messagebox.showinfo(
            APP_NAME,
            "TextPad — учебный текстовый редактор.\n\n"
            "Python + Tkinter, без внешних зависимостей.\n"
            "Практика, группа ИСПк-034.",
            parent=self.root,
        )

    def run(self) -> None:
        self.root.mainloop()


def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    app = TextPadApp()
    if args:
        app.open_path(args[0])
    app.run()


if __name__ == "__main__":
    main()
