import argparse
import ast
import re
import sys
from pathlib import Path
from typing import Callable


CREATE_PATTERN = re.compile(r"create\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)")
SET_PATTERN = re.compile(r"set\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)")
REMEMBER_PATTERN = re.compile(r"remember\s+([A-Za-z_][A-Za-z0-9_]*)\s+as\s+(.+)")
CHANGE_PATTERN = re.compile(r"change\s+([A-Za-z_][A-Za-z0-9_]*)\s+to\s+(.+)")
STRING_PATTERN = re.compile(r'"(?:\\.|[^"\\])*"')
Value = str | int | float | bool


class ShyamLangError(Exception):
    pass


class ExpressionEvaluator:
    def __init__(self, variables: dict[str, Value], line_number: int) -> None:
        self.variables = variables
        self.line_number = line_number

    def evaluate(self, node: ast.expr) -> Value:
        if isinstance(node, ast.Constant) and type(node.value) in (int, float, bool):
            return node.value

        if isinstance(node, ast.Name):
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
            self.require_number(left)
            self.require_number(right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                if right == 0:
                    raise ShyamLangError(f"Line {self.line_number}: Division by zero.")
                return left / right

        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            left = self.evaluate(node.left)
            right = self.evaluate(node.comparators[0])
            self.require_number(left)
            self.require_number(right)
            if isinstance(node.ops[0], ast.Gt):
                return left > right
            if isinstance(node.ops[0], ast.Lt):
                return left < right
            if isinstance(node.ops[0], ast.Eq):
                return left == right
            if isinstance(node.ops[0], ast.NotEq):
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


def parse_value(text: str, line_number: int, variables: dict[str, Value]) -> Value:
    if text.startswith('"'):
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


def run_source(source: str, output: Callable[[str], None] = print) -> None:
    variables: dict[str, Value] = {}

    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        line = strip_comment(raw_line).strip()
        if not line:
            continue

        parts = line.split(maxsplit=1)
        command = parts[0]
        argument = parts[1] if len(parts) == 2 else ""
        if command in {"create", "set", "remember", "change"}:
            pattern = {
                "create": CREATE_PATTERN,
                "set": SET_PATTERN,
                "remember": REMEMBER_PATTERN,
                "change": CHANGE_PATTERN,
            }[command]
            match = pattern.fullmatch(line)
            if not match:
                syntax = {
                    "create": "create name = expression",
                    "set": "set name = expression",
                    "remember": "remember name as value",
                    "change": "change name to value",
                }[command]
                raise ShyamLangError(
                    f"Line {line_number}: Invalid {command} syntax; expected {syntax}."
                )
            if command in {"set", "change"} and match.group(1) not in variables:
                raise ShyamLangError(
                    f"Line {line_number}: Variable '{match.group(1)}' is not defined."
                )
            name, value_text = match.groups()
            variables[name] = parse_value(value_text.strip(), line_number, variables)
        elif command in {"show", "say"}:
            value = parse_value(argument.strip(), line_number, variables)
            output(display_value(value))
        else:
            raise ShyamLangError(f"Line {line_number}: Unknown command '{command}'.")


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