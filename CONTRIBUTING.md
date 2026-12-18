# Contributing to ShyamLang

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
```

## Development Rules

- Preserve documented working syntax.
- Add tests for every implemented feature.
- Keep source line numbers in language errors.
- Do not use Python `eval()` or `exec()` for ShyamLang source.
- Restrict file access to the project directory.
- Document only verified behavior.
- Run the full suite before a commit.

## Test Command

```powershell
python -m unittest discover -s tests -v
```
