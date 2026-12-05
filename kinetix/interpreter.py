import re

from .errors import KinetixRuntimeError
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

from .standard_library import (
    file as file_module,
    game as game_module,
    math as math_module,
    random as random_module,
    time as time_module,
)


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class Interpreter:
    def __init__(self):
        self.variables = {}
        self.variable_types = {}
        self.local_scopes = []
        self.local_type_scopes = []
        self.functions = {}
        self.modules = {}
        self.available_modules = {
            "file": file_module,
            "game": game_module,
            "math": math_module,
            "random": random_module,
            "time": time_module,
        }

    def run(self, program):
        if not isinstance(program, Program):
            raise KinetixRuntimeError("Expected a Kinetix program.")

        for statement in program.statements:
            self.execute(statement)

    def _attach_location(self, error, node):
        if error.line is None and getattr(node, "line", None) is not None:
            error.line = node.line
        if error.column is None and getattr(node, "column", None) is not None:
            error.column = node.column
        return error

    def execute(self, node):
        try:
            return self._execute(node)
        except KinetixRuntimeError as error:
            self._attach_location(error, node)
            raise

    def _execute(self, node):
        if isinstance(node, Program):
            for statement in node.statements:
                self.execute(statement)
            return

        if isinstance(node, Assignment):
            value = self.evaluate(node.value)

            if self.local_scopes:
                scope = self.local_scopes[-1]
                type_scope = self.local_type_scopes[-1]
            else:
                scope = self.variables
                type_scope = self.variable_types

            existing_type = type_scope.get(node.name)

            if node.declared_type is not None:
                if existing_type is not None and existing_type != node.declared_type:
                    raise KinetixRuntimeError(
                        f"Variable '${node.name}' is already declared as "
                        f"'{existing_type}' and cannot be changed to "
                        f"'{node.declared_type}'."
                    )

                self.validate_type(node.name, value, node.declared_type)
                type_scope[node.name] = node.declared_type

            elif existing_type is not None:
                self.validate_type(node.name, value, existing_type)

            scope[node.name] = value
            return

        if isinstance(node, ShowStatement):
            value = self.evaluate(node.expression)

            if isinstance(value, str):
                value = self.interpolate(value)

            print(self.format_value(value))
            return

        if isinstance(node, ExpressionStatement):
            self.evaluate(node.expression)
            return

        if isinstance(node, FunctionDefinition):
            if node.name in self.functions:
                raise KinetixRuntimeError(
                    f"Function '{node.name}' has already been defined."
                )

            self.functions[node.name] = node
            return

        if isinstance(node, ReturnStatement):
            if not self.local_scopes:
                raise KinetixRuntimeError(
                    "'give' can only be used inside a function."
                )

            raise ReturnSignal(self.evaluate(node.expression))

        if isinstance(node, LoadStatement):
            if node.module not in self.available_modules:
                raise KinetixRuntimeError(
                    f"Unknown module '{node.module}'."
                )

            self.modules[node.module] = self.available_modules[node.module]
            return

        if isinstance(node, CheckStatement):
            condition = self.evaluate(node.condition)
            self.require_boolean(condition)

            if condition:
                self.execute(node.body)
            elif node.otherwise_body is not None:
                self.execute(node.otherwise_body)
            return

        if isinstance(node, WhileStatement):
            while True:
                condition = self.evaluate(node.condition)
                self.require_boolean(condition)

                if not condition:
                    break

                self.execute(node.body)
            return

        if isinstance(node, RepeatStatement):
            count = self.evaluate(node.count)

            if isinstance(count, bool) or not isinstance(count, int):
                raise KinetixRuntimeError(
                    "The repeat count must be a whole number."
                )

            if count < 0:
                raise KinetixRuntimeError(
                    "The repeat count cannot be negative."
                )

            for _ in range(count):
                self.execute(node.body)
            return

        if isinstance(node, ForStatement):
            iterable = self.evaluate(node.iterable)

            if not isinstance(iterable, (list, str)):
                raise KinetixRuntimeError(
                    "A for loop requires a list or string to iterate over."
                )

            scope = self.local_scopes[-1] if self.local_scopes else self.variables
            variable = node.variable
            previous_value = scope.get(variable)
            previously_existed = variable in scope

            try:
                for item in iterable:
                    scope[variable] = item
                    self.execute(node.body)
            finally:
                if previously_existed:
                    scope[variable] = previous_value
                else:
                    scope.pop(variable, None)

            return

        if isinstance(node, Block):
            for statement in node.statements:
                self.execute(statement)
            return

        raise KinetixRuntimeError(
            f"Cannot execute unsupported node: {type(node).__name__}"
        )

    def evaluate(self, node):
        try:
            return self._evaluate(node)
        except KinetixRuntimeError as error:
            self._attach_location(error, node)
            raise

    def _evaluate(self, node):
        if isinstance(node, NumberLiteral):
            return node.value

        if isinstance(node, StringLiteral):
            return node.value

        if isinstance(node, BooleanLiteral):
            return node.value

        if isinstance(node, NullLiteral):
            return None

        if isinstance(node, Variable):
            return self.get_variable(node.name)

        if isinstance(node, PropertyAccess):
            return self.evaluate_property(node)

        if isinstance(node, MethodCallExpression):
            return self.evaluate_method_call(node)

        if isinstance(node, ListLiteral):
            return [self.evaluate(element) for element in node.elements]

        if isinstance(node, UnaryExpression):
            operand = self.evaluate(node.operand)

            if node.operator == "MINUS":
                if isinstance(operand, bool) or not isinstance(operand, (int, float)):
                    raise KinetixRuntimeError(
                        "The minus operator requires a number."
                    )
                return -operand

            if node.operator == "NOT":
                self.require_boolean(operand)
                return not operand

        if isinstance(node, BinaryExpression):
            return self.evaluate_binary(node)

        if isinstance(node, CallExpression):
            return self.evaluate_call(node)

        raise KinetixRuntimeError(
            f"Cannot evaluate unsupported expression: {type(node).__name__}"
        )

    def get_variable(self, name):
        for scope in reversed(self.local_scopes):
            if name in scope:
                return scope[name]

        if name in self.variables:
            return self.variables[name]

        raise KinetixRuntimeError(
            f"Unknown variable '${name}'. "
            "Make sure it has been created before using it."
        )

    def evaluate_property(self, node):
        value = self.evaluate(node.object)

        if node.name == "length":
            if isinstance(value, (list, str)):
                return len(value)

            raise KinetixRuntimeError(
                f"Property '.{node.name}' requires a list or string."
            )

        if isinstance(value, list):
            raise KinetixRuntimeError(
                f"Unknown list property '.{node.name}'."
            )

        if isinstance(value, str):
            raise KinetixRuntimeError(
                f"Unknown string property '.{node.name}'."
            )

        raise KinetixRuntimeError(
            f"Property '.{node.name}' cannot be used on {self.type_name(value)}."
        )

    def evaluate_method_call(self, node):
        value = self.evaluate(node.object)
        arguments = [self.evaluate(argument) for argument in node.arguments]

        if isinstance(value, str):
            if node.name == "uppercase":
                if arguments:
                    raise KinetixRuntimeError(
                        "uppercase() does not accept any arguments."
                    )
                return value.upper()

            if node.name == "lowercase":
                if arguments:
                    raise KinetixRuntimeError(
                        "lowercase() does not accept any arguments."
                    )
                return value.lower()

            if node.name == "replace":
                if len(arguments) != 2:
                    raise KinetixRuntimeError(
                        "replace() requires two arguments: the text to find and its replacement."
                    )

                if not all(isinstance(argument, str) for argument in arguments):
                    raise KinetixRuntimeError(
                        "Both replace() arguments must be strings."
                    )

                return value.replace(arguments[0], arguments[1])

            if node.name == "contains":
                if len(arguments) != 1:
                    raise KinetixRuntimeError(
                        "contains() requires exactly one argument."
                    )

                if not isinstance(arguments[0], str):
                    raise KinetixRuntimeError(
                        "The contains() argument must be a string."
                    )

                return arguments[0] in value

            raise KinetixRuntimeError(
                f"Unknown string method '.{node.name}()'."
            )

        if not isinstance(value, list):
            raise KinetixRuntimeError(
                f"Method '.{node.name}()' cannot be used on {self.type_name(value)}."
            )

        if node.name == "add":
            if len(arguments) != 1:
                raise KinetixRuntimeError(
                    "add() requires exactly one argument."
                )

            value.append(arguments[0])
            return None

        if node.name == "remove":
            if len(arguments) != 1:
                raise KinetixRuntimeError(
                    "remove() requires exactly one argument."
                )

            if arguments[0] not in value:
                raise KinetixRuntimeError(
                    f"Cannot remove '{arguments[0]}': it is not in the list."
                )

            value.remove(arguments[0])
            return None

        if node.name == "get":
            if len(arguments) != 1:
                raise KinetixRuntimeError(
                    "get() requires exactly one argument: an index."
                )

            index = arguments[0]

            if isinstance(index, bool) or not isinstance(index, int):
                raise KinetixRuntimeError(
                    "The list index must be a whole number."
                )

            if index < 0 or index >= len(value):
                raise KinetixRuntimeError(
                    f"List index {index} is out of range."
                )

            return value[index]

        if node.name == "set":
            if len(arguments) != 2:
                raise KinetixRuntimeError(
                    "set() requires two arguments: an index and a value."
                )

            index = arguments[0]

            if isinstance(index, bool) or not isinstance(index, int):
                raise KinetixRuntimeError(
                    "The list index must be a whole number."
                )

            if index < 0 or index >= len(value):
                raise KinetixRuntimeError(
                    f"List index {index} is out of range."
                )

            value[index] = arguments[1]
            return None

        if node.name == "contains":
            if len(arguments) != 1:
                raise KinetixRuntimeError(
                    "contains() requires exactly one argument."
                )

            return arguments[0] in value

        if node.name == "clear":
            if len(arguments) != 0:
                raise KinetixRuntimeError(
                    "clear() does not accept any arguments."
                )

            value.clear()
            return None

        raise KinetixRuntimeError(
            f"Unknown list method '.{node.name}()'."
        )

    def evaluate_call(self, node):
        arguments = [self.evaluate(argument) for argument in node.arguments]

        if node.name == "ask":
            if len(arguments) != 1:
                raise KinetixRuntimeError(
                    "ask() requires exactly one argument: a prompt."
                )

            prompt = arguments[0]

            if not isinstance(prompt, str):
                raise KinetixRuntimeError(
                    "The ask() prompt must be a string."
                )

            try:
                return input(prompt + " ")
            except EOFError:
                raise KinetixRuntimeError(
                    "Input ended before you entered an answer."
                )

        if "." in node.name:
            module_name, function_name = node.name.split(".", 1)

            if module_name not in self.modules:
                raise KinetixRuntimeError(
                    f"Module '{module_name}' has not been loaded. "
                    f"Add 'load \"{module_name}\"' before using it."
                )

            module = self.modules[module_name]
            function = getattr(module, function_name, None)

            if function is None or not callable(function):
                raise KinetixRuntimeError(
                    f"Unknown function '{function_name}' in module '{module_name}'."
                )

            try:
                return function(*arguments)
            except KinetixRuntimeError:
                raise
            except (
                ValueError,
                TypeError,
                FileNotFoundError,
                FileExistsError,
                PermissionError,
            ) as error:
                raise KinetixRuntimeError(str(error))

        if node.name not in self.functions:
            raise KinetixRuntimeError(
                f"Unknown function '{node.name}'."
            )

        definition = self.functions[node.name]

        if len(arguments) != len(definition.parameters):
            raise KinetixRuntimeError(
                f"Function '{node.name}' expects "
                f"{len(definition.parameters)} argument(s), "
                f"but received {len(arguments)}."
            )

        scope = dict(zip(definition.parameters, arguments))
        self.local_scopes.append(scope)
        self.local_type_scopes.append({})

        try:
            self.execute(definition.body)
        except ReturnSignal as signal:
            return signal.value
        finally:
            self.local_scopes.pop()
            self.local_type_scopes.pop()

        return None

    def evaluate_binary(self, node):
        left = self.evaluate(node.left)

        if node.operator == "AND":
            self.require_boolean(left)
            if not left:
                return False

        if node.operator == "OR":
            self.require_boolean(left)
            if left:
                return True

        right = self.evaluate(node.right)

        if node.operator in ("AND", "OR"):
            self.require_boolean(right)
            return right

        operations = {
            "PLUS": lambda: self.add(left, right),
            "MINUS": lambda: left - right,
            "MULTIPLY": lambda: left * right,
            "DIVIDE": lambda: left / right,
            "MODULO": lambda: left % right,
            "EQUAL_EQUAL": lambda: left == right,
            "NOT_EQUAL": lambda: left != right,
            "GREATER": lambda: left > right,
            "GREATER_EQUAL": lambda: left >= right,
            "LESS": lambda: left < right,
            "LESS_EQUAL": lambda: left <= right,
        }

        operation = operations.get(node.operator)

        if operation is None:
            raise KinetixRuntimeError(
                f"Unknown operator: {node.operator}"
            )

        try:
            return operation()
        except ZeroDivisionError:
            raise KinetixRuntimeError(
                "You cannot divide a number by zero."
            )
        except TypeError:
            raise KinetixRuntimeError(
                f"Operator {node.operator} cannot be used with "
                f"{type(left).__name__} and {type(right).__name__}."
            )

    def add(self, left, right):
        if isinstance(left, str) and isinstance(right, str):
            return left + right

        if (
            isinstance(left, (int, float))
            and not isinstance(left, bool)
            and isinstance(right, (int, float))
            and not isinstance(right, bool)
        ):
            return left + right

        if isinstance(left, list) and isinstance(right, list):
            return left + right

        raise KinetixRuntimeError(
            "The + operator requires two strings, two numbers, or two lists."
        )

    def require_boolean(self, value):
        if not isinstance(value, bool):
            raise KinetixRuntimeError(
                "This condition must evaluate to true or false."
            )

    def validate_type(self, name, value, declared_type):
        valid_types = {
            "string": lambda v: isinstance(v, str),
            "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
            "decimal": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
            "boolean": lambda v: isinstance(v, bool),
            "list": lambda v: isinstance(v, list),
        }

        if declared_type == "null":
            valid = value is None
        elif declared_type in valid_types:
            valid = valid_types[declared_type](value)
        else:
            raise KinetixRuntimeError(
                f"Unknown type '{declared_type}'."
            )

        if not valid:
            raise KinetixRuntimeError(
                f"Variable '${name}' must be of type '{declared_type}', "
                f"but received '{self.type_name(value)}'."
            )

    def type_name(self, value):
        if value is None:
            return "null"
        if isinstance(value, bool):
            return "boolean"
        if isinstance(value, int):
            return "integer"
        if isinstance(value, float):
            return "decimal"
        if isinstance(value, str):
            return "string"
        if isinstance(value, list):
            return "list"
        return type(value).__name__

    def interpolate(self, text):
        pattern = r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}"

        def replace(match):
            name = match.group(1)

            try:
                value = self.get_variable(name)
            except KinetixRuntimeError:
                raise KinetixRuntimeError(
                    f"Unknown variable '${name}' in string interpolation."
                )

            return str(self.format_value(value))

        return re.sub(pattern, replace, text)

    def format_value(self, value):
        if value is True:
            return "true"
        if value is False:
            return "false"
        if value is None:
            return "null"
        return value