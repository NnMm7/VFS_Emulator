# VFS Emulator

Эмулятор оболочки UNIX-подобной ОС с GUI (Tkinter).

## Общее описание

Этап 1: REPL-прототип с парсером кавычек, командами-заглушками `ls`,
`cd`, командой `exit` и обработкой ошибок.

Этап 2: конфигурация через параметры командной строки:
- `--vfs-path` — путь к физическому расположению VFS (используется на
  этапе 3);
- `--startup-script` — путь к стартовому скрипту;
- `--debug` — отладочный вывод всех параметров при запуске.

Стартовый скрипт выполняется последовательно; ошибочные строки
пропускаются. На экране отображается как ввод (`$ команда`), так и
вывод, имитируя диалог с пользователем.

## Функции и настройки

### Классы

- `CommandParser.parse(line)` — парсер аргументов с кавычками.
- `ShellCore.execute(line)` — выполнение команды, возврат текста.
- `ShellCore._cmd_ls(args)` — заглушка `ls`.
- `ShellCore._cmd_cd(args)` — заглушка `cd` (ошибка при >1 аргументе).
- `ShellCore._cmd_exit(args)` — завершение работы.
- `StartupRunner(core, script_path).run()` — выполнение стартового
  скрипта с эхом ввода/вывода; `FileNotFoundError` при отсутствии файла.
- `VfsGui(debug_info, startup_transcript)` — GUI: область вывода и
  строка ввода; показывает отладочную информацию и транскрипт скрипта.
- `parse_args(argv)` — разбор CLI-аргументов (`argparse`).
- `format_debug(args)` — формирование отладочной строки.

### Настройки (константы)

- `WINDOW_TITLE = "VFS Emulator"` — заголовок окна.
- `WINDOW_WIDTH = 800`, `WINDOW_HEIGHT = 500` — размеры окна.
- `PROMPT = "$ "` — приглашение.
- `FONT_FAMILY = "Courier New"`, `FONT_SIZE = 11` — шрифт.

### Параметры командной строки

| Параметр | Описание |
|---|---|
| `--vfs-path PATH` | Путь к физическому расположению VFS |
| `--startup-script PATH` | Путь к стартовому скрипту |
| `--debug` | Отладочный вывод параметров |

## Сборка и запуск тестов

```bash
# обычный запуск с --debug
python3 src/vfs_emulator.py --debug

# запуск со стартовым скриптом demo
python3 src/vfs_emulator.py --debug \
  --startup-script startup/start_demo.txt

# запуск со стартовым скриптом с ошибками
python3 src/vfs_emulator.py --debug \
  --startup-script startup/start_errors.txt

# запуск тестов
python3 -m pytest tests/ -v
