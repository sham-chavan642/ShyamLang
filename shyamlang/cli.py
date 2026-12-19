import argparse
import sys
from pathlib import Path

try:
    from main import ShyamLangError, run_source
except ModuleNotFoundError:
    from ShyamLang.main import ShyamLangError, run_source

from . import __version__


def _read_source(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        detail = error.strerror or str(error)
        raise ShyamLangError(f"Cannot read '{path}': {detail}.")


def _run_file(path: Path) -> int:
    if not path.exists():
        print(f"Error: file '{path}' does not exist.", file=sys.stderr)
        return 1
    if not path.is_file():
        print(f"Error: '{path}' is not a file.", file=sys.stderr)
        return 1
    if path.suffix.lower() != ".shyam":
        print(f"Error: '{path}' is not a .shyam source file.", file=sys.stderr)
        return 1
    try:
        run_source(_read_source(path))
        return 0
    except ShyamLangError as error:
        print(error, file=sys.stderr)
        return 1


def _check_file(path: Path) -> int:
    if not path.exists():
        print(f"Error: file '{path}' does not exist.", file=sys.stderr)
        return 1
    try:
        run_source(
            _read_source(path),
            output=lambda _value: None,
            input_fn=lambda _prompt: "",
        )
        print(f"OK: {path}")
        return 0
    except ShyamLangError as error:
        print(error, file=sys.stderr)
        return 1


def _init_project(name: str) -> int:
    project = Path(name)
    if project.exists():
        print(f"Error: '{project}' already exists.", file=sys.stderr)
        return 1
    project.mkdir(parents=True)
    (project / "hello.shyam").write_text('show "Hello from ShyamLang"\n', encoding="utf-8")
    (project / "shyam.json").write_text('{\n  "name": "' + name.replace('\\', '/').rsplit('/', 1)[-1] + '\",\n  "version": "1.0.0"\n}\n', encoding="utf-8")
    print(f"Created ShyamLang project: {project}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="shyam",
        description="Run and manage ShyamLang source programs.",
    )
    parser.add_argument("--version", action="version", version=f"ShyamLang {__version__}")
    subcommands = parser.add_subparsers(dest="command")

    run_parser = subcommands.add_parser("run", help="Run a .shyam source file")
    run_parser.add_argument("file", type=Path)

    check_parser = subcommands.add_parser("check", help="Validate a .shyam source file without output")
    check_parser.add_argument("file", type=Path)

    init_parser = subcommands.add_parser("init", help="Create a new ShyamLang project")
    init_parser.add_argument("name", help="Project directory name")
    return parser


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)

    # Preserve the original `main.py file.shyam` interface.
    if args and args[0].lower() not in ("run", "check", "init", "--help", "-h", "--version"):
        if args[0].startswith("-"):
            parser = build_parser()
            parser.print_help(sys.stderr)
            return 2
        args = ["run", *args]

    parser = build_parser()
    parsed = parser.parse_args(args)
    if parsed.command == "run":
        return _run_file(parsed.file)
    if parsed.command == "check":
        return _check_file(parsed.file)
    if parsed.command == "init":
        return _init_project(parsed.name)
    parser.print_help()
    return 0
