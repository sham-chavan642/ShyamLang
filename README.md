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

Use the official `put name = value` syntax to define a variable:

```text
put name = "Shyam"
put age = 20
put marks = 85.5
put isStudent = true

say name
say age
say marks
say isStudent

change age to 21
say age
```

Strings, integers, floating-point numbers, and booleans (`true` and `false`) are supported. A variable must be defined before it is read or changed. Syntax and variable errors include the source line number.

The original `remember`, `create`, `show`, and `set` commands remain supported for existing programs:

- `remember name as value` defines a variable
- `create name = value` defines a variable
- `show value` prints a value
- `set name = value` updates an existing variable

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

Arithmetic supports English operation syntax:

```text
add 10 and 20
subtract 10 from 20
multiply 5 and 4
divide 20 by 5
remainder of 10 divided by 3
```

Operations can use variables and store their results:

```text
put a = 10
put b = 20
put total = add a and b
put result = multiply 5 and 4
say total
say result
```

Python-style arithmetic (`+`, `-`, `*`, `/`, and `%`) also remains supported in expressions. Parentheses can group expressions; multiplication and division take precedence over addition and subtraction. Comparisons support `>`, `<`, `==`, and `!=` and print `true` or `false`:

```text
put total = 10 + 20
put result = 10 + 5 * 2
say result
say age > 18
```

Division by zero is rejected with a line-numbered error.

## Conditional Statements

Use `if`, `else if`, `else`, and `end` for conditional execution. Each `if` block must have one matching `end`:

```text
put age = 20

if age is greater than 18
    say "Adult"
else
    say "Minor"
end
```

Supported comparison phrases are:

- `is greater than`
- `is less than`
- `is equal to`
- `is not equal to`
- `is greater than or equal to`
- `is less than or equal to`

Grades can be selected with `else if`:

```text
put marks = 85

if marks is greater than or equal to 90
    say "Grade A"
else if marks is greater than or equal to 75
    say "Grade B"
else
    say "Grade C"
end
```

Conditions can use `and`, `or`, and `not`:

```text
put age = 22
put hasID = true

if age is greater than 18 and hasID is equal to true
    say "Entry allowed"
else
    say "Entry denied"
end
```

Conditional blocks can be nested. Statements in a false branch are not executed. Missing `end` keywords, malformed comparisons, and misplaced `else` statements produce line-numbered errors.

Lines beginning with `#` are comments. A `#` inside a quoted string is preserved. Blank lines are ignored and commands execute from top to bottom. Variables must be created before they are used or reassigned. On invalid syntax or values, ShyamLang reports the source line and stops with a nonzero exit code.

## Run Tests

From the project directory, run:

```powershell
python -m unittest discover -s tests -v
```

## Created By

Shyam Chavan
