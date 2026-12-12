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

Use `remember name as value` to define a variable, `say value` to print a value or variable, and `change name to value` to update an existing variable:

```text
remember name as "Shyam"
remember age as 22
remember marks as 85.5
remember isStudent as true

say name
say age
say marks
say isStudent

change age to 23
say age
```

Strings, integers, floating-point numbers, and booleans (`true` and `false`) are supported. A variable must be defined before it is read or changed. Syntax and variable errors include the source line number.

The original `create`, `show`, and `set` commands remain supported. `create name = value` defines a variable, `show value` prints a value, and `set name = value` updates an existing variable.

`create` defines a variable. Values can be strings, numbers, booleans, or numeric expressions. `show` prints a value or expression:

```text
create name = "Shyam"
create age = 22
create price = 99.50
create is_student = true

show "Hello World!"
show name
show age
show price
show is_student
```

Use `set` to reassign an existing variable:

```text
set age = age + 1
show age
```

Arithmetic supports `+`, `-`, `*`, and `/`. Parentheses can group expressions; multiplication and division take precedence over addition and subtraction. Comparisons support `>`, `<`, `==`, and `!=` and print `true` or `false`:

```text
create total = 10 + 20
create result = 10 + 5 * 2
show result
show age > 18
```

Lines beginning with `#` are comments. A `#` inside a quoted string is preserved. Blank lines are ignored and commands execute from top to bottom. Variables must be created before they are used or reassigned. On invalid syntax or values, ShyamLang reports the source line and stops with a nonzero exit code.

## Run Tests

From the project directory, run:

```powershell
python -m unittest discover -s tests -v
```

## Created By

Shyam Chavan
