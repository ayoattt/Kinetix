import argparse
from pathlib import Path

from .lexer import Lexer
from .parser import Parser
from .interpreter import Interpreter
from .errors import KinetixError, KinetixSyntaxError


VERSION = "0.1.0"


def run_file(file_path):
    path = Path(file_path)

    if not path.exists():
        print(f"Kinetix error: File not found: {path}")
        return 1

    if not path.is_file():
        print(f"Kinetix error: Not a file: {path}")
        return 1

    if path.suffix.lower() != ".knx":
        print("Kinetix error: Kinetix files must use the .knx extension.")
        return 1

    try:
        source = path.read_text(encoding="utf-8")
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()
        interpreter = Interpreter()
        interpreter.run(program)
        return 0

    except KinetixError as error:
        if isinstance(error, KinetixSyntaxError):
            title = "Kinetix Syntax Error"
        else:
            title = "Kinetix Runtime Error"

        print()
        print(title)
        print()
        print(f"File: {path}")

        if error.line is not None:
            print(f"Line: {error.line}")

        if error.column is not None:
            print(f"Column: {error.column}")

        print()
        print(error.message)
        return 1

    except UnicodeDecodeError:
        print(f"Kinetix error: Could not read '{path}' as UTF-8.")
        return 1

    except OSError as error:
        print(f"Kinetix error: Could not open '{path}': {error}")
        return 1


def main():
    parser = argparse.ArgumentParser(
        prog="kinetix",
        description="The Kinetix programming language interpreter.",
        epilog="Example: kinetix examples/functions.knx"
    )

    parser.add_argument(
        "file",
        nargs="?",
        help="The .knx file you want to run."
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"Kinetix {VERSION}"
    )

    arguments = parser.parse_args()

    if arguments.file is None:
        parser.print_help()
        return 0

    return run_file(arguments.file)


if __name__ == "__main__":
    raise SystemExit(main())