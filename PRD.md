# ShyamLang Product Requirements Document

## Vision

ShyamLang is an English-like, beginner-friendly programming language: `Code Like You Speak English.`

## Initial Release Scope

- `.shyam` source files
- Lexer, parser, AST, interpreter, scope, runtime errors
- Variables and scalar data types
- Arrays and dictionaries
- Arithmetic and logical expressions
- Conditions and loops
- Functions and recursion
- Core built-in operations
- Project-safe file operations
- CLI: run, check, init, help, version
- Python package and planned Windows executable distribution

## Implemented Syntax

```text
create name = "Shyam"
set name = "Chavan"
show name
create answer = ask("Enter a value")

if age >= 18
show "Adult"
else
show "Minor"
end

while count <= 5
set count = count + 1
end

for value in range(1, 6)
show value
end

function greet(name)
return "Hello " + name
end

create values = [10, 20, 30]
create person = {"name": "Shyam", "age": 20}
```

## Explicitly Planned, Not Claimed Implemented

- Stable lexer/parser modules with source spans
- Custom modules and circular-import protection
- Classes, inheritance, objects, and encapsulation
- Try/catch exception handling
- Generators, decorators, and lambda functions
- HTTP, JSON, database, AI, and web integrations
- Package registry and dependency manager
- Standalone Windows installer

## Acceptance Targets

A release is complete only when its documented features pass the automated suite and CLI/package smoke tests.
