# Результаты тестирования TextPad

## 1. Условия проведения

| Параметр | Значение |
|---|---|
| Дата | 10.12.2026 |
| ОС | Windows 11 Pro |
| Python | 3.15.2 |
| Tkinter | 9.0 |
| Git | 2.56.1.windows.2 |
| Ветка | `feature/export-html` |
| Команда | `python -m unittest discover -s tests -v` |

## 2. Сводка

| Группа | Количество | Пройдено | Не пройдено |
|---|---|---|---|
| Функциональные (TC-01 — TC-19) | 19 | 19 | 0 |
| Граничные (TC-20 — TC-24) | 5 | 5 | 0 |
| **Итого** | **24** | **24** | **0** |

Полный прогон занимает менее 0,1 секунды. Внешние зависимости отсутствуют.

## 3. Результат прогона

```text
test_export_empty_document ... ok
test_export_html_escapes_markup ... ok
test_export_html_keeps_cyrillic_and_state ... ok
test_export_html_overwrites_existing_file ... ok
test_replace_special_characters_literally ... ok
test_display_name ... ok
test_new_document ... ok
test_save_sets_path_and_clears_modified ... ok
test_save_without_path_raises ... ok
test_load_cp1251_fallback ... ok
test_load_missing_file_raises ... ok
test_load_utf8_with_bom ... ok
test_save_and_load_utf8 ... ok
test_find_all_case_insensitive ... ok
test_find_all_case_sensitive ... ok
test_find_empty_needle ... ok
test_replace_all_case_insensitive ... ok
test_replace_all_case_sensitive ... ok
test_replace_without_matches ... ok
test_char_count ... ok
test_line_col ... ok
test_line_col_is_clamped ... ok
test_line_count ... ok
test_word_count ... ok

----------------------------------------------------------------------
Ran 24 tests in 0.035s

OK
```

Скриншот прогона: `docs/screenshots/13-tests.png`.

## 4. Ручная проверка GUI

| Проверка | Результат |
|---|---|
| Запуск `scripts\run.cmd` | окно открывается, документ пуст |
| Ввод и редактирование текста | счётчики обновляются, заголовок показывает `*` |
| Сохранение и открытие файла | текст и кодировка сохраняются |
| Поиск и замена | вхождения находятся, замена выполняется |
| Экспорт в HTML | файл создаётся, кириллица и спецсимволы корректны |

## 5. Обнаруженные дефекты

| ID | Описание | Критичность | Статус |
|---|---|---|---|
| — | Дефектов не выявлено | — | — |

Ограничения прототипа: нет подсветки синтаксиса, регулярных выражений и
плагинов; поддерживаются UTF-8 и CP1251. Эти ограничения зафиксированы
в анализе аналогов и не являются дефектами.

## 6. Выводы

1. Функциональность ядра соответствует тест-кейсам TC-01 — TC-24.
2. Граничные случаи (пустой документ, спецсимволы HTML, перезапись файла,
   литеральная замена точки) обрабатываются корректно.
3. GUI запускается на чистом Python с Tkinter без установки пакетов.
4. Результаты воспроизводимы на любой машине с Python 3.10+.
