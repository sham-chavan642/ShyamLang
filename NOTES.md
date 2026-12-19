# ShyamLang Beginner Notes

This guide explains ShyamLang from beginner basics to complete examples. It uses only syntax that is implemented in the current interpreter.

## Contents

- [Installation and Running Programs](#1-installation-and-running-programs)
- [Five-Minute Start](#five-minute-start)
- [Basic Program Structure](#2-basic-program-structure)
- [Variables](#3-variables) and [Values and Types](#4-values-and-types)
- [Arithmetic](#6-arithmetic), [Comparisons](#9-comparisons), and [Logical Operators](#10-logical-operators)
- [If and Else](#11-if-else-if-and-else)
- [While and For Loops](#12-while-loops) and [Break and Continue](#14-break-and-continue)
- [Functions](#15-functions)
- [Arrays](#16-arrays) and [Dictionaries](#17-dictionaries)
- [Built-ins](#18-math-built-ins), [File Operations](#20-file-operations), and [Date and Time](#21-date-time-and-sleep)
- [Complete Examples](#22-complete-examples), [Errors](#23-errors), and [Limitations](#24-current-limitations)

## Five-Minute Start

Create `welcome.shyam`:

```text
create name = "Shyam"
show "Hello " + name
```

Run it:

```powershell
python main.py welcome.shyam
```

This program:

1. Creates a string variable named `name`.
2. Joins `"Hello "` and `name`.
3. Prints the final text with `show`.

For a user-entered name:

```text
ask "What is your name?"
create name = answer
show "Hello " + name
```

## 1. Installation and Running Programs

Requirements:

- Python 3.10 or newer
- No third-party runtime dependencies

Run a source file from the project folder:

```powershell
python main.py hello.shyam
```

Run through the installed package:

```powershell
shyam run hello.shyam
```

Available CLI commands:

```text
shyam run hello.shyam
shyam check hello.shyam
shyam init my-project
shyam --help
shyam --version
```

If the console script is not installed:

```powershell
python -m shyamlang hello.shyam
```

## 2. Basic Program Structure

ShyamLang executes one statement per line from top to bottom.

```text
show "Hello, World!"
create name = "Shyam"
show name
```

Blank lines are ignored.

Use `#` for comments:

```text
# This is a comment
show "Hello" # This comment is ignored
```

A `#` inside a quoted string is kept as text.

## 3. Variables

Declare a variable with `create`:

```text
create name = "Shyam"
create age = 20
create price = 99.50
create isStudent = true
create isEmployed = false
```

Change an existing variable with `set`:

```text
set age = 21
set name = "Shyam Chavan"
```

Rules:

- A variable must be declared before it is read or updated.
- `create` cannot declare the same variable twice in the same scope.
- Variable names begin with a letter or underscore and may contain letters, numbers, and underscores.
- Error messages include the source line number.

## 4. Values and Types

Supported value types:

| Type | Examples |
|---|---|
| String | `"Hello"`, `"Shyam"` |
| Integer | `10`, `-5`, `2026` |
| Float | `2.5`, `99.50` |
| Boolean | `true`, `false` |
| Null | `null` |
| Array | `[1, 2, 3]` |
| Dictionary | `{"name": "Shyam", "age": 20}` |

Check a value's type:

```text
show type of 10
show type of "Shyam"
show type of true
show type of [1, 2]
```

Resulting type names are:

```text
string
integer
float
boolean
null
array
dictionary
```

## 5. Printing and Input

Print a value with `show`:

```text
show "Welcome"
show 100
show true
```

Ask for text input with `ask`:

```text
ask "Enter your name"
create name = answer
show "Hello " + name
```

The entered text is stored in the special `answer` variable.

Convert text input to a number when required:

```text
ask "Enter your age"
create age = integer of answer
show age + 1
```

## 6. Arithmetic

Python-style arithmetic operators are supported:

```text
create total = 10 + 5
create difference = 20 - 5
create product = 5 * 4
create quotient = 20 / 4
create remainder = 10 % 3
create power = 2 ** 3
```

Operator precedence follows normal math rules:

```text
create result = 10 + 5 * 2
show result
```

The result is `20` because multiplication happens before addition.

Use parentheses to control precedence:

```text
create result = (10 + 5) * 2
show result
```

The result is `30`.

English arithmetic syntax is also supported:

```text
create a = add 10 and 20
create b = subtract 5 from 20
create c = multiply 5 and 4
create d = divide 20 by 4
create e = remainder of 10 divided by 3

show a
show b
show c
show d
show e
```

Division by zero is rejected.

## 7. String Operations

Join strings using `+`:

```text
create name = "Shyam"
create greeting = "Hello " + name
show greeting
```

Convert values to strings:

```text
create age = 20
create message = "Age: " + string of age
show message
```

Useful string expressions:

```text
show uppercase "shyam"
show lowercase "SHYAM"
show length of "Shyam"
show type of "Shyam"
```

String built-ins:

```text
show uppercase("shyam")
show lowercase("SHYAM")
show replace("Hello World", "World", "Shyam")
show split("a,b,c", ",")
show trim("  Shyam  ")
show join("-", ["A", "B", "C"])
```

## 8. Type Conversion

```text
create whole = integer of "20"
create decimal = float of "2.5"
create text = string of 20
create active = boolean of 1
create disabled = boolean of "false"
```

Supported conversions:

- `integer of value`
- `float of value`
- `string of value`
- `boolean of value`

Invalid conversions produce a line-numbered error.

## 9. Comparisons

Comparison operators:

```text
show 10 > 5
show 10 < 5
show 10 >= 10
show 10 <= 5
show 10 == 10
show 10 != 5
```

English comparison phrases are also supported:

```text
show 10 is greater than 5
show 10 is less than 20
show 10 is equal to 10
show 10 is not equal to 5
show 10 is greater than or equal to 10
show 10 is less than or equal to 10
```

Equality comparisons work with supported values, but relational comparisons require numbers.

## 10. Logical Operators

The logical operators are `and`, `or`, and `not`:

```text
show true and false
show true or false
show not false
```

Logical expressions follow normal precedence:

```text
create age = 20
create hasID = true

if age > 18 and hasID == true
    show "Entry allowed"
end
```

## 11. If, Else If, and Else

Every block must end with `end`.

```text
create age = 20

if age >= 18
    show "Adult"
else
    show "Minor"
end
```

Multiple branches:

```text
create marks = 85

if marks >= 90
    show "Grade A"
else if marks >= 75
    show "Grade B"
else if marks >= 50
    show "Grade C"
else
    show "Fail"
end
```

English condition syntax:

```text
create age = 20

if age is greater than or equal to 18
    show "Adult"
end
```

Blocks can be nested:

```text
create age = 20
create hasID = true

if age >= 18
    if hasID
        show "Entry allowed"
    else
        show "ID required"
    end
else
    show "Too young"
end
```

## 12. While Loops

A `while` loop runs until its condition becomes false:

```text
create count = 1

while count <= 5
    show count
    set count = count + 1
end
```

A while loop has a safety limit of 10,000 iterations.

## 13. For Loops

Use `for variable in array` to process every array item:

```text
create names = ["Ada", "Grace", "Linus"]

for name in names
    show name
end
```

Dictionaries can be iterated, and iteration uses dictionary keys:

```text
create person = {"name": "Shyam", "age": 20}

for key in person
    show key
end
```

The `range` built-in creates an array:

```text
for value in range(1, 6)
    show value
end
```

## 14. Break and Continue

`break` exits the nearest loop:

```text
create count = 0

while count < 10
    set count = count + 1
    if count == 5
        break
    end
end

show count
```

`continue` skips the rest of the current loop iteration:

```text
create total = 0

for value in range(1, 6)
    if value == 3
        continue
    end
    set total = total + value
end

show total
```

## 15. Functions

Declare a function with `function name(parameters)` and close it with `end`:

```text
function greet(name)
    return "Hello " + name
end

show greet("Shyam")
```

Call a function from an expression:

```text
function add(left, right)
    return left + right
end

create result = add(10, 20)
show result
```

A function with no parameters:

```text
function sayWelcome()
    show "Welcome"
end

sayWelcome()
```

A function without `return` returns `null`.

Rules:

- Declare functions before calling them.
- Parameters are comma-separated.
- Function names and parameter names must be valid identifiers.
- Parameters and variables created inside a function are local.
- Functions can read variables from the outer scope.
- Recursive calls are supported.
- Calls are limited to 100 nested levels.
- `return` can only be used inside a function.

Example using recursion:

```text
function factorial(number)
    if number <= 1
        return 1
    end
    return number * factorial(number - 1)
end

show factorial(5)
```

## 16. Arrays

Create an array:

```text
create values = [10, 20, 30]
```

Array indexes are zero-based:

```text
show values[0]
show values[1]
show values[2]
```

Negative indexes are allowed for reading and assignment:

```text
show values[-1]
set values[-1] = 35
```

Update an array item:

```text
set values[0] = 11
```

Append a value:

```text
append 40 to values
```

Nested arrays:

```text
create rows = [[1, 2], [3, 4]]
show rows[0][1]
```

Arrays can contain mixed supported values:

```text
create mixed = [1, "Shyam", true, null]
```

Join arrays:

```text
create first = [1, 2]
create second = [3, 4]
create combined = first + second
show combined
```

Array built-ins:

```text
show length([1, 2, 3])
show range(1, 6)
show sort([3, 1, 2])
show reverse([1, 2, 3])
show search([10, 20, 30], 20)
show append([1, 2], 3)
show remove([1, 2, 3], 2)
show pop([10, 20, 30])
show pop([10, 20, 30], 0)
```

Invalid array indexes produce a line-numbered error.

## 17. Dictionaries

Create a dictionary:


```text
create person = {"name": "Shyam", "age": 20}
```

Read a value:

```text
show person["name"]
show person["age"]
```

Update a value:

```text
set person["age"] = 21
```

Add a new key:

```text
set person["city"] = "Pune"
```

Delete a key:

```text
delete "city" from person
```

Get dictionary size:

```text
show length of person
show length(person)
```

Iterate over dictionary keys:

```text
for key in person
    show key
    show person[key]
end
```

Dictionary keys are stored as text by the current implementation.

## 18. Math Built-ins

```text
show abs(-10)
show round(2.6)
show round(2.345, 2)
show min(4, 1, 8)
show max(4, 1, 8)
show pow(2, 8)
show sqrt(16)
show random()
```

`random()` returns a random floating-point value from 0 inclusive to 1 exclusive.

## 19. Collection Built-ins

```text
show length("Shyam")
show length([1, 2, 3])
show length({"a": 1, "b": 2})
show sort([3, 1, 2])
show reverse([1, 2, 3])
show search([10, 20, 30], 20)
show append([1, 2], 3)
show remove([1, 2, 3], 2)
show pop([1, 2, 3])
```

The collection built-ins return new values where stated. For example, `append` and `remove` return a new array instead of changing the original variable.

## 20. File Operations

Supported file built-ins:

```text
show file_exists("notes.txt")
show read_file("notes.txt")
show write_file("notes.txt", "Hello")
show append_file("notes.txt", " World")
```

File access is restricted to the project working directory.

Example:

```text
write_file("message.txt", "Hello from ShyamLang")
show read_file("message.txt")
```

Paths outside the project directory are rejected.

## 21. Date, Time, and Sleep

```text
show current_date()
show current_time()
show sleep(1)
```

`current_date()` uses `YYYY-MM-DD` format.

`current_time()` uses `HH:MM:SS` format.

Sleep duration must be between 0 and 60 seconds.

## 22. Complete Examples

### Example 1: Hello Program

```text
ask "What is your name?"
create name = answer
show "Hello " + name
```

### Example 2: Student Result

```text
ask "Enter marks"
create marks = integer of answer

if marks >= 75
    show "Distinction"
else if marks >= 50
    show "Pass"
else
    show "Fail"
end
```

### Example 3: Array Total

```text
create values = [10, 20, 30, 40]
create total = 0

for value in values
    set total = total + value
end

show total
show length(values)
```

### Example 4: Greeting Function

```text
function greet(name)
    return "Hello " + name + "!"
end

show greet("Shyam")
show greet("Ada")
```

### Example 5: Dictionary Data

```text
create person = {"name": "Shyam", "age": 20, "city": "Pune"}

show person["name"]
set person["age"] = 21
show person["age"]
show length(person)
```

## 23. Errors

ShyamLang reports errors with source line numbers:

```text
show missingVariable
```

Example error:

```text
Line 1: Variable 'missingVariable' is not defined.
```

Common errors include:

- Using a variable before `create`
- Declaring the same variable twice
- Missing `end` for a block
- Using `else` without `if`
- Division by zero
- Array index outside the valid range
- Missing dictionary key
- Invalid function parameters or argument count
- Invalid file path
- Unterminated string literals

## 24. Current Limitations

These features are not yet implemented:

- Custom modules and imports
- Classes and inheritance
- Exception handling with try/catch/finally
- JSON support
- HTTP requests
- Database operations
- Lambda functions
- Generators
- REPL mode
- Package management
- Standalone Windows installer

Keep this guide with the implemented syntax in mind. Do not assume features from another programming language are available unless they are documented here.

## 25. Testing a Program

Create a file ending in `.shyam`, for example:

```text
# welcome.shyam
create name = "Shyam"
show "Welcome " + name
```

Run it:

```powershell
python main.py welcome.shyam
```

Check syntax and runtime errors without normal program output:

```powershell
shyam check welcome.shyam
```

Run tests in the project:

```powershell
python -m unittest discover -s tests -v
```

## Quick Syntax Summary

```text
create name = "Shyam"       # declare
set name = "Chavan"         # update
show name                   # print
ask "Your name"             # input

if condition                # condition
else if condition
else
end

while condition             # loop
end

for item in array           # loop
end

break                       # exit loop
continue                    # skip loop iteration

function name(parameter)    # function
return value
end

create numbers = [1, 2, 3]
create person = {"name": "Shyam", "age": 20}

append 4 to numbers
set numbers[0] = 10
set person["age"] = 21
delete "age" from person
```
