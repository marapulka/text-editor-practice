# Инструкция по установке и запуску TextPad

Документ описывает установку Git и Python, получение проекта, запуск
текстового редактора и автотестов. Проверено на Windows 11 Pro.

## 1. Требования

| Компонент | Минимальная версия | Назначение |
|---|---|---|
| ОС | Windows 10/11, Linux, macOS | Рабочая среда |
| Git | 2.40+ | Контроль версий |
| Python | 3.10+ | Запуск приложения и тестов |
| Tkinter | входит в Python | Графический интерфейс |

Внешние библиотеки не требуются: используются только стандартная библиотека
Python и Tkinter.

## 2. Установка Git

1. Открыть <https://git-scm.com/downloads>.
2. Скачать установщик для своей ОС и запустить его.
3. Оставить стандартные настройки (ветка по умолчанию — `main`).
4. Проверить установку в новом терминале:

```powershell
git --version
```

Ожидаемый вывод:

```text
git version 2.56.1.windows.2
```

## 3. Установка Python и Tkinter

1. Открыть <https://www.python.org/downloads/>.
2. Скачать Python 3.10 или новее.
3. При установке включить **Add python.exe to PATH** и компонент
   **tcl/tk and IDLE** (в стандартном установщике Windows он включён).
4. Проверить версии:

```powershell
python --version
python -c "import tkinter; print('Tkinter', tkinter.TkVersion)"
```

Ожидаемый вывод:

```text
Python 3.15.2
Tkinter 9.0
```

Если Tkinter не найден:

- Windows: переустановить Python, включив компонент tcl/tk;
- Debian/Ubuntu: `sudo apt install python3-tk`;
- Fedora: `sudo dnf install python3-tkinter`.

## 4. Получение проекта

```powershell
git clone https://github.com/marapulka/text-editor-practice.git
cd text-editor-practice
git status
```

Если проект передаётся архивом, распаковать его (внутри должна быть папка
`.git`) и перейти в каталог проекта.

## 5. Настройка Git (локально)

На общем учебном компьютере настройки применяются только к репозиторию:

```powershell
git config user.name "Кудинова Маргарита"
git config user.email "mkudinova-24@edu.ranepa.ru"
git config --local --list
```

## 6. Запуск редактора

Windows:

```cmd
scripts\run.cmd
```

Или напрямую:

```powershell
python src\text_editor.py
```

Linux/macOS:

```bash
python3 src/text_editor.py
```

После запуска открывается окно TextPad с пустым документом.

Можно сразу открыть нужный файл:

```powershell
python src\text_editor.py examples\sample.txt
```

## 7. Первые операции

1. **Создать документ** — ввести текст в рабочей области.
2. **Изменить документ** — использовать поиск/замену (`Ctrl+F`, `Ctrl+H`),
   отмену (`Ctrl+Z`), перенос по словам.
3. **Сохранить документ** — `Ctrl+S`, выбрать файл с расширением `.txt`.
4. **Экспортировать в HTML** — меню «Файл → Экспорт в HTML…».

Пример тестового файла находится в `examples/sample.txt`.

## 8. Запуск автотестов

```cmd
scripts\run_tests.cmd
```

Или:

```powershell
python -m unittest discover -s tests -v
```

Ожидаемый результат: все тесты пройдены (`OK`).

## 9. Горячие клавиши

| Действие | Клавиши |
|---|---|
| Новый документ | `Ctrl+N` |
| Открыть | `Ctrl+O` |
| Сохранить | `Ctrl+S` |
| Сохранить как | `Ctrl+Shift+S` |
| Отменить / повторить | `Ctrl+Z` / `Ctrl+Y` |
| Найти / заменить | `Ctrl+F` / `Ctrl+H` |
| Увеличить / уменьшить шрифт | `Ctrl++` / `Ctrl+-` |
| Выход | `Ctrl+Q` |

## 10. Частые проблемы

| Проблема | Решение |
|---|---|
| `git: command not found` | Перезапустить терминал, проверить `PATH` |
| `python: command not found` | Установить Python с опцией Add to PATH |
| `No module named tkinter` | Установить пакет Tkinter для своей ОС |
| Кириллица отображается некорректно | Файл сохранён в неизвестной кодировке; открыть как UTF-8/CP1251 |
| При сохранении появляется ошибка кодировки | В тексте есть символы, отсутствующие в CP1251; сохранить как UTF-8 |
| `fatal: not a git repository` | Перейти в каталог, где находится папка `.git` |
| Ошибка прав при `git push` | Проверить доступ и токен/SSH-ключ GitHub |
