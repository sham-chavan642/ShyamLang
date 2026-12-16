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

Use `create name = value` to declare a variable:

```text
create name = "Shyam"
create age = 20
create marks = 85.5
create isStudent = true

show name
show age
show marks
show isStudent

set age = 21
show age
```

Strings, integers, floating-point numbers, and booleans (`true` and `false`) are supported. A variable must be declared before it is displayed or updated. Declaring an existing variable with `create` is an error, and syntax or variable errors include the source line number.

The official commands are:

- `create name = value` declares a variable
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
create a = 10
create b = 20
create total = add a and b
create result = multiply 5 and 4
show total
show result
```

Python-style arithmetic (`+`, `-`, `*`, `/`, and `%`) also remains supported in expressions. Parentheses can group expressions; multiplication and division take precedence over addition and subtraction. Comparisons support `>`, `<`, `>=`, `<=`, `==`, and `!=` and print `true` or `false`:

```text
create total = 10 + 20
create result = 10 + 5 * 2
show result
show age > 18
```

Division by zero is rejected with a line-numbered error.

## Day 3 Features

Use `ask` to request user input. The entered text is stored in the special `answer` variable:

```text
ask "Enter your name"
create name = answer
show name
```

Strings can be joined with `+`, and expressions can mix string and variable values:

```text
create greeting = "Hello " + name
create scoreText = "Score: " + 85
show greeting
```

Use `length of` to get a string's character count and `type of` to inspect a value:

```text
show length of name
show type of name
show type of age
show type of marks
show type of isStudent
```

Type names are `string`, `integer`, `float`, and `boolean`. Division by zero and malformed commands report the source line number.

## Conditional Statements

Use `if`, `else if`, `else`, and `end` for conditional execution. Each `if` block must have one matching `end`:

```text
create age = 20

if age > 18
    show "You are an adult"
else
    show "You are a minor"
end
```

Conditions support the symbolic comparison operators `>`, `<`, `>=`, `<=`, `==`, and `!=`. Relational comparisons require numbers; equality comparisons also work with strings and booleans. Existing variables and supported literal values can be used in a condition. Comparison phrases are also supported:

- `is greater than`
- `is less than`
- `is equal to`
- `is not equal to`
- `is greater than or equal to`
- `is less than or equal to`

Grades can be selected with `else if`:

```text
create marks = 85

if marks is greater than or equal to 90
    show "Grade A"
else if marks is greater than or equal to 75
    show "Grade B"
else
    show "Grade C"
end
```

Conditions can use `and`, `or`, and `not`:

```text
create age = 22
create hasID = true

if age is greater than 18 and hasID is equal to true
    show "Entry allowed"
else
    show "Entry denied"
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
