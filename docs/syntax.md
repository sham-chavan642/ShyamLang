# ShyamLang Syntax Reference

## Variables

```text
create name = "Shyam"
set name = "Chavan"
```

Supported literals include strings, integers, floats, booleans, null, arrays, and dictionaries.

## Output and Input

```text
show "Hello"
ask "Enter name"
create name = answer
```

## Operators

Arithmetic: `+`, `-`, `*`, `/`, `%`, `**`

Comparison: `>`, `<`, `>=`, `<=`, `==`, `!=`

Logical: `and`, `or`, `not`

## Conditions

```text
if age >= 18
show "Adult"
else if age >= 13
show "Teen"
else
show "Minor"
end
```

## Loops

```text
while count <= 5
set count = count + 1
end

for value in range(1, 6)
show value
end
```

Use `break` and `continue` inside loops.

## Functions

```text
function greet(name)
return "Hello " + name
end

show greet("Shyam")
```

## Arrays

```text
create values = [10, 20, 30]
show values[0]
set values[0] = 11
append 40 to values
```

## Dictionaries

```text
create person = {"name": "Shyam", "age": 20}
show person["name"]
set person["age"] = 21
delete "age" from person
```

## Built-ins

Math and collection: `abs`, `round`, `min`, `max`, `pow`, `sqrt`, `random`, `length`, `range`, `sort`, `reverse`, `search`, `append`, `remove`, `pop`

Strings: `uppercase`, `lowercase`, `replace`, `split`, `trim`, `join`

Files: `read_file`, `write_file`, `append_file`, `file_exists`. File paths are restricted to the project working directory.

Time: `current_date`, `current_time`, `sleep`
