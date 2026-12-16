import argparse
import ast
import re
import sys
from pathlib import Path
from typing import Callable


CREATE_PATTERN = re.compile(r"create\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)")
SET_PATTERN = re.compile(r"set\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)")
STRING_PATTERN = re.compile(r'"(?:\\.|[^"\\])*"')
ADD_PATTERN = re.compile(r"add\s+(.+?)\s+and\s+(.+)")
SUBTRACT_PATTERN = re.compile(r"subtract\s+(.+?)\s+from\s+(.+)")
MULTIPLY_PATTERN = re.compile(r"multiply\s+(.+?)\s+and\s+(.+)")
DIVIDE_PATTERN = re.compile(r"divide\s+(.+?)\s+by\s+(.+)")
REMAINDER_PATTERN = re.compile(r"remainder\s+of\s+(.+?)\s+divided\s+by\s+(.+)")
Value = str | int | float | bool | list["Value"]


class ShyamLangError(Exception):
    pass


class ExpressionEvaluator:
    def __init__(self, variables: dict[str, Value], line_number: int) -> None:
        self.variables = variables
        self.line_number = line_number

    def evaluate(self, node: ast.expr) -> Value:
        if isinstance(node, ast.Constant) and type(node.value) in (int, float, bool, str):
            return node.value

        if isinstance(node, ast.List):
            return [self.evaluate(element) for element in node.elts]

        if isinstance(node, ast.Name):
            if node.id == "true":
                return True
            if node.id == "false":
                return False
            if node.id not in self.variables:
                raise ShyamLangError(
                    f"Line {self.line_number}: Variable '{node.id}' is not defined."
                )
            return self.variables[node.id]

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = self.evaluate(node.operand)
            self.require_number(value)
            return value if isinstance(node.op, ast.UAdd) else -value

        if isinstance(node, ast.BinOp):
            left = self.evaluate(node.left)
            right = self.evaluate(node.right)
            if isinstance(node.op, ast.Add):
                if isinstance(left, str) or isinstance(right, str):
                    return display_value(left) + display_value(right)
                self.require_number(left)
                self.require_number(right)
                return left + right

            self.require_number(left)
            self.require_number(right)
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                if right == 0:
                    raise ShyamLangError(f"Line {self.line_number}: Division by zero.")
                return left / right
            if isinstance(node.op, ast.Mod):
                if right == 0:
                    raise ShyamLangError(f"Line {self.line_number}: Division by zero.")
                return left % right

        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            left = self.evaluate(node.left)
            right = self.evaluate(node.comparators[0])
            operator = node.ops[0]
            if isinstance(operator, (ast.Gt, ast.Lt, ast.GtE, ast.LtE)):
                if type(left) not in (int, float) or type(right) not in (int, float):
                    raise ShyamLangError(
                        f"Line {self.line_number}: Comparison requires numeric operands."
                    )
            if isinstance(operator, ast.Gt):
                return left > right
            if isinstance(operator, ast.Lt):
                return left < right
            if isinstance(operator, ast.GtE):
                return left >= right
            if isinstance(operator, ast.LtE):
                return left <= right
            if isinstance(operator, ast.Eq):
                return left == right
            if isinstance(operator, ast.NotEq):
                return left != right

        raise ShyamLangError(f"Line {self.line_number}: Invalid expression.")

    def require_number(self, value: Value) -> None:
        if type(value) not in (int, float):
            raise ShyamLangError(
                f"Line {self.line_number}: Arithmetic and comparisons require numbers."
            )


def evaluate_expression(
    text: str, variables: dict[str, Value], line_number: int
) -> Value:
    try:
        expression = ast.parse(text, mode="eval")
    except SyntaxError:
        raise ShyamLangError(f"Line {line_number}: Invalid expression.") from None

    return ExpressionEvaluator(variables, line_number).evaluate(expression.body)


def parse_string(text: str, line_number: int) -> str:
    if not STRING_PATTERN.fullmatch(text):
        raise ShyamLangError(f"Line {line_number}: Invalid string literal.")

    try:
        value = ast.literal_eval(text)
    except (SyntaxError, ValueError):
        raise ShyamLangError(f"Line {line_number}: Invalid string literal.") from None

    if not isinstance(value, str):
        raise ShyamLangError(f"Line {line_number}: Invalid string literal.")
    return value


def parse_english_arithmetic(
    text: str, line_number: int, variables: dict[str, Value]
) -> Value | None:
    operations = (
        (ADD_PATTERN, "add left and right", "add"),
        (SUBTRACT_PATTERN, "subtract left from right", "subtract"),
        (MULTIPLY_PATTERN, "multiply left and right", "multiply"),
        (DIVIDE_PATTERN, "divide left by right", "divide"),
        (REMAINDER_PATTERN, "remainder of left divided by right", "remainder"),
    )

    for pattern, syntax, operation in operations:
        match = pattern.fullmatch(text)
        if not match:
            continue

        left_text, right_text = match.groups()
        left = parse_value(left_text.strip(), line_number, variables)
        right = parse_value(right_text.strip(), line_number, variables)
        for value in (left, right):
            if type(value) not in (int, float):
                raise ShyamLangError(
                    f"Line {line_number}: Arithmetic requires numeric operands."
                )

        if operation == "add":
            return left + right
        if operation == "subtract":
            return right - left
        if operation == "multiply":
            return left * right
        if right == 0:
            raise ShyamLangError(f"Line {line_number}: Division by zero.")
        if operation == "divide":
            return left / right
        return left % right

    arithmetic_words = ("add", "subtract", "multiply", "divide", "remainder")
    if text.split(maxsplit=1)[0] in arithmetic_words:
        raise ShyamLangError(
            f"Line {line_number}: Invalid arithmetic syntax; expected an English arithmetic operation."
        )
    return None


def parse_value(text: str, line_number: int, variables: dict[str, Value]) -> Value:
    english_result = parse_english_arithmetic(text, line_number, variables)
    if english_result is not None:
        return english_result
    # String methods: uppercase, lowercase, length
    if text.startswith("uppercase "):
        target = text[len("uppercase "):].strip()
        value = parse_value(target, line_number, variables)
        if not isinstance(value, str):
            raise ShyamLangError(f"Line {line_number}: uppercase requires a string value.")
        return value.upper()
    if text.startswith("lowercase "):
        target = text[len("lowercase "):].strip()
        value = parse_value(target, line_number, variables)
        if not isinstance(value, str):
            raise ShyamLangError(f"Line {line_number}: lowercase requires a string value.")
        return value.lower()
    if text.startswith("length of "):
        target = text[len("length of "):].strip()
        value = parse_value(target, line_number, variables)
        if isinstance(value, str) or isinstance(value, list):
            return len(value)
        raise ShyamLangError(f"Line {line_number}: length requires a string or array value.")
    if STRING_PATTERN.fullmatch(text):
        return parse_string(text, line_number)
    if text == "true":
        return True
    if text == "false":
        return False
    return evaluate_expression(text, variables, line_number)


def display_value(value: Value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def get_type_name(value: Value) -> str:
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if type(value) is int:
        return "integer"
    if type(value) is float:
        return "float"
    raise ShyamLangError("Unsupported value type.")


COMPARISON_PATTERNS = (
    (re.compile(r"^(.+?)\s+is\s+greater\s+than\s+or\s+equal\s+to\s+(.+)$"), "gte"),
    (re.compile(r"^(.+?)\s+is\s+less\s+than\s+or\s+equal\s+to\s+(.+)$"), "lte"),
    (re.compile(r"^(.+?)\s+is\s+greater\s+than\s+(.+)$"), "gt"),
    (re.compile(r"^(.+?)\s+is\s+less\s+than\s+(.+)$"), "lt"),
    (re.compile(r"^(.+?)\s+is\s+equal\s+to\s+(.+)$"), "eq"),
    (re.compile(r"^(.+?)\s+is\s+not\s+equal\s+to\s+(.+)$"), "ne"),
)


def split_logical(text: str, keyword: str) -> list[str] | None:
    parts: list[str] = []
    start = 0
    in_string = False
    escaped = False
    index = 0
    keyword_pattern = f" {keyword} "

    while index < len(text):
        character = text[index]
        if in_string and escaped:
            escaped = False
        elif in_string and character == "\\":
            escaped = True
        elif character == '"':
            in_string = not in_string
        elif not in_string and text.startswith(keyword_pattern, index):
            prefix = text[:index].strip().lower()
            if keyword == "or" and (
                prefix.endswith("is greater than")
                or prefix.endswith("is less than")
            ):
                index += 1
                continue
            parts.append(text[start:index].strip())
            start = index + len(keyword_pattern)
            index = start
            continue
        index += 1

    if not parts:
        return None
    parts.append(text[start:].strip())
    if any(not part for part in parts):
        return None
    return parts


def evaluate_condition(text: str, variables: dict[str, Value], line_number: int) -> bool:
    text = text.strip()

    or_parts = split_logical(text, "or")
    if or_parts:
        return any(evaluate_condition(part, variables, line_number) for part in or_parts)

    and_parts = split_logical(text, "and")
    if and_parts:
        return all(evaluate_condition(part, variables, line_number) for part in and_parts)

    if text.startswith("not "):
        return not evaluate_condition(text[4:].strip(), variables, line_number)

    for pattern, operation in COMPARISON_PATTERNS:
        match = pattern.fullmatch(text)
        if match:
            left_text, right_text = match.groups()
            left = parse_value(left_text.strip(), line_number, variables)
            right = parse_value(right_text.strip(), line_number, variables)

            if operation in {"gt", "lt", "gte", "lte"}:
                if type(left) not in (int, float) or type(right) not in (int, float):
                    raise ShyamLangError(
                        f"Line {line_number}: Comparison requires numeric operands."
                    )

            if operation == "gt":
                return left > right
            if operation == "lt":
                return left < right
            if operation == "gte":
                return left >= right
            if operation == "lte":
                return left <= right
            if operation == "eq":
                return left == right
            return left != right

    if any(marker in text for marker in ("is greater", "is less", "is equal", "is not equal")):
        raise ShyamLangError(f"Line {line_number}: Invalid comparison syntax.")

    try:
        value = parse_value(text, line_number, variables)
    except ShyamLangError as error:
        if str(error) == f"Line {line_number}: Invalid expression.":
            raise ShyamLangError(f"Line {line_number}: Invalid condition.") from None
        raise
    return bool(value)


def strip_comment(line: str) -> str:
    in_string = False
    escaped = False
    for index, character in enumerate(line):
        if in_string and escaped:
            escaped = False
        elif in_string and character == "\\":
            escaped = True
        elif character == '"':
            in_string = not in_string
        elif character == "#" and not in_string:
            return line[:index]
    return line


def run_source(
    source: str,
    output: Callable[[str], None] = print,
    input_fn: Callable[[str], str] = input,
) -> None:
    variables: dict[str, Value] = {}
    lines: list[tuple[int, str]] = []

    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        line = strip_comment(raw_line).strip()
        if line:
            lines.append((line_number, line))

    def parse_block(
        index: int, stop_markers: set[str]
    ) -> tuple[list[tuple], int, tuple[int, str] | None]:
        statements: list[tuple] = []

        while index < len(lines):
            line_number, line = lines[index]

            if line == "end" and "end" in stop_markers:
                return statements, index + 1, (line_number, "end")
            if line == "else" and "else" in stop_markers:
                return statements, index + 1, (line_number, "else")
            if line.startswith("else if ") and "else if" in stop_markers:
                condition = line[len("else if "):].strip()
                if not condition:
                    raise ShyamLangError(
                        f"Line {line_number}: Invalid else if syntax; expected a condition."
                    )
                return statements, index + 1, (line_number, f"else if {condition}")

            if line.startswith("end"):
                raise ShyamLangError(
                    f"Line {line_number}: Invalid end syntax; expected 'end'."
                )
            if line == "else" or line.startswith("else if"):
                raise ShyamLangError(
                    f"Line {line_number}: Unexpected else; else must follow an if block."
                )

            if line == "if" or line.startswith("if "):
                condition = line[2:].strip() if line != "if" else ""
                if not condition:
                    raise ShyamLangError(
                        f"Line {line_number}: Invalid if syntax; expected a condition."
                    )

                then_statements, index, marker = parse_block(
                    index + 1, {"else", "else if", "end"}
                )
                else_if_branches: list[tuple[int, str, list[tuple]]] = []
                else_statements: list[tuple] = []

                while marker and marker[1].startswith("else if "):
                    else_line_number, marker_text = marker
                    else_condition = marker_text[len("else if "):].strip()
                    branch_statements, index, marker = parse_block(
                        index, {"else", "else if", "end"}
                    )
                    else_if_branches.append(
                        (else_line_number, else_condition, branch_statements)
                    )

                if marker and marker[1] == "else":
                    else_statements, index, marker = parse_block(index, {"end"})

                if not marker or marker[1] != "end":
                    raise ShyamLangError(
                        f"Line {line_number}: Missing end for if statement."
                    )

                statements.append(
                    (
                        "if",
                        line_number,
                        condition,
                        then_statements,
                        else_if_branches,
                        else_statements,
                    )
                )
                continue

            statements.append(("statement", line_number, line))
            index += 1

        return statements, index, None

    def execute_statements(statements: list[tuple]) -> None:
        for node in statements:
            if node[0] == "if":
                _, line_number, condition, then_nodes, else_if_branches, else_nodes = node
                if evaluate_condition(condition, variables, line_number):
                    execute_statements(then_nodes)
                else:
                    branch_executed = False
                    for else_line_number, else_condition, branch_nodes in else_if_branches:
                        if evaluate_condition(else_condition, variables, else_line_number):
                            execute_statements(branch_nodes)
                            branch_executed = True
                            break
                    if not branch_executed:
                        execute_statements(else_nodes)
                continue

            _, line_number, line = node
            parts = line.split(maxsplit=1)
            command = parts[0]
            argument = parts[1] if len(parts) == 2 else ""

            if command in {"create", "set"}:
                pattern = {
                    "create": CREATE_PATTERN,
                    "set": SET_PATTERN,
                }[command]
                match = pattern.fullmatch(line)
                if not match:
                    syntax = {
                        "create": "create name = value",
                        "set": "set name = value",
                    }[command]
                    raise ShyamLangError(
                        f"Line {line_number}: Invalid {command} syntax; expected {syntax}."
                    )

                name, value_text = match.groups()
                if command == "create" and name in variables:
                    raise ShyamLangError(
                        f"Line {line_number}: Variable '{name}' is already defined."
                    )
                if command == "set" and name not in variables:
                    raise ShyamLangError(
                        f"Line {line_number}: Variable '{name}' is not defined."
                    )
                variables[name] = parse_value(value_text.strip(), line_number, variables)
            elif command == "show":
                show_argument = argument.strip()

                if show_argument.startswith("type of "):
                    target = show_argument[len("type of "):].strip()
                    if not target:
                        raise ShyamLangError(
                            f"Line {line_number}: Invalid type syntax; expected 'type of name'."
                        )
                    value = parse_value(target, line_number, variables)
                    output(get_type_name(value))
                    continue

                value = parse_value(show_argument, line_number, variables)
                output(display_value(value))
            elif command == "ask":
                if not argument:
                    raise ShyamLangError(
                        f"Line {line_number}: Invalid ask syntax; expected ask \"prompt\"."
                    )
                prompt = parse_string(argument, line_number)
                variables["answer"] = input_fn(prompt)
            else:
                raise ShyamLangError(
                    f"Line {line_number}: Unknown command '{command}'."
                )

    statements, _, marker = parse_block(0, set())
    if marker:
        line_number, text = marker
        raise ShyamLangError(
            f"Line {line_number}: Unexpected '{text}'; no matching if block."
        )
    execute_statements(statements)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a ShyamLang source file.")
    parser.add_argument("file", type=Path, help="Path to a .shyam source file")
    arguments = parser.parse_args(argv)

    try:
        source = arguments.file.read_text(encoding="utf-8")
    except OSError as error:
        print(f"Error: cannot read '{arguments.file}': {error.strerror}.", file=sys.stderr)
        return 1

    try:
        run_source(source)
    except ShyamLangError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())