import argparse
import ast
import re
import sys
from pathlib import Path
from typing import Callable


CREATE_PATTERN = re.compile(r"create\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)")
IDENTIFIER_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
INTEGER_PATTERN = re.compile(r"[+-]?\d+")
STRING_PATTERN = re.compile(r'"(?:\\.|[^"\\])*"')


class ShyamLangError(Exception):
    pass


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


def parse_value(text: str, line_number: int) -> str | int | bool:
    if text.startswith('"'):
        return parse_string(text, line_number)
    if text == "true":
        return True
    if text == "false":
        return False
    if INTEGER_PATTERN.fullmatch(text):
        try:
            return int(text)
        except ValueError:
            raise ShyamLangError(f"Line {line_number}: Invalid integer literal.") from None
    raise ShyamLangError(
        f"Line {line_number}: Expected a quoted string, integer, true, or false."
    )


def display_value(value: str | int | bool) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def run_source(source: str, output: Callable[[str], None] = print) -> None:
    variables: dict[str, str | int | bool] = {}

    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue

        parts = line.split(maxsplit=1)
        command = parts[0]
        argument = parts[1] if len(parts) == 2 else ""
        if command == "create":
            match = CREATE_PATTERN.fullmatch(line)
            if not match:
                raise ShyamLangError(
                    f"Line {line_number}: Invalid create syntax; expected create name = value."
                )
            name, value_text = match.groups()
            variables[name] = parse_value(value_text.strip(), line_number)
        elif command == "show":
            value_text = argument.strip()
            if value_text.startswith('"'):
                value = parse_string(value_text, line_number)
            elif IDENTIFIER_PATTERN.fullmatch(value_text):
                if value_text not in variables:
                    raise ShyamLangError(
                        f"Line {line_number}: Variable '{value_text}' is not defined."
                    )
                value = display_value(variables[value_text])
            else:
                raise ShyamLangError(
                    f"Line {line_number}: Invalid show syntax; expected a string or variable name."
                )
            output(value if isinstance(value, str) else display_value(value))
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