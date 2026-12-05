class Node:
    def __init__(self, line=None, column=None):
        self.line = line
        self.column = column


class Expression(Node):
    pass


class Statement(Node):
    pass


class Program(Node):
    def __init__(self, statements, line=None, column=None):
        super().__init__(line, column)
        self.statements = statements


class NumberLiteral(Expression):
    def __init__(self, value, line=None, column=None):
        super().__init__(line, column)
        self.value = value


class StringLiteral(Expression):
    def __init__(self, value, line=None, column=None):
        super().__init__(line, column)
        self.value = value


class BooleanLiteral(Expression):
    def __init__(self, value, line=None, column=None):
        super().__init__(line, column)
        self.value = value


class NullLiteral(Expression):
    def __init__(self, line=None, column=None):
        super().__init__(line, column)


class Variable(Expression):
    def __init__(self, name, line=None, column=None):
        super().__init__(line, column)
        self.name = name


class ListLiteral(Expression):
    def __init__(self, elements, line=None, column=None):
        super().__init__(line, column)
        self.elements = elements


class UnaryExpression(Expression):
    def __init__(self, operator, operand, line=None, column=None):
        super().__init__(line, column)
        self.operator = operator
        self.operand = operand


class BinaryExpression(Expression):
    def __init__(self, left, operator, right, line=None, column=None):
        super().__init__(line, column)
        self.left = left
        self.operator = operator
        self.right = right


class Assignment(Statement):
    def __init__(self, name, value, declared_type=None, line=None, column=None):
        super().__init__(line, column)
        self.name = name
        self.value = value
        self.declared_type = declared_type


class ShowStatement(Statement):
    def __init__(self, expression, line=None, column=None):
        super().__init__(line, column)
        self.expression = expression


class Block(Statement):
    def __init__(self, statements, line=None, column=None):
        super().__init__(line, column)
        self.statements = statements


class CheckStatement(Statement):
    def __init__(self, condition, body, otherwise_body=None, line=None, column=None):
        super().__init__(line, column)
        self.condition = condition
        self.body = body
        self.otherwise_body = otherwise_body


class WhileStatement(Statement):
    def __init__(self, condition, body, line=None, column=None):
        super().__init__(line, column)
        self.condition = condition
        self.body = body


class RepeatStatement(Statement):
    def __init__(self, count, body, line=None, column=None):
        super().__init__(line, column)
        self.count = count
        self.body = body


class CallExpression(Expression):
    def __init__(self, name, arguments, line=None, column=None):
        super().__init__(line, column)
        self.name = name
        self.arguments = arguments


class LoadStatement(Statement):
    def __init__(self, module, line=None, column=None):
        super().__init__(line, column)
        self.module = module


class ExpressionStatement(Statement):
    def __init__(self, expression, line=None, column=None):
        super().__init__(line, column)
        self.expression = expression


class FunctionDefinition(Statement):
    def __init__(self, name, parameters, body, line=None, column=None):
        super().__init__(line, column)
        self.name = name
        self.parameters = parameters
        self.body = body


class ReturnStatement(Statement):
    def __init__(self, expression, line=None, column=None):
        super().__init__(line, column)
        self.expression = expression


class ForStatement(Statement):
    def __init__(self, variable, iterable, body, line=None, column=None):
        super().__init__(line, column)
        self.variable = variable
        self.iterable = iterable
        self.body = body

class PropertyAccess(Expression):
    def __init__(self, object, name, line=None, column=None):
        super().__init__(line, column)
        self.object = object
        self.name = name


class MethodCallExpression(Expression):
    def __init__(self, object, name, arguments, line=None, column=None):
        super().__init__(line, column)
        self.object = object
        self.name = name
        self.arguments = arguments