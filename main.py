import sys
from pathlib import Path

from kinetix.lexer import Lexer
from kinetix.parser import Parser
from kinetix.interpreter import Interpreter
from kinetix.errors import KinetixError
from kinetix.__main__ import main

if __name__ == "__main__":
    raise SystemExit(main())


def run_file(file_path):
    if file_path.suffix.lower() != ".knx":
        print("Kinetix Error: Kinetix files must use the .knx extension.")
        return 1

    if not file_path.is_file():
        print(f"Kinetix Error: File '{file_path}' does not exist.")
        return 1

    try:
        source = file_path.read_text(encoding="utf-8")

        lexer = Lexer(source)
        tokens = lexer.tokenize()

        parser = Parser(tokens)
        program = parser.parse()

        interpreter = Interpreter()
        interpreter.run(program)

        return 0

    except KinetixError as error:
        location = ""

        if error.line is not None:
            location = f" at line {error.line}"

            if error.column is not None:
                location += f", column {error.column}"

        print(f"Kinetix Error{location}: {error.message}")
        return 1

    except UnicodeDecodeError:
        print("Kinetix Error: Could not read the file as UTF-8.")
        return 1


def main():
    if len(sys.argv) == 2 and sys.argv[1] in ("--help", "-h"):
        print("Kinetix Programming Language")
        print()
        print("Usage: kinetix <file.knx>")
        print()
        print("Options:")
        print("  -h, --help    Show this help message")
        return 0

    if len(sys.argv) != 2:
        print("Kinetix Error: Please provide a .knx file.")
        print("Usage: kinetix <file.knx>")
        print("Run 'kinetix --help' for more information.")
        return 1

    return run_file(Path(sys.argv[1]))


if __name__ == "__main__":
    sys.exit(main())