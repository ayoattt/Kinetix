from .nodes import (
    Program,
    NumberLiteral,
    StringLiteral,
    BooleanLiteral,
    NullLiteral,
    Variable,
    ListLiteral,
    UnaryExpression,
    BinaryExpression,
    Assignment,
    ShowStatement,
    Block,
    CheckStatement,
    WhileStatement,
    RepeatStatement,
    ForStatement,
    CallExpression,
    LoadStatement,
    ExpressionStatement,
    FunctionDefinition,
    ReturnStatement,
    PropertyAccess,
    MethodCallExpression,
)
from .errors import KinetixSyntaxError


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def current(self):
        if self.position >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[self.position]

    def peek(self):
        if self.position + 1 >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[self.position + 1]

    def advance(self):
        token = self.current()

        if token.type != "EOF":
            self.position += 1

        return token

    def check(self, token_type):
        return self.current().type == token_type

    def match(self, *token_types):
        if self.current().type in token_types:
            return self.advance()
        return None

    def expect(self, token_type, message=None):
        if self.check(token_type):
            return self.advance()

        token = self.current()
        description = message or f"Expected {token_type}, but found {token.type}"

        raise KinetixSyntaxError(
            description,
            token.line,
            token.column
        )

    def mark(self, node, token):
        if node.line is None:
            node.line = token.line
        if node.column is None:
            node.column = token.column
        return node

    def skip_separators(self):
        while self.match("NEWLINE", "SEMICOLON"):
            pass

    def parse(self):
        statements = []
        start = self.current()

        self.skip_separators()

        while not self.check("EOF"):
            statements.append(self.parse_statement())
            self.skip_separators()

        return Program(statements, start.line, start.column)

    def parse_statement(self):
        token = self.current()

        if self.check("VARIABLE"):
            if self.peek().type == "DOT":
                expression = self.parse_expression()
                return self.mark(ExpressionStatement(expression), token)

            return self.mark(self.parse_assignment(), token)

        if self.match("SHOW"):
            return self.mark(self.parse_show(), token)

        if self.match("CHECK"):
            return self.mark(self.parse_check(), token)

        if self.match("WHILE"):
            return self.mark(self.parse_while(), token)

        if self.match("REPEAT"):
            return self.mark(self.parse_repeat(), token)

        if self.match("FOR"):
            return self.mark(self.parse_for(), token)

        if self.match("LOAD"):
            return self.mark(self.parse_load(), token)

        if self.match("FUNC"):
            return self.mark(self.parse_function(), token)

        if self.match("GIVE"):
            return self.mark(self.parse_return(), token)

        if self.check("IDENTIFIER"):
            expression = self.parse_expression()
            return self.mark(ExpressionStatement(expression), token)

        raise KinetixSyntaxError(
            f"Unexpected {token.type}.",
            token.line,
            token.column
        )

    def parse_assignment(self):
        variable_token = self.expect("VARIABLE")
        name = variable_token.value
        declared_type = None

        if self.match("COLON"):
            declared_type = self.expect(
                "IDENTIFIER",
                "Expected a type name after ':'."
            ).value

            self.expect(
                "EQUALS",
                "Expected '=' in variable declaration."
            )

            value = self.parse_expression()

            return Assignment(name, value, declared_type)

        operator = self.match(
            "EQUALS",
            "PLUS_EQUALS",
            "MINUS_EQUALS",
            "MULTIPLY_EQUALS",
            "DIVIDE_EQUALS",
            "PLUS_PLUS",
            "MINUS_MINUS"
        )

        if operator is None:
            token = self.current()
            raise KinetixSyntaxError(
                "Expected an assignment operator such as '=', '+=', '-=', '*=', '/=', '++', or '--'.",
                token.line,
                token.column
            )

        if operator.type in ("PLUS_PLUS", "MINUS_MINUS"):
            operators = {
                "PLUS_PLUS": "PLUS",
                "MINUS_MINUS": "MINUS",
            }

            value = BinaryExpression(
                Variable(
                    name,
                    variable_token.line,
                    variable_token.column
                ),
                operators[operator.type],
                NumberLiteral(
                    1,
                    variable_token.line,
                    variable_token.column
                ),
                variable_token.line,
                variable_token.column
            )
        else:
            value = self.parse_expression()

            if operator.type != "EQUALS":
                operators = {
                    "PLUS_EQUALS": "PLUS",
                    "MINUS_EQUALS": "MINUS",
                    "MULTIPLY_EQUALS": "MULTIPLY",
                    "DIVIDE_EQUALS": "DIVIDE",
                }

                value = BinaryExpression(
                    Variable(
                        name,
                        variable_token.line,
                        variable_token.column
                    ),
                    operators[operator.type],
                    value,
                    variable_token.line,
                    variable_token.column
                )

        return Assignment(name, value, declared_type)

    def parse_show(self):
        expression = self.parse_expression()
        return ShowStatement(expression)

    def parse_load(self):
        module = self.expect(
            "STRING",
            "Expected a module name after 'load'."
        ).value

        return LoadStatement(module)

    def parse_function(self):
        name = self.expect(
            "IDENTIFIER",
            "Expected a function name after 'func'."
        ).value

        self.expect("LEFT_PAREN", "Expected '(' after function name.")

        parameters = []

        if not self.check("RIGHT_PAREN"):
            parameters.append(
                self.expect("VARIABLE", "Expected a parameter name.").value
            )

            while self.match("COMMA"):
                parameters.append(
                    self.expect("VARIABLE", "Expected a parameter name.").value
                )

        self.expect("RIGHT_PAREN", "Expected ')' after function parameters.")

        body = self.parse_block()

        return FunctionDefinition(name, parameters, body)

    def parse_return(self):
        expression = self.parse_expression()
        return ReturnStatement(expression)

    def parse_check(self):
        condition = self.parse_expression()
        body = self.parse_block()

        self.skip_separators()

        otherwise_body = None

        if self.match("OTHERWISE"):
            otherwise_body = self.parse_block()

        return CheckStatement(condition, body, otherwise_body)

    def parse_while(self):
        condition = self.parse_expression()
        body = self.parse_block()

        return WhileStatement(condition, body)

    def parse_repeat(self):
        count = self.parse_expression()
        body = self.parse_block()

        return RepeatStatement(count, body)

    def parse_for(self):
        variable = self.expect(
            "VARIABLE",
            "Expected a variable after 'for'."
        ).value

        self.expect("IN", "Expected 'in' after the loop variable.")

        iterable = self.parse_expression()
        body = self.parse_block()

        return ForStatement(variable, iterable, body)

    def parse_block(self):
        start = self.expect("LEFT_BRACE", "Expected '{' to begin a code block.")
        statements = []

        self.skip_separators()

        while not self.check("RIGHT_BRACE"):
            if self.check("EOF"):
                token = self.current()
                raise KinetixSyntaxError(
                    "Unclosed code block. Expected '}'.",
                    token.line,
                    token.column
                )

            statements.append(self.parse_statement())
            self.skip_separators()

        self.expect("RIGHT_BRACE")

        return Block(statements, start.line, start.column)

    def parse_expression(self):
        token = self.current()
        expression = self.parse_or()
        return self.mark(expression, token)

    def parse_or(self):
        expression = self.parse_and()

        while self.match("OR"):
            operator = self.tokens[self.position - 1].type
            right = self.parse_and()
            expression = self.mark(
                BinaryExpression(expression, operator, right),
                self.tokens[self.position - 1]
            )

        return expression

    def parse_and(self):
        expression = self.parse_equality()

        while self.match("AND"):
            operator = self.tokens[self.position - 1].type
            right = self.parse_equality()
            expression = BinaryExpression(expression, operator, right)
            self.mark(expression, self.tokens[self.position - 1])

        return expression

    def parse_equality(self):
        expression = self.parse_comparison()

        while self.match("EQUAL_EQUAL", "NOT_EQUAL"):
            operator = self.tokens[self.position - 1].type
            right = self.parse_comparison()
            expression = BinaryExpression(expression, operator, right)
            self.mark(expression, self.tokens[self.position - 1])

        return expression

    def parse_comparison(self):
        expression = self.parse_addition()

        while self.match(
            "GREATER",
            "GREATER_EQUAL",
            "LESS",
            "LESS_EQUAL"
        ):
            operator = self.tokens[self.position - 1].type
            right = self.parse_addition()
            expression = BinaryExpression(expression, operator, right)
            self.mark(expression, self.tokens[self.position - 1])

        return expression

    def parse_addition(self):
        expression = self.parse_multiplication()

        while self.match("PLUS", "MINUS"):
            operator = self.tokens[self.position - 1].type
            right = self.parse_multiplication()
            expression = BinaryExpression(expression, operator, right)
            self.mark(expression, self.tokens[self.position - 1])

        return expression

    def parse_multiplication(self):
        expression = self.parse_unary()

        while self.match("MULTIPLY", "DIVIDE", "MODULO"):
            operator = self.tokens[self.position - 1].type
            right = self.parse_unary()
            expression = BinaryExpression(expression, operator, right)
            self.mark(expression, self.tokens[self.position - 1])

        return expression

    def parse_unary(self):
        token = self.current()

        if self.match("MINUS", "NOT"):
            operator = token.type
            operand = self.parse_unary()
            return UnaryExpression(
                operator,
                operand,
                token.line,
                token.column
            )

        return self.parse_primary()

    def parse_primary(self):
        token = self.current()

        if self.match("NUMBER"):
            return NumberLiteral(token.value, token.line, token.column)

        if self.match("STRING"):
            return StringLiteral(token.value, token.line, token.column)

        if self.match("BOOLEAN"):
            return BooleanLiteral(token.value, token.line, token.column)

        if self.match("NULL"):
            return NullLiteral(token.line, token.column)

        if self.match("VARIABLE"):
            expression = Variable(token.value, token.line, token.column)

            while self.match("DOT"):
                member = self.expect(
                    "IDENTIFIER",
                    "Expected a property or method name after '.'."
                )

                if self.match("LEFT_PAREN"):
                    arguments = []

                    if not self.check("RIGHT_PAREN"):
                        arguments.append(self.parse_expression())

                        while self.match("COMMA"):
                            arguments.append(self.parse_expression())

                    self.expect(
                        "RIGHT_PAREN",
                        "Expected ')' after method arguments."
                    )

                    expression = MethodCallExpression(
                        expression,
                        member.value,
                        arguments,
                        token.line,
                        token.column
                    )
                else:
                    expression = PropertyAccess(
                        expression,
                        member.value,
                        token.line,
                        token.column
                    )

            return expression

        if self.match("IDENTIFIER"):
            name = token.value

            while self.match("DOT"):
                name += "." + self.expect(
                    "IDENTIFIER",
                    "Expected a name after '.'."
                ).value

            if not self.match("LEFT_PAREN"):
                raise KinetixSyntaxError(
                    "Expected '(' after function name.",
                    token.line,
                    token.column
                )

            arguments = []

            if not self.check("RIGHT_PAREN"):
                arguments.append(self.parse_expression())

                while self.match("COMMA"):
                    arguments.append(self.parse_expression())

            self.expect("RIGHT_PAREN", "Expected ')' after function arguments.")

            return CallExpression(
                name,
                arguments,
                token.line,
                token.column
            )

        if self.match("LEFT_PAREN"):
            if self.match("RIGHT_PAREN"):
                return ListLiteral([], token.line, token.column)

            first = self.parse_expression()

            if self.match("COMMA"):
                elements = [first]

                while not self.check("RIGHT_PAREN"):
                    elements.append(self.parse_expression())

                    if not self.match("COMMA"):
                        break

                self.expect("RIGHT_PAREN", "Expected ')' after list items.")
                return ListLiteral(elements, token.line, token.column)

            self.expect("RIGHT_PAREN", "Expected ')' after expression.")
            return first

        raise KinetixSyntaxError(
            "Expected an expression.",
            token.line,
            token.column
        )