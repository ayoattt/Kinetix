import math as _math


def sqrt(value):
    return _math.sqrt(value)


def power(base, exponent):
    return base ** exponent


def absolute(value):
    return abs(value)


def floor(value):
    return _math.floor(value)


def ceil(value):
    return _math.ceil(value)


def round_number(value, digits=0):
    return round(value, digits)


def minimum(*values):
    if not values:
        raise ValueError("minimum() requires at least one value.")
    return min(values)


def maximum(*values):
    if not values:
        raise ValueError("maximum() requires at least one value.")
    return max(values)


def clamp(value, minimum_value, maximum_value):
    if minimum_value > maximum_value:
        raise ValueError("The minimum cannot be greater than the maximum.")
    return max(minimum_value, min(value, maximum_value))


def is_even(value):
    return isinstance(value, int) and not isinstance(value, bool) and value % 2 == 0


def is_odd(value):
    return isinstance(value, int) and not isinstance(value, bool) and value % 2 != 0


def pi():
    return _math.pi


def e():
    return _math.e