"""Source lexing helpers for ShyamLang."""


class LexerError(Exception):
    """A source-level lexical error."""

    def __init__(self, line: int, message: str):
        super().__init__(message)
        self.line = line
        self.message = message


def scan_line(text: str, line: int) -> str:
    """Strip comments and validate quoted strings in one source line."""
    quoted = False
    escaped = False

    for index, char in enumerate(text):
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char == "#":
            text = text[:index]
            break

    if quoted:
        raise LexerError(line, "Unterminated string literal.")

    return text


def lex_source(source: str) -> list[tuple[int, str]]:
    """Remove comments and blank lines while preserving source line numbers."""
    lines = []
    for number, raw in enumerate(source.splitlines(), 1):
        clean = scan_line(raw, number).strip()
        if clean:
            lines.append((number, clean))
    return lines
