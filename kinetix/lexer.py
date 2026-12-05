from .tokens import Token
from .errors import KinetixSyntaxError


KEYWORDS = {
    "show": "SHOW",
    "check": "CHECK",
    "otherwise": "OTHERWISE",
    "repeat": "REPEAT",
    "while": "WHILE",
    "for": "FOR",
    "in": "IN",
    "func": "FUNC",
    "give": "GIVE",
    "break": "BREAK",
    "continue": "CONTINUE",
    "and": "AND",
    "or": "OR",
    "not": "NOT",
    "true": "BOOLEAN",
    "false": "BOOLEAN",
    "null": "NULL",
    "load": "LOAD",
}


class Lexer:
    def __init__(self, source):
        self.source = source
        self.position = 0
        self.line = 1
        self.column = 1
        self.tokens = []

    def current(self):
        if self.position >= len(self.source):
            return None
        return self.source[self.position]

    def peek(self):
        if self.position + 1 >= len(self.source):
            return None
        return self.source[self.position + 1]

    def advance(self):
        char = self.current()

        if char is None:
            return None

        self.position += 1

        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        return char

    def add_token(self, token_type, value, line, column):
        self.tokens.append(Token(token_type, value, line, column))

    def tokenize(self):
        while self.current() is not None:
            char = self.current()

            if char in " \t\r":
                self.advance()
                continue

            if char == "\n":
                self.add_token("NEWLINE", "\n", self.line, self.column)
                self.advance()
                continue

            if char == "#":
                while self.current() is not None and self.current() != "\n":
                    self.advance()
                continue

            if char == "$":
                self.read_variable()
                continue

            if char.isdigit():
                self.read_number()
                continue

            if char in "\"'":
                self.read_string()
                continue

            if char.isalpha() or char == "_":
                self.read_identifier()
                continue

            if char in "+-" and self.peek() == char:
                line, column = self.line, self.column
                operator = self.advance()
                self.advance()

                token_type = "PLUS_PLUS" if operator == "+" else "MINUS_MINUS"
                self.add_token(token_type, operator + operator, line, column)
                continue

            if char in "+-*/" and self.peek() == "=":
                line, column = self.line, self.column
                operator = self.advance()
                self.advance()

                token_types = {
                    "+": "PLUS_EQUALS",
                    "-": "MINUS_EQUALS",
                    "*": "MULTIPLY_EQUALS",
                    "/": "DIVIDE_EQUALS",
                }

                self.add_token(token_types[operator], operator + "=", line, column)
                continue

            if char == "=" and self.peek() == "=":
                line, column = self.line, self.column
                self.advance()
                self.advance()
                self.add_token("EQUAL_EQUAL", "==", line, column)
                continue

            if char == "!" and self.peek() == "=":
                line, column = self.line, self.column
                self.advance()
                self.advance()
                self.add_token("NOT_EQUAL", "!=", line, column)
                continue

            if char == ">" and self.peek() == "=":
                line, column = self.line, self.column
                self.advance()
                self.advance()
                self.add_token("GREATER_EQUAL", ">=", line, column)
                continue

            if char == "<" and self.peek() == "=":
                line, column = self.line, self.column
                self.advance()
                self.advance()
                self.add_token("LESS_EQUAL", "<=", line, column)
                continue

            if char in "+-*/%{}(),:.;":
                line, column = self.line, self.column
                self.advance()

                token_types = {
                    "+": "PLUS",
                    "-": "MINUS",
                    "*": "MULTIPLY",
                    "/": "DIVIDE",
                    "%": "MODULO",
                    "{": "LEFT_BRACE",
                    "}": "RIGHT_BRACE",
                    "(": "LEFT_PAREN",
                    ")": "RIGHT_PAREN",
                    ",": "COMMA",
                    ":": "COLON",
                    ".": "DOT",
                    ";": "SEMICOLON",
                }

                self.add_token(token_types[char], char, line, column)
                continue

            if char in "=<>":
                line, column = self.line, self.column
                self.advance()

                token_types = {
                    "=": "EQUALS",
                    ">": "GREATER",
                    "<": "LESS",
                }

                self.add_token(token_types[char], char, line, column)
                continue

            raise KinetixSyntaxError(
                f"Unexpected character {char!r}.",
                self.line,
                self.column
            )

        self.add_token("EOF", None, self.line, self.column)
        return self.tokens

    def read_variable(self):
        line, column = self.line, self.column
        self.advance()

        if self.current() is None or not (
            self.current().isalpha() or self.current() == "_"
        ):
            raise KinetixSyntaxError(
                "Expected a variable name after '$'.",
                line,
                column
            )

        name = ""

        while self.current() is not None and (
            self.current().isalnum() or self.current() == "_"
        ):
            name += self.advance()

        self.add_token("VARIABLE", name, line, column)

    def read_number(self):
        line, column = self.line, self.column
        number = ""

        while self.current() is not None and self.current().isdigit():
            number += self.advance()

        if self.current() == "." and self.peek() is not None and self.peek().isdigit():
            number += self.advance()

            while self.current() is not None and self.current().isdigit():
                number += self.advance()

        value = float(number) if "." in number else int(number)
        self.add_token("NUMBER", value, line, column)

    def read_string(self):
        line, column = self.line, self.column
        quote = self.advance()
        value = ""

        while self.current() is not None and self.current() != quote:
            if self.current() == "\\":
                self.advance()
                escaped = self.current()

                if escaped is None:
                    break

                escape_map = {
                    "n": "\n",
                    "t": "\t",
                    "r": "\r",
                    "\\": "\\",
                    "\"": "\"",
                    "'": "'",
                }

                value += escape_map.get(escaped, escaped)
                self.advance()
            else:
                value += self.advance()

        if self.current() is None:
            raise KinetixSyntaxError(
                "Unterminated string. Make sure the string has a closing quote.",
                line,
                column
            )

        self.advance()
        self.add_token("STRING", value, line, column)

    def read_identifier(self):
        line, column = self.line, self.column
        identifier = ""

        while self.current() is not None and (
            self.current().isalnum() or self.current() == "_"
        ):
            identifier += self.advance()

        token_type = KEYWORDS.get(identifier, "IDENTIFIER")

        if token_type == "BOOLEAN":
            value = identifier == "true"
        elif token_type == "NULL":
            value = None
        else:
            value = identifier

        self.add_token(token_type, value, line, column)