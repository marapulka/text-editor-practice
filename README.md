# TextPad — учебный текстовый редактор

Учебный проект по теме «Текстовый редактор» в рамках производственной
практики. TextPad — простой кроссплатформенный редактор на Python и Tkinter
без внешних зависимостей: создание, открытие и сохранение текстовых файлов,
поиск и замена, работа с кодировками UTF-8/CP1251, экспорт в HTML.

Репозиторий: <https://github.com/marapulka/text-editor-practice>

## Возможности

- создание, открытие и сохранение текстовых файлов (`.txt`, `.md`, `.py`,
  `.json`, `.csv`, `.log`);
- поддержка кодировок UTF-8, UTF-8 с BOM и CP1251 с автоматическим
  определением при открытии;
- поиск и замена с учётом или без учёта регистра;
- отмена и повтор действий, вырезание, копирование, вставка;
- перенос по словам и изменение размера шрифта;
- статистика документа: строки, столбцы, символы, слова, кодировка;
- экспорт документа в HTML с экранированием спецсимволов;
- защита от потери данных: запрос сохранения при закрытии и открытии
  другого файла.

## Состав репозитория

| Путь | Назначение |
|---|---|
| `README.md` | Описание проекта и материалов практики |
| `docs/installation.md` | Инструкция по установке и запуску |
| `docs/analysis.md` | Анализ аналогов текстовых редакторов |
| `docs/test-cases.md` | Тест-кейсы и трассируемость |
| `docs/test-results.md` | Отчёт о результатах тестирования |
| `src/editor_core.py` | Ядро: файлы, кодировки, поиск, замена, статистика |
| `src/text_editor.py` | Графический интерфейс на Tkinter |
| `tests/` | Автотесты (`unittest`) |
| `scripts/run.cmd` | Запуск редактора |
| `scripts/run_tests.cmd` | Запуск автотестов |
| `examples/sample.txt` | Тестовый документ |
| `docs/screenshots/` | Скриншоты выполнения команд Git |
| `.gitignore` | Исключение временных файлов и секретов |

## Быстрый старт

Требования: Python 3.10+ с Tkinter, Git 2.40+ (для клонирования).

```powershell
git clone https://github.com/marapulka/text-editor-practice.git
cd text-editor-practice
python src\text_editor.py
python src\text_editor.py examples\sample.txt
```

Или на Windows:

```cmd
scripts\run.cmd
```

Подробная установка: [`docs/installation.md`](docs/installation.md).

## Горячие клавиши

| Действие | Клавиши |
|---|---|
| Новый / открыть / сохранить | `Ctrl+N` / `Ctrl+O` / `Ctrl+S` |
| Сохранить как | `Ctrl+Shift+S` |
| Отменить / повторить | `Ctrl+Z` / `Ctrl+Y` |
| Найти / заменить | `Ctrl+F` / `Ctrl+H` |
| Размер шрифта | `Ctrl++` / `Ctrl+-` |
| Выход | `Ctrl+Q` |

## Тестирование

```powershell
python -m unittest discover -s tests -v
# или
scripts\run_tests.cmd
```

Проверяются 24 теста: функциональные (TC-01 — TC-19) и граничные
(TC-20 — TC-24). Результаты: [`docs/test-results.md`](docs/test-results.md).

## Материалы практики

- [Инструкция по установке](docs/installation.md)
- [Анализ аналогов](docs/analysis.md)
- [Тест-кейсы](docs/test-cases.md)
- [Результаты тестирования](docs/test-results.md)
- [Скриншоты выполнения команд](docs/screenshots/)

## Работа с Git

Репозиторий инициализирован с веткой `main`; настроены локальные
`user.name` и `user.email`. История содержит содержательные коммиты,
изменения по экспорту в HTML выполнялись в ветке `feature/export-html`
и объединены с `main`.

```powershell
git log --oneline --graph --all
git status
git remote -v
git push -u origin main
```

Удалённый репозиторий: <https://github.com/marapulka/text-editor-practice>

### Скриншоты

| Рисунок | Файл |
|---|---|
| Проверка версии Git и настройка | `docs/screenshots/09-git-version.png` |
| История коммитов и граф веток | `docs/screenshots/10-git-log.png` |
| Статус репозитория | `docs/screenshots/11-git-status.png` |
| Отправка на GitHub и клонирование | `docs/screenshots/12-push-clone.png` |
| Результаты автотестов | `docs/screenshots/13-tests.png` |
| Публичный репозиторий на GitHub | `docs/screenshots/14-github.png` |
| Окно редактора TextPad | `docs/screenshots/15-app.png` |

## Автор

Студент: Кудинова Маргарита
Учебная группа: ИСПк-034
Учебный e-mail: `mkudinova-24@edu.ranepa.ru`
Руководитель практики: Мишуткина Полина Александровна

## Лицензия

Проект распространяется по лицензии MIT, см. [`LICENSE`](LICENSE).
