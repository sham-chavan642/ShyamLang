# ShyamLang

ShyamLang is a simple, English-like programming language designed to be beginner-friendly.

See [NOTES.md](NOTES.md) for the complete beginner-friendly English guide to variables, operators, conditions, loops, functions, arrays, dictionaries, built-ins, files, and errors.

## Installation and CLI

- Python 3.10 or newer for source development
- No third-party runtime dependencies

Install from the repository during development:

```powershell
python -m pip install -e .
shyam --version
shyam hello.shyam
```

Without installing the console script:

```powershell
python -m shyamlang hello.shyam
python main.py hello.shyam
```

Available CLI commands:

```text
shyam run hello.shyam
shyam check hello.shyam
shyam init my-project
shyam --help
shyam --version
```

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

## Input, Strings, and Types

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

Type names are `string`, `integer`, `float`, `boolean`, `null`, `array`, and `dictionary`. Convert values with `string of value`, `integer of value`, `float of value`, or `boolean of value`. Invalid conversions report a line-numbered language error.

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

Lines beginning with `#` are comments. A `#` inside a quoted string is preserved, and trailing comments are ignored outside strings. Escape a quote inside a string with `\"`. Unterminated string literals report their source line and stop execution. Blank lines are ignored and commands execute from top to bottom. Variables must be created before they are used or reassigned. On invalid syntax or values, ShyamLang reports the source line and stops with a nonzero exit code.

## Loops

`while` repeats while its condition is true. `for` iterates over an array. Both use `end`; `break` exits the nearest loop and `continue` advances it. Loops can be nested:

```text
create values = [1, 2, 3, 4]
create total = 0
for value in values
    if value == 4
        break
    end
    set total = total + value
end
show total
```

While loops stop with a friendly error after 10,000 iterations so an accidental infinite loop cannot run indefinitely.

## Functions

Declare functions with `function name(parameters)` and close them with `end`. Call them with standard expression syntax and return a value with `return`:

```text
function add(left, right)
    return left + right
end

create result = add(10, 20)
show result
```

Function parameters and variables declared inside a function are local. Functions can read and update variables from the main program. Calls are limited to 100 nested levels.

## Arrays

Arrays use square-bracket literals, zero-based indexing, and can contain nested arrays and mixed supported values. Update an element with `set values[index] = value`, add one with `append value to values`, join arrays with `+`, and get their size with `length of values`:

```text
create names = ["Ada", "Grace"]
set names[0] = "Shyam"
append "Linus" to names
show names[0]
show length of names
```

`for name in names` visits each item. Invalid indexes and non-array operations produce line-numbered errors.

## Dictionaries

```text
create person = {"name": "Shyam", "age": 20}
show person["name"]
set person["age"] = 21
delete "age" from person
```

Use `length of person` or `length(person)` to get the number of dictionary entries.

## Standard Library

Core built-ins include `abs`, `round`, `min`, `max`, `pow`, `sqrt`, `random`, `length`, `range`, `sort`, `reverse`, `search`, `append`, `remove`, `pop`, string helpers, safe file helpers, and date/time helpers. File operations are restricted to the project working directory.

## Errors and Verified Limitations

Syntax and runtime errors include the source line. The interpreter evaluates expressions through a restricted Python AST visitor; it does not use Python `eval()` or `exec()` to run ShyamLang code. Unsupported AST operations and malformed commands are rejected.

Verified in the current milestone: variables, expressions, conditions, loops, functions, arrays, dictionaries, core built-ins, safe file I/O, CLI commands, and automated tests. Not yet implemented: custom modules, classes and inheritance, exception handling, lambdas/generators, REPL, HTTP/database/AI integrations, package management, and standalone Windows installer. See [PROJECT_PROGRESS.md](PROJECT_PROGRESS.md) for the exact status.

Declare functions before their first call. `ask` returns text through the special `answer` variable; convert it explicitly when numeric input is needed. The parser uses one statement per line and explicit `end` markers for blocks.

## Mini-Project

Run the included score summary, which combines an array, a function, a `for` loop, arithmetic, and a conditional:

```powershell
python main.py mini_project.shyam
```

Expected output:

```text
Average: 85.0
Result: strong
```

## Run Tests

From the project directory, run:

```powershell
python -m unittest discover -s tests -v
```

## Created By

Shyam Chavan
