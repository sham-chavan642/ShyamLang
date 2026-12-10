# ShyamLang

ShyamLang is a simple, English-like programming language designed to be beginner-friendly.

## Requirements

- Python 3.10 or newer
- No third-party packages

## Run a Program

Run a `.shyam` file from the project directory:

```powershell
python main.py hello.shyam
```

On Windows, `py main.py hello.shyam` can be used if the Python launcher is installed.

## Language Basics

`show` prints a quoted string or the value of a previously created variable:

```text
show "Hello World!"

create name = "Shyam"
create age = 22
create is_student = true

show name
show age
show is_student
```

Supported values are double-quoted strings, integers, and the lowercase booleans `true` and `false`. Boolean values print as `true` or `false`. Blank lines are ignored. Commands run from top to bottom, and a variable must be created before it is shown.

If a command or variable is invalid, ShyamLang reports the source line and stops with a nonzero exit code.

## Run Tests

From the project directory, run:

```powershell
python -m unittest discover -s tests -v
```

## Created By

Shyam Chavan
